"""戰役資料多來源比對與可信度（共用工具）。規則見 docs/source-rules.md（Tai 2026-11-13 核准 D1–D6）。

來源等級、獨立來源、可信程度分開判定，互不換算：
  verified     一筆 A，或兩個獨立家族的 A/B；引文逐字自檢通過
  needs-check  有 A/B 出處但不到上列門檻
  estimate     本來就是推估（地圖數位化位置、前線、疆界），沒有通過核對的文字出處
  not-found    查無：只有 C 級出處，或沒有通過核對的出處（source-rules §5 第 6 條，T4，2026-11-30）。
               只有 C 級的戰役紀錄仍標 informal，戰役頁依 §6b E1 以「非正式」顯示；可信程度不因此改變
- 來源等級不因來源數目更動：effectiveGrade＝最佳 grade（欄位名沿用；已取消「單一來源降一級」）。
- 對手方的 A 不能單獨成立：講單一陣營的資料（R1 部隊、R3 位置、R7 指揮官）若 A/B 出處全來自對手方，一律 needs-check（opposingOnly=true）。
  來源立場寫在 battle.config.json 的 sourceFamilies.sides（家族 → 陣營代號，或 "third"）；單一 A 的家族沒登記立場時不升 verified。
- 「獨立來源」＝不同來源家族：battle.config.json 的 sourceFamilies.map 把 sourceKey 對到家族；沒列的 sourceKey 自成一族。引文 quoteCheck 未通過者不算。
- 引文核對結果先查 checks/quote-check.json 的 checked（url＋引文雜湊），沒有才看引文的 quoteCheck 欄；都沒有就算沒核對、不算通過（T5、T6，2026-11-30）。
- 可當戰役事實（可寫入資料庫）：最佳 grade 屬 battleFactGrades（預設 A/B）。只有一個來源不影響能不能寫入。
  否則 confidence.battleFact=false，只留作候選並記入 gaps（kind=below_fact_grade）。
注意：主專案檔目前每筆只存一個值，本工具不判 conflict（衝突仍記在 gaps.json）。

用法：python3 -I tools/battles/crosscheck.py <battle>
寫  data/seed/battles/<battle>/checks/crosscheck.json（逐筆）與 checks/CROSSCHECK.md（總表）
    （--apply 已於 2026-11-30 拿掉：不寫回 seed；匯入程式呼叫 annotate() 即時算）
"""
import collections, hashlib, json, sys, unicodedata
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
COLLECTIONS = [  # (檔名, 陣列欄位, 鍵產生方式, 種類)
    ("r1-units.json", "units", lambda r, i: r["unitKey"], "R1 部隊"),
    ("r3-unit-positions.json", "positions", lambda r, i: f'{r["unitKey"]}@{r["date"]}#{i}', "R3 部隊位置（文字）"),
    ("r4-leadin-fronts.json", "fronts", lambda r, i: f'{r["date"]}#{i}', "R4 前段前線（文字，舊檔）"),   # 2026-12-01 起併進 r4-text-fronts（part＝leadIn）；舊檔還在時照讀
    ("r4-text-fronts.json", "fronts", lambda r, i: f'{r["date"]}#{i}', "R4 前線（文字）"),
    ("r4-fronts.json", "fronts", lambda r, i: r["lineKey"], "R4 主期前線（地圖）"),
    ("r5-engagements.json", "engagements", lambda r, i: r["key"], "R5 交戰"),
    ("r6-site-control.json", "sites", lambda r, i: f'{r["placeAsInSource"]}@{r["date"]}#{i}', "R6 據點易手"),
    ("r7-commanders.json", "commanders", lambda r, i: f'{r["unitKey"]}:{r.get("personKey") or r.get("name")}#{i}', "R7 指揮官"),
    ("r7-missing-people.json", "people", lambda r, i: r.get("key") or r.get("name") or str(i), "R7 待補人物"),
    ("phase-leadin.json", "phases", lambda r, i: r["key"], "前段階段（舊檔）"),   # 已由 phases.json 取代（2026-12-01）
    ("phases.json", "phases", lambda r, i: r["key"], "階段"),
]
GRADES = ["A", "B", "C"]
OK_QC = ("verbatim", "verbatim-pdf-hyphen")
ZH = {"verified": "已查證", "needs-check": "待查證", "estimate": "推估", "not-found": "查無"}


FAM = {}
SIDES = {}      # 家族 → 陣營代號或 "third"
UNIT_SIDE = {}  # unitKey → 陣營代號
SIDED = ("r1-units.json", "r3-unit-positions.json", "r7-commanders.json")


QC_REPORT = {}   # (url, quoteSha) → status，取自 checks/quote-check.json 的 checked
QC_MISSING = collections.Counter()  # 沒有核對結果的引文數（依 sourceKey）


def qc_status(c):
    """引文逐字核對結果（T5、T6，2026-11-30）：先查最新的核對報告，報告沒有這筆才看引文本身的 quoteCheck 欄；都沒有就是 unchecked，不算通過。
    以前沒有 quoteCheck 時預設當 verbatim，會把沒核對過的引文算成已查證（source-rules §2a、§2b）。
    報告優先：seed 的 quoteCheck 是舊版 --apply 寫的，可能是舊的核對做法。"""
    q = c.get("quote")
    if isinstance(q, str) and q.strip():
        st = QC_REPORT.get(((c.get("url") or "").split("#")[0], quote_sha(q)))
        if st: return st
    st = (c.get("quoteCheck") or {}).get("status")
    if st: return st
    QC_MISSING[c.get("sourceKey") or c.get("url") or "?"] += 1
    return "unchecked"


def quote_sha(q):
    """與 verify_quotes.quote_sha 相同：NFC 後的 SHA-256 前 16 碼。"""
    return hashlib.sha256(unicodedata.normalize("NFC", q).encode()).hexdigest()[:16]


def fam(c):
    k = c.get("sourceKey") or c.get("url")
    return FAM.get(k, k)


def judge(rec, fact_grades=("A", "B"), rec_side=None):
    cits = [c for c in rec.get("citations", []) or [] if isinstance(c, dict)]
    # 主管裁示可指定某筆紀錄的關鍵欄位（如日期）只由特定來源家族支持：只以這些家族的引文判定等級（其餘引文保留但不計）
    rul = rec.get("confidenceRuling") or {}
    if rul.get("basisFamilies"):
        cits = [c for c in cits if fam(c) in rul["basisFamilies"]]
    good = [c for c in cits if c.get("grade") in GRADES and qc_status(c) in OK_QC]
    ab = [c for c in good if c["grade"] in ("A", "B")]
    srcs = sorted({fam(c) for c in good})
    ab_srcs = sorted({fam(c) for c in ab})
    best = min((c["grade"] for c in good), key=GRADES.index, default=None)
    estimate_kind = rec.get("estimate") == "推估" or rec.get("basis") in ("map-digitized",)
    opposing = False
    if not good:
        lv, why = ("estimate", "推估（地圖數位化／依文字推定頂點）") if estimate_kind else ("not-found", "沒有通過核對的出處")
    elif ab:
        a_fams = sorted({fam(c) for c in ab if c["grade"] == "A"})
        if len(ab_srcs) >= 2:
            lv, why = "verified", f"{len(ab_srcs)} 個獨立 A/B 來源家族（{'、'.join(ab_srcs)}）"
        elif a_fams and (not rec_side or SIDES.get(a_fams[0])):
            lv, why = "verified", f"一筆 A 級出處（{a_fams[0]}）"
        elif a_fams:
            lv, why = "needs-check", f"一筆 A 級出處（{a_fams[0]}），但來源立場未登記"
        else:
            lv, why = "needs-check", "只有一個獨立 B 級來源家族（" + ab_srcs[0] + "）"
        if rec_side and all(SIDES.get(f) not in (None, "third", rec_side) for f in ab_srcs):
            opposing = True
            lv, why = "needs-check", f"只有對手方的說法（{'、'.join(ab_srcs)}）：對手方出處不能單獨成立"
    else:
        lv, why = "not-found", "只有 C 級出處（戰役頁依 source-rules §6b E1 以非正式顯示）"
    if estimate_kind and lv == "verified":
        lv, why = "needs-check", why + "；位置／線形為推估"
    if rul.get("basisFamilies"):
        why = f"{why}；依裁示只計 {'、'.join(rul['basisFamilies'])}（{rul.get('why', '')}）"
    single = len(srcs) == 1
    eff = best
    return {"level": lv, "levelZh": ZH[lv], "why": why, "independentSources": srcs, "singleSource": single, "opposingOnly": opposing,
            "bestGrade": best, "effectiveGrade": eff, "battleFact": bool(eff in fact_grades) if good else False,
            "sourceKeys": sorted({c.get("sourceKey") or c.get("url") for c in good})}


def load_context(D):
    """載入判定需要的設定與核對報告（家族、立場、名冊陣營、checks/quote-check.json）。回傳 fact_grades。"""
    cfg = json.loads((D / "battle.config.json").read_text()) if (D / "battle.config.json").exists() else {}
    FAM.clear(); FAM.update((cfg.get("sourceFamilies") or {}).get("map", {}))
    SIDES.clear(); SIDES.update((cfg.get("sourceFamilies") or {}).get("sides", {}))
    UNIT_SIDE.clear()
    if (D / "r1-units.json").exists():
        UNIT_SIDE.update({u["unitKey"]: u.get("side") for u in json.loads((D / "r1-units.json").read_text()).get("units", [])})
    QC_REPORT.clear(); QC_MISSING.clear()
    qp = D / "checks" / "quote-check.json"
    if qp.exists():
        QC_REPORT.update({(x["url"], x["quoteSha"]): x["status"] for x in json.loads(qp.read_text()).get("checked", [])})
    return tuple(cfg.get("battleFactGrades", ["A", "B"]))


def evaluate(docs, fact_grades):
    """逐筆判定可信程度，並把 confidence 填在記憶體裡的紀錄上（不寫檔）。docs：{檔名: 已載入的內容}。
    2026-11-30（工具整合第 4 步）：拿掉 --apply，不再把 confidence 寫回 seed；匯入程式改用 annotate() 即時算。"""
    items, per = {}, collections.defaultdict(collections.Counter)
    COLLECTIONS_KIND = {fn: kind for fn, _a, _k, kind in COLLECTIONS}
    below = []
    for fn, arr, keyf, kind in COLLECTIONS:
        d = docs.get(fn)
        if d is None: continue
        for i, r in enumerate(d.get(arr, [])):
            if r.get("retracted"): continue   # 合併工具撤掉的紀錄不判定（2026-11-30）
            j = judge(r, fact_grades, (r.get("side") or UNIT_SIDE.get(r.get("unitKey"))) if fn in SIDED else None); k = f"{fn}:{keyf(r, i)}"
            if j["bestGrade"] and not j["battleFact"]:
                below.append((k, j))
            items[k] = {"kind": kind, **j}
            per[kind][j["level"]] += 1; per[kind]["single"] += j["singleSource"]
            per[kind]["opp"] += j["opposingOnly"]; per[kind]["nofact"] += bool(j["bestGrade"] and not j["battleFact"])
            per[kind]["informal"] += j["bestGrade"] == "C"
            if True:
                r["confidence"] = {"level": j["level"], "why": j["why"], "singleSource": j["singleSource"], "opposingOnly": j["opposingOnly"], "sourceFamilies": j["independentSources"],
                                   "effectiveGrade": j["effectiveGrade"], "battleFact": j["battleFact"], "tool": "tools/battles/crosscheck.py"}
                if j["bestGrade"] and not j["battleFact"]:
                    r["confidence"]["battleFactNote"] = f"最佳出處為 {j['bestGrade']} 級，戰役只收 {'/'.join(fact_grades)}：保留作候選，不當戰役事實"
                if j["bestGrade"] == "C":
                    # 非正式資料（憲法 Decision 5，2026-11-23）：可以在戰役頁顯示、標「非正式」；不入庫、不算上線標準
                    r["confidence"]["informal"] = True
                    r["confidence"]["informalNote"] = "只有 C 級出處：戰役頁標「非正式」顯示，不寫入資料庫、不算上線標準；與 A／B 衝突時以 A／B 為準"
                elif r.get("informal") and (r.get("identity") or {}).get("basis") == "map-label" and not j["bestGrade"]:
                    # 非正式（憲法 Decision 5，2026-11-24）：身分依 A／B 地圖上的標號推定，沒有文字出處
                    r["confidence"].update(why="非正式：身分依地圖標號推定，沒有文字出處", informal=True,
                                           informalNote="依圖上標號推定身分：戰役頁標「非正式」顯示，不寫入資料庫、不算上線標準；找到寫出番號的 A／B 文字出處後改正式")
            if r.get("informal") and (r.get("identity") or {}).get("basis") == "map-label" and not j["bestGrade"]:
                per[kind]["informal"] += 1
        if fn == "r3-unit-positions.json":
            # 同一部隊同一天已有 A／B 位置時，非正式那筆標「已被正式資料裁示」（留檔不刪，§8）；讀圖位置的衝突由匯入程式在上圖時處理
            formal = collections.defaultdict(list)
            for r in d.get(arr, []):
                if not (r.get("confidence") or {}).get("informal") and (r.get("confidence") or {}).get("battleFact"):
                    formal[(r.get("unitKey"), r.get("date"))].append(r.get("placeAsInSource") or (r.get("place") or {}).get("name"))
            for r in d.get(arr, []):
                cf = r.get("confidence") or {}
                if not cf.get("informal"): continue
                f = formal.get((r.get("unitKey"), r.get("date")))
                if f:
                    cf["overruledBy"] = {"places": f, "note": "同日已有 A／B 出處的位置：畫面只顯示正式資料（已被正式資料裁示）"}
                elif r.get("conflictsWith"):
                    # 人工核對記下的跨日衝突（例如 A 級寫某日仍在別處）：一樣以 A／B 為準
                    f = [c.get("formal") for c in r["conflictsWith"]]
                    cf["overruledBy"] = {"places": f, "note": "與 A／B 出處的說法衝突（見 conflictsWith）：畫面只顯示正式資料（已被正式資料裁示）"}
                per[COLLECTIONS_KIND.get(fn, fn)]["overruled"] += bool(f)
    return items, per, below


def annotate(D, docs):
    """給匯入程式用：依最新的核對報告，把 confidence 與每筆引文的 quoteCheck 填在記憶體裡（不寫檔）。
    docs：{檔名: 已載入的內容}；所有帶 quote 的引文都填 quoteCheck（報告優先，沒有就是 unchecked）。"""
    fact_grades = load_context(Path(D))
    def walk(o):
        if isinstance(o, dict):
            if isinstance(o.get("quote"), str) and o.get("quote").strip():
                o["quoteCheck"] = {"status": qc_status(o), "tool": "tools/battles/crosscheck.py annotate（依 checks/quote-check.json）"}
            for v in o.values(): walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    for d in docs.values(): walk(d)
    return evaluate(docs, fact_grades)


def main():
    battle = sys.argv[1]
    if "--apply" in sys.argv:
        raise SystemExit("--apply 已拿掉（2026-11-30，工具整合第 4 步）：自檢只寫報告；匯入程式用 annotate() 即時算可信程度。")
    D = REPO / "data" / "seed" / "battles" / battle
    fact_grades = load_context(D)
    docs = {fn: json.loads((D / fn).read_text()) for fn, *_ in COLLECTIONS if (D / fn).exists()}
    items, per, below = evaluate(docs, fact_grades)
    summ = {lv: sum(c[lv] for c in per.values()) for lv in ("verified", "needs-check", "estimate", "not-found")}
    summ["singleSource"] = sum(c["single"] for c in per.values()); summ["opposingOnly"] = sum(c["opp"] for c in per.values())
    summ["notBattleFact"] = len(below)
    summ["informal"] = sum(c["informal"] for c in per.values()); summ["informalOverruled"] = sum(c["overruled"] for c in per.values())
    summ["quoteUnchecked"] = sum(QC_MISSING.values())
    (D / "checks").mkdir(exist_ok=True)
    (D / "checks" / "crosscheck.json").write_text(json.dumps({"meta": {"generated_by": "tools/battles/crosscheck.py", "battle": battle},
                                                              "summary": summ, "items": items}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    md = [f"# 多來源比對：{battle}", "", "由 `tools/battles/crosscheck.py` 產生，不要手改。規則見 `docs/source-rules.md`：已查證＝一筆 A 或兩個獨立家族的 A/B；來源等級不因來源數目更動；對手方出處不能單獨成立。", "",
          "來源家族（battle.config.json）：" + "；".join(f"{k}→{v}" for k, v in FAM.items()), "",
          "來源立場：" + ("；".join(f"{k}＝{v}" for k, v in SIDES.items()) or "未登記"), "",
          "| 種類 | 已查證 | 待查證 | 推估 | 查無 | 單一來源 | 只有對手方說法 | 不到 A/B（不寫入） |", "|---|---|---|---|---|---|---|---|"]
    for kind, c in per.items():
        md.append(f"| {kind} | {c['verified']} | {c['needs-check']} | {c['estimate']} | {c['not-found']} | {c['single']} | {c['opp']} | {c['nofact']} |")
    md.append(f"| **合計** | {summ['verified']} | {summ['needs-check']} | {summ['estimate']} | {summ['not-found']} | {summ['singleSource']} | {summ['opposingOnly']} | {summ['notBattleFact']} |")
    md += ["", f"沒有逐字核對結果的引文：{summ['quoteUnchecked']} 筆（不算通過；先跑 `tools/battles/verify_quotes.py {battle}`）"
           + ("：" + "、".join(f"{k} {n}" for k, n in QC_MISSING.most_common()) if QC_MISSING else "")]
    (D / "checks" / "CROSSCHECK.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(json.dumps(summ, ensure_ascii=False))
    for kind, c in per.items(): print(kind, dict(c))


if __name__ == "__main__":
    main()
