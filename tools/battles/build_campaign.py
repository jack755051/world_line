"""G3：由 seed 產生 data/campaigns/<battle>.json（Tai 2026-11-30「戰役資料夾持有」；2026-12-01「好」：照建議 (a)(b)）。

用法：python3 -I tools/battles/build_campaign.py <battle> [--match] [--out PATH]
  --match  只印現有 data/campaigns 據點對 r6-site-control.json 的對照（建議的 strongpoints 清單、對不到的），不寫檔。
  預設     寫 data/campaigns/<battle>.json（格式照舊 wl-campaign/0.1-proposal，tools/campaigns/build.py 與前後端不用改）。

來源（全部是 seed）：
  名稱          name.json（nameZh／nameEn）
  起訖          battle.config.json mainPhase（迄日含當天；輸出 end_date 不含當天＝隔天，與 regimes 慣例一致）
  其他欄位      battle.config.json campaign 區塊（交戰方、總數、規模等，2026-12-01 由舊 data/campaigns 照抄）
  階段          phases.json 的主期（part≠leadIn）；end_date 轉成不含當天
  示意箭頭／線  schematic.json（撤掉的不放）；依起日落在哪一段分段
  據點          battle.config.json campaign.strongpoints 列的 r6-site-control.json 紀錄（Tai 選的 (b)：保留人工挑的據點，出處與日期取 seed）
  verified      crosscheck.judge 判「已查證」才是 true（展示頁同一套判定）
引文轉成舊格式 {type, citation, url, quote}：citation＝locator，type 取 sources.json 的 type。
"""
import argparse, datetime, json, re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools" / "battles")); sys.path.insert(0, str(REPO / "tools"))
sys.dont_write_bytecode = True
import crosscheck as CC  # noqa: E402

SIDE_ALIAS = {"china": "allied", "japan": "axis", "poland": "allied"}


def nxt(d):
    return (datetime.date.fromisoformat(d) + datetime.timedelta(days=1)).isoformat()


def live(xs):
    return [x for x in xs or [] if isinstance(x, dict) and not x.get("retracted")]


def oid(o):
    o = o or {}
    return f"{(o.get('type') or '?')[0].upper()}{o.get('id')}" if o.get("id") else None


def osm_url(s):
    m = re.search(r"openstreetmap\.org/(node|way|relation)/(\d+)", json.dumps(s or {}))
    return f"{m.group(1)[0].upper()}{m.group(2)}" if m else None


class Seed:
    def __init__(self, B):
        self.B = B; self.D = REPO / "data/seed/battles" / B
        L = lambda f, d=None: json.loads((self.D / f).read_text(encoding="utf-8")) if (self.D / f).exists() else d
        self.cfg = L("battle.config.json"); self.name = L("name.json", {}); self.src = (L("sources.json", {}) or {})
        self.src = self.src.get("sources", self.src)
        self.phases = sorted([p for p in live(L("phases.json", {"phases": []})["phases"]) if p.get("part") != "leadIn"], key=lambda p: p["seq"])
        self.shapes = live(L("schematic.json", {"shapes": []})["shapes"])
        self.sites = live(L("r6-site-control.json", {"sites": []})["sites"])
        self.coords = (L("osm-places.json", {}) or {}).get("coords", {})
        CC.load_context(self.D)

    def cite(self, c):
        t = (self.src.get(c.get("sourceKey")) or {}).get("type")
        return {k: v for k, v in (("type", t), ("citation", c.get("locator")), ("url", c.get("url")), ("quote", c.get("quote"))) if v}

    def verified(self, rec):
        return CC.judge(rec)["level"] == "verified"

    def phase_of(self, d):
        for p in self.phases:
            if d and p["start"] <= d <= p["end"]:
                return p
        return None

    def lonlat(self, place):
        k = oid((place or {}).get("osm"))
        c = self.coords.get(k) if k else None
        return [round(c["lon"], 4), round(c["lat"], 4)] if c else None

    def site_key(self, r):
        return {"placeAsInSource": r.get("placeAsInSource"), "date": r.get("date")}


def match(S):
    """現有 data/campaigns 據點 → r6 紀錄。對得上的條件（不推測）：同一地點（seedFeature、OSM 編號或 OSM 名稱相同）且
    日期相同、控制方相同；舊檔日期留空的，r6 同地點只有一筆、控制方相同才算。地點也比 r6 的 placeAsInSource 開頭。回傳 (建議清單, 對不到的)。"""
    camp = json.loads((REPO / "data/campaigns" / f"{S.B}.json").read_text(encoding="utf-8"))
    pick, miss = [], []
    for p in camp.get("phases") or []:
        for i, s in enumerate(p.get("strongpoints") or []):
            k = f"{p['phase_key']}-site-{i}"; last = (s.get("control_changes") or [{}])[-1]
            d, ctl = last.get("date"), SIDE_ALIAS.get(last.get("controller_after"), last.get("controller_after"))
            so = osm_url(s.get("coord_source"))
            same = [r for r in S.sites if r.get("seedFeature") == k] or \
                   [r for r in S.sites if (so and oid((r.get("place") or {}).get("osm")) == so) or (r.get("place") or {}).get("nameOsm") == s["name"]
                                    or (r.get("placeAsInSource") or "").startswith(s["name"])]
            hit = [r for r in same if r.get("date") == d and r.get("controllerAfter") == ctl] if d else \
                  ([r for r in same if r.get("controllerAfter") == ctl] if len(same) == 1 else [])
            if len(hit) == 1:
                if S.site_key(hit[0]) not in pick: pick.append(S.site_key(hit[0]))
            else:
                miss.append({"old": k, "name": s["name"], "date": d, "controller": last.get("controller_after"),
                             "r6": [f"{r.get('placeAsInSource')} {r.get('date')} {r.get('controllerAfter')}" for r in same]})
    return pick, miss


def build(S):
    cc = S.cfg.get("campaign") or {}; mp = S.cfg["mainPhase"]
    out = {"schema": "wl-campaign/0.1-proposal",
           "generated": f"由 seed 產生（tools/battles/build_campaign.py，{datetime.date.today().isoformat()}）：不要手改，改 data/seed/battles/{S.B}/ 再重產",
           "schema_note": cc.get("schema_note"), "milestone": cc.get("milestone"), "module": cc.get("module"),
           "campaign_key": S.B, "name_zh": S.name.get("nameZh"), "name_en": S.name.get("nameEn"),
           "start_date": mp["start"], "end_date": nxt(mp["end"]), "end_date_inclusive": mp["end"],
           "battle_scale": cc.get("battle_scale"), "belligerents": cc.get("belligerents")}
    for k in ("date_sources", "totals", "end_date_verified", "end_date_note", "sources_wanted"):
        if k in cc: out[k] = cc[k]
    want = cc.get("strongpoints") or []
    sel = [r for r in S.sites if S.site_key(r) in want]
    phases = []
    for p in S.phases:
        ph = {"phase_key": p["key"], "seq": p["seq"], "name_zh": p.get("nameZh"), "start_date": p["start"], "end_date": nxt(p["end"])}
        for k in ("start", "end"):
            if (p.get("precision") or {}).get(k): ph[f"{k}_date_precision"] = p["precision"][k]
        if p.get("datesNote"): ph["dates_note"] = p["datesNote"]
        ph["date_sources"] = [S.cite(c) for c in p.get("citations") or []]
        ph["dates_verified"] = S.verified(p)
        if p.get("summaryZh"): ph["summary_zh"] = p["summaryZh"]; ph["summary_verified"] = ph["dates_verified"]
        arrows, lines = [], []
        for s in S.shapes:
            if S.phase_of(s.get("from")) is not p: continue
            v = S.verified(s); srcs = [S.cite(c) for c in s.get("citations") or []]
            pts = s.get("path") or []
            if s["kind"] == "arrow" and len(pts) >= 2:
                a = {"unit": s.get("labelZh"), "from": pts[0].get("place"), "to": pts[-1].get("place"),
                     "from_lonlat": pts[0].get("lonlat"), "to_lonlat": pts[-1].get("lonlat"), "verified": v, "sources": srcs}
                if s.get("side"): a["side"] = s["side"]
                if s.get("note"): a["note"] = s["note"]
                arrows.append(a)
            elif s["kind"] in ("line", "front"):
                lines.append({"side": s.get("lineLabel") or s.get("side"), "vertices": [q.get("place") for q in pts],
                              "polyline_lonlat": [q.get("lonlat") for q in pts], "precision": s.get("precision"),
                              "geometry_note": s.get("labelZh"), "verified": v, "sources": srcs})
        sps = []
        for r in sel:
            if S.phase_of(r.get("date")) is not p: continue
            v = S.verified(r)
            ch = {"date": r.get("date"), "controller_after": r.get("controllerAfter"), "verified": v, "sources": [S.cite(c) for c in r.get("citations") or []]}
            if r.get("note"): ch["note"] = r["note"]
            pl = r.get("place") or {}
            sps.append({"name": pl.get("nameOsm") or r.get("placeAsInSource"), "lonlat": S.lonlat(pl),
                        "coord_source": {"type": "gazetteer", "citation": f"OpenStreetMap {oid(pl.get('osm'))}"}, "control_changes": [ch], "verified": v})
        ph["attack_arrows"] = arrows; ph["front_lines"] = lines; ph["strongpoints"] = sps
        phases.append(ph)
    out["phases"] = phases
    return out, [w for w in want if w not in [S.site_key(r) for r in sel]]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("battle"); ap.add_argument("--match", action="store_true"); ap.add_argument("--out")
    a = ap.parse_args(); S = Seed(a.battle)
    if a.match:
        pick, miss = match(S)
        print(json.dumps({"strongpoints": pick, "unmatched": miss}, ensure_ascii=False, indent=1)); return
    out, lost = build(S)
    if lost: raise SystemExit(f"campaign.strongpoints 列的 r6 紀錄找不到：{lost}")
    nolonlat = [sp["name"] for p in out["phases"] for sp in p["strongpoints"] if not sp["lonlat"]]
    if nolonlat: raise SystemExit(f"據點沒有座標（osm-places.json 缺）：{nolonlat}")
    p = Path(a.out or REPO / "data/campaigns" / f"{a.battle}.json")
    p.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{a.battle}：階段 {len(out['phases'])}、箭頭 {sum(len(x['attack_arrows']) for x in out['phases'])}、線 {sum(len(x['front_lines']) for x in out['phases'])}、"
          f"據點 {sum(len(x['strongpoints']) for x in out['phases'])} → {p}")


if __name__ == "__main__":
    main()
