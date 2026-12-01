"""一次性轉換：既有的階段資料 → phases.json 候選檔（docs/candidate-format.md；G3「戰役資料夾持有」，Tai 2026-11-30）。

用法：python3 -I tools/battles/convert_phases.py <battle> [--stage DIR] [--main campaigns|research] [--max-seq N]
寫  <stage>/candidates/<日期>-text-phases-NN.json；不改 seed。之後照常走 tools/battles/merge.py，轉換來的一律列給 Tai（run.legacy）。

來源：
  主期    data/campaigns/<battle>.json（預設），或 data/seed/battles/<battle>.research.json（--main research）
  前導期  data/seed/battles/<battle>/phase-leadin.json（有才轉），part＝leadIn
  摘要    --main research 時，研究檔沒有摘要：起訖和 data/campaigns 某一段完全相同的，帶那一段的摘要與摘要出處；
          對不上的不帶（不拆、不改寫）。
  --max-seq N：主期只轉到第 N 段，其餘記進 notFound（缺口）。

格式（phases.json 每筆）：key, part（leadIn／main）, seq, nameZh, nameEn?, start, end（含當天）, precision?, summaryZh?, maps?, citations
  - data/campaigns 與研究檔的迄日不含當天，這裡一律改成含當天（前一天）。前導期檔本來就含當天，照抄。
  - 引文轉成 seed 格式：sourceKey（依網址對 sources.json）、locator、quote、url、grade、rawSha256（共用快取）。
  - 等級：HyperWar 上的 Ellis、Kennedy 是轉錄本，照 source-rules §2（2026-11-29）記 B；其他照 sources.json。
    和 sources.json 不同的，合併工具會列出「等級不一致」。
"""
import argparse, datetime, json, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1].parent
sys.path.insert(0, str(REPO / "tools" / "battles")); sys.path.insert(0, str(REPO / "tools"))
sys.dont_write_bytecode = True
import merge as MG  # noqa: E402
import source_fetch as SF  # noqa: E402
from battle_run import paths  # noqa: E402

TODAY = datetime.date.today().isoformat()
TRANSCRIPTION = ("www.ibiblio.org/hyperwar/", "ibiblio.org/hyperwar/")   # source-rules §2「轉錄本記 B」


def day_before(d):
    return (datetime.date.fromisoformat(d) - datetime.timedelta(days=1)).isoformat()


def source_key(url, sources):
    u = (url or "").split("#")[0]
    for k, s in sources.items():
        if s.get("url") and s["url"].split("#")[0] == u:
            return k
    best = None
    for k, s in sources.items():
        base = (s.get("url") or "").split("#")[0].rsplit("/", 1)[0] + "/"
        if len(base) > 10 and u.startswith(base) and (best is None or len(base) > best[1]):
            best = (k, len(base))
    return best[0] if best else None


def grade_for(url, key, sources):
    u = (url or "").split("://", 1)[-1]
    if any(u.startswith(t) for t in TRANSCRIPTION):
        return "B", "轉錄本記 B（source-rules §2，2026-11-29）"
    return (sources.get(key) or {}).get("grade"), None


def cite(c, sources, missing):
    """data/campaigns 的 {type, citation, url, quote} 或研究檔的 seed 格式引文 → seed 格式。"""
    url = c.get("url")
    key = c.get("sourceKey") if c.get("sourceKey") in sources else source_key(url, sources)   # 研究檔有的代碼不在 sources.json（例：ellis），改用網址對
    g, why = grade_for(url, key, sources)
    out = {"sourceKey": key, "locator": c.get("locator") or c.get("citation"), "quote": c.get("quote"), "url": url, "grade": g}
    if c.get("quoteLang"): out["quoteLang"] = c["quoteLang"]
    if c.get("accessedOn"): out["accessedOn"] = c["accessedOn"]
    if why and c.get("grade") and c["grade"] != g: out["gradeNote"] = f"原記 {c['grade']}；{why}"
    r = SF.latest(url) if url else None
    p = SF.find(url) if url and not r else None
    sha = r["sha256"] if r else (p.stem if p else None)
    if sha: out["rawSha256"] = sha
    else: missing.append(url)
    if not key: missing.append(f"找不到 sourceKey：{url}")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("battle"); ap.add_argument("--stage"); ap.add_argument("--main", choices=["campaigns", "research"], default="campaigns")
    ap.add_argument("--max-seq", type=int, default=None)
    a = ap.parse_args()
    B = a.battle; D = REPO / "data/seed/battles" / B; stage = Path(a.stage or paths.default_stage_root() / B)
    src = paths.load_json(D / "sources.json", {}) or {}; sources = src.get("sources", src)
    camp = paths.load_json(REPO / "data/campaigns" / f"{B}.json", {}) or {}
    recs, missing, not_found = [], [], []

    lead = paths.load_json(D / "phase-leadin.json")
    for p in (lead or {}).get("phases", []):
        r = {"key": p["key"], "part": "leadIn", "seq": p["seq"], "nameZh": p.get("nameZh"), "nameEn": p.get("nameEn"),
             "start": p["period"]["start"], "end": p["period"]["end"]}
        if p["period"].get("precision"): r["precision"] = p["period"]["precision"]
        if p.get("summaryZh"): r["summaryZh"] = p["summaryZh"]
        r["citations"] = [cite(c, sources, missing) for c in p.get("citations") or []]
        recs.append(r)

    cphases = camp.get("phases") or []
    if a.main == "research":
        res = paths.load_json(D.parent / f"{B}.research.json") or {}
        for p in res.get("phases", []):
            r = {"key": f"{B}_main_{p['seq']}", "part": "main", "seq": p["seq"], "nameZh": p.get("nameZh"),
                 "start": p["start"], "end": day_before(p["end"])}
            same = next((c for c in cphases if c.get("start_date") == p["start"] and c.get("end_date") == p["end"]), None)
            cites = [cite(c, sources, missing) for c in p.get("citations") or []]
            if same and same.get("summary_zh"):
                r["summaryZh"] = same["summary_zh"]
                r["summaryFrom"] = f"data/campaigns/{B}.json {same.get('phase_key')}（起訖相同）"
                cites += [cite(c, sources, missing) for c in same.get("summary_sources") or []]
            if p.get("maps"): r["maps"] = p["maps"]
            r["citations"] = cites
            recs.append(r)
    else:
        for p in cphases:
            if a.max_seq and p["seq"] > a.max_seq:
                not_found.append({"gapId": f"phase:{B}:{p['seq']}", "target": "phases.json",
                                  "note": f"主期第 {p['seq']} 段「{p.get('name_zh')}」（{p['start_date']}–{day_before(p['end_date'])}）：data/campaigns 這段"
                                          f"{'沒有日期出處與摘要出處' if not (p.get('date_sources') or p.get('summary_sources')) else '未轉'}，先不列為階段，補到 A／B 出處再加回",
                                  "tried": [f"data/campaigns/{B}.json 的 date_sources、summary_sources"]})
                continue
            r = {"key": p["phase_key"], "part": "main", "seq": p["seq"], "nameZh": p.get("name_zh"),
                 "start": p["start_date"], "end": day_before(p["end_date"])}
            prec = {k: p[f"{k}_date_precision"] for k in ("start", "end") if p.get(f"{k}_date_precision")}
            if prec: r["precision"] = prec
            if p.get("dates_note"): r["datesNote"] = p["dates_note"]
            if p.get("summary_zh"): r["summaryZh"] = p["summary_zh"]
            r["citations"] = [cite(c, sources, missing) for c in (p.get("date_sources") or []) + (p.get("summary_sources") or [])]
            recs.append(r)

    cands = [{"cid": MG.make_cid("battle", B, "phases.json", r, "add"), "target": "phases.json", "op": "add", "replaces": None,
              "gapId": None, "record": r, "producerCheck": {"status": "converted", "tool": "tools/battles/convert_phases.py"}, "note": None} for r in recs]
    C = stage / "candidates"; C.mkdir(parents=True, exist_ok=True)
    n = 1
    while (C / f"{TODAY}-text-phases-{n:02d}.json").exists(): n += 1
    run_id = f"{TODAY}-text-phases-{n:02d}"
    env = {"schema": MG.SCHEMA, "domain": "battle", "key": B, "stage": "text",
           "run": {"runId": run_id, "tool": "tools/battles/convert_phases.py", "model": None, "producedOn": TODAY, "reading": None,
                   "usage": None, "legacy": True, "options": {"main": a.main, "maxSeq": a.max_seq}},
           "candidates": cands, "notFound": not_found, "rejected": []}
    paths.write_json(C / f"{run_id}.json", env)
    print(f"{B}：階段 {len(recs)}（前導 {sum(r['part'] == 'leadIn' for r in recs)}、主期 {sum(r['part'] == 'main' for r in recs)}）、缺口 {len(not_found)}、"
          f"沒有原文雜湊或 sourceKey {len(missing)} → {C / (run_id + '.json')}")
    for m in missing[:10]: print("  ", m)


if __name__ == "__main__":
    main()
