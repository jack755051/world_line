# 戰役資料標準：流程、分級與上線條件

日期：2026-11-13 初版；2026-11-30 改寫成戰役標準的正本（Tai「好」，`STANDARD-QUESTIONS.md` Q17）。
這份是戰役標準的**正本**。決定的來龍去脈和選項在 `STANDARD-QUESTIONS.md`（決策紀錄），條文以本檔為準。
- **來源規則**（等級、取得、逐字核對、可信程度、能不能入庫、戰役頁的例外）只在 `docs/source-rules.md`，本檔只寫條號。
- **憲法**只保留原則：「集團軍／軍層級全程動態」是最低上線標準（Decision 5）。本檔是它的細則。
- **畫面規則**（R1–R9）在 `design.md`「戰役頁規則」。

> **過渡期**：本檔寫的是目標做法。工具整合（第 7 節）做完之前，現有工具照舊跑；和本檔不同的地方，以本檔判定結果，不以工具輸出為準。

## 1. 分工

| 誰 | 做什麼 | 不做什麼 |
|---|---|---|
| 戰役資料流程 | 第 1–5 段：找出處、抄引文、讀圖、合併進 `data/seed/battles/<slug>/`、自檢 | 不改展示頁 |
| 展示頁 | 第 6 段：`tools/import_battle_data.py` 把 seed 轉成畫面要的檔，產出匯入報告 | 不查資料、不補、不推定、不自動對應單位 |

展示頁缺什麼，一律寫在匯入報告的「還缺什麼」，回到戰役資料流程補，不在展示頁這邊補。

**先後順序**（Tai 2026-11-15）：先補集團軍／軍層級在每個關鍵日的位置，再做態勢圖讀圖與師級細節。

## 2. 六段流程（G5）

| 段 | 做什麼 | 寫到哪 | 核可 |
|---|---|---|---|
| 1 找來源 | 找新來源、抓原文、登記來源 | staging（repo 外） | — |
| 2 抄文字 | 從原文抄部隊位置、交戰、易手、名冊、指揮官 | staging | — |
| 3 讀圖 | 讀控制點和標註、對名冊（`tools/battles/map_run`）；配準和兩次比對由合併工具重算 | staging | — |
| 4 合併 | 候選檔寫進 seed | **seed（唯一寫入口）** | 分流，見下 |
| 5 自檢 | 5a–5d，見第 4 節 | 只寫檢查報告 | — |
| 6 匯入 | seed 轉成展示頁資料；`data/campaigns/` 由 `tools/battles/build_campaign.py` 從 seed 產生（G3，2026-12-01），不手改 | 展示頁 | 寫資料庫另外要 Tai 同意 |

- **一段的定義**：寫到不同的地方，或要不同的人核可。
- **第 1–3 段**只輸出候選檔，格式照 `docs/candidate-format.md`（全專案共用；`domain` 為 `battle`，`key` 為戰役代號）；第 5 段只寫報告。戰役的 `target` 就是第 6 節的固定檔清單，`record` 照各檔的欄位。**只有第 4 段寫 seed**，任何工具都不可用 `--apply` 直接改 seed。
- **seed 是唯一的資料來源**（G1）：不用建置程式產生 seed，也不手改 seed。
- **合併分流**（G5 (c)）：
  - 自動合併：通過驗收、A／B 出處、和現有資料不衝突、只是新增的紀錄。
  - 列給 Tai：
    - 說法衝突。
    - 要改或撤掉既有紀錄的。
    - 非正式資料（`source-rules.md` §6b E1、E2）第一次進某場戰役。
    - 牽涉來源等級的（新家族、等級不一致）。
    - 推導控制區的半徑（第 5 節）。
  - 每次合併寫一份合併報告：新增幾筆、列給 Tai 幾筆、各自的理由。
  - 合併的關卡就是第 5 段的同一組檢查，只跑這批候選。
- **各段沿用的完成條件**（2026-11-13 初版的步驟 0–5）：
  - 開工前 `PLAN.md` 寫明起訖日、做到哪一層級、預計用哪些出處和地圖；每一方至少排到一個己方或第三方出處。
  - 第 1 段：每個來源都有等級依據；原文存檔照 `source-rules.md` §2a。
  - 第 2 段：每個單位至少一筆逐字引文；起訖日沒有出處就留空，不填預設值；單位一律用名冊代號；地點給出處地名＋OSM 編號。
  - 第 3 段：配準過 §6a 門檻；每個標註都填 `unitKey`，或寫明為什麼對不到。每個有圖的日期，至少一條能分出兩方的接觸線；沒有就記在 `gapsByDate`。
- **批次要跑完**：執行結果是錯誤或被用量上限中斷的批次，不合併，重跑到正常結束為止。
- **上線審核**（Q15）：上線前一次，要 Tai 逐張確認截圖，見第 3 節。

## 3. 三級（Q1、Q2）

| 級 | 條件 |
|---|---|
| 草稿 | 資料夾建好，還在跑流程 |
| 暫時完成 | 六段都跑過一輪；5a、5b、5c 沒有錯誤；每個缺口都寫明試過哪些來源、卡在哪裡、哪本紙本書可以補 |
| 上線 | 暫時完成，再加上下面「上線條件」全部達到 |

- 暫時完成**看流程有沒有做完，不看資料量**，不設資料量下限；條件達到就是暫時完成，不另外核可。
- 戰役清單（`battles/index.json`）的狀態欄用這三級。
- 每場戰役的匯入報告開頭固定印出「目前在哪一級、離上線差哪幾項」。

### 上線條件

1. **上線標準過門檻**（5d，見下）。
2. **算進門檻的讀圖位置來自讀過兩次的圖**（Q13）：同一張圖獨立讀兩次，比對同號標註的位置差；差距超過該圖精度的列為待確認，不取平均。暫時完成可以只讀一次，標「單次讀圖」。
3. **敘述**（Q12）：每個階段一段、每個關鍵時刻一句，附 A／B 引文。
4. **沒對到名冊的圖上標註都寫了原因**（Q14），可以按類型批次寫（例：旅以下不收、看不出哪一方、番號縮寫無法對應、疑似 §6b E2 標號推定）。
5. **關鍵時刻截圖經 Tai 逐張確認**（Q15）：AI 截圖並附說明，每場約十張（階段起訖＋關鍵時刻），結果記進 `decisions.md`。

### 上線標準（5d；Q3–Q8）

上線標準是一張表：每一列是一支部隊，每一欄是一個關鍵日，每格看那天有沒有位置。

| 項目 | 定義 |
|---|---|
| 部隊（列）（Q7） | 地面的集團軍群（含蘇軍方面軍、中國戰區）、集團軍、軍。總司令部、空軍、海軍不算；師級（含裝甲師）不算 |
| 關鍵日（欄）（Q3） | 每個階段的起日與迄日（`phases.json`），加上 3–5 個關鍵時刻（design R6）。關鍵時刻記進 `decisions.md`，附出處 |
| 算哪些格（Q4） | 只算部隊在場期間內的格子。在場期間取名冊上有出處的 `period`；沒有出處就用整場戰役。不可由位置資料倒推 |
| 有位置（Q5） | A／B 文字位置，或配準過門檻（`source-rules.md` §6a）的讀圖位置（標推估）。內插（§6b E3）與非正式資料（§6b E1、E2）不算。位置日期要和關鍵日同一天，不設前後容許範圍 |
| 門檻（Q6） | **每一方各自 ≥ 80%**。缺的格子寫明缺口 |
| 某一方找不到來源（Q8） | 不能上線，直到找到為止（和憲法 Decision 5 一致）。可以停在暫時完成 |

## 4. 自檢（第 5 段）

每次照順序全部跑，輸出一份報告。合併前只檢查這批候選，合併後檢查整場戰役。

| 項 | 檢查什麼 | 依據 |
|---|---|---|
| 5a 格式 | 檔案和欄位照第 6 節的固定清單 | G2 |
| 5b 引文 | 每筆引文在存檔原文裡逐字找得到；不跨頁；≤ 80 字；原文遺失算未核對 | `source-rules.md` §2a、§2b |
| 5c 可信程度 | 依出處算出已查證／待查證／推估／說法衝突／查無；只有一個家族、只有對手方說法的筆數；起訖日等於戰役起訖日、但引文沒提到日期的（預設值），改成留空 | `source-rules.md` §4、§5、§7 |
| 5d 上線標準 | 第 3 節的表，每一方的百分比與缺口清單 | Q3–Q8 |

## 5. 推導圖形（Q9–Q11）

規則本身在 `source-rules.md` §6b E3、E4。這裡只寫計算方式。

- **控制區的半徑**（Q9）：半徑＝該戰役位置精度的 95 百分位 × 固定倍數。倍數在第一次計算時列給 Tai 定，定了之後寫進本節；之後每場只確認算出來的值，記進 `decisions.md`。
- **據點易手**（Q10）：有 A／B 出處的據點易手，算進推導的控制區，所有戰役通用。
- **只有全戰區圖的日期**（Q11）：照 §6b E4，整片畫斜線，註明「只表示大致範圍」。

## 6. 資料夾格式（G2、G3、G7、G8）

每場戰役的 `data/seed/battles/<slug>/` 用同一組檔案和欄位，下一場照這份清單建。

| 檔案 | 內容 |
|---|---|
| `PLAN.md` | 範圍與來源計畫、進度（不放決定） |
| `decisions.md` | 這場戰役的決定：編號（`D-001` 起）、日期、Tai 原話、內容、影響哪些檔案。只新增不刪改；改決定就新增一筆，註明取代哪一筆。設定檔和程式只寫編號 |
| `battle.config.json` | 這場戰役的資料判斷（家族、主期、半徑、放寬條件），附 `decisions.md` 編號 |
| `sources.json` | 舊的戰役來源登記。新登記改進全專案登記簿 `data/source-registry.jsonl`（`docs/source-registry.md`）；這個檔在套用既有資料時搬進登記簿，之前工具兩邊都讀 |
| `phases.json` | 階段：名稱、起訖、摘要、引文（G3） |
| `schematic.json` | 示意圖形，每個都掛在有出處的敘述上；沒有就放空清單 |
| `map-catalog.json` | 地圖清單；沒有就放空清單 |
| `r1-units.json` | 名冊：`unitKey, nameOrig, nameZh, echelon, parentKey, side, period, citations[], status` |
| `r3-unit-positions.json` | 文字位置：`unitKey, date, placeAsInSource, place{nameOsm, osm{type,id}}, relation, citations[]` |
| `r4-fronts.json` | 讀圖前線：`date, side, lineKind, label, vertices[{lonlat}], mapRef{…}, precision_m` |
| `r4-text-*.json` | 文字推定前線（名稱統一，見下） |
| `r5-engagements.json` | 交戰：`key, nameZh, period{start,end}, place{asInSource, osm}, attackers[], defenders[], citations[], status` |
| `r6-site-control.json` | 據點易手：`placeAsInSource, place{osm}, date, controllerAfter, event, citations[], status` |
| `r7-commanders.json`、`r7-missing-people.json` | 指揮官 |
| `r8-borders.manifest.json` | 疆界 |
| `gaps.json` | 缺口：試過哪些來源、卡在哪裡、哪本紙本書可以補 |
| `merge-log.jsonl` | 合併紀錄：每筆候選的 `cid`、結果（已合併／列給 Tai／退件）、日期；只新增不刪改（`docs/candidate-format.md`） |
| `name.json`、`osm-places.json`、`unit-label-aliases.json`、`georef.config.json` | 名稱、地名、標註別名、配準設定 |
| `checks/`、`db/`、`digitized/`、`maps/` | 自檢報告、寫庫計畫、讀圖結果、地圖檔 |

- 每筆引文：`sourceKey, locator, quote, url, grade, quoteCheck{status}`。
- 前導期和主期放在同一個檔，用一個欄位區分（敦克爾克的 `r3-leadin-positions`、`r4-leadin-fronts`、`phase-leadin` 要併進主檔）。
- `r4-text-fronts`（敦克爾克）和 `r4-text-vertices`（波蘭、淞滬）欄位相同，統一成一個名字；名字在工具整合時定。
- 戰役資料夾裡不放程式；共用工具收在 `tools/battles/`，戰役當參數。
- 展示頁設定檔（`theatre.json`、`view.json`）只留鏡頭、標籤、配色；資料判斷放 `battle.config.json`（G7）。
- 決定放哪裡：專案層業務規則寫進憲法修訂紀錄；來源規則寫進 `source-rules.md`（§9a），`decisions.md` 只引用條號；單一戰役的判斷寫進 `decisions.md`（G8）。

## 7. 工具整合（2026-11-30 開始；總流程技能 `.claude/skills/battle/SKILL.md`，G9，2026-12-01）

順序：先整理現有的，再補缺的（G5）。

1. 修和規則衝突的地方：T5（沒核對過的引文預設通過）優先，再來 T4、T6–T9（`docs/acquisition-inventory.md`）。
2. ~~定候選檔格式~~：已定，`docs/candidate-format.md`（Tai 2026-11-30）。
3. ~~最小版合併工具~~：`tools/battles/merge.py`（2026-11-30）。舊候選檔用 `tools/battles/convert_candidates.py` 轉換，轉換來的一律列給 Tai。
4. 越段的工具改成只輸出候選或報告（2026-11-30 大部分完成）：
   - 已改：`battle_run verify` 另輸出候選檔；`verify_quotes`、`crosscheck`、`mark_fields`、`compare_readings` 拿掉 `--apply`，只寫報告；匯入程式改用 `crosscheck.annotate()` 即時算可信程度與引文核對結果；`link_bios` 改輸出 `op＝change` 的候選檔。
   - 照 Tai 2026-11-30 決定保留：`match_units` 屬讀圖段（對名冊後跟整張圖一起交）；`osm_lookup` 寫的 `osm-places.json` 是地名查詢快取，不是史實主張。
   - 19 支建置程式已退役（G1，Tai 2026-11-30「好」）：已無法重跑，沒有比對輸出；程式裡的說明與決定註解逐字搬進各戰役 `decisions.md`，程式刪除（最後一版在 commit `185a2519`）。原本的寫法：`verify_quotes`、`crosscheck`、`mark_fields`、`compare_readings`、`match_units`、`link_bios`、`osm_lookup`，以及 19 支建置程式退役（G1）。
5. 去重（G4）：
   - 戰役內部已完成（2026-11-30，Tai「好，直接做」）：刪除展示頁舊版 `crosscheck.py`、`georef.py`、`build_poland.py`，波蘭舊流程產出 `links.json`、`CROSSCHECK.md`、`digitized/`，敦克爾克資料夾的 `georef_ellis.py`、`build_r4.py`（設定搬進 `battle.config.json` 的 `r4`，共用版產出的前線資料相同）、`patch_ellis_catalogue.py`（說明搬進 `decisions.md`）。
   - 還留著：`dunkirk_1940/tools/build_r8_manifest.py`。`r8` 設定已搬進 `battle.config.json`，但比對共用 `build_r8.py` 要讀 5052 開發 API，2026-11-30 回 HTTP 500，沒辦法確認產出相同，先不刪。
   - 抓取與快取（2026-11-30，Tai「做」）：共用 `tools/source_fetch.py`＋`~/wl-source-cache/store/`；戰役的 `verify_quotes`、`battle_run`（fetch／find_raw／texts_for_url）、`merge`、`fetch_readable` 已改用；舊快取 216 檔＋人物清單 121 檔以硬連結接入。人物生平的 `tools/b3v3/fetch_source.py`（瀏覽器 User-Agent、不查禁用網域）與各批次資料夾屬另一個 session，已通知，由 Tai 決定何時改。
6. 補齊：~~讀圖工具（G6）~~ `tools/battles/map_run/cli.py`（2026-12-01；prep 切圖、read 一次 `claude -p` 不給工具、assemble 控制點＋對名冊＋交候選檔；`match_units` 的 `--apply` 同時拿掉）、~~格式檢查（5a）~~ `tools/battles/check_format.py`、~~上線標準檢查（5d）~~ `tools/battles/check_launch.py`（2026-11-30）。

7. 驗證（G10，2026-12-01，Tai「好」）：照 `battle` 技能對三場戰役跑開工前檢查與自檢（只跑工具、看報告，報告跑完還原，不改資料、不花模型費用），並用波蘭的舊候選檔走一次轉換→合併預演。
   - 工具都跑得完。修了兩個工具問題：`compare_readings` 在 worktree 找不到原圖時容差退成 18 px（大圖應是 76.5 px），波蘭因此多報 110 筆位置差——原圖查找改成共用的 `tools/battles/map_images.py`（seed → 主 checkout → 共用快取），修後波蘭、淞滬的比對報告和已提交的完全相同；`verify_quotes` 不再印 pdftotext 的 PDF 結構警告。
   - 轉換→合併預演（波蘭）：25 筆舊候選，列給 Tai 22（舊格式一律列；其中 6 筆和 seed 說法衝突、3 筆修改），退件 3（1 筆引文 89 字超過 80）。
   - 留到套用既有資料時處理的：
     | 戰役 | 待處理 |
     |---|---|
     | 三場 | 沒有 `phases.json`，`decisions.md` 沒有關鍵時刻（上線標準檢查算不準）；`DATA-REQUESTS-crosswalk.md` 不在固定清單 |
     | 敦克爾克 | 沒有 `map-catalog.json`（讀圖工具要先有圖目錄才能跑）；前導期三個檔要併進主檔；`tools/` 還有 `build_r8_manifest.py`；89 筆引文核對失敗（81 筆超過 80 字）；兩次讀圖比對報告沒含 `ellis-sm-24may`（報告比資料舊） |
     | 波蘭 | 沒有 `schematic.json`；舊來源清單沒有 `version`，轉成來源登記候選時 14 筆都會退件 |
     | 淞滬 | 沒有 `schematic.json`；`MANUAL-SOURCES.md`、`ONLINE-SOURCES-PROGRESS.md` 要併進 `PLAN.md` 或 `decisions.md` |
   - 推導工具：`build_r4.py` 改成交候選檔（2026-12-01，Tai「這兩個可以先做嗎？」），三場重跑：波蘭、淞滬和 seed 相同；敦克爾克只差精度說明少了「約 1.5–3 km」（舊的敦克爾克專用版寫死的換算，11-30 去重時沒比到說明文字）。`build_r8.py` 要讀 5052 開發 API，仍直接寫 seed，用之前先問 Tai。
   - 一次性轉換：`tools/battles/convert_phases.py` 把 `data/campaigns/`、研究檔、前導期檔的階段轉成 `phases.json` 候選（2026-12-01）。

之後才把三場戰役的既有資料照新標準整理（`decisions.md`、檔案合併、`data/campaigns/` 改由 seed 產生、重新判級）。戰役資料寫進資料庫的方式，等所有戰役做完第二輪再定（Q16）。
