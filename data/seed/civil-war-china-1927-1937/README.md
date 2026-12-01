# 國共內戰 1927–1937 研究稿（政權、事件；控制區只列方法與缺口）

> **狀態：研究稿，未寫庫。** 2026-11-26／27 依 `BRIEF.md` 開工（範圍、呈現方式見憲法 §6「陣營」內戰一句、修訂紀錄 2026-11-26）。
> `send_seed.py` dry-run 無錯誤：新來源 11＋事件 12（`civil_war` 1、`political` 5、`battle` 3、`campaign` 2、`operation` 1）。
> **已寫入開發庫 5442**（2026-12-01，Tai 指示代為 `--send`，送前送後通知 87）：來源 11、政權 1、事件 13、參與方 17、引文 32；id 在 `sent-ids.json`。`v_record_confidence` 以整筆事件算：verified 7、needs_check 6（欄位層級見事件表，待拍板 8）。
> **待拍板 1–13 已決定**（Tai 2026-12-01「依照建議」，見末節）：中華蘇維埃共和國政權與成立事件放行，`requests/held/` 已空；dry-run 與 `--check-api`：來源 11＋政權 1＋事件 13，無錯誤。可由 Tai 執行 `--send`。
> 寫庫只寫開發庫 5442，由 Tai 執行 `--send`；送前送後通知 `world-line-battle-demo-87`。
> **2026-12-01 對齊取資料層規則**（source-rules §2a、§2b）：原文重抓進共用快取、改用共用逐字核對、一句 82 字引文縮短；登記簿與寫庫路線見待拍板 10–13。

## 用法（在本資料夾）

```
python3 -I build/make_requests.py .                  # 產生 requests/；原文讀共用快取，用共用 §2b 核對每段引文（不連網）
python3 -I send_seed.py                              # dry-run：本機檢查
python3 -I send_seed.py --check-api                  # 另以 GET 檢查既有政權、來源；並確認 5051 已是接受 civil_war 的新版
python3 -I send_seed.py --send                       # 只由 Tai 執行
```

`--check-api` 比對 5051 行程啟動時間與 `bin/Debug/net10.0/WorldLine.Api.dll` 建置時間；5051 比 dll 舊就報錯、`--send` 拒絕送出（BRIEF 開工必做 2）。前置 id 在 `prior-ids.json`（國民政府 `republic-of-china-nationalist`、既有 FRUS 1937 vol. III），寫入後的 id 記在 `sent-ids.json`。

## 先查的既有資料（BRIEF「規則重點」）

- 開發庫（2026-11-26 唯讀查詢）：**沒有任何中共方政權**；國民政府（`republic-of-china-nationalist`）1926–1938 只有北伐入北京（1928-06-08）、滿洲國成立（1932-03-01）、盧溝橋事變（1937-07-07）三個事件，沒有任何國共之間的事件。
- `data/seed/ohm-b3-asia-oceania-1908-1937`、`data/seed/battles/shanghai_1937`：沒有蘇區、圍剿、長征的資料。
- 既有來源可重用：FRUS 1937 vol. III（`01a191c9-07b7-…`，us_federal_pd，B，us-frus）。

## 來源（新 11 筆＋既有 1 筆）

| placeholder | 來源 | 等級 | 家族 | 立場 | 授權 |
|---|---|---|---|---|---|
| SRC_FRUS_1927V2 … 1936V4（7 卷）＋既有 1937V3 | 美國國務院 FRUS，在華使領館電報與報告 | B | us-frus | 第三方 | us_federal_pd |
| SRC_LYTTON_1932 | 國際聯盟調查團報告書（李頓報告書，C.663.M.320.1932.VII）Chapter I 共產主義一節 | B | lon-lytton-1932 | 第三方（部分依國府提供資料） | pd_expired（比照 LNTS） |
| SRC_LOC_CHINA_1988 | 美國國會圖書館聯邦研究處 *China: A Country Study*（1988） | B | us-loc-frd | 第三方 | us_federal_pd（待拍板 6） |
| SRC_CYB_1935 | *The China Year Book 1935* 「The Kuomintang」章 | B（待拍板 5） | china-year-book-woodhead | 國府方面 | pd_expired（待拍板 6） |
| SRC_CHYB_1937 | *The Chinese Year Book 1937*（南京國際事務研究會依官方資料編） | B（待拍板 5） | cn-council-intl-affairs | 國府方面 | pd_expired（待拍板 6） |

**原文存檔（§2a，2026-12-01）**：全部在共用快取 `~/wl-source-cache/store/`（`tools/source_fetch.py`），`make_requests.py` 從那裡讀全文核對。11-26 下載的原檔放在暫存區已遺失，這次重抓。

| 抓取網址 | SHA-256（前 16 碼） |
|---|---|
| `raw.githubusercontent.com/HistoryAtState/frus/master/volumes/frus1927v02.xml` | b62e416ea491abd9 |
| 同上 `frus1928v02.xml`／`frus1930v02.xml`／`frus1933v03.xml` | 322ddc06db9a1ae6／35775abf5d8508e1／368bbe09ae30be58 |
| 同上 `frus1934v03.xml`／`frus1935v03.xml`／`frus1936v04.xml`／`frus1937v03.xml` | d4b5c098be2fbf33／95f0b8a2c4859d4b／71e520e632cc6d9b／3d086d5b46b1347e |
| `archive.org/download/service-gdc-gdcwdl-wd-l_-11-60-1-wdl_11601-wdl_11601/…_djvu.txt`（李頓） | 8a2da493a493bff6 |
| `archive.org/download/china-year-book-1935/The China Year Book 1935_djvu.txt` | ec10020351a66e05 |
| `archive.org/download/chinese-year-book-1937/chinese-year-book-1937_djvu.txt` | 26888f89d0dd41c6 |
| `archive.org/download/chinacountrystud00word/chinacountrystud00word_djvu.txt`（LoC） | b84757c009d0c9f1 |

- LoC *Country Study*：原本讀的 `tile.loc.gov` PDF 有 67 MB，超過共用工具 40 MB 上限，沒存。改存 archive.org 上同一份掃描（LoC 提供、識別碼相同 `chinacountrystud00word`）的 OCR 文字層，頁碼不變；登記時記成同一份掃描的另一個網址（待拍板 12）。
- archive.org 的 OCR 文字沒有換頁符，這 4 份的引文無法做「不可跨頁」檢查；FRUS 用 TEI 的 `<pb/>` 檢查跨頁。
- `build/extracts/` 保留給人看，不再拿來核對。
**沒有中共方自己的出處**：本稿每筆事件都靠第三方（FRUS、李頓、LoC）或國府方面出處，沒有一筆只靠國府方面出處去斷定中共方的事實。

## 事件

可信程度依 source-rules：一筆 A 或兩個獨立家族的 B＝已查證；其餘待查證。欄位分開判定（「起」「迄」「日」各自寫）。

| placeholder | 類型 | 期間（半開） | 精度 | 摘要 | 出處 | 可信程度 |
|---|---|---|---|---|---|---|
| EV_CW（父事件） | civil_war | [1927-04-01, 1937-10-01) | 月 | 國共內戰 1927–1937 | 李頓 p. 21、FRUS 1927 Doc. 7、FRUS 1937 Doc. 609、LoC p. 37 | 起月已查證（李頓＋FRUS）；迄月待查證（只有 FRUS；LoC 只到年） |
| EV_PURGE_1927 | political | [1927-04-01, 1927-05-01) | 月 | 國民黨在上海、廣州等地清黨 | FRUS 1927 Doc. 7（廣州 4/15）、Doc. 327（4/17 電報：上海、廣州已搜查）、李頓 p. 21 | 月已查證；**4 月 12 日（上海）查無合格出處** |
| EV_WUHAN_SPLIT_1927 | political | 1927-07-15 | 日 | 武漢國民黨中執會議決逐出共產黨人 | 李頓 p. 21 | 待查證（單一家族） |
| EV_NANCHANG_1927 | battle | [1927-07-30, 1927-08-02) | 日 | 南昌起事 | 李頓 p. 21（7/30）、LoC p. 545（8/1） | **說法衝突**，兩個都留（待拍板 7） |
| EV_CANTON_1927 | battle | 1927-12-11 | 日 | 廣州起事 | FRUS 1928 Doc. 85、李頓 p. 21 | 已查證 |
| EV_CHANGSHA_1930 | battle | 1930-07-28 | 日 | 彭德懷攻佔長沙 | FRUS 1930 Doc. 17、Doc. 154 | 待查證（同一家族兩件） |
| EV_ENC_1_3 | campaign | [1930-11-01, 1931-10-01) | 月 | 第一至第三次圍剿 | 李頓 p. 21 | 待查證（單一家族） |
| EV_CSR_FOUND | political | [1931-01-01, 1932-01-01) | 年 | 中華蘇維埃共和國在瑞金成立 | LoC p. 36（「late 1931」） | 待查證；**1931-11-07 查無合格出處** |
| EV_ENC_5 | campaign | [1933-08-01, 1934-12-01) | 月 | 第五次圍剿，1934-11-10 攻佔瑞金 | CYB 1935 p. 89、FRUS 1934 Doc. 253 | 起月待查證（只有 CYB，常見說法 9 月）；迄（1934 年 11 月）已查證 |
| EV_LONG_MARCH | operation | [1934-10-01, 1935-11-01) | 月 | 長征 | FRUS 1934 Doc. 243（10/21 突圍）、FRUS 1935 Doc. 700、LoC p. 36 | 起月已查證；迄月 1935-10 待查證（只有 LoC）；日（10/21 vs 常見 10/10、10/16）待查證 |
| EV_XIAN_1936 | political | [1936-12-12, 1936-12-26) | 日 | 西安事變，12/25 釋放 | FRUS 1936 Doc. 435、452；CHYB 1937 pp. 128–129 | 已查證（FRUS＋國府方面年鑑，兩說一致） |
| EV_KMT_RES_1937 | political | 1937-02-21 | 日 | 國民黨五屆三中全會「根絕赤禍案」 | CHYB 1937 p. 130 | 待查證（國民黨自己的決議，己方出處，但單一家族） |
| EV_UF_1937 | political | [1937-09-01, 1937-10-01) | 月 | 中共宣言取消蘇維埃政府、紅軍改編第八路軍 | FRUS 1937 Doc. 609、586 | 待查證（只有 FRUS；9/22、9/23 查無合格出處） |

參與方（內戰類 `belligerent`，其餘 `other`）：國民政府掛在 EV_CSR_FOUND 以外的每一筆。中華蘇維埃共和國（待拍板 1 (a)）在建立事件時一起掛上，不另用 `POST /events/{id}/participants` 補：EV_CW、EV_ENC_5、EV_LONG_MARCH、EV_UF_1937，以及 EV_CSR_FOUND（只有它）。政權在請求順序上先於事件建立。1931 年 11 月以前的事件中共方沒有政權可掛（待拍板 4）。

## 政權：中華蘇維埃共和國（待拍板 1 (a) 已決定：另立，只在控制軸出現）

佐證它「有自己的法律、軍隊、政府與領域」，不只是一個政黨：
- 李頓報告書 p. 23：「It possesses its own law, army and government, and its own territorial」（sphere of action）；p. 22：當時只有江西、福建兩個省級蘇維埃政府，基層蘇維埃數以百計。
- FRUS 1933 Doc. 74（路透社轉述，1933-01）：毛澤東為「chairman of the Provisional Soviet Government of China」。
- FRUS 1935 Doc. 700 編者註：毛澤東「Head of the Chinese Soviet regime.」
- CHYB 1937 p. 130：國民黨 1937-02-21 決議要求取消「so-called Chinese Soviet Republic」。
- 結束：FRUS 1937 Doc. 609（1937-09-24）中共宣言「abolished all existing Soviet governments」。

起日 1931-11-07（第一次全國蘇維埃代表大會）目前只有 LoC「late 1931」；迄日只有 FRUS 到 1937 年 9 月。

## 控制區（本批不建；待拍板 4、9 已決定）

本批沒有寫控制紀錄。控制紀錄的 primary 只收地圖類來源（R7），目前找到的合格來源都是文字：
- 李頓報告書 p. 22（1932）：江西、福建大部與廣東一部「completely sovietised」，影響範圍及於長江以南大片與湖北、安徽、江蘇一部——只到省級，畫出來是「推估」。
- FRUS 各電報有縣城名（例如 1934 Doc. 243 的郴縣、樂昌、桂林—零陵），可做文字地名連線（推估）。
- 合格授權的蘇區地圖尚未找到。下一批先找公有領域地圖（美軍、國聯附圖、1930 年代政府出版品），找不到就照 R9 記「控制資料缺」（`control_coverage_notes`，reason＝no_qualified_source）（待拍板 9）。1931 年 11 月以前的蘇區不另立政權，控制區留白並記控制資料缺（待拍板 4）。找地圖等事件／地圖類的取資料工具整合好再做，避免主 session 讀原文。

## 待拍板（各附建議）——**全部已決定：Tai 2026-12-01「依照建議」**

1–13 都照下列「建議」執行；第 11 項的建議是「兩說都列」，所以 FRUS 三卷的等級仍待 Tai 在登記簿決定（候選檔裡列明）。

1. **中共方是否另立政權。** 建議 (a)：另立 `chinese-soviet-republic`（中華蘇維埃共和國），只在控制軸出現（主權軸仍是國民政府），理由見上節李頓報告書「own law, army and government, and its own territorial sphere」。(b) 不立政權，只記事件與「控制資料缺」。(c) 依省級蘇維埃政府分別立政權。
2. **名稱。** 建議主名「中華蘇維埃共和國」（self、zh）。1935 年底以後陝北時期的「中華蘇維埃人民共和國」改稱、「中央政府西北辦事處」目前查無合格出處，先不加名稱期間。
3. **起迄。** 建議起日記 1931 年（年精度、待查證），迄日記 1937 年 9 月（月精度、待查證），找到中共方自己的文件（例如《紅色中華》、共產國際 *Inprecorr* 刊載的大會文件）再補日。
4. **1931 年 11 月以前的蘇區**（井岡山、贛南閩西等）由誰控制。建議：不為它另立政權，控制區留白並記「控制資料缺」，或待拍板 1 選 (c) 時一併處理。
5. **兩本年鑑的等級。** 建議都記 B：*China Year Book*（具名編者 Woodhead）與 *Chinese Year Book*（國府方面依官方資料編）；兩者在本稿只當國民政府自己行動的己方出處，涉中共方事實時不單獨成立。若 Tai 認為年鑑只到 C，則 EV_KMT_RES_1937、EV_ENC_5 起月改為不送。
6. **授權判定。** (a) LoC *Country Study* 版權頁印「Copyright ©1988 United States Government as represented by the Secretary of the Army」：建議仍記 us_federal_pd（國會圖書館職員職務著作，17 U.S.C. §105；開發庫已有多筆 Country Study 來源）。(b) 兩本 1935、1937 年在中國出版的年鑑：建議記 pd_expired（團體著作，原出版地保護期出版後 50 年，1996 年前已屆滿，未因 URAA 回復）。(c) 李頓報告書比照開發庫既有國聯條約集記 pd_expired。
7. **單日事件兩個日期說法衝突（南昌起事）怎麼存。** 建議：期間取兩說的範圍 [07-30, 08-02)、精度 day，`timeNote` 寫明衝突，兩個出處都留。替代：暫緩，等第三個出處。
8. **事件可信程度不分欄位。** 開發庫 `v_record_confidence` 以整筆事件算（兩個家族就是「已查證」），本稿 EV_CW、EV_ENC_5、EV_LONG_MARCH 的迄月或起月其實只有一個家族。建議：照送，欄位層級的可信程度寫在 `timeNote` 與本 README；或改成只送已查證那一端、另一端用較粗精度。
9. **控制區下一步**（見上節）：建議先找地圖，找不到就記控制資料缺。

2026-12-01 對齊取資料層規則後新增：

10. **掃描 OCR 的斷行連字號。** §2b 只寫「PDF 換行時斷開的連字號接回原字」。*Chinese Year Book 1937* 兩句引文（「released General Chiang on Christmas Day」「Resolution for the Eradication of Communism—was reached on February 21」）原文斷成 re- / leased、Eradica- / tion，要接回才通過。建議：archive.org 等掃描的 OCR 文字層比照 PDF 文字層。已寫回 `docs/source-rules.md` §2b 與操作版 SKILL.md（§9a）。共用的 `tools/battles/verify_quotes.extract_texts` 對 `.txt` 仍回 `is_pdf=False`，要由工具整合那邊改，這裡沒動。
11. **FRUS 等級衝突（§2「每份來源只評一次」）。** 本稿把 FRUS 1927 v2、1935 v3、1936 v4 評 **B**（對中國的事件是第三方當時官方紀錄，開發庫既有 FRUS 1937 v3 也是 B）；人物生平研究檔（`data/seed/leaders/…` 的 `research.json`）把同三卷評 **A**。兩說都列，不自己選。
12. **11 份新來源進來源登記簿**（`data/source-registry.jsonl`，目前沒有任何一筆）。照規定新來源經合併工具列給 Tai。建議的版本：FRUS 記 `edition`（Office of the Historian 官方數位版 TEI）；李頓、兩本年鑑、LoC 記 `scan`（LoC 另記 `tile.loc.gov` PDF 為 `altUrls`）。`rawSha256` 照上表。
    已產出候選檔 `~/wl-staging/event/civil-war-china-1927-1937/candidates/2026-12-01-source-01.json`（`build/make_registry_candidates.py`，12 筆，含既有 FRUS 1937 v3 帶 `dbId`）。合併工具目前只收 domain＝battle，事件類整合好才能合併；不直接寫登記簿。
13. **事件寫庫路線。** 候選檔格式（`docs/candidate-format.md`）寫明事件類「等工具整合輪到時」再定，合併工具目前只做戰役。建議這批維持 `send_seed.py` 直接走 API；事件類整合做好後，再看要不要改成候選檔＋合併。

2026-12-01 事件工具第二次驗收發現：

14. **EV_XIAN_1936 的頁碼抄錯。** 「Early in the morning of December 12」實際在 *Chinese Year Book 1937* **p. 129**（archive.org 掃描頁 159，頁尾印 129），本稿 `events.json` 與已寫入開發庫的引文 locator 寫成「History, p. 128」。`tools/events/pages.py` 以頁索引核對其他 16 筆 OCR 引文頁碼都相符，只有這筆不符。建議：照方案 §5 用撤回＋新增修正（和 E6 用詞修正一起做），`events.json` 同時改成 p. 129。

## 缺口（已試的來源與卡住的地方）

- **1927-04-12 上海清黨、1931-11-07 中華蘇維埃成立、1937-09-22 宣言發表的日期**：FRUS 1927–1937 中國相關各卷全文搜尋無；李頓報告書無；兩本年鑑 OCR 無。
- **中共方自己的出處**：共產國際英文機關報 *International Press Correspondence*（marxists.org 有 1931–34 掃描 PDF，無文字層，1931 年 11–12 月號缺）只看了 1932 年 1 月幾期目錄，未逐頁讀完；*The China Year Book 1932*（archive.org）為借閱限制，沒有繞過。
- **長征出發日**：FRUS 記 10 月 21 日向粵桂軍進攻突圍；常見 10 月 10 日／16 日說法沒有合格出處。
- **loc.gov 條目頁對自動請求回 403**，沒有繞過；PDF 本身由 tile.loc.gov 取得。

## 檔案

| 檔案 | 說明 |
|---|---|
| `BRIEF.md` | 開工說明（Tai 2026-11-26） |
| `restart-5051.sh` | 重啟 5051（寫 civil_war 前必做） |
| `build/make_requests.py` | 產生 `requests/`，從共用快取讀原文、用共用 §2b 逐字核對引文；`HOLD`（目前空）寫到 `requests/held/` |
| `build/extracts/` | 原文摘錄（19 檔，給人看；核對改用共用快取） |
| `requests/` | 來源 11、政權 1、事件 13；`held/` 空 |
| `build/make_registry_candidates.py` | 產生來源登記簿候選檔（wl-candidates/1，寫到 `~/wl-staging/`，不寫登記簿） |
| `send_seed.py` | dry-run／`--check-api`／`--send`（只送 5051） |
| `prior-ids.json` | 既有政權、來源 id（開發庫 2026-11-26 唯讀查詢） |
