"""讀圖核對（第三次判讀）：只看兩次讀圖不一致的地方，裁小塊放大，一次 claude -p 逐處判讀，結果列給 Tai。
Tai 2026-12-01「好」（敦克爾克 ellis-sm-24may 兩次讀圖 14 處不一致）。不寫 seed：第三次的讀法只是參考，採用哪個由 Tai 決定。

用法：
  python3 -I tools/battles/map_run/adjudicate.py prep   --battle B --map K [--stage DIR] [--half 70 --scale 4 --grid 20]
  python3 -I tools/battles/map_run/adjudicate.py read   --battle B --map K [--stage DIR] [--model sonnet] [--budget 1] [--dry]
  python3 -I tools/battles/map_run/adjudicate.py report --battle B --map K [--stage DIR]

prep    讀 seed 的 checks/label-readings.json：status 不是 agree 的列、reading2Only 的列。每處以標註像素為中心裁 (2×half)² 的小塊，
        放大 scale 倍、疊原圖像素格線（mapgrid.swift，和讀圖同一支），寫 <stage>/maps/<K>/adjudicate/。不花模型費用。
read    花模型費用。一次 claude -p，不給任何工具；訊息只放小塊和「這處在哪裡」，**不給前兩次的讀法**（免得模型跟著選）。只回 JSON。
report  第一次、第二次、第三次的讀法並列，寫 <stage>/maps/<K>/adjudicate/report.md，給 Tai 決定。
"""
import argparse, base64, datetime, json, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve()
REPO = HERE.parents[3]
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(REPO / "tools" / "battles")); sys.path.insert(0, str(REPO / "tools"))
sys.dont_write_bytecode = True
import cli as MR  # noqa: E402  讀圖工具本體：seed_dir、catalog_entry、find_image、img_size、sh、SYSTEM、ECHELONS
from battle_run import paths  # noqa: E402

TOOL = "tools/battles/map_run/adjudicate.py"
TODAY = datetime.date.today().isoformat()
PROMPT = """這是一張歷史地圖的幾個局部：{CITATION}（圖上日期 {MAPDATE}）。原圖 {W}×{H} 像素。
每個局部疊了格線，格線上的數字是**原圖像素座標**。每個局部的正中央（標示的像素位置附近）有一個部隊標註或符號。

請逐處判讀正中央那個標註：
- label：照抄標註文字（羅馬數字照抄、不換算）；看不清的字用「?」；完全看不清就填 null
- px：標註中心的原圖像素
- echelon：從這些選一個：{ECHELONS}
- note：判讀依據或疑點（例：「第二個 V 被線條蓋住」），沒有就空字串
- legible：clear／partial／illegible

不要推算、不要依史實知識補上圖上沒寫的東西。中央附近如果有兩個標註，兩個都列，各自一筆、同一個 id。

只回這個 JSON：
{"items": [{"id": "a01", "label": "…", "px": [x, y], "echelon": "…", "note": "", "legible": "clear"}]}
"""


def adir(stage, mk):
    return Path(stage) / "maps" / mk / "adjudicate"


def items_for(D, mk):
    lr = paths.load_json(D / "checks" / "label-readings.json", {}) or {}
    m = (lr.get("maps") or lr).get(mk)
    if not m:
        raise SystemExit(f"checks/label-readings.json 沒有 {mk}：先跑 compare_readings.py")
    out = []
    for r in m.get("rows") or []:
        if r.get("status") != "agree":
            out.append({"r1": r.get("label"), "r2": r.get("reading2Label"), "px": r["px"], "why": r.get("reason")})
    for r in m.get("reading2Only") or []:
        out.append({"r1": None, "r2": r.get("label"), "px": r["px"], "why": r.get("why")})
    for i, x in enumerate(out, 1):
        x["id"] = f"a{i:02d}"
    return out


def cmd_prep(a):
    D = MR.seed_dir(a.battle); e = MR.catalog_entry(D, a.map); img, sha = MR.find_image(D, e); W, H = MR.img_size(img)
    A = adir(a.stage, a.map); (A / "crops").mkdir(parents=True, exist_ok=True)
    items = items_for(D, a.map)
    for it in items:
        x0 = max(0, int(it["px"][0]) - a.half); y0 = max(0, int(it["px"][1]) - a.half)
        w = min(W - x0, 2 * a.half); h = min(H - y0, 2 * a.half)
        f = A / "crops" / f"{it['id']}.jpg"
        MR.sh(["swift", str(REPO / "tools/battles/mapgrid.swift"), str(img), str(x0), str(y0), str(w), str(h), str(int(w * a.scale)), str(a.grid), str(f)])
        it["crop"] = {"file": f"crops/{it['id']}.jpg", "x": x0, "y": y0, "w": w, "h": h, "scale": a.scale}
    prompt = (PROMPT.replace("{CITATION}", e.get("citation") or a.map).replace("{MAPDATE}", e.get("mapDate") or "未知")
              .replace("{W}", str(W)).replace("{H}", str(H)).replace("{ECHELONS}", "、".join(MR.ECHELONS)))
    (A / "prompt.md").write_text(prompt, encoding="utf-8")
    est = sum(int(i["crop"]["w"] * a.scale) * int(i["crop"]["h"] * a.scale) for i in items) / 750
    paths.write_json(A / "items.json", {"battle": a.battle, "mapKey": a.map, "image": str(img), "sha256": sha, "size": [W, H],
                                        "params": {"half": a.half, "scale": a.scale, "grid": a.grid}, "items": items,
                                        "estImageTokens": int(est), "preparedOn": TODAY, "tool": TOOL})
    print(f"{a.map} 核對：{len(items)} 處，小塊 {2 * a.half}px 放大 {a.scale} 倍，估圖像 token 約 {int(est):,}。{A}")


def cmd_read(a):
    A = adir(a.stage, a.map); meta = paths.load_json(A / "items.json")
    if not meta: raise SystemExit(f"沒有 {A / 'items.json'}，先跑 prep")
    if (A / "out.json").exists() and not a.force:
        raise SystemExit(f"{A / 'out.json'} 已存在；要重讀加 --force（會另外花費）")
    est = meta["estImageTokens"] + len((A / "prompt.md").read_text(encoding="utf-8")) // 2 + 5000
    print(f"{a.map} 核對：{len(meta['items'])} 處，估用量約 {est:,} token（圖像 {meta['estImageTokens']:,}；輸出另計），上限 ${a.budget}")
    if a.dry: return
    content = [{"type": "text", "text": (A / "prompt.md").read_text(encoding="utf-8")}]
    for it in meta["items"]:   # 不給前兩次的讀法
        c = it["crop"]
        content.append({"type": "text", "text": f"{it['id']}：中央約在原圖 ({int(it['px'][0])}, {int(it['px'][1])})；局部範圍 x {c['x']}–{c['x'] + c['w']}、y {c['y']}–{c['y'] + c['h']}"})
        content.append({"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": base64.b64encode((A / c["file"]).read_bytes()).decode()}})
    msg = json.dumps({"type": "user", "message": {"role": "user", "content": content}}, ensure_ascii=False)
    cmd = ["claude", "-p", "--model", a.model, "--tools", "", "--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}',
           "--disable-slash-commands", "--setting-sources", "", "--system-prompt", MR.SYSTEM,
           "--input-format", "stream-json", "--output-format", "stream-json", "--verbose", "--max-budget-usd", str(a.budget)]
    r = subprocess.run(cmd, input=msg + "\n", capture_output=True, text=True, cwd=str(A))
    res = None
    for line in r.stdout.splitlines():
        try:
            d = json.loads(line)
        except json.JSONDecodeError:
            continue
        if d.get("type") == "result": res = d
    if not res:
        (A / "read.err").write_text(r.stdout[-5000:] + "\n---\n" + r.stderr[-5000:], encoding="utf-8")
        raise SystemExit(f"claude -p 沒有回傳結果（{r.returncode}），輸出存在 {A / 'read.err'}")
    u = res.get("usage") or {}
    tokens = sum(u.get(k) or 0 for k in ("input_tokens", "output_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
    usage = {"at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "tool": TOOL, "battle": a.battle, "mapKey": a.map,
             "model": a.model, "tokens": tokens, "costUsd": res.get("total_cost_usd"), "usage": u}
    with (Path(a.stage) / "usage.jsonl").open("a", encoding="utf-8") as f:   # 解析成不成功都先記用量
        f.write(json.dumps(usage, ensure_ascii=False) + "\n")
    text = res.get("result") or ""
    try:
        i, j = text.find("{"), text.rfind("}"); out = json.loads(text[i:j + 1])
    except Exception as e:
        (A / "out.raw.txt").write_text(text, encoding="utf-8")
        raise SystemExit(f"回覆不是 JSON（{e}），原樣存在 {A / 'out.raw.txt'}；用量 {tokens:,} token")
    out["_run"] = {"model": a.model, "readOn": TODAY, "usage": usage}
    paths.write_json(A / "out.json", out)
    print(f"{a.map} 核對：回 {len(out.get('items') or [])} 筆；用量 {tokens:,} token（${res.get('total_cost_usd') or 0:.2f}）")
    cmd_report(a)


def cmd_report(a):
    A = adir(a.stage, a.map); meta = paths.load_json(A / "items.json"); out = paths.load_json(A / "out.json", {}) or {}
    by = {}
    for x in out.get("items") or []:
        by.setdefault(x.get("id"), []).append(x)
    md = [f"# 讀圖核對：{a.battle} {a.map}", "", f"{TODAY}，`{TOOL}`。第三次判讀只看小塊、看不到前兩次的讀法；**採用哪個讀法由 Tai 決定**，不寫 seed。", "",
          "| 處 | 原圖像素 | 第一次 | 第二次 | 第三次 | 清楚程度 | 第三次的說明 |", "|---|---|---|---|---|---|---|"]
    for it in meta["items"]:
        r3 = by.get(it["id"]) or [{}]
        for k, x in enumerate(r3):
            md.append(f"| {it['id'] if k == 0 else ''} | {it['px'] if k == 0 else ''} | {it['r1'] or '（沒讀到）' if k == 0 else ''} | {it['r2'] or '（沒讀到）' if k == 0 else ''} | "
                      f"{x.get('label') if x.get('label') is not None else '（看不清）'} | {x.get('legible') or ''} | {(x.get('note') or '').replace('|', '／')} |")
    (A / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"報告：{A / 'report.md'}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for n, f in (("prep", cmd_prep), ("read", cmd_read), ("report", cmd_report)):
        sp = sub.add_parser(n); sp.set_defaults(func=f)
        sp.add_argument("--battle", required=True); sp.add_argument("--map", required=True); sp.add_argument("--stage")
        if n == "prep":
            sp.add_argument("--half", type=int, default=70); sp.add_argument("--scale", type=float, default=4); sp.add_argument("--grid", type=int, default=20)
        if n == "read":
            sp.add_argument("--model", default="sonnet"); sp.add_argument("--budget", type=float, default=1)
            sp.add_argument("--dry", action="store_true"); sp.add_argument("--force", action="store_true")
    a = ap.parse_args()
    a.stage = a.stage or str(paths.default_stage_root() / a.battle)
    a.func(a)


if __name__ == "__main__":
    main()
