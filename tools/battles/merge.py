"""合併工具（最小版）：把候選檔（docs/candidate-format.md，wl-candidates/1）寫進戰役 seed。

第 4 段，seed 唯一的寫入口（DATA-WORKFLOW.md 第 2 節；G1、G5，Tai 2026-11-30）。目前只做 domain＝battle。

用法：python3 -I tools/battles/merge.py <候選檔.json> [--apply]
  預設只預演：不改 repo，預覽報告寫在候選檔旁邊（<runId>.merge-preview.md）。
  --apply：自動合併的紀錄寫進 seed；notFound 寫進 gaps.json；寫 checks/merge-<runId>.md 與 merge-log.jsonl（只新增）。

每筆候選照順序判斷，結果是四種之一：
  merged     自動合併：op＝add、目標是第 6 節的文字紀錄檔、格式完整、每筆引文過 §2b、來源已登記且等級一致、
             和 seed 既有紀錄不衝突、不是這場戰役的第一筆非正式資料。
  to-tai     列給 Tai：change／retract、說法衝突、來源未登記或等級不一致、第一筆非正式資料、
             最小版不自動處理的目標（來源、讀圖、階段、示意圖形）、舊格式轉換來的候選（run.legacy）。
  rejected   退件：格式不完整、編號不符、禁用網域、引文沒過核對、沒有原文雜湊、沒有任何可用出處。
  duplicate  seed 已經有完全相同的紀錄，不再寫。
規則不在這裡另寫：引文核對用 verify_quotes.check_quote（§2b），可信程度用 crosscheck.judge（§5）。
不連網、不查 OSM、不改來源登記、不寫資料庫。
"""
import collections, datetime, hashlib, json, sys, unicodedata
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools" / "battles")); sys.path.insert(0, str(REPO / "tools"))
import verify_quotes as VQ  # noqa: E402
import crosscheck as CC  # noqa: E402
from source_policy import banned  # noqa: E402
from battle_run import paths  # noqa: E402

TODAY = datetime.date.today().isoformat()
TOOL = "tools/battles/merge.py"
SCHEMA = "wl-candidates/1"

# 最小版自動合併的目標：(陣列欄位, 識別欄位, 必要欄位)。其餘目標一律列給 Tai。
TEXT_TARGETS = {
    "r1-units.json": ("units", lambda r: [r.get("unitKey")], ["unitKey", "nameOrig", "echelon", "side", "citations"]),
    "r3-unit-positions.json": ("positions", lambda r: [r.get("unitKey"), r.get("date")], ["unitKey", "date", "placeAsInSource", "place", "citations"]),
    "r4-text-fronts.json": ("fronts", lambda r: [r.get("date"), r.get("side"), r.get("lineKey")], ["date", "side", "vertices", "citations"]),
    "r4-text-vertices.json": ("fronts", lambda r: [r.get("date"), r.get("side"), r.get("lineKey")], ["date", "side", "vertices", "citations"]),
    "r5-engagements.json": ("engagements", lambda r: [r.get("key")], ["key", "period", "place", "citations"]),
    "r6-site-control.json": ("sites", lambda r: [r.get("placeAsInSource"), r.get("date")], ["placeAsInSource", "place", "date", "controllerAfter", "citations"]),
    "r7-commanders.json": ("commanders", lambda r: [r.get("unitKey"), r.get("personKey") or r.get("name")], ["unitKey", "name", "citations"]),
}
DERIVED = ("confidence",)   # 由檢查算出、不屬於紀錄本身的欄位：比對重複時忽略


def quote_sha(q):
    return VQ.quote_sha(q)


def identity(target, record):
    spec = TEXT_TARGETS.get(target)
    if spec:
        return spec[1](record)
    for k in ("key", "sourceKey", "mapKey", "unitKey", "lineKey"):
        if record.get(k):
            return [record[k]]
    return [json.dumps(record, ensure_ascii=False, sort_keys=True)]


def make_cid(domain, key, target, record):
    """固定編號（docs/candidate-format.md 第 4 節）：domain＋key＋target＋識別欄位＋每筆引文的「網址＋引文雜湊」。產出端與轉換程式也用這個函式。"""
    cites = sorted(((c.get("url") or "").split("#")[0], quote_sha(c["quote"])) for c in record.get("citations") or [] if isinstance(c, dict) and c.get("quote"))
    blob = json.dumps([domain, key, target, identity(target, record), cites], ensure_ascii=False, sort_keys=True)
    return "c-" + hashlib.sha256(blob.encode()).hexdigest()[:12]


def raw_sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def find_raw_with_sha(url, battle, want):
    """找雜湊相符的原文：先查共用快取（檔名就是內容雜湊），再查舊快取。"""
    import source_fetch as SF
    p = SF.by_sha(want)
    if p:
        return p
    name = paths.ukey(url) + ".raw"
    for d in paths.cache_roots(REPO, battle):
        p = d / name
        if p.is_file() and raw_sha(p) == want:
            return p
    return None


def strip(record):
    return {k: v for k, v in record.items() if k not in DERIVED}


def load(p, default=None):
    p = Path(p)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default


def dump_like(p, d):
    """照原檔縮排寫回（seed 檔是 indent 1 或 2），避免無關的排版差異。"""
    p = Path(p); raw = p.read_text(encoding="utf-8") if p.exists() else ""
    ind = next((i for i in (1, 2) if raw and json.dumps(json.loads(raw), ensure_ascii=False, indent=i) + "\n" == raw), 1)
    p.write_text(json.dumps(d, ensure_ascii=False, indent=ind) + "\n", encoding="utf-8")


class Merge:
    def __init__(self, cand_path, apply=False):
        self.cand_path = Path(cand_path); self.apply = apply
        self.env = load(self.cand_path)
        if not self.env or self.env.get("schema") != SCHEMA:
            raise SystemExit(f"不是 {SCHEMA} 候選檔：{cand_path}")
        if self.env.get("domain") != "battle":
            raise SystemExit(f"最小版只做 domain＝battle（這個檔是 {self.env.get('domain')}）")
        self.battle = self.env["key"]; self.run = self.env.get("run") or {}; self.run_id = self.run.get("runId") or self.cand_path.stem
        self.D = REPO / "data/seed/battles" / self.battle
        if not self.D.is_dir():
            raise SystemExit(f"找不到戰役資料夾：{self.D}")
        src = load(self.D / "sources.json", {}); self.sources = src.get("sources", src)
        self.docs = {t: load(self.D / t) for t in TEXT_TARGETS if (self.D / t).exists()}
        self.log = [json.loads(l) for l in (self.D / "merge-log.jsonl").read_text().splitlines() if l.strip()] if (self.D / "merge-log.jsonl").exists() else []
        self.merged_cids = {x["cid"] for x in self.log if x.get("result") == "merged"}
        self.results = []
        self._init_judge()

    def _init_judge(self):
        cfg = load(self.D / "battle.config.json", {})
        CC.FAM.clear(); CC.FAM.update((cfg.get("sourceFamilies") or {}).get("map", {}))
        CC.SIDES.clear(); CC.SIDES.update((cfg.get("sourceFamilies") or {}).get("sides", {}))
        CC.UNIT_SIDE.clear()
        CC.UNIT_SIDE.update({u["unitKey"]: u.get("side") for u in (self.docs.get("r1-units.json") or {}).get("units", [])})
        self.fact_grades = tuple(cfg.get("battleFactGrades", ["A", "B"]))
        # 既有的核對報告也載入，讓「這場戰役有沒有非正式資料」用同一套判定
        CC.QC_REPORT.clear()
        qp = self.D / "checks" / "quote-check.json"
        if qp.exists():
            CC.QC_REPORT.update({(x["url"], x["quoteSha"]): x["status"] for x in load(qp).get("checked", [])})
        self.has_informal = False
        for t, d in self.docs.items():
            arr = TEXT_TARGETS[t][0]
            for r in d.get(arr, []):
                if r.get("informal") or CC.judge(r, self.fact_grades)["bestGrade"] == "C":
                    self.has_informal = True; break

    def check_citations(self, record):
        """§2a、§2b、§2：每筆引文。回傳 (退件理由, 列給 Tai 的理由)。"""
        rej, tai = [], []
        for i, c in enumerate(record.get("citations") or []):
            tag = f"引文 {i + 1}"
            if not isinstance(c, dict) or not c.get("quote") or not c.get("url") or not c.get("sourceKey"):
                rej.append(f"{tag} 缺 quote／url／sourceKey"); continue
            url = c["url"].split("#")[0]
            hit = banned(url)
            if hit:
                rej.append(f"{tag} 禁用網域 {hit}"); continue
            s = self.sources.get(c["sourceKey"])
            if not s:
                tai.append(f"{tag} 來源 {c['sourceKey']} 未登記（新來源要 Tai 決定等級與家族）")
            elif s.get("grade") != c.get("grade"):
                tai.append(f"{tag} 等級 {c.get('grade')} 和登記的 {s.get('grade')} 不同（§2）")
            if not c.get("rawSha256"):
                rej.append(f"{tag} 沒有原文雜湊（§2a：算未核對）"); continue
            raw_p = find_raw_with_sha(url, self.battle, c["rawSha256"])
            if not raw_p:
                rej.append(f"{tag} 快取裡找不到雜湊相符的原文（§2a：算未核對）"); continue
            texts, is_pdf = VQ.extract_texts(raw_p, url, txt_dir=Path.home() / "wl-source-cache/battles" / self.battle / "text")
            st, why = VQ.check_quote(c["quote"], texts, is_pdf)
            if st != "verbatim":
                rej.append(f"{tag} {why}"); continue
            CC.QC_REPORT[(url, quote_sha(c["quote"]))] = "verbatim"
        return rej, tai

    def decide(self, cand, seen):
        cid, target, op, rec = cand.get("cid"), cand.get("target"), cand.get("op", "add"), cand.get("record") or {}
        r = {"cid": cid, "target": target, "op": op, "identity": identity(target, rec) if target else None}
        if not cid or not target or not rec:
            return {**r, "result": "rejected", "why": ["缺 cid／target／record"]}
        want = make_cid("battle", self.battle, target, rec)
        if cid != want:
            return {**r, "result": "rejected", "why": [f"編號不符（應為 {want}）"]}
        if cid in self.merged_cids:
            return {**r, "result": "duplicate", "why": ["這個編號已經合併過（merge-log.jsonl）"]}
        if op != "add":
            return {**r, "result": "to-tai", "why": [f"op＝{op}：修改或撤掉既有紀錄一律列給 Tai"]}
        if target not in TEXT_TARGETS:
            return {**r, "result": "to-tai", "why": [f"{target}：最小版不自動合併（來源、讀圖、階段、示意圖形都列給 Tai）"]}
        if target not in self.docs:
            return {**r, "result": "rejected", "why": [f"這場戰役沒有 {target}（照 G2 固定檔清單）"]}
        arr, idf, need = TEXT_TARGETS[target]
        miss = [k for k in need if rec.get(k) in (None, "", [])]
        if miss:
            return {**r, "result": "rejected", "why": [f"缺必要欄位：{'、'.join(miss)}（5a）"]}
        rej, tai = self.check_citations(rec)
        if rej:
            return {**r, "result": "rejected", "why": rej + tai}
        j = CC.judge(rec, self.fact_grades, (rec.get("side") or CC.UNIT_SIDE.get(rec.get("unitKey"))) if target in CC.SIDED else None)
        r["level"] = j["level"]
        if not j["bestGrade"]:
            return {**r, "result": "rejected", "why": ["沒有任何可用的出處（§5 查無）"]}
        ident = json.dumps(idf(rec), ensure_ascii=False)
        same = [x for x in self.docs[target].get(arr, []) if json.dumps(idf(x), ensure_ascii=False) == ident]
        if any(strip(x) == strip(rec) for x in same):
            return {**r, "result": "duplicate", "why": ["seed 已有完全相同的紀錄"]}
        if same:
            tai.append(f"說法衝突：seed 已有同一識別（{ident}）但內容不同的紀錄（不自己選）")
        if ident in seen:
            tai.append(f"同一批裡有兩筆同一識別（{ident}）")
        if j["bestGrade"] == "C" and not self.has_informal:
            tai.append("這場戰役的第一筆非正式資料（只有 C 級，§6b E1）")
        if self.run.get("legacy"):
            # 舊候選檔轉換來的：當時的人工判讀（usability-review）、Tai 裁示（MERGE-NOTES）、建置程式的改名都不在候選檔裡，
            # 自動合併可能繞過那些決定或重複寫入（2026-11-30 試跑波蘭：r4 前線的 side／lineKey 在併入時被改過名）。一律列給 Tai。
            tai.append("舊格式轉換：先前的人工判讀與 Tai 裁示不在候選檔裡，不自動合併")
        if tai:
            return {**r, "result": "to-tai", "why": tai}
        seen.add(ident)
        if j["bestGrade"] == "C":
            self.has_informal = True
        return {**r, "result": "merged", "why": [f"可信程度 {CC.ZH[j['level']]}（{j['why']}）"], "_record": rec, "_arr": arr}

    def run_all(self):
        seen = set()
        for cand in self.env.get("candidates") or []:
            self.results.append(self.decide(cand, seen))
        changed = set()
        for r in self.results:
            if r["result"] == "merged":
                self.docs[r["target"]].setdefault(r["_arr"], []).append(r["_record"]); changed.add(r["target"])
        nf = self.env.get("notFound") or []
        if self.apply:
            for t in changed:
                dump_like(self.D / t, self.docs[t])
            if nf:
                G = self.D / "gaps.json"; g = load(G, {"gaps": []}); known = {(x.get("target"), x.get("kind")) for x in g["gaps"]}
                for x in nf:
                    item = {"target": x.get("gapId") or x.get("target"), "kind": "not_found", "note": x.get("note") or x.get("why"),
                            "tried": x.get("tried") or x.get("triedSources"), "checkedOn": self.run.get("producedOn") or TODAY, "tool": TOOL, "runId": self.run_id}
                    if (item["target"], item["kind"]) not in known:
                        g["gaps"].append(item); known.add((item["target"], item["kind"]))
                dump_like(G, g)
            with (self.D / "merge-log.jsonl").open("a", encoding="utf-8") as f:
                for r in self.results:
                    f.write(json.dumps({"cid": r["cid"], "runId": self.run_id, "target": r["target"], "result": r["result"], "why": r["why"], "date": TODAY}, ensure_ascii=False) + "\n")
        return self.report(len(nf))

    def report(self, n_nf):
        c = collections.Counter(r["result"] for r in self.results)
        zh = {"merged": "自動合併", "to-tai": "列給 Tai", "rejected": "退件", "duplicate": "已存在"}
        md = [f"# 合併報告：{self.battle} {self.run_id}", "",
              f"{'已寫入' if self.apply else '預演（未寫入）'}，{TODAY}，`{TOOL}`。候選檔：`{self.cand_path}`（{self.env.get('stage')}，{self.run.get('tool')}）。", "",
              "| 結果 | 筆數 |", "|---|---|"] + [f"| {zh[k]} | {c.get(k, 0)} |" for k in zh] + [f"| 查無（寫進 gaps.json） | {n_nf} |", ""]
        for k in ("to-tai", "rejected", "merged", "duplicate"):
            rs = [r for r in self.results if r["result"] == k]
            if not rs: continue
            md += [f"## {zh[k]}（{len(rs)}）", ""]
            md += [f"- `{r['cid']}` {r['target']} {json.dumps(r['identity'], ensure_ascii=False)}：{'；'.join(r['why'])}" for r in rs] + [""]
        out = (self.D / "checks" / f"merge-{self.run_id}.md") if self.apply else self.cand_path.with_name(self.run_id + ".merge-preview.md")
        out.parent.mkdir(parents=True, exist_ok=True); out.write_text("\n".join(md) + "\n", encoding="utf-8")
        line = "、".join(f"{zh[k]} {c.get(k, 0)}" for k in zh) + f"、查無 {n_nf}"
        print(f"{self.battle} {self.run_id} {'已寫入' if self.apply else '預演'}：{line}。報告：{out}")
        return c


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    Merge(sys.argv[1], apply="--apply" in sys.argv).run_all()
