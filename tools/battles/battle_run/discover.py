"""找新來源：一次 `claude -p`，只給 WebSearch（取代開完整子 agent 的 discovery.md 做法）。

2026-11-24 實測舊做法：子 agent 一次 17–23 輪、81 萬–137 萬 token（九成是每輪重讀約 3.3 萬的
Claude Code 系統提示與工具說明）。這裡改成：
- 精簡上下文直接放進提示詞，不讀檔、不給 WebFetch（下載與是否被擋由 fetch.py 確認）；
- 要求一輪同時送出全部搜尋，並以 --max-budget-usd 設硬上限；
- 模型只輸出 JSON，由 Python 依 data/source-policy.json 再過濾禁用網域、Wikipedia／Wikidata、Wayback、
  不收的等級，再合併寫入 staging。

--informal：找「非正式資料」用的 C 級來源（憲法 Decision 5「非正式資料」，2026-11-23 Tai 拍板），
寫 sources-candidates-informal.json，和 A／B 候選分開。X 級一律不收。
"""
from __future__ import annotations

import datetime
import json
import re
import subprocess
from pathlib import Path

from . import context as ctxmod, paths
from .run import parse_json

SYSTEM = ("你是史料來源搜尋程式。只用 WebSearch 找候選網址，最後只輸出一個 JSON 物件，不輸出其他文字。"
          "不要猜測或編造網址；只列搜尋結果裡實際出現的網址。")
# 禁用網域一律由 paths.banned（data/source-policy.json）判定，這裡不另列一份（T7，2026-11-30）。
# 這裡只放「不是禁用、但找來源時不收」的：封存網站只能代替原站已失效的頁面（source-rules §2a），
# 找新來源時不收；wikiwand.com 是 Wikipedia 的鏡像（§2 X 級），待併入 source-policy.json 的 bannedHosts。
# 封存網站（archiveHosts）與禁用網域（含 wikiwand.com，2026-12-01）都在 data/source-policy.json，這裡不另寫清單

GRADE_RULE = {
    False: ("只列 A 或 B：A＝當事機關原始作戰檔案或國家機構編的官方戰史；B＝具名學者／學術機構研究、"
            "第三方當時的官方紀錄、當事人為官方撰寫的戰後紀錄；第三方逐字轉錄或譯本而原件是 A → 記 B。C 以下不要列。"),
    True: ("只列 C：合法、具名（有作者或負責機構），但不到 A／B 的文本，例如具名作者的通俗戰史、團史、"
           "部隊史、具名研究者的專題網頁或期刊文章。不要列 A／B（那些走另一條流程）。"
           "X 級不收：匿名、論壇、部落格無具名作者、兵棋網站、問答網站、AI 生成內容、禁用網域。"),
}


def template_path():
    here = Path(__file__).resolve()
    for p in (here.parents[3] / ".claude/skills/battle-run/prompts/discover-inline.md",
              Path.home() / "wl-battle-skill/.claude/skills/battle-run/prompts/discover-inline.md"):
        if p.is_file():
            return p
    raise SystemExit("找不到 discover-inline.md")


def out_name(informal):
    return "sources-candidates-informal.json" if informal else "sources-candidates.json"


def compact_context(repo, battle, stage, informal, max_gaps):
    full = ctxmod.build(repo, battle, stage, gap_list=paths.load_json(Path(stage) / "gap-list.json"))
    other = paths.load_json(Path(stage) / out_name(not informal), {}) or {}
    mine = paths.load_json(Path(stage) / out_name(informal), {}) or {}
    return {
        "battle": battle,
        "mainPhase": full.get("mainPhase"),
        "leadIn": full.get("leadIn"),
        "gapCounts": full.get("gapCounts"),
        "gapsByType": {t: v[:max_gaps] for t, v in (full.get("gapsByType") or {}).items() if v},
        "haveSources": [{"title": s.get("title"), "url": s.get("url")} for s in full.get("existingSources") or []],
        "alreadyCandidates": [{"title": s.get("title"), "urls": s.get("urls")}
                              for s in (mine.get("sources") or []) + (other.get("sources") or [])],
        "doNotList": sorted({r.get("url") for r in (mine.get("rejected") or []) if r.get("url")}
                            | {r["url"] for r in full.get("fetchBlocked") or []}),
        "bannedHosts": full.get("bannedHosts"),
    }


def build_prompt(ctx, informal, searches, today, focus=""):
    t = template_path().read_text(encoding="utf-8")
    for k, v in {"{BATTLE}": ctx["battle"], "{GRADE_RULE}": GRADE_RULE[informal],
                 "{FOCUS}": focus or "不限，依缺口挑最有希望的",
                 "{GRADES}": "C" if informal else "A|B", "{SEARCHES}": str(searches),
                 "{TODAY}": today,
                 "{CONTEXT}": json.dumps(ctx, ensure_ascii=False, separators=(",", ":"))}.items():
        t = t.replace(k, v)
    return t


def call(prompt, model, cwd, budget):
    cmd = ["claude", "-p", "--model", model, "--tools", "WebSearch", "--allowedTools", "WebSearch",
           "--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}', "--disable-slash-commands",
           "--setting-sources", "", "--system-prompt", SYSTEM, "--output-format", "json",
           "--max-budget-usd", str(budget)]
    r = subprocess.run(cmd, input=prompt, capture_output=True, text=True, cwd=str(cwd))
    if r.returncode != 0 and not r.stdout.strip().startswith("{"):
        raise SystemExit(f"claude -p 失敗（{r.returncode}）：{(r.stderr or r.stdout)[:300]}")
    return json.loads(r.stdout)


_PLACEHOLDER = re.compile(r"待|確認|不明|未知|unknown|n/?a|anonymous|匿名|\?", re.I)
_REPOST = re.compile(r"scribd|calam[eé]o|issuu|academia\.edu|slideshare|轉載|repost", re.I)


def named(s):
    """有具名作者，或有不是轉載平台的負責機構。模型填「待確認」之類的佔位字不算。"""
    authors = [a for a in s.get("authors") or [] if a and not _PLACEHOLDER.search(a)]
    pub = s.get("publisher") or ""
    return bool(authors) or bool(pub and not _PLACEHOLDER.search(pub) and not _REPOST.search(pub))


def screen(out, informal, known_urls):
    """程式再過濾一次，不只靠模型自律。回傳 (留下的來源, 新的 rejected)。"""
    allowed = {"C"} if informal else {"A", "B"}
    keep, rej = [], []
    for s in out.get("sources") or []:
        urls, why = [], []
        for u in s.get("urls") or ([s["url"]] if s.get("url") else []):
            host = u.split("/")[2].lower() if u.count("/") >= 2 else ""
            hit = paths.banned(u)
            if hit:
                why.append(f"{u} 禁用網域 {hit}")
            elif paths.archive_host(u):
                why.append(f"{u} 不收（封存網站，source-rules §2a）")
            elif u in known_urls:
                why.append(f"{u} 已在既有來源或候選")
            else:
                urls.append(u)
        g = str(s.get("grade") or "").upper()
        if g not in allowed:
            rej.append({"what": s.get("title"), "url": (s.get("urls") or [""])[0], "why": f"等級 {g or '未填'} 不在本次範圍（程式過濾）"})
        elif not urls:
            rej.append({"what": s.get("title"), "url": (s.get("urls") or [""])[0], "why": "；".join(why) + "（程式過濾）"})
        elif not named(s):
            rej.append({"what": s.get("title"), "url": urls[0], "why": "沒有具名作者或負責機構（X 級，程式過濾）"})
        else:
            s["urls"] = urls[:8]
            s.pop("url", None)
            if informal:
                s["informal"] = True
            keep.append(s)
    return keep, rej


def run(repo, battle, stage, *, informal=False, model="sonnet", searches=8, budget=1.0, max_gaps=25, dry=False,
        focus="", tag=""):
    stage = Path(stage)
    if not (stage / "gap-list.json").is_file():
        raise SystemExit(f"沒有 {stage / 'gap-list.json'}，先跑 plan")
    today = datetime.date.today().isoformat()
    ctx = compact_context(repo, battle, stage, informal, max_gaps)
    prompt = build_prompt(ctx, informal, searches, today, focus)
    name = ("discover-informal" if informal else "discover") + (f"-{tag}" if tag else "")
    (stage / "prompts").mkdir(parents=True, exist_ok=True)
    (stage / "prompts" / f"{name}.md").write_text(prompt, encoding="utf-8")
    if dry:
        return {"name": name, "promptChars": len(prompt), "dry": True}
    res = call(prompt, model, stage, budget)
    try:
        out = parse_json(res.get("result") or "")
    except (ValueError, json.JSONDecodeError) as e:
        (stage / "out-raw").mkdir(exist_ok=True)
        (stage / "out-raw" / f"{name}.txt").write_text(res.get("result") or json.dumps(res, ensure_ascii=False), encoding="utf-8")
        u = res.get("usage") or {}   # 解析失敗也記用量（2026-12-01：discover-pl-opmaps 失敗時用量漏記）
        bad = {"name": name, "model": model, "promptChars": len(prompt), "input": u.get("input_tokens", 0),
               "cacheCreate": u.get("cache_creation_input_tokens", 0), "cacheRead": u.get("cache_read_input_tokens", 0),
               "output": u.get("output_tokens", 0), "costUsd": res.get("total_cost_usd"), "parseError": str(e)}
        bad["tokens"] = bad["input"] + bad["cacheCreate"] + bad["cacheRead"] + bad["output"]
        with (stage / "usage.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps(bad, ensure_ascii=False) + "\n")
        raise SystemExit(f"{name}：回覆不是 JSON（{e}，subtype={res.get('subtype')}），原樣存在 out-raw/{name}.txt")
    known = {s.get("url") for s in ctx["haveSources"]} | {u for s in ctx["alreadyCandidates"] for u in s.get("urls") or []}
    keep, rej = screen(out, informal, known)
    p = stage / out_name(informal)
    cur = paths.load_json(p, {}) or {}
    cur.update(battle=battle, searchedOn=today, informal=informal)
    cur["sources"] = (cur.get("sources") or []) + keep
    cur["rejected"] = (cur.get("rejected") or []) + (out.get("rejected") or []) + rej
    paths.write_json(p, cur)
    u = res.get("usage") or {}
    usage = {"name": name, "model": model, "promptChars": len(prompt),
             "input": u.get("input_tokens", 0), "cacheCreate": u.get("cache_creation_input_tokens", 0),
             "cacheRead": u.get("cache_read_input_tokens", 0), "output": u.get("output_tokens", 0),
             "turns": res.get("num_turns"), "costUsd": res.get("total_cost_usd"), "subtype": res.get("subtype"),
             "sources": len(keep), "rejected": len(rej) + len(out.get("rejected") or [])}
    usage["tokens"] = usage["input"] + usage["cacheCreate"] + usage["cacheRead"] + usage["output"]
    with (stage / "usage.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(usage, ensure_ascii=False) + "\n")
    usage["out"] = str(p)
    return usage
