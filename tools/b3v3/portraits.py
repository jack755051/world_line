#!/usr/bin/env python3
"""人物照片批次補齊（Tai 2026-12-03「好」：先做照片）。

來源規則：docs/source-rules.md §3 圖片——只收公有領域或 CC 授權；逐張記授權、作者（或典藏機構）、原始頁面、取得日期；
Wikimedia Commons 可當圖片來源（只限取圖，Commons／Wikipedia 文字不當事實出處）。

流程：
  1. 找圖：庫內有 Wikidata 編號的人讀 P18（Wikidata 只當索引）。沒有編號的人用 Wikidata 搜尋找候選，
     只收「人類、標籤和庫內英文或中文姓名相符、只有一個候選」，而且身分要能用庫內資料核對：
     有任職年份就看生卒年吻合（出生早於最早任職 15 年以上、卒年不早於最後一次就任）；
     沒有任職年份就要庫內生年或卒年和索引相同；兩者都沒有不收（避免放錯人的臉）。
  2. 授權：Commons API extmetadata 逐張讀。NonFree 一律不收。
       CC0 → cc0；CC BY x.y → cc_by；CC BY-SA x.y → cc_by_sa（含各國版本）；
       公有領域：分類含 PD-USGov → us_federal_pd；分類屬「保護期已過」類（PD-old／PD-anon／expired／not renewed／1996／oldphoto／
       simple photos 等）→ pd_expired；其他公有領域理由（PD-self、PD-ineligible、官方文件豁免…）DB 沒有對應代碼，列「待決」不寫。
       其他授權（GFDL only、fair use、不明）不收。
  3. plan：只寫庫內還沒有照片的人；就地更新 leader_bios 照片欄並 version+1（11-07、11-14 前例）；ROLLBACK 演練；
     --send --allow-write 才寫（寫前 pg_dump）。

用法（repo 根目錄）：
  python3 -I tools/b3v3/portraits.py collect          # → .dev/b3v3/portraits-raw.json（可續跑）
  python3 -I tools/b3v3/portraits.py plan [--send --allow-write] [--only id,...] [--exclude id,...]
"""
import datetime, html, json, re, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import authority_dates as A  # noqa: E402
import authority_dates2 as A2  # noqa: E402

REPO = A.REPO
RAW = REPO / ".dev/b3v3/portraits-raw.json"
OUT = REPO / f"data/seed/leaders/portraits/portraits-{datetime.date.today():%Y%m%d}.json"
SQL = REPO / ".dev/dbwrite/portraits.sql"
TODAY = datetime.date.today().isoformat()
DECISION = "Tai 2026-12-03「好」：人物照片批次補齊（Wikidata P18 只當索引找檔名；授權以 Commons API extmetadata 逐張確認；只收公有領域／CC）"
UA = A.SF.UA + " (portrait license check)"
COMMONS = "https://commons.wikimedia.org/w/api.php"

# pd_other 不收的理由：上傳者自稱自己拍（歷史人物照多半不實）、Commons 標待查（Tai 2026-12-03「1.也做」）
PD_DOUBT = re.compile(r"PD[- ]self|to be checked|own work|needing review|disputed", re.I)
PD_FED = re.compile(r"PD[- ]?USGov|PD US Government|PD[- ]US[- ](Army|Navy|Air Force|Marines?|Coast Guard|Military|Congress|NARA|DOD|DoD|NOAA|NASA)", re.I)
PD_EXPIRED = re.compile(r"PD[- ]old|PD Old|PD[- ]anon|expired|not[ _-]?renewed|PD[- ]?1996|PD China 1996|oldphoto|simple photos|"
                        r"PD[- ]US[- ](no[ _-]notice|19\d\d|pre|unpublished)|PD[- ]1923|PD[- ]Art|PD Sweden|PD[- ]Japan|PD Finland|"
                        r"PD[- ]RusEmpire|PD[- ]Bain|PD[- ]UKGov|"
                        r"died more than \d+ years ago|PD[- ]Ottoman|PD[- ]Russia[- ]1996|PD Iceland 50|URAA|PD[- ]Harris[- ]Ewing|PD[- ]National Photo Company", re.I)   # 補：帝俄作品、Bain 1929 前新聞照、英國官方著作權期滿；分類名直接寫明保護期已過的各國類別（作者歿逾 70／80 年、鄂圖曼、俄 1996、冰島 50 年、URAA、Harris & Ewing、National Photo Company）（Tai 2026-12-03「只收『保護期已過』類」）


def get_json(url, params):
    full = url + "?" + urllib.parse.urlencode({**params, "format": "json"})
    for i in range(6):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(full, headers={"User-Agent": UA}), timeout=60))
        except urllib.error.HTTPError as e:
            if e.code not in (429, 503) or i == 5:
                raise
            wait = min(int(e.headers.get("Retry-After") or 30), 120)
            print(f"  {e.code}，等 {wait} 秒", flush=True)
            time.sleep(wait)


def people():
    return json.loads(A.psql("""select json_agg(x) from (select b.id,b.name,b.name_zh,b.wikidata_qid q,
      extract(year from b.birth_date)::int by, extract(year from b.death_date)::int dy,
      (select min(extract(year from lower(pp.period)))::int from (select period from person_positions where bio_id=b.id and retracted_at is null
         union all select period from person_roles where bio_id=b.id and retracted_at is null
         union all select valid_period from leader_records where person_id=b.id and retracted_at is null) pp) y0,
      (select max(extract(year from lower(pp.period)))::int from (select period from person_positions where bio_id=b.id and retracted_at is null
         union all select period from person_roles where bio_id=b.id and retracted_at is null
         union all select valid_period from leader_records where person_id=b.id and retracted_at is null) pp) y1
      from leader_bios b where b.retracted_at is null and not coalesce(b.is_test,false) and b.portrait_url is null order by b.name) x;""").strip() or "[]")


def year(c, prop):
    return next((int(x["mainsnak"]["datavalue"]["value"]["time"][1:5]) for x in c.get(prop, []) if x["mainsnak"].get("datavalue")), None)


def search_qid(p):
    """沒有編號的人：Wikidata 搜尋只當索引；身分核對見檔頭。"""
    ids = []
    for term, lang in ((p["name"], "en"), (p["name_zh"], "zh")):
        if term:
            ids += [x["id"] for x in get_json("https://www.wikidata.org/w/api.php",
                                               {"action": "wbsearchentities", "search": term, "language": lang, "type": "item", "limit": 7}).get("search", [])]
    ids = list(dict.fromkeys(ids))
    if not ids:
        return None, "Wikidata 搜尋無結果"
    ents = get_json("https://www.wikidata.org/w/api.php", {"action": "wbgetentities", "ids": "|".join(ids), "props": "claims|labels|aliases"})["entities"]
    ok = []
    for q, e in ents.items():
        c = e.get("claims", {})
        if "Q5" not in [x["mainsnak"].get("datavalue", {}).get("value", {}).get("id") for x in c.get("P31", [])]:
            continue
        labs = [v["value"] for v in e.get("labels", {}).values()] + [a["value"] for v in e.get("aliases", {}).values() for a in v]
        if not any(A.fold(l) == A.fold(p["name"]) or (p["name_zh"] and l == p["name_zh"]) for l in labs):
            continue
        by, dy = year(c, "P569"), year(c, "P570")
        if p["y0"] is not None:
            if not A2.life_ok(by, dy, p["y0"], p["y1"]):
                continue
        elif not ((p["by"] and by == p["by"]) or (p["dy"] and dy == p["dy"])):
            continue
        ok.append(q)
    if len(ok) == 1:
        return ok[0], f"Wikidata 搜尋候選唯一且身分吻合：{ok[0]}"
    return None, f"Wikidata 搜尋符合的候選 {len(ok)} 個：{'、'.join(ok) or '無'}"


def p18(qids):
    out = {}
    for i in range(0, len(qids), 50):
        ents = get_json("https://www.wikidata.org/w/api.php", {"action": "wbgetentities", "ids": "|".join(qids[i:i + 50]), "props": "claims"})["entities"]
        for q, e in ents.items():
            out[q] = [c["mainsnak"]["datavalue"]["value"] for c in e.get("claims", {}).get("P18", []) if c["mainsnak"].get("datavalue")]
        time.sleep(1)
    return out


def strip_html(s):
    s = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()
    return re.sub(r"^(.+?)(?: \1)+$", r"\1", s)   # Commons 常把同一名字放兩次（Unknown author Unknown author）


def commons(files):
    out = {}
    for i in range(0, len(files), 10):
        r = get_json(COMMONS, {"action": "query", "titles": "|".join("File:" + f for f in files[i:i + 10]), "prop": "imageinfo",
                               "iiprop": "extmetadata|url", "maxlag": "5"})
        norm = {n["to"]: n["from"] for n in r["query"].get("normalized", [])}
        for pg in r["query"]["pages"].values():
            title = pg["title"]
            name = norm.get(title, title)[5:]
            info = (pg.get("imageinfo") or [{}])[0]
            out[name] = {"title": title, "missing": "missing" in pg, "descriptionUrl": info.get("descriptionurl"),
                         "meta": {k: v.get("value") for k, v in (info.get("extmetadata") or {}).items()}}
        print(f"  commons {min(i + 10, len(files))}/{len(files)}", flush=True)
        time.sleep(4)
    return out


def save(out):
    RAW.parent.mkdir(parents=True, exist_ok=True)
    tmp = RAW.with_suffix(".tmp")
    tmp.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    tmp.replace(RAW)


def images(out, ids):
    """P18 → Commons 授權；結果記進 out，已查過的檔不重查。"""
    cm = out.setdefault("_commons", {})
    qids = sorted({out[i]["q"] for i in ids if out[i].get("q") and "p18" not in out[i]})
    imgs = p18(qids) if qids else {}
    for i in ids:
        if out[i].get("q") and "p18" not in out[i]:
            out[i]["p18"] = imgs.get(out[i]["q"], [])
    need = sorted({out[i]["p18"][0] for i in ids if out[i].get("p18")} - set(cm))
    print("Commons 要查", len(need), flush=True)
    for k in range(0, len(need), 50):
        cm.update(commons(need[k:k + 50]))
        save(out)


def collect():
    """先處理庫內已有編號的人（P18＋授權），再替沒有編號的人搜尋（每人存檔，可續跑）。
    第二輪生卒日（authority-dates2-raw.json）已搜過且有任職年份可核對的編號直接沿用，不重搜。"""
    out = json.loads(RAW.read_text(encoding="utf-8")) if RAW.exists() else {}
    ppl = people()
    print("沒有照片的人", len(ppl), flush=True)
    for p in ppl:
        old = out.get(p["id"]) or {}
        out[p["id"]] = {**p, **{k: old[k] for k in ("q", "qidNote", "qidFromSearch", "p18") if k in old and not p["q"]}}
        out[p["id"]].setdefault("qidFromSearch", False)
    known = [p["id"] for p in ppl if p["q"]]
    images(out, known)
    save(out)
    prior = {}
    a2 = REPO / ".dev/b3v3/authority-dates2-raw.json"
    if a2.exists():
        for r in json.loads(a2.read_text(encoding="utf-8")):
            if r.get("q") and r.get("qidFromSearch") and r.get("y0") is not None:
                prior[r["id"]] = (r["q"], "沿用生卒日第二輪的搜尋結果（" + (r.get("qidNote") or "") + "）")
    todo = [i for i in out if i != "_commons" and not out[i].get("q") and "qidNote" not in out[i]]
    print("要找編號", len(todo), "其中沿用第二輪", sum(1 for i in todo if i in prior), flush=True)
    for n, i in enumerate(todo, 1):
        p = out[i]
        if i in prior:
            p["q"], p["qidNote"] = prior[i]
        else:
            p["q"], p["qidNote"] = search_qid(p)
            time.sleep(2)
        p["qidFromSearch"] = bool(p["q"])
        if n % 10 == 0:
            save(out); print(f"  搜尋 {n}/{len(todo)}", flush=True)
    save(out)
    images(out, [i for i in out if i != "_commons" and out[i].get("qidFromSearch")])
    save(out)
    print("寫入", RAW)


def license_of(meta):
    """→ (code, licenseUrl, 理由) 或 (None, None, 不收／待決理由)。"""
    if str(meta.get("NonFree", "")).lower() == "true":
        return None, None, "不收：Commons 標示非自由授權"
    short = meta.get("LicenseShortName") or ""
    lic = (meta.get("License") or "").lower()
    url = meta.get("LicenseUrl")
    cats = [c for c in (meta.get("Categories") or "").split("|") if c]
    if lic == "cc0" or short.upper().startswith("CC0"):
        return "cc0", url or "https://creativecommons.org/publicdomain/zero/1.0/", short
    if re.match(r"cc-by-sa-\d", lic) or re.match(r"CC BY-SA \d", short):
        return ("cc_by_sa", url, short) if url else (None, None, "不收：CC BY-SA 但沒有授權網址")
    if re.match(r"cc-by-\d", lic) or re.match(r"CC BY \d", short):
        return ("cc_by", url, short) if url else (None, None, "不收：CC BY 但沒有授權網址")
    if lic == "pd" or short.lower().startswith("public domain"):
        pdcats = [c for c in cats if re.search(r"PD|public domain", c, re.I)]
        pdcats.sort(key=lambda c: bool(re.search(r"missing SDC|CC-PD-Mark", c)))   # 維護用分類排後面，依據優先引授權分類
        if any(PD_FED.search(c) for c in pdcats):
            c = next(c for c in pdcats if PD_FED.search(c))
            return "us_federal_pd", "https://commons.wikimedia.org/wiki/Category:" + urllib.parse.quote(c.replace(" ", "_")), c
        hit = next((c for c in pdcats if PD_EXPIRED.search(c)), None)
        if hit:
            return "pd_expired", "https://commons.wikimedia.org/wiki/Category:" + urllib.parse.quote(hit.replace(" ", "_")), hit
        if not pdcats:
            return None, None, "待決：公有領域但分類未標理由"
        bad = next((c for c in pdcats if PD_DOUBT.search(c)), None)
        if bad:
            return None, None, f"不收：公有領域理由存疑（{bad}）"
        return "pd_other", "https://commons.wikimedia.org/wiki/Category:" + urllib.parse.quote(pdcats[0].replace(" ", "_")), pdcats[0]
    return None, None, f"不收：授權 {short or lic or '不明'} 不在允許清單"


def decide(p, cm):
    if not p.get("q"):
        return {"status": "no_qid", "why": p.get("qidNote") or "無 Wikidata 編號"}
    if not p.get("p18"):
        return {"status": "no_image", "why": f"{p['q']} 沒有 P18"}
    f = p["p18"][0]
    c = cm.get(f)
    if not c or c.get("missing"):
        return {"status": "error", "why": f"Commons 查不到 {f}"}
    meta = c["meta"]
    code, lurl, basis = license_of(meta)
    if not code:
        return {"status": "hold" if basis.startswith("待決") else "rejected", "why": basis, "file": f}
    author = strip_html(meta.get("Artist")) or "Unknown author"
    credit = strip_html(meta.get("Credit"))
    attr = strip_html(meta.get("Attribution"))
    lic_txt = {"cc0": "CC0", "cc_by": basis, "cc_by_sa": basis, "us_federal_pd": f"public domain ({basis})", "pd_expired": f"public domain ({basis})",
               "pd_other": f"public domain ({basis})"}[code]
    attribution = f"{attr or author}, {lic_txt}, via Wikimedia Commons"
    restr = meta.get("Restrictions") or ""
    note = f"Commons extmetadata：LicenseShortName={meta.get('LicenseShortName')}；License={meta.get('License')}；依據={basis}；Artist={author[:120]}"
    if credit:
        note += f"；Credit={credit[:160]}"
    if restr:
        note += f"；Restrictions={restr}"
    if p.get("qidFromSearch"):
        note += f"；身分：{p.get('qidNote')}"
    if p.get("imgVia"):
        note += f"；圖檔經由 {p['imgVia']} 找到（Wikipedia 只當索引，授權以 Commons 檔案頁為準）"
    fname = f.replace(" ", "_")
    return {"status": "ok", "bioId": p["id"], "name": p["name"], "nameZh": p["name_zh"], "qid": p["q"], "qidFromSearch": p.get("qidFromSearch", False),
            "url": "https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(fname) + "?width=400",
            "sourceUrl": c.get("descriptionUrl") or "https://commons.wikimedia.org/wiki/File:" + urllib.parse.quote(fname),
            "author": author[:500], "licenseCode": code, "licenseUrl": lurl, "attribution": attribution[:1000],
            "retrievedOn": TODAY, "checkNote": note}


def plan():
    send, allow = "--send" in sys.argv, "--allow-write" in sys.argv
    opt = lambda k: next((sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == k and i + 1 < len(sys.argv)), None)
    only = set((opt("--only") or "").split(",")) - {""}
    exclude = set((opt("--exclude") or "").split(",")) - {""}
    raw = json.loads(RAW.read_text(encoding="utf-8"))
    cm = raw.pop("_commons", {})
    have = set(json.loads(A.psql("select coalesce(json_agg(id),'[]') from leader_bios where portrait_url is not null;").strip()))
    rows, tally = [], {}
    for bid, p in raw.items():
        if (only and bid not in only) or bid in exclude:
            continue
        d = decide(p, cm)
        d.setdefault("bioId", bid); d.setdefault("name", p["name"]); d.setdefault("nameZh", p["name_zh"])
        if d["status"] == "ok" and bid in have:
            d = {**d, "status": "already"}
        tally[d["status"]] = tally.get(d["status"], 0) + 1
        rows.append(d)
    ok = [r for r in rows if r["status"] == "ok"]
    lic = {}
    for r in ok:
        lic[r["licenseCode"]] = lic.get(r["licenseCode"], 0) + 1
    L = A.sql_lit if hasattr(A, "sql_lit") else (lambda s: "NULL" if s is None else "'" + str(s).replace("'", "''") + "'")
    body = ["BEGIN;"]
    for r in ok:
        body.append("UPDATE leader_bios SET portrait_url=%s, portrait_source_url=%s, portrait_author=%s, portrait_license_code=%s, portrait_license_url=%s, "
                    "portrait_attribution=%s, portrait_retrieved_on=%s, version=version+1 WHERE id=%s AND portrait_url IS NULL AND retracted_at IS NULL;"
                    % (L(r["url"]), L(r["sourceUrl"]), L(r["author"]), L(r["licenseCode"]), L(r["licenseUrl"]), L(r["attribution"]), L(r["retrievedOn"]), L(r["bioId"])))
    body.append("COMMIT;")
    SQL.parent.mkdir(parents=True, exist_ok=True)
    SQL.write_text("\n".join(body) + "\n", encoding="utf-8")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"run": f"portraits-{TODAY}", "decision": DECISION, "tally": tally, "licenses": lic,
                               "portraits": ok, "notWritten": [r for r in rows if r["status"] != "ok"]}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"tally": tally, "licenses": lic}, ensure_ascii=False))
    run = lambda sql: subprocess.run(["docker", "exec", "-i", "worldline-borders-dev-db", "psql", "-U", "worldline", "-d", "worldline_borders_dev",
                                      "-v", "ON_ERROR_STOP=1", "-q"], input=sql, capture_output=True, text=True)
    r = run("\n".join(body[:-1] + ["ROLLBACK;"]) + "\n")
    if r.returncode:
        raise SystemExit("ROLLBACK 演練失敗：" + r.stderr[:800])
    print("ROLLBACK 演練通過。SQL：", SQL, "紀錄：", OUT)
    if not send:
        return
    if not allow:
        raise SystemExit("需 --send --allow-write")
    r = run("\n".join(body) + "\n")
    if r.returncode:
        raise SystemExit("寫入失敗（整筆回滾）：" + r.stderr[:800])
    print("已寫入", len(ok), "人")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    {"collect": collect, "plan": plan}.get(cmd, lambda: sys.exit(__doc__))()
