"""一次性：照來源規則改引文等級（例：轉錄本 A→B，source-rules §2），每筆紀錄交一個 op＝change 候選，經合併工具列給 Tai。

用法：python3 -I tools/battles/regrade.py <battle> --keys k1,k2 --url-part <網址片段> --to B --why "<依據>" [--stage DIR]
  符合的引文：sourceKey 在 --keys 裡，或網址含 --url-part。
寫  <stage>/candidates/<日期>-text-regrade-NN.json。不改 seed。
- 範圍：合併工具認得的陣列目標（merge.ARRAY_TARGETS，含「檔名#欄位」）與整個檔一筆的目標（merge.DERIVED_TARGETS，如 name.json）；紀錄裡巢狀的引文（conflictsWith）也改。其他檔列在報告，不處理。
- 只改符合的引文的 grade，加 gradeNote；並補 rawSha256（共用快取），讓合併工具能重新核對。其他欄位原樣。
- 同一檔裡同一識別有兩筆以上的（說法衝突兩筆都留），合併工具分不出換哪一筆，跳過並列出。
- 引文沒過 §2b 的，之後用 tools/battles/requote.py 修，再合併。
"""
import argparse, collections, copy, datetime, json, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools" / "battles")); sys.path.insert(0, str(REPO / "tools"))
sys.dont_write_bytecode = True
import merge as MG  # noqa: E402
import source_fetch as SF  # noqa: E402
from battle_run import paths  # noqa: E402

TODAY = datetime.date.today().isoformat()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("battle"); ap.add_argument("--keys", default=""); ap.add_argument("--url-part", default=None)
    ap.add_argument("--to", required=True); ap.add_argument("--why", required=True); ap.add_argument("--stage")
    a = ap.parse_args()
    B = a.battle; D = REPO / "data/seed/battles" / B; stage = Path(a.stage or paths.default_stage_root() / B)
    keys = {k for k in a.keys.split(",") if k}
    hit = lambda c: isinstance(c, dict) and (c.get("sourceKey") in keys or (a.url_part and a.url_part in (c.get("url") or "")))
    cands, skipped, other = [], [], collections.Counter()

    def cites(o):
        """紀錄裡所有引文，含巢狀的（例：conflictsWith 裡的對照引文；2026-12-01）。"""
        out = []
        if isinstance(o, dict):
            if "quote" in o and "url" in o: out.append(o)
            for v in o.values(): out += cites(v)
        elif isinstance(o, list):
            for v in o: out += cites(v)
        return out

    def fix(rec):
        for c in cites(rec):
            if hit(c) and c.get("grade") != a.to:
                c["gradeNote"] = f"原記 {c.get('grade')}；{a.why}"; c["grade"] = a.to
            if c.get("url") and not c.get("rawSha256"):
                rr = SF.latest(c["url"]); pp = SF.find(c["url"]) if not rr else None
                if rr or pp: c["rawSha256"] = rr["sha256"] if rr else pp.stem
    for t, (arr, idf, _) in MG.ARRAY_TARGETS.items():
        d = paths.load_json(D / t.split("#")[0])   # 「檔名#欄位」：同一個檔的第二個陣列
        if not d: continue
        rows = [r for r in d.get(arr, []) if isinstance(r, dict) and not r.get("retracted")]
        ids = collections.Counter(json.dumps(idf(r), ensure_ascii=False) for r in rows)
        for r in rows:
            cs = [c for c in cites(r) if hit(c) and c.get("grade") != a.to]
            if not cs: continue
            ident = idf(r); match = None
            if ids[json.dumps(ident, ensure_ascii=False)] > 1:
                # 同一識別有好幾筆：用地點名稱＋第一筆引文分出是哪一筆（merge._find 的 replacesMatch）
                match = {"placeAsInSource": r.get("placeAsInSource"), "citations[0].quote": MG._field(r, "citations[0].quote")}
                same = [x for x in rows if json.dumps(idf(x), ensure_ascii=False) == json.dumps(ident, ensure_ascii=False)
                        and all(MG._field(x, f) == v for f, v in match.items())]
                if len(same) != 1:
                    skipped.append({"target": t, "identity": ident, "why": "同一識別有兩筆以上，地點和第一筆引文也相同，分不出"}); continue
            rec = copy.deepcopy(r); fix(rec)
            cands.append({"cid": MG.make_cid("battle", B, t, rec, "change"), "target": t, "op": "change", "replaces": ident, **({"replacesMatch": match} if match else {}),
                          "gapId": None, "record": rec, "producerCheck": {"status": "regrade", "tool": "tools/battles/regrade.py"}, "note": a.why})
    for t in MG.DERIVED_TARGETS:   # 整個檔一筆的（name.json 等）：檔裡任何一處引文符合就交一筆整檔修改
        d = paths.load_json(D / t)
        if not d or not [c for c in cites(d) if hit(c) and c.get("grade") != a.to]: continue
        rec = copy.deepcopy(d); fix(rec)
        cands.append({"cid": MG.make_cid("battle", B, t, rec, "change"), "target": t, "op": "change", "replaces": [t],
                      "gapId": None, "record": rec, "producerCheck": {"status": "regrade", "tool": "tools/battles/regrade.py"}, "note": a.why})
    done = {t.split("#")[0] for t in MG.ARRAY_TARGETS} | set(MG.DERIVED_TARGETS)
    for p in sorted(D.glob("*.json")):
        if p.name in done: continue
        n = 0
        def walk(o):
            nonlocal n
            if isinstance(o, dict):
                for c in o.get("citations") or [] if isinstance(o.get("citations"), list) else []:
                    n += hit(c) and c.get("grade") != a.to
                for v in o.values(): walk(v)
            elif isinstance(o, list):
                for v in o: walk(v)
        walk(json.loads(p.read_text()))
        if n: other[p.name] = n
    C = stage / "candidates"; C.mkdir(parents=True, exist_ok=True)
    k = 1
    while (C / f"{TODAY}-text-regrade-{k:02d}.json").exists(): k += 1
    run_id = f"{TODAY}-text-regrade-{k:02d}"
    env = {"schema": MG.SCHEMA, "domain": "battle", "key": B, "stage": "text",
           "run": {"runId": run_id, "tool": "tools/battles/regrade.py", "model": None, "producedOn": TODAY, "reading": None, "usage": None,
                   "options": {"keys": sorted(keys), "urlPart": a.url_part, "to": a.to, "why": a.why}},
           "candidates": cands, "notFound": [], "rejected": [{"record": s_, "why": s_["why"]} for s_ in skipped]}
    (C / f"{run_id}.json").write_text(json.dumps(env, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{B}：修改候選 {len(cands)}（{dict(collections.Counter(c['target'] for c in cands))}）；跳過 {len(skipped)}；不在合併目標的檔 {dict(other)} → {C / (run_id + '.json')}")
    for s_ in skipped: print("   跳過", s_["target"], s_["identity"])


if __name__ == "__main__":
    main()
