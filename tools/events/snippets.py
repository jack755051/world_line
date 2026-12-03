"""事件類：缺口規劃與切片段（Python，不耗模型）。

缺口＝事件 × 欄位（start／end／day），加上主體設定 acquire.json 的 wanted（例：常見日期還沒有合格出處）。
片段＝在共用快取原文裡，關鍵字前後各 WIN 字；FRUS 按文件切開並帶頁碼（<pb n>），OCR 全文沒有換頁符、頁碼留空。
排序（2026-12-01 第二版，改善召回；12-02 加：以日期為單位的文件，日期正是目標日 +4、落在事件起迄內 +2）：關鍵字連同別名算一個概念，分數＝2×Σ命中概念的權重（全部片段裡出現 ≤3 次 3、≤20 次 2、其他 1）＋2×窗內有缺口年份
＋2×窗內有「月 日」寫法＋1×有月名；每個缺口最多 MAX 段、同一份來源最多 PER_SOURCE 段（避免 FRUS 擠掉其他來源）、FRUS 同一件文件一段，重疊的不重複選。
FRUS 切好的文件快取在 <stage>/corpus-cache/<原文 sha256>.json（prep 第二次起不必重切）。
"""
import json, re
from pathlib import Path

from . import texts as T

WIN, MAX, PER_SOURCE = 280, 10, 4
MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
DAYDATE = re.compile(r"(?:%s)\s+\d{1,2}(?:st|nd|rd|th)?\b|\b\d{1,2}(?:st|nd|rd|th)?\s+(?:%s)|[一二三四五六七八九十〇○\d]{1,3}月[一二三四五六七八九十\d]{1,3}日"
                     % (MONTHS, MONTHS))
MONTHS_RE = MONTHS + r"|[一二三四五六七八九十\d]{1,2}月"


def load_subject(d):
    d = Path(d)
    return (json.loads((d / "events.json").read_text(encoding="utf-8")),
            json.loads((d / "acquire.json").read_text(encoding="utf-8")),
            T.source_map(d))


def plan(events, cfg):
    """回傳缺口清單。每個缺口：id、event、field、want、keywords、years。"""
    alias = cfg.get("aliases", {})
    gaps = []
    for e in events:
        kc = cfg["events"].get(e["key"])
        if not kc:
            continue
        concepts = [list(dict.fromkeys([w] + alias.get(w, []))) for w in kc["keywords"]]
        kws = list(dict.fromkeys(k for c in concepts for k in c))
        s, t = e["occurred"]["start"], e["occurred"]["end"]
        f = "day" if e["datePrecision"] == "day" and _next_day(s) == t else "period"   # 起迄放同一個缺口，片段不重複送
        y0, y1 = int(s[:4]), int(_prev_day(t)[:4])
        gaps.append({"id": f"{e['key']}:{f}", "event": e["key"], "field": f,
                     "want": kc["want"] + ("（日）" if f == "day" else "（起與迄，各寫一筆 finding，note 寫 start 或 end）"),
                     "current": {"start": s, "end": t, "precision": e["datePrecision"]}, "keywords": kws, "concepts": concepts,
                     "dates": [s, _prev_day(t)], "range": [s, _prev_day(t)],
                     "years": [str(y) for y in range(y0, y1 + 1)]})
    for w in cfg.get("wanted", []):
        concepts = [list(dict.fromkeys([x] + alias.get(x, []))) for x in w["keywords"]]
        kws = list(dict.fromkeys(k for c in concepts for k in c))
        gaps.append({"id": w["id"], "event": w.get("event"), "field": w.get("field", "day"), "want": w["want"],
                     "current": None, "keywords": kws, "concepts": concepts, "years": w.get("years", []),
                     "dates": w.get("dates", []), "range": None})
    return gaps


def _prev_day(iso):
    import datetime
    return (datetime.date.fromisoformat(iso) - datetime.timedelta(days=1)).isoformat()


def _next_day(iso):
    import datetime
    return (datetime.date.fromisoformat(iso) + datetime.timedelta(days=1)).isoformat()


def corpus(smap, cache_dir=None):
    """[(sourceKey, rawUrl, docId, 起始頁碼, text, 年份清單或 None)]；FRUS、一套書每一件一筆。"""
    out = []
    for key, m in smap.items():
        if key.startswith("_"):
            continue
        if m.get("docs"):   # 一套書：每份文件一筆，頁碼與年份照 source-map
            for doc, d in m["docs"].items():
                try:
                    t = T.texts(d["url"], doc if m.get("kind") == "ccfd-jks" else None)[0][0]
                except (FileNotFoundError, KeyError):
                    continue
                out.append((key, d["url"], doc, d.get("page"), t, d.get("years") or None))
            continue
        url = m["rawUrl"]
        if url.endswith(".xml"):
            got = T.F.get(url, network=False)
            cf = Path(cache_dir) / f"{got['sha256']}.json" if cache_dir else None
            if cf and cf.exists():
                out += [(key, url, *x, None) for x in json.loads(cf.read_text(encoding="utf-8"))]
                continue
            mine = []
            raw = Path(got["path"]).read_text(encoding="utf-8", errors="replace")
            for d in re.finditer(r'<div[^>]*type="document"[^>]*xml:id="(d\d+)"|<div[^>]*xml:id="(d\d+)"[^>]*type="document"', raw):
                doc = d.group(1) or d.group(2)
                try:
                    t = T.texts(url, doc)[0][0]
                except KeyError:
                    continue
                pb = [m_.group(1) for m_ in re.finditer(r'<pb\b[^>]*\bn="([^"]+)"', raw[:d.start()])]
                mine.append((doc, pb[-1] if pb else None, t))
            if cf:
                cf.parent.mkdir(parents=True, exist_ok=True)
                cf.write_text(json.dumps(mine, ensure_ascii=False), encoding="utf-8")
            out += [(key, url, *x, None) for x in mine]
        else:
            ts, _ = T.texts(url)
            # OCR 斷行連字號先接回（§2b 核對也這樣接），關鍵字與模型看到的才是完整單字
            out.append((key, url, None, None, re.sub(r"(\w)-[ \t]*\n\s*(\w)", r"\1\2", ts[0]), None))
    return out


def _page_at(start_page, text, pos):
    if not start_page or not start_page.isdigit():
        return None
    return str(int(start_page) + text.count("\f", 0, pos))


def extract(gaps, corp):
    """每個缺口 → 片段清單 [{sid, sourceKey, rawUrl, docId, page, text}]。"""
    res = {}
    n = 0
    for g in gaps:
        kre = re.compile("|".join(r"\s+".join(map(re.escape, k.split())) for k in g["keywords"]), re.I)   # 原文斷行處也要命中
        cid = {k.lower(): i for i, c in enumerate(g.get("concepts") or [[k] for k in g["keywords"]]) for k in c}
        cands, found = [], []
        for key, url, doc, p0, t, yrs in corp:
            fy = re.match(r"frus-(\d{4})-", key)
            yrs = [fy.group(1)] if fy else yrs
            if yrs and g["years"] and not set(yrs) & set(g["years"] + [str(int(max(g["years"])) + 1)]):
                continue   # 有年份的文件（FRUS 一卷一年、大事長編一天、文件選集一冊）只搜缺口年份與次一年（次年常回顧前一年年底的事）
            ms = list(kre.finditer(t))
            if ms:
                found.append((key, url, doc, p0, t, ms, yrs))
        cnt = {}
        for *_, ms, _y in found:
            for x in ms:
                c_ = cid.get(" ".join(x.group(0).lower().split()))
                cnt[c_] = cnt.get(c_, 0) + 1
        wt = {c_: 3 if v <= 3 else 2 if v <= 20 else 1 for c_, v in cnt.items()}   # 少見的關鍵字（事件專屬）權重高
        for key, url, doc, p0, t, ms, yrs in found:
            for m in ms:
                a, b = max(0, m.start() - WIN), min(len(t), m.end() + WIN)
                w = t[a:b]
                hits = {cid.get(" ".join(x.group(0).lower().split()), x.group(0).lower()) for x in kre.finditer(w)}
                ymark = any(y in w for y in g["years"]) or (yrs and set(yrs) & set(g["years"]))
                dd = doc if doc and re.fullmatch(r"\d{4}-\d{2}-\d{2}", doc) else None   # 大事長編：一條＝一天
                dboost = 0 if not dd else 4 if dd in g.get("dates", []) else 2 if g.get("range") and g["range"][0] <= dd <= g["range"][1] else 0
                score = (2 * sum(wt.get(h, 1) for h in hits) + (2 if ymark else 0) + dboost
                         + (2 if DAYDATE.search(w) else 0) + (1 if re.search(MONTHS_RE, w) else 0))
                cands.append((score, key, url, doc, p0, t, a, b))
        cands.sort(key=lambda c: -c[0])
        picked = []
        for c in cands:
            if len(picked) >= MAX:
                break
            if any(c[1] == p[1] and c[3] == p[3] and c[6] < p[7] and p[6] < c[7] for p in picked):
                continue   # 和已選的重疊
            if sum(p[1] == c[1] for p in picked) >= PER_SOURCE:
                continue   # 同一份來源已滿
            if c[3] and any(p[1] == c[1] and p[3] == c[3] for p in picked):
                continue   # FRUS 同一件文件只取一段（一卷有幾百件，讓不同電報都有機會）
            picked.append(c)
        snips = []
        for score, key, url, doc, p0, t, a, b in picked:
            n += 1
            snips.append({"sid": f"s{n}", "sourceKey": key, "rawUrl": url, "docId": doc,
                          "page": _page_at(p0, t, a) if url.endswith(".xml") else p0, "text": re.sub(r"[ \t]+", " ", t[a:b].replace("\f", " ⟨分頁⟩ "))})
        res[g["id"]] = snips
    return res
