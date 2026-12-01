"""事件類：OCR 來源的頁碼（archive.org）。不連網，只讀共用快取。

archive.org 的 _djvu.txt 沒有換頁符；同一項目另有：
  _hocr_searchtext.txt.gz   全文（同一次 OCR）
  _hocr_pageindex.json.gz   每一張掃描頁在 searchtext 的起迄位置
  _page_numbers.json        每一張掃描頁印的頁碼（archive.org 自動辨識，可能空白）
_page_numbers 空白時：取每張掃描頁頭尾印的數字，前後 5 張投票「掃描頁序號 − 頁碼」的差，至少 3 張一致才採用。
做法：引文與 searchtext 都只留英數字、轉小寫（斷行連字號、空白差異都消掉），找出引文落在哪一張掃描頁。
逐字核對仍照舊用 _djvu.txt（§2b）；這裡只負責頁碼與「有沒有跨頁」。
"""
import bisect, gzip, json, re, unicodedata
from pathlib import Path

from . import texts as T

_cache = {}


def _base(raw_url):
    return raw_url[:-len("_djvu.txt")] if raw_url.endswith("_djvu.txt") else None


def _load(raw_url):
    if raw_url in _cache:
        return _cache[raw_url]
    b, res = _base(raw_url), None
    if b:
        got = {s: T.F.get(b + s, network=False) for s in ("_hocr_searchtext.txt.gz", "_hocr_pageindex.json.gz", "_page_numbers.json")}
        if all(r["status"] == "cached" for r in got.values()):
            rd = lambda s: Path(got[s]["path"]).read_bytes()  # noqa: E731
            st = gzip.decompress(rd("_hocr_searchtext.txt.gz")).decode("utf-8", errors="replace")
            pi = json.loads(gzip.decompress(rd("_hocr_pageindex.json.gz")))
            pn = json.loads(rd("_page_numbers.json")).get("pages", [])
            chars, starts, edge, n = [], [], [], 0
            for leaf, (a, z, *_) in enumerate(pi):
                starts.append(n)
                chars.append(_key(st[a:z]))
                n += len(chars[-1])
                lines = [x.strip() for x in st[a:z].strip().splitlines() if x.strip()]
                edge.append({int(x) for x in lines[:1] + lines[-1:] if x.isdigit()})
            printed = [p.get("pageNumber") or None for p in pn] if len(pn) == len(pi) else [None] * len(pi)
            printed = [p or _vote(edge, i) for i, p in enumerate(printed)]
            res = ("".join(chars), starts, printed)
    _cache[raw_url] = res
    return res


def _vote(edge, i):
    votes = {}
    for j in range(max(0, i - 5), min(len(edge), i + 6)):
        for v in edge[j]:
            votes[j - v] = votes.get(j - v, 0) + 1
    if not votes:
        return None
    off, c = max(votes.items(), key=lambda kv: kv[1])
    return str(i - off) if c >= 3 and i - off > 0 else None


def _key(s):
    return re.sub(r"[^0-9a-z]", "", unicodedata.normalize("NFKD", s).lower())


def locate(raw_url, quote):
    """{'leaf': 掃描頁序號(1 起), 'page': 印的頁碼或 None, 'cross': 是否跨頁} 或 None（沒有頁索引或找不到）。"""
    d = _load(raw_url)
    k = _key(quote)
    if not d or len(k) < 12:
        return None
    full, starts, printed = d
    i = full.find(k)
    if i < 0:
        return None
    a = bisect.bisect_right(starts, i) - 1
    z = bisect.bisect_right(starts, i + len(k) - 1) - 1
    return {"leaf": a + 1, "page": printed[a], "cross": a != z}


def locator(raw_url, quote):
    """'p. 21'／'scan leaf 37'；跨頁或找不到回 None。"""
    r = locate(raw_url, quote)
    if not r or r["cross"]:
        return None
    return f"p. {r['page']}" if r["page"] else f"scan leaf {r['leaf']}"
