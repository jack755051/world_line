#!/usr/bin/env python3
"""生平 C 級補充區寫入 5442（leader_bio_supplement_c；docs/source-rules.md §2，Tai 2026-12-03「做 C 級補充入庫跟前端顯示」）。

只寫規則允許的部分：
  - 子句（target paragraph:length）：只在庫內主段落（A／B）還不到最低篇幅（3 段、300 字）時寫；達標的人不寫，已寫的撤回。
  - 日期（position:<key>.start|end、role:<key>.start|end）：庫內有該經歷／角色、而且那一端還是空的才寫；A／B 已有值就不寫（A／B 為準）。
  - 每條重查一次：Wikipedia https 網址、引文 1–80 字、c_rules 的支撐檢查（年份、數字、專名在引文裡、字數不超過引文份量）；不過就不寫。
  - 同一人出現在多個批次時，用最新的批次（號碼最大）；最新批次沒有補充區就表示不再需要，已寫的撤回。
預設只產 SQL 並以 ROLLBACK 演練；--send --allow-write 才寫（單一交易）。

用法（repo 根目錄）：python3 -I tools/b3v3/write_supplement_c.py [--send --allow-write]
"""
import glob, json, re, subprocess, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
import c_rules as CR  # noqa: E402

V3 = REPO / "data/seed/leaders/b3-trial/full/v3"
SQL = REPO / ".dev/dbwrite/supplement-c.sql"
REPORT = V3 / "supplement-c-write.json"
DB = ["docker", "exec", "-i", "worldline-borders-dev-db", "psql", "-U", "worldline", "-d", "worldline_borders_dev", "-v", "ON_ERROR_STOP=1"]
WHY = "Tai 2026-12-03「做 C 級補充入庫跟前端顯示」"
WIKI = re.compile(r"^https://([a-z-]+)\.wikipedia\.org/")
MIN_PARS, MIN_ZH = 3, 300


def psql(sql):
    r = subprocess.run(DB + ["-At"], input=sql, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stderr[:800])
    return r.stdout.strip()


def lit(v):
    return "NULL" if v is None else "'" + str(v).replace("'", "''") + "'"


def latest_people():
    out = {}
    for f in sorted(glob.glob(str(V3 / "batch*/research.json")), key=lambda x: int(re.search(r"batch(\d+)", x).group(1))):
        nn = re.search(r"batch(\d+)", f).group(1)
        for p in json.load(open(f, encoding="utf-8"))["people"]:
            if p.get("bioId"):
                out[p["bioId"]] = (nn, p)
    return out


def db_state(ids):
    q = ("select json_build_object("
         "'bios',(select coalesce(json_agg(id),'[]') from leader_bios where retracted_at is null and id = any(%(a)s)),"
         "'pars',(select coalesce(json_object_agg(bio_id, json_build_array(n, zh)),'{}') from (select bio_id, count(*) n, sum(char_length(coalesce(body->>'zh-Hant',''))) zh "
         "        from leader_bio_paragraphs where retracted_at is null and bio_id = any(%(a)s) group by bio_id) x),"
         "'pos',(select coalesce(json_agg(json_build_array(bio_id, seed_key, lower(period) is not null and not lower_inf(period), upper(period) is not null and not upper_inf(period))),'[]') "
         "        from person_positions where retracted_at is null and bio_id = any(%(a)s)),"
         "'role',(select coalesce(json_agg(json_build_array(bio_id, seed_key, lower(period) is not null and not lower_inf(period), upper(period) is not null and not upper_inf(period))),'[]') "
         "        from person_roles where retracted_at is null and bio_id = any(%(a)s)),"
         "'have',(select coalesce(json_agg(json_build_array(bio_id, seed_key, id)),'[]') from leader_bio_supplement_c where retracted_at is null));"
         % {"a": "array[%s]::uuid[]" % ",".join(lit(i) for i in ids)})
    return json.loads(psql(q))


def norm_date(v, prec):
    m = re.match(r"^(\d{4})(?:-(\d{2}))?(?:-(\d{2}))?$", str(v or ""))
    if not m:
        return None, None
    y, mo, d = m.groups()
    prec = prec if prec in ("day", "month", "year") else ("day" if d else "month" if mo else "year")
    return f"{y}-{mo or '01'}-{d if prec == 'day' and d else '01'}", prec


def plan():
    people = latest_people()
    with_supp = {b: v for b, v in people.items() if v[1].get("supplementC")}
    st = db_state(sorted(people))
    alive = set(st["bios"])
    pars = st["pars"]
    ends = {}
    for kind in ("pos", "role"):
        for bio, key, has_s, has_e in st[kind]:
            ends[(bio, ("position" if kind == "pos" else "role"), key)] = (has_s, has_e)
    have = {}
    for bio, key, rid in st["have"]:
        have.setdefault(bio, {})[key] = rid
    rows, skipped, per = [], [], {}
    for bio, (nn, p) in sorted(with_supp.items()):
        if bio not in alive:
            skipped.append({"bio": bio, "why": "庫內沒有這個生平或已撤回"}); continue
        n, zh = pars.get(bio, [0, 0])
        short = n < MIN_PARS or (zh or 0) < MIN_ZH
        s = p["supplementC"]
        for i, c in enumerate(s.get("clauses") or []):
            key = f"{c.get('cKey', 'c')}-clause-{i}"[:64]
            text = c.get("text") or {}
            why = None
            if not short:
                why = f"主段落已達標（{n} 段、{zh} 字），不需補充"
            elif c.get("target") != "paragraph:length":
                why = f"子句 target 不是 paragraph:length：{c.get('target')}"
            elif not WIKI.match(c.get("url") or ""):
                why = "不是 Wikipedia https 網址"
            elif not (0 < len((c.get("quote") or "").strip()) <= 80):
                why = "引文空白或超過 80 字"
            elif not text.get("zh-Hant"):
                why = "沒有中文子句"
            else:
                gaps = CR.support_gaps(text.get("zh-Hant", ""), c["quote"]) + CR.support_gaps(text.get("en", ""), c["quote"], names=False)
                over = CR.overreach(text.get("zh-Hant", ""), c["quote"])
                if gaps or over:
                    why = f"引文支撐不足：{sorted(set(gaps)) or ''}{' 字數 %s>%s' % over if over else ''}"
            if why:
                skipped.append({"bio": bio, "key": key, "why": why}); continue
            rows.append({"bio": bio, "kind": "clause", "target": "paragraph:length", "text": json.dumps({k: v for k, v in text.items() if v}, ensure_ascii=False),
                         "value": None, "prec": None, "c": c, "key": key})
        for i, c in enumerate(s.get("dates") or []):
            key = f"{c.get('cKey', 'c')}-date-{i}"[:64]
            m = re.match(r"^(position|role):(.+)\.(start|end)$", c.get("target") or "")
            val, prec = norm_date(c.get("value"), c.get("precision"))
            why = None
            if not m:
                why = f"日期 target 格式不對：{c.get('target')}"
            elif (bio, m.group(1), m.group(2)) not in ends:
                why = "庫內沒有這筆經歷／角色"
            elif ends[(bio, m.group(1), m.group(2))][0 if m.group(3) == "start" else 1]:
                why = "A／B 已有這一端的日期（A／B 為準）"
            elif not val:
                why = f"日期值無法解析：{c.get('value')}"
            elif not WIKI.match(c.get("url") or ""):
                why = "不是 Wikipedia https 網址"
            elif not (0 < len((c.get("quote") or "").strip()) <= 80):
                why = "引文空白或超過 80 字"
            if why:
                skipped.append({"bio": bio, "key": key, "why": why}); continue
            rows.append({"bio": bio, "kind": "date", "target": c["target"], "text": None, "value": val, "prec": prec, "c": c, "key": key})
    # 撤回：已寫但這次不再要的（含最新批次已無補充區、主段落已達標、A／B 已補到）
    keep = {(r["bio"], r["key"]) for r in rows}
    retract = [(bio, key, rid) for bio, d in have.items() for key, rid in d.items() if (bio, key) not in keep]
    new = [r for r in rows if r["key"] not in have.get(r["bio"], {})]
    body = ["BEGIN;"]
    for bio, key, rid in retract:
        body.append("UPDATE leader_bio_supplement_c SET retracted_at=now(), retraction_reason=%s WHERE id=%s AND retracted_at IS NULL;"
                    % (lit("不再需要（主段落已達標、A／B 已補到或最新研究已無此條）；" + WHY), lit(rid)))
    for r in new:
        c = r["c"]
        lang = WIKI.match(c["url"]).group(1)
        body.append("INSERT INTO leader_bio_supplement_c (bio_id, kind, target, text, value, value_precision, url, wiki_lang, quote, quote_lang, locator, accessed_on, seed_key) "
                    "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s);"
                    % (lit(r["bio"]), lit(r["kind"]), lit(r["target"]), (lit(r["text"]) + "::jsonb") if r["text"] else "NULL", lit(r["value"]), lit(r["prec"]),
                       lit(c["url"]), lit(lang), lit(c["quote"].strip()), lit(c.get("quoteLang")), lit(c.get("locator") or "條目正文"),
                       lit(c.get("accessedOn")), lit(r["key"])))
        per.setdefault(r["bio"], {"clause": 0, "date": 0})[r["kind"]] += 1
    body.append("COMMIT;")
    return body, {"peopleWithSupplementInSeed": len(with_supp), "peopleWritten": len(per), "insert": len(new),
                  "insertClauses": sum(1 for r in new if r["kind"] == "clause"), "insertDates": sum(1 for r in new if r["kind"] == "date"),
                  "retract": len(retract), "skipped": len(skipped),
                  "skippedByReason": _count(s["why"].split("（")[0].split("：")[0] for s in skipped)}, skipped


def _count(xs):
    out = {}
    for x in xs:
        out[x] = out.get(x, 0) + 1
    return dict(sorted(out.items(), key=lambda kv: -kv[1]))


def main():
    send, allow = "--send" in sys.argv, "--allow-write" in sys.argv
    body, summ, skipped = plan()
    SQL.parent.mkdir(parents=True, exist_ok=True)
    SQL.write_text("\n".join(body) + "\n", encoding="utf-8")
    REPORT.write_text(json.dumps({"decision": WHY, "summary": summ, "skipped": skipped}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(summ, ensure_ascii=False, indent=1))
    run = lambda sql: subprocess.run(DB + ["-q"], input=sql, capture_output=True, text=True)
    r = run("\n".join(body[:-1] + ["ROLLBACK;"]) + "\n")
    if r.returncode:
        raise SystemExit("ROLLBACK 演練失敗：" + r.stderr[:800])
    print("ROLLBACK 演練通過。SQL：", SQL)
    if not send:
        return
    if not allow:
        raise SystemExit("需 --send --allow-write")
    r = run("\n".join(body) + "\n")
    if r.returncode:
        raise SystemExit("寫入失敗（整筆回滾）：" + r.stderr[:800])
    print("已寫入。")


if __name__ == "__main__":
    main()
