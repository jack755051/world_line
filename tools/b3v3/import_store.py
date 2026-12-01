#!/usr/bin/env python3
"""把 B3 v3 各批次已存的原文接進全專案共用快取 ~/wl-source-cache/store（docs/source-rules.md §2a；2026-12-01）。

網址從 research.json 的 sources[sourceKey].url 取；原文檔照 rawmap.json（sourceKey → 檔名）。
有原始檔（<key>.pdf／.html／.json）就接原始檔，只有抽出的 .txt 就接 .txt（index 記 textOnly）。
不搬、不刪：硬連結（不同硬碟才複製），index.jsonl 只新增；同網址同內容已在 index 就略過。
用法：python3 -I tools/b3v3/import_store.py [--apply]
"""
import json, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
import source_fetch as SF  # noqa: E402

V3 = REPO / "data/seed/leaders/b3-trial/full/v3"


def main():
    apply = "--apply" in sys.argv
    have = {(r.get("url"), r.get("sha256")) for rs in SF.index().values() for r in rs}
    st = {"batches": 0, "entries": 0, "noUrl": 0, "missingFile": 0, "original": 0, "textOnly": 0, "already": 0, "added": 0}
    for rp in sorted(V3.glob("batch*/research.json")):
        d = json.loads(rp.read_text(encoding="utf-8"))
        mp = rp.parent / "rawmap.json"
        if not mp.exists() or not d.get("rawDir"):
            continue
        st["batches"] += 1
        raw_dir = Path(d["rawDir"])
        for key, fn in json.loads(mp.read_text(encoding="utf-8")).items():
            st["entries"] += 1
            url = ((d.get("sources") or {}).get(key) or {}).get("url")
            if not url:
                st["noUrl"] += 1; continue
            txt = raw_dir / fn
            orig = next((raw_dir / f"{Path(fn).stem}.{e}" for e in ("pdf", "html", "json", "bin") if (raw_dir / f"{Path(fn).stem}.{e}").is_file()), None)
            src = orig or (txt if txt.is_file() else None)
            if src is None:
                st["missingFile"] += 1; continue
            st["original" if orig else "textOnly"] += 1
            sha = SF.sha_file(src)
            if (SF.canon(url), sha) in have:
                st["already"] += 1; continue
            st["added"] += 1
            if apply:
                SF._link_in(src)
                SF._append({"url": SF.canon(url), "sha256": sha, "fetchedAt": None, "status": "imported", "origin": str(src),
                            "sourceKey": key, "batch": rp.parent.name, "textOnly": orig is None, "recordedAt": SF.now()})
            have.add((SF.canon(url), sha))
    print(json.dumps({**st, "mode": "apply" if apply else "dry"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
