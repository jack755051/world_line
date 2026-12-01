"""讀圖段（第 3 段）：切圖 → 一次 claude -p 讀整張圖 → Python 精修控制點、對名冊、預覽配準 → 交候選檔。
G6（Tai 2026-11-30 選 a；2026-12-01「好」開始做）。DATA-WORKFLOW.md 第 2 節、docs/candidate-format.md 第 5 節。

只寫 staging（預設 ~/wl-battle-staging/<battle>/），不寫 seed。seed 只由合併工具（tools/battles/merge.py）寫。

用法：
  python3 -I tools/battles/map_run/cli.py prep     --battle B --map K --reading 1|2 [--stage DIR] [--tile 500 --overlap 60 --scale 2 --grid 50]
  python3 -I tools/battles/map_run/cli.py read     --battle B --map K --reading 1|2 [--stage DIR] [--model sonnet] [--budget 3] [--dry]
  python3 -I tools/battles/map_run/cli.py assemble --battle B --map K --reading 1|2 [--stage DIR]

prep      找原圖（seed maps/ → 主 checkout → 共用快取，比對 SHA256SUMS），切成重疊圖塊並疊上「原圖像素」格線（mapgrid.swift），
          寫 <stage>/maps/<K>/r<N>/tiles/、tiles.json、prompt.md。不花模型費用。
read      花模型費用。一次 claude -p：不給任何工具（不能讀檔、不能連網），圖塊直接放進訊息；只回 JSON。
          第二次讀圖是另一個 session、另一個資料夾，模型看不到第一次的結果。--dry 只印估計用量。
          用量附加到 <stage>/usage.jsonl。
assemble  不花模型費用。城鎮 → 對 osm-places.json（只查本機，不連 OSM）→ ringfind 精修圓心（cp_refine.refine）→ 控制點；
          標註 → 對名冊（match_units.classify_low）；配準只算預覽（georef.compute，合併工具會重算）。
          寫 r<N>/<K>.readings.json、<K>.preview.json，和候選檔 <stage>/candidates/<日期>-map-NN.json（一整張圖一筆）。
          第二次讀圖的候選：record 是第一次的讀圖結果＋secondReading（第二次的標註），合併工具比對兩次（compare_readings.compare_one）。
osm-places.json 沒有的地名不當控制點，列在候選的 note 和報告；查 OSM 是另外的步驟（osm_lookup.py），這裡不連網。
"""
import argparse, base64, datetime, hashlib, json, math, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve()
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "tools" / "battles")); sys.path.insert(0, str(REPO / "tools"))
sys.dont_write_bytecode = True
import georef as GEO  # noqa: E402
import cp_refine as CPR  # noqa: E402
import match_units as MU  # noqa: E402
import merge as MG  # noqa: E402
from battle_run import paths  # noqa: E402

TOOL = "tools/battles/map_run/cli.py"
TODAY = datetime.date.today().isoformat()
ECHELONS = ["army_group", "front", "army", "corps", "division", "brigade", "regiment", "battalion", "group", "detachment", "hq", "air_command", "naval_command", "other"]
SYSTEM = "你是歷史地圖判讀員。只根據訊息裡的圖像回答，不用任何其他知識補資料，看不清就說看不清。只輸出一個 JSON 物件，不要其他文字。"
PROMPT = """這是一張歷史地圖：{CITATION}（圖上日期 {MAPDATE}）。原圖 {W}×{H} 像素，切成 {N} 個有重疊的圖塊。
每個圖塊疊了格線，格線上的數字是**原圖像素座標**（原點在左上）。請用格線讀出原圖像素座標，不要用圖塊自己的座標。

要讀三樣：
1. 城鎮（控制點用）：圖上有清楚的圓點或城市符號、而且地名看得清楚的。記圖上的地名（照圖上拼法）和**圓點中心**的原圖像素。
   只取圓點位置看得清楚的；看不清的不要列。
2. 部隊標註：記
   - label：標註文字，照抄；看不清的字用「?」
   - px：符號框或標註中心的原圖像素
   - echelon：從這些選一個：{ECHELONS}
   - sideGuess：從這些選一個：{SIDES}；依圖例判斷，不確定填 unknown
   - sideNote：依據（例：圖例「實線框＝German Forces」）
   - note：其他觀察（兵種符號、括號裡的字等），沒有就空字串
3. 線（可省略）：前線或分界線，記 lineKind（front／boundary）、side、label、vertices（原圖像素點，沿線依序）。

另外：
- legend：圖例上的文字，照抄。
- unresolved：看得到東西但讀不清楚的，記 {"label": "看得到的部分", "px": [x, y], "why": "…"}。
- 同一個東西出現在兩個圖塊的重疊處，只列一次。
- 不要推算、不要依史實知識補上圖上沒寫的東西。

只回這個 JSON：
{"legend": "…", "towns": [{"name": "…", "px": [x, y], "tile": "t01"}],
 "labels": [{"label": "…", "px": [x, y], "echelon": "…", "sideGuess": "…", "sideNote": "…", "note": "", "tile": "t01"}],
 "lines": [], "unresolved": []}
"""


def sh(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        raise SystemExit(f"{cmd[0]} 失敗：{(r.stderr or r.stdout)[:300]}")
    return r.stdout


def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def seed_dir(battle):
    D = REPO / "data/seed/battles" / battle
    if not D.is_dir():
        raise SystemExit(f"找不到戰役資料夾：{D}")
    return D


def catalog_entry(D, mk):
    cat = paths.load_json(D / "map-catalog.json", {}) or {}
    for m in cat.get("maps", []):
        if m.get("mapKey") == mk:
            return m
    raise SystemExit(f"map-catalog.json 沒有 {mk}：讀圖前先在圖目錄登記（出處、等級、日期）")


def find_image(D, entry):
    """原圖：seed maps/（gitignore，不進 repo）→ 主 checkout 的同一路徑 → 共用快取（依 SHA256SUMS 的雜湊）。雜湊要相符。"""
    rel = entry.get("file") or f"maps/{entry['mapKey']}.jpg"
    name = Path(rel).name
    sums = {}
    sp = D / "maps" / "SHA256SUMS.txt"
    if sp.exists():
        for line in sp.read_text().splitlines():
            parts = line.split()
            if len(parts) == 2: sums[parts[1]] = parts[0]
    want = sums.get(name)
    cands = [D / rel, Path.home() / "Project/private/world_line/data/seed/battles" / D.name / rel]
    if want:
        import source_fetch as SF
        p = SF.by_sha(want)
        if p: cands.append(p)
    for p in cands:
        if p.is_file() and (not want or sha_file(p) == want):
            return p, sha_file(p)
    raise SystemExit(f"找不到原圖 {name}（或雜湊和 SHA256SUMS 不符）；試過：{', '.join(map(str, cands))}")


def img_size(p):
    out = sh(["sips", "-g", "pixelWidth", "-g", "pixelHeight", str(p)])
    return int(re.search(r"pixelWidth:\s*(\d+)", out).group(1)), int(re.search(r"pixelHeight:\s*(\d+)", out).group(1))


def spans(total, tile, overlap):
    if total <= tile: return [(0, total)]
    out, x = [], 0
    while True:
        w = min(tile, total - x); out.append((x, w))
        if x + w >= total: return out
        x += tile - overlap


def rdir(stage, mk, n):
    return Path(stage) / "maps" / mk / f"r{n}"


def sides_for(D):
    cfg = paths.load_json(D / "battle.config.json", {}) or {}
    sm = (cfg.get("labelMatch") or {}).get("sideMap")
    return list(sm) + ["unknown"] if sm else ["german", "allied", "unknown"]


def cmd_prep(a):
    D = seed_dir(a.battle); e = catalog_entry(D, a.map); img, sha = find_image(D, e)
    W, H = img_size(img); R = rdir(a.stage, a.map, a.reading); T = R / "tiles"; T.mkdir(parents=True, exist_ok=True)
    tiles = []
    for yi, (y, h) in enumerate(spans(H, a.tile, a.overlap)):
        for xi, (x, w) in enumerate(spans(W, a.tile, a.overlap)):
            tid = f"t{len(tiles) + 1:02d}"; out = T / f"{tid}.jpg"
            sh(["swift", str(REPO / "tools/battles/mapgrid.swift"), str(img), str(x), str(y), str(w), str(h), str(int(w * a.scale)), str(a.grid), str(out)])
            tiles.append({"id": tid, "file": f"tiles/{tid}.jpg", "x": x, "y": y, "w": w, "h": h, "scale": a.scale})
    prompt = (PROMPT.replace("{CITATION}", e.get("citation") or a.map).replace("{MAPDATE}", e.get("mapDate") or "未知")
              .replace("{W}", str(W)).replace("{H}", str(H)).replace("{N}", str(len(tiles)))
              .replace("{ECHELONS}", "、".join(ECHELONS)).replace("{SIDES}", "、".join(sides_for(D))))
    (R / "prompt.md").write_text(prompt, encoding="utf-8")
    est = sum(int(t["w"] * a.scale) * int(t["h"] * a.scale) for t in tiles) / 750
    paths.write_json(R / "tiles.json", {"battle": a.battle, "mapKey": a.map, "reading": a.reading, "image": str(img), "sha256": sha, "size": [W, H],
                                        "params": {"tile": a.tile, "overlap": a.overlap, "scale": a.scale, "grid": a.grid}, "tiles": tiles,
                                        "estImageTokens": int(est), "preparedOn": TODAY, "tool": TOOL})
    print(f"{a.map} 第 {a.reading} 次：原圖 {W}×{H}，圖塊 {len(tiles)}，估圖像 token 約 {int(est):,}（另加提示與輸出）。{R}")


def build_message(R, meta):
    content = [{"type": "text", "text": (R / "prompt.md").read_text(encoding="utf-8")}]
    for t in meta["tiles"]:
        content.append({"type": "text", "text": f"圖塊 {t['id']}：原圖 x {t['x']}–{t['x'] + t['w']}、y {t['y']}–{t['y'] + t['h']}"})
        content.append({"type": "image", "source": {"type": "base64", "media_type": "image/jpeg",
                                                     "data": base64.b64encode((R / t["file"]).read_bytes()).decode()}})
    return {"type": "user", "message": {"role": "user", "content": content}}


def cmd_read(a):
    R = rdir(a.stage, a.map, a.reading); meta = paths.load_json(R / "tiles.json")
    if not meta: raise SystemExit(f"沒有 {R / 'tiles.json'}，先跑 prep")
    if (R / "out.json").exists() and not a.force:
        raise SystemExit(f"{R / 'out.json'} 已存在；要重讀加 --force（會另外花費）")
    est = meta["estImageTokens"] + len((R / "prompt.md").read_text(encoding="utf-8")) // 2 + 8000
    print(f"{a.map} 第 {a.reading} 次：圖塊 {len(meta['tiles'])}，估用量約 {est:,} token（圖像 {meta['estImageTokens']:,}；輸出另計），上限 ${a.budget}")
    if a.dry: return
    msg = json.dumps(build_message(R, meta), ensure_ascii=False)
    cmd = ["claude", "-p", "--model", a.model, "--tools", "", "--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}',
           "--disable-slash-commands", "--setting-sources", "", "--system-prompt", SYSTEM,
           "--input-format", "stream-json", "--output-format", "stream-json", "--verbose", "--max-budget-usd", str(a.budget)]
    r = subprocess.run(cmd, input=msg + "\n", capture_output=True, text=True, cwd=str(R))
    res = None
    for line in r.stdout.splitlines():
        try:
            d = json.loads(line)
        except json.JSONDecodeError:
            continue
        if d.get("type") == "result": res = d
    if not res:
        (R / "read.err").write_text(r.stdout[-5000:] + "\n---\n" + r.stderr[-5000:], encoding="utf-8")
        raise SystemExit(f"claude -p 沒有回傳結果（{r.returncode}），輸出存在 {R / 'read.err'}")
    u = res.get("usage") or {}
    tokens = sum(u.get(k) or 0 for k in ("input_tokens", "output_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
    usage = {"at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "tool": TOOL, "battle": a.battle, "mapKey": a.map,
             "reading": a.reading, "model": a.model, "tokens": tokens, "costUsd": res.get("total_cost_usd"), "usage": u}
    with (Path(a.stage) / "usage.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(usage, ensure_ascii=False) + "\n")
    text = res.get("result") or ""
    try:
        i, j = text.find("{"), text.rfind("}"); out = json.loads(text[i:j + 1])
    except Exception as e:
        (R / "out.raw.txt").write_text(text, encoding="utf-8")
        raise SystemExit(f"回覆不是 JSON（{e}），原樣存在 {R / 'out.raw.txt'}；用量 {tokens:,} token")
    out["_run"] = {"model": a.model, "readOn": TODAY, "usage": usage}
    paths.write_json(R / "out.json", out)
    print(f"{a.map} 第 {a.reading} 次：城鎮 {len(out.get('towns') or [])}、標註 {len(out.get('labels') or [])}、未解 {len(out.get('unresolved') or [])}；"
          f"用量 {tokens:,} token（${res.get('total_cost_usd') or 0:.2f}）")


def in_tile(px, t, slack=12):
    return t and t["x"] - slack <= px[0] <= t["x"] + t["w"] + slack and t["y"] - slack <= px[1] <= t["y"] + t["h"] + slack


def clean_labels(out, meta, W):
    """檢查像素在原圖範圍內、在所說的圖塊內；重疊處同一標註讀兩次的合併成一筆（距離 ≤ 圖寬 1.5% 且文字相同）。"""
    tiles = {t["id"]: t for t in meta["tiles"]}; H = meta["size"][1]; tol = W * 0.015
    keep, issues = [], []
    for f in out.get("labels") or []:
        px = f.get("px")
        if not (isinstance(px, list) and len(px) == 2 and all(isinstance(v, (int, float)) for v in px)) or not (0 <= px[0] <= W and 0 <= px[1] <= H):
            issues.append({"label": f.get("label"), "px": px, "why": "像素不在原圖範圍內"}); continue
        if f.get("tile") in tiles and not in_tile(px, tiles[f["tile"]]):
            issues.append({"label": f.get("label"), "px": px, "why": f"像素不在所說的圖塊 {f['tile']} 內（可能讀成圖塊座標）"}); continue
        if any(MU.norm(k["label"]) == MU.norm(f.get("label")) and math.dist(k["px"], px) <= tol for k in keep):
            continue
        keep.append({k: f.get(k) for k in ("label", "px", "echelon", "sideGuess", "sideNote", "note") if f.get(k) not in (None, "")})
    return keep, issues


def assemble_one(a, D, n):
    R = rdir(a.stage, a.map, n); meta = paths.load_json(R / "tiles.json"); out = paths.load_json(R / "out.json")
    if not (meta and out): raise SystemExit(f"第 {n} 次讀圖還沒有結果（{R}）：先跑 prep、read")
    W = meta["size"][0]; e = catalog_entry(D, a.map)
    labels, issues = clean_labels(out, meta, W)
    units, aliases, lm = MU.context(D)
    for f in labels:
        k, st, why = MU.classify_low(f, units, aliases, lm)
        f["unitKey"] = k; f["unitKeyStatus"] = MU.STATUS[st]; f["unitKeyBasis"] = why
    return R, meta, out, e, labels, issues


def name_keys(name):
    """圖上地名的比對鍵：整串、括號前、括號內（例「Tczew (Dirschau)」→ Tczew、Dirschau），去重音、小寫。"""
    parts = [name] + re.split(r"\s*[()]\s*", name or "")
    return {paths.strip_accents(p).lower().strip() for p in parts if p and p.strip()}


def known_towns(D):
    """這場戰役其他圖已定好的控制點（圖上地名 → OSM 編號與經緯度）。這些在 seed 裡，已經過 Tai 的流程，可以沿用。"""
    out = {}
    for p in sorted((D / "digitized").glob("*.readings.json")):
        for n, c in (json.loads(p.read_text()).get("control_points") or {}).items():
            if c.get("lonlat") and c.get("osm"):
                for k in name_keys(n):
                    out.setdefault(k, {"lonlat": c["lonlat"], "osm": c["osm"], "nameOsm": c.get("nameOsm") or n,
                                       "basis": f"沿用 {p.name[:-len('.readings.json')]} 的控制點「{n}」"})
    return out


def town_lookup(D, battle, name, known):
    """先查本戰役其他圖已定的控制點，再查 osm-places.json（不連網）。沒有經緯度的不算。"""
    for k in name_keys(name):
        if k in known:
            h = known[k]; return {**h, "key": f"known:{h['osm']['type']}{h['osm']['id']}"}
    hit = paths.osm_lookup_local(REPO, battle, name)
    if hit:
        ll = hit.get("lonlat")
        if not ll:
            c = ((paths.load_json(D / "osm-places.json", {}) or {}).get("coords") or {}).get(hit["osm"]["type"][0].upper() + str(hit["osm"]["id"]))
            ll = [c["lon"], c["lat"]] if c else None
        if ll:
            return {**hit, "lonlat": ll, "key": f"osm:{hit['nameOsm']}", "basis": f"osm-places.json「{hit['nameOsm']}」"}
    return None


def cmd_assemble(a):
    D = seed_dir(a.battle)
    R, meta, out, e, labels, issues = assemble_one(a, D, 1)
    # 控制點：第一次讀圖的城鎮（第二次讀圖只用來比對標註，控制點沿用第一次）
    osm, points, no_osm = {}, {}, []
    known = known_towns(D)
    for t in out.get("towns") or []:
        hit = town_lookup(D, a.battle, t.get("name"), known)
        px = t.get("px")
        if not hit or not (isinstance(px, list) and len(px) == 2):
            no_osm.append(t.get("name")); continue
        osm[hit["key"]] = [{"lon": hit["lonlat"][0], "lat": hit["lonlat"][1], "type": hit["osm"]["type"], "id": hit["osm"]["id"], "name": hit["nameOsm"]}]
        points[t["name"]] = {"px": px, "osm": hit["key"], "note": hit["basis"]}
    rings_p = R.parent / "rings.json"
    if not rings_p.exists():
        sh(["swift", str(REPO / "tools/battles/ringfind.swift"), meta["image"], str(rings_p)])
    cps, moved, dropped = CPR.refine(points, paths.load_json(rings_p, []), osm, 7.0, False)
    for n, cp in cps.items():   # cp_refine 的註記固定寫「取 OSM Nominatim」，換成實際依據
        cp["note"] = re.sub(r"；lonlat 取 OSM Nominatim「[^」]*」(；)?", "；", cp.get("note") or "").rstrip("；")
    p = meta["params"]
    readings = {"mapKey": a.map, "mapDate": e.get("mapDate"), "source": {k: e.get(k) for k in ("citation", "url", "grade") if e.get(k)},
                "method": f"map_run 第 1 次讀圖（{out['_run']['model']}，{out['_run']['readOn']}）：原圖 {meta['size'][0]}×{meta['size'][1]} 切 {len(meta['tiles'])} 塊"
                          f"（{p['tile']} px、重疊 {p['overlap']}、放大 {p['scale']} 倍、格線 {p['grid']} px，格線標原圖像素）；城鎮圓心由 ringfind 精修；經緯度取 osm-places.json",
                "legend": out.get("legend"), "control_points": cps, "features": labels, "lines": out.get("lines") or [],
                "unresolved": (out.get("unresolved") or []) + [{**x, "origin": "map_run 檢查"} for x in issues],
                "image": {"file": Path(meta["image"]).name, "sha256": meta["sha256"], "size": meta["size"]},
                "reader": {"tool": TOOL, "reading": 1, "model": out["_run"]["model"], "readOn": out["_run"]["readOn"]}}
    if e.get("scaleClass"): readings["scaleClass"] = e["scaleClass"]
    paths.write_json(R / f"{a.map}.readings.json", readings)
    record, n_read = dict(readings), 1
    if a.reading == 2:
        R2, meta2, out2, _, labels2, issues2 = assemble_one(a, D, 2)
        record["secondReading"] = {"mapKey": a.map, "image": Path(meta2["image"]).name, "reader": f"map_run 第 2 次讀圖（{out2['_run']['model']}，{out2['_run']['readOn']}，獨立 session，看不到第一次結果）",
                                   "method": "同第一次的切圖與提示", "scope": "all", "features": labels2, "unresolved": out2.get("unresolved") or [], "checks": issues2}
        n_read = 2
    # 預覽：合併工具會重算，這裡只給報告看
    cfg = paths.load_json(D / "georef.config.json", {}) or {}
    pv, line = (None, "控制點不到 6 個，無法配準") if len(cps) < 6 else GEO.compute(json.loads(json.dumps(readings)), float(cfg.get("maps", {}).get(a.map, {}).get("frameKm", cfg.get("defaultFrameKm", 3.0))), cfg.get("thresholdP95Km"), cfg.get("thresholdRule"))
    if pv: paths.write_json(R / f"{a.map}.preview.json", pv)
    target = f"digitized/{a.map}.json"
    op = "change" if (D / "digitized" / f"{a.map}.readings.json").exists() else "add"
    note = [f"osm-places.json 沒有的地名（不當控制點，要先跑 osm_lookup）：{'、'.join(map(str, no_osm))}"] if no_osm else []
    if issues: note.append(f"像素檢查退掉 {len(issues)} 筆標註（列在 unresolved）")
    if not readings["mapDate"]: note.append("圖目錄沒有 mapDate")
    cand = {"cid": MG.make_cid("battle", a.battle, target, record, op), "target": target, "op": op, "replaces": [a.map] if op == "change" else None,
            "gapId": None, "record": record, "producerCheck": {"status": "preview", "tool": TOOL, "georef": line}, "note": "；".join(note) or None}
    C = Path(a.stage) / "candidates"; C.mkdir(parents=True, exist_ok=True)
    k = 1
    while (C / f"{TODAY}-map-{k:02d}.json").exists(): k += 1
    run_id = f"{TODAY}-map-{k:02d}"
    tok = out["_run"]["usage"]["tokens"] + (out2["_run"]["usage"]["tokens"] if a.reading == 2 else 0)
    env = {"schema": MG.SCHEMA, "domain": "battle", "key": a.battle, "stage": "map",
           "run": {"runId": run_id, "tool": TOOL, "model": out["_run"]["model"], "producedOn": TODAY, "reading": n_read, "usage": {"tokens": tok}},
           "candidates": [cand], "notFound": [], "rejected": []}
    paths.write_json(C / f"{run_id}.json", env)
    m = sum(1 for f in labels if f["unitKeyStatus"] == "matched")
    print(f"{a.map}：城鎮 {len(out.get('towns') or [])} → 控制點 {len(cps)}（沒有 OSM {len(no_osm)}、精修 {len(moved)}）；標註 {len(labels)}，對上名冊 {m}；"
          f"退掉 {len(issues)}；配準預覽：{line}\n候選檔：{C / (run_id + '.json')}（讀 {n_read} 次，op＝{op}）")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["prep", "read", "assemble"])
    ap.add_argument("--battle", required=True); ap.add_argument("--map", required=True)
    ap.add_argument("--reading", type=int, choices=[1, 2], required=True)
    ap.add_argument("--stage"); ap.add_argument("--tile", type=int, default=500); ap.add_argument("--overlap", type=int, default=60)
    ap.add_argument("--scale", type=float, default=2.0); ap.add_argument("--grid", type=int, default=50)
    ap.add_argument("--model", default="sonnet"); ap.add_argument("--budget", type=float, default=3.0)
    ap.add_argument("--dry", action="store_true"); ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    a.stage = a.stage or str(paths.default_stage_root() / a.battle)
    {"prep": cmd_prep, "read": cmd_read, "assemble": cmd_assemble}[a.cmd](a)


if __name__ == "__main__":
    main()
