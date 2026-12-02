"""事件類：從共用快取取原文文字、逐字核對（source-rules §2a、§2b）。不連網。

- 原文一律經 tools/source_fetch.py 的共用快取（附 SHA-256）。
- 核對用共用的 tools/battles/verify_quotes.check_quote；OCR／PDF 判斷用它的 extract_texts（§2b 斷行連字號）。
- FRUS 的 TEI XML 可指定文件 id（d7 等）：只取那一件，<pb/> 換成換頁符做跨頁檢查。
- 一套書（source-map 有 docs）：url_for(來源, docId) 取那份文件的網址。
  《總統蔣公大事長編初稿》（ccfd.org.tw 查詢介面，JSONP）：docId＝日期，只取那一天的條目。
  中文 HTML 宣告 gb2312／gbk 的（marxists.org 中文庫）：用 gb18030 解碼；共用 extract_texts 只試 utf-8、cp1252，這裡自己解，不改共用工具。
來源代碼 → 原文網址：先查主體資料夾的 source-map.json（登記簿合併前的過渡），之後改查 data/source-registry.jsonl。
"""
import html, json, re, sys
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


def url_for(entry, doc=None):
    """source-map 的一筆 → 原文網址（一套書就查 docs）。"""
    if entry.get("docs"):
        return entry["docs"][doc]["url"]
    return entry["rawUrl"]


def _jsonp(raw):
    t = raw.decode("utf-8", "replace").lstrip("\ufeff")
    t = t[t.find("(") + 1: t.rfind(")")]
    try:
        return json.loads(t)
    except ValueError:   # 該站 story 裡的 <img href="p3-91"> 沒跳脫引號（2026-12-02 卷3 90-91頁）：只補跳脫，不改內容
        return json.loads(re.sub(r'(<img\s+href=)"([^"\\]*)"', r'\1\\"\2\\"', t))


def ccfd_head(raw):
    return _jsonp(raw)[0]


def ccfd_rows(raw):
    return _jsonp(raw)[1:]


def ccfd_date(sun):
    m = re.match(r"(\d{4})年(\d{1,2})月(\d{1,2})日", sun or "")
    return f"{int(m.group(1)):04d}-{int(m.group(2)):02d}-{int(m.group(3)):02d}" if m else None


def decode_html(raw):
    m = re.search(rb"charset=['\"]?([\w-]+)", raw[:3000])
    enc = (m.group(1).decode().lower() if m else "utf-8")
    return raw.decode("gb18030" if enc in ("gb2312", "gbk", "gb18030") else "cp950" if enc == "big5" else enc, "replace")


def _strip(t):
    t = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", t)
    t = re.sub(V.INLINE_TAG, "", t)
    return html.unescape(re.sub(r"<[^>]+>", " ", t))


def texts(raw_url, doc=None):
    """(文字清單, is_pdf)。快取沒有就丟 FileNotFoundError。"""
    k = (raw_url, doc)
    if k not in _cache:
        r = F.get(raw_url, network=False)
        if r["status"] != "cached":
            raise FileNotFoundError(f"共用快取沒有原文：{raw_url}（先跑 python3 -I tools/source_fetch.py get <網址>）")
        raw = Path(r["path"]).read_bytes()
        if "ccfd.org.tw" in raw_url:
            rows = [x for x in ccfd_rows(raw) if ccfd_date(x["sunTime"]) == doc] if doc else ccfd_rows(raw)
            if not rows:
                raise KeyError(f"大事長編這一頁沒有 {doc}")
            _cache[k] = (["\n".join(_strip(x["story"]) for x in rows)], False)
        elif re.search(rb"charset=['\"]?(gb2312|gbk|gb18030)", raw[:3000], re.I):
            _cache[k] = ([_strip(decode_html(raw))], False)
        elif doc and raw_url.endswith(".xml"):
            _cache[k] = ([frus_doc(raw.decode("utf-8", "replace"), doc)], False)
        else:
            _cache[k] = V.extract_texts(r["path"], raw_url, txt_dir=F.STORE / "text")
    return _cache[k]


def locator(entry, doc, page):
    """引文位置：FRUS「Doc. N, p. P」、大事長編「卷1 153-154頁（1927-04-12 條）」、文件選集「第7冊〈標題〉」。"""
    kind = entry.get("kind")
    if kind == "ccfd-jks":
        return f"{page or '（頁碼缺）'}（{doc} 條）"
    if kind == "marxists-ccp":
        v = doc.split("/")[0]
        return f"第{int(v)}冊〈{entry['docs'][doc]['title']}〉"
    if doc:
        return f"Doc. {doc[1:]}" + (f", p. {page}" if page else "")
    return None


def check(quote, raw_url, doc=None):
    """(status, why)：status 為 verbatim 或 failed（照 §2b）。"""
    ts, is_pdf = texts(raw_url, doc)
    return V.check_quote(quote, ts, is_pdf)


def raw_sha(raw_url):
    r = F.get(raw_url, network=False)
    return r.get("sha256")
