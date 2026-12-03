"""全專案共用的原文抓取與快取（docs/source-rules.md §2a；Tai 2026-11-30「做」）。

所有流程（戰役、人物生平、疆界、事件……）都經這裡抓原文、找原文。
- 抓之前查禁用網域（data/source-policy.json）。
- 身分如實：固定的研究用 User-Agent，不用瀏覽器字串。
- 同一網站兩次請求至少間隔 1.1 秒。
- HTTP 401／403／429／451／503、Cloudflare、Anubis、驗證碼、登入頁：記為 blocked，不存檔、不繞過。
- 封存網站（web.archive.org 等）預設不抓；原站已失效、要用快照時，呼叫端要明說 archive_snapshot=True（§2a）。

快取：~/wl-source-cache/store/
  raw/<sha256>.raw     原文，檔名是內容的 SHA-256；同一網址內容變了，新舊兩份都留
  text/                PDF 抽出的文字（pdftotext），供逐字核對
  index.jsonl          只新增：每次抓取或接入一筆 {url, sha256, fetchedAt, status, http, contentType, why, origin}

舊快取（~/wl-source-cache/battles/*/raw、批次資料夾、repo 的 .dev/battle-cache）不搬、不刪：
  `python3 -I tools/source_fetch.py import-legacy` 用硬連結接進 store（同一顆硬碟不多佔空間），補進 index。

用法（命令列）：
  python3 -I tools/source_fetch.py get <url>            # 已在快取就不重抓
  python3 -I tools/source_fetch.py import-legacy [--dry]
  python3 -I tools/source_fetch.py stats
"""
import datetime, hashlib, json, os, re, shutil, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))
from source_policy import banned, archive_host, POLICY  # noqa: E402
SUPPLEMENT_C_ONLY = tuple(POLICY.get("supplementCOnlyHosts") or ())

STORE = Path(os.environ.get("WL_SOURCE_STORE", Path.home() / "wl-source-cache" / "store"))
UA = "WorldLine-research/0.1 (historical source verification; non-commercial)"
GAP = 1.1
MAXB = 40 * 1024 * 1024
BLOCK_HTTP = (401, 403, 429, 451, 503)
BLOCK_MARKERS = [
    ("cloudflare", r"cf-chl|challenge-platform|Just a moment\.\.\.|Attention Required! \| Cloudflare"),
    ("anubis", r"anubis|Making sure you(&#39;|')re not a bot"),
    ("captcha", r"g-recaptcha|hcaptcha|captcha-delivery|px-captcha|Incapsula|_Incapsula_Resource|distil_r_captcha"),
    ("login", r"<form[^>]+(login|signin|sign-in)[^>]*>.*?type=.password"),
    # 前端框架的登入頁沒有 <form>，只有標題（2026-12-01：repozytorium.amu.edu.pl 回「AMUR Repository :: Login」被當成原文）
    ("login", r"<title>[^<]{0,80}(::|\||-|–)\s*(Login|Log in|Sign in|Logowanie|Anmelden)\s*</title>"),
]
_last = {}
_index = None


def now():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def canon(url):
    return urllib.parse.quote((url or "").split("#")[0], safe=":/?#[]@!$&'()*+,;=%~")


def ukey(url):
    """舊快取的鍵（verify_quotes／battle_run）：sha256(網址去掉 #)[:24]。"""
    return hashlib.sha256((url or "").split("#")[0].encode()).hexdigest()[:24]


def sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def raw_path(sha):
    return STORE / "raw" / f"{sha}.raw"


def index():
    """{網址: [紀錄…]}，依時間先後。"""
    global _index
    if _index is None:
        _index = {}
        p = STORE / "index.jsonl"
        if p.exists():
            for line in p.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    r = json.loads(line)
                    _index.setdefault(r.get("url"), []).append(r)
    return _index


def _append(rec):
    STORE.mkdir(parents=True, exist_ok=True)
    with (STORE / "index.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    index().setdefault(rec.get("url"), []).append(rec)


def _store_bytes(raw):
    sha = hashlib.sha256(raw).hexdigest()
    p = raw_path(sha)
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_suffix(".part"); tmp.write_bytes(raw); tmp.replace(p)
    return sha


def _link_in(src):
    """把舊快取的一個檔接進 store（硬連結，失敗才複製），回傳 sha。"""
    sha = sha_file(src)
    p = raw_path(sha)
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        try:
            os.link(src, p)
        except OSError:
            shutil.copy2(src, p)
    return sha


def legacy_dirs():
    home = Path.home() / "wl-source-cache"
    ds = sorted(home.glob("battles/*/raw")) + [REPO / ".dev/battle-cache"]
    main = Path.home() / "Project/private/world_line/.dev/battle-cache"
    if main.exists(): ds.append(main)
    return [d for d in ds if d.is_dir()]


def latest(url):
    """這個網址最近一次成功取得的紀錄（含檔案仍在）；沒有就 None。"""
    for r in reversed(index().get(canon(url), []) + (index().get(url, []) if canon(url) != url else [])):
        if r.get("status") in ("fetched", "imported", "manual") and r.get("sha256") and raw_path(r["sha256"]).exists():
            return r
    return None


def find(url):
    """不連網：回傳原文路徑（store，或舊快取的同名檔——找到就順手接進 store）。"""
    r = latest(url)
    if r:
        return raw_path(r["sha256"])
    name = ukey(url) + ".raw"
    for d in legacy_dirs():
        p = d / name
        if p.is_file():
            sha = _link_in(p)
            _append({"url": canon(url), "sha256": sha, "fetchedAt": None, "status": "imported", "origin": str(p), "recordedAt": now()})
            return raw_path(sha)
    return None


def by_sha(sha):
    p = raw_path(sha)
    return p if p.exists() else None


def get(url, *, network=True, refresh=False, archive_snapshot=False, who=None, supplement_c=False):
    """取得原文。回傳 {status, url, sha256?, path?, http?, why?}。status：fetched／cached／blocked／banned／error／not_cached。
    supplement_c=True：呼叫端明說是人物生平 C 級補充區（person.supplementC）用；只放行 source-policy.json 的
    supplementCOnlyHosts（Wikipedia、Wikidata），其餘禁用網域照擋（docs/source-rules.md §2「C 級補充區」，Tai 2026-11-18）。"""
    url = canon(url)
    hit = banned(url)
    if hit and supplement_c and hit in SUPPLEMENT_C_ONLY:
        hit = None
    if hit:
        return {"status": "banned", "url": url, "why": f"禁用網域 {hit}"}
    host = urllib.parse.urlparse(url).hostname or ""
    if archive_host(url) and not archive_snapshot:
        return {"status": "banned", "url": url, "why": "封存網站只能用來代替原站已失效的頁面，要明說 archive_snapshot=True（§2a）"}
    if not refresh:
        p = find(url)
        if p:
            return {"status": "cached", "url": url, "sha256": p.stem, "path": p}
    if not network:
        return {"status": "not_cached", "url": url}
    w = GAP - (time.time() - _last.get(host, 0))
    if w > 0: time.sleep(w)
    rec = {"url": url, "fetchedAt": now(), "origin": "fetch", "who": who}
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=60) as r:
            raw = r.read(MAXB + 1); rec["http"] = r.status; rec["contentType"] = r.headers.get("Content-Type", "")
            final = r.geturl()
    except urllib.error.HTTPError as e:
        _last[host] = time.time()
        rec.update(status="blocked" if e.code in BLOCK_HTTP else "error", http=e.code, why=f"HTTP {e.code}（不繞過）" if e.code in BLOCK_HTTP else f"HTTP {e.code}")
        _append(rec); return rec
    except Exception as e:
        _last[host] = time.time()
        rec.update(status="error", why=str(e)[:150]); _append(rec); return rec
    _last[host] = time.time()
    if raw[:5] != b"%PDF-":
        head = raw[:200000].decode("utf-8", "replace")
        for name, pat in BLOCK_MARKERS:
            if re.search(pat, head, re.I | re.S) and len(re.sub(r"<[^>]+>", "", head)) < 20000:
                rec.update(status="blocked", why=f"{name} 頁面（不繞過）"); _append(rec); return rec
    if len(raw) > MAXB:
        rec.update(status="error", why="超過 40MB，未存"); _append(rec); return rec
    if final.split("#")[0] != url:
        rec["redirectedTo"] = final
    rec.update(status="fetched", sha256=_store_bytes(raw), bytes=len(raw))
    _append(rec)
    return {**rec, "path": raw_path(rec["sha256"])}


def texts(path, url):
    """要比對的文字 (texts, is_pdf)：照 tools/battles/verify_quotes.extract_texts（§2b）。"""
    sys.path.insert(0, str(REPO / "tools" / "battles"))
    import verify_quotes as VQ
    return VQ.extract_texts(path, url, txt_dir=STORE / "text")


def known_urls():
    """repo 裡登記過的網址（seed 引文、sources.json、戰役 fetch-status），用來替舊快取的檔找回網址。"""
    urls = set()
    def walk(o):
        if isinstance(o, dict):
            for k in ("url", "altUrl"):
                if isinstance(o.get(k), str): urls.add(o[k])
            for u in o.get("urls") or []:
                if isinstance(u, str): urls.add(u)
            for v in o.values(): walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    for f in (REPO / "data/seed").rglob("*.json"):
        try: walk(json.loads(f.read_text(encoding="utf-8")))
        except Exception: pass
    for f in (Path.home() / "wl-source-cache/battles").glob("*/fetch-status.json"):
        try: urls |= set(json.loads(f.read_text()))
        except Exception: pass
    return urls


def import_legacy(dry=False):
    """舊快取接進 store：不搬、不刪，硬連結＋補 index。回傳統計。"""
    stats = {"files": 0, "linked": 0, "withUrl": 0, "noUrl": 0, "manifest": 0}
    by_key = {ukey(u): canon(u) for u in known_urls()}
    have = {(r.get("url"), r.get("sha256")) for rs in index().values() for r in rs}
    for d in legacy_dirs():
        for p in sorted(d.glob("*.raw")):
            stats["files"] += 1
            url = by_key.get(p.stem)
            stats["withUrl" if url else "noUrl"] += 1
            if dry: continue
            sha = _link_in(p); stats["linked"] += 1
            if (url, sha) not in have:
                _append({"url": url, "sha256": sha, "fetchedAt": None, "status": "imported", "origin": str(p), "recordedAt": now()})
                have.add((url, sha))
    man = Path.home() / "wl-source-cache/manifest.jsonl"
    if man.exists():
        for line in man.read_text(encoding="utf-8").splitlines():
            if not line.strip(): continue
            m = json.loads(line)
            for kind in ("html", "pdf", "raw"):
                src = m.get(kind)
                if src and Path(src).is_file():
                    stats["manifest"] += 1
                    if dry: continue
                    sha = _link_in(Path(src))
                    if (canon(m.get("url")), sha) not in have:
                        _append({"url": canon(m.get("url")), "sha256": sha, "fetchedAt": m.get("fetchedAt"), "status": "imported",
                                 "origin": src, "sourceKey": m.get("sourceKey"), "recordedAt": now()})
                        have.add((canon(m.get("url")), sha))
    return stats


def main():
    if len(sys.argv) < 2: raise SystemExit(__doc__)
    cmd = sys.argv[1]
    if cmd == "get":
        r = get(sys.argv[2]); print(json.dumps({k: str(v) for k, v in r.items()}, ensure_ascii=False))
    elif cmd == "import-legacy":
        print(json.dumps(import_legacy(dry="--dry" in sys.argv), ensure_ascii=False))
    elif cmd == "stats":
        idx = index(); st = {}
        for rs in idx.values():
            for r in rs: st[r.get("status")] = st.get(r.get("status"), 0) + 1
        print(json.dumps({"urls": len(idx), "records": st, "rawFiles": len(list((STORE / "raw").glob("*.raw"))) if (STORE / "raw").exists() else 0}, ensure_ascii=False))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
