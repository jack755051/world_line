"""合併工具（最小版）：把候選檔（docs/candidate-format.md，wl-candidates/1）寫進戰役 seed。

第 4 段，seed 唯一的寫入口（DATA-WORKFLOW.md 第 2 節；G1、G5，Tai 2026-11-30）。domain＝battle（data/seed/battles/<key>/）
與 domain＝event（data/seed/<key>/，docs/event-acquisition-plan.md 第 3–4 節，E2：Tai 2026-12-01 全專案只留這一支合併工具）。
事件類：target 只能是 events.json、regimes.json、source-registry；引文（含 names 底下的）一律查登記簿；
新增事件和 seed 不衝突、引文都過才自動合併，政權一律列給 Tai，其餘分流照共通規則。

用法：python3 -I tools/battles/merge.py <候選檔.json> [--apply]
  預設只預演：不改 repo，預覽報告寫在候選檔旁邊（<runId>.merge-preview.md）。
  --apply：自動合併的紀錄寫進 seed；notFound 寫進 gaps.json；寫 checks/merge-<runId>.md 與 merge-log.jsonl（只新增）。

每筆候選照順序判斷，結果是四種之一：
  merged     自動合併：op＝add、目標是第 6 節的文字紀錄檔、格式完整、每筆引文過 §2b、來源已登記且等級一致、
             和 seed 既有紀錄不衝突、不是這場戰役的第一筆非正式資料。
  merged-by-tai／rejected-by-tai
             列給 Tai 的，Tai 決定後在 decisions.md 記一行「合併：<cid> 收」或「合併：<cid> 不收」（歸在上方最近的 ### D-NNN），
             再跑一次就照決定寫入或退件。修改：換掉同一識別的紀錄，原本的內容記進 merge-log 的 previous；
             撤掉：不刪，紀錄加 retracted {on, decision, reason}，crosscheck、check_launch、匯入程式都跳過。
             目標可以是文字紀錄檔、phases.json、schematic.json、source-registry（全專案來源登記簿）、sources.json（舊的戰役登記）、
             digitized/<mapKey>.json（整張圖）。
  to-tai     列給 Tai：change／retract、說法衝突、來源未登記或等級不一致、第一筆非正式資料、
             最小版不自動處理的目標（來源、讀圖、階段、示意圖形）、舊格式轉換來的候選（run.legacy）。
  rejected   退件：格式不完整、編號不符、禁用網域、引文沒過核對、沒有原文雜湊、沒有任何可用出處。
  duplicate  seed 已經有完全相同的紀錄，不再寫。
規則不在這裡另寫：引文核對用 verify_quotes.check_quote（§2b），可信程度用 crosscheck.judge（§5）。
來源登記：引文的 sourceKey 先查全專案登記簿（tools/source_registry.py），沒有再查戰役 sources.json（搬進登記簿之前兩邊都讀）。
不連網、不查 OSM、不寫資料庫。
"""
import collections, datetime, hashlib, json, re, sys, unicodedata
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools" / "battles")); sys.path.insert(0, str(REPO / "tools"))
import verify_quotes as VQ  # noqa: E402
import crosscheck as CC  # noqa: E402
import compare_readings as CR  # noqa: E402
import georef as GEO  # noqa: E402
import map_images as MI  # noqa: E402
from source_policy import banned  # noqa: E402
from battle_run import paths  # noqa: E402
import source_registry as SR  # noqa: E402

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
    "r7-missing-people.json": ("people", lambda r: [r.get("name")], ["name", "citations"]),
    # 前導期兩個檔要併進主檔（G2），併之前先列為目標，讓改等級等修改能走合併工具（2026-12-01）
    "r3-leadin-positions.json": ("positions", lambda r: [r.get("unitKey"), r.get("date")], ["unitKey", "date", "placeAsInSource", "place", "citations"]),
    "r4-leadin-fronts.json": ("fronts", lambda r: [r.get("date"), r.get("side"), r.get("lineKey") or r.get("label")], ["date", "side", "vertices", "citations"]),
}
ARRAY_TARGETS = {**TEXT_TARGETS,
                 "phases.json": ("phases", lambda r: [r.get("key")], ["key", "nameZh", "start", "end", "citations"]),
                 "schematic.json": ("shapes", lambda r: [r.get("key")], ["key", "kind", "citations"]),
                 # 檔內第二個陣列：「檔名#欄位」，和主檔共用同一份內容（2026-12-01：r3 沒對上名冊的部隊也要能改等級）。不在 TEXT_TARGETS，一律列給 Tai
                 "r3-unit-positions.json#unmatchedUnits": ("unmatchedUnits", lambda r: [r.get("nameAsInSource"), r.get("date"), r.get("placeAsInSource")],
                                                           ["nameAsInSource", "date", "citations"])}
SOURCE_NEED = ["sourceKey", "title", "grade", "gradeBasis", "family"]
MAP_NEED = ["mapKey", "mapDate", "source", "control_points", "features"]
# 推導檔（整個檔一筆，由 seed 既有資料算出；E3）：(必要欄位)。一律列給 Tai。
# 事件類（domain＝event）的陣列目標：檔可以是頂層陣列或 {欄位: [...]}；識別是 key（政權沒有 key 時用 slug）
EVENT_TARGETS = {"events.json": ("events", lambda r: [r.get("key")], ["key"]),
                 "regimes.json": ("regimes", lambda r: [r.get("key") or r.get("slug")], [])}
DOMAIN_TARGETS = {"event": set(EVENT_TARGETS) | {"source-registry"}}   # battle 不限（照固定檔清單）
DERIVED_TARGETS = {"r4-fronts.json": ["fronts", "gapsByDate"], "map-catalog.json": ["maps"],
                   "name.json": ["nameEn", "nameZh", "citations"]}   # name.json 不是推導檔，但同樣整個檔一筆、一律列給 Tai（2026-12-01）
REG_TARGET = "source-registry"   # data/source-registry.jsonl（docs/source-registry.md）
MAP_TARGET = re.compile(r"^digitized/[A-Za-z0-9_.-]+\.json$")
DERIVED = ("confidence",)   # 由檢查算出、不屬於紀錄本身的欄位：比對重複時忽略


def quote_sha(q):
    return VQ.quote_sha(q)


def identity(target, record):
    spec = ARRAY_TARGETS.get(target) or EVENT_TARGETS.get(target)
    if spec:
        return spec[1](record)
    if target == "sources.json":
        return [record.get("sourceKey")]
    if target == REG_TARGET:
        return [record.get("key")]
    if target in DERIVED_TARGETS:
        return [target]
    if MAP_TARGET.match(target or ""):
        return [record.get("mapKey") or target]
    for k in ("key", "sourceKey", "mapKey", "unitKey", "lineKey"):
        if record.get(k):
            return [record[k]]
    return [json.dumps(record, ensure_ascii=False, sort_keys=True)]


def make_cid(domain, key, target, record, op="add"):
    """固定編號（docs/candidate-format.md 第 4 節）：domain＋key＋target＋op＋識別欄位＋每筆引文的「網址＋引文雜湊」＋紀錄內容雜湊。
    內容相同、重跑得到同一個編號；內容改了（修改、登記簿這類沒有引文的紀錄）或 op 不同（撤掉）就是新編號。產出端與轉換程式也用這個函式。"""
    cites = sorted(((c.get("url") or "").split("#")[0], quote_sha(c["quote"])) for c in record.get("citations") or [] if isinstance(c, dict) and c.get("quote"))
    body = hashlib.sha256(json.dumps(strip(record), ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    blob = json.dumps([domain, key, target, op, identity(target, record), cites, body], ensure_ascii=False, sort_keys=True)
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


def _field(rec, path):
    """match 用的欄位：一般欄位，或 citations[0].quote 這種寫法。"""
    if path == "citations[0].quote":
        cs = rec.get("citations") or []
        return cs[0].get("quote") if cs and isinstance(cs[0], dict) else None
    return rec.get(path)


def strip(record):
    return {k: v for k, v in record.items() if k not in DERIVED}


def strip_file(doc):
    """推導檔比對用：每筆紀錄去掉計算欄（confidence 等）。"""
    return {k: ([strip(x) if isinstance(x, dict) else x for x in v] if isinstance(v, list) else v) for k, v in (doc or {}).items()}


def all_citations(o):
    """紀錄裡所有引文（含 names 底下等巢狀的）：有 quote 和 url 的字典。事件類用。"""
    out = []
    if isinstance(o, dict):
        if "quote" in o and "url" in o: out.append(o)
        for v in o.values(): out += all_citations(v)
    elif isinstance(o, list):
        for v in o: out += all_citations(v)
    return out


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
        self.domain = self.env.get("domain")
        if self.domain not in ("battle", "event"):
            raise SystemExit(f"只做 domain＝battle／event（這個檔是 {self.domain}）")
        self.battle = self.env["key"]; self.run = self.env.get("run") or {}; self.run_id = self.run.get("runId") or self.cand_path.stem
        self.D = REPO / ("data/seed/battles" if self.domain == "battle" else "data/seed") / self.battle
        if not self.D.is_dir():
            raise SystemExit(f"找不到{'戰役' if self.domain == 'battle' else '主體'}資料夾：{self.D}")
        self.list_form = set()   # 原檔是頂層陣列的事件類目標，寫回時照原樣
        self.src_doc = load(self.D / "sources.json", {}); self.sources = self.src_doc.get("sources", self.src_doc)
        self.map_writes = {}; self.reg_writes = []
        self.docs = {t: load(self.D / t) for t in TEXT_TARGETS if (self.D / t).exists()}
        self.log = [json.loads(l) for l in (self.D / "merge-log.jsonl").read_text().splitlines() if l.strip()] if (self.D / "merge-log.jsonl").exists() else []
        self.merged_cids = {x["cid"] for x in self.log if x.get("result") == "merged"}
        self.results = []
        self.approvals = self._load_approvals()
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
        for t, d in list(self.docs.items()):
            if t not in TEXT_TARGETS: continue
            arr = TEXT_TARGETS[t][0]
            for r in d.get(arr, []):
                if r.get("informal") or CC.judge(r, self.fact_grades)["bestGrade"] == "C":
                    self.has_informal = True; break

    def check_citations(self, record):
        """§2a、§2b、§2：每筆引文。回傳 (退件理由, 列給 Tai 的理由)。"""
        rej, tai = [], []
        cits = all_citations(record) if self.domain == "event" else (record.get("citations") or [])
        for i, c in enumerate(cits):
            tag = f"引文 {i + 1}"
            if not isinstance(c, dict) or not c.get("quote") or not c.get("url") or not c.get("sourceKey"):
                rej.append(f"{tag} 缺 quote／url／sourceKey"); continue
            url = c["url"].split("#")[0]
            hit = banned(url)
            if hit:
                rej.append(f"{tag} 禁用網域 {hit}"); continue
            s = SR.get(c["sourceKey"]) or (self.sources.get(c["sourceKey"]) if self.domain == "battle" else None)   # 事件類沒有 sources.json，只查登記簿
            if not s:
                tai.append(f"{tag} 來源 {c['sourceKey']} 未登記（{'登記簿和 sources.json 都沒有' if self.domain == 'battle' else '登記簿沒有'}；新來源要 Tai 決定等級與家族）")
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

    # ---------- Tai 的決定（decisions.md） ----------
    def _load_approvals(self):
        """decisions.md 裡寫成「合併：c-xxxxxxxxxxxx 收」或「合併：c-xxxxxxxxxxxx 不收」的行，屬於它上方最近的 ### D-NNN。
        列給 Tai 的候選，Tai 決定後照這個格式記進 decisions.md（G8），合併工具再依編號寫入或退件。"""
        out, cur = {}, None
        p = self.D / "decisions.md"
        if not p.exists(): return out
        for line in p.read_text(encoding="utf-8").splitlines():
            m = re.match(r"#+\s*(D-\d+)", line)
            if m: cur = m.group(1); continue
            for cid, verdict in re.findall(r"合併[:：]\s*(c-[0-9a-f]{12})\s*(不收|收)", line):
                out[cid] = (verdict, cur)
        return out

    def _existing(self, target):
        """回傳 (容器, 陣列欄位或 None)。sources.json 是字典；digitized/*.json 是整個檔。"""
        if target in EVENT_TARGETS:
            if target not in self.docs:
                arr = EVENT_TARGETS[target][0]; d = load(self.D / target)
                if isinstance(d, list) or d is None:   # 事件類的檔是頂層陣列（event-acquisition-plan 第 3 節）；新建的也一樣
                    self.list_form.add(target); d = {arr: d or []}
                self.docs[target] = d if d is not None else {arr: []}
            return self.docs[target], EVENT_TARGETS[target][0]
        if target in ARRAY_TARGETS:
            if target not in self.docs and "#" in target and target.split("#")[0] in self.docs:
                self.docs[target] = self.docs[target.split("#")[0]]   # 同一個檔：共用同一份內容，寫回時才不會互相蓋掉
            if target not in self.docs:
                d = load(self.D / target.split("#")[0])
                if d is None:
                    # 固定清單上的檔還沒建立（例：phases.json 第一次寫入）：從空的陣列開始（2026-12-01）
                    d = {ARRAY_TARGETS[target][0]: []}
                self.docs[target] = d
            return self.docs[target], ARRAY_TARGETS[target][0]
        if target == "sources.json":
            return self.src_doc, None
        if target == REG_TARGET:
            return SR.load(live_only=False), None
        if target in DERIVED_TARGETS:
            return load(self.D / target), None
        if MAP_TARGET.match(target):
            return load(self.D / target), None
        return None, None

    def _format(self, target, rec):
        if target == REG_TARGET:
            return [f"登記簿格式：{p}" for p in SR.problems(rec)]
        if target in DERIVED_TARGETS:
            miss = [k for k in DERIVED_TARGETS[target] if k not in rec]
            return [f"缺必要欄位：{'、'.join(miss)}（5a）"] if miss else []
        if self.domain in DOMAIN_TARGETS and target not in DOMAIN_TARGETS[self.domain]:
            return [f"domain＝{self.domain} 的 target 只能是 {'、'.join(sorted(DOMAIN_TARGETS[self.domain]))}"]
        if self.domain == "battle" and target in EVENT_TARGETS:
            return [f"{target} 是事件類的目標，不屬於戰役"]
        if target in EVENT_TARGETS:
            miss = [k for k in EVENT_TARGETS[target][2] if k not in rec]
            return [f"缺必要欄位：{'、'.join(miss)}"] if miss else []
        need = (ARRAY_TARGETS.get(target) or (None, None, []))[2] if target in ARRAY_TARGETS else \
               SOURCE_NEED if target == "sources.json" else MAP_NEED if MAP_TARGET.match(target) else None
        if need is None:
            return [f"{target} 不在固定檔清單（DATA-WORKFLOW 第 6 節）"]
        miss = [k for k in need if k not in rec]
        if miss:
            return [f"缺必要欄位：{'、'.join(miss)}（5a）"]
        if MAP_TARGET.match(target):
            bad = [f"標註 {i + 1} 缺 label 或 px" for i, f in enumerate(rec.get("features") or []) if not f.get("label") or not f.get("px")]
            bad += [f"控制點 {n} 缺 px 或 lonlat" for n, c in (rec.get("control_points") or {}).items() if not c.get("px") or not c.get("lonlat")]
            if target != f"digitized/{rec.get('mapKey')}.json":
                bad.append(f"target 和 mapKey 不一致（{rec.get('mapKey')}）")
            return bad[:10]
        return []

    def decide(self, cand, seen):
        cid, target, op, rec = cand.get("cid"), cand.get("target"), cand.get("op", "add"), cand.get("record") or {}
        r = {"cid": cid, "target": target, "op": op, "identity": identity(target, rec) if target else None, "replaces": cand.get("replaces")}
        if not cid or not target or not rec or op not in ("add", "change", "retract"):
            return {**r, "result": "rejected", "why": ["缺 cid／target／record，或 op 不是 add／change／retract"]}
        want = make_cid(self.domain, self.battle, target, rec, op)
        if cid != want:
            return {**r, "result": "rejected", "why": [f"編號不符（應為 {want}）"]}
        if cid in self.merged_cids:
            return {**r, "result": "duplicate", "why": ["這個編號已經合併過（merge-log.jsonl）"]}
        bad = self._format(target, rec) if op != "retract" else []
        if bad:
            return {**r, "result": "rejected", "why": bad}
        rej, tai = self.check_citations(rec) if op != "retract" else ([], [])
        if rej:
            return {**r, "result": "rejected", "why": rej + tai}
        cont, arr = self._existing(target)
        if op != "add":
            tai.append(f"op＝{op}：修改或撤掉既有紀錄一律列給 Tai")
            if self._find(target, cont, arr, cand.get("replaces") or r["identity"], cand.get("replacesMatch")) is None:
                return {**r, "result": "rejected", "why": [f"要{('修改' if op == 'change' else '撤掉')}的既有紀錄找不到（{cand.get('replaces')}）"]}
        if target in EVENT_TARGETS:
            if target == "regimes.json":
                tai.append("政權：新建或修改一律列給 Tai")
            if op == "add":
                ident = json.dumps(identity(target, rec), ensure_ascii=False)
                same = [x for x in (cont or {}).get(arr, []) if json.dumps(identity(target, x), ensure_ascii=False) == ident]
                if any(strip(x) == strip(rec) for x in same):
                    return {**r, "result": "duplicate", "why": ["seed 已有完全相同的紀錄"]}
                if same:
                    tai.append(f"說法衝突：seed 已有同一識別（{ident}）但內容不同的紀錄（不自己選）")
                if ident in seen:
                    tai.append(f"同一批裡有兩筆同一識別（{ident}）")
                if not all_citations(rec):
                    if target == "regimes.json":   # 政權紀錄沒有引文：列給 Tai，不退件（Tai 2026-12-01「列給我」）
                        tai.append("政權紀錄沒有引文")
                    else:
                        return {**r, "result": "rejected", "why": ["沒有任何出處（§5 查無）"]}
                seen.add(ident)
        elif target in TEXT_TARGETS and op == "add":
            j = CC.judge(rec, self.fact_grades, (rec.get("side") or CC.UNIT_SIDE.get(rec.get("unitKey"))) if target in CC.SIDED else None)
            r["level"] = j["level"]
            if not j["bestGrade"]:
                return {**r, "result": "rejected", "why": ["沒有任何可用的出處（§5 查無）"]}
            idf = TEXT_TARGETS[target][1]
            ident = json.dumps(idf(rec), ensure_ascii=False)
            same = [x for x in (cont or {}).get(arr, []) if json.dumps(idf(x), ensure_ascii=False) == ident]
            if any(strip(x) == strip(rec) for x in same):
                return {**r, "result": "duplicate", "why": ["seed 已有完全相同的紀錄"]}
            if same:
                tai.append(f"說法衝突：seed 已有同一識別（{ident}）但內容不同的紀錄（不自己選）")
            if ident in seen:
                tai.append(f"同一批裡有兩筆同一識別（{ident}）")
            if j["bestGrade"] == "C" and not self.has_informal:
                tai.append("這場戰役的第一筆非正式資料（只有 C 級，§6b E1）")
            seen.add(ident)
        elif target in DERIVED_TARGETS and op != "retract":
            if cont is not None and strip_file(cont) == strip_file(rec):
                return {**r, "result": "duplicate", "why": ["seed 現有的檔相同（不計 confidence 等計算欄）"]}
            arr0 = DERIVED_TARGETS[target][0]
            cnt = (f"{arr0} {len(rec.get(arr0) or [])} 筆（seed 現有 {len((cont or {}).get(arr0) or [])} 筆）" if isinstance(rec.get(arr0), list)
                   else f"改了 {'、'.join(k for k in sorted(set(rec) | set(cont or {})) if (rec.get(k) != (cont or {}).get(k))) or '（無）'}")
            tai.append(f"整個檔一筆，一律列給 Tai：{cnt}"
                       + (f"、日期缺口 {len(rec.get('gapsByDate') or [])}" if "gapsByDate" in rec else ""))
        elif MAP_TARGET.match(target) and op != "retract":
            R, R2, out, summary = self._map_build(rec)
            if out is None:
                return {**r, "result": "rejected", "why": [summary]}
            tai.append(f"讀圖（整張圖一律列給 Tai）：{summary}")
        elif target == REG_TARGET:
            old = (cont or {}).get(rec.get("key"))
            if op == "add" and old is not None:
                if {k: v for k, v in old.items() if k != "retracted"} == rec and not old.get("retracted"):
                    return {**r, "result": "duplicate", "why": ["登記簿已有完全相同的一筆"]}
                return {**r, "result": "rejected", "why": [f"代碼 {rec.get('key')} 已登記；要改請交 op＝change"]}
            same = [x["key"] for x in SR.by_url(rec.get("url")) if x["key"] != rec.get("key") and x.get("version") == rec.get("version")] if rec.get("url") else []
            if same:
                tai.append(f"同一網址、同一版本已登記為 {'、'.join(same)}（§2 每份來源只評一次）")
            uv = ("reg", SR.norm_url(rec.get("url")), rec.get("version"))
            if rec.get("url") and op == "add" and uv in seen:
                tai.append("同一批裡有兩筆同一網址、同一版本（§2 每份來源只評一次）")
            seen.add(uv)
            tai.append("來源登記簿：新來源、改等級、改家族一律列給 Tai（§2）")
        elif target not in TEXT_TARGETS and target not in EVENT_TARGETS:
            tai.append(f"{target}：來源、讀圖、階段、示意圖形一律列給 Tai")
        if self.run.get("legacy"):
            # 舊候選檔轉換來的：當時的人工判讀、Tai 裁示、建置程式的改名都不在候選檔裡（2026-11-30 試跑波蘭）。一律列給 Tai。
            tai.append("舊格式轉換：先前的人工判讀與 Tai 裁示不在候選檔裡，不自動合併")
        if tai:
            ap = self.approvals.get(cid)
            if ap and ap[0] == "收":
                return {**r, "result": "merged-by-tai", "why": tai + [f"Tai 決定收（decisions.md {ap[1]}）"], "decision": ap[1], "_cand": cand}
            if ap and ap[0] == "不收":
                return {**r, "result": "rejected-by-tai", "why": tai + [f"Tai 決定不收（decisions.md {ap[1]}）"], "decision": ap[1]}
            return {**r, "result": "to-tai", "why": tai}
        if target in TEXT_TARGETS and CC.judge(rec, self.fact_grades)["bestGrade"] == "C":
            self.has_informal = True
        return {**r, "result": "merged", "why": [f"可信程度 {CC.ZH[r['level']]}"] if r.get("level") else [], "_cand": cand}

    def _map_build(self, rec):
        """讀圖候選（整張圖的讀圖結果）→ seed 的三個檔：digitized/<mk>.readings.json、digitized/<mk>.json（配準）、
        checks/label-reading2/<mk>.json（第二次讀圖）。比對兩次、配準都在這裡重算，不採信產出端的預覽（candidate-format 第 2 節）。
        回傳 (readings, 第二次讀圖或 None, 配準結果或 None, 摘要)。"""
        mk = rec["mapKey"]
        R = json.loads(json.dumps({k: v for k, v in rec.items() if k != "secondReading"}))
        R2 = json.loads(json.dumps(rec["secondReading"])) if rec.get("secondReading") else None
        tot, gaps = collections.Counter(), []
        if R2:
            w = ((rec.get("image") or {}).get("size") or [None])[0]
            if not w:   # 舊格式沒有 image.size：照 compare_readings 的找法量原圖寬度
                img, _ = MI.find(self.D, (R2.get("image") or f"{mk}.jpg"))
                w = MI.size(img)[0] if img else 1200
            tol = w * 0.015
            CR.compare_one(R, R2, tol, mk, tot, gaps, mark=True)
            R["labelCheckMethod"] = f"兩次獨立判讀比對：compare_readings.compare_one（合併工具 {TODAY} 重算）；第二次判讀檔 checks/label-reading2/{mk}.json"
            cmp = (f"兩次比對：一致 {tot['agree']}、文字不同 {tot['labelDiffers']}、第二次附近沒讀到 {tot['notFoundInReading2']}、"
                   f"只有第二次讀到 {tot['reading2Only']}、位置差超過容差 {tot['pxDiffers']}")
        else:
            for f in R.get("features", []):
                f["labelCheck"] = {"status": "待查證", "reading2Label": None, "reason": "尚無第二次判讀"}
            cmp = "只讀一次（單次讀圖，上線標準不算，Q13）"
        if len(R.get("control_points") or {}) < 6:
            return R, R2, None, f"控制點只有 {len(R.get('control_points') or {})} 個，不到 6 個無法配準"
        cfg = load(self.D / "georef.config.json", {}) or {}
        out, line = GEO.compute(json.loads(json.dumps(R)), float(cfg.get("maps", {}).get(mk, {}).get("frameKm", cfg.get("defaultFrameKm", 3.0))),
                                cfg.get("thresholdP95Km"), cfg.get("thresholdRule"))
        return R, R2, json.loads(json.dumps(out)), f"配準 {line}；{cmp}"

    @staticmethod
    def _find(target, cont, arr, ident, match=None):
        """依識別欄位找既有紀錄：回傳 (索引或鍵) 或 None。
        同一識別有好幾筆時（例：同一部隊同一天兩個地點），要靠 match（{欄位: 值}，候選的 replacesMatch）分出唯一一筆；分不出就 None。"""
        if cont is None: return None
        ident = ident if isinstance(ident, list) else [ident]
        if arr is not None:
            ks = [k for k, x in enumerate(cont.get(arr, [])) if identity(target, x) == ident and not x.get("retracted")]
            if len(ks) > 1 and match:
                ks = [k for k in ks if all(_field(cont[arr][k], f) == v for f, v in match.items())]
            return ks[0] if len(ks) == 1 else None
        if target == REG_TARGET:
            return ident[0] if ident[0] in cont else None
        if target in DERIVED_TARGETS:
            return target
        if target == "sources.json":
            key = ident[0]
            return key if key in (cont.get("sources", cont)) else None
        return target   # 讀圖：整張圖

    def _appendable(self, prev, rec):
        """修改只是「既有紀錄＋新引文」時，回傳要追加的引文；否則回 None（照舊整筆取代）。
        同一次合併收了同一筆的好幾個修改，各自追加，後收的不會蓋掉先收的（a7 2026-12-02 提出；Tai「依照建議執行」）。
        條件：引文以外的欄位完全相同；seed 現有引文都在新紀錄裡，不在的只能是這次合併先追加的。"""
        if not isinstance(prev, dict) or not isinstance(rec, dict):
            return None
        if {k: v for k, v in prev.items() if k != "citations"} != {k: v for k, v in rec.items() if k != "citations"}:
            return None
        key = lambda c: json.dumps(c, ensure_ascii=False, sort_keys=True)
        done = self.__dict__.setdefault("_appended", set())
        old, new = {key(c) for c in prev.get("citations") or []}, {key(c) for c in rec.get("citations") or []}
        if not (old - new) <= done:
            return None
        add = [c for c in rec.get("citations") or [] if key(c) not in old]
        done.update(key(c) for c in add)
        return add

    def _apply(self, r):
        """把一筆合併結果寫進記憶體裡的 seed（--apply 時才存檔）。回傳 (改了哪個檔, 原本的內容)。
        修改：換掉同一識別的紀錄，原本的內容記進 merge-log（只新增，等於留下修改前版本）。
        撤掉：不刪，紀錄加 retracted {on, decision, reason}（I5 精神）。"""
        cand = r["_cand"]; target, op, rec = cand["target"], cand["op"], cand["record"]
        cont, arr = self._existing(target)
        stamp = {"on": TODAY, "decision": r.get("decision"), "reason": cand.get("note") or "；".join(r["why"])}
        if MAP_TARGET.match(target):
            mk = Path(target).stem
            prev = None if cont is None else {"digitized": cont, "readings": load(self.D / "digitized" / f"{mk}.readings.json"),
                                              "labelReading2": load(self.D / "checks" / "label-reading2" / f"{mk}.json")}
            if op == "retract":
                readings = load(self.D / "digitized" / f"{mk}.readings.json")
                self.map_writes[target] = {"out": {**(cont or {}), "retracted": stamp},
                                           "readings": {**readings, "retracted": stamp} if readings else None, "reading2": None}
            else:
                R, R2, out, _ = self._map_build(rec)
                self.map_writes[target] = {"out": out, "readings": R, "reading2": R2}
            return target, prev
        if target in DERIVED_TARGETS:
            self.map_writes[target] = {**(cont or {}), "retracted": stamp} if op == "retract" else rec
            return target, cont
        if target == REG_TARGET:
            key = (cand.get("replaces") or [rec.get("key")])[0] if op != "add" else rec["key"]
            prev = cont.get(key)
            new = {**(prev or {}), "retracted": stamp} if op == "retract" else rec
            self.reg_writes.append((new, None if op == "add" else key))
            return target, prev
        if target == "sources.json":
            table = cont.get("sources", cont)
            key = (cand.get("replaces") or [rec.get("sourceKey")])[0] if op != "add" else rec["sourceKey"]
            prev = table.get(key)
            if op == "retract":
                table[key] = {**(prev or {}), "retracted": stamp}
            else:
                table[key] = {k: v for k, v in rec.items() if k != "sourceKey"}
            return target, prev
        lst = cont.setdefault(arr, [])
        if op == "add":
            lst.append(rec); return target, None
        k = self._find(target, cont, arr, cand.get("replaces") or identity(target, rec), cand.get("replacesMatch"))
        prev = lst[k]
        if op == "change":
            add = self._appendable(prev, rec)
            lst[k] = {**prev, "citations": (prev.get("citations") or []) + add} if add is not None else rec
        else:
            lst[k] = {**prev, "retracted": stamp}
        return target, prev

    def run_all(self):
        seen = set()
        for cand in self.env.get("candidates") or []:
            self.results.append(self.decide(cand, seen))
        changed = set()
        for r in self.results:
            if r["result"] in ("merged", "merged-by-tai"):
                t, prev = self._apply(r); changed.add(t)
                if prev is not None: r["previous"] = prev
        nf = self.env.get("notFound") or []
        if self.apply:
            for t in changed:
                if MAP_TARGET.match(t):
                    w, mk = self.map_writes[t], Path(t).stem
                    files = [(self.D / t, w["out"]), (self.D / "digitized" / f"{mk}.readings.json", w["readings"]),
                             (self.D / "checks" / "label-reading2" / f"{mk}.json", w["reading2"])]
                    for fp, obj in files:
                        if obj is None: continue
                        fp.parent.mkdir(parents=True, exist_ok=True)
                        fp.write_text(json.dumps(obj, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
                elif t in DERIVED_TARGETS:
                    dump_like(self.D / t, self.map_writes[t])
                elif t == REG_TARGET:
                    for new, key in self.reg_writes:
                        SR.write_record(new, replace_key=key)
                elif t == "sources.json":
                    dump_like(self.D / t, self.src_doc)
                elif t in self.list_form:
                    dump_like(self.D / t, self.docs[t][EVENT_TARGETS[t][0]])   # 原檔是頂層陣列
                else:
                    dump_like(self.D / t.split("#")[0], self.docs[t])   # 「檔名#欄位」寫回同一個檔
            if nf:
                G = self.D / "gaps.json"; g = load(G, {"gaps": []}); known = {(x.get("target"), x.get("kind"), x.get("note")) for x in g["gaps"]}   # 同一缺口可有幾筆不同說明（2026-12-01）
                for x in nf:
                    item = {"target": x.get("gapId") or x.get("target"), "kind": "not_found", "note": x.get("note") or x.get("why"),
                            "tried": x.get("tried") or x.get("triedSources"), "checkedOn": self.run.get("producedOn") or TODAY, "tool": TOOL, "runId": self.run_id}
                    if (item["target"], item["kind"], item["note"]) not in known:
                        g["gaps"].append(item); known.add((item["target"], item["kind"], item["note"]))
                dump_like(G, g)
            # 候選帶 gapId、而且已寫入（或 seed 已有同一筆）：把那個缺口結案（kind→resolved，原說明留著；2026-12-01 淞滬第 5 段）
            by_cid = {c.get("cid"): c for c in self.env.get("candidates") or []}
            done = {}
            for r in self.results:
                gid = (by_cid.get(r["cid"]) or {}).get("gapId")
                if gid and r["result"] in ("merged", "merged-by-tai", "duplicate"): done.setdefault(gid, []).append(r["cid"])
            if done:
                G = self.D / "gaps.json"; g = load(G, {"gaps": []}); n = 0
                for x in g["gaps"]:
                    if x.get("target") in done and x.get("kind") != "resolved":
                        x["kind"] = "resolved"; x["resolvedOn"] = TODAY
                        x["resolvedBy"] = f"{TOOL} {self.run_id}：{'、'.join(done[x['target']])}"; n += 1
                if n: dump_like(G, g)
            with (self.D / "merge-log.jsonl").open("a", encoding="utf-8") as f:
                for r in self.results:
                    res = "merged" if r["result"] == "merged-by-tai" else r["result"]
                    f.write(json.dumps({"cid": r["cid"], "runId": self.run_id, "target": r["target"], "op": r["op"], "result": res, "why": r["why"],
                                        **({"decision": r["decision"]} if r.get("decision") else {}),
                                        **({"previous": r["previous"]} if "previous" in r else {}), "date": TODAY}, ensure_ascii=False) + "\n")
        return self.report(len(nf))

    def report(self, n_nf):
        c = collections.Counter(r["result"] for r in self.results)
        zh = {"merged": "自動合併", "merged-by-tai": "依 Tai 決定寫入", "to-tai": "列給 Tai", "rejected": "退件", "rejected-by-tai": "Tai 決定不收", "duplicate": "已存在"}
        md = [f"# 合併報告：{self.battle} {self.run_id}", "",
              f"{'已寫入' if self.apply else '預演（未寫入）'}，{TODAY}，`{TOOL}`。候選檔：`{self.cand_path}`（{self.env.get('stage')}，{self.run.get('tool')}）。", "",
              "| 結果 | 筆數 |", "|---|---|"] + [f"| {zh[k]} | {c.get(k, 0)} |" for k in zh] + [f"| 查無（寫進 gaps.json） | {n_nf} |", ""]
        if c.get("to-tai"):
            md += ["列給 Tai 的，決定後在 `decisions.md` 記一行「合併：<編號> 收」或「合併：<編號> 不收」，再跑一次合併工具。", ""]
        for k in ("to-tai", "merged-by-tai", "rejected-by-tai", "rejected", "merged", "duplicate"):
            rs = [r for r in self.results if r["result"] == k]
            if not rs: continue
            md += [f"## {zh[k]}（{len(rs)}）", ""]
            md += [f"- `{r['cid']}` {r['op']} {r['target']} {json.dumps(r['identity'], ensure_ascii=False)}：{'；'.join(r['why'])}" for r in rs] + [""]
        out = (self.D / "checks" / f"merge-{self.run_id}.md") if self.apply else self.cand_path.with_name(self.run_id + ".merge-preview.md")
        out.parent.mkdir(parents=True, exist_ok=True); out.write_text("\n".join(md) + "\n", encoding="utf-8")
        line = "、".join(f"{zh[k]} {c.get(k, 0)}" for k in zh) + f"、查無 {n_nf}"
        print(f"{self.battle} {self.run_id} {'已寫入' if self.apply else '預演'}：{line}。報告：{out}")
        return c


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    Merge(sys.argv[1], apply="--apply" in sys.argv).run_all()
