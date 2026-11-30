# 取資料工具層盤點

日期：2026-11-29。只讀盤點（子任務讀程式碼與 seed 檔，未碰資料庫與網路），主 session 抽查過其中 5 項。**未經 Tai 決定**。
範圍：找來源、抓取與快取、來源登記、引文核對、評等與寫庫。

## 一、規則在工具裡執行得不一樣（要 Tai 決定或確認）

| # | 項目 | 現況 | 規則 |
|---|---|---|---|
| T1 | 轉錄本的等級 | Kennedy（HyperWar 轉錄）：戰役記 **A**（主管 11-13 決定「視同官方戰史」）；人物研究 22 筆記 **B**（「轉錄本 A 記 B」）、1 筆記 A。Ellis 也是轉錄本記 A | §2：原件是 A 的轉錄本一律記 B |
| T2 | 同一來源等級不同 | IPN Suleja：戰役 **B**，人物 **A** ×9、B ×2。重複登記的網址有 198 個，其中 42 個各處等級不同 | §2：等級評的是文件本身，評定後不變 |
| T3 | 被擋的頁面 | 人物流程的 `browser_fetch.py` 會用真的瀏覽器開 curl 被擋（403／Cloudflare）的 A／B 白名單網址（Tai 11-20 核准試行）；戰役流程規定「不繞過」 | `source-rules.md` 沒寫 |
| T4 | 只有 C 級的紀錄 | `crosscheck.py` 記成「待查證」（依憲法 Decision 5 非正式資料） | §5：只有 C／X 記「查無」 |
| T5 | 沒核對過的引文 | `crosscheck.py` 沒有 `quoteCheck` 時預設當成「逐字通過」 | §5：已查證要引文逐字核對通過 |
| T6 | 超過 80 字的引文 | `verify_quotes.py` 只標記、不判失敗；其他工具判失敗 | ≤ 80 字 |
| T7 | 禁用網域檢查 | `b3v3/fetch_source.py` 完全沒檢查；另有 7 處各自寫死的清單 | §2：只維護一份清單、所有程式共用 |
| T8 | 戰役來源寫庫不帶等級 | `write_battle_sql.py` 寫 `sources` 時沒有寫等級、評等依據、家族，評等依據塞在備註 | §6：出處接來源登記並帶等級 |
| T9 | 「只新增」 | `fix_citation_grades.py`、`tools/db/apply_source_grades.py` 等會 `UPDATE sources` | 憲法 I5：不 UPDATE、不 DELETE |

### 決定紀錄

- **T1**（Tai 2026-11-29「那維持a」）：維持 §2，重打的轉錄本記 B；改用原件掃描重新核對引文，通過的回到 A（掃描依 §2「閱讀管道不改變等級」照原書評等）。
  - 影響試算（只在暫存副本跑 `crosscheck.py`，未改 seed）：敦克爾克已查證 226 → 6（Ellis 引文 551 筆）；波蘭 171 → 61（Kennedy 引文 233 筆）。
  - 掃描：Kennedy 的 CMH 官方 PDF 回 403（不繞過）。archive.org 有公開掃描 `PAM20-255`（107 頁）、`PAM20-255-nsia`（National Security Archive 鏡像）。Ellis 有兩份借閱限定掃描（要登入，不用），另有一份公開上傳 `WarInFranceAndFlanderswithMaps`（社群上傳，需確認是原書掃描）。
  - 尚未改 `sources.json` 的等級。
- **T2、T3、T10、T11、W**（Tai 2026-11-29「全部照建議」）：一份來源登記簿、每份來源只評一次；程式不繞過存取防線，被擋的由 Tai 人工取得，瀏覽器補抓停用；逐字核對統一做法、超過 80 字判失敗；原文存共用快取附雜湊，遺失的引文算未核對；來源決定當下寫回 `source-rules.md`。條文草稿見 `docs/source-rules.revision-2026-11-29.md`。先不處理既有資料（Tai 2026-11-29）。

## 二、重複的工具

| 環節 | 數量 | 差異 |
|---|---|---|
| 找來源 | 戰役 `battle_run discover`；人物 `b3v3/prefilter`＋`agent_specs`；將領名冊用 Wikipedia API；疆界、事件沒有工具（手動） | — |
| 抓原文 | 4 支文字抓取＋1 支瀏覽器抓取；疆界幾何的 Overpass 抓取 17 份複本 | 使用者代理（User-Agent）、被擋處理、間隔各不同 |
| HTML 轉文字 | 至少 6 支 | — |
| 快取 | 6 種格式，分在 `~/wl-source-cache/`、`.dev/battle-cache/`、seed `build/extracts/` 等處 | 117 份人物研究檔的原文路徑指向已不存在的 `/tmp/generals-bios/`，那些引文已無法重新核對 |
| 來源登記 | 戰役 `sources.json`、人物 `research.json`（3,825 筆）、`domain-policy.json`（589 網域）、seed 請求檔（162 份，只有 37 份有等級）、資料庫 `sources` | 欄位名各不同；同一網址最多登記 25 次（Kennedy，8 種代碼） |
| 引文核對 | 至少 7 支 | 戰役版會移除所有空白並統一引號與破折號；人物版只壓縮空白、不轉引號。同一句引文可能戰役判通過、人物判失敗 |
| 套用評等 | 2 支同名的 `apply_source_grades.py` | — |

## 三、做得一致的

- 禁用網域的正本是 `data/source-policy.json` 與 `tools/source_policy.py`，戰役的找來源、引文核對和人物的預篩都有引用（但見 T7）。
- 可信程度不存欄位，由資料庫的檢視表即時算（D5）。

## 四、沒查到的

- `gap-830/apply_source_grades.py`、`send_batch.py`、`write_full.py` 的內部。
- 資料庫實際內容（盤點只看 seed 檔）。seed 請求檔每次送出都新增一列來源，資料庫可能有重複來源列，未確認。
