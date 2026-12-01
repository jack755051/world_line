"""戰役原圖的查找（共用）：map_run、compare_readings、merge 都用這裡，不各自找。

原圖不進 repo（.gitignore 擋 data/seed/battles/*/maps/*.jpg），worktree 裡常常沒有。依序找：
  1. seed 的 maps/
  2. 主 checkout（~/Project/private/world_line）的同一路徑
  3. 讀圖檔記的原路徑、舊的圖檔下載處 .dev/battle-maps/<battle>/（repo 與主 checkout）
  4. 共用快取（~/wl-source-cache/store/，依 maps/SHA256SUMS.txt 的雜湊）
有 SHA256SUMS 記錄的，雜湊要相符才算。
2026-12-01（G10 驗證時發現：compare_readings 在 worktree 找不到原圖，容差退成 18 px，大圖的位置差被誤判）。
"""
import hashlib, re, subprocess, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
MAIN = Path.home() / "Project/private/world_line"


def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def sums(D):
    out = {}
    sp = Path(D) / "maps" / "SHA256SUMS.txt"
    if sp.exists():
        for line in sp.read_text().splitlines():
            parts = line.split()
            if len(parts) == 2: out[parts[1]] = parts[0]
    return out


def find(D, rel):
    """rel：maps/<檔名> 或只給檔名。回傳 (路徑, sha256) 或 (None, 試過的路徑)。"""
    D = Path(D); orig = str(rel); S = sums(D)
    name = orig[len("maps/"):] if orig.startswith("maps/") else orig   # maps/ 底下的相對路徑（可有子資料夾，例 usma/WWIIEurope10.jpg）
    if name not in S:   # 讀圖檔記的可能是別的路徑（例 .dev/battle-maps/<battle>/usma/X.jpg）：找 SHA256SUMS 裡結尾相同的唯一一筆
        base = Path(name).name; hit = [k for k in S if k == base or k.endswith("/" + base)]
        if len(hit) == 1: name = hit[0]
    rel = f"maps/{name}"
    want = S.get(name)
    cands = [D / rel, MAIN / "data/seed/battles" / D.name / rel, REPO / orig, MAIN / orig,
             REPO / ".dev/battle-maps" / D.name / name, MAIN / ".dev/battle-maps" / D.name / name]   # 舊的圖檔下載處（不進版控）
    if want:
        sys.path.insert(0, str(REPO / "tools"))
        import source_fetch as SF
        p = SF.by_sha(want)
        if p: cands.append(p)
    for p in cands:
        if p.is_file():
            h = sha_file(p)
            if not want or h == want:
                return p, h
    return None, cands


def size(p):
    out = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", str(p)], capture_output=True, text=True).stdout
    return int(re.search(r"pixelWidth:\s*(\d+)", out).group(1)), int(re.search(r"pixelHeight:\s*(\d+)", out).group(1))
