"""全專案來源登記簿（docs/source-registry.md；source-rules.md §2；Tai 2026-12-01「好，照建議做」）。

登記簿：data/source-registry.jsonl，一行一份來源（作品＋實際讀到的版本），是正本；資料庫 sources 表照它寫入。
這支程式只查詢和檢查，不提供直接寫入。寫入只經合併工具（tools/battles/merge.py，target＝source-registry），
新來源、改等級、改家族一律列給 Tai。

用法：
  python3 -I tools/source_registry.py get <代碼>
  python3 -I tools/source_registry.py url <網址>
  python3 -I tools/source_registry.py check                 # 登記簿本身：格式、重複代碼、同網址同版本登記兩次、缺評等依據
  python3 -I tools/source_registry.py check-citations <資料夾>  # 該資料夾 seed 引文的等級是否和登記簿一致（只看已登記的代碼）
只讀，不改任何檔。
"""
import collections, json, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PATH = REPO / "data" / "source-registry.jsonl"
FIELDS = ["key", "work", "title", "authors", "publisher", "year", "edition", "url", "altUrls", "version", "archiveSnapshot",
          "manual", "grade", "gradeBasis", "family", "side", "license", "rawSha256", "dbId", "registeredOn", "decision"]
NEED = ["key", "work", "title", "version", "grade", "gradeBasis", "family"]   # 欄位要在；值可以是 null 的只有 family（自成一族）
GRADES = {"A", "B", "C", "X"}
VERSIONS = {"scan", "transcription", "edition", "web"}
_cache = None


def norm_url(u):
    return (u or "").split("#")[0].rstrip("/")


def read_lines(path=PATH):
    """[(行號, 紀錄或 None, 原文)]，保留原文讓改寫時其他行一字不動。"""
    path = Path(path)
    if not path.exists():
        return []
    out = []
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            out.append((i, None, line)); continue
        try:
            out.append((i, json.loads(line), line))
        except json.JSONDecodeError:
            out.append((i, None, line))
    return out


def load(path=PATH, live_only=True):
    """{代碼: 紀錄}。同一代碼出現兩次以最後一行為準（check 會列出來）。預設略過已撤掉的。"""
    global _cache
    if path == PATH and _cache is not None and live_only:
        return _cache
    reg = {}
    for _, r, _ in read_lines(path):
        if r and r.get("key") and not (live_only and r.get("retracted")):
            reg[r["key"]] = r
    if path == PATH and live_only:
        _cache = reg
    return reg


def reset():
    global _cache
    _cache = None


def get(key, path=PATH):
    return load(path).get(key)


def by_url(url, path=PATH):
    """這個網址登記過的所有版本（主網址或 altUrls）。"""
    u = norm_url(url)
    return [r for r in load(path).values() if u and (norm_url(r.get("url")) == u or u in {norm_url(x) for x in r.get("altUrls") or []})]


def problems(rec):
    """一筆紀錄的格式問題（合併工具和 check 共用）。"""
    out = [f"缺欄位 {k}" for k in NEED if k not in rec]
    if rec.get("grade") not in GRADES:
        out.append(f"等級 {rec.get('grade')!r} 不是 A／B／C／X")
    if rec.get("version") not in VERSIONS:
        out.append(f"version {rec.get('version')!r} 不是 {'／'.join(sorted(VERSIONS))}")
    if "gradeBasis" in rec and not rec.get("gradeBasis"):
        out.append("評等依據留空（§2：每個來源登記時寫明評等依據）")
    if not rec.get("url") and not rec.get("manual") and not (rec.get("publisher") and rec.get("year")):
        out.append("沒有網址，也沒有書目（出版者＋年份）或人工取得紀錄")
    return out


def write_record(rec, replace_key=None, path=PATH):
    """給合併工具用：新增一行，或換掉同一代碼那一行；其他行原樣保留。"""
    path = Path(path); lines = read_lines(path)
    line = json.dumps(rec, ensure_ascii=False)
    if replace_key is None:
        texts = [t for _, _, t in lines] + [line]
    else:
        hit = [i for i, (_, r, _) in enumerate(lines) if r and r.get("key") == replace_key]
        if not hit:
            raise KeyError(replace_key)
        texts = [t for _, _, t in lines]; texts[hit[-1]] = line
    path.write_text("".join(t + "\n" for t in texts), encoding="utf-8")
    reset()


def check(path=PATH):
    rows = read_lines(path)
    errs, keys, urlver = [], collections.Counter(), collections.defaultdict(list)
    for i, r, raw in rows:
        if r is None:
            if raw.strip(): errs.append(f"第 {i} 行不是 JSON")
            continue
        keys[r.get("key")] += 1
        if r.get("retracted"): continue
        errs += [f"第 {i} 行 {r.get('key')}：{p}" for p in problems(r)]
        if r.get("url"):
            urlver[(norm_url(r["url"]), r.get("version"))].append(r.get("key"))
    errs += [f"代碼 {k} 登記了 {n} 次" for k, n in keys.items() if n > 1]
    errs += [f"{u} 版本 {v} 登記了 {len(ks)} 次：{'、'.join(ks)}" for (u, v), ks in urlver.items() if len(ks) > 1]
    return {"records": sum(1 for _, r, _ in rows if r), "problems": errs}


def check_citations(folder, path=PATH):
    reg = load(path); out = []
    def walk(o, f):
        if isinstance(o, dict):
            for c in o.get("citations") or [] if isinstance(o.get("citations"), list) else []:
                if isinstance(c, dict) and c.get("sourceKey") in reg and c.get("grade") != reg[c["sourceKey"]].get("grade"):
                    out.append(f"{f}：{c['sourceKey']} 引文等級 {c.get('grade')}，登記簿 {reg[c['sourceKey']].get('grade')}")
            for v in o.values(): walk(v, f)
        elif isinstance(o, list):
            for v in o: walk(v, f)
    for p in sorted(Path(folder).rglob("*.json")):
        try: walk(json.loads(p.read_text(encoding="utf-8")), str(p.relative_to(REPO) if p.is_relative_to(REPO) else p))
        except Exception: pass
    return out


def main():
    a = sys.argv[1:]
    if not a: raise SystemExit(__doc__)
    if a[0] == "get":
        print(json.dumps(get(a[1]), ensure_ascii=False, indent=1))
    elif a[0] == "url":
        print(json.dumps(by_url(a[1]), ensure_ascii=False, indent=1))
    elif a[0] == "check":
        r = check(); print(f"登記簿 {r['records']} 筆；問題 {len(r['problems'])}")
        for p in r["problems"]: print(" ", p)
    elif a[0] == "check-citations":
        r = check_citations(a[1]); print(f"等級和登記簿不一致 {len(r)} 筆")
        for p in r[:200]: print(" ", p)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
