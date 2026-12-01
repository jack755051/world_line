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
from events import snippets as S, texts as T  # noqa: E402

HERE = Path(__file__).resolve().parent
SYSTEM = "你是資料抄錄程式。只根據使用者給的片段輸出一個 JSON 物件，不輸出其他文字。"
TODAY = datetime.date.today().isoformat()
MAX_PROMPT = 60000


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
    snips = S.extract(gaps, S.corpus(smap))
    stage.mkdir(parents=True, exist_ok=True)
    (stage / "prep.json").write_text(json.dumps({"gaps": gaps, "snippets": snips}, ensure_ascii=False, indent=1), encoding="utf-8")
    chars = sum(len(s["text"]) for v in snips.values() for s in v)
    empty = [g["id"] for g in gaps if not snips[g["id"]]]
    print(f"缺口 {len(gaps)}；片段 {sum(len(v) for v in snips.values())} 段、{chars} 字；沒有片段的缺口 {len(empty)}：{empty}")


def run(subj, stage, model, dry):
    p = json.loads((stage / "prep.json").read_text(encoding="utf-8"))
    data = [{"gapId": g["id"], "want": g["want"], "current": g["current"],
             "snippets": [{"sid": s["sid"], "sourceKey": s["sourceKey"], "text": s["text"]} for s in p["snippets"][g["id"]]]}
            for g in p["gaps"] if p["snippets"][g["id"]]]
    tpl = (HERE / "prompts" / "extract.md").read_text(encoding="utf-8")
    prompt = tpl.replace("{KEY}", subj.name).replace("{DATA}", json.dumps(data, ensure_ascii=False))
    (stage / "prompt.txt").write_text(prompt, encoding="utf-8")
    print(f"提示詞 {len(prompt)} 字（上限 {MAX_PROMPT}）")
    if dry:
        return
    if len(prompt) > MAX_PROMPT:
        sys.exit("提示詞超過上限：減少缺口或片段（acquire.json 的 events），或分批")
    cmd = ["claude", "-p", "--model", model, "--tools", "", "--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}',
           "--disable-slash-commands", "--setting-sources", "", "--system-prompt", SYSTEM, "--output-format", "json"]
    r = subprocess.run(cmd, input=prompt, capture_output=True, text=True, cwd=str(stage))
    if r.returncode != 0:
        sys.exit(f"claude -p 失敗（{r.returncode}）：{(r.stderr or r.stdout)[:300]}")
    out = json.loads(r.stdout)
    text = out.get("result", "")
    a, b = text.find("{"), text.rfind("}")
    body = json.loads(text[a:b + 1])
    n = 1
    (stage / "out").mkdir(exist_ok=True)
    while (stage / "out" / f"{TODAY}-text-{n:02d}.json").exists():
        n += 1
    run_id = f"{TODAY}-text-{n:02d}"
    (stage / "out" / f"{run_id}.json").write_text(json.dumps(body, ensure_ascii=False, indent=1), encoding="utf-8")
    u = out.get("usage", {})
    tok = sum(u.get(k, 0) or 0 for k in ("input_tokens", "output_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
    with open(stage / "usage.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps({"runId": run_id, "model": model, "tokens": tok, "costUsd": out.get("total_cost_usd"), "usage": u}) + "\n")
    print(f"{run_id}：findings {len(body.get('findings', []))}、names {len(body.get('names', []))}、noFind {len(body.get('noFind', []))}；"
          f"tokens {tok}、US${out.get('total_cost_usd')}")


def _nq(s):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", s)).strip().lower()


def verify(subj, stage):
    sys.path.insert(0, str(T.REPO / "tools" / "battles"))
    from merge import make_cid
    events = {e["key"]: e for e in json.loads((subj / "events.json").read_text(encoding="utf-8"))}
    p = json.loads((stage / "prep.json").read_text(encoding="utf-8"))
    sn = {s["sid"]: s for v in p["snippets"].values() for s in v}
    gaps = {g["id"]: g for g in p["gaps"]}
    run_id = sorted((stage / "out").glob("*-text-*.json"))[-1].stem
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
        if why:
            rejected.append({**f, "why": why}); continue
        ev = events.get(g["event"]) if g.get("event") else None
        have = {_nq(c["quote"]) for c in (ev or {}).get("citations", [])}
        is_known = any(_nq(f["quote"]) in h or h in _nq(f["quote"]) for h in have)
        known += is_known; new += not is_known
        loc = (f"Doc. {s['docId'][1:]}" + (f", p. {s['page']}" if s["page"] else "")) if s["docId"] else None
        ok.append({**f, "sourceKey": s["sourceKey"], "docId": s["docId"], "locator": loc, "rawUrl": s["rawUrl"],
                   "rawSha256": T.raw_sha(s["rawUrl"]), "alreadyCited": is_known})
    # 候選：每個事件一筆 op＝change，record＝既有事件加上新引文（一律列給 Tai）；wanted 沒有事件的另列 notFound 以外的 findings
    cands = []
    for key, ev in events.items():
        add = [x for x in ok if gaps[x["gapId"]].get("event") == key and not x["alreadyCited"]]
        if not add:
            continue
        rec = json.loads(json.dumps(ev))
        for x in add:
            rec["citations"].append({"sourceKey": x["sourceKey"], "docId": x["docId"], "locator": x["locator"] or "（待補頁碼）",
                                     "quote": x["quote"], "note": f"——{x['gapId']}：{x['value']}（{x['precision']}）。{x.get('note') or ''}",
                                     "grade": None, "gradeBasis": None, "rawSha256": x["rawSha256"]})
        cands.append({"cid": make_cid("event", subj.name, "events.json", rec, "change"), "target": "events.json", "op": "change",
                      "replaces": key, "gapId": None, "record": rec, "producerCheck": {"status": "pass", "tool": "tools/events/cli.py verify"},
                      "note": "新引文的 grade 照來源登記抄（合併工具填）；locator 為「（待補頁碼）」的要人工補頁碼（OCR 原文沒有換頁符）"})
    env = {"schema": "wl-candidates/1", "domain": "event", "key": subj.name, "stage": "text",
           "run": {"runId": run_id, "tool": "tools/events/cli.py", "model": None, "producedOn": TODAY, "reading": None, "usage": None},
           "candidates": cands, "notFound": body.get("noFind", []), "rejected": rejected,
           "findings": ok, "names": body.get("names", [])}
    (stage / "candidates").mkdir(exist_ok=True)
    (stage / "candidates" / f"{run_id}.json").write_text(json.dumps(env, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{run_id}：findings 通過 {len(ok)}（已在事件裡 {known}、新的 {new}）、退件 {len(rejected)}、"
          f"noFind {len(body.get('noFind', []))}、names {len(body.get('names', []))}；候選 {len(cands)} 筆（op＝change，列給 Tai）")


def main():
    cmd, subj, stage, model, dry = args()
    {"prep": lambda: prep(subj, stage), "run": lambda: run(subj, stage, model, dry), "verify": lambda: verify(subj, stage)}[cmd]()


if __name__ == "__main__":
    main()
