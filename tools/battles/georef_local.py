"""全戰區圖的分區對位（Tai 2026-11-26 核可的規則，計算前定好，見 data/seed/battles/poland_1939/PLAN.md）。純 Python。
用法：python3 -I tools/battles/georef_local.py <battle> <mapKey> [<mapKey> ...]
規則（不得事後調整）：
  1. 每個要換算的點，取像素距離最近的 K=8 個控制點，做仿射最小平方（經、緯度各 3 係數）。
  2. 控制點沿用 readings.json 現有的全部點，不排除任何一點。
  3. 誤差：留一法——拿掉一點，用其餘點裡最近的 8 個預測它，量距離；取 95 百分位，門檻 ≤ 15 公里（全戰區圖）。
  4. 只換算落在全部控制點凸包內的標註；凸包外不用。
  5. 精度＝留一 95 百分位＋標註框誤差 5 公里。
  6. 結果不論過不過都照實寫出；不過就不用，不改 K、不換模型。
只寫報告 digitized/<mapKey>.local.json，不改 readings.json 與 georef.py 的輸出。
"""
import json, math, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
K, LIMIT_KM, FRAME_KM = 8, 15.0, 5.0


def solve3(A, b):
    M = [r[:] + [b[i]] for i, r in enumerate(A)]
    for c in range(3):
        p = max(range(c, 3), key=lambda r: abs(M[r][c])); M[c], M[p] = M[p], M[c]
        if abs(M[c][c]) < 1e-12: raise ValueError("共線")
        for r in range(3):
            if r != c:
                f = M[r][c] / M[c][c]; M[r] = [M[r][j] - f * M[c][j] for j in range(4)]
    return [M[i][3] / M[i][i] for i in range(3)]


def affine(pts, px):  # pts: [(x, y, lon, lat)]；回傳 px 的 (lon, lat)
    out = []
    for t in (2, 3):
        A = [[0.0] * 3 for _ in range(3)]; b = [0.0] * 3
        for p in pts:
            v = (1.0, p[0], p[1])
            for i in range(3):
                b[i] += v[i] * p[t]
                for j in range(3): A[i][j] += v[i] * v[j]
        c = solve3(A, b); out.append(c[0] + c[1] * px[0] + c[2] * px[1])
    return out


def nearest(pts, px, k):
    return sorted(pts, key=lambda p: (p[0] - px[0]) ** 2 + (p[1] - px[1]) ** 2)[:k]


def km(a, b):
    R = 6371.0; la1, la2 = math.radians(a[1]), math.radians(b[1]); dl = math.radians(b[0] - a[0])
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin(dl / 2) ** 2
    return 2 * R * math.asin(math.sqrt(h))


def hull(ps):
    ps = sorted(set(ps)); cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in ps:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(ps):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def inside(h, p):
    n = len(h)
    return all((h[(i + 1) % n][0] - h[i][0]) * (p[1] - h[i][1]) - (h[(i + 1) % n][1] - h[i][1]) * (p[0] - h[i][0]) >= 0 for i in range(n))


def pct(v, q):
    s = sorted(v); i = (len(s) - 1) * q; lo = int(math.floor(i)); hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (i - lo)


def run(battle, mk):
    dig = REPO / "data/seed/battles" / battle / "digitized"
    rd = json.loads((dig / f"{mk}.readings.json").read_text())
    cps = rd["control_points"]
    pts = [(v["px"][0], v["px"][1], v["lonlat"][0], v["lonlat"][1], name) for name, v in cps.items()]
    loo = []
    for i, p in enumerate(pts):
        rest = pts[:i] + pts[i + 1:]
        pr = affine(nearest(rest, p[:2], K), p[:2]); loo.append((km(pr, p[2:4]), p[4]))
    errs = [e for e, _ in loo]; p95 = pct(errs, 0.95); med = pct(errs, 0.5)
    h = hull([(p[0], p[1]) for p in pts])
    feats = []
    for f in rd.get("features", []):
        px = tuple(f["px"]); ok = inside(h, px)
        ll = affine(nearest(pts, px, K), px) if ok else None
        feats.append({"label": f.get("label"), "unitKey": f.get("unitKey"), "echelon": f.get("echelon"), "px": list(px),
                      "insideHull": ok, "lonlat": [round(ll[0], 5), round(ll[1], 5)] if ll else None})
    out = {"mapKey": mk, "tool": "tools/battles/georef_local.py", "rule": f"最近 {K} 個控制點仿射；留一 95 百分位 ≤ {LIMIT_KM} km；控制點全用；凸包外不用（Tai 2026-11-26 核可，計算前定好）",
           "control_points": len(pts), "loo_median_km": round(med, 2), "loo_p95_km": round(p95, 2), "loo_max_km": round(max(errs), 2),
           "passes": p95 <= LIMIT_KM, "precision_km": round(p95 + FRAME_KM, 1),
           "worst": [[n, round(e, 1)] for e, n in sorted(loo, reverse=True)[:8]], "features": feats}
    (dig / f"{mk}.local.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{mk}: 控制點 {len(pts)}｜留一中位數 {med:.2f} km｜95 百分位 {p95:.2f} km｜最大 {max(errs):.1f} km｜{'通過' if p95 <= LIMIT_KM else '未過'}（門檻 {LIMIT_KM} km）｜凸包內標註 {sum(f['insideHull'] for f in feats)}/{len(feats)}")


if __name__ == "__main__":
    for mk in sys.argv[2:]:
        run(sys.argv[1], mk)
