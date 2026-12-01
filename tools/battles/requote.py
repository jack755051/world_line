"""引文重摘（一次性修既有資料用；Tai 2026-12-01「依照建議」）：候選檔裡沒過 §2b 的引文，從共用快取的原文摘出逐字片段。

用法：python3 -I tools/battles/requote.py <候選檔.json>
寫  同資料夾 <runId>-requote.json（新的候選檔，編號重算）與 <runId>-requote.md（逐筆對照，給 Tai 看）。不改 seed、不連網、不花模型費用。

做法（不改寫、不翻譯、不補字，只從原文取子字串）：
  1. 原引文先用 §2b 核對（verify_quotes.check_quote），過了就不動。
  2. 沒過的，把原引文在省略號（… ...）、破折號、句號、分號處切成片段（整句也算一段）；每段在原文同一頁逐字找得到的才留。
  3. 對每個找得到的片段，在原文同一頁取一段不超過 80 字的連續文字：片段不超過 80 字時要完整包含它，可以往前後延伸；
     片段超過 80 字時取它裡面的一段。邊界落在詞界（中日韓文可在任一字）。挑和原引文重疊最多、多出來的字最少的。
     （例：原文「11 Sep _____ Major Polish force destroyed at Radom.」被引成「11 Sep — Major …」，取回原文那一段。）
  4. 新引文再用 §2b 核對一次，過了才換上；原引文保留在 originalQuote，並記 requoteNote。
  5. 找不到任何逐字片段、或沒有原文的，原樣留下，列在報告「沒辦法重摘」，由 Tai 決定。
換過引文的紀錄照常走合併工具；轉換來的候選（run.legacy）本來就一律列給 Tai。
"""
import datetime, json, re, sys, unicodedata
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools" / "battles")); sys.path.insert(0, str(REPO / "tools"))
sys.dont_write_bytecode = True
import verify_quotes as VQ  # noqa: E402
import merge as MG  # noqa: E402
import source_fetch as SF  # noqa: E402

MAX = VQ.MAX_LEN
CJK = re.compile(r"[぀-ヿ㐀-鿿豈-﫿]")


def texts_for(c, battle):
    if not c.get("url"): return None, None
    p = MG.find_raw_with_sha(c["url"].split("#")[0], battle, c["rawSha256"]) if c.get("rawSha256") else SF.find(c["url"])
    if not p: return None, None
    return VQ.extract_texts(p, c["url"], txt_dir=SF.STORE / "text")


def trim(s):
    """截到 ≤ 80 字（NFC）：在 80 字內最後一個空白或標點處截；中日韓文在標點處截，沒有標點就直接截 80 字。"""
    s = unicodedata.normalize("NFC", s).strip()
    if len(s) <= MAX: return s
    head = s[:MAX]
    cut = max(head.rfind(ch) for ch in ("。", "、", "，", "；", "：", "，", ",", ";", ":", ")", "）"))
    if CJK.search(head):
        return (head[:cut + 1] if cut >= MAX // 2 else head).strip()
    sp = head.rfind(" ")
    return (head[:sp] if sp >= MAX // 2 else head).rstrip(" ,;:")


def fragments(q):
    parts = re.split(r"\s*(?:…+|\.\.\.+|⋯+|—+|–+)\s*|(?<=[.;。；])\s+", q or "")
    return [q.strip()] + [p.strip(" ，,；;") for p in parts if p and len(p.strip()) >= 8]


NUM = re.compile(r"[0-9〇一二三四五六七八九十百千]")

MONTH = re.compile(r"(jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*|janvier|février|mars|avril|mai|juin|juillet|août|septembre|octobre|novembre|décembre|januar|februar|märz|juni|juli|august|oktober|dezember|wrzesień|września|października")


def tokens(s):
    """比對用的詞：中日韓文每個字一個詞，其他以空白分詞；去掉詞頭尾標點、轉小寫。"""
    out = []
    for w in re.findall(r"[぀-ヿ㐀-鿿豈-﫿]|[^\s぀-ヿ㐀-鿿豈-﫿]+", s):
        w = w.strip(".,;:()[]\"'_—–-").lower()
        if w: out.append(w)
    return out


def overlap(w, qtok):
    """(和原引文共同的詞數, 多出來的詞數)。"""
    from collections import Counter
    a, b = Counter(tokens(w)), Counter(qtok)
    wt = lambda k: 3 if NUM.search(k) or MONTH.fullmatch(k) else 1   # 日期（數字、月份名）是引文要支撐的重點，權重較高
    m = sum(min(a[k], b[k]) * wt(k) for k in a)
    return m, sum(a.values()) - sum(min(a[k], b[k]) for k in a)


def windows(frag, texts, is_pdf, qtok):
    """在原文同一頁找 frag（§2b 正規化後），在它周圍取不超過 80 字的連續片段：和原引文重疊最多、多出來的字最少。
    邊界只落在空白、或中日韓文字之間，不從字的中間切。"""
    f = VQ.norm(frag, is_pdf)
    best = None
    for t in texts:
        for pg in VQ.pages(t):
            P = VQ.norm(pg, is_pdf); i = P.find(f)
            if i < 0 or not f: continue
            j = i + len(f)
            lo, hi = (i, j) if len(f) > MAX else (max(0, j - MAX), min(len(P), i + MAX))
            def ok(k):
                if k <= 0 or k >= len(P): return True
                return P[k] == " " or P[k - 1] == " " or CJK.match(P[k]) or CJK.match(P[k - 1])
            cut = sorted(k for k in set(range(lo, hi + 1)) | {i, j} if ok(k) or k in (i, j))
            for a in cut:
                for b in cut:
                    if b <= a or b - a > MAX: continue
                    if len(f) <= MAX and not (a <= i and b >= j): continue
                    w = P[a:b].strip()
                    if not w: continue
                    m, extra = overlap(w, qtok)
                    score = (2 * m - extra, -extra, -a)
                    if best is None or score > best[0]: best = (score, w)
    return best[1] if best else None


def requote(c, battle):
    """回傳 (新引文 dict 或 None, 說明)。"""
    texts, is_pdf = texts_for(c, battle)
    if not texts:
        return None, "沒有原文（共用快取找不到）"
    st, why = VQ.check_quote(c["quote"], texts, is_pdf)
    if st == "verbatim":
        return c, "原引文已通過"
    found = []
    qtok = tokens(VQ.norm(c["quote"], is_pdf))
    for f in fragments(c["quote"]):
        w = windows(f, texts, is_pdf, qtok)
        if w and VQ.check_quote(w, texts, is_pdf)[0] == "verbatim":
            found.append(w)
    if not found:
        return None, f"原引文沒過（{why}），也找不到逐字片段"
    best = max(found, key=lambda w: (2 * overlap(w, qtok)[0] - overlap(w, qtok)[1], -overlap(w, qtok)[1]))
    new = dict(c); new["originalQuote"] = c["quote"]; new["quote"] = best
    new["requoteNote"] = f"{datetime.date.today().isoformat()} tools/battles/requote.py：原引文沒過 §2b（{why}），改取原文逐字片段；Tai 核對"
    return new, f"原引文沒過（{why}）→ 換成逐字片段"


def main():
    p = Path(sys.argv[1]); env = json.loads(p.read_text(encoding="utf-8")); battle = env["key"]
    out_c, md, cnt = [], [f"# 引文重摘：{env['run']['runId']}", "", "只從原文取子字串，不改寫。逐筆對照：", ""], {"kept": 0, "replaced": 0, "failed": 0}
    for cand in env.get("candidates") or []:
        rec = json.loads(json.dumps(cand["record"])); ident = MG.identity(cand["target"], rec)
        for i, c in enumerate(rec.get("citations") or []):
            new, why = requote(c, battle)
            if new is c: cnt["kept"] += 1; continue
            if new is None:
                cnt["failed"] += 1; md.append(f"- **沒辦法重摘** {ident} 引文 {i + 1}：{why}\n  - 原：「{c.get('quote')}」\n  - {c.get('url')}"); continue
            rec["citations"][i] = new; cnt["replaced"] += 1
            md.append(f"- {ident} 引文 {i + 1}：{why}\n  - 原：「{c['quote']}」\n  - 新：「{new['quote']}」\n  - {c.get('url')}")
        cand = {**cand, "record": rec, "cid": MG.make_cid(env["domain"], battle, cand["target"], rec, cand.get("op", "add"))}
        out_c.append(cand)
    run_id = env["run"]["runId"] + "-requote"
    env2 = {**env, "run": {**env["run"], "runId": run_id, "requotedFrom": env["run"]["runId"], "requoteTool": "tools/battles/requote.py"}, "candidates": out_c}
    p.with_name(run_id + ".json").write_text(json.dumps(env2, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    md[1:1] = [f"原本就通過 {cnt['kept']}、換成逐字片段 {cnt['replaced']}、沒辦法重摘 {cnt['failed']}。", ""]
    p.with_name(run_id + ".md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"{battle} {run_id}：原本就通過 {cnt['kept']}、換成逐字片段 {cnt['replaced']}、沒辦法重摘 {cnt['failed']} → {p.with_name(run_id + '.json')}")


if __name__ == "__main__":
    main()
