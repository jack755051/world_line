#!/usr/bin/env python3
"""人物生平「資料不完整」總表（Tai 2026-12-01）：之後有新來源、新方法或人工取得機會時，從這份清單挑人重找。

只讀開發庫 5442 與 seed，不寫庫。輸出：
  data/seed/leaders/b3-trial/full/v3/incomplete.json   每人一筆：缺什麼、缺口說明（含已試過的來源）、所在批次、退回原因
  data/seed/leaders/b3-trial/full/v3/INCOMPLETE.md     依類別的摘要與名單
分類（一人可多類）：
  no_bio        沒有任何段落
  short_bio     有段落但未達最低標準（< 3 段或中文 < 300 字）
  returned      審查退回、未寫庫（returned-pool.json）
  held          待決（returned-pool.json heldForDecision）
  missing_dates 職位／角色缺起日或迄日（position:／role: 缺口）
  field_gaps    基本欄位待查證（field: 缺口，例：出生日、黨籍、肖像）
  other_gaps    其他缺口（段落待補引文、身分待確認等）
用法：python3 -I tools/b3v3/incomplete_report.py
"""
import collections, json, subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
V3 = REPO / "data/seed/leaders/b3-trial/full/v3"
DB = ["docker", "exec", "-i", "worldline-borders-dev-db", "psql", "-U", "worldline", "-d", "worldline_borders_dev", "-At", "-v", "ON_ERROR_STOP=1"]

SQL = r"""
select json_agg(x) from (
 select b.id, b.name, b.name_zh,
  (select count(*) from leader_bio_paragraphs p where p.bio_id=b.id and p.retracted_at is null) par,
  (select coalesce(sum(char_length(p.body->>'zh-Hant')),0) from leader_bio_paragraphs p where p.bio_id=b.id and p.retracted_at is null) zh,
  (select json_agg(json_build_object('target',g.target,'kind',g.gap_kind,'note',g.note,'checkedOn',g.checked_on) order by g.target)
     from leader_bio_gaps g where g.bio_id=b.id and g.retracted_at is null and g.resolved_at is null) gaps
 from leader_bios b where b.retracted_at is null and not coalesce(b.is_test,false)
) x;
"""


def main():
    rows = json.loads(subprocess.run(DB, input=SQL, capture_output=True, text=True, check=True).stdout.strip() or "[]")
    batch_of, bio_of_key = {}, {}
    for rp in sorted(V3.glob("batch*/research.json")):
        for p in json.loads(rp.read_text(encoding="utf-8")).get("people", []):
            if p.get("bioId"):
                batch_of[p["bioId"]] = rp.parent.name
                bio_of_key[p.get("key")] = p["bioId"]
    pool = json.loads((V3 / "returned-pool.json").read_text(encoding="utf-8"))
    returned = {p["bioId"]: p for p in pool.get("people", []) if p.get("bioId")}
    held = {p.get("bioId") or bio_of_key.get(p.get("key")): p for p in pool.get("heldForDecision", [])}

    out = []
    for r in rows:
        gaps = r.get("gaps") or []
        cats = []
        if r["par"] == 0:
            cats.append("no_bio")
        elif r["par"] < 3 or r["zh"] < 300:
            cats.append("short_bio")
        if r["id"] in returned:
            cats.append("returned")
        if r["id"] in held:
            cats.append("held")
        if any(g["target"].startswith(("position:", "role:")) for g in gaps):
            cats.append("missing_dates")
        if any(g["target"].startswith("field:") for g in gaps):
            cats.append("field_gaps")
        if any(not g["target"].startswith(("position:", "role:", "field:")) for g in gaps):
            cats.append("other_gaps")
        if not cats:
            continue
        rec = {"bioId": r["id"], "name": r["name"], "nameZh": r["name_zh"], "batch": batch_of.get(r["id"]),
               "paragraphs": r["par"], "zhChars": r["zh"], "categories": cats, "gaps": gaps}
        if r["id"] in returned:
            rec["returnedReasons"] = returned[r["id"]].get("returnedReasons")
        if r["id"] in held:
            rec["heldReason"] = held[r["id"]].get("reason")
        out.append(rec)
    out.sort(key=lambda o: (o["paragraphs"] > 0, o["paragraphs"], o["name"] or ""))
    (V3 / "incomplete.json").write_text(json.dumps({"generatedBy": "tools/b3v3/incomplete_report.py", "source": "開發庫 5442＋v3 seed",
                                                     "people": out}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    cnt = collections.Counter(c for o in out for c in o["categories"])
    gapk = collections.Counter(g["target"].split(":")[0] + (":" + g["target"].split(":")[1] if g["target"].startswith("field:") else "")
                               for o in out for g in o["gaps"])
    label = {"no_bio": "沒有任何段落", "short_bio": "段落未達最低標準（<3 段或 <300 字）", "returned": "審查退回、未寫庫",
             "held": "待決", "missing_dates": "職位／角色缺起迄日", "field_gaps": "基本欄位待查證", "other_gaps": "其他缺口"}
    md = ["# 人物生平：資料不完整總表", "",
          f"由 `tools/b3v3/incomplete_report.py` 從開發庫 5442 產出（重跑即更新）。全部 {len(rows)} 人中，{len(out)} 人至少有一項不完整。"
          "逐人明細（含每個缺口已試過的來源與被擋的網站）在 `incomplete.json`。", "",
          "重找時的建議：先看缺口說明裡記的「已查」「被擋（403／Cloudflare）」——被擋的官方頁可請 Tai 人工取得（§2a）；"
          "只靠 Wikipedia 線索的日期要另找 A／B。2026-12 實測：自動上網補卸任日命中率很低（部長職 3/21、其他職位 0/10），人工取得官方頁才有收穫。", "",
          "## 各類人數", ""]
    md += [f"- {label[k]}：{cnt[k]} 人" for k in label if cnt[k]]
    md += ["", "## 缺口種類（筆數）", ""] + [f"- `{k}`：{v}" for k, v in gapk.most_common()]
    for k in ("no_bio", "short_bio", "returned", "held"):
        people = [o for o in out if k in o["categories"]]
        if not people:
            continue
        md += ["", f"## {label[k]}（{len(people)}）", ""]
        md += [f"- {o['name']}（{o['nameZh'] or '—'}）｜{o['batch'] or '無研究批次'}｜{o['paragraphs']} 段／{o['zhChars']} 字" for o in people]
    (V3 / "INCOMPLETE.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(json.dumps({"bios": len(rows), "incomplete": len(out), **cnt}, ensure_ascii=False))


if __name__ == "__main__":
    main()
