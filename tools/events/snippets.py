"""事件類：缺口規劃與切片段（Python，不耗模型）。

缺口＝事件 × 欄位（start／end／day），加上主體設定 acquire.json 的 wanted（例：常見日期還沒有合格出處）。
片段＝在共用快取原文裡，關鍵字前後各 WIN 字；FRUS 按文件切開並帶頁碼（<pb n>），OCR 全文沒有換頁符、頁碼留空。
排序：命中的不同關鍵字數＋窗內有缺口年份；每個缺口最多 MAX 段，重疊的合併。
"""
import json, re
from pathlib import Path

from . import texts as T

WIN, MAX = 280, 5
MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"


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
        kws = list(dict.fromkeys(k for w in kc["keywords"] for k in [w] + alias.get(w, [])))
        s, t = e["occurred"]["start"], e["occurred"]["end"]
        f = "day" if e["datePrecision"] == "day" and _next_day(s) == t else "period"   # 起迄放同一個缺口，片段不重複送
        y0, y1 = int(s[:4]), int(_prev_day(t)[:4])
        gaps.append({"id": f"{e['key']}:{f}", "event": e["key"], "field": f,
                     "want": kc["want"] + ("（日）" if f == "day" else "（起與迄，各寫一筆 finding，note 寫 start 或 end）"),
                     "current": {"start": s, "end": t, "precision": e["datePrecision"]}, "keywords": kws,
                     "years": [str(y) for y in range(y0, y1 + 1)]})
    for w in cfg.get("wanted", []):
        kws = list(dict.fromkeys(k for x in w["keywords"] for k in [x] + alias.get(x, [])))
        gaps.append({"id": w["id"], "event": w.get("event"), "field": w.get("field", "day"), "want": w["want"],
                     "current": None, "keywords": kws, "years": w.get("years", [])})
    return gaps


def _prev_day(iso):
    import datetime
    return (datetime.date.fromisoformat(iso) - datetime.timedelta(days=1)).isoformat()


def _next_day(iso):
    import datetime
    return (datetime.date.fromisoformat(iso) + datetime.timedelta(days=1)).isoformat()


def corpus(smap):
    """[(sourceKey, rawUrl, docId, page_starts, text)]；FRUS 每一件一筆。"""
    out = []
    for key, m in smap.items():
        if key.startswith("_"):
            continue
        url = m["rawUrl"]
        if url.endswith(".xml"):
            raw = Path(T.F.get(url, network=False)["path"]).read_text(encoding="utf-8", errors="replace")
            for d in re.finditer(r'<div[^>]*type="document"[^>]*xml:id="(d\d+)"|<div[^>]*xml:id="(d\d+)"[^>]*type="document"', raw):
                doc = d.group(1) or d.group(2)
                try:
                    t = T.texts(url, doc)[0][0]
                except KeyError:
                    continue
                pb = [m_.group(1) for m_ in re.finditer(r'<pb\b[^>]*\bn="([^"]+)"', raw[:d.start()])]
                out.append((key, url, doc, pb[-1] if pb else None, t))
        else:
            ts, _ = T.texts(url)
            out.append((key, url, None, None, ts[0]))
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
        kre = re.compile("|".join(re.escape(k) for k in g["keywords"]), re.I)
        cands = []
        for key, url, doc, p0, t in corp:
            fy = re.match(r"frus-(\d{4})-", key)
            if fy and g["years"] and fy.group(1) not in g["years"]:
                continue   # FRUS 一卷對應一年：只搜缺口年份的卷
            for m in kre.finditer(t):
                a, b = max(0, m.start() - WIN), min(len(t), m.end() + WIN)
                w = t[a:b]
                hits = {x.group(0).lower() for x in kre.finditer(w)}
                score = len(hits) + (2 if any(y in w for y in g["years"]) else 0) + (1 if re.search(MONTHS, w) else 0)
                cands.append((score, key, url, doc, p0, t, a, b))
        cands.sort(key=lambda c: -c[0])
        picked = []
        for c in cands:
            if len(picked) >= MAX:
                break
            if any(c[1] == p[1] and c[3] == p[3] and c[6] < p[7] and p[6] < c[7] for p in picked):
                continue   # 和已選的重疊
            picked.append(c)
        snips = []
        for score, key, url, doc, p0, t, a, b in picked:
            n += 1
            snips.append({"sid": f"s{n}", "sourceKey": key, "rawUrl": url, "docId": doc,
                          "page": _page_at(p0, t, a), "text": re.sub(r"[ \t]+", " ", t[a:b].replace("\f", " ⟨分頁⟩ "))})
        res[g["id"]] = snips
    return res
