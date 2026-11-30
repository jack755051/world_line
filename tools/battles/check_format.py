"""格式檢查（自檢 5a）：照 demos/battle-v2.5/DATA-WORKFLOW.md 第 6 節的固定檔案清單與欄位（G2，Tai 2026-11-30）。

用法：python3 -I tools/battles/check_format.py <battle>
寫  data/seed/battles/<battle>/checks/format-check.json。只讀 seed，不改資料。
結果分三類：
  missing  固定清單上有、資料夾裡沒有的檔
  extra    資料夾裡有、固定清單上沒有的檔（例：要併進主檔的前導期檔、應搬走的程式）
  fields   紀錄或引文沒有必要欄位（欄位不存在）
  empty    欄位在但留空：照規則可以（不推算、不填預設值），不算錯誤，但要有缺口說明
merge-log.jsonl 在第一次合併時才產生，還沒有不算缺。
"""
import collections, datetime, json, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]

FILES = ["PLAN.md", "decisions.md", "battle.config.json", "sources.json", "phases.json", "schematic.json", "map-catalog.json",
         "r1-units.json", "r3-unit-positions.json", "r4-fronts.json", "r5-engagements.json", "r6-site-control.json",
         "r7-commanders.json", "r7-missing-people.json", "r8-borders.manifest.json", "gaps.json", "name.json", "osm-places.json",
         "unit-label-aliases.json", "georef.config.json"]
R4_TEXT = ("r4-text-fronts.json", "r4-text-vertices.json")   # 名稱待統一（G2），兩個都接受，但只能有一個
DIRS = ["checks", "db", "digitized", "maps"]
OPTIONAL = {"merge-log.jsonl"}
EXTRA_WHY = {
    "r3-leadin-positions.json": "前導期要併進 r3-unit-positions.json，用欄位區分（G2）",
    "r4-leadin-fronts.json": "前導期要併進主檔，用欄位區分（G2）",
    "phase-leadin.json": "前導期要併進 phases.json（G2、G3）",
    "tools": "戰役資料夾不放程式，搬到 tools/battles/（G2）",
    "MANUAL-SOURCES.md": "筆記併進 PLAN.md 或 decisions.md（G2）",
    "ONLINE-SOURCES-PROGRESS.md": "筆記併進 PLAN.md 或 decisions.md（G2）",
    "DATA-REQUESTS-crosswalk.md": "不在固定清單；要留就列進第 6 節，否則併進 PLAN.md",
}
# (檔名, 陣列欄位, 必要欄位)：DATA-WORKFLOW.md 第 6 節
RECORDS = [
    ("r1-units.json", "units", ["unitKey", "nameOrig", "nameZh", "echelon", "side", "period", "citations"]),
    ("r3-unit-positions.json", "positions", ["unitKey", "date", "placeAsInSource", "place", "citations"]),
    ("r4-fronts.json", "fronts", ["date", "side", "lineKind", "vertices"]),
    ("r5-engagements.json", "engagements", ["key", "nameZh", "period", "place", "attackers", "defenders", "citations"]),
    ("r6-site-control.json", "sites", ["placeAsInSource", "place", "date", "controllerAfter", "citations"]),
    ("r7-commanders.json", "commanders", ["unitKey", "name", "citations"]),
]
CITE = ["sourceKey", "locator", "quote", "url", "grade"]


def main():
    battle = sys.argv[1]
    D = REPO / "data/seed/battles" / battle
    have = {p.name for p in D.iterdir()}
    missing = [f for f in FILES + DIRS if f not in have]
    r4t = [f for f in R4_TEXT if f in have]
    if not r4t: missing.append("r4-text-fronts.json 或 r4-text-vertices.json")
    known = set(FILES) | set(DIRS) | set(R4_TEXT) | OPTIONAL
    extra = [{"file": f, "why": EXTRA_WHY.get(f, "不在固定清單（DATA-WORKFLOW 第 6 節）")} for f in sorted(have - known) if not f.startswith(".")]
    if len(r4t) > 1: extra.append({"file": r4t[1], "why": "r4-text 兩個名稱並存"})

    fields, empty = collections.Counter(), collections.Counter(); samples = collections.defaultdict(list)
    for fn, arr, need in RECORDS + [(r4t[0], "fronts", ["date", "side", "vertices", "citations"])] if r4t else RECORDS:
        d = json.loads((D / fn).read_text()) if (D / fn).exists() else None
        if d is None: continue
        for i, r in enumerate(d.get(arr, [])):
            for k in need:
                tag = None
                if k not in r:
                    tag = f"{fn} 缺 {k}"                       # 欄位不存在：格式錯誤
                elif r[k] in (None, "", []):
                    tag = f"{fn} {k} 留空"                     # 欄位在但留空：照規則可以（不推算、不填預設值），要有缺口說明；不算錯誤
                    empty[tag] += 1
                    if len(samples[tag]) < 3: samples[tag].append(r.get("unitKey") or r.get("key") or r.get("lineKey") or r.get("placeAsInSource") or i)
                    continue
                if tag:
                    fields[tag] += 1
                    if len(samples[tag]) < 3: samples[tag].append(r.get("unitKey") or r.get("key") or r.get("lineKey") or r.get("placeAsInSource") or i)
            for c in r.get("citations") or []:
                for k in CITE:
                    if isinstance(c, dict) and c.get(k) in (None, ""):
                        fields[f"{fn} 引文缺 {k}"] += 1
                        if len(samples[f"{fn} 引文缺 {k}"]) < 3: samples[f"{fn} 引文缺 {k}"].append(r.get("unitKey") or r.get("key") or i)
    out = {"battle": battle, "checkedOn": datetime.date.today().isoformat(), "tool": "tools/battles/check_format.py",
           "rule": "DATA-WORKFLOW.md 第 6 節（G2）", "missing": missing, "extra": extra,
           "fields": [{"problem": k, "count": n, "examples": samples[k]} for k, n in fields.most_common()],
           "empty": [{"field": k, "count": n, "examples": samples[k], "note": "留空不算錯誤；要在 gaps.json 有說明"} for k, n in empty.most_common()],
           "errors": len(missing) + sum(fields.values())}
    (D / "checks").mkdir(exist_ok=True)
    (D / "checks" / "format-check.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{battle}：缺檔 {len(missing)}（{'、'.join(missing) or '—'}）；多出 {len(extra)}（{'、'.join(e['file'] for e in extra) or '—'}）；"
          f"缺欄位 {sum(fields.values())} 筆；留空 {sum(empty.values())} 筆（不算錯誤）")


if __name__ == "__main__":
    main()
