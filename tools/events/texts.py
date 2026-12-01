"""事件類：從共用快取取原文文字、逐字核對（source-rules §2a、§2b）。不連網。

- 原文一律經 tools/source_fetch.py 的共用快取（附 SHA-256）。
- 核對用共用的 tools/battles/verify_quotes.check_quote；OCR／PDF 判斷用它的 extract_texts（§2b 斷行連字號）。
- FRUS 的 TEI XML 可指定文件 id（d7 等）：只取那一件，<pb/> 換成換頁符做跨頁檢查。
來源代碼 → 原文網址：先查主體資料夾的 source-map.json（登記簿合併前的過渡），之後改查 data/source-registry.jsonl。
"""
import json, re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
for p in (REPO / "tools", REPO / "tools" / "battles"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import source_fetch as F  # noqa: E402
import verify_quotes as V  # noqa: E402

_TAGS = re.compile(r"(?i)</?(?:hi|persName|placeName|orgName|gloss|date|ref|term|rs)(?:\s[^>]*)?>")
_cache = {}


def source_map(subject_dir):
    return json.loads((Path(subject_dir) / "source-map.json").read_text(encoding="utf-8"))


def frus_doc(t, doc):
    m = re.search(r'<div[^>]*xml:id="%s"[^>]*>' % re.escape(doc), t)
    if not m:
        raise KeyError(f"FRUS 文件 {doc} 不在這一卷")
    n = re.search(r'<div[^>]*type="document"', t[m.end():])
    t = t[m.start(): m.end() + (n.start() if n else len(t) - m.end())]
    t = re.sub(r"<pb\b[^>]*/>", "\f", t)
    t = _TAGS.sub("", t)
    t = re.sub(V.INLINE_TAG, "", t)
    return re.sub(r"<[^>]+>", " ", t)


def texts(raw_url, doc=None):
    """(文字清單, is_pdf)。快取沒有就丟 FileNotFoundError。"""
    k = (raw_url, doc)
    if k not in _cache:
        r = F.get(raw_url, network=False)
        if r["status"] != "cached":
            raise FileNotFoundError(f"共用快取沒有原文：{raw_url}（先跑 python3 -I tools/source_fetch.py get <網址>）")
        if doc:
            _cache[k] = ([frus_doc(Path(r["path"]).read_text(encoding="utf-8", errors="replace"), doc)], False)
        else:
            _cache[k] = V.extract_texts(r["path"], raw_url, txt_dir=F.STORE / "text")
    return _cache[k]


def check(quote, raw_url, doc=None):
    """(status, why)：status 為 verbatim 或 failed（照 §2b）。"""
    ts, is_pdf = texts(raw_url, doc)
    return V.check_quote(quote, ts, is_pdf)


def raw_sha(raw_url):
    r = F.get(raw_url, network=False)
    return r.get("sha256")
