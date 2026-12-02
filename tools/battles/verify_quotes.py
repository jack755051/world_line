"""戰役資料引文逐字自檢（可重跑；Tai 2026-11-13 13:39 流程修正第 1 項）。

用法：python3 -I tools/battles/verify_quotes.py <battle>            # 只檢查，寫報告

範圍：data/seed/battles/<battle>/ 下所有 *.json 中帶 quote 與 url 的引文物件（含 leads；leads 不影響事實）。
做法：依 url 抓原文（HTML 去標籤；PDF 用 pdftotext），以 utf-8 與 cp1252 兩種解碼（宣告 gb2312／gbk／gb18030 的另加 gb18030）；
      比對照 docs/source-rules.md §2b：NFC、引號破折號統一、連續空白視為一個空白、PDF 換行連字號接回；
      不可跨頁；超過 80 字判失敗（2026-11-30 起；以前會去除所有空白、另有寬鬆的去連字號比對，超過 80 字只標記）。
結果：quoteCheck = {"status": "verbatim"|"verbatim-pdf-hyphen"|"failed"|"fetch_error", "checkedOn", "tool"}。
      （--apply 已於 2026-11-30 拿掉：不寫回 seed；crosscheck 與匯入程式讀本報告的 checked。）
快取：.dev/battle-cache/（不進版控）。不用 curl -k；同站請求間隔 ≥ 1 秒。
報告：data/seed/battles/<battle>/checks/quote-check.json
"""
import datetime, hashlib, html, json, re, subprocess, sys, time, unicodedata, urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
UA = "WorldLine-research/0.1"
CACHE = REPO / ".dev" / "battle-cache"
TODAY = datetime.date.today().isoformat()
sys.path.insert(0, str(REPO / "tools"))
from source_policy import BANNED_HOSTS as BANNED  # 全專案唯一清單：data/source-policy.json
_last = {}


def fetch(url):
    """取得原文要比對的文字 (texts, is_pdf)。抓取與快取一律經共用的 tools/source_fetch.py（§2a；2026-11-30）：
    已在快取（含舊的 .dev/battle-cache 等）就不重抓；被擋、禁用網域、出錯都丟例外，由呼叫端記為 fetch_error。"""
    import source_fetch as SF
    r = SF.get(url, who="tools/battles/verify_quotes.py")
    if r["status"] not in ("cached", "fetched"):
        raise RuntimeError(f"{r['status']}：{r.get('why') or ''}")
    return extract_texts(r["path"], url, txt_dir=SF.STORE / "text")


def extract_texts(raw_p, url, txt_dir=None):
    """從已存檔的原文取出要比對的文字：(texts, is_pdf)。不連網。
    PDF 的 pdftotext 結果放在 txt_dir（預設與原文同一個資料夾），已有就不重跑。合併工具也用這個函式（2026-11-30）。"""
    raw_p = Path(raw_p); key = raw_p.name[:-4] if raw_p.name.endswith(".raw") else raw_p.stem
    txt_dir = Path(txt_dir) if txt_dir else raw_p.parent
    raw = raw_p.read_bytes()
    if raw[:5] == b"%PDF-":
        outs = []
        for mode in ("", "-layout"):  # 公報雙欄：預設閱讀順序與 -layout 兩種都試
            txt_p = raw_p.parent / (key + (mode or "-flow") + ".txt")
            if not txt_p.exists():
                txt_p = txt_dir / txt_p.name
                if not txt_p.exists():
                    txt_dir.mkdir(parents=True, exist_ok=True)
                    subprocess.run(["pdftotext"] + ([mode] if mode else []) + [str(raw_p), str(txt_p)], check=True, stderr=subprocess.DEVNULL)   # PDF 結構警告不影響抽出的文字
            outs.append(txt_p.read_text(errors="replace"))
        return outs, True
    out = []
    u = url.split("?")[0].lower()
    # 掃描的 OCR 文字層（archive.org 的 _djvu.txt）：§2b 比照 PDF 接回換行斷字（Tai 2026-12-01「依照建議」，source-rules commit 11a25624）
    ocr = u.endswith("_djvu.txt") or ("archive.org/" in u and u.endswith(".txt"))
    encs = ["utf-8", "cp1252"]
    # 宣告 gb2312／gbk／gb18030 的中文網頁（例：marxists.org 中文庫）用 gb18030 解（gb18030 涵蓋前兩者；Tai 2026-12-02「依照建議執行」）
    if re.search(rb"charset\s*=\s*[\"']?\s*(gb2312|gbk|gb18030)", raw[:4096], re.I):
        encs.append("gb18030")
    for enc in encs:
        t = raw.decode(enc, "replace")
        if u.endswith(".txt"):   # 純文字檔（例：archive.org 的 OCR 文字）：零散的 < > 不是標籤，不去標籤
            out.append(t); continue
        t = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", t)
        t = re.sub(INLINE_TAG, "", t)   # 行內標籤（<i>、<b>、<a>…）直接拿掉，不插空白，免得「<i>X</i>,」變成「X ,」
        out.append(html.unescape(re.sub(r"<[^>]+>", " ", t)))
    return out, ocr   # 第二個值＝要不要接回換行斷字（PDF、掃描 OCR 文字層）


# 逐字核對的正規化：照 docs/source-rules.md §2b（2026-11-29），所有核對程式同一套。T6，2026-11-30。
#   只做：NFC；彎引號、破折號、不換行空格、軟連字號統一；PDF 換行斷開的連字號接回；連續空白與換行視為一個空白；緊鄰中日韓文字的空白不計。
#   其他照原文（不改大小寫、不刪標點）。引文不可跨頁；超過 80 個 NFC 字元判失敗。
TR = str.maketrans({"’": "'", "‘": "'", "“": '"', "”": '"', "„": '"', "–": "-", "—": "-", "\u00a0": " ", "\u00ad": ""})
INLINE_TAG = r"(?i)</?(?:a|abbr|b|cite|em|font|i|small|span|strong|sub|sup|u)(?:\s[^>]*)?>"
PAGE_BREAK = re.compile(r"\f|--\s*\d+\s*--")   # PDF 換頁；HyperWar 轉錄本的頁碼標記
MAX_LEN = 80
CJK = "\u3000-\u303f\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uff00-\uffef\uac00-\ud7af"
CJK_SPACE = re.compile(rf"(?<=[{CJK}]) | (?=[{CJK}])")   # 中日韓文字與任何字元之間的空白（PDF 排版插入的）


def norm(s, pdf=False):
    s = unicodedata.normalize("NFC", s).translate(TR)
    if pdf:
        s = re.sub(r"([^\W\d_])-[ \t]*\n[ \t]*([^\W\d_])", r"\1\2", s)   # PDF 換行斷開的連字號接回原字；兩邊都是字母才接（年份範圍「1924-／1925」不接，2026-12-01 生平 session 回報）
    s = re.sub(r"\s+", " ", s).strip()
    return CJK_SPACE.sub("", s)   # 緊鄰中日韓文字的空白不計（§2b，Tai 2026-11-30「好」）


def pages(t):
    return PAGE_BREAK.split(t)


def check_quote(quote, texts, is_pdf):
    """§2b 逐字核對一筆引文：回傳 (status, why)。status 為 verbatim 或 failed。合併工具也用這個函式。"""
    n = len(unicodedata.normalize("NFC", quote).strip())
    if n > MAX_LEN:
        return "failed", f"引文 {n} 字，超過 {MAX_LEN} 字（§2b）"
    q = norm(quote)
    if any(q in norm(pg, is_pdf) for t in texts for pg in pages(t)):
        return "verbatim", None
    if any(q in norm(t, is_pdf) for t in texts):
        return "failed", "引文跨頁（§2b）"
    return "failed", "原文找不到逐字相同字串"


def quote_sha(q):
    """引文的識別雜湊（NFC 後的 SHA-256 前 16 碼）；crosscheck 用同一個算法查報告。"""
    return hashlib.sha256(unicodedata.normalize("NFC", q).encode()).hexdigest()[:16]


def cites(o, path=""):
    if isinstance(o, dict):
        if isinstance(o.get("quote"), str) and o.get("quote").strip():
            yield path, o
        for k, v in o.items():
            yield from cites(v, path + "." + k)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from cites(v, path + "[%d]" % i)


def main():
    battle = sys.argv[1]
    if "--apply" in sys.argv:
        raise SystemExit("--apply 已拿掉（2026-11-30，工具整合第 4 步；DATA-WORKFLOW 第 2 節）：自檢只寫報告，不寫回 seed。")
    D = REPO / "data" / "seed" / "battles" / battle
    files = sorted(p for p in D.glob("*.json"))
    rows, docs, qc = [], {}, {}
    for f in files:
        d = json.loads(f.read_text()); docs[f] = d
        for path, c in list(cites(d)):
            url = (c.get("url") or "").split("#")[0]
            r = {"file": f.name, "path": path, "url": url, "locator": c.get("locator"), "quote": c["quote"], "isLead": ".leads" in path}
            if not url:
                r["status"] = "fetch_error"; r["why"] = "無 url"
            elif any(b in url for b in BANNED):
                r["status"] = "failed"; r["why"] = "禁用網域"
            else:
                try:
                    texts, is_pdf = fetch(url)
                    st, why = check_quote(c["quote"], texts, is_pdf)
                    r["status"] = st
                    if why: r["why"] = why
                    n = len(unicodedata.normalize("NFC", c["quote"]).strip())
                    if n > MAX_LEN: r["long"] = n
                except Exception as e:
                    r["status"] = "fetch_error"; r["why"] = str(e)[:120]
            rows.append(r)
            qc[id(c)] = r
    from collections import Counter
    summ = {"battle": battle, "checkedOn": TODAY, "total": len(rows), "byStatus": dict(Counter(r["status"] for r in rows)),
            "facts": dict(Counter(r["status"] for r in rows if not r["isLead"])), "over80": sum(1 for r in rows if r.get("long")),
            "byFile": {f.name: dict(Counter(r["status"] for r in rows if r["file"] == f.name)) for f in files if any(r["file"] == f.name for r in rows)}}
    (D / "checks").mkdir(exist_ok=True)
    # checked：每筆引文的核對結果（含通過者），以 url＋引文雜湊為鍵，讓 crosscheck 不靠 seed 的 quoteCheck 欄也能判定（T5，2026-11-30）
    checked = [{"url": r["url"], "quoteSha": quote_sha(r["quote"]), "status": r["status"], "file": r["file"], "path": r["path"]} for r in rows]
    (D / "checks" / "quote-check.json").write_text(json.dumps({"summary": summ, "failures": [r for r in rows if r["status"] not in ("verbatim",)], "checked": checked},
                                                             ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(summ, ensure_ascii=False, indent=1))
    sys.exit(0 if summ["facts"].get("failed", 0) + summ["facts"].get("fetch_error", 0) == 0 else 1)


if __name__ == "__main__":
    main()
