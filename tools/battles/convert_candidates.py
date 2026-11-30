"""一次性轉換：把 battle_run verify 的舊候選檔轉成 wl-candidates/1（docs/candidate-format.md 第 7 節，Tai 2026-11-30）。

用法：python3 -I tools/battles/convert_candidates.py <staging 資料夾> <battle> [--run-id ID]
  讀 <staging>/r3-candidates.json、r4-text-vertex-candidates.json、r5r6-date-candidates.json、r7-candidates.json，
  寫 <staging>/candidates/<runId>.json（預設 runId＝<今天>-text-legacy-01；已存在就停，不覆寫）。
只轉格式，不下判斷：
  - 去掉 staging 專用欄位；引文去掉 snippet、quoteCheck、verifyFail（核對由合併工具重跑）。
  - 引文補 rawSha256：用快取裡這個網址的原文算；找不到就不補（合併時會退件，§2a）。
  - R3、R4 是新紀錄：op＝add。R5／R6／R7 舊流程是「補既有紀錄的某個欄位」：op＝change，replaces 指向既有紀錄，一律列給 Tai。
  - run.legacy＝true：合併工具不自動合併，全部列給 Tai（當時的人工判讀與裁示不在舊候選檔裡）。
不改 repo、不連網。
"""
import datetime, json, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools" / "battles"))
import merge as M  # noqa: E402
from battle_run import paths  # noqa: E402

STAGING_ONLY = {"gapId", "staging", "type", "verify", "verifyWarn", "reusesExistingCitation", "placeOsmNeeded", "placeOsmBy", "taiRuling"}
CITE_DROP = {"snippet", "quoteCheck", "verifyFail"}
FILES = [  # (舊檔, 類型 → (target, op))
    ("r3-candidates.json", {"R3": ("r3-unit-positions.json", "add")}),
    ("r4-text-vertex-candidates.json", {"R4": (None, "add")}),
    ("r5r6-date-candidates.json", {"R5": ("r5-engagements.json", "change"), "R6": ("r6-site-control.json", "change")}),
    ("r7-candidates.json", {"R7": ("r7-commanders.json", "change")}),
]


def r4_target_for(battle):
    D = REPO / "data/seed/battles" / battle
    return "r4-text-fronts.json" if (D / "r4-text-fronts.json").exists() else "r4-text-vertices.json"


def to_candidate(battle, c, stage, r4_target):
    """一筆 battle_run 舊格式候選 → wl-candidates/1 的一筆。回傳 (candidate 或 None, 沒補到雜湊的引文數)。battle_run verify 也用這個函式。"""
    types = {"R3": ("r3-unit-positions.json", "add"), "R4": (r4_target, "add"), "R5": ("r5-engagements.json", "change"),
             "R6": ("r6-site-control.json", "change"), "R7": ("r7-commanders.json", "change")}
    t = c.get("type") or (c.get("gapId") or "")[:2].upper()
    if t not in types:
        return None, 0
    target, op = types[t]
    rec = {k: v for k, v in c.items() if k not in STAGING_ONLY and k not in ("verifyNote",)}
    rec["citations"] = [dict(x) for x in rec.get("citations") or []]
    missing = 0
    for cit in rec["citations"]:
        for k in CITE_DROP: cit.pop(k, None)
        cit.pop("reusesExistingCitation", None)
        raw = paths.find_raw(cit.get("url", ""), REPO, battle, stage)
        if raw: cit["rawSha256"] = M.raw_sha(raw)
        else: missing += 1
    v = c.get("verify")
    return {"cid": M.make_cid("battle", battle, target, rec), "target": target, "op": op,
            "replaces": M.identity(target, rec) if op == "change" else None, "gapId": c.get("gapId"), "record": rec,
            "producerCheck": {"status": v.get("status") if isinstance(v, dict) else v, "why": (v or {}).get("why") if isinstance(v, dict) else None, "tool": "battle_run verify"},
            "note": c.get("note")}, missing


def main():
    stage, battle = Path(sys.argv[1]).expanduser(), sys.argv[2]
    run_id = sys.argv[sys.argv.index("--run-id") + 1] if "--run-id" in sys.argv else f"{datetime.date.today().isoformat()}-text-legacy-01"
    r4_target = r4_target_for(battle)
    out = stage / "candidates" / f"{run_id}.json"
    if out.exists():
        raise SystemExit(f"已存在，不覆寫：{out}")
    cands, missing_raw = [], 0
    for fn, _types in FILES:
        p = stage / fn
        if not p.exists(): continue
        for c in json.loads(p.read_text())["candidates"]:
            cand, miss = to_candidate(battle, c, stage, r4_target)
            missing_raw += miss
            if cand:
                cand["producerCheck"]["tool"] = "battle_run verify（舊格式轉換）"
                cands.append(cand)
    env = {"schema": M.SCHEMA, "domain": "battle", "key": battle, "stage": "text",
           "run": {"runId": run_id, "tool": "tools/battles/convert_candidates.py", "model": None, "producedOn": datetime.date.today().isoformat(), "reading": None,
                   "convertedFrom": str(stage), "legacy": True},
           "candidates": cands, "notFound": [], "rejected": []}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(env, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{battle}：轉換 {len(cands)} 筆 → {out}；找不到原文、沒補雜湊的引文 {missing_raw} 筆")


if __name__ == "__main__":
    main()
