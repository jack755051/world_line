#!/usr/bin/env python3
"""為還沒進過 v3 流程的人開新批次（研究／重跑／審查提示＋selection＋batches.json）。

用途（Tai 2026-12-02「重跑 75 人」）：最早試跑（b3-trial batch01–19）寫入的人，段落未達最低標準，
改用 v3 流程完整重做；只限 selection 檔列的人，推翻 11-11「已寫入的 98 人不動」只及於這些人。
提示以 batch122 的三份提示為範本：換批號、人數、人物行、selection 檔名、日期，拿掉範本佔位註解。
人物行（中文名｜原名｜bioId｜政權｜首任｜厚薄｜5442 任期與 recordId）從開發庫 5442 唯讀查詢。

用法（repo 根目錄）：
  python3 -I tools/b3v3/new_batches.py --people <bioId,...> --start 300 --selection short-bio [--dry-run]
"""
import argparse, datetime, json, re, subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PROMPTS = REPO / ".dev/b3v3/prompts"
V3 = REPO / "data/seed/leaders/b3-trial/full/v3"
BATCHES = REPO / ".dev/b3v3/batches.json"
TEMPLATE = "122"
DB = ["docker", "exec", "-i", "worldline-borders-dev-db", "psql", "-U", "worldline", "-d", "worldline_borders_dev", "-At", "-v", "ON_ERROR_STOP=1"]
TODAY = datetime.date.today().isoformat()
DECISION = "Tai 2026-12-02「重跑 75 人」：最早試跑寫入、段落未達最低標準者改用 v3 流程完整重做（只限本檔名單）"


def lit(s):
    return "'" + s.replace("'", "''") + "'"


def rows(ids):
    q = """select json_agg(x order by x.ord) from (
      select b.id, b.name, b.name_zh, array_position(array[%s]::uuid[], b.id) ord,
        (select json_agg(json_build_object('slug',g.slug,'role',r.role,'title',r.title,'s',lower(r.valid_period),'e',upper(r.valid_period)-1,'id',r.id) order by lower(r.valid_period))
           from leader_records r join regimes g on g.id=r.regime_id where r.person_id=b.id and r.retracted_at is null) recs
      from leader_bios b where b.id in (%s)) x;""" % (",".join(lit(i) for i in ids), ",".join(lit(i) for i in ids))
    return json.loads(subprocess.run(DB, input=q, capture_output=True, text=True, check=True).stdout.strip() or "[]")


def line(r):
    recs = r.get("recs") or []
    slugs = "、".join(dict.fromkeys(x["slug"] for x in recs)) or "不確定"
    first = f"首任 {recs[0]['s']}" if recs else "不確定"
    terms = "；".join(f"{x['slug']} {x['role']}「{x['title'] or ''}」{x['s']}～{x['e'] or '?'}（recordId {x['id']}）" for x in recs) or "無 5442 recordId"
    return f"- {r['name_zh'] or r['name']}｜{r['name']}｜{r['id']}｜{slugs}｜{first}｜中（離線推定）｜{terms}"


PEOPLE_LINE = re.compile(r"^- [^\n]*｜[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}｜[^\n]*\n", re.M)


def render(kind, nn, lines, selection):
    t = (PROMPTS / f"{kind}-{TEMPLATE}.md").read_text(encoding="utf-8")
    t = re.sub(r"<!--[^>]*?(範本佔位|佔位同)[\s\S]*?-->\n?", "", t)
    first = PEOPLE_LINE.search(t)
    t = PEOPLE_LINE.sub("", t)
    t = t[:first.start()] + "".join(l + "\n" for l in lines) + t[first.start():]
    t = re.sub(r"本批 \d+ 人", f"本批 {len(lines)} 人", t)
    t = t.replace("selection-sample.json", f"selection-{selection}.json").replace("2026-11-15", TODAY)
    t = t.replace(f"batch{TEMPLATE}", f"batch{nn}").replace(f'"{TEMPLATE}"', f'"{nn}"').replace(f"`{TEMPLATE}`", f"`{nn}`")
    rest = re.sub(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}|\d{4}-\d{2}-\d{2}", "", t)   # UUID、日期裡的數字不算
    assert not re.search(r"(?<!\d)%s(?!\d)" % TEMPLATE, rest), f"{kind}-{nn} 還有範本批號"
    return t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--people", required=True)
    ap.add_argument("--start", type=int, required=True)
    ap.add_argument("--size", type=int, default=3)
    ap.add_argument("--selection", required=True)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    ids = [x for x in a.people.split(",") if x]
    rs = rows(ids)
    if len(rs) != len(ids):
        raise SystemExit("有 bioId 在庫內找不到")
    groups = [rs[i:i + a.size] for i in range(0, len(rs), a.size)]
    existing = json.loads(BATCHES.read_text(encoding="utf-8"))
    used = {b["nn"] for b in existing}
    plan = []
    for k, g in enumerate(groups):
        nn = str(a.start + k)
        if nn in used or (V3 / f"batch{nn}").exists() or (PROMPTS / f"research-{nn}.md").exists():
            raise SystemExit(f"批號 {nn} 已被用過")
        plan.append((nn, g, [line(r) for r in g]))
    if a.dry_run:
        for nn, g, ls in plan:
            print(nn, *ls, sep="\n  ")
        return
    for nn, g, ls in plan:
        for kind in ("research", "retry", "review"):
            (PROMPTS / f"{kind}-{nn}.md").write_text(render(kind, nn, ls, a.selection), encoding="utf-8")
        (V3 / f"batch{nn}").mkdir(exist_ok=False)
        existing.append({"nn": nn, "people": [r["name_zh"] or r["name"] for r in g], "research": f".dev/b3v3/prompts/research-{nn}.md",
                         "review": f".dev/b3v3/prompts/review-{nn}.md", "retry": f".dev/b3v3/prompts/retry-{nn}.md",
                         "outdir": f"data/seed/leaders/b3-trial/full/v3/batch{nn}"})
    BATCHES.write_text(json.dumps(existing, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    sel = V3 / f"selection-{a.selection}.json"
    sel.write_text(json.dumps({"decision": DECISION, "createdOn": TODAY, "batchSize": a.size, "firstBatch": plan[0][0], "lastBatch": plan[-1][0],
                               "batches": {nn: [r["id"] for r in g] for nn, g, _ in plan},
                               "people": [{"bioId": r["id"], "name": r["name"], "nameZh": r["name_zh"], "batch": nn} for nn, g, _ in plan for r in g]},
                              ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("batches", plan[0][0], "–", plan[-1][0], "people", len(rs))


if __name__ == "__main__":
    main()
