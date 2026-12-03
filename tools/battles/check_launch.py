"""上線標準檢查（自檢 5d）：照 demos/battle-v2.5/DATA-WORKFLOW.md 第 3 節「上線標準」（Q3–Q8，Tai 2026-11-30）。

用法：python3 -I tools/battles/check_launch.py <battle>
寫  data/seed/battles/<battle>/checks/launch-check.json（逐格）與 checks/LAUNCH.md（給人看）。只讀 seed，不改資料。

一張表：列＝部隊，欄＝關鍵日，只算部隊在場期間內的格子；每格看那天有沒有位置。
- 部隊（Q7）：echelon 為 army_group／front／army／corps 的地面部隊；hq、air_command、naval_command 等不算；師級不算。
- 關鍵日（Q3）：每個階段的起日與迄日，加上 decisions.md 記的 3–5 個關鍵時刻。
    階段來源依序：phases.json（G3，尚未建立）→ <slug>.research.json＋phase-leadin.json（敦克爾克）→ data/campaigns/<slug>.json。
    research／campaigns 的 end 不含當天，迄日取 end 前一天；phase-leadin 的 end 含當天。
    關鍵時刻：decisions.md 裡寫成「關鍵時刻：YYYY-MM-DD」的行；沒有就列為缺口。
- 在場期間（Q4）：名冊 period 有出處的起訖（startBasis／endBasis 不是 default-main-phase-start／empty-no-source）；沒有出處就用整場戰役。
- 有位置（Q5）：
    文字：r3-unit-positions（含 part＝leadIn 的前導期；舊的 r3-leadin-positions 還在時照讀）裡最佳出處為 A／B、引文通過核對、不是非正式（§6b E1、E2）的紀錄。
    讀圖：digitized 的標註，圖通過配準門檻（threshold.passes）、標註可用（usable）、已對上名冊（unitKeyStatus＝matched），
          而且那張圖讀過兩次（checks/label-reading2/<mapKey>.json 存在，Q13）。只讀一次的另外列出，不算。
    內插不算。位置日期要和關鍵日同一天。
- 門檻（Q6）：每一方各自 ≥ 80%。某一方沒有任何格子有位置時照算（Q8：不能上線）。
"""
import collections, datetime, glob, json, re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools" / "battles"))
import crosscheck as CC  # noqa: E402

COUNTED = {"army_group", "front", "army", "corps"}
NO_SOURCE = {"default-main-phase-start", "empty-no-source"}
THRESHOLD = 0.8


def day_before(d):
    return (datetime.date.fromisoformat(d) - datetime.timedelta(days=1)).isoformat()


def load(p, default=None):
    p = Path(p)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default


def phases(D, battle):
    """回傳 ([(名稱, 起, 迄)], 來源說明)；迄日含當天。"""
    if (D / "phases.json").exists():
        ph = load(D / "phases.json").get("phases", [])
        return [(p.get("nameZh") or p.get("key"), p["start"], p["end"]) for p in ph], "phases.json"
    out, src = [], []
    lead = load(D / "phase-leadin.json")
    if lead:
        out += [(p.get("nameZh"), p["period"]["start"], p["period"]["end"]) for p in lead.get("phases", [])]; src.append("phase-leadin.json")
    res = load(D.parent / f"{battle}.research.json")
    if res and res.get("phases"):
        out += [(p.get("nameZh"), p["start"], day_before(p["end"])) for p in res["phases"]]; src.append(f"{battle}.research.json（end 不含）")
    elif (REPO / "data/campaigns" / f"{battle}.json").exists():
        cp = load(REPO / "data/campaigns" / f"{battle}.json")
        out += [(p.get("name_zh"), p["start_date"], day_before(p["end_date"])) for p in cp.get("phases", [])]; src.append(f"data/campaigns/{battle}.json（end 不含）")
    return out, "＋".join(src) or "沒有階段資料"


def key_moments(D):
    p = D / "decisions.md"
    if not p.exists(): return []
    return sorted(set(re.findall(r"關鍵時刻[:：]\s*(\d{4}-\d{2}-\d{2})", p.read_text(encoding="utf-8"))))


def main():
    battle = sys.argv[1]
    D = REPO / "data/seed/battles" / battle
    cfg = load(D / "battle.config.json", {})
    mp, lead = cfg.get("mainPhase") or {}, cfg.get("leadIn") or {}
    b_start, b_end = lead.get("start") or mp.get("start"), mp.get("end")
    ph, ph_src = phases(D, battle)
    moments = key_moments(D)
    keys = sorted({d for _, s, e in ph for d in (s, e)} | set(moments))
    keys = [d for d in keys if (not b_start or d >= b_start) and (not b_end or d <= b_end)]

    units = [u for u in load(D / "r1-units.json", {}).get("units", []) if u.get("echelon") in COUNTED and not u.get("informal") and not u.get("retracted")]

    # 文字位置：依 crosscheck 判定（最新核對報告），只收 A／B、非查無、非非正式
    fact_grades = CC.load_context(D)
    text_pos = collections.defaultdict(set)
    for fn in ("r3-unit-positions.json", "r3-leadin-positions.json"):
        for r in load(D / fn, {}).get("positions", []):
            if r.get("retracted"): continue
            j = CC.judge(r, fact_grades, r.get("side") or CC.UNIT_SIDE.get(r.get("unitKey")))
            if j["bestGrade"] in ("A", "B") and j["level"] != "not-found" and not r.get("informal") and r.get("date"):
                text_pos[(r["unitKey"], r["date"][:10])].add(fn)

    # 讀圖位置
    map_pos, map_once = collections.defaultdict(set), collections.defaultdict(set)
    for f in sorted(glob.glob(str(D / "digitized" / "*.json"))):
        if f.endswith((".readings.json", ".cp-seeds.json", ".local.json")): continue
        m = load(f); mk = Path(f).stem
        if not (m.get("threshold") or {}).get("passes"): continue
        twice = (D / "checks" / "label-reading2" / f"{mk}.json").exists()
        for x in m.get("features", []):
            if x.get("usable") and x.get("unitKeyStatus") == "matched" and x.get("unitKey"):
                k = (x["unitKey"], (x.get("date") or m.get("mapDate") or "")[:10])
                (map_pos if twice else map_once)[k].add(mk)

    rows, per_side = [], collections.defaultdict(lambda: collections.Counter())
    for u in units:
        per = u.get("period") or {}
        s = per.get("start") if per.get("start") and per.get("startBasis") not in NO_SOURCE else b_start
        e = per.get("end") if per.get("end") and per.get("endBasis") not in NO_SOURCE else b_end
        cells = []
        for d in keys:
            if (s and d < s) or (e and d > e):
                continue
            k = (u["unitKey"], d)
            how = "text" if k in text_pos else ("map" if k in map_pos else None)
            cells.append({"date": d, "has": how, "mapOnce": sorted(map_once[k]) if not how and k in map_once else None})
            per_side[u.get("side")]["cells"] += 1; per_side[u.get("side")]["ok"] += bool(how)
        rows.append({"unitKey": u["unitKey"], "nameZh": u.get("nameZh"), "echelon": u["echelon"], "side": u.get("side"),
                     "presence": [s, e], "presenceFromSource": [s != b_start, e != b_end], "cells": cells})

    sides = {sd: {"cells": c["cells"], "ok": c["ok"], "pct": round(100 * c["ok"] / c["cells"], 1) if c["cells"] else 0.0,
                  "passes": bool(c["cells"]) and c["ok"] / c["cells"] >= THRESHOLD} for sd, c in per_side.items()}
    gaps = []
    if not moments: gaps.append("關鍵時刻還沒定（decisions.md 沒有「關鍵時刻：日期」，Q3）")
    if not (D / "phases.json").exists(): gaps.append(f"phases.json 還沒建立（G3），階段暫取 {ph_src}")
    passes = bool(sides) and all(v["passes"] for v in sides.values())
    out = {"battle": battle, "checkedOn": datetime.date.today().isoformat(), "tool": "tools/battles/check_launch.py",
           "rule": "DATA-WORKFLOW.md 第 3 節上線標準（Q3–Q8）", "battleSpan": [b_start, b_end], "phaseSource": ph_src,
           "keyDays": keys, "keyMoments": moments, "units": len(units), "sides": sides, "passes": passes, "gaps": gaps, "rows": rows}
    (D / "checks").mkdir(exist_ok=True)
    (D / "checks" / "launch-check.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    md = [f"# 上線標準檢查：{battle}", "", f"由 `tools/battles/check_launch.py` 產生，不要手改。規則：`demos/battle-v2.5/DATA-WORKFLOW.md` 第 3 節。", "",
          f"- 結果：**{'過門檻' if passes else '未過門檻'}**（每一方各自 ≥ 80%）",
          f"- 關鍵日 {len(keys)} 天（階段起迄取自 {ph_src}；關鍵時刻 {len(moments)} 個）：{'、'.join(d[5:] for d in keys)}",
          f"- 算進來的部隊 {len(units)} 支（集團軍群／方面軍、集團軍、軍）", ""]
    md += ["| 方 | 有位置的格子 | 全部格子 | 比例 | 門檻 |", "|---|---|---|---|---|"]
    md += [f"| {sd} | {v['ok']} | {v['cells']} | {v['pct']}% | {'過' if v['passes'] else '未過'} |" for sd, v in sorted(sides.items(), key=lambda x: str(x[0]))]
    if gaps:
        md += ["", "缺口："] + [f"- {g}" for g in gaps]
    md += ["", "## 逐支部隊（✓ 文字位置、▣ 讀圖位置、· 缺、○ 只有讀過一次的圖）", "", "| 部隊 | 方 | 在場 | " + " | ".join(d[5:] for d in keys) + " |", "|---|---|---|" + "---|" * len(keys)]
    for r in rows:
        cm = {c["date"]: ("✓" if c["has"] == "text" else "▣" if c["has"] == "map" else "○" if c["mapOnce"] else "·") for c in r["cells"]}
        md.append(f"| {r['nameZh'] or r['unitKey']} | {r['side']} | {r['presence'][0][5:] if r['presence'][0] else '?'}–{r['presence'][1][5:] if r['presence'][1] else '?'} | "
                  + " | ".join(cm.get(d, "") for d in keys) + " |")
    (D / "checks" / "LAUNCH.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"{battle}：{'過門檻' if passes else '未過門檻'}；" + "；".join(f"{sd} {v['ok']}/{v['cells']}（{v['pct']}%）" for sd, v in sorted(sides.items(), key=lambda x: str(x[0])))
          + f"；關鍵日 {len(keys)}、部隊 {len(units)}" + (f"；缺口 {len(gaps)}" if gaps else ""))


if __name__ == "__main__":
    main()
