"""引文重摘（一次性修既有資料用；Tai 2026-12-01「依照建議」）：候選檔裡沒過 §2b 的引文，從共用快取的原文摘出逐字片段。

用法：python3 -I tools/battles/requote.py <候選檔.json>
      python3 -I tools/battles/requote.py <候選檔.json> --split   # 長引文拆成幾句逐字片段，盡量蓋到原引文的詞（示意線頂點、箭頭起訖）
      python3 -I tools/battles/requote.py --from-report <battle>   # seed 裡 checks/quote-check.json 列為沒過的紀錄，先做成 op＝change 候選再重摘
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
SPLIT = "--split" in sys.argv   # 長引文拆成幾句逐字片段（見 requote()）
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


SMALLCAPS = re.compile(r"\b([A-Z0-9]{1,3}) ([A-Z]{2,})\b")


def fragments(q):
    parts = re.split(r"\s*(?:…+|\.\.\.+|⋯+|—+|–+)\s*|(?<=[.;。；])\s+", q or "")
    out = [q.strip()] + [p.strip(" ，,；;") for p in parts if p and len(p.strip()) >= 8]
    if SPLIT:   # 拆句時多試：逗號切開的段、每段開頭與結尾 6 個詞（原引文跨頁時，兩頁各找得到一半）
        more = []
        for p in out:
            more += [x.strip() for x in re.split(r"[,，]", p) if len(x.strip()) >= 8]
            w = p.split()
            if len(w) > 6: more += [" ".join(w[:6]), " ".join(w[-6:])]
        out += [x for x in more if x not in out]
    # 小型大寫字母抽字時首字被拆開（例：「4 TH D IVISION」→ 原文「4TH DIVISION」，2026-12-01）：多試一個併回的版本，仍要在原文逐字找到才用
    joined = SMALLCAPS.sub(r"\1\2", q or "").strip()
    if joined != (q or "").strip(): out.append(joined)
    return out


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
    if SPLIT:
        # --split：拆成幾句，各自逐字、≤ 80 字，盡量把原引文的詞都蓋到（示意線的頂點地名、箭頭起訖都要有出處；2026-12-01）
        need = set(qtok); picked = []
        for w in sorted(set(found), key=lambda w: -len(set(tokens(VQ.norm(w, is_pdf))) & need)):
            gain = set(tokens(VQ.norm(w, is_pdf))) & need
            if gain and not any(VQ.norm(w, is_pdf) in VQ.norm(p, is_pdf) for p in picked):
                picked.append(w); need -= gain
        want = set(qtok)
        for w in sorted(list(picked), key=len):   # 拿掉多餘的：它蓋到的原引文詞，別句都已蓋到
            rest = set().union(*[set(tokens(VQ.norm(x, is_pdf))) for x in picked if x is not w]) if len(picked) > 1 else set()
            if set(tokens(VQ.norm(w, is_pdf))) & want <= rest: picked.remove(w)
        if len(picked) > 1:
            out = []
            for k, w in enumerate(picked):
                new = dict(c); new["originalQuote"] = c["quote"]; new["quote"] = w; new.pop("quoteCheck", None)
                new["requoteNote"] = f"{datetime.date.today().isoformat()} tools/battles/requote.py --split：原引文沒過 §2b（{why}），拆成 {len(picked)} 句原文逐字片段之 {k + 1}；Tai 核對"
                out.append(new)
            return out, f"原引文沒過（{why}）→ 拆成 {len(picked)} 句逐字片段" + (f"（仍沒蓋到：{' '.join(sorted(need))}）" if need else "")
    best = max(found, key=lambda w: (2 * overlap(w, qtok)[0] - overlap(w, qtok)[1], -overlap(w, qtok)[1]))
    new = dict(c); new["originalQuote"] = c["quote"]; new["quote"] = best
    new.pop("quoteCheck", None)   # 舊欄記的是原引文的核對結果；新引文以 checks/quote-check.json 為準
    new["requoteNote"] = f"{datetime.date.today().isoformat()} tools/battles/requote.py：原引文沒過 §2b（{why}），改取原文逐字片段；Tai 核對"
    return new, f"原引文沒過（{why}）→ 換成逐字片段"


def from_report(battle):
    """--from-report：依 checks/quote-check.json 的 failures，把 seed 裡引文沒過的紀錄整筆做成 op＝change 候選檔（交給 main 重摘）。
    citationsDropped 等不在 citations 底下的、不是合併目標的檔，列出不處理。回傳候選檔路徑。"""
    import collections, copy
    from battle_run import paths
    D = REPO / "data/seed/battles" / battle
    rep = json.loads((D / "checks/quote-check.json").read_text(encoding="utf-8"))
    cands, skipped, seen = [], [], set()
    for f in rep.get("failures") or []:
        m = re.match(r"^\.(\w+)\[(\d+)\]\.citations\[\d+\]$", f.get("path") or "")
        t = f.get("file")
        if not m or t not in MG.ARRAY_TARGETS or MG.ARRAY_TARGETS[t][0] != m.group(1):
            skipped.append(f"{t} {f.get('path')}（不是合併目標的引文欄）"); continue
        if (t, m.group(2)) in seen: continue
        seen.add((t, m.group(2)))
        arr, idf, _ = MG.ARRAY_TARGETS[t]
        rows = json.loads((D / t).read_text(encoding="utf-8"))[arr]; r = rows[int(m.group(2))]
        ident = idf(r); same = [x for x in rows if idf(x) == ident and not x.get("retracted")]
        match = None
        if len(same) > 1:
            match = {"placeAsInSource": r.get("placeAsInSource"), "citations[0].quote": MG._field(r, "citations[0].quote")}
            if sum(all(MG._field(x, k) == v for k, v in match.items()) for x in same) != 1:
                skipped.append(f"{t} {ident}（同一識別有兩筆以上，分不出）"); continue
        rec = copy.deepcopy(r)
        for c in rec.get("citations") or []:
            # 補原文雜湊（合併工具要重新核對）；HyperWar 轉錄本照 source-rules §2 記 B（D-006 當時因引文沒過被退件，這裡一併補上）
            if c.get("url") and not c.get("rawSha256"):
                rr = SF.latest(c["url"]); pp = SF.find(c["url"]) if not rr else None
                if rr or pp: c["rawSha256"] = rr["sha256"] if rr else pp.stem
            u = (c.get("url") or "").split("://", 1)[-1]
            if any(u.startswith(t) for t in ("www.ibiblio.org/hyperwar/", "ibiblio.org/hyperwar/")) and c.get("grade") != "B":
                c["gradeNote"] = f"原記 {c.get('grade')}；HyperWar 第三方轉錄本，照 source-rules §2「轉錄本記 B」（Tai 2026-11-29）；D-006 時引文沒過被退件，{datetime.date.today().isoformat()} 重摘時補改"
                c["grade"] = "B"
        cands.append({"cid": None, "target": t, "op": "change", "replaces": ident, **({"replacesMatch": match} if match else {}),
                      "gapId": None, "record": rec, "producerCheck": {"status": "requote", "tool": "tools/battles/requote.py --from-report"},
                      "note": "引文沒過 §2b，重摘原文逐字片段"})
    C = paths.default_stage_root() / battle / "candidates"; C.mkdir(parents=True, exist_ok=True)
    today = datetime.date.today().isoformat(); k = 1
    while (C / f"{today}-text-quotefix-{k:02d}.json").exists(): k += 1
    run_id = f"{today}-text-quotefix-{k:02d}"
    env = {"schema": MG.SCHEMA, "domain": "battle", "key": battle, "stage": "text",
           "run": {"runId": run_id, "tool": "tools/battles/requote.py --from-report", "model": None, "producedOn": today, "reading": None, "usage": None},
           "candidates": cands, "notFound": [], "rejected": []}
    out = C / f"{run_id}.json"; out.write_text(json.dumps(env, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{battle}：核對沒過的紀錄 {len(cands)} 筆 → {out}")
    for s in skipped: print("   不處理：", s)
    return out


def main():
    sys.argv = [a for a in sys.argv if a != "--split"]
    if sys.argv[1] == "--from-report":
        p = from_report(sys.argv[2])
    else:
        p = Path(sys.argv[1])
    env = json.loads(p.read_text(encoding="utf-8")); battle = env["key"]
    out_c, md, cnt = [], [f"# 引文重摘：{env['run']['runId']}", "", "只從原文取子字串，不改寫。逐筆對照：", ""], {"kept": 0, "replaced": 0, "failed": 0}
    for cand in env.get("candidates") or []:
        rec = json.loads(json.dumps(cand["record"])); ident = MG.identity(cand["target"], rec)
        cits = []
        for i, c in enumerate(rec.get("citations") or []):
            new, why = requote(c, battle)
            if new is c: cnt["kept"] += 1; cits.append(c); continue
            if new is None:
                cnt["failed"] += 1; cits.append(c); md.append(f"- **沒辦法重摘** {ident} 引文 {i + 1}：{why}\n  - 原：「{c.get('quote')}」\n  - {c.get('url')}"); continue
            news = new if isinstance(new, list) else [new]
            cits += news; cnt["replaced"] += 1
            md.append(f"- {ident} 引文 {i + 1}：{why}\n  - 原：「{c['quote']}」\n" + "".join(f"  - 新：「{n['quote']}」\n" for n in news) + f"  - {c.get('url')}")
        if rec.get("citations"): rec["citations"] = cits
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
