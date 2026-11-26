# 波蘭戰役 1939（`poland_1939`）：戰役資料取得計畫（R1–R8）

日期：2026-11-13。依據：主管 2026-11-13 14:15 指示（Tai 14:14 確認維持原順序：敦克爾克 → 波蘭 → 淞滬）、
展示 worktree `demos/battle-v2.5/DATA-REQUESTS.md`（唯讀）波蘭一節、敦克爾克的做法與裁示（`../dunkirk_1940/PLAN.md`、`DATA-REQUESTS-crosswalk.md`）。
本計畫寫完即接著執行 R1–R8（不等裁示）；只在寫庫、改 schema 或碰到費用上限時停。

## 0. 範圍與共同規則

- **主期 1939-09-01 至 10-06**，含 9/17 蘇聯入侵；不另設前段（`battle.config.json` 的 `mainPhase`）。
- **疆界切片**：9/1，加主權資料實際有變的日期（R8）。
- **來源**：戰役事實只收 A／B；C 只當候選。至少一個德方獨立來源家族（官方或學術）＋ 一個波方家族；拿不到就記 gaps。
  維基百科、Wikidata 只當索引；不用個人網站與禁用網域（generals.dk 與 10 個個人網域）；不用 curl -k、不登入、不繞反爬蟲。
  引文逐字、≤ 80 字；舊檔 `data/campaigns/poland_1939.json` 與展示頁 `battle.json` 只當候選線索。
- **單一來源**不得標已查證；**來源家族**設定在 `battle.config.json`，`tools/battles/crosscheck.py` 依此算獨立來源。
- **地圖**：配準留一法 P95 ≤ 2 km 才可用於部隊位置與前線頂點；未過者僅參考。數位化座標一律標「推估」並記精度。
- **工具**：只用 `tools/battles/` 共用工具；本資料夾只放設定與資料，不放工具副本。
- **人物**：指揮官以 personKey 對既有生平主檔；缺的列清單，本輪不補。
- 不寫庫、不 push、不刪任何檔案（含快取）；只提交自己的路徑；`.dev/` 已不進版控，要保留的東西不放那裡。

## 1. 來源盤點（本輪實測可取得者）

| sourceKey | 內容 | 等級 | 來源家族 | 取得情況 |
|---|---|---|---|---|
| `kennedy-dapam-20-255` | Robert M. Kennedy, *The German Campaign in Poland (1939)*, DA Pamphlet 20-255（1956）；HyperWar 全文 HTML（Campaign-I／II／III、Chronology）＋ 圖 1–10 | A（美國陸軍官方研究） | `us-army-dapam` | 可取得；圖 7（9/1 04:45）、8（北方集團軍群 9/3）、9（南方集團軍群 9/6）、10（9/17 德軍態勢） |
| `usma-atlas-wwii-europe` | 西點軍校二戰歐洲圖集（數位版 WWIIEurope04–07，5100×3300） | B（沿用敦克爾克評等） | `usma-atlas` | 可取得；圖號與圖題於 R2 讀圖確認 |
| `okh-lagekarten-1939` | 德軍 OKH 波蘭戰線態勢略圖（德國歷史研究所莫斯科分所與俄國檔案館合作數位化，wwii.germandocsinrussia.org，如 Дело 354「6–9.09.1939，1:500 000，疊圖用」） | A（德軍原始檔案） | `de-okh-records` | 頁面可開；疊圖用略圖可能沒有城鎮圓點，能否配準於 R2 確認 |
| `bpb-vogel-lieb-blitzkriege` | bpb〈Die deutschen "Blitzkriege" 1939–1941〉，作者 Thomas Vogel、Peter Lieb（ZMSBw） | B（具名德方軍史學者） | `de-academic` | 可取得 |
| `lemo-scriba-polen-1939` | DHM LeMO〈Der Überfall auf Polen 1939〉，Arnulf Scriba（2015） | B（具名作者條目） | `de-academic` | 可取得 |
| `ipn-suleja-wrzesien-1939` | IPN Przystanek Historia〈Wrzesień 1939 roku〉，Włodzimierz Suleja（2022） | B（具名波方史學者） | `pl-ipn` | 可取得 |
| `ipn-biuletyn-2019-9` | *Biuletyn IPN* 2019 nr 9〈1939. Agresja sąsiadów〉（PDF，164 頁；含 Wingert 等文） | B | `pl-ipn` | 可取得 |
| （不可得）*Polskie Siły Zbrojne w drugiej wojnie światowej* t. I（倫敦 1951–1986） | 波方官方戰史 | A | — | 未見合法線上全文 → gaps |
| （不可得）WBH《Przegląd Historyczno-Wojskowy》、BazHum | 波方軍史期刊 | B | — | 站方反爬蟲（Incapsula／403），依規不繞 → gaps |
| （不可得）MGFA *DRZW* Bd. 2 | 德方官方戰史 | A | — | 無線上全文 → 以 bpb／LeMO 代德方家族，記 gaps |

## 2. 各需求項目

### R1 部隊名冊（做到師；展示頁候選 38 單位）
- 要：原文名、中文名、層級、上級、陣營、在戰役中的起訖。德軍集團軍群／集團軍／軍／師；波軍集團軍（Armia）／作戰群（SGO）／師與騎兵旅；蘇軍方面軍／集團軍；斯洛伐克野戰集團軍。
- 來源：Kennedy 第 4–7、9 章與圖 7–10 圖例（主）；德方 bpb／LeMO、波方 IPN 補第二家族（集團軍級以上）。
- 輸出 `r1-units.json`（沿用 dunkirk 欄位：unitKey、nameOrig、nameZh、echelon、parentKey、side、nation、regimeSlug、period、citations、status）。

### R2 地圖
- Kennedy 圖 7–10、USMA 04–07、OKH 略圖：記圖號、圖上日期、網址、授權、有無城鎮圓點。
- 先試配準 Kennedy 圖 9 或 7；小比例尺（全波蘭約 900 km／1200 px）預期 P95 很難 ≤ 2 km。未過者只作參考：部隊標註仍讀（雙讀＋對名冊），但不得當位置或前線頂點。
- 輸出 `digitized/<mapKey>.readings.json` 與 `tools/battles/georef.py` 產出的 `<mapKey>.json`；第二次獨立判讀放 `checks/label-reading2/`。

### R3 部隊位置（文字）
- Kennedy 文字「某部隊某日在某地」，地名對 OSM 物件；`r3-unit-positions.json`。

### R4 前線
- 只取通過門檻圖的頂點；否則依 Kennedy 文字的地名頂點（推估、標精度），`r4-fronts.json`（map）／`r4-text-fronts.json`（文字）。
- 10/1 之後德蘇分界線：需出處（Kennedy 第 118 頁附近）；找不到記 gaps。

### R5 交戰（候選 16 場）
- 名稱、起訖、地點、攻守雙方（對 R1）；華沙（9/27 對 9/28）、利沃夫（9/21 對 9/22）、科克（10/6 對 10/5）三筆矛盾要第二家族。`r5-engagements.json`。

### R6 據點易手日
- Westerplatte、Mława、Hel、Radom、Kutno、Lwów、Warszawa、Modlin、Gdynia、Brześć、Kock 等；`r6-site-control.json`。

### R7 指揮官（候選 38 位）
- 對 R1 單位與既有生平主檔 personKey；`r7-commanders.json`、缺的列 `r7-missing-people.json`（本輪不補生平）。
- 初步對照（person-index，以名字比對，執行時再核）：有主檔 — fedorvonbock、gerdvonrundstedt、georgvonkuchler、gunthervonkluge、wilhelmlist、heinzguderian、walthervonbrauchitsch、franzhalder、albertkesselring、paulludwigewaldvonkleist、edwardsmigły-rydz、władysławanders、semyontimoshenko、ferdinandcatlos；
  缺 — Blaskowitz、Reichenau、Löhr、Hoepner、Kutrzeba、Bortnowski、Rómmel、Szylling、Fabrycy、Dąb-Biernacki、Przedrzymirski、Młot-Fijałkowski、Sosnkowski、Kleeberg、Piskor、Kovalyov 等。

### R8 當年疆界
- `tools/battles/build_r8.py poland_1939`：開發 API 唯讀 GET 主權資料，9/1 全切片＋有變日期；`r8-borders.manifest.json`。
- 已知：9/1 切片無「但澤自由市」紀錄（德國紀錄 9/1 起）→ gaps。

### 共用檔
`sources.json`、`gaps.json`、`name.json`、`unit-label-aliases.json`、`checks/`。

## 3. 推估標記與精度
- 地圖數位化：`estimate: "推估"`、`basis: "map-digitized"`、`usable`（是否過門檻）、`precision_m`（留一 P95＋標註框誤差）。
- 文字頂點前線：`basis: "text-vertices"`、`estimate: "推估"`，精度以地名物件大小與敘述粒度說明。
- 欄位內標記：`tools/battles/mark_fields.py`（預設起日＝9/1、空起止日、未審中文名）。

## 4. 五項檢查（每部分完成後重跑）
1. `verify_quotes.py`：引文逐字自檢。
2. `compare_readings.py`：地圖標註兩次獨立判讀比對。
3. `match_units.py`：標註對 R1 名冊填 unitKey。
4. `crosscheck.py`：單一來源不得已查證、來源家族、降級後低於 B 不當事實。
5. `mark_fields.py`：欄位內預設值與空值標記。

## 5. 步驟與費用（本機 claude -p；上限 $15）
| 步驟 | 低 | 中 | 高 |
|---|---|---|---|
| R1＋R7（Kennedy＋德波家族核對） | 1.5 | 2.5 | 3.5 |
| R2 地圖：讀圖 4 張＋控制點 | 1.5 | 2.5 | 3.5 |
| R2 第二次獨立判讀 | 1.0 | 1.5 | 2.5 |
| R3＋R5＋R6 | 1.5 | 2.5 | 3.5 |
| R4 文字前線 | 0.5 | 1.0 | 1.5 |
| R8、檢查、整理（不用 claude） | 0 | 0 | 0 |
| 合計 | 6.0 | 10.0 | 14.5 |
claude 撞到 5 小時用量上限時，由包裝腳本等到重置時間後以 `--resume` 繼續，不中斷。

## 6. 風險
- 德、波家族只拿到概述性文章（bpb／LeMO／IPN），多數師級細節只有 Kennedy 一家 → 大量單一來源（標 needs-check，不當已查證）。
- 小比例尺地圖配準大概率過不了 2 km → 地圖位置與前線多半只能參考，R4 以文字頂點為主。
- 蘇軍部分 A／B 出處少（Kennedy 第 9 章與 IPN 引用的蘇方文件集）。
- 波方官方戰史（PSZ）與 WBH 期刊拿不到，矛盾裁決可能缺第二家族。

## 7. 待主管決定
1. Kennedy 評 A（美國陸軍官方研究，非交戰國官方戰史）是否同意？
2. bpb（ZMSBw 作者）與 LeMO 合為一個德方家族是否同意？
3. WBH／BazHum 因反爬蟲不可取得，是否由 Tai 或主管手動下載特定 PDF 放入本機？
4. OKH 原始略圖若無城鎮圓點、只能疊圖，是否值得另行以底圖配準？

## 完成狀態（2026-11-13 執行者）

| 項目 | 狀態 | 檔案 |
|---|---|---|
| R1 部隊 | 完成到師級（德 42、波 34、蘇 2 方面軍，共 78；德軍步兵師只列文字點名者） | r1-units.json |
| R2 地圖 | Kennedy 圖 7–10 兩次獨立判讀＋配準；P95 6.83–25.71 km 全未過 2 km，僅參考；USMA 04–07 只登錄；OKH 略圖未取得 | digitized/、map-catalog.json、checks/label-*.json |
| R3 文字位置 | 26 筆（地圖不可用，全為文字） | r3-unit-positions.json |
| R4 前線 | 地圖頂點 0；只有 10/1 德蘇分界線北段 2 個文字頂點（推估）；其餘日期為缺口 | r4-fronts.json、r4-text-vertices.json |
| R5 交戰 | 18 場（14 有日期、4 場只留候選） | r5-engagements.json |
| R6 據點 | 16 處（2 處日期未載） | r6-site-control.json |
| R7 指揮官 | 35 筆，10 人連到既有主檔，24 人列待補（本輪不補） | r7-commanders.json、r7-missing-people.json |
| R8 疆界 | 9/1 與 10/6 兩個切片；分區（9/17–9/28）主權資料未反映，列缺口 | r8-borders.manifest.json |

來源家族引文數：us-army-dapam（Kennedy）211、pl-ipn（Suleja）93、de-academic（LeMO）20；bpb 與 Biuletyn IPN 本輪未引用。
待主管決定的 4 問（Kennedy 是否 A、bpb+LeMO 同族、WBH PDF 手動取得、OKH 圖配準）仍待回覆。

## 主管決定（2026-11-13 14:58）

1. Kennedy DA Pam 20-255 視同官方戰史 A 級（比照 Ellis）；211 條 Kennedy 引文原已標 A，crosscheck 重跑。
2. bpb 與 LeMO 維持同一家族 de-academic。
3. WBH PDF 不下載，留在 gaps（source:pl-wbh-phw）。
4. OKH 略圖下載並配準；USMA 04–07 配準並各做兩次判讀；過 P95 ≤ 2 km 者補 R4 前線（推估），未過者僅參考。
5. 輔助腳本複製到 tools/battles/（以戰役代碼為參數），.dev 原檔保留。

## 進度（2026-11-13 15:40，主管 14:58 決定第 4、5 項）
- 輔助腳本複製到 `tools/battles/`（citelib、fetch_readable、osm_lookup、run_claude、builders/poland_1939_*），以戰役代碼為參數；`.dev` 原檔保留。builders 重跑輸出與已提交資料相同。
- 地圖配準（門檻留一 P95 ≤ 2 km）：USMA 04 21.09、05 25.76、06 19.91、07 20.02 km（未過，僅參考；底圖城鎮位置本身偏差大）；OKH д.354 Lagekarte 4 為無底圖覆蓋圖，無法配準；OKH д.355 Luftgau IV 圖 1.77 km（通過）。
- R4：通過的 д.355 圖沒有地面前線，只加 2 條 9/6 德軍 Armeegrenze（boundary，12 個頂點，推估，限控制點凸包內）。前線缺口 13 天不變。
- USMA 04–07 標註兩次判讀：113 筆中 110 筆一致，1 筆文字不同（MODLIN AND NAREW GROUP／MODLIN），2 筆師級未檢查。

## 主管裁示（2026-11-13 15:33）：控制點排除規則
- **排除控制點的理由必須在看殘差之前就定好。** 只要有任何一點是在看過殘差後才排除，整張圖僅供參考（即使 P95 ≤ 2 km）。
- `tools/battles/georef.py` 強制：readings.json 的 `controlPointExclusions[].decidedBeforeResiduals` 不是 true，或有頂層 `referenceOnly`，輸出一律 `threshold.passes=false`、`referenceOnly=true`。
- 依此 OKH д.355 Luftgau IV 圖（P95 1.77 km）改為僅參考：Tschenstochau、Bielitz、Grottkau 是看過殘差後才排除，且無第二次判讀；兩條 Armeegrenze 自 R4 移出（r4-fronts.json 只剩文字頂點 1 條），排除理由保留在 readings.json。
- USMA 04／07 的捨棄點來自配準前執行的機械規則（cp_refine.py --require-ring），記為 decidedBeforeResiduals=true（兩圖本來就未過門檻）。

## 主管 2026-11-13 20:22：停止配準，文字推定前線＋生平缺口
- 前線改「文字推定」（text-inferred，全部待查證）：claude -p（$1.14）自 Kennedy 摘出各日到達城鎮（21 段逐字引文），OSM 城鎮中心以直線相連。
  - 9/5（Grudziądz–Kraków）、9/10（Zambrów–Przemyśl）、9/17（Białystok–Brześć–Lublin–Biłgoraj）三條德軍前鋒線；10/1 沿用德蘇分界線北段。
  - 9/1＝國界（R8）、9/28、10/6：原文無具名到達點，不成線，記入 r4.dateGapNotes。被圍區（Radom、Kutno、Warsaw、Modlin、Hela、Kock）不列前線。
  - 新工具 tools/battles/osm_coords.py：以 OSM id 補座標（Nominatim /lookup）。
- r7-missing-people 24 人無生平：不補，gaps.json 以 commander_missing_bio 標記（新增 19，另 5 人已有同 target 缺口）。

## 寫入開發庫（Tai 2026-11-13 20:22「先做完波蘭」，主管轉達 GO；只限 5442 worldline_borders_dev）
- 備份：~/wl-db-backups/worldline_borders_dev-20261113-202647-pre-poland1939.dump（pg_dump -Fc，sha256 c88633e8…69e5b）。
- tools/battles/write_battle_sql.py 產生只新增 SQL（db/poland_1939.write.sql、write-plan.json）；tools/battles/db_write.py 單一交易執行，交易內比對全部資料表筆數並檢查新列全掛本戰役 event_id。dry-run（ROLLBACK）通過後 --apply COMMIT（db/poland_1939.apply.txt）。
- 寫入筆數：historical_events 1、battle_profiles 1、battle_profile_citations 3、event_participants 3、battle_phases 4、battle_phase_citations 4、battle_map_features 29（前線 4 derived、據點 25）、battle_map_feature_citations 93、battle_units 72、battle_unit_citations 100、sources 3。全部 status pending。
- 未寫：只有 C 級引文的部隊 6、據點／交戰 9（含無日期的 Kraków）、12 筆階段引文（原文找不到或超過 80 字）。
- 測試：後端 dotnet test 261/261 通過（一次性測試容器）；前端 ng test 351/351 通過。API GET /api/v1/campaigns/poland_1939 回 4 階段、4 前線、25 據點。
- 截圖（4201，主權軸）：~/wl-screenshots/poland_1939-20261113/1939-09-01、09-10、09-17、10-06.png。注意：4201 前端戰役模式仍讀靜態 public/campaigns/poland_1939.json，主地圖不讀戰役表，截圖看不到這次寫入的前線。

## 2026-11-13 規則更新

本計畫中「單一來源降一級」「降級後低於 B 不當事實」的寫法已由 `docs/source-rules.md` 取代（Tai 2026-11-13 核准 D1–D6）：來源等級不因來源數目更動；單一來源只影響可信程度（待查證），不影響能不能寫入；對手方出處不能單獨成立。

## 2026-11-25 狀態：暫時完成（Tai 2026-11-25）

依 Tai 定的路線「戰役先暫時完成、非正式資料可顯示並標明、全部戰役完成後再做第二輪搜索」，波蘭標為**暫時完成**。上線標準（憲法 Decision 5：集團軍／軍層級全程動態）另計，本狀態不代表已達上線標準。

已做：
- **併入 2026-11-18 battle_run staging**（`tools/battles/builders/poland_1939_staging.py`，可重跑）：只收 usability-review 的 usable；文字位置 +6（II、III、IV、VIII 軍與 Armia Kraków）、文字推定前線 +5（9/1 Konitz–Nakel、9/3、9/6、9/8、9/14）、Cracow 易手 9/6、Rómmel 就任 9/8；Wizna 止日原本就有。新來源 `da-digests-poland-1942`（家族 us-wd-g2-1942，Tai 11-18）、`cbw-zbrojownia-inw-300429`（家族 pl-psz-exile-1943，Tai 11-25 同意）。staging 的查無、抓取失敗、被拒來源 105 筆併入 gaps.json。review 2 筆（Korps Brand 9/11 Białystok、Gruppe Falkenhorst 9/7 Łomża，原文是進軍目標）未併。
- **9/1 前線**：Tai 11-18 裁示收 Konitz–Nakel，`r4.dateGapNotes["1939-09-01"]` 已改寫。
- **全戰區圖**（Tai 11-25：Kennedy 7、9、10 改列全戰區圖不算事後決定）：三張圖 `scaleClass: theatre`，留一 95 百分位 12.67／7.51／6.83 km，過 15 km 門檻，標 coarse；只用集團軍群、集團軍、軍與裝甲師（裝甲師依判讀備註「框內橢圓（裝甲）」補 `armoured`）。線不當前線（`build_r4.py` 已改為跳過 usable=false 的線）。Kennedy 8（25.71 km）、USMA 04–07、OKH 圖仍只作參考。
- **戰役頁**（`demos/battle-v2.5/battles/poland-1939`）改用新匯入程式：名冊 78、位置 105（讀圖 82、文字 23）、前線 9（文字推定）、交戰 13、據點 16、指揮官 35。匯入程式補了沒有研究檔時從 `data/campaigns/<slug>.json` 讀階段、文字前線、osm-places 座標、只有一端日期的交戰（只在有出處那天顯示）等；敦克爾克重匯輸出逐檔不變。
- **底圖**（Tai 11-25「依據建議」）：陸地分色與國界改用 R8 主權資料 1939-09-01 切片（`demos/battle-v2.5/tools/r8_geo.py`，5051 唯讀，recordId 與 manifest 核對），取代現代國界與舊頁手描 1939 國界。舊頁的控制區設定（手描國界＋維基示例 areas）停用為 `control_disabled`。
- 檢查：引文 378 條全部逐字；crosscheck 已重跑；source_audit 0。

目前覆蓋（有任一天位置）：德軍集團軍群 2/2、集團軍 5/5、軍 19/21（缺 Falkenhorst、Gienanth）；波軍方面軍 0/1、集團軍級 7/13（缺 Karpaty、Łódź、Lublin、Prusy、Lwów 守軍、SGO Narew）；蘇軍方面軍 0/2。讀圖位置只有 9/1、9/6、9/17 三天，平均每個軍 2.8 天，離「全程動態」很遠。

第二輪待補（不擋暫時完成）：
- **C 級搜尋（`battle_run discover --informal`）本輪未跑**（Tai 11-25 依建議略過；敦克爾克經驗收穫很少）。非正式資料層目前 0 筆。
- **24 位指揮官沒有生平**（r7-missing-people.json）：排在 B3 v3 第二層補查之後；新人物要建 leader_bios 列，需 Tai 同意。
- **德軍 16 個軍與 Armia Prusy 沒有指揮官紀錄**；32 筆指揮官沒有就任日。
- **交戰**：mokra、wilno、grodno、szack 起訖日都未載，tomaszow 查無，不上圖；wizna、radom、modlin 只有止日；lwow、modlin、hel 日期兩說並存。據點 Grodno 日期未載。
- **前線**：9/12、9/20、9/22、9/28、10/1（只有德蘇分界線北段）、10/6 沒有文字推定線；控制區不塗（只有分段的線，規則不准用非 A／B 推算）。
- **波軍與蘇軍位置**：Kennedy 圖上的波軍只到師級，全戰區圖不收；蘇軍只有學術來源候選（ru-inslav 等，11-18 未產出）。波方官方戰史（PSZ）、WBH 期刊仍取不到。
- 56 個名冊單位只有一個來源家族；Kennedy 8、USMA 04–07 可讀但未過門檻。
- R8：9/1 切片沒有但澤自由市；9/17–9/28 分區未反映在主權資料（第一個變動日 10/6）。底圖只用 9/1 切片。
- 5052 的 `/api/v1/sovereignty` 2026-11-25 回 500（5051 正常），未處理。
- 開發庫 5442 仍是 2026-11-13 寫入的版本；這一輪的新資料（staging 併入、全戰區圖位置）尚未寫庫，重寫時機待 Tai 決定（要備份、預演）。

## 2026-11-26 補完整度（Tai 2026-11-26）

- **內插**（展示頁 theatre.json `fill_days`）：Tai「好」，上限 11 天（敦克爾克 6 天不變）。9/1→9/6→9/17 之間的集團軍群至軍逐日補推估位置。北方集團軍群、第 3、4 集團軍 9/6 圖上沒有標，9/1→9/17 相隔 16 天，不補。
- **展示頁兩個錯誤**（`demos/battle-v2.5/app.js`，敦克爾克也受影響）：0d274902 加的一行 `//` 註解把同一行的內插位置計算註解掉，前後兩天都有位置的部隊在兩天之間沒有座標（不畫）；補洞往回找端點時遇到補點就放棄，連續缺好幾天只補第一天。兩個都已修，敦克爾克每日部隊數加總 592→738。
- **主權底圖依日期切換**（Tai「1 做」）：`tools/r8_geo.py --slice`；9/1–10/5 用 1939-09-01 切片，10/6 起用 1939-10-06 切片（manifest change：polish-republic 止、german-military-administration-poland〔not_sovereign，畫面歸 axis〕、蘇聯新範圍）。
- **推導的控制範圍**（Tai「2 放寬」）：允許用全戰區圖（Kennedy 7、9、10）與文字位置的集團軍群至軍、裝甲師位置推算；部隊 30 公里內歸該方（計算前定），逐日累積，整片斜線、只表示大致範圍；文字推定前線不用。蘇軍沒有位置，9/17–10/5 東波蘭仍是波方底色。設定在 theatre.json `control`（`base: landc`、`allow_coarse`、`all_schematic`、`text_lines: false`）。
- **全戰區圖分區對位**（Tai 核可規則：最近 8 點仿射、控制點全用、留一 95 百分位 ≤ 15 km、凸包外不用、不過不調）：USMA 06 23.33 km、USMA 07 23.37 km、Kennedy 8 27.59 km，**全未過，不用**（`tools/battles/georef_local.py`，結果 `digitized/*.local.json`）。誤差來自底圖本身（06、07 最差的城鎮相同：Puławy 31、Tomaszów Mazowiecki 27、Dęblin 25 km），重讀控制點無效，未花讀圖費用。
- **USMA 06、07 部隊框的日期**：下載原圖（公有領域）看過，圖例與圖題都沒寫明；框是進軍箭頭的名牌，不是同一天的位置（例：06 把 SOUTH／RUNDSTEDT 畫在 Oppeln，Kennedy p. 101 寫南方集團軍群 9/13 已移到 Kielce）。因為配準未過，這兩張圖本來就不用；日期問題列待 Tai 知悉，不套「最後一天」。
- **波方來源**：現有 IPN 兩篇、Piątkowski 1943（流亡政府）皆 B 級文字；PSZ 第一卷無合法線上全文，WBH 期刊站方擋抓取（11-13 決定不繞）。波蘭數位圖書館（Polona 等）尚未搜尋，要花費用，待 Tai 決定。

### 第 4 航空隊「Polen: Lagekarte 4」疊圖（Tai 2026-11-26「依照建議執行」）

- **來源**：ЦАМО ф. 500 оп. 12452，第 4 航空隊檔案，germandocsinrussia.org（node 2648 起）。每日一張透明疊圖，畫地面部隊（師、軍、集團軍旗標、被圍波軍），圖底註「Aufzulegen auf: P. Uebersichtskarte 1:1.000.000 Ostblatt」。日期：д.354 9/6–9、363 9/8、365 9/9、373 9/13、374 9/14、379 9/15 01 時、384 9/15 23 時、389 9/16、393 9/17、397 9/18–19、400 9/18、401 9/19、403 9/20、405 9/21（有紅軍各師）、406 9/22、411 9/24、413 9/25。д.366–369（約 9/10–12）網站上沒有。
- **對位規則（計算前定好，不得事後調整）**：
  1. 控制點只用疊圖上畫出的城鎮標記（圓圈或城市輪廓）的中心；只有文字、沒有標記的不用；邊界虛線不用。
  2. 座標取 osm-places.json 的 `cp:` 查詢第一筆。
  3. 整張圖一組仿射（經、緯度各 3 係數），每張疊圖各自計算。
  4. 誤差：留一法，95 百分位 ≤ 15 公里（全戰區圖門檻），控制點少於 5 個不算。
  5. 過了才讀部隊標註；只換算落在控制點凸包內的標註，凸包外不用。
  6. 精度＝留一 95 百分位＋標註位置誤差 5 公里；結果不論過不過都照實寫出，不過就不用，不換模型、不加減控制點。
  7. 先試 д.389（9/16）一張，由主 session 量像素（不開讀圖 session）；過了再報讀圖費用給 Tai。
- **試算結果（д.389，9/16）：未過，不用。** 控制點 5 個（Breslau 圓圈、Warschau 輪廓、Luck 圓圈、Wilna 輪廓、Wien 輪廓；zoom 8 像素 261,1633／911,1300／1673,1623／1511,571／152,2419；座標 osm-places `cp:` 第一筆，本輪新查 cp:Wien、cp:Wilno、cp:Luck）。留一誤差 Breslau 31.1、Warsaw 12.3、Luck 74.8、Wilno 45.9、Wien 54.9 km，95 百分位 70.8 km（門檻 15）；五點全用的擬合殘差也有 8–18 km，表示手畫的城鎮標記本身就不準（只是讓人對齊底圖的大略記號），不是控制點太少的問題。依規則不讀其他疊圖、不花讀圖費用。這批疊圖的師號與文字（如 9/16「Tle. v. etwa 14 Div. u. 3 K. Br.」被圍於華沙西方、9/21 紅軍各師）可作為文字線索的參考，但不能當位置。

### 蘇軍資料（Tai 2026-11-26「好」：先據點易手入控制範圍，再搜蘇方來源）

- **據點易手算進推導範圍**：theatre.json `control.sites: true`；有出處日期的易手紀錄，當天起據點 30 公里內歸新控制方（與部隊同半徑）。蘇方只有 Lwów 9/21（Kennedy p. 118）；Grodno 無日期不用。app.js 新增第三方累積範圍（`UM.tacc`），敦克爾克沒設 `sites`，重匯輸出逐檔不變。匯入程式排除 `digitized/*.local.json`（georef_local 報告，原本會讓匯入當掉）。
- **搜尋結果**（約 5 萬 token，未花模型費用）：
  - **可用候選**：Отчет штаба БОВО «О работе штабов корпусов и армий Белорусского фронта за период проведения операции в Западной Белоруссии», 16.11.1939（РГВА ф. 37977 оп. 1 д. 408 л. 6–48，原件），收於文件集《Накануне. Западный особый военный округ (конец 1939 г. – 1941 г.)》（ISBN 978-985-6372-51-6）pp. 27–45；istmat.org 有 PDF（19 頁，有文字層）。內容以參謀工作檢討為主，夾有少量帶日期的部隊位置（如某師「до 22.9 находилась」某地、各軍 20.9、26.9 的改隸）。評等與來源家族待 Tai 定。
  - **無用**：INSLAV 2011《Западная Белоруссия и Западная Украина в 1939–1941 гг.》（11-18 的 ru-inslav 候選）內容是蘇維埃化，不是作戰，所以沒有產出。
  - **擋住，未繞**：俄羅斯總統圖書館 prlib.ru 有 РГВА 地圖「Position of units of the Byelorussian and Ukrainian fronts by 10 pm on October 4, 1939」與兩方面軍展開圖（目錄見 section 1323466），2026-11-26 回 429。
  - **逾時**：Zielona Góra 大學數位圖書館一份以紅軍作戰文件寫成的波蘭研究摘要（zbc.uz.zgora.pl Content/83627），連線逾時。
- **抄錄結果（Tai 2026-11-26「依據建議執行」）**：來源加入 sources.json `ru-bovo-report-1939-11-16`（A，家族 `ru-rgva-belfront-1939`）；原文經 battle_run fetch 存入 ~/wl-source-cache（67,626 字元）。名冊沒有蘇軍軍、師級，battle_run 的缺口規劃用不上，改用同樣做法的單檔版：Python 預篩（日期＋部隊縮寫，9 段 8,104 字元）→ 一次 `claude -p`（Sonnet，不給工具，$0.03）→ 引文逐字核對。staging `out/su-bovo.json`。
  - 只抄到 2 筆，都在同一句（引文逐字）：11 軍團作戰處報稱 22 тбр「к исходу 20.9. она сосредоточилась в Лида」，報告說這不實，「она до 22.9. находилась в Вильно」。可用的只有後者，但只寫「到 9/22 為止」在維爾紐斯，沒有起日；能否當 9/20–9/22 的位置屬解讀，待 Tai 決定，未併入。
  - 這份報告以參謀工作檢討為主，部隊位置極少，蘇軍位置的缺口基本沒有改善。
  - prlib.ru 2026-11-26 稍後重試仍是 429，未繞。
  - Tai 2026-11-26 選 (c)：22 тбр 那筆不上圖、不併入，只記在 gaps.json（`unit:su-22-tbr`，kind `date_unstated`，附逐字引文）。
