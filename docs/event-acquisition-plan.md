# 事件類取資料工具：方案

日期：2026-12-01。狀態：**已決定**（Tai 2026-12-01「好」：E1–E6 都照建議）。
起因：國共內戰研究稿是在主 session 讀原文寫成的，token 用量大。要補兩岸大量出處，得先有省 token 的工具（Tai 2026-12-01 選「先做事件類取資料工具」）。
適用：事件、內戰、政權起訖這類「文字主張」。不含讀圖（控制區的地圖仍走地圖工具）。

## 1. 已經有、直接用的（全專案共用，不改）

| 環節 | 工具 | 規則 |
|---|---|---|
| 抓原文、快取、附雜湊、不繞過防線 | `tools/source_fetch.py` | source-rules §2a |
| 來源登記簿 | `data/source-registry.jsonl`、`tools/source_registry.py` | §2 |
| 逐字核對 | `tools/battles/verify_quotes.check_quote`、`extract_texts` | §2b |
| 交付格式 | `wl-candidates/1` | `docs/candidate-format.md` |
| 用量停損 | `tools/battles/battle_run/cli.py tokens` | — |

## 2. 要新做的（放 `tools/events/`，不改戰役、生平的工具）

```
plan      從主體設定與 seed 算缺口：每筆事件 × 欄位（起、迄、日、參與方、兩方稱呼）
          ＋找不到的常見日期（例：1927-04-12、1931-11-07、1937-09-22）
snippets  在快取原文裡用關鍵字切片段（Python，不耗模型）：
          中文繁簡、英文威妥瑪與漢語拼音並列的別名表（Kiangsi／Jiangxi、Juichin／Ruijin、瑞金／瑞金…）、日期寫法
run       一次 claude -p（Sonnet、不給工具），片段直接放提示詞，只回 JSON：事件、欄位值、逐字引文、locator
verify    Python 驗收：§2b 逐字、≤80 字、locator、日期格式；不判可信程度（那是合併工具的事）
→ 產出    候選檔 ~/wl-staging/event/<key>/candidates/<runId>.json
```

- 片段切法照 `battle_run` 的做法（關鍵字前後約 280 字、跳過目錄、標換頁），但另寫一份約 100 行的事件版，不 import `battle_run`：那是戰役工具，由 87 維護、還在改。
- 找新來源（discover）先不做：兩岸出處多半是書名明確的出版品（國史館、黨史研究室、《國民政府公報》、《紅色中華》），由 Tai 或我列書單，用 `source_fetch` 抓；抓不到（付費、登入）的記 blocked，由 Tai 人工取得（§2a）。

## 3. 事件類的 seed 與候選格式（candidate-format 要求各類資料自己定）

主體資料夾 `data/seed/<key>/`（例：`civil-war-china-1927-1937/`）改成以資料檔為正本：

| 檔 | 內容 |
|---|---|
| `events.json` | 事件陣列，每筆＝送 API 的 body＋`key`（placeholder）＋`names`（兩方稱呼，見 E3） |
| `regimes.json` | 本主體新建的政權 |
| `gaps.json` | 查過找不到的缺口（試過哪些來源、卡在哪） |
| `decisions.md` | Tai 的決定，含「合併：<cid> 收／不收」 |
| `merge-log.jsonl` | 合併紀錄（只新增） |

- 候選 `target` 只能是 `events.json`、`regimes.json`、`source-registry`；`record` 和 seed 那一筆同格式。
- 現在寫死在 `build/make_requests.py` 裡的國共內戰事件，轉成 `events.json`（一次性轉換，內容不變）；`make_requests.py` 改成讀 `events.json` 產生 requests。`send_seed.py` 照舊。

## 4. 合併

`tools/battles/merge.py` 目前只收 domain＝battle。兩個做法（E2）：
- (a) 請 87 擴充 `merge.py` 支援 domain＝event：全專案只有一支合併工具，檢查規則只寫一份。**建議。**
- (b) `tools/events/` 自己寫最小合併：快，但會變成第二支合併工具，和 acquisition-inventory「重複的工具」相反。

## 5. 已寫入資料庫的事件怎麼改

事件 API 沒有修改功能（憲法 I5 只新增）。依「史事用詞」或新出處要改摘要時：用既有的 `POST /events/{id}/retraction` 撤回舊筆（附理由），再新增一筆。撤回的不刪、讀取時跳過。需要改的目前有：EV_PURGE_1927（摘要的「清黨」改中性描述並並列兩方稱呼）、EV_ENC_1_3、EV_ENC_5（「圍剿」註明國民黨用語、補中共「反圍剿」）。等兩方稱呼有出處再一起做。

## 6. 驗收

1. 用國共內戰已在快取的 11 份原文，對現有 13 筆事件跑 plan→snippets→run→verify。
2. 比對：找回幾句現有引文、有沒有新的合格句子、token 用量（對照這次主 session 的做法）。
3. 有一筆核對失敗或兩說衝突，就列給 Tai，不自己選。
4. 通過後才開始補兩岸出處（書單見 E5），再來是俄國內戰。

## 7. 決定（Tai 2026-12-01「好」，全部照建議）

| # | 問題 | 決定 |
|---|---|---|
| E1 | 工具放哪裡、要不要共用 `battle_run` | 放 `tools/events/`，片段邏輯另寫一份事件版，不 import `battle_run` |
| E2 | 合併工具 | (a) 請 87 擴充 `merge.py` 支援 domain＝event |
| E3 | 兩方稱呼存哪裡（憲法「史事用詞」第 3 點） | 資料庫事件目前只有 `summary`，沒有別名欄。先存在 seed 的 `names`（每個稱呼附出處、註明哪一方），並寫進 `summary` 的括號；要不要加後端欄位另議 |
| E4 | 國共內戰事件改成 `events.json` 正本 | 改；內容不變，只換存放方式 |
| E5 | 第一批兩岸書單 | 中華民國：《國民政府公報》1927–37、國史館蔣中正檔案、《革命文獻》；中共：《中華蘇維埃共和國憲法大綱》、《紅色中華》、《中共中央文件選集》、《中國共產黨歷史》第一卷。先查哪些在網路上合法公開、能存快取 |
| E6 | 已寫入事件的修正 | 用撤回＋新增，等兩方稱呼有出處再一起做 |

## 8. 第一次驗收（2026-12-01，國共內戰，`~/wl-staging/event/civil-war-china-1927-1937/`）

工具：`tools/events/cli.py`（prep → run → verify）、`tools/events/texts.py`、`tools/events/snippets.py`；主體設定 `acquire.json`。

| 項目 | 結果 |
|---|---|
| 規模 | 缺口 16（13 筆事件＋3 個常見日期）、片段 80 段 3.4 萬字，提示詞 4.3 萬字 |
| 用量 | 一次 `claude -p`（Sonnet、不給工具）：22,397 token、US$0.107、19 秒；prep（Python）約 2 分鐘 |
| 抄錄 | findings 24：§2b 通過 23、退件 1（引文跨行斷字不在原文）；noFind 10 |
| 找回既有引文 | 8 句（李頓、FRUS、LoC、《中國年鑑》各有） |
| 新的合格句子 | 15 句，例：李頓記南昌 8 月 5 日被政府軍擊敗（EV_NANCHANG 迄）、FRUS 1927 Doc. 15 記廣州 12 月 11 日（第二個家族）、FRUS 1936 Doc. 460 記西安 12 月 12 日、FRUS 1937 Doc. 25 記三中全會 2 月 15–22 日（與本稿 2 月 21 日決議日不同事，列給 Tai） |
| 兩方稱呼 | 抓到 1 筆：《中國年鑑》國府用語「Communist-bandits」 |
| 常見日期 | 4/12、11/7、9/22 三個都 noFind（這批來源本來就沒有，要靠兩岸出處） |

已知限制（下一步改）：
1. **OCR 來源沒有頁碼**：archive.org `_djvu.txt` 沒有換頁符，locator 只能寫「（待補頁碼）」。改用同一項目的 `_djvu.xml`（有逐頁物件）切頁，就能自動帶頁碼並做跨頁檢查。
2. **召回有限**：既有 32 句引文只找回 8 句，例如 1934-11-10 攻佔瑞金、12 月 25 日釋放沒進前 5 段片段。改：每個缺口的片段數按字數預算分配、事件專屬關鍵字加權、或分兩批跑。
3. FRUS 全卷切文件的 prep 要 2 分鐘，可以把切好的文件快取起來。

候選檔：`candidates/2026-12-01-text-01.json`，11 筆 `op＝change`（既有事件加新引文），一律列給 Tai；OCR 來源的頁碼補好之前不合併。（已被第二次驗收取代，移到 `discarded/`。）

## 9. 第二次驗收（2026-12-01，Tai「1. 先修」）

改了什麼：

| 限制 | 改法 |
|---|---|
| OCR 沒有頁碼 | `tools/events/pages.py`：讀同一 archive.org 項目的 `_hocr_searchtext.txt.gz`＋`_hocr_pageindex.json.gz`（每張掃描頁的起迄位置）＋`_page_numbers.json`（印的頁碼）；頁碼空白時取頁頭頁尾數字、前後 5 張投票。`_djvu.xml` 有兩份超過 40 MB 快取上限，沒用。逐字核對仍用 `_djvu.txt`；跨頁的引文退件（§2b） |
| 召回低 | 關鍵字連同別名算一個概念、少見關鍵字權重高；原文斷行處也命中；OCR 斷行連字號先接回；有「月 日」寫法加分；FRUS 搜事件年份與次一年的卷；每缺口 10 段、同一來源 ≤4、FRUS 同一件 1 段 |
| prep 慢 | FRUS 切好的文件快取在 `<stage>/corpus-cache/`：85 秒 → 10 秒 |
| 新發現：一批太大模型偷懶 | 5.8 萬字一批時模型只答 11 個缺口中的 1 個 → 分批目標 3 萬字；漏答的缺口重問一次，仍沒答記 `unanswered`（不當查無） |
| 新發現：模型在 JSON 後加「Correction:」 | 取回覆中最後一個完整 JSON；提示詞要求要更正就整份重寫 |
| 新發現：日期不在引文裡 | verify 加 `valueInQuote`：引文本身沒寫出該日期的標給 Tai（不退件） |

頁碼檢驗：既有 17 筆 OCR 引文，工具算出的頁碼 16 筆和人工抄的相同；不同的 1 筆是人工抄錯（README 待拍板 14）。

| 項目 | 第一次 | 第二次 |
|---|---|---|
| 既有引文在片段裡 | — | 24／32（不調關鍵字設定，維持公平） |
| 找回既有引文 | 8 | 11 |
| 新的合格句子 | 15 | 19（3 筆標「引文沒寫出日期」） |
| 退件 | 1 | 1（84 字超過 80 字） |
| OCR「待補頁碼」 | 全部 | 0 |
| 兩方稱呼 | 1 | 2（*China Year Book 1935*「bogus Communist government」、*Chinese Year Book 1937*「so-called “Chinese Soviet Republic”」） |
| 用量 | 22,397 token／US$0.107／1 批 | 47,698 token／US$0.222／4 批 |

候選檔：`candidates/2026-12-01-text-02.json`，12 筆 `op＝change`，頁碼齊全，可交合併工具（全部列給 Tai）。三個常見日期仍 noFind：這批 11 份都是第三方或國府方出處，要靠 E5 的兩岸出處。
