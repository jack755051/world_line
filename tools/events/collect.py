#!/usr/bin/env python3
"""事件類：把「一套書」展開成文件清單並抓進共用快取（E5，Tai 2026-12-02「好」）。

一套書＝一個來源（登記一次、評一次），裡面很多份文件：
  ccfd-jks      《總統蔣公大事長編初稿》（秦孝儀總編纂），中正文教基金會網站的公開查詢介面；
                按年查，每頁 30 條（limit＝起始條數）。一條＝一天，docId＝日期（YYYY-MM-DD），頁碼在每條的 page 欄（例「卷1 153-154頁」）。
  marxists-ccp  《中共中央文件選集》（中央檔案館編）第 N 冊，中文馬克思主義文庫的逐篇轉錄；docId＝「冊/篇」（例 07/066）。

用法（repo 根目錄）：
  python3 -I tools/events/collect.py <主體資料夾> <來源代碼>
主體資料夾的 acquire.json 要有 collections：{"<來源代碼>": {"kind": "ccfd-jks", "years": [...]}} 或 {"kind": "marxists-ccp", "volumes": ["03", ...]}。
抓取一律經 tools/source_fetch.py（禁用網域、限速、被擋就記 blocked 不繞過）。
結果寫回 source-map.json 該來源代碼的 docs：{docId: {"url":…, "title":…, "years":[…]}}；同一個網址（例：某年第 2 頁）可對應多個 docId。
"""
import json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from events import texts as T  # noqa: E402

CCFD = "http://www.ccfd.org.tw/ccef001/diary/giveJSON.php?book=jks&startTime={y}@all@all&endTime=noselect@noselect&limit={n}&printTable=?"
MIA = "https://www.marxists.org/chinese/reference-books/ccp-1921-1949/{v}/"


def _get(url, tries=3):
    """逾時這類網路錯誤重試（間隔拉長）；blocked 不重試、不繞過。"""
    import time
    for i in range(tries):
        r = T.F.get(url)
        if r["status"] in ("cached", "fetched"):
            return Path(r["path"]).read_bytes()
        if r["status"] == "blocked":
            break
        time.sleep(5 * (i + 1))
    print(f"  未取得（{r['status']}）：{url} {r.get('why') or ''}", flush=True)
    return None


def ccfd(cfg):
    docs = {}
    for y in cfg["years"]:
        n, total, missed = 1, None, []
        while True:
            url = CCFD.format(y=y, n=n)
            raw = _get(url)
            if raw is None:
                missed.append(url)
                if total is None:
                    break
                n += 30
                if n > total:
                    break
                continue   # 這一頁沒拿到，接著抓下一頁（缺的頁記在 missed）
            rows = T.ccfd_rows(raw)
            total = int(T.ccfd_head(raw).get("sunTime") or 0)
            for row in rows:
                d = T.ccfd_date(row["sunTime"])
                if d:
                    docs[d] = {"url": url, "title": row["sunTime"], "page": row.get("page"), "years": [d[:4]]}
            n += 30
            if not rows or n > total:
                break
        print(f"  {y}：共 {total} 條，累計 {len(docs)} 條" + (f"；缺 {len(missed)} 頁" if missed else ""), flush=True)
    return docs


def marxists(cfg):
    docs = {}
    for v in cfg["volumes"]:
        raw = _get(MIA.format(v=v) + "index.htm")
        if raw is None:
            continue
        toc = T.decode_html(raw)
        links = [(h, re.sub(r"<[^>]+>|\s", "", x)) for h, x in re.findall(r"""href=['"]?(\d{3}[\w-]*\.htm)['"]?[^>]*>(.*?)</a>""", toc, re.S)]
        years = [int(x) for x in re.findall(r"(?<!\d)(19[2-4]\d)(?!\d)", cfg.get("yearsOf", {}).get(v, ""))]
        for h, title in dict.fromkeys(links):
            url = MIA.format(v=v) + h
            if _get(url) is None:
                continue
            docs[f"{v}/{h[:-4]}"] = {"url": url, "title": title,
                                    "years": [str(y) for y in range(years[0], years[-1] + 1)] if years else []}
        print(f"  第 {v} 冊：累計 {len(docs)} 篇", flush=True)
    return docs


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    subj, key = Path(sys.argv[1]).resolve(), sys.argv[2]
    cfg = json.loads((subj / "acquire.json").read_text(encoding="utf-8"))["collections"][key]
    docs = {"ccfd-jks": ccfd, "marxists-ccp": marxists}[cfg["kind"]](cfg)
    sm_p = subj / "source-map.json"
    sm = json.loads(sm_p.read_text(encoding="utf-8"))
    sm.setdefault(key, {})
    sm[key].update({"kind": cfg["kind"], "placeholder": cfg["placeholder"], "docs": docs})
    sm_p.write_text(json.dumps(sm, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{key}：{len(docs)} 份文件寫入 source-map.json")


if __name__ == "__main__":
    main()
