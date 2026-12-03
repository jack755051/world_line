#!/usr/bin/env python3
"""人物生卒日第二輪：還缺生日或卒日的人，加查美國國會圖書館（LoC）與日本國立國會圖書館（NDL）權威檔，
並為沒有 Wikidata 編號的人找編號（Tai 2026-12-02「做 1」）。沿用 authority_dates.py 的規則與函式。

和第一輪不同的地方：
  - 權威檔：GND、BnF 之外加 LoC（id.loc.gov，A，名稱權威檔 RWO 的 madsrdf:birthDate／deathDate，EDTF）
    與 NDL（id.ndl.go.jp，A，primaryTopic.dateOfBirth／dateOfDeath）。
  - 多個權威檔：所有值彼此相容（前綴關係）才取精度最高者；只有兩個不同的日值且正好差新舊曆，才依 §7 記新曆；其餘說法衝突。
  - 沒有 Wikidata 編號的人：用 Wikidata 搜尋（只當索引）找候選，只收「人類、標籤和庫內英文或中文姓名相符、
    生卒年和庫內任職年份吻合（出生早於最早任職 15 年以上，卒年不早於最後一次就任）」而且只有一個候選的。
  - 所有人：權威檔的生卒年也要和庫內任職年份吻合，不吻合整人不寫。
  - 中日文姓名：庫內中文名出現在權威檔名稱（含異名）裡就算相符。

用法（repo 根目錄）：
  python3 -I tools/b3v3/authority_dates2.py collect      # → .dev/b3v3/authority-dates2-raw.json（可續跑）
  python3 -I tools/b3v3/authority_dates2.py plan [--send --allow-write] [--only id,..] [--confirm-identity id,..]
"""
import json, re, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import authority_dates as A  # noqa: E402
SF = A.SF
_VERBATIM1 = A.verbatim

RAW = A.REPO / ".dev/b3v3/authority-dates2-raw.json"
OUT = A.REPO / "data/seed/leaders/b3-trial/full/v3/authority-dates2.json"
A.WHY = "Tai 2026-12-02「做 1」：國家圖書館人名權威檔（含 LoC、NDL）補生卒日第二輪"
LABEL = {"GND": "GND（德國國家圖書館）", "BnF": "BnF（法國國家圖書館）", "LoC": "LoC（美國國會圖書館）", "NDL": "NDL（日本國立國會圖書館）"}
CJK = re.compile(r"[぀-ヿ㐀-鿿]")


def wd(params):
    url = "https://www.wikidata.org/w/api.php?" + urllib.parse.urlencode({**params, "format": "json"})
    for i in range(5):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": SF.UA + " (index lookup only)"}), timeout=60))
        except urllib.error.HTTPError as e:
            if e.code != 429 or i == 4:
                raise
            time.sleep(int(e.headers.get("Retry-After") or 30))


def people():
    return json.loads(A.psql("""select json_agg(x) from (select b.id,b.name,b.name_zh,b.wikidata_qid q,b.birth_date::text bd,b.birth_date_precision bp,
      b.death_date::text dd,b.death_date_precision dp,
      (select min(extract(year from lower(pp.period)))::int from (select period from person_positions where bio_id=b.id and retracted_at is null
         union all select period from person_roles where bio_id=b.id and retracted_at is null) pp) y0,
      (select max(extract(year from lower(pp.period)))::int from (select period from person_positions where bio_id=b.id and retracted_at is null
         union all select period from person_roles where bio_id=b.id and retracted_at is null) pp) y1
      from leader_bios b where b.retracted_at is null and not coalesce(b.is_test,false) and (b.birth_date is null or b.death_date is null) order by b.name) x;""").strip() or "[]")


def life_ok(by, dy, y0, y1):
    if y0 is None:
        return True
    return (by is None or by <= y0 - 15) and (dy is None or dy >= y1)


def find_qid(p):
    """沒有編號的人：Wikidata 搜尋只當索引，回傳 (qid 或 None, 說明)。"""
    ids = []
    for term, lang in ((p["name"], "en"), (p["name_zh"], "zh")):
        if term:
            ids += [x["id"] for x in wd({"action": "wbsearchentities", "search": term, "language": lang, "type": "item", "limit": 7}).get("search", [])]
    ids = list(dict.fromkeys(ids))
    if not ids:
        return None, "Wikidata 搜尋無結果"
    ents = wd({"action": "wbgetentities", "ids": "|".join(ids), "props": "claims|labels|aliases"})["entities"]
    ok = []
    for q, e in ents.items():
        c = e.get("claims", {})
        if "Q5" not in [x["mainsnak"].get("datavalue", {}).get("value", {}).get("id") for x in c.get("P31", [])]:
            continue
        labs = [v["value"] for v in e.get("labels", {}).values()] + [a["value"] for v in e.get("aliases", {}).values() for a in v]
        if not any(A.fold(l) == A.fold(p["name"]) or (p["name_zh"] and l == p["name_zh"]) for l in labs):
            continue
        yr = lambda prop: next((int(x["mainsnak"]["datavalue"]["value"]["time"][1:5]) for x in c.get(prop, []) if x["mainsnak"].get("datavalue")), None)
        if not life_ok(yr("P569"), yr("P570"), p["y0"], p["y1"]):
            continue
        ok.append(q)
    if len(ok) == 1:
        return ok[0], f"Wikidata 搜尋候選唯一：{ok[0]}"
    return None, f"Wikidata 搜尋符合的候選 {len(ok)} 個：{'、'.join(ok) or '無'}"


def claims(qids):
    out = {}
    for i in range(0, len(qids), 50):
        ents = wd({"action": "wbgetentities", "ids": "|".join(qids[i:i + 50]), "props": "claims"})["entities"]
        for q, e in ents.items():
            v = lambda p: [c["mainsnak"]["datavalue"]["value"] for c in e.get("claims", {}).get(p, []) if c["mainsnak"].get("datavalue")]
            out[q] = {"gnd": v("P227"), "bnf": v("P268"), "loc": v("P244"), "ndl": v("P349"), "p27": [x["id"] for x in v("P27")]}
    return out


def read_loc(lid):
    url = f"https://id.loc.gov/authorities/names/{lid}.json"
    f = SF.get(url, who="authority_dates2")
    rec = {"src": "LoC", "url": url, "status": f["status"]}
    if f["status"] not in ("fetched", "cached"):
        return rec
    raw = Path(f["path"]).read_text(encoding="utf-8")
    nodes = {n.get("@id"): n for n in json.loads(raw) if isinstance(n, dict)}
    M = "http://www.loc.gov/mads/rdf/v1#"
    main = nodes.get(f"http://id.loc.gov/authorities/names/{lid}", {})
    names = [x.get("@value") for x in main.get(M + "authoritativeLabel", [])]
    for v in main.get(M + "hasVariant", []):
        names += [x.get("@value") for x in nodes.get(v.get("@id"), {}).get(M + "variantLabel", [])]
    rec["names"] = [n for n in names if n]
    rwo = nodes.get(f"http://id.loc.gov/rwo/agents/{lid}", {})
    for k, fld in (("birthDate", "birth"), ("deathDate", "death")):
        vals = [x.get("@value") for x in rwo.get(M + k, [])]
        if len(vals) == 1 and vals[0] and re.fullmatch(A.DATE, vals[0]):
            m = re.search(r'"@value"\s*:\s*"%s"' % re.escape(vals[0]), raw)
            rec[fld] = {"value": vals[0], "quote": m.group(0) if m else None, "locator": f"RWO madsrdf:{k}（EDTF）"}
        elif vals:
            rec[fld + "Unparsed"] = vals
    return rec


def read_ndl(nid):
    url = f"https://id.ndl.go.jp/auth/ndlna/{nid}.json"
    f = SF.get(url, who="authority_dates2")
    rec = {"src": "NDL", "url": url, "status": f["status"]}
    if f["status"] not in ("fetched", "cached"):
        return rec
    raw = Path(f["path"]).read_text(encoding="utf-8")
    d = json.loads(raw)
    pt = d.get("primaryTopic") or {}
    rec["names"] = [pt.get("name"), (d.get("prefLabel") or {}).get("literalForm")] + [a.get("literalForm") for a in d.get("altLabel") or [] if isinstance(a, dict)]
    rec["names"] = [n for n in rec["names"] if n]
    for k, fld in (("dateOfBirth", "birth"), ("dateOfDeath", "death")):
        v = pt.get(k)
        if v and re.fullmatch(A.DATE, v):
            m = re.search(r'"%s"\s*:\s*"%s"' % (k, re.escape(v)), raw)
            rec[fld] = {"value": v, "quote": m.group(0) if m else None, "locator": f"primaryTopic.{k}"}
        elif v:
            rec[fld + "Unparsed"] = v
    return rec


def collect():
    ppl = people()
    prev = {r["id"]: r for r in json.loads(RAW.read_text(encoding="utf-8"))} if RAW.exists() else {}
    for p in ppl:
        if p["q"]:
            continue
        if p["id"] in prev and prev[p["id"]].get("qidNote"):
            p["q"], p["qidNote"] = prev[p["id"]].get("q"), prev[p["id"]]["qidNote"]
        else:
            p["q"], p["qidNote"] = find_qid(p)
            p["qidFromSearch"] = bool(p["q"])
    need = [p["q"] for p in ppl if p["q"] and not (p["id"] in prev and "gnd" in prev[p["id"]])]
    cl = claims(need) if need else {}
    out = []
    for i, p in enumerate(ppl):
        w = cl.get(p["q"]) or {k: prev.get(p["id"], {}).get(k, []) for k in ("gnd", "bnf", "loc", "ndl", "p27")}
        rec = {**p, **w, "qidFromSearch": p.get("qidFromSearch") or prev.get(p["id"], {}).get("qidFromSearch", False), "auth": []}
        old = {a["src"]: a for a in prev.get(p["id"], {}).get("auth", []) if a.get("status") in ("fetched", "cached")}
        for key, src, fn in (("gnd", "GND", A.read_gnd), ("bnf", "BnF", A.read_bnf), ("loc", "LoC", read_loc), ("ndl", "NDL", read_ndl)):
            for x in w.get(key, [])[:1]:
                try:
                    rec["auth"].append(old.get(src) or fn(x))
                except ValueError as e:          # 回應不是預期格式（例：合併過的舊編號），記下不用
                    rec["auth"].append({"src": src, "id": x, "status": "unparsable", "why": str(e)[:120]})
        out.append(rec)
        if i % 25 == 0:
            print(i, len(ppl), p["name"], flush=True)
            RAW.write_text(json.dumps(out + [prev[k] for k in prev if k not in {o["id"] for o in out}], ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    RAW.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("collected", len(out))


def names_match(p, authnames):
    if p["id"] in A.CONFIRMED:
        return True, "人工確認"
    zh = "".join(CJK.findall(p.get("name_zh") or "")) or "".join(CJK.findall(p["name"]))
    if zh:
        for n in authnames:
            if zh in "".join(CJK.findall(n or "")):
                return True, "中日文姓名相符"
    ok, s = A.name_ok([p["name"]], authnames)
    return ok, f"拉丁字母姓名相似度 {s}"


def heading_years(a):
    """標目（第一個名稱）裡的「生年-卒年」；BnF 是「(1889-1967)」。沒有就 None。"""
    m = re.search(r"(?<!\d)(\d{4})-(\d{4})?(?!\d)", (a.get("names") or [""])[0] or "")
    return (m.group(1), m.group(2)) if m else None


def note_years(a, fld):
    """LoC：紀錄內引用說明（citationNote 等）出現的「b. YYYY」／「d. YYYY」年份。"""
    if a["src"] != "LoC":
        return set()
    path = SF.find(a["url"])
    t = Path(path).read_text(encoding="utf-8", errors="replace") if path else ""
    return set(re.findall(r"\b%s\. ?(?:ca\. ?)?(\d{4})" % ("b" if fld == "birth" else "d"), t))


def decide(p):
    auth = [a for a in p["auth"] if a.get("status") in ("fetched", "cached")]
    res = {"bioId": p["id"], "name": p["name"], "nameZh": p["name_zh"], "qid": p["q"], "qidFromSearch": p.get("qidFromSearch"),
           "write": [], "hold": [], "notes": [p["qidNote"]] if p.get("qidNote") else []}
    if not auth:
        res["notes"].append("沒有可用的權威檔" + ("：" + "、".join(f"{a['src']} {a['status']}" for a in p["auth"]) if p["auth"] else "編號"))
        return res
    ok, how = names_match(p, [n for a in auth for n in a.get("names") or []])
    if not ok:
        res["hold"].append({"field": "*", "why": f"權威檔姓名和庫內姓名對不上（{how}）", "auth": {a["src"]: (a.get("names") or [])[:3] for a in auth}})
        return res
    yrs = lambda fld: {int(a[fld]["value"][:4]) for a in auth if a.get(fld)}
    by, dy = yrs("birth"), yrs("death")
    if not all(life_ok(b, d, p["y0"], p["y1"]) for b in (by or {None}) for d in (dy or {None})):
        res["hold"].append({"field": "*", "why": f"權威檔生卒年 {sorted(by)}／{sorted(dy)} 和庫內任職年份 {p['y0']}–{p['y1']} 不吻合，身分可疑"})
        return res
    for fld in ("birth", "death"):
        cur = A.db_value(p, fld)
        if cur:
            if any(a.get(fld) and a[fld]["value"][:4] != cur[:4] and not A.julian_gap(a[fld]["value"], cur) and abs(int(a[fld]["value"][:4]) - int(cur[:4])) > 1 for a in auth):
                res["hold"].append({"field": "*", "why": f"權威檔 {fld} 年份和庫內 {cur} 差一年以上，身分或資料可疑"})
                return res
    julian_risk = bool(set(p.get("p27") or []) & A.JULIAN)
    for fld in ("birth", "death"):
        field, cur = fld + "Date", A.db_value(p, fld)
        if cur:
            continue                       # 這輪只補缺的
        cands = [a for a in auth if a.get(fld) and a[fld]["quote"]]
        bad = [a["src"] for a in cands if (heading_years(a) and heading_years(a)[0 if fld == "birth" else 1] not in (None, a[fld]["value"][:4]))
               or (note_years(a, fld) - {a[fld]["value"][:4]})]
        if bad:                            # 同一權威檔的標目年份和日期欄位不一致
            res["hold"].append({"field": field, "why": f"{'、'.join(bad)} 標目年份和日期欄位不一致（權威檔內部矛盾）",
                                "values": {a["src"]: a[fld]["value"] for a in cands}, "headings": {a["src"]: a["names"][0] for a in cands if a["src"] in bad}})
            continue
        if not cands:
            continue
        vals = {a["src"]: a[fld]["value"] for a in cands}
        best = max(vals.values(), key=len)
        note = ""
        if all(A.compatible(v, best) for v in vals.values()):
            if julian_risk and len(best) == 10 and int(best[:4]) < 1924:
                res["hold"].append({"field": field, "why": "1924 年前、國籍屬舊曆國家，權威檔沒有標明曆法，無法判斷新舊曆", "values": vals})
                continue
            chosen = [a for a in cands if a[fld]["value"] == best]
        else:
            days = sorted({v for v in vals.values() if len(v) == 10})
            jg = A.julian_gap(*days) if len(days) == 2 else None
            if not jg or not all(A.compatible(v, jg[0]) or A.compatible(v, jg[1]) for v in vals.values()):
                res["hold"].append({"field": field, "why": "權威檔說法不同（說法衝突）", "values": vals})
                continue
            best = jg[1]
            chosen = [a for a in cands if a[fld]["value"] == best]
            olds = "、".join(s for s, v in vals.items() if v == jg[0])
            note = f"；{olds} 記 {jg[0]}，與此相差新舊曆差，判為舊曆日期（主欄位依 Tai 2026-12-01 規則記新曆）"
        cites = [{"src": a["src"], "url": a["url"], "quote": a[fld]["quote"], "locator": a[fld]["locator"],
                  "note": LABEL[a["src"]] + "人名權威檔" + note + ("；權威檔經 Wikidata 搜尋找到（只當索引），身分以姓名與任職年份核對" if p.get("qidFromSearch") else "")}
                 for a in chosen]
        res["write"].append({"field": field, "value": best, "precision": A.PREC[len(best)], "stored": A.store_date(best), "db": None,
                             "citations": cites, "agree": sorted(vals)})
    return res


def verbatim(c):
    if c["src"] == "BnF":
        return _VERBATIM1(c)
    path = SF.find(c["url"])
    return bool(path) and A.VQ.norm(c["quote"]) in A.VQ.norm(Path(path).read_text(encoding="utf-8", errors="replace"))


if __name__ == "__main__":
    opt = lambda k: next((sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == k and i + 1 < len(sys.argv)), "")
    A.ONLY = set(opt("--only").split(",")) - {""}
    A.CONFIRMED.update(set(opt("--confirm-identity").split(",")) - {""})
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "collect":
        collect()
    elif cmd == "plan":
        A.RAW, A.OUT, A.decide, A.verbatim = RAW, OUT, decide, verbatim
        A.plan("--send" in sys.argv, "--allow-write" in sys.argv)
    else:
        raise SystemExit(__doc__)
