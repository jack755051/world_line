"""把新來源原文抓到 ~/wl-source-cache/battles/<battle>/raw/（快取鍵與 verify_quotes.py 相同）。

規則：已在任一快取就不再抓；禁用網域不抓；同站間隔 ≥ 1.1 秒；
不用 curl -k、不換瀏覽器 UA、不繞過：HTTP 401/403/429/503、Cloudflare／Anubis／captcha／登入頁 → 記 blocked，不存檔。
不用 Wayback（web.archive.org）。archive.org 書籍掃描全文可以。
本模組不寫 repo。
"""
from __future__ import annotations

import datetime
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from . import paths

_last = {}
BLOCK_MARKERS = [
    ("cloudflare", r"cf-chl|challenge-platform|Just a moment\.\.\.|Attention Required! \| Cloudflare"),
    ("anubis", r"anubis|Making sure you(&#39;|')re not a bot"),
    ("captcha", r"g-recaptcha|hcaptcha|captcha-delivery|px-captcha|Incapsula|_Incapsula_Resource|distil_r_captcha"),
    ("login", r"<form[^>]+(login|signin|sign-in)[^>]*>.*?type=.password"),
]
MAXB = 40 * 1024 * 1024


def canon(url):
    return urllib.parse.quote(url.split("#")[0], safe=":/?#[]@!$&'()*+,;=%~")


def resolve_archive(u):
    m = re.match(r"https?://archive\.org/details/([^/?#]+)", u)
    if not m:
        return u
    host = "archive.org"
    w = 1.1 - (time.time() - _last.get(host, 0))
    if w > 0:
        time.sleep(w)
    try:
        req = urllib.request.Request(f"https://archive.org/metadata/{m.group(1)}/files", headers={"User-Agent": paths.UA})
        files = json.loads(urllib.request.urlopen(req, timeout=60).read())["result"]
    except Exception:
        return u
    finally:
        _last[host] = time.time()
    txt = [f["name"] for f in files if f["name"].endswith("_djvu.txt")]
    return f"https://archive.org/download/{m.group(1)}/" + urllib.parse.quote(txt[0]) if txt else u


def fetch_one(repo, battle, stage, url, skey, st):
    url = canon(url)
    key = paths.ukey(url)
    d = paths.writable_cache(battle, stage)
    tdir = d.parent / "text" if d.name == "raw" else Path(stage) / "cache" / "text"
    # prefer ~/wl-source-cache/battles/<b>/text
    cache_root = Path.home() / "wl-source-cache/battles" / battle
    tdir = cache_root / "text"
    tdir.mkdir(parents=True, exist_ok=True)
    rec = {"sourceKey": skey, "key": key, "checkedOn": datetime.date.today().isoformat()}
    hit = paths.banned(url)
    if hit:
        rec.update(status="banned", why=f"禁用網域 {hit}")
        st[url] = rec
        return rec
    if paths.archive_host(url):   # 清單在 data/source-policy.json（archiveHosts）；source_fetch.get 也會再擋一次
        rec.update(status="banned", why=f"封存網站 {paths.archive_host(url)}：不可代替被擋的頁面（§2a）")
        st[url] = rec
        return rec
    # 2026-11-30：抓取一律經共用的 tools/source_fetch.py（§2a：如實身分、間隔、被擋不繞過、存共用快取附雜湊）
    import sys as _sys
    _sys.path.insert(0, str(Path(repo) / "tools"))
    import source_fetch as SF
    if st.get(url, {}).get("status") == "blocked" and not SF.find(url):
        return st[url]
    r = SF.get(url, who="tools/battles/battle_run/fetch.py")
    if r["status"] not in ("cached", "fetched"):
        rec.update(status=r["status"], why=r.get("why"))
        st[url] = rec
        return rec
    rec.update(status=r["status"], sha256=r.get("sha256"), **({"bytes": r["bytes"]} if r.get("bytes") else {}),
               **({"contentType": r["contentType"]} if r.get("contentType") else {}), **({"redirectedTo": r["redirectedTo"]} if r.get("redirectedTo") else {}))
    text, is_pdf = paths.readable_text(url, repo, battle, stage)
    if text is not None:
        (tdir / f"{key}.txt").write_text(text, encoding="utf-8")
        rec.update(textChars=len(text), pdf=bool(is_pdf))
        if len(text.strip()) < 500:
            rec["warn"] = "可讀文字少於 500 字元（可能是空殼頁、JS 載入或掃描無文字層）"
    st[url] = rec
    return rec


def run(repo, battle, stage, informal=False):
    name = "sources-candidates-informal.json" if informal else "sources-candidates.json"
    sc = paths.load_json(Path(stage) / name, {"sources": []})
    sp = Path.home() / "wl-source-cache/battles" / battle / "fetch-status.json"
    st = paths.load_json(sp, {}) or {}
    rows = []
    for s in sc.get("sources") or []:
        s["urls"] = [canon(resolve_archive(u)) for u in (s.get("urls") or [s.get("url")]) if u]
        for u in s["urls"]:
            r = fetch_one(repo, battle, stage, u, s["sourceKey"], st)
            rows.append(r)
            print(f"{r['status']:8} {s['sourceKey']:32} {u[:90]} {r.get('why','')} {r.get('warn','')}", flush=True)
            paths.write_json(sp, st)
    paths.write_json(sp, st)
    paths.write_json(Path(stage) / name, sc)
    return rows
