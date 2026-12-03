#!/usr/bin/env python3
"""B3 full 已研究批次寫入 5442（Tai 2026-11-14 同意先寫 full/ 已研究好的人；續跑其餘待 Tai 決定）。

沿用 run100/write_b3_paragraphs.py 的 plan()／build_sql()（同一套規則：來源以網址對帳、未歸類網域拒寫、X 不入庫、
無引文列不寫、庫內已有的段落／經歷／角色略過）。寫前請先跑 verify.py（含逐字比對）與 dryrun_full.py。
預設只產 SQL 並以 ROLLBACK 演練；--send --allow-write 才在單一交易寫入。寫前 pg_dump，只寫 5442。
用法（repo 根目錄）：python3 -I data/seed/leaders/b3-trial/full/write_full.py batch001 batch002 batch003 [--send --allow-write]
"""
import importlib.util, json, os, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
spec = importlib.util.spec_from_file_location("w3", HERE.parent / "run100" / "write_b3_paragraphs.py")
w3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(w3)


def registry_conflicts(batches):
    """§2：同一版本的來源全專案只評一次。寫庫前查登記簿（data/source-registry.jsonl）與戰役 sources.json，
    同網址已登記而等級不同 → 回傳清單（列給 Tai，不自己選）。"""
    sys.path.insert(0, str(REPO / "tools"))
    import source_registry as SR
    norm = SR.norm_url
    battle = {}
    for f in (REPO / "data/seed/battles").glob("*/sources.json"):
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        for k, v in (d.items() if isinstance(d, dict) else []):
            if isinstance(v, dict) and v.get("url") and v.get("grade"):
                battle.setdefault(norm(v["url"]), []).append((f"{f.parent.name}:{k}", v["grade"]))
    out = []
    for name, d in batches:
        for key, src in (d.get("sources") or {}).items():
            url, grade = src.get("url"), src.get("grade")
            if not url or not grade:
                continue
            seen = [(r["key"], r.get("grade")) for r in SR.by_url(url)] + battle.get(norm(url), [])
            diff = [x for x in seen if x[1] and x[1] != grade]
            if diff:
                out.append({"batch": name, "sourceKey": key, "url": url, "grade": grade, "registered": diff})
    return out


def main():
    names = [a for a in sys.argv[1:] if not a.startswith("--")]
    send, allow = "--send" in sys.argv, "--allow-write" in sys.argv
    opt = lambda k: next((sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == k and i + 1 < len(sys.argv)), None)
    base = HERE / opt("--dir") if opt("--dir") else HERE          # 例：--dir v3（批次在 full/v3/batchNNN）
    replace = set((opt("--replace") or "").split(",")) - {""}       # 例：--replace <bioId>：先撤回該人既有段落／經歷／角色／缺口，再寫新版（I5 不刪）
    exclude = set((opt("--exclude") or "").split(",")) - {""}       # 例：--exclude <personKey>：審查退回或待補缺口的人不寫
    par_only = opt("--replace-mode") == "paragraphs"                 # 只取代段落：保留庫內職位／角色，只有庫內沒有職位／角色的人才寫新版（2026-12-03 加，避免撤回新研究沒重做的舊職位）
    names = [n for n in names if n not in (opt("--dir"), opt("--replace"), opt("--exclude"), opt("--why"), opt("--replace-mode"))]
    if not names:
        raise SystemExit("請指定批次（例：batch001 batch002）")
    batches = [(n, json.loads((base / n / "research.json").read_text(encoding="utf-8"))) for n in names]
    for _, d in batches:
        d["people"] = [p for p in d["people"] if p["key"] not in exclude]
    if exclude:
        print("排除：" + "、".join(sorted(exclude)))
    conflicts = registry_conflicts(batches)
    if conflicts:
        raise SystemExit("來源等級和登記簿／戰役 sources.json 不一致，列給 Tai 決定（§2 每份來源只評一次）：\n"
                         + json.dumps(conflicts, ensure_ascii=False, indent=1))
    overrides = json.load(open(w3.OVERRIDES)) if os.path.exists(w3.OVERRIDES) else {}
    st = w3.db_state(None)
    had = {k: {x[0] for x in st["existing"][k]} for k in ("positions", "roles")}
    for k in (("paragraphs",) if par_only else ("paragraphs", "positions", "roles")):  # 要取代的人：視為庫內沒有，讓 plan 產出全部新列
        st["existing"][k] = {x for x in st["existing"][k] if x[0] not in replace}
    P = w3.plan(batches, st, overrides)
    if par_only:   # 庫內已有職位／角色的人不加新版（避免同一職位不同 key 重複）
        P["pos"] = [r for r in P["pos"] if r["bio"] not in had["positions"]]
        P["role_ok"] = [r for r in P["role_ok"] if r["bio"] not in had["roles"]]
        # 沒寫進去的新職位／角色，它們的缺口也不寫（target 對不到庫內的列）
        P["gaps"] = [g for g in P["gaps"] if not ((g["target"].startswith("position:") and g["bio"] in replace and g["bio"] in had["positions"])
                                                or (g["target"].startswith("role:") and g["bio"] in replace and g["bio"] in had["roles"]))]
    if P["unclassified"] or P["bad"] or P["bio_missing"]:
        raise SystemExit("有未歸類網域、驗證不過或庫內無 bio：%s" % json.dumps({"unclassified": list(P["unclassified"]), "bad": P["bad"], "bio_missing": P["bio_missing"]}, ensure_ascii=False))
    P["par"] = [r for r in P["par"] if r["cit"]]; P["pos"] = [r for r in P["pos"] if r["cit"]]; P["role_ok"] = [r for r in P["role_ok"] if r.get("cit")]
    # 庫內已有同一人同 target 的缺口（未結案或已結案）就不再寫：避免重複，也避免把已結案的缺口重新打開（2026-12-02 修）。
    # 要取代的人（--replace）照舊，因為他們的缺口會先被撤回。
    gap_replaced = lambda g: g["bio"] in replace and (not par_only or g["target"].startswith("paragraph:"))
    keep_bios = sorted({g["bio"] for g in P["gaps"] if not gap_replaced(g)})
    if keep_bios:
        q = ("select coalesce(json_agg(json_build_object('b',bio_id,'t',target)),'[]') from leader_bio_gaps where retracted_at is null and bio_id in (%s);"
             % ",".join(w3.sql_lit(b) for b in keep_bios))
        r = subprocess.run(["docker", "exec", "-i", w3.CONTAINER, "psql", "-U", w3.DBUSER, "-d", w3.DBNAME, "-At", "-v", "ON_ERROR_STOP=1"],
                           input=q, capture_output=True, text=True, check=True)
        have = {(x["b"], x["t"]) for x in json.loads(r.stdout.strip() or "[]")}
        before = len(P["gaps"])
        P["gaps"] = [g for g in P["gaps"] if gap_replaced(g) or (g["bio"], g["target"]) not in have]
        if before != len(P["gaps"]):
            print(f"缺口：庫內已有同 target 的 {before - len(P['gaps'])} 筆略過")
    sql = w3.build_sql(P)
    lines = sql.split("\n"); assert lines[0] == "BEGIN;" and lines[-1] == "COMMIT;"
    if replace:
        why = opt("--why") or "b3-v3-replace-2026-11-15：由 B3 full v3 規格版本取代（Tai 2026-11-15 同意寫入）"   # --why：本次取代的撤回原因
        L = w3.sql_lit
        pre = []
        for bio in sorted(replace):
            tabs = (("leader_bio_paragraphs", "leader_bio_paragraph_citations", "paragraph_id"),
                    ("person_positions", "person_position_citations", "position_id"), ("person_roles", "person_role_citations", "role_id"))
            for t, ct, fk in (tabs[:1] if par_only else tabs):
                pre.append("UPDATE %s SET retracted_at=now(), retraction_reason=%s WHERE retracted_at IS NULL AND %s IN (SELECT id FROM %s WHERE bio_id=%s AND retracted_at IS NULL);" % (ct, L(why), fk, t, L(bio)))
                pre.append("UPDATE %s SET retracted_at=now(), retraction_reason=%s WHERE bio_id=%s AND retracted_at IS NULL;" % (t, L(why), L(bio)))
            # field: 缺口多半來自更早的流程（v3 研究檔不帶），新版沒有同 target 時保留，不跟著撤回（2026-11-29 修）
            ftargets = sorted({g["target"] for g in P["gaps"] if g["bio"] == bio and g["target"].startswith("field:")})
            keep = "target NOT LIKE 'field:%'" + ("" if not ftargets else " OR target IN (%s)" % ",".join(L(t) for t in ftargets))
            if par_only:   # 只撤回段落類缺口；職位、角色缺口跟著保留的職位留著
                keep = "target LIKE 'paragraph:%'"
            pre.append("UPDATE leader_bio_gaps SET retracted_at=now(), retraction_reason=%s WHERE bio_id=%s AND retracted_at IS NULL AND resolved_at IS NULL AND (%s);" % (L(why), L(bio), keep))
        lines = [lines[0]] + pre + lines[1:]
        sql = "\n".join(lines)
    dev = REPO / ".dev" / "dbwrite"; dev.mkdir(parents=True, exist_ok=True)
    (dev / "b3full-write.sql").write_text(sql + "\n", encoding="utf-8")
    per = {}
    for b, d in batches:
        for p in d["people"]:
            per[p["key"]] = {"bio": p.get("bioId"), "paragraphs": sum(1 for r in P["par"] if r["bio"] == p.get("bioId")),
                             "positions": sum(1 for r in P["pos"] if r["bio"] == p.get("bioId")), "roles": sum(1 for r in P["role_ok"] if r["bio"] == p.get("bioId")),
                             "gaps": sum(1 for g in P["gaps"] if g["bio"] == p.get("bioId"))}
    summ = {"people": P["people"], "paragraphs": len(P["par"]), "positions": len(P["pos"]), "roles": len(P["role_ok"]), "gaps": len(P["gaps"]),
            "sources_new": len(P["sources_new"]), "already": P["already"], "per_person": per}
    print(json.dumps(summ, ensure_ascii=False, indent=1))
    run = lambda body: subprocess.run(["docker", "exec", "-i", w3.CONTAINER, "psql", "-U", w3.DBUSER, "-d", w3.DBNAME, "-v", "ON_ERROR_STOP=1", "-1", "-q"],
                                      input=body, capture_output=True, text=True)
    r = run("\n".join(lines[:-1] + ["ROLLBACK;"]) + "\n")
    if r.returncode:
        raise SystemExit("ROLLBACK 演練失敗：" + r.stderr[:800])
    print("ROLLBACK 演練通過。")
    if not send:
        print("（未寫庫；SQL 見 .dev/dbwrite/b3full-write.sql）"); return
    if not allow:
        raise SystemExit("需 --send --allow-write")
    r = run(sql + "\n")
    if r.returncode:
        raise SystemExit("寫入失敗（整筆交易回滾）：" + r.stderr[:800])
    (dev / "b3full-write-result.json").write_text(json.dumps(summ, ensure_ascii=False, indent=1) + "\n")
    print("已寫入。")


if __name__ == "__main__":
    main()
