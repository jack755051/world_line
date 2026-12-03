#!/usr/bin/env python3
"""事件類取資料工具（docs/event-acquisition-plan.md；Tai 2026-12-01 E1–E6「好」）。

用法（repo 根目錄）：
  python3 -I tools/events/cli.py prep   <主體資料夾> [--stage ~/wl-staging]   # 規劃缺口＋切片段（不耗模型）
  python3 -I tools/events/cli.py run    <主體資料夾> [--model sonnet] [--dry]  # 一次 claude -p（不給工具）
  python3 -I tools/events/cli.py verify <主體資料夾>                          # §2b 核對，產出 wl-candidates/1 候選檔

主體資料夾要有 events.json、acquire.json（關鍵字與別名）、source-map.json。
產出都在 <stage>/event/<key>/：prep.json、prompt.txt、out/<runId>.json、usage.jsonl、candidates/<runId>.json。
不寫 seed、不寫資料庫、不連網（原文只讀共用快取）。合併交給合併工具（E2）。
"""
import datetime, json, os, re, subprocess, sys, unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from events import pages as P, snippets as S, texts as T  # noqa: E402

HERE = Path(__file__).resolve().parent
SYSTEM = "你是資料抄錄程式。只根據使用者給的片段輸出一個 JSON 物件，不輸出其他文字。"
TODAY = datetime.date.today().isoformat()
MAX_PROMPT = 60000   # 單批硬上限
BATCH = 30000        # 分批目標：2026-12-01 一批 5.8 萬字時模型只答了 11 個缺口中的 1 個


def args():
    a = sys.argv[1:]
    if len(a) < 2 or a[0] not in ("prep", "run", "verify"):
        sys.exit(__doc__)
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d  # noqa: E731
    subj = Path(a[1]).resolve()
    stage = Path(os.path.expanduser(opt("--stage", "~/wl-staging"))) / "event" / subj.name
    return a[0], subj, stage, opt("--model", "sonnet"), "--dry" in a


def prep(subj, stage):
    events, cfg, smap = S.load_subject(subj)
    gaps = S.plan(events, cfg)
    snips = S.extract(gaps, S.corpus(smap, stage / "corpus-cache"))
    stage.mkdir(parents=True, exist_ok=True)
    (stage / "prep.json").write_text(json.dumps({"gaps": gaps, "snippets": snips}, ensure_ascii=False, indent=1), encoding="utf-8")
    chars = sum(len(s["text"]) for v in snips.values() for s in v)
    empty = [g["id"] for g in gaps if not snips[g["id"]]]
    print(f"缺口 {len(gaps)}；片段 {sum(len(v) for v in snips.values())} 段、{chars} 字；沒有片段的缺口 {len(empty)}：{empty}")


def run(subj, stage, model, dry):
    p = json.loads((stage / "prep.json").read_text(encoding="utf-8"))
    data = [{"gapId": g["id"], "want": g["want"], "current": g["current"],
             "snippets": [{"sid": s["sid"], "sourceKey": s["sourceKey"], **({"doc": s["docId"]} if s["docId"] and not s["docId"].startswith("d") else {}),
                           "text": s["text"]} for s in p["snippets"][g["id"]]]}
            for g in p["gaps"] if p["snippets"][g["id"]]]
    tpl = (HERE / "prompts" / "extract.md").read_text(encoding="utf-8")
    mk = lambda part: tpl.replace("{KEY}", subj.name).replace("{DATA}", json.dumps(part, ensure_ascii=False))  # noqa: E731
    batches, cur = [], []
    for d in data:   # 超過上限就分批（一批一次 claude -p），缺口不拆
        if cur and len(mk(cur + [d])) > BATCH:
            batches.append(cur); cur = []
        cur.append(d)
    if cur:
        batches.append(cur)
    prompts = [mk(b) for b in batches]
    if any(len(x) > MAX_PROMPT for x in prompts):
        sys.exit("單一缺口的片段就超過提示詞上限：減少片段（snippets.MAX）")
    (stage / "prompt.txt").write_text("\n\n=====\n\n".join(prompts), encoding="utf-8")
    print(f"提示詞 {len(prompts)} 批：{[len(x) for x in prompts]} 字（每批上限 {MAX_PROMPT}）")
    if dry:
        return
    cmd = ["claude", "-p", "--model", model, "--tools", "", "--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}',
           "--disable-slash-commands", "--setting-sources", "", "--system-prompt", SYSTEM, "--output-format", "json"]
    body, tok, cost, usage, raw = {"findings": [], "names": [], "noFind": []}, 0, 0.0, [], []

    def call(prompt):
        nonlocal tok, cost
        r = subprocess.run(cmd, input=prompt, capture_output=True, text=True, cwd=str(stage))
        if r.returncode != 0:
            sys.exit(f"claude -p 失敗（{r.returncode}）：{(r.stderr or r.stdout)[:300]}")   # 中斷就不留產出（source-rules）
        out = json.loads(r.stdout)
        text = out.get("result", "")
        raw.append(text)
        u = out.get("usage", {})
        usage.append(u)
        tok += sum(u.get(k, 0) or 0 for k in ("input_tokens", "output_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
        cost += out.get("total_cost_usd") or 0
        return _last_json(text)

    retried = 0
    for part_data in batches:
        part = call(mk(part_data))
        answered = {x.get("gapId") for k in ("findings", "noFind") for x in part.get(k, [])}
        miss = [d for d in part_data if d["gapId"] not in answered]
        if miss:   # 模型漏答的缺口重問一次
            retried += len(miss)
            again = call(mk(miss))
            answered |= {x.get("gapId") for k in ("findings", "noFind") for x in again.get(k, [])}
            for k in body:
                body[k] += again.get(k, [])
            miss = [d for d in miss if d["gapId"] not in answered]
        for k in body:
            body[k] += part.get(k, [])
        body["noFind"] += [{"gapId": d["gapId"], "why": "模型兩次都沒有回覆這個缺口（不是查無）", "unanswered": True} for d in miss]
    n = 1
    (stage / "out").mkdir(exist_ok=True)
    while (stage / "out" / f"{TODAY}-text-{n:02d}.json").exists():
        n += 1
    run_id = f"{TODAY}-text-{n:02d}"
    (stage / "out" / f"{run_id}.json").write_text(json.dumps(body, ensure_ascii=False, indent=1), encoding="utf-8")
    (stage / "out" / f"{run_id}.raw.txt").write_text("\n\n=====\n\n".join(raw), encoding="utf-8")
    with open(stage / "usage.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps({"runId": run_id, "model": model, "batches": len(prompts), "retriedGaps": retried, "tokens": tok, "costUsd": round(cost, 4), "usage": usage}) + "\n")
    print(f"{run_id}：findings {len(body['findings'])}、names {len(body['names'])}、noFind {len(body['noFind'])}；"
          f"{len(prompts)} 批、重問缺口 {retried}、沒回覆 {sum(1 for x in body['noFind'] if x.get('unanswered'))}；tokens {tok}、US${cost:.3f}")


def _prev_day(iso):
    return (datetime.date.fromisoformat(iso) - datetime.timedelta(days=1)).isoformat()


def _last_json(text):
    """回覆裡最後一個完整、含 findings 或 noFind 的 JSON 物件（2026-12-01：模型曾在 JSON 後加「Correction:」再給一份）。"""
    dec, i, last = json.JSONDecoder(), 0, {}
    while (i := text.find("{", i)) >= 0:
        try:
            obj, j = dec.raw_decode(text, i)
        except ValueError:
            i += 1
            continue
        if isinstance(obj, dict) and ("findings" in obj or "noFind" in obj):
            last = obj
        i = j
    return last


MONTH_NAMES = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


CN = "〇一二三四五六七八九"


def _cn(n):
    """1–31 → 中文數字（十二、二十一、三十）。"""
    t, o = divmod(n, 10)
    return (("" if t < 2 else CN[t]) + "十" if t else "") + (CN[o] if o else "")


def _value_in_quote(value, quote):
    """引文本身有沒有寫出這個日期（日要有日數、月要有月名或月份、年要有年；中文數字也算）。不退件，只標給 Tai 看。"""
    q = " ".join(quote.split())
    parts = value.split("-")
    if len(parts) >= 2:
        m = int(parts[1])
        if (not re.search(MONTH_NAMES[m - 1][:3], q, re.I) and not re.search(rf"\b0?{m}[/.]", q)
                and not re.search(rf"(?<![\d十]){m}月|(?<![一二三四五六七八九十]){_cn(m)}月", q)):
            return False
    if len(parts) == 3:
        d = int(parts[2])
        if not re.search(rf"(?<!\d)0?{d}(?!\d)", q) and not re.search(rf"(?<![一二三四五六七八九十]){_cn(d)}日", q):
            return False
    if len(parts) == 1 and parts[0] not in q:
        return False
    return True


def _nq(s):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", s)).strip().lower()


def verify(subj, stage):
    sys.path.insert(0, str(T.REPO / "tools" / "battles"))
    from merge import make_cid
    events = {e["key"]: e for e in json.loads((subj / "events.json").read_text(encoding="utf-8"))}
    smap = T.source_map(subj)
    p = json.loads((stage / "prep.json").read_text(encoding="utf-8"))
    sn = {s["sid"]: s for v in p["snippets"].values() for s in v}
    gaps = {g["id"]: g for g in p["gaps"]}
    run_id = sorted((stage / "out").glob("*-text-[0-9][0-9].json"))[-1].stem
    body = json.loads((stage / "out" / f"{run_id}.json").read_text(encoding="utf-8"))
    ok, rejected, known, new = [], [], 0, 0
    for f in body.get("findings", []):
        s, g = sn.get(f.get("snippet")), gaps.get(f.get("gapId"))
        why = None
        if not s or not g:
            why = "片段或缺口編號不存在"
        elif not re.fullmatch(r"\d{4}(-\d{2}){0,2}", f.get("value") or ""):
            why = f"日期格式不對：{f.get('value')}"
        else:
            st, w = T.check(f["quote"], s["rawUrl"], s["docId"])
            why = None if st == "verbatim" else w
            if not why and not s["docId"] and (P.locate(s["rawUrl"], f["quote"]) or {}).get("cross"):
                why = "引文跨頁（§2b 不可跨頁）"
        if why:
            rejected.append({**f, "why": why}); continue
        ev = events.get(g["event"]) if g.get("event") else None
        have = {_nq(c["quote"]) for c in (ev or {}).get("citations", [])}
        is_known = any(_nq(f["quote"]) in h or h in _nq(f["quote"]) for h in have)
        known += is_known; new += not is_known
        loc = T.locator(smap[s["sourceKey"]], s["docId"], s["page"]) if s["docId"] else P.locator(s["rawUrl"], f["quote"])
        if any(o["gapId"] == f["gapId"] and _nq(o["quote"]) == _nq(f["quote"]) and o["value"] == f["value"] for o in ok):
            continue   # 模型重複抄同一句
        viq = _value_in_quote(f["value"], f["quote"])
        dd = s["docId"] if s["docId"] and re.fullmatch(r"\d{4}-\d{2}-\d{2}", s["docId"]) else None
        if not viq and dd and (f["value"] == dd or (f["value"][:7] == dd[:7] and len(f["value"]) == 10
                                                    and _value_in_quote("2000-01-" + f["value"][8:], "一月 " + f["quote"]))):
            viq = "entryDate"   # 大事長編：日期是該條的標題（原書的日期），或同月、引文寫出日數
        ok.append({**f, "valueInQuote": viq, "sourceKey": s["sourceKey"], "docId": s["docId"], "locator": loc, "rawUrl": s["rawUrl"],
                   "rawSha256": T.raw_sha(s["rawUrl"]), "alreadyCited": is_known})
    # 候選：一句新引文一筆 op＝change（Tai 2026-12-02 照 87 建議：混在同一筆裡無法逐句收／不收）。
    # record＝目前 seed 的事件＋這一句。merge.py 的 change 是整筆取代：同一事件同一次合併只能收一筆，其餘下一輪重跑 verify 再列。
    cands = []
    for x in ok:
        key = gaps[x["gapId"]].get("event")
        if not key or x["alreadyCited"]:
            continue
        rec = json.loads(json.dumps(events[key]))
        rec["citations"].append({"sourceKey": x["sourceKey"], "docId": x["docId"], "locator": x["locator"] or "（待補頁碼）",
                                 "quote": x["quote"], "note": f"——{x['gapId']}：{x['value']}（{x['precision']}）。{x.get('note') or ''}"
                                 + ("" if x["valueInQuote"] else "【引文本身沒寫出這個日期，日期取自片段上下文或推得，需 Tai 看】"),
                                 "grade": None, "gradeBasis": None, "rawSha256": x["rawSha256"]})
        occ = events[key]["occurred"]
        n = {"day": 10, "month": 7, "year": 4}.get(events[key]["datePrecision"], 10)   # 照 seed 的精度比
        same = any(d[:n] == x["value"][:n] and len(x["value"]) >= n for d in (occ["start"], _prev_day(occ["end"])))
        cands.append({"cid": make_cid("event", subj.name, "events.json", rec, "change"), "target": "events.json", "op": "change",
                      "replaces": key, "gapId": x["gapId"], "record": rec,
                      "producerCheck": {"status": "pass", "tool": "tools/events/cli.py verify", "valueInQuote": x["valueInQuote"],
                                        "matchesSeedDate": same},
                      "note": (f"只加一句引文：{x['value']}（{x['precision']}）" + ("，在 seed 的精度內和 seed 起或迄一致（不代表講的是同一件事，請看引文）" if same else "，和 seed 起迄都不同（說法衝突或另一件事）")
                               + "。同一事件同一次合併只能收一筆（change 整筆取代）。grade 照來源登記抄（合併工具填）。")})
    env = {"schema": "wl-candidates/1", "domain": "event", "key": subj.name, "stage": "text",
           "run": {"runId": run_id, "tool": "tools/events/cli.py", "model": None, "producedOn": TODAY, "reading": None, "usage": None},
           "candidates": cands, "notFound": body.get("noFind", []), "rejected": rejected,
           "findings": ok, "names": body.get("names", [])}
    (stage / "candidates").mkdir(exist_ok=True)
    out_p = stage / "candidates" / f"{run_id}.json"
    if out_p.exists():   # 已有（可能已合併過）：給新的 runId，合併報告才不會蓋掉前一次（87，2026-12-02）
        n = 1
        while any((stage / d / f"{TODAY}-text-{n:02d}.json").exists() for d in ("out", "candidates")):
            n += 1
        env["run"]["sourceRunId"], env["run"]["runId"] = run_id, f"{TODAY}-text-{n:02d}"
        out_p = stage / "candidates" / f"{env['run']['runId']}.json"
    env["run"]["candidateFile"] = out_p.name
    out_p.write_text(json.dumps(env, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{run_id}：findings 通過 {len(ok)}（已在事件裡 {known}、新的 {new}；引文沒寫出日期 {sum(not x['valueInQuote'] for x in ok)}）、退件 {len(rejected)}、"
          f"noFind {len(body.get('noFind', []))}、names {len(body.get('names', []))}；候選 {len(cands)} 筆（一句一筆 op＝change，列給 Tai）→ {out_p.name}")


def main():
    cmd, subj, stage, model, dry = args()
    {"prep": lambda: prep(subj, stage), "run": lambda: run(subj, stage, model, dry), "verify": lambda: verify(subj, stage)}[cmd]()


if __name__ == "__main__":
    main()
