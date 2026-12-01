"""一次性轉換：data/campaigns/<battle>.json 的示意箭頭（attack_arrows）與示意線（front_lines）→ schematic.json 候選。
G3（Tai 2026-11-30：階段、敘事、示意箭頭由戰役資料夾持有；data/campaigns/ 改由它產生）；§6b E3 示意圖形。

用法：python3 -I tools/battles/convert_schematic.py <battle> [--stage DIR]
寫  <stage>/candidates/<日期>-text-schematic-NN.json；不改 seed，之後走 merge.py（run.legacy，一律列給 Tai）。

格式照敦克爾克 schematic.json（schematic-shapes/1）：key, kind（arrow；front_lines 轉成 line：規劃線、停止線、分界線等，不是接觸線）, side, from, to（掛的階段起訖，含當天）, labelZh,
path[{place, lonlat, osm?}], citations, note?
- 引文：sources 裡 type 不是 gazetteer 的，轉成 seed 引文格式（convert_phases.cite：sourceKey 依網址對、轉錄本記 B、補 rawSha256）。
- gazetteer（OSM）來源：當作 path 端點的 osm 編號，不算引文。
- side：只在標籤明寫國別時填（德軍／日軍→axis；蘇軍／紅軍→soviet；波軍／國軍／中國軍→allied；front_lines 的 side 以 german_ 開頭→axis）；
  標籤沒寫國別時，查名冊 r1-units.json：標籤以某支部隊的 nameZh 開頭、且只對到同一方，就填那一方並記 sideBasis／operatorKey；
  其他留 null，不推測。
- verified 是舊的計算欄，不帶；可信程度由 crosscheck 判定。
"""
import argparse, datetime, json, re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools" / "battles")); sys.path.insert(0, str(REPO / "tools"))
sys.dont_write_bytecode = True
import merge as MG  # noqa: E402
import convert_phases as CP  # noqa: E402
from battle_run import paths  # noqa: E402

TODAY = datetime.date.today().isoformat()
SIDE_WORDS = [("德軍", "axis"), ("日軍", "axis"), ("蘇軍", "soviet"), ("紅軍", "soviet"), ("波軍", "allied"), ("國軍", "allied"), ("中國軍", "allied")]


def side_of(text):
    for w, s in SIDE_WORDS:
        if w in (text or ""): return s
    return "axis" if (text or "").startswith("german_") else None


def osm_refs(sources):
    out = []
    for s in sources or []:
        if s.get("type") == "gazetteer":
            m = re.search(r"openstreetmap\.org/(node|way|relation)/(\d+)", s.get("url") or "")
            if m: out.append({"type": m.group(1), "id": int(m.group(2))})
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("battle"); ap.add_argument("--stage")
    a = ap.parse_args()
    B = a.battle; D = REPO / "data/seed/battles" / B; stage = Path(a.stage or paths.default_stage_root() / B)
    src = paths.load_json(D / "sources.json", {}) or {}; sources = src.get("sources", src)
    camp = paths.load_json(REPO / "data/campaigns" / f"{B}.json") or {}
    recs, missing = [], []
    units = (paths.load_json(D / "r1-units.json", {}) or {}).get("units") or []

    def roster_side(r):
        if r["side"] or not r.get("labelZh"): return
        hit = [u for u in units if u.get("nameZh") and r["labelZh"].startswith(u["nameZh"])]
        if hit and len({u["side"] for u in hit}) == 1:
            best = max(hit, key=lambda u: len(u["nameZh"]))
            r["side"] = best["side"]; r["operatorKey"] = best["unitKey"]; r["sideBasis"] = f"名冊 r1-units.json {best['unitKey']}（{best['nameZh']}）"
    for p in camp.get("phases") or []:
        start, end = p["start_date"], CP.day_before(p["end_date"])
        for i, x in enumerate(p.get("attack_arrows") or [], 1):
            refs = osm_refs(x.get("sources"))
            path = [{"place": x.get("from"), "lonlat": x.get("from_lonlat")}, {"place": x.get("to"), "lonlat": x.get("to_lonlat")}]
            for k, ref in enumerate(refs[:2]): path[k]["osm"] = ref
            r = {"key": f"{B}_p{p['seq']}_arrow{i}", "kind": "arrow", "side": side_of(x.get("unit")), "from": start, "to": end,
                 "labelZh": x.get("unit"), "path": path,
                 "citations": [CP.cite(c, sources, missing) for c in x.get("sources") or [] if c.get("type") != "gazetteer"]}
            if x.get("note"): r["note"] = x["note"]
            roster_side(r); recs.append(r)
        for i, x in enumerate(p.get("front_lines") or [], 1):
            refs = osm_refs(x.get("sources"))
            path = [{"place": n, "lonlat": ll} for n, ll in zip(x.get("vertices") or [], x.get("polyline_lonlat") or [])]
            for k, ref in enumerate(refs[:len(path)]): path[k]["osm"] = ref
            # front_lines 多半不是接觸線（規劃包圍線、停止線、分界線），種類記 line，不當前線用（2026-12-01 更正：原本誤記 front）
            r = {"key": f"{B}_p{p['seq']}_line{i}", "kind": "line", "side": side_of(x.get("side")), "lineLabel": x.get("side"),
                 "from": start, "to": end, "labelZh": x.get("geometry_note"), "path": path, "precision": x.get("precision"),
                 "citations": [CP.cite(c, sources, missing) for c in x.get("sources") or [] if c.get("type") != "gazetteer"]}
            recs.append(r)
    cands = [{"cid": MG.make_cid("battle", B, "schematic.json", r, "add"), "target": "schematic.json", "op": "add", "replaces": None, "gapId": None,
              "record": r, "producerCheck": {"status": "converted", "tool": "tools/battles/convert_schematic.py"}, "note": None} for r in recs]
    C = stage / "candidates"; C.mkdir(parents=True, exist_ok=True)
    n = 1
    while (C / f"{TODAY}-text-schematic-{n:02d}.json").exists(): n += 1
    run_id = f"{TODAY}-text-schematic-{n:02d}"
    env = {"schema": MG.SCHEMA, "domain": "battle", "key": B, "stage": "text",
           "run": {"runId": run_id, "tool": "tools/battles/convert_schematic.py", "model": None, "producedOn": TODAY, "reading": None, "usage": None, "legacy": True},
           "candidates": cands, "notFound": [], "rejected": []}
    paths.write_json(C / f"{run_id}.json", env)
    print(f"{B}：示意圖形 {len(recs)}（箭頭 {sum(r['kind'] == 'arrow' for r in recs)}、線 {sum(r['kind'] == 'line' for r in recs)}）、side 未判 {sum(r['side'] is None for r in recs)}、"
          f"沒有原文雜湊或 sourceKey {len(missing)} → {C / (run_id + '.json')}")
    for m in missing[:8]: print("  ", m)


if __name__ == "__main__":
    main()
