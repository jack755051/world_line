"""戰役指揮官 ↔ 人物生平：回填 bioId，並標出「出處只有姓／縮寫」的人（身分要先確認才能交給生平流程）。

用法：python3 -I tools/battles/link_bios.py <battle> [--candidates] [--bios-json FILE]
讀  data/seed/battles/<battle>/r7-commanders.json、r7-missing-people.json
    生平名單：預設唯讀查 5442 開發庫 leader_bios（docker 容器 worldline-borders-dev-db，只 SELECT）；
    --bios-json 改讀匯出檔（[{id, name, name_zh, birth_date, death_date}]），離線或測試用。
寫  checks/bio-link.json（逐筆結果，永遠寫）；--candidates 另把要回填 bioId 的指揮官寫成候選檔（op＝change），不直接改 seed（2026-11-30）。

規則（寧可不填也不亂填）：
- 名字分三級（看出處寫的 name；有 nameFull＝另一份存檔原文寫的較完整名字、附 use="name" 引文時改看它；不看中文譯名）：
    full      有完整名字（至少一個非縮寫的名＋姓），例：Lt-Gen Sir Ronald Adam
    initials  名只有縮寫，例：Maj-Gen D. G. Johnson
    surname   只有姓，例：General Schmidt、Blanchard
- 只有 full、且生平庫裡「名＋姓都對上、1940 年前後在世（出生 ≤ 戰役年 − 18、死亡 ≥ 戰役開始或未載）」的候選恰好一個時，才自動回填。
- initials／surname 一律不回填，只列候選給人工確認；r7-missing-people 每筆加 identity 欄位（等級、候選、下一步）。
- 已有 bioId 的只核對：生平不存在、已撤回或被取代的列出來，不自動改。
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CONTAINER, DB = "worldline-borders-dev-db", "worldline_borders_dev"
TODAY = __import__("datetime").date.today().isoformat()

# 頭銜、軍階、爵位：比對前拿掉（只影響比對，不改原資料）
TITLES = {
    "lt", "gen", "general", "maj", "major", "brig", "brigadier", "col", "colonel", "adm", "admiral", "rear", "vice",
    "sir", "bt", "bart", "lord", "viscount", "earl", "baron", "king", "of", "the", "belgians", "field", "marshal",
    "generaloberst", "generalleutnant", "generalmajor", "der", "infanterie", "artillerie", "kavallerie", "panzertruppe",
    "general-lieutenant", "lt-gen", "maj-gen", "rear-adm", "vice-adm", "air", "chief", "marshal", "amiral", "général",
}
PARTICLES = {"von", "van", "de", "la", "le", "du", "der", "den", "zu"}


def fold(s: str) -> str:
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c))
    return s.replace("ß", "ss").lower()


def tokens(name: str):
    """回傳 (名的 token, 姓 token)。逗號後（Bt. 之類）丟掉；頭銜丟掉；冠詞併進姓。"""
    s = fold(name.split(",")[0])
    s = re.sub(r"[()]", " ", s)
    raw = [t for t in re.split(r"[\s]+", s) if t]
    parts = []
    for t in raw:
        t2 = t.strip(".")
        if t2 in TITLES or "-" in t and all(x.strip(".") in TITLES for x in t.split("-")):
            continue
        parts.append(t)
    if not parts:
        return [], ""
    # 姓：最後一個 token，前面緊接的冠詞併入（de la Laurencie → "de la laurencie"）
    i = len(parts) - 1
    while i > 0 and parts[i - 1].strip(".") in PARTICLES:
        i -= 1
    surname = " ".join(p.strip(".") for p in parts[i:])
    given = [p for p in parts[:i]]
    return given, surname


def grade(name: str):
    given, surname = tokens(name)
    if not surname:
        return "surname", given, surname
    if not given:
        return "surname", given, surname
    full_given = [g for g in given if len(g.strip(".")) > 1 and not g.endswith(".")]
    # 「D. G.」或「G. le Q.」這類只有縮寫（le 是冠詞也不算名）
    full_given = [g for g in full_given if g.strip(".") not in PARTICLES]
    return ("full" if full_given else "initials"), given, surname


def bio_names(b):
    return [x for x in (b.get("name"), b.get("name_zh")) if x]


def load_bios(path=None):
    if path:
        return json.loads(Path(path).read_text())
    sql = ("SELECT json_agg(json_build_object('id', id, 'name', name, 'name_zh', name_zh, "
           "'birth_date', birth_date, 'death_date', death_date)) FROM leader_bios "
           "WHERE NOT coalesce(is_test, false) AND retracted_at IS NULL AND superseded_by IS NULL")
    p = subprocess.run(["docker", "exec", "-i", CONTAINER, "sh", "-c", f'psql -X -q -At -U "$POSTGRES_USER" -d {DB}'],
                       input=sql, capture_output=True, text=True)
    if p.returncode != 0:
        raise SystemExit("讀不到開發庫 leader_bios：" + p.stderr.strip()[:300])
    return json.loads(p.stdout.strip() or "[]")


def load_bio_status(ids):
    """已有 bioId 的：查是否存在、撤回、被取代（唯讀）。"""
    ids = [i for i in ids if re.fullmatch(r"[0-9a-f-]{36}", i or "")]
    if not ids:
        return {}
    lst = ",".join(f"'{i}'" for i in ids)
    sql = (f"SELECT json_object_agg(id, json_build_object('retracted', retracted_at IS NOT NULL, "
           f"'superseded_by', superseded_by, 'is_test', coalesce(is_test,false))) FROM leader_bios WHERE id IN ({lst})")
    p = subprocess.run(["docker", "exec", "-i", CONTAINER, "sh", "-c", f'psql -X -q -At -U "$POSTGRES_USER" -d {DB}'],
                       input=sql, capture_output=True, text=True)
    if p.returncode != 0:
        raise SystemExit("讀不到開發庫 leader_bios：" + p.stderr.strip()[:300])
    return json.loads(p.stdout.strip() or "null") or {}


def alive(b, year: int, start: str):
    by = (b.get("birth_date") or "")[:4]
    dd = b.get("death_date") or ""
    if by and int(by) > year - 18:
        return False
    if dd and dd < start:
        return False
    return True


def candidates(name, bios, year, start, need_given=True):
    g, given, surname = grade(name)
    out = []
    for b in bios:
        bn = b.get("name") or ""
        bg, bs = tokens(bn)
        if not bs:
            continue
        # 姓要對上：完全相同，或生平全名的最後一段（Ewald von Kleist 之類）
        if surname != bs and not bs.endswith(" " + surname) and surname.split(" ")[-1] != bs.split(" ")[-1]:
            continue
        if not alive(b, year, start):
            continue
        bgs = [x.strip(".") for x in bg]
        ok = True
        for x in given:
            x = x.strip(".")
            if not x or x in PARTICLES:
                continue
            if len(x) == 1:   # 縮寫：要有同字母開頭的名
                ok &= any(y.startswith(x) for y in bgs)
            else:
                ok &= x in bgs
        if need_given and g == "full" and not ok:
            continue
        if g == "initials" and not ok:
            continue
        out.append({"bioId": b["id"], "name": bn, "nameZh": b.get("name_zh"), "birth": b.get("birth_date"), "death": b.get("death_date")})
    return g, out


def main(argv):
    battle = argv[0]
    if "--apply" in argv:
        raise SystemExit("--apply 已拿掉（2026-11-30，工具整合第 4 步）：回填 bioId 是修改既有紀錄，改用 --candidates 輸出候選檔，經 tools/battles/merge.py 列給 Tai。")
    want_cands = "--candidates" in argv
    changed = []
    bios_json = argv[argv.index("--bios-json") + 1] if "--bios-json" in argv else None
    D = REPO / "data/seed/battles" / battle
    cfg = json.loads((D / "battle.config.json").read_text()) if (D / "battle.config.json").exists() else {}
    r7p, mp = D / "r7-commanders.json", D / "r7-missing-people.json"
    r7 = json.loads(r7p.read_text())
    miss = json.loads(mp.read_text()) if mp.exists() else {"people": []}
    starts = sorted(t["tenure"]["start"] for t in r7["commanders"] if (t.get("tenure") or {}).get("start"))
    start = cfg.get("start") or cfg.get("startDate") or {"dunkirk_1940": "1940-05-10"}.get(battle) or (starts[-1] if starts else "1900-01-01")
    year = int(start[:4])

    bios = load_bios(bios_json)
    have_ids = sorted({c["bioId"] for c in r7["commanders"] if c.get("bioId")})
    status = {} if bios_json else load_bio_status(have_ids)

    rows, linked = [], 0
    by_name = {}
    for c in r7["commanders"]:
        by_name.setdefault(c["name"], []).append(c)
    for name, recs in by_name.items():
        cur = next((r["bioId"] for r in recs if r.get("bioId")), None)
        full = next((r["nameFull"] for r in recs if r.get("nameFull")), None)   # 原文找到的較完整名字（附引文）
        g, cands = candidates(full or name, bios, year, start)
        row = {"name": name, **({"nameFull": full} if full else {}), "unitKeys": sorted({r["unitKey"] for r in recs}), "nameGrade": g, "bioId": cur}
        if cur:
            st = status.get(cur)
            if not bios_json and st is None:
                row["check"] = "bioId 不在開發庫 leader_bios"
            elif st and (st["retracted"] or st["superseded_by"] or st["is_test"]):
                row["check"] = f"生平已撤回或被取代：{st}"
            else:
                row["check"] = "ok"
        elif g == "full" and len(cands) == 1:
            row.update(action="link", candidate=cands[0])
            linked += 1
            if want_cands:
                for r in recs:
                    changed.append(r)
                    r["bioId"] = cands[0]["bioId"]
                    r["bioStatus"] = "has_bio"
                    r["note"] = ((r.get("note") or "") + "；" if r.get("note") else "") + \
                        f"生平：link_bios.py {TODAY} 依全名回填（{cands[0]['name']}）"
        else:
            row.update(action="review", candidates=cands[:8],
                       why={"full": f"全名對上 {len(cands)} 個候選，不是恰好一個",
                            "initials": "出處只有名的縮寫，不自動回填",
                            "surname": "出處只有姓，不自動回填"}[g])
        rows.append(row)

    # r7-missing-people：加 identity 欄位
    ident = {r["name"]: r for r in rows}
    for p in miss.get("people", []):
        r = ident.get(p["name"])
        if not r:
            continue
        nxt = {"full": "可直接交給生平流程（b3v3）", "initials": "先從出處確認名的全拼，再交給生平流程",
               "surname": "先從出處確認全名（同姓的人很多），再交給生平流程"}[r["nameGrade"]]
        if r.get("action") == "link" or r.get("bioId"):
            nxt = "已有生平，可從待補名單移除"
        p["identity"] = {"nameGrade": r["nameGrade"], **({"nameFull": r["nameFull"]} if r.get("nameFull") else {}), "nextStep": nxt,
                         "candidates": [{"bioId": c["bioId"], "name": c["name"]} for c in r.get("candidates", [])][:5],
                         "checkedOn": TODAY, "tool": "tools/battles/link_bios.py"}

    summ = {"battle": battle, "bios": len(bios), "commanders": len(rows),
            "withBio": sum(1 for r in rows if r.get("bioId")), "autoLink": linked,
            "grades": {k: sum(1 for r in rows if not r.get("bioId") and r["nameGrade"] == k) for k in ("full", "initials", "surname")},
            "checkProblems": [r for r in rows if r.get("check") not in (None, "ok")]}
    (D / "checks").mkdir(exist_ok=True)
    (D / "checks" / "bio-link.json").write_text(json.dumps({"summary": summ, "rows": rows}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    if want_cands and changed:
        # 修改既有紀錄（回填 bioId）→ 候選檔（docs/candidate-format.md，op＝change），由合併工具列給 Tai；不直接寫 seed。
        sys.path.insert(0, str(REPO / "tools" / "battles"))
        import merge as M
        stage = Path.home() / "wl-battle-staging" / battle / "candidates"; stage.mkdir(parents=True, exist_ok=True)
        n = 1
        while (stage / f"{TODAY}-text-bios-{n:02d}.json").exists(): n += 1
        run_id = f"{TODAY}-text-bios-{n:02d}"
        cands_out = [{"cid": M.make_cid("battle", battle, "r7-commanders.json", r, "change"), "target": "r7-commanders.json", "op": "change",
                      "replaces": M.identity("r7-commanders.json", r), "gapId": None, "record": r,
                      "producerCheck": {"status": "pass", "tool": "tools/battles/link_bios.py", "why": ["全名在開發庫 leader_bios 恰好對上一個候選"]}, "note": None} for r in changed]
        (stage / f"{run_id}.json").write_text(json.dumps({"schema": M.SCHEMA, "domain": "battle", "key": battle, "stage": "text",
            "run": {"runId": run_id, "tool": "tools/battles/link_bios.py", "model": None, "producedOn": TODAY, "reading": None},
            "candidates": cands_out, "notFound": [], "rejected": []}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"候選檔：{stage / (run_id + '.json')}（{len(cands_out)} 筆，op＝change）")
    print(json.dumps({k: v for k, v in summ.items() if k != "checkProblems"} | {"checkProblems": len(summ["checkProblems"])}, ensure_ascii=False))
    for r in rows:
        if not r.get("bioId"):
            print(f'{r["nameGrade"]:8} {r.get("action"):6} {r["name"]:34} ' +
                  (r["candidate"]["name"] if r.get("candidate") else "候選 " + str(len(r.get("candidates", []))) + "：" +
                   "、".join(c["name"] for c in r.get("candidates", [])[:4])))


if __name__ == "__main__":
    main(sys.argv[1:])
