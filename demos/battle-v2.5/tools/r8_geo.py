"""用主專案主權資料（R8，OpenHistoricalMap 幾何）換掉戰役底圖的陸地分色與國界線。不需要 shapely。
用法（在 demo 根目錄）：python3 -I tools/r8_geo.py <battle-id> [--api http://127.0.0.1:5051] [--slice YYYY-MM-DD]
  --slice：產生 r8_base.slices 裡這一天的切片（classes 取該切片自己的設定），輸出 geo/landc-<日期>.geojson、borders-<日期>.geojson、r8-source-<日期>.json；
           manifest 核對用「首日完整切片＋到這一天為止的 change 切片」累加出的紀錄。展示頁依 theatre.json r8_base.slices 在該日起換底圖。
讀 battles/<id>/theatre.json 的 "r8_base"：
  {"date": "YYYY-MM-DD", "classes": {"axis": [regimeSlug...], "allied": [...], "third": [...]}, "tolerance": 0.004}
做法：
  1. 唯讀 GET <api>/api/v1/sovereignty?date=<date>（開發庫）；只留與 theatre.bbox 相交的紀錄。
  2. 對 data/seed/battles/<slug>/r8-borders.manifest.json 的同日切片核對 recordId：classes 裡列到的政權，紀錄必須是 manifest 記下的那一筆，否則中止。
  3. landc.geojson：第一個 feature 是原本的陸地（k=other，沒有主權紀錄的地方，例如 9/1 的但澤），之後依 classes 疊上各政權的幾何（k=axis／allied／third），
     其餘政權 k=other。伸進海裡的部分由 sea.geojson 遮掉（圖層順序：landc → sea）。
  4. borders.geojson：各政權多邊形的外框（取代 Natural Earth 現代國界）。
  5. geo/r8-source.json：記下日期、API、每筆 recordId、OHM 關係與授權（OHM 幾何 CC0／CC BY，需標示出處）。
幾何只做 Douglas–Peucker 簡化（tolerance 度），不改形狀、不手描。
"""
import json, sys, urllib.request, datetime

bid = sys.argv[1]
API = sys.argv[sys.argv.index('--api') + 1] if '--api' in sys.argv else 'http://127.0.0.1:5051'
slug = bid.replace('-', '_')
TH = json.load(open(f'battles/{bid}/theatre.json'))
CFG = TH['r8_base']; DATE = CFG['date']; TOL = CFG.get('tolerance', 0.004)
SLICE = sys.argv[sys.argv.index('--slice') + 1] if '--slice' in sys.argv else None
SUF = ''
if SLICE:
    sc = next(x for x in CFG.get('slices', []) if x['date'] == SLICE); DATE = SLICE; CFG = dict(CFG, classes=sc['classes']); SUF = '-' + SLICE
W, S, E, N = TH['bbox']
OUT = f'battles/{bid}/geo/'
cls = {s: k for k, ss in CFG['classes'].items() for s in ss}

feats = json.load(urllib.request.urlopen(f'{API}/api/v1/sovereignty?date={DATE}', timeout=120))['data']['featureCollection']['features']
man = json.load(open(f'../../data/seed/battles/{slug}/r8-borders.manifest.json'))
mrec = {}
for s in sorted(man['slices'], key=lambda s: s['date']):
    if s['date'] > DATE: break
    if s.get('kind') == 'full': mrec = {r['regimeSlug']: r['recordId'] for r in s['records']}
    else:
        for r in s.get('removed', []):
            if mrec.get(r['regimeSlug']) == r['recordId']: del mrec[r['regimeSlug']]
        for r in s.get('added', []): mrec[r['regimeSlug']] = r['recordId']
if not mrec: raise SystemExit(f'manifest 沒有 {DATE} 以前的完整切片')

def walk(c, xs, ys):
    if isinstance(c[0], (int, float)): xs.append(c[0]); ys.append(c[1])
    else:
        for k in c: walk(k, xs, ys)
def hits(g):
    xs, ys = [], []; walk(g['coordinates'], xs, ys)
    return not (max(xs) < W or min(xs) > E or max(ys) < S or min(ys) > N)

def dp(pts, tol):   # Douglas–Peucker（迭代版）
    if len(pts) < 4: return pts
    keep = [False] * len(pts); keep[0] = keep[-1] = True; st = [(0, len(pts) - 1)]
    while st:
        a, b = st.pop(); ax, ay = pts[a]; bx, by = pts[b]; dx, dy = bx - ax, by - ay; L = dx * dx + dy * dy
        best, bi = -1, -1
        for i in range(a + 1, b):
            px, py = pts[i]
            if L == 0: d = (px - ax) ** 2 + (py - ay) ** 2
            else:
                t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L)); d = (px - ax - t * dx) ** 2 + (py - ay - t * dy) ** 2
            if d > best: best, bi = d, i
        if best > tol * tol: keep[bi] = True; st += [(a, bi), (bi, b)]
    return [p for p, k in zip(pts, keep) if k]
def rnd(p): return [round(p[0], 4), round(p[1], 4)]
def simp_poly(rings):
    out = []
    for r in rings:
        s = [rnd(p) for p in dp(r, TOL)]
        if len(s) >= 4: out.append(s)
    return out
MIN = CFG.get('min_size_deg', 0.1)   # 外框長寬都小於這個度數的小島不畫（只影響畫面，不影響分類）
def big(pp):
    xs, ys = [], []; walk(pp[0], xs, ys)
    return (max(xs) - min(xs) >= MIN or max(ys) - min(ys) >= MIN) and not (max(xs) < W or min(xs) > E or max(ys) < S or min(ys) > N)
def polys(g): return [pp for pp in ([g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']) if big(pp)]

land = json.load(open(OUT + 'land.geojson'))['features']
landc = [dict(f, properties={'k': 'other'}) for f in land]
borders, used = [], []
for f in feats:
    p = f['properties']; g = f.get('geometry')
    if not g or not hits(g): continue
    s = p['regimeSlug']; k = cls.get(s, 'other')
    if s in cls and mrec.get(s) != p['recordId']:
        raise SystemExit(f'{s}：API 紀錄 {p["recordId"]} 與 manifest {mrec.get(s)} 不同，先重跑 tools/battles/build_r8.py 並重新核對')
    ps = [q for q in (simp_poly(pp) for pp in polys(g)) if q]
    if not ps: continue
    landc.append({'type': 'Feature', 'properties': {'k': k, 'regime': s}, 'geometry': {'type': 'MultiPolygon', 'coordinates': ps}})
    for pp in ps: borders.append({'type': 'Feature', 'properties': {'regime': s}, 'geometry': {'type': 'LineString', 'coordinates': pp[0]}})
    gm = p.get('geometry') or {}
    used.append({'regimeSlug': s, 'class': k, 'recordId': p['recordId'], 'layerStatus': p.get('layerStatus'), 'validPeriod': p.get('validPeriod'),
                 'ohmRelationId': gm.get('ohmRelationId'), 'ohmVersion': gm.get('ohmVersion'), 'locator': gm.get('locator'), 'geometryLicense': gm.get('geometryLicense'),
                 'inManifest': mrec.get(s) == p['recordId']})
miss = sorted(set(cls) - {u['regimeSlug'] for u in used})
dump = lambda n, fs: json.dump({'type': 'FeatureCollection', 'features': fs}, open(OUT + n, 'w'), separators=(',', ':'), ensure_ascii=False)
dump(f'landc{SUF}.geojson', landc); dump(f'borders{SUF}.geojson', borders)
json.dump({'note': '底圖的陸地分色與國界線取自主專案主權資料（R8）這一天的切片，不是戰役期間逐日的國界；幾何為 OpenHistoricalMap（CC0／CC BY，需標示出處），只做 Douglas–Peucker 簡化。',
           'tool': 'tools/r8_geo.py', 'date': DATE, 'api': f'{API}/api/v1/sovereignty（唯讀 GET）', 'fetchedAt': datetime.datetime.now().astimezone().isoformat(timespec='seconds'),
           'tolerance_deg': TOL, 'classesMissing': miss, 'records': sorted(used, key=lambda u: u['regimeSlug'])},
          open(OUT + f'r8-source{SUF}.json', 'w'), ensure_ascii=False, indent=1)
print(f'{bid}: {DATE} 主權紀錄 {len(used)} 筆（分類 {sum(1 for u in used if u["class"] != "other")}）；classes 沒有紀錄：{miss or "無"}；landc {len(landc)}、borders {len(borders)}')
