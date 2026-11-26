"""poland_1939：併入 2026-11-18 battle_run staging 的候選（只收 usability-review.json 的 usable 清單）。
用法：python3 -I tools/battles/builders/poland_1939_staging.py poland_1939 [--stage DIR]
     預設 DIR＝~/wl-battle-staging/poland_1939。可重跑：先移除上次併入的紀錄（mergedFrom 標記），再重新寫入。
     重跑後跑 tools/battles/osm_coords.py（補座標，必要時再跑一次本檔）、build_r4.py、verify_quotes.py（不加 --apply）、crosscheck.py --apply。
做法（~/wl-battle-staging/poland_1939/MERGE-NOTES.md 第 3 點）：
  - 只取 USABLE 列出的候選，且 verify.status 必須是 pass／pass-reuse；review、notUsable 不併（review 兩筆待 Tai 裁示）。
  - 去掉 staging 專用欄位（gapId、snippet、verify、verifyWarn、verifyFail、staging、reusesExistingCitation、placeOsmNeeded、osmNeeded、placeOsmBy）。
  - Kennedy 引文的 locator／url 依已快取原文（.dev/battle-cache）重新定位到頁碼與實際所在的 HyperWar 檔（staging 一律寫成 Chronology）。
  - 地名一律對 osm-places.json（缺的已用 osm_lookup.py 查過），座標取 coords 或查詢結果。
  - 新來源寫進 sources.json；家族、立場寫在 battle.config.json（手動文字編輯，Tai 2026-11-18／11-25 裁示）。
  - gaps-candidates.json 的 noFind／fetch blocked／sourcesRejected／notes 併入 gaps.json（避免重試）。
"""
import hashlib, html, json, re, sys, unicodedata
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
if len(sys.argv) < 2 or sys.argv[1] != "poland_1939":
    raise SystemExit("用法：python3 -I tools/battles/builders/poland_1939_staging.py poland_1939 [--stage DIR]")
BATTLE = sys.argv[1]
STAGE = Path(sys.argv[sys.argv.index("--stage") + 1]) if "--stage" in sys.argv else Path.home() / "wl-battle-staging" / BATTLE
D = REPO / "data/seed/battles" / BATTLE
CACHE = REPO / ".dev" / "battle-cache"
MARK = "battle_run staging 2026-11-18（usability-review usable）"
TODAY = "2026-11-25"

# usability-review.json 的 usable 清單（14 筆）對應到候選的鍵。
USABLE = {
    "R3": {("de-iii-ak", "1939-09-06"), ("de-iii-ak", "1939-09-08"), ("de-ii-ak", "1939-09-05"), ("de-viii-ak", "1939-09-13"),
           ("de-iv-ak", "1939-09-15"), ("pl-armia-krakow", "1939-09-13")},
    "R4": {"axis-front-1939-09-01-text", "axis-front-1939-09-03-text", "axis-front-1939-09-06-text", "axis-front-1939-09-08-text",
           "axis-front-1939-09-14-text"},
    "R6": {"Cracow"},
    "R5": {"wizna"},
    "R7": {("pl-obrona-warszawy", "Juliusz Rómmel")},
}
# staging 一律標 moving；依引文原句改成表示部隊所在的關係（2026-11-25，引文不變）
RELFIX = {
    ("de-ii-ak", "1939-09-05"): ("crossing", "原文 crossed the Vistula on both sides of Culm：部隊在 Culm 一帶渡河（staging 原標 moving）"),
    ("de-iii-ak", "1939-09-08"): ("reached", "原文 had advanced close to Hohensalza：到達 Hohensalza 附近（staging 原標 moving）"),
    ("pl-armia-krakow", "1939-09-13"): ("at", "原文 main elements … were in the vicinity of Bilgoraj：主力在 Bilgoraj 一帶（staging 原標 moving）"),
}
STRIP = {"gapId", "type", "snippet", "verify", "verifyWarn", "verifyFail", "staging", "reusesExistingCitation", "placeOsmNeeded", "osmNeeded", "placeOsmBy"}

# 原文地名 → osm-places.json 的 results 鍵
PLACE = {"Bromberg": "Bydgoszcz", "Hohensalza": "Inowrocław", "Culm": "Chełmno", "Bilgoraj": "Biłgoraj", "Krasnik": "Kraśnik",
         "Konitz": "Chojnice", "Nakel": "Nakło nad Notecią", "Czestochowa": "Częstochowa", "Radomsko": "Radomsko",
         "Tomaszow Mazowieckie": "Tomaszów Mazowiecki", "Rawa Mazowiecka": "Rawa Mazowiecka", "Ozorkow": "Ozorków",
         "Brzeziny": "Brzeziny", "Lodz": "Łódź", "Lemberg": "Lwów", "Sambor": "Sambor"}

NEW_SOURCES = {
    "da-digests-poland-1942": {
        "title": "The German Campaign in Poland: September 1 to October 5, 1939 (Digests and Lessons of Recent Military Operations)",
        "authors": ["U.S. War Department (Military Intelligence Division)"],
        "publisher": "U.S. Government Printing Office", "year": 1942,
        "url": "https://ibiblio.org/hyperwar/Germany/DA-Poland/DA-Poland.html",
        "grade": "B", "gradeBasis": "美國陸軍部當時編的官方情報摘要（第三方官方紀錄），HyperWar 為轉錄，故記 B",
        "family": "us-wd-g2-1942", "license": "美國政府出版品（公有領域）", "addedOn": TODAY, "addedFrom": MARK},
    "cbw-zbrojownia-inw-300429": {
        "title": "Kampania wrześniowa 1939 roku w Polsce", "authors": ["ppłk dypl. Henryk Piątkowski"],
        "publisher": "Sekcja Wydawnicza APW（Armia Polska na Wschodzie），Jerozolima；CBW Zbrojownia 數位化", "year": 1943,
        "url": "https://zbrojownia.cbw.wp.mil.pl/Content/1952/300429_INW_300429_H.pdf",
        "grade": "B", "gradeBasis": "波蘭參謀軍官為流亡波軍出版的戰役紀錄（當事方軍方出版、戰時撰寫、非官方戰史），評 B",
        "family": "pl-psz-exile-1943", "license": "待確認（只引 80 字內引文）", "addedOn": TODAY, "addedFrom": MARK},
}

TR = str.maketrans({"’": "'", "‘": "'", "“": '"', "”": '"', "–": "-", "—": "-", " ": " ", "­": "", "„": '"'})
norm = lambda s: re.sub(r"\s+", "", unicodedata.normalize("NFC", s).translate(TR))
load = lambda f: json.loads((D / f).read_text())
save = lambda f, d: (D / f).write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
sload = lambda f: json.loads((STAGE / f).read_text())

# ── Kennedy 頁碼定位（與 battle.config texts.cite 的 paged-html 設定相同：--NN-- 標在頁尾）
KBASE = "https://www.ibiblio.org/hyperwar/USA/DAP-Poland/"
_kt = {}
def _ktext(h):
    if h not in _kt:
        p = CACHE / (hashlib.sha256((KBASE + h).encode()).hexdigest()[:24] + ".raw")
        if not p.exists():
            _kt[h] = None
        else:
            t = p.read_bytes().decode("utf-8", "replace")
            t = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", t)
            _kt[h] = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return _kt[h]

def kennedy(c):
    q = norm(c["quote"])
    for h in ("Campaign-III.html", "Campaign-Chron.html", "Campaign-II.html", "Campaign-I.html"):
        t = _ktext(h)
        if t is None:
            continue
        idx = [i for i, ch in enumerate(t) if not ch.isspace()]
        k = norm("".join(t[i] for i in idx)).find(q)
        if k < 0:
            continue
        m = re.search(r"--(\d+)--", t[idx[k]:])
        loc = "Chronology (HyperWar Campaign-Chron.html)" if h == "Campaign-Chron.html" or not m else f"p. {m.group(1)} (HyperWar {h})"
        return dict(c, locator=loc, url=KBASE + h)
    raise SystemExit(f"Kennedy 快取原文找不到：{c['quote']!r}（先把 Campaign-*.html 放進 .dev/battle-cache）")

def clean_cite(c):
    c = {k: v for k, v in c.items() if k not in STRIP}
    return kennedy(c) if c["sourceKey"] == "kennedy-dapam-20-255" else c

def clean(x):
    x = {k: v for k, v in x.items() if k not in STRIP}
    x["citations"] = [clean_cite(c) for c in x["citations"]]
    return x

op = load("osm-places.json")
def osm(name_src):
    k = PLACE[name_src]; r = op["results"][k][0]
    key = {"relation": "R", "way": "W", "node": "N"}[r["type"]] + str(r["id"])
    c = op.get("coords", {}).get(key) or ({"lon": r["lon"], "lat": r["lat"]} if "lon" in r else None)
    return k, {"type": r["type"], "id": r["id"]}, ([round(c["lon"], 5), round(c["lat"], 5)] if c else None)

def ok(c):
    return (c.get("verify") or {}).get("status") in ("pass", "pass-reuse")

report = {"R3": [], "R4": [], "R5": [], "R6": [], "R7": [], "sources": [], "gaps": 0, "noLonlat": []}

# ── R3
r3 = load("r3-unit-positions.json")
r3["positions"] = [p for p in r3["positions"] if p.get("mergedFrom") != MARK]
for c in sload("r3-candidates.json")["candidates"]:
    if (c["unitKey"], c["date"]) not in USABLE["R3"]:
        continue
    assert ok(c), c["gapId"]
    x = clean(c); name, o, _ = osm(c["placeAsInSource"])
    x["place"] = {"nameOsm": name, "osm": o}
    if (c["unitKey"], c["date"]) in RELFIX:
        x["relation"], x["relationNote"] = RELFIX[(c["unitKey"], c["date"])]
    x["mergedFrom"] = MARK
    r3["positions"].append(x); report["R3"].append(f"{c['unitKey']} {c['date']} {name}")
assert len(report["R3"]) == len(USABLE["R3"]), report["R3"]
save("r3-unit-positions.json", r3)

# ── R4 文字頂點（之後 build_r4.py 產生 r4-fronts.json）
TI = {"basis": "text", "estimate": "推估", "status": "待查證", "inference": "文字推定",
      "method": "文字推定（text-inferred）：只取原文點名的到達城鎮，取 OSM 城鎮中心，依原文順序以直線相連；河名（無渡河點）不取點",
      "precision_m": None, "precisionNote": "點與點之間為直線，不代表實際戰線走向；誤差可達數十公里。僅供示意，待查證"}
tv = load("r4-text-vertices.json")
tv["fronts"] = [f for f in tv["fronts"] if f.get("mergedFrom") != MARK]
for c in sload("r4-text-vertex-candidates.json")["candidates"]:
    if c["lineKey"] not in USABLE["R4"]:
        continue
    assert ok(c), c["lineKey"]
    verts = []
    for v in c["vertices"]:
        name, o, ll = osm(v["placeAsInSource"])
        if ll is None:
            report["noLonlat"].append(name)
        verts.append({"lonlat": ll, "px": None, "nearPlace": name, "osm": o, "vertexNote": f"原文 {v['placeAsInSource']}；取 OSM 城鎮中心"})
    f = dict(TI, date=c["date"], dateNote=c.get("dateNote"), lineKey=c["lineKey"].replace("axis-", "de-"), lineKind=c["lineKind"],
             side="de", label=c["label"], vertices=verts, citations=[clean_cite(x) for x in c["citations"]], mergedFrom=MARK)
    if c.get("taiRuling"):
        f["taiRuling"] = c["taiRuling"]
    tv["fronts"].append(f); report["R4"].append(f"{c['date']} {'–'.join(v['nearPlace'] for v in verts)}")
assert len(report["R4"]) == len(USABLE["R4"]), report["R4"]
save("r4-text-vertices.json", tv)

# ── R5／R6 日期
dc = {c.get("key") or c.get("placeAsInSource"): c for c in sload("r5r6-date-candidates.json")["candidates"]}
r6 = load("r6-site-control.json")
for s in r6["sites"]:
    if s["placeAsInSource"] in USABLE["R6"]:
        c = dc[s["placeAsInSource"]]; assert ok(c)
        old = [x for x in s["citations"] if x.get("mergedFrom") != MARK]
        new = [dict(clean_cite(x), mergedFrom=MARK) for x in c["citations"]]
        s.update(date=c["date"], datePrecision=c["datePrecision"], status="sourced", citations=old + new,
                 dateBasis="source", dateNote="日期依 1942 美國陸軍部 G-2 報告（us-wd-g2-1942）；Kennedy 只寫 the same day")
        report["R6"].append(f"{s['placeAsInSource']} {c['date']}")
save("r6-site-control.json", r6)
r5 = load("r5-engagements.json")
for e in r5["engagements"]:
    if e["key"] in USABLE["R5"]:
        c = dc[e["key"]]; assert ok(c)
        if e["period"].get("end") == c["period"]["end"] and any(norm(c["citations"][0]["quote"]) in norm(x["quote"]) for x in e["citations"]):
            report["R5"].append(f"{e['key']} 止日 {c['period']['end']}：既有資料已有同一出處同一日期，不重複併入")
        else:
            raise SystemExit(f"{e['key']}：既有止日 {e['period'].get('end')} 與候選 {c['period']['end']} 不同，兩說要並存，先列給 Tai")
save("r5-engagements.json", r5)

# ── R7 就任日
r7 = load("r7-commanders.json")
rc = {(c["unitKey"], c["name"]): c for c in sload("r7-candidates.json")["candidates"]}
for m in r7["commanders"]:
    k = (m["unitKey"], m["name"])
    if k in USABLE["R7"]:
        c = rc[k]; assert ok(c)
        m["citations"] = [x for x in m["citations"] if x.get("mergedFrom") != MARK] + [dict(clean_cite(x), mergedFrom=MARK) for x in c["citations"]]
        m["tenure"]["start"] = c["tenure"]["start"]; m["tenure"]["precision"]["start"] = c["tenure"]["precision"]["start"]
        m["tenure"]["startBasis"] = "source"
        m["tenure"]["startNote"] = c.get("note")
        report["R7"].append(f"{m['unitKey']} {m['name']} 起 {c['tenure']['start']}")
save("r7-commanders.json", r7)

# ── 來源
src = load("sources.json")
for k, v in NEW_SOURCES.items():
    if k not in src:
        report["sources"].append(k)
    src[k] = v
save("sources.json", src)

# ── gaps：搜尋查無、抓取被擋、被拒來源（避免第二輪重試）
gc = sload("gaps-candidates.json")
g = load("gaps.json")
g["gaps"] = [x for x in g["gaps"] if x.get("mergedFrom") != MARK]
add = []
for x in gc["noFind"]:
    add.append({"target": x["gapId"], "kind": "text_search_nofind", "note": x["why"], "checkedOn": "2026-11-18", "batch": x.get("batch")})
for url, x in gc["fetch"].items():
    if x.get("status") not in ("cached", "fetched"):
        add.append({"target": "source:" + (x.get("sourceKey") or url), "kind": "source_unavailable", "url": url,
                    "note": f"抓取狀態 {x.get('status')}：{x.get('why') or x.get('error') or ''}".strip("："), "checkedOn": x.get("checkedOn", "2026-11-18")})
for x in gc["sourcesRejected"]:
    add.append({"target": "source:" + x["url"], "kind": "source_rejected", "note": f"{x['what']}：{x['why']}", "checkedOn": "2026-11-18"})
for x in gc["notes"]:
    if x["kind"] == "decision_needed" and x["target"] == "source:da-digests-poland-1942":
        continue  # Tai 2026-11-18 已裁示：自成 us-wd-g2-1942
    add.append(dict(x))
for x in add:
    x["mergedFrom"] = MARK
g["gaps"] += add; report["gaps"] = len(add)
save("gaps.json", g)

print(json.dumps(report, ensure_ascii=False, indent=1))
