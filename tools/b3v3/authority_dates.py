#!/usr/bin/env python3
"""人物生卒日：從國家圖書館人名權威檔補缺漏或提高精度（Tai 2026-12-01「做，依照建議處理」）。

範圍：開發庫 5442 中有 Wikidata 編號，而且（缺生日或卒日）或（生卒日只到年／月）的人。
Wikidata 只當索引，取 GND（P227）、BnF（P268）編號，以及國籍（P27，只用來標出可能用舊曆的人）；
日期一律從權威檔讀：lobid.org GND JSON、catalogue.bnf.fr 權威紀錄。兩者都是 A（domain-policy：國家級權威機構）。
抓取一律經 tools/source_fetch.py（研究用 User-Agent，被擋就放棄，不繞過）。

判定（每人每欄分開）：
  - 兩個權威檔都有：日期相容（一個是另一個的前綴，例 1883 與 1883-05-05）→ 取精度高的；不相容 → 說法衝突，不寫，列給 Tai。
    例外：差距正好是新舊曆差（1800–1899 年 12 天、1900–1923 年 13 天）→ 照新曆規則（Tai 2026-12-01）主欄位記較晚的新曆日期，
    舊曆日期寫進證據說明。
  - 只有一個權威檔：寫入（一筆 A＝已查證）。但 1924 年前、國籍屬舊曆國家（俄、東歐、希臘、巴爾幹）的日期無法判斷曆法 → 不寫，列給 Tai。
  - 庫內已有日期：只有權威檔精度更高、且和庫內值相容才寫（提高精度）；不相容 → 列給 Tai，不改。
  - 身分：權威檔姓名（含異名）和庫內姓名對不上，或權威檔生卒年和庫內已有的年份不符 → 整人不寫，列出。
寫入：新增 leader_bio_field_citations（A、引文逐字取自存檔原文）、更新 leader_bios 日期欄、結案對應 field: 缺口；來源沿用 sources 表既有列（同網址），沒有才新增。

用法（repo 根目錄）：
  python3 -I tools/b3v3/authority_dates.py collect          # 上網查（可續跑，已抓過的走快取）→ .dev/b3v3/authority-dates-raw.json
  python3 -I tools/b3v3/authority_dates.py plan             # 判定 → v3/authority-dates.json、.dev/dbwrite/authority-dates.sql，ROLLBACK 演練
  python3 -I tools/b3v3/authority_dates.py plan --send --allow-write   # 備份、通知後才用
  補寫：plan --only <bioId,...> [--confirm-identity <bioId,...>]  → 只處理這些人，結果寫 authority-dates-followup.json
"""
import datetime, difflib, html, json, re, subprocess, sys, unicodedata, urllib.request, uuid
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
import source_fetch as SF  # noqa: E402
from battles import verify_quotes as VQ  # noqa: E402

RAW = REPO / ".dev/b3v3/authority-dates-raw.json"
OUT = REPO / "data/seed/leaders/b3-trial/full/v3/authority-dates.json"
SQLF = REPO / ".dev/dbwrite/authority-dates.sql"
DB = ["docker", "exec", "-i", "worldline-borders-dev-db", "psql", "-U", "worldline", "-d", "worldline_borders_dev", "-v", "ON_ERROR_STOP=1"]
TODAY = datetime.date.today().isoformat()
WHY = "Tai 2026-12-01「做，依照建議處理」：國家圖書館人名權威檔補生卒日"
# 1924 年前可能記舊曆的國籍（Wikidata P27；只當索引分類用）
JULIAN = {  # 俄國與蘇俄各政權、東歐與高加索、巴爾幹、希臘、鄂圖曼／土耳其（標籤見 2026-12-01 實際資料）
    "Q34266", "Q15180", "Q159", "Q2305208", "Q2184", "Q139319", "Q4398229", "Q61292", "Q212", "Q243610", "Q1508143", "Q133356",
    "Q184", "Q2895", "Q68678", "Q76236", "Q230", "Q245160", "Q399", "Q139670", "Q227", "Q206411", "Q131337", "Q330756",
    "Q211", "Q191", "Q37", "Q221457", "Q219", "Q218", "Q203493", "Q958291", "Q403", "Q241748", "Q15102440", "Q191077", "Q36704",
    "Q236", "Q3324486", "Q41", "Q12560", "Q43"}


def psql(sql, at=True):
    r = subprocess.run(DB + (["-At"] if at else []), input=sql, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stderr[:800])
    return r.stdout


def people():
    return json.loads(psql("""select json_agg(x) from (select id,name,name_zh,wikidata_qid q,birth_date::text bd,birth_date_precision bp,
      death_date::text dd,death_date_precision dp from leader_bios where retracted_at is null and not coalesce(is_test,false)
      and wikidata_qid is not null and (birth_date is null or death_date is null or birth_date_precision in ('year','month')
      or death_date_precision in ('year','month')) order by name) x;""").strip() or "[]")


def wd_claims(qids):
    ents = {}
    for i in range(0, len(qids), 50):
        url = "https://www.wikidata.org/w/api.php?action=wbgetentities&format=json&props=claims&ids=" + "|".join(qids[i:i + 50])
        req = urllib.request.Request(url, headers={"User-Agent": SF.UA + " (index lookup only)"})
        ents.update(json.load(urllib.request.urlopen(req, timeout=60))["entities"])
    val = lambda q, p: [c["mainsnak"]["datavalue"]["value"] for c in ents.get(q, {}).get("claims", {}).get(p, []) if c["mainsnak"].get("datavalue")]
    return {q: {"gnd": val(q, "P227"), "bnf": val(q, "P268"), "p27": [v["id"] for v in val(q, "P27")]} for q in qids}


DATE = r"(\d{4}(?:-\d{2}(?:-\d{2})?)?)"


def read_gnd(gid):
    url = f"https://lobid.org/gnd/{gid}.json"
    f = SF.get(url, who="authority_dates")
    rec = {"src": "GND", "url": url, "status": f["status"]}
    if f["status"] not in ("fetched", "cached"):
        return rec
    raw = Path(f["path"]).read_text(encoding="utf-8")
    d = json.loads(raw)
    rec["names"] = [d.get("preferredName")] + list(d.get("variantName") or [])
    for k, fld in (("dateOfBirth", "birth"), ("dateOfDeath", "death")):
        v = (d.get(k) or [None])[0]
        if v and re.fullmatch(DATE, v):
            m = re.search(r'"%s"\s*:\s*\[\s*"%s"\s*\]' % (k, re.escape(v)), raw)   # 引文逐字取自存檔原文
            rec[fld] = {"value": v, "quote": m.group(0) if m else None, "locator": k}
        elif v:
            rec[fld + "Unparsed"] = v
    return rec


def read_bnf(bid):
    url = f"https://catalogue.bnf.fr/ark:/12148/cb{bid}"
    f = SF.get(url, who="authority_dates")
    rec = {"src": "BnF", "url": url, "status": f["status"]}
    if f["status"] not in ("fetched", "cached"):
        return rec
    t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", Path(f["path"]).read_text(encoding="utf-8", errors="replace"))))
    m = re.search(r"<title>([^<]*)</title>", Path(f["path"]).read_text(encoding="utf-8", errors="replace"))
    rec["names"] = [html.unescape(m.group(1)).split("|")[0].strip()] if m else []
    for lab, fld in (("Naissance", "birth"), ("Mort", "death")):
        m = re.search(lab + r" : (\S[^:]*?)(?= Mort :| [A-ZÉ][a-zé]+[ (]| Forme| Source|$)", t)
        if not m:
            continue
        m2 = re.match(DATE + r"(?![\d.?])", m.group(1))
        if m2:
            rec[fld] = {"value": m2.group(1), "quote": f"{lab} : {m2.group(1)}", "locator": lab, "full": m.group(1)[:120]}
        else:
            rec[fld + "Unparsed"] = m.group(1)[:80]
    return rec


def collect():
    ppl = people()
    prev = {r["q"]: r for r in json.loads(RAW.read_text(encoding="utf-8"))} if RAW.exists() else {}   # 續跑：沿用已取得的索引
    wd = {q: {k: prev[q][k] for k in ("gnd", "bnf", "p27")} for q in prev}
    wd.update(wd_claims([p["q"] for p in ppl if p["q"] not in wd]) if any(p["q"] not in wd for p in ppl) else {})
    out = []
    for i, p in enumerate(ppl):
        w = wd.get(p["q"], {})
        rec = {**p, **w, "auth": []}
        old = {a["src"]: a for a in prev.get(p["q"], {}).get("auth", []) if a.get("status") in ("fetched", "cached")}
        for g in w.get("gnd", [])[:1]:
            rec["auth"].append(old.get("GND") or read_gnd(g))
        for b in w.get("bnf", [])[:1]:
            rec["auth"].append(old.get("BnF") or read_bnf(b))
        out.append(rec)
        if i % 25 == 0:
            print(i, len(ppl), p["name"], flush=True)
    RAW.parent.mkdir(parents=True, exist_ok=True)
    RAW.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("collected", len(out))


# ---------- 判定 ----------
def fold(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s or "").lower() if not unicodedata.combining(c))


def name_ok(dbnames, authnames):
    toks = lambda s: {t for t in re.split(r"[^a-z]+", fold(s)) if len(t) > 2}
    db = set().union(*(toks(n) for n in dbnames if n)) if any(dbnames) else set()
    best = 0.0
    for an in authnames or []:
        for a in toks(an):
            for d in db:
                best = max(best, difflib.SequenceMatcher(None, a, d).ratio())
    return best >= 0.8, round(best, 2)


PREC = {4: "year", 7: "month", 10: "day"}


def compatible(a, b):
    return a.startswith(b) or b.startswith(a)


def julian_gap(a, b):
    if len(a) != 10 or len(b) != 10:
        return None
    da, db_ = datetime.date.fromisoformat(a), datetime.date.fromisoformat(b)
    lo, hi = min(da, db_), max(da, db_)
    off = 12 if lo.year < 1900 else 13 if lo.year < 1924 else None
    return (lo.isoformat(), hi.isoformat()) if off and (hi - lo).days == off else None


def store_date(v):
    return {4: v + "-01-01", 7: v + "-01", 10: v}[len(v)]


def db_value(p, fld):
    v, pr = (p["bd"], p["bp"]) if fld == "birth" else (p["dd"], p["dp"])
    if not v:
        return None
    return v[:4] if pr == "year" else v[:7] if pr == "month" else v


CONFIRMED = set()   # --confirm-identity：人工確認過身分的 bioId（姓名拼法不同，程式比對不出）


def decide(p):
    auth = [a for a in p["auth"] if a.get("status") in ("fetched", "cached")]
    res = {"bioId": p["id"], "name": p["name"], "nameZh": p["name_zh"], "qid": p["q"], "write": [], "hold": [], "notes": []}
    if not auth:
        res["notes"].append("無權威檔編號或抓取失敗：" + "、".join(f"{a['src']} {a['status']}" for a in p["auth"]) if p["auth"] else "Wikidata 無 GND／BnF 編號")
        return res
    ok, score = name_ok([p["name"]], [n for a in auth for n in a.get("names") or []])
    if p["id"] in CONFIRMED:
        ok = True; res["notes"].append("身分經人工確認（--confirm-identity）")
    if not ok:
        res["hold"].append({"field": "*", "why": f"權威檔姓名和庫內姓名對不上（相似度 {score}）", "auth": [a.get("names", [])[:3] for a in auth]})
        return res
    for fld in ("birth", "death"):          # 身分：權威檔年份和庫內已有年份不符 → 整人不寫
        cur = db_value(p, fld)
        for a in auth:
            if cur and a.get(fld) and a[fld]["value"][:4] != cur[:4] and not julian_gap(a[fld]["value"], cur):
                if abs(int(a[fld]["value"][:4]) - int(cur[:4])) > 1:
                    res["hold"].append({"field": "*", "why": f"{a['src']} {fld} {a[fld]['value']} 和庫內 {cur} 年份差一年以上，身分或資料可疑"})
                    return res
    julian_risk = bool(set(p.get("p27") or []) & JULIAN)
    for fld in ("birth", "death"):
        field = fld + "Date"
        cur = db_value(p, fld)
        cands = [a for a in auth if a.get(fld) and a[fld]["quote"]]
        if not cands:
            continue
        vals = [a[fld]["value"] for a in cands]
        note_extra = ""
        if len(cands) == 2 and not compatible(*vals):
            jg = julian_gap(*vals)
            if not jg:
                res["hold"].append({"field": field, "why": "兩個權威檔說法不同（說法衝突）", "values": {a["src"]: a[fld]["value"] for a in cands}, "db": cur})
                continue
            old, new = jg
            chosen = [a for a in cands if a[fld]["value"] == new]
            other = [a for a in cands if a[fld]["value"] == old][0]
            note_extra = f"；{other['src']} 記 {old}，與此相差新舊曆差，判為舊曆日期（主欄位依 Tai 2026-12-01 規則記新曆）"
        else:
            best = max(len(v) for v in vals)
            chosen = [a for a in cands if len(a[fld]["value"]) == best]
            if julian_risk and best == 10 and int(vals[0][:4]) < 1924:
                res["hold"].append({"field": field, "why": "1924 年前、國籍屬舊曆國家，權威檔沒有標明曆法，無法判斷新舊曆", "values": {a["src"]: a[fld]["value"] for a in cands}, "db": cur})
                continue
        v = chosen[0][fld]["value"]
        if cur:
            if len(v) <= len(cur):
                continue                       # 沒有提高精度
            if not v.startswith(cur):
                if julian_gap(v, cur) or len(cur) < 10:
                    res["hold"].append({"field": field, "why": "權威檔和庫內現有值不相容，不改現有資料", "values": {a["src"]: a[fld]["value"] for a in cands}, "db": cur})
                    continue
        cites = []
        for a in chosen:
            q = a[fld]["quote"]
            cites.append({"src": a["src"], "url": a["url"], "quote": q, "locator": a[fld]["locator"],
                          "note": f"{'GND（德國國家圖書館）' if a['src'] == 'GND' else 'BnF（法國國家圖書館）'}人名權威檔{note_extra}"})
        res["write"].append({"field": field, "value": v, "precision": PREC[len(v)], "stored": store_date(v), "db": cur, "citations": cites,
                             "agree": [a["src"] for a in cands]})
    return res


def verbatim(c):
    path = SF.find(c["url"])
    if not path:
        return False
    raw = Path(path).read_text(encoding="utf-8", errors="replace")
    if c["src"] == "BnF":
        raw = html.unescape(re.sub(r"<[^>]+>", " ", raw))
    return VQ.norm(c["quote"]) in VQ.norm(raw)


def L(s):
    return "NULL" if s is None else "'" + str(s).replace("'", "''") + "'"


def plan(send, allow):
    data = json.loads(RAW.read_text(encoding="utf-8"))
    if ONLY:
        data = [p for p in data if p["id"] in ONLY]
    results = [decide(p) for p in data]
    bad = []
    for r in results:
        for w in r["write"]:
            for c in w["citations"]:
                if not verbatim(c):
                    bad.append((r["name"], w["field"], c["quote"]))
    if bad:
        raise SystemExit("引文在存檔原文找不到：" + json.dumps(bad, ensure_ascii=False))
    urls = sorted({c["url"] for r in results for w in r["write"] for c in w["citations"]})
    existing = {}
    if urls:   # 同一筆權威紀錄的其他網址寫法（http、.html、無副檔名）也算已登記，沿用既有 sources 列
        alias = {}
        for u in urls:
            base = u[:-5] if u.endswith(".json") else u
            for v in {u, base, base + ".html"}:
                alias[v] = u; alias[v.replace("https://", "http://")] = u
        rows = psql("select json_agg(json_build_object('id',id,'url',url)) from sources where url in (%s);" % ",".join(L(v) for v in alias)).strip()
        for x in sorted(json.loads(rows or "[]") or [], key=lambda x: x["url"] != alias[x["url"]]):
            existing.setdefault(alias[x["url"]], x["id"])
    names = {r["bioId"]: r for r in results}
    sql = ["-- " + WHY, "BEGIN;"]
    gnd_name = {}
    for p in data:
        for a in p["auth"]:
            if a.get("names"):
                gnd_name[a["url"]] = a["names"][0]
    for u in urls:
        if u in existing:
            continue
        sid = str(uuid.uuid4()); existing[u] = sid
        if "lobid" in u:
            t, pub, cat = f"{gnd_name.get(u) or ''} (GND {u.rsplit('/', 1)[1][:-5]})".strip(), "Deutsche Nationalbibliothek – GND（lobid.org, hbz）", "GND " + u.rsplit("/", 1)[1][:-5]
        elif "id.loc.gov" in u:
            t, pub, cat = gnd_name.get(u) or u.rsplit("/", 1)[1], "Library of Congress", "LCCN " + u.rsplit("/", 1)[1][:-5]
        elif "id.ndl.go.jp" in u:
            t, pub, cat = (gnd_name.get(u) or u.rsplit("/", 1)[1]) + " - Web NDL Authorities", "NDL 權威檔", "NDL " + u.rsplit("/", 1)[1][:-5]
        else:
            t, pub, cat = gnd_name.get(u) or u.rsplit("/", 1)[1], "Bibliothèque nationale de France, catalogue général (notice d'autorité)", None
        kind = "official_record" if "id.loc.gov" in u else "official_website" if "id.ndl.go.jp" in u else "dataset"   # 沿用 sources 表既有同網域列的類別
        sql.append("INSERT INTO sources (id,source_kind,title,publisher,url,catalog_id) VALUES (%s,%s,%s,%s,%s,%s);" % (L(sid), L(kind), L(t), L(pub), L(u), L(cat)))
    for r in results:
        for w in r["write"]:
            for c in w["citations"]:
                sql.append(("WITH ins AS (INSERT INTO leader_bio_field_citations (bio_id,field,source_id,locator,quote,quote_lang,evidence_note,accessed_on,grade,date_precision,policy_version) "
                            "VALUES (%s,%s,%s,%s,%s,NULL,%s,%s,'A',%s,'bio-2026-11-v0') RETURNING id) "
                            "UPDATE leader_bio_gaps g SET resolved_at=now(), resolved_by_citation_id=ins.id FROM ins WHERE g.bio_id=%s AND g.target=%s AND g.retracted_at IS NULL AND g.resolved_at IS NULL;")
                           % (L(r["bioId"]), L(w["field"]), L(existing[c["url"]]), L(c["locator"]), L(c["quote"]), L(c["note"]), L(TODAY), L(w["precision"]),
                              L(r["bioId"]), L("field:" + w["field"])))
            col = "birth" if w["field"] == "birthDate" else "death"
            sql.append("UPDATE leader_bios SET %s_date=%s, %s_date_precision=%s WHERE id=%s;" % (col, L(w["stored"]), col, L(w["precision"]), L(r["bioId"])))
    sql.append("COMMIT;")
    SQLF.parent.mkdir(parents=True, exist_ok=True)
    SQLF.write_text("\n".join(sql) + "\n", encoding="utf-8")
    nw = [w for r in results for w in r["write"]]
    summ = {"people": len(results), "peopleWritten": sum(1 for r in results if r["write"]), "fieldsWritten": len(nw),
            "newDates": sum(1 for w in nw if not w["db"]), "precisionUpgrades": sum(1 for w in nw if w["db"]),
            "byField": {f: sum(1 for w in nw if w["field"] == f) for f in ("birthDate", "deathDate")},
            "citations": sum(len(w["citations"]) for w in nw), "newSources": sum(1 for s in sql if s.startswith("INSERT INTO sources")),
            "julianConverted": sum(1 for w in nw if "新舊曆" in w["citations"][0]["note"]),
            "holds": sum(len(r["hold"]) for r in results), "noAuthority": sum(1 for r in results if r["notes"])}
    out = OUT if not ONLY else OUT.with_name(OUT.stem + "-followup.json")
    out.write_text(json.dumps({"generatedBy": "tools/b3v3/authority_dates.py", "decision": WHY, "summary": summ, "people": results},
                              ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(summ, ensure_ascii=False, indent=1))
    body = "\n".join(sql[:-1] + ["ROLLBACK;"]) + "\n"
    r = subprocess.run(DB + ["-1", "-q"], input=body, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit("ROLLBACK 演練失敗：" + r.stderr[:800])
    print("ROLLBACK 演練通過；SQL：", SQLF)
    if send:
        if not allow:
            raise SystemExit("需 --send --allow-write")
        r = subprocess.run(DB + ["-1", "-q"], input="\n".join(sql) + "\n", capture_output=True, text=True)
        if r.returncode:
            raise SystemExit("寫入失敗（整筆回滾）：" + r.stderr[:800])
        print("已寫入。")


ONLY = set()


if __name__ == "__main__":
    opt = lambda k: next((sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == k and i + 1 < len(sys.argv)), "")
    ONLY = set(opt("--only").split(",")) - {""}                 # 只處理這些 bioId（補寫用，避免重寫已寫入的人）
    CONFIRMED.update(set(opt("--confirm-identity").split(",")) - {""})
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "collect":
        collect()
    elif cmd == "plan":
        plan("--send" in sys.argv, "--allow-write" in sys.argv)
    else:
        raise SystemExit(__doc__)
