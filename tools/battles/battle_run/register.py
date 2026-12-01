"""找來源段的最後一步：discover 找到、fetch 抓到原文的來源 → 來源登記候選（docs/candidate-format.md，stage＝source，
target＝source-registry；格式照 docs/source-registry.md）。2026-12-01（G9 盤點時補的缺口）。

- 只轉 fetch 成功（原文在共用快取、有雜湊）的網址；被擋、禁用、沒抓到的不登記。
- 登記簿已有同一代碼、或同一網址同一版本的，不再交。
- 欄位照 discover 交的填；discover 沒給的（例：舊檔沒有 version）留 null，不猜。合併工具會因格式不完整退件並寫明缺哪一欄。
- `work` 預設等於代碼（自成一份作品）；同一作品的其他版本要串起來，由 Tai 在合併時決定。
- 一律列給 Tai（新來源要 Tai 決定等級與家族，source-rules §2）。
"""
from __future__ import annotations

import datetime
import json
import sys
from pathlib import Path

from . import paths

FIELDS_FROM_DISCOVER = ("title", "publisher", "year", "edition", "grade", "gradeBasis", "family", "side", "license", "version")


def run(repo, battle, stage, informal=False):
    repo, stage = Path(repo), Path(stage)
    name = "sources-candidates-informal.json" if informal else "sources-candidates.json"
    doc = paths.load_json(stage / name)
    if not doc:
        raise SystemExit(f"沒有 {stage / name}，先跑 discover、fetch")
    sys.path.insert(0, str(repo / "tools")); sys.path.insert(0, str(repo / "tools" / "battles"))
    import source_fetch as SF  # noqa: E402
    import source_registry as SR  # noqa: E402
    import merge as MG  # noqa: E402
    today = datetime.date.today().isoformat()
    cands, skipped = [], []
    for s in doc.get("sources") or []:
        key = s.get("sourceKey")
        urls = s.get("urls") or ([s["url"]] if s.get("url") else [])
        got = [(u, SF.latest(u)) for u in urls]
        ok = [(u, r) for u, r in got if r]
        if not key or not ok:
            skipped.append({"sourceKey": key, "why": "原文沒抓到（不在共用快取）" if key else "沒有 sourceKey"}); continue
        if SR.get(key):
            skipped.append({"sourceKey": key, "why": "登記簿已有這個代碼"}); continue
        dup = [x["key"] for x in SR.by_url(ok[0][0]) if x.get("version") == s.get("version")]
        if dup:
            skipped.append({"sourceKey": key, "why": f"同一網址同一版本已登記為 {'、'.join(dup)}"}); continue
        a = s.get("authors")
        rec = {"key": key, "work": key, "authors": "; ".join(a) if isinstance(a, list) else a,
               **{k: s.get(k) for k in FIELDS_FROM_DISCOVER},
               "url": ok[0][0], "altUrls": [u for u, _ in ok[1:]], "archiveSnapshot": None, "manual": None,
               "rawSha256": sorted({r["sha256"] for _, r in ok}), "dbId": None, "registeredOn": today, "decision": None}
        if rec.get("year") is not None: rec["year"] = str(rec["year"])
        cands.append({"cid": MG.make_cid("battle", battle, "source-registry", rec, "add"), "target": "source-registry", "op": "add",
                      "replaces": None, "gapId": None, "record": rec,
                      "producerCheck": {"status": "fetched", "tool": "battle_run register", "familyBasis": s.get("familyBasis"), "covers": s.get("covers")},
                      "note": s.get("coversNote")})
    C = stage / "candidates"; C.mkdir(parents=True, exist_ok=True)
    n = 1
    while (C / f"{today}-source-{n:02d}.json").exists(): n += 1
    run_id = f"{today}-source-{n:02d}"
    env = {"schema": MG.SCHEMA, "domain": "battle", "key": battle, "stage": "source",
           "run": {"runId": run_id, "tool": "tools/battles/battle_run/cli.py register", "model": None, "producedOn": today, "reading": None,
                   "usage": None, "from": name, "informal": informal},
           "candidates": cands, "notFound": [], "rejected": [{"record": x, "why": x["why"]} for x in skipped]}
    paths.write_json(C / f"{run_id}.json", env)
    return {"runId": run_id, "candidates": len(cands), "skipped": len(skipped), "file": str(C / f"{run_id}.json")}
