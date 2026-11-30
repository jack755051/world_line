"""戰役資料引文逐字自檢（可重跑；Tai 2026-11-13 13:39 流程修正第 1 項）。

用法：python3 -I tools/battles/verify_quotes.py <battle>            # 只檢查，寫報告
      python3 -I tools/battles/verify_quotes.py <battle> --apply    # 另把結果寫回各檔（quoteCheck 欄）、失敗者降級並記入 gaps.json

範圍：data/seed/battles/<battle>/ 下所有 *.json 中帶 quote 與 url 的引文物件（含 leads；leads 不影響事實）。
做法：依 url 抓原文（HTML 去標籤；PDF 用 pdftotext），以 utf-8 與 cp1252 兩種解碼；
      比對照 docs/source-rules.md §2b：NFC、引號破折號統一、連續空白視為一個空白、PDF 換行連字號接回；
      不可跨頁；超過 80 字判失敗（2026-11-30 起；以前會去除所有空白、另有寬鬆的去連字號比對，超過 80 字只標記）。
結果：quoteCheck = {"status": "verbatim"|"verbatim-pdf-hyphen"|"failed"|"fetch_error", "checkedOn", "tool"}。
      --apply 時 failed／fetch_error 的引文：grade 原值移到 gradeBeforeCheck、grade 改 null（不得當事實用），並在 gaps.json 追加一條。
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
    CACHE.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha256(url.encode()).hexdigest()[:24]
    raw_p = CACHE / (key + ".raw")
    if not raw_p.exists():
        host = url.split("/")[2]
        wait = 1.1 - (time.time() - _last.get(host, 0))
        if wait > 0: time.sleep(wait)
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        raw_p.write_bytes(urllib.request.urlopen(req, timeout=60).read()); _last[host] = time.time()
    return extract_texts(raw_p, url)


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
                    subprocess.run(["pdftotext"] + ([mode] if mode else []) + [str(raw_p), str(txt_p)], check=True)
            outs.append(txt_p.read_text(errors="replace"))
        return outs, True
    out = []
    for enc in ("utf-8", "cp1252"):
        t = raw.decode(enc, "replace")
        if url.split("?")[0].lower().endswith(".txt"):   # 純文字檔（例：archive.org 的 OCR 文字）：零散的 < > 不是標籤，不去標籤
            out.append(t); continue
        t = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", t)
        t = re.sub(INLINE_TAG, "", t)   # 行內標籤（<i>、<b>、<a>…）直接拿掉，不插空白，免得「<i>X</i>,」變成「X ,」
        out.append(html.unescape(re.sub(r"<[^>]+>", " ", t)))
    return out, False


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
        s = re.sub(r"(\w)-[ \t]*\n[ \t]*(\w)", r"\1\2", s)   # PDF 換行斷開的連字號接回原字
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
    battle = sys.argv[1]; apply = "--apply" in sys.argv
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
    newgaps = []
    for f, d in docs.items():
        for path, c in list(cites(d)):
            r = qc.get(id(c))
            if not (apply and r): continue
            c["quoteCheck"] = {"status": r["status"], "checkedOn": TODAY, "tool": "tools/battles/verify_quotes.py"}
            if r["status"] in ("failed", "fetch_error"):
                if c.get("grade") is not None:
                    c["gradeBeforeCheck"] = c["grade"]; c["grade"] = None
                newgaps.append({"target": f"quote:{f.name}{path}", "kind": "quote_check_failed", "note": f"引文自檢未通過（{r.get('why')}）：{r['quote'][:60]}", "checkedOn": TODAY})
        if apply:
            f.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    if apply and newgaps:
        G = D / "gaps.json"; g = json.loads(G.read_text())
        known = {x.get("target") for x in g["gaps"]}
        g["gaps"] += [x for x in newgaps if x["target"] not in known]
        G.write_text(json.dumps(g, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(summ, ensure_ascii=False, indent=1))
    sys.exit(0 if summ["facts"].get("failed", 0) + summ["facts"].get("fetch_error", 0) == 0 else 1)


if __name__ == "__main__":
    main()
