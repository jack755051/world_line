# shanghai_1937 決定紀錄

格式照 `demos/battle-v2.5/DATA-WORKFLOW.md` 第 6 節（G8，Tai 2026-11-30）：每筆附編號、日期、原話、內容、影響哪些檔案；只新增不刪改，改決定就新增一筆並註明取代哪一筆。來源規則寫在 `docs/source-rules.md`，這裡只引用條號。

## 搬自已退役的建置程式（2026-11-30）

G1（Tai 2026-11-30「選Ａ」）：seed 是唯一的資料來源，建置程式退役。這些程式已無法重跑（seed 格式改過、需要的原文不在 `.dev/`），所以沒有比對輸出，直接刪除；程式碼留在 git 歷史（刪除前最後一版：commit `185a2519`）。
下面逐字照抄程式裡的說明與決定相關註解。文中的「主管」照原文保留，它指誰沒有另外查證。日期與原話照原文，沒有另外查證。這些決定的結果已經在 seed 裡（各筆的 note、`battle.config.json`、`gaps.json`）。

### D-001　shanghai_1937_dbconfig.py

- 日期：2026-11-13
- 原話：見下方逐字摘錄（搬自程式，非直接取自 Tai）
- 影響的檔案：見說明

程式說明：

```
shanghai_1937：寫庫用設定寫入 battle.config.json "db"（write_battle_sql.py 讀）。陣營→政權：axis＝大日本帝國、allied＝中華民國（國民政府）。
用法：python3 -I tools/battles/builders/shanghai_1937_dbconfig.py shanghai_1937（可重跑）
```

決定相關的程式行：

```
L12: "note": "寫庫前準備（主管 2026-11-13 21:24）：只做 dry-run，實寫待 Tai 另行同意"}
```

### D-002　shanghai_1937_frus.py

- 日期：2026-11-13
- 原話：見下方逐字摘錄（搬自程式，非直接取自 Tai）
- 影響的檔案：見說明

程式說明：

```
shanghai_1937：新增獨立於 tw-roc 的來源家族 us-frus（美國國務院《Foreign Relations of the United States, 1937, The Far East》公開電報），
並把本輪（2026-11-13 主管 20:56「找中方資料」）查過但不可用／受阻的來源記成 gaps。
- 只用 history.state.gov 公開單篇文件頁（不登入、不繞過）；評 B：美國駐滬總領事 Gauss 同時代電報，戰況多據外國軍事觀察員，屬第三方紀錄、非參戰方檔案。
- 寫 battle.config.json（texts.readable／cite、sourceFamilies.map／frusNote）、sources.json、gaps.json（只追加、以 target 去重）。
用法：python3 -I tools/battles/builders/shanghai_1937_frus.py shanghai_1937（可重跑；之後跑 fetch_readable、r356、r4＋build_r4、五項檢查）
```

決定相關的程式行：

```
L30: c["sourceFamilies"]["frusNote"] = "us-frus（2026-11-13 主管 20:56 找中方獨立來源）：美國國務院 FRUS 公開電報，與 tw-roc（中華民國官方／國史館脈絡）及日方家族文本獨立；評 B。"
L33: ("source:國史館 drnh.gov.tw／ahonline.drnh.gov.tw", "source_unreachable", "2026-11-13 約 21:00 由 Tai 的 Mac 與 box 重試皆逾時（HTTP 000，15 秒）；未繞過"),
```

### D-003　shanghai_1937_gaps.py

- 日期：程式內未載
- 原話：見下方逐字摘錄（搬自程式，非直接取自 Tai）
- 影響的檔案：見說明

程式說明：

```
shanghai_1937 gaps.json（只追加，不刪；以 target 去重）的建置腳本。
用法：python3 -I tools/battles/builders/shanghai_1937_gaps.py shanghai_1937
```

決定相關的程式行：

```
L19: ("source:family-independence", "decision_needed", "tw-roc 族內（國史館館刊 2 文、國防部期刊 1 文）是否拆成兩族待主管裁示；目前保守合一，中方內部不互證"),
```

### D-004　shanghai_1937_jacar2.py

- 日期：2026-11-13
- 原話：見下方逐字摘錄（搬自程式，非直接取自 Tai）
- 影響的檔案：見說明

程式說明：

```
shanghai_1937：把兩件 JACAR 戰鬥詳報（C11111926900、C11111935000）加入 battle.config.json（texts.readable／cite、sourceFamilies.map）與 sources.json。
依主管 2026-11-13 20:56（Tai 恢復淞滬）。只引 JACAR 目錄頁「内容」欄翻刻文字；家族 jp-jacar，評 A（同既有 JACAR 條目）。
用法：python3 -I tools/battles/builders/shanghai_1937_jacar2.py shanghai_1937（可重跑；之後跑 fetch_readable、r356、verify_quotes、crosscheck、mark_fields）
```

### D-005　shanghai_1937_maps.py

- 日期：2026-11-13
- 原話：見下方逐字摘錄（搬自程式，非直接取自 Tai）
- 影響的檔案：見說明

程式說明：

```
shanghai_1937 地圖目錄（map-catalog.json）與 maps/SHA256SUMS.txt 的建置腳本。
用法：python3 -I tools/battles/builders/shanghai_1937_maps.py shanghai_1937（可重跑；數值由 digitized/<mapKey>.json（georef.py 輸出）讀入）
```

決定相關的程式行：

```
L38: "rule": "留一法 95 百分位 ≤ 2 km 才可取部隊位置／前線頂點；未過者僅供參考。圖檔不進版控，只留 maps/SHA256SUMS.txt；控制點排除理由須在看殘差前定好，看過殘差後才排除任何一點者整張圖僅參考（主管 2026-11-13 15:33，tools/battles/georef.py 強制）",
```

### D-006　shanghai_1937_r1r7.py

- 日期：2026-11-13
- 原話：見下方逐字摘錄（搬自程式，非直接取自 Tai）
- 影響的檔案：見說明

程式說明：

```
shanghai_1937 R1 部隊名冊與 R7 指揮官／待補人物的建置腳本（引文經 tools/battles/citelib.py 逐字定位；JM-179 引文照掃描 OCR 原樣）。
用法：python3 -I tools/battles/builders/shanghai_1937_r1r7.py shanghai_1937（可重跑；重跑後須再跑 verify_quotes／crosscheck／mark_fields --apply）
中文名：每筆 field_sources.nameZh 記出處——source-text＝取自所引中文 A/B 出處原文用字（nameZhStatus=from-source，未經人工審訂）；
executor-translation＝執行者譯名（不給 nameZhStatus，由 mark_fields 標 unreviewed）。一律繁體。
```

決定相關的程式行：

```
L15: JD = _C.short("jacar-c11111935000")  # 主管 2026-11-13 20:56
L64: units[-1]["startUncertain"] = "OCR 讀值不確定：JM-179 原文「landed on the ]Jth」之「]Jth」讀作 13th 未經人工核對原掃描（主管 2026-11-13 16:14 Q5：欄位留空，11/13 只作候選）"
```

### D-007　shanghai_1937_r356.py

- 日期：2026-11-13
- 原話：見下方逐字摘錄（搬自程式，非直接取自 Tai）
- 影響的檔案：見說明

程式說明：

```
shanghai_1937 R3 部隊位置（文字）／R5 交戰／R6 地點控制的建置腳本（引文經 tools/battles/citelib.py 逐字定位；JM-179 引文照掃描 OCR 原樣）。
用法：python3 -I tools/battles/builders/shanghai_1937_r356.py shanghai_1937（可重跑；重跑後須再跑 verify_quotes／crosscheck／mark_fields --apply）
地點只給出處地名＋OSM 編號（優先 admin_centre／label 之 place 節點，依 georef.config.json lonlatRule），不含座標；
三張已配準的圖（jm179-map1、mnd2017-fig4、fig5）全未過 2 km 門檻，R3 全部為文字出處。
```

決定相關的程式行：

```
L15: # 主管 2026-11-13 20:56：兩件 JACAR 戰鬥詳報（歩34 大場鎮、歩38 滸浦鎮），只引「内容」欄
L19: # 主管 2026-11-13 20:56：獨立於 tw-roc 的 us-frus（FRUS 1937 美國駐滬總領事電報，B）
L33: OCRQ = "OCR 讀值不確定：JM-179 原文「landed on the ]Jth」之「]Jth」讀作 13th 未經人工核對原掃描（主管 2026-11-13 16:14 Q5：欄位留空，11/13 只作候選）"
L121: dnote="出處只到「十月下旬」（JACAR「同月下旬」）；主管 2026-11-13 16:14 Q6：精度記十月下旬，10/26 只作候選，不再找來源；JACAR C11111926900（歩34 戦闘詳報）：10/25 正午奪取敵主陣地、10/27 壓迫至蘇州河，「大場鎮攻略」未明載日，10/25 與 10/26 皆只作候選；FRUS 10/27 正午電「yesterday morning」攻占大場＝10/26（第三方電報，B）——依 Q6 欄位不改，待主管裁示",
L131: # 主管裁示的逐筆覆寫（battle.config.json rulings.*.overrides，由 shanghai_1937_rulings.py 寫入）：set 值為 None 表示刪除該欄
```

### D-008　shanghai_1937_r4.py

- 日期：2026-11-13
- 原話：見下方逐字摘錄（搬自程式，非直接取自 Tai）
- 影響的檔案：見說明

程式說明：

```
shanghai_1937 R4 文字頂點（r4-text-vertices.json）與 battle.config r4 設定的建置腳本（引文經 tools/battles/citelib.py 逐字定位）。
用法：python3 -I tools/battles/builders/shanghai_1937_r4.py shanghai_1937；之後 python3 -I tools/battles/build_r4.py shanghai_1937
頂點座標：osm-places.json 的 admin_centre／label place 節點（依 georef.config.json lonlatRule＋Amendment），否則該筆結果須為 place 類；河流、車站、村宅級地名不作頂點。
```

決定相關的程式行：

```
L14: F590 = _C.short("frus1937v03-d590")  # 主管 2026-11-13 20:56：us-frus（B）
```

### D-009　shanghai_1937_rulings.py

- 日期：2026-11-13
- 原話：見下方逐字摘錄（搬自程式，非直接取自 Tai）
- 影響的檔案：見說明

程式說明：

```
shanghai_1937 主管裁示（2026-11-13 16:14）寫入 battle.config.json "rulings"。
用法：python3 -I tools/battles/builders/shanghai_1937_rulings.py shanghai_1937（可重跑）
```

決定相關的程式行：

```
L25: "dateNote": "主管 2026-11-13 21:24 (a)：日期改記 10/26，唯一出處 FRUS 1937 Vol. III Doc. 698（10/27 正午電「yesterday morning」攻占大場），JACAR 只到「十月下旬」（同月下旬）、歩34 戦闘詳報未載鎮陷落日 → 待查證、單一來源；原精度「十月下旬」保留於 dateRange",
L26: "confidenceRuling": {"basisFamilies": ["us-frus"], "why": "日期只由 FRUS 支持（主管 2026-11-13 21:24 (a)）"}}},
L28: "set": {"conflict": "止日：FRUS 1937 Vol. III Doc. 709（11/1 電）稱 30 日夜守軍被逐、300 人退入英軍防線 → 10/30；su2015 未載止日，與通說不一。依主管 2026-11-13 21:24 (b)：10/30 只作候選（endCandidate），period.end 留空"}}]}}
```

## 退役的建置程式（全部）

`shanghai_1937_dbconfig.py`, `shanghai_1937_frus.py`, `shanghai_1937_gaps.py`, `shanghai_1937_jacar2.py`, `shanghai_1937_maps.py`, `shanghai_1937_name.py`, `shanghai_1937_r1r7.py`, `shanghai_1937_r356.py`, `shanghai_1937_r4.py`, `shanghai_1937_rulings.py`


### D-010　階段 phases.json 建立、轉錄本等級改 B（2026-12-01）

- 日期：2026-12-01
- Tai 原話：「依照建議」（同日先後回覆「好」「依照建議」「依照建議」）
- 決定：
  - 主期只到第 4 段（11/12），第 5 段「中國軍全線西撤」沒有出處，記缺口（Tai 2026-12-01 選 (a)）；第 3 段拿掉一筆引文（原文 OCR 作「金出衛城」，引文改正了錯字）。由 `tools/battles/convert_phases.py` 轉換（G3：階段由戰役資料夾持有，`data/campaigns/` 之後改由它產生）。
  - 沒過 §2b 的引文用 `tools/battles/requote.py` 從原文摘逐字片段（原引文留在 `originalQuote`）；逐筆對照在 staging 的 `*-requote.md`。
  - HyperWar 上的轉錄本照 `source-rules.md` §2「轉錄本記 B」記 B，登記進全專案來源登記簿（`data/source-registry.jsonl`）。
- 影響：`phases.json`（新建）、`data/source-registry.jsonl`、`merge-log.jsonl`。

合併：c-24180ef4d0e0 收　（2026-12-01-text-phases-02.json：phases.json shanghai_1937_p1）
合併：c-c5c8d4ff41fc 收　（2026-12-01-text-phases-02.json：phases.json shanghai_1937_p2）
合併：c-73d05212eb77 收　（2026-12-01-text-phases-02.json：phases.json shanghai_1937_p3）
合併：c-e73947e0a2d8 收　（2026-12-01-text-phases-02.json：phases.json shanghai_1937_p4）


### D-011　關鍵時刻（2026-12-01）

- 日期：2026-12-01
- Tai 原話：「繼續」後，Tai 2026-12-01 在選單中勾選（每場 4 個）
- 決定：上線標準的關鍵日＝階段起訖（phases.json）＋下列關鍵時刻（Q3、design R6）。出處指向 seed 既有紀錄，可信程度照 crosscheck 判定。上線前另做截圖確認（Q15）。
- 影響：`checks/launch-check.json`（關鍵日）。

關鍵時刻：1937-08-23　日軍吳淞登陸（出處：r6-site-control.json 呉淞 1937-08-23（易手→axis）；r5-engagements.json 吳淞至瀏河鎮間反登陸作戰）
關鍵時刻：1937-10-26　大場鎮、閘北失守（出處：r6-site-control.json 大場鎮 1937-10-26（待查證 B）、閘北 1937-10-26（已查證 B）；r5-engagements.json 閘北八百壯士）
關鍵時刻：1937-11-05　杭州灣登陸（出處：r6-site-control.json 金山衛 1937-11-05（易手→axis）；r5-engagements.json 杭州灣北岸反登陸作戰）
關鍵時刻：1937-11-11　南市失守（出處：r6-site-control.json 上海南市 1937-11-11（易手→axis））


### D-012　示意圖形 schematic.json 建立（2026-12-01）

- 日期：2026-12-01
- Tai 原話：「繼續」（三項照建議）
- 決定：由 data/campaigns/shanghai_1937.json 的 attack_arrows 轉換；方依名冊（上海派遣軍、第十軍皆 axis）。第十軍杭州灣登陸箭頭不收：唯一引文原文 OCR 作「金出衛城」比對不到，拿掉就沒有出處（§6b E3 要掛在有出處的敘述上），等找到其他版本再補。

合併：c-8f13230729b8 收　（schematic.json ["shanghai_1937_p2_arrow1"]）
合併：c-313588f7e94a 收　（schematic.json ["shanghai_1937_p2_arrow2"]）
合併：c-53b505c02c81 不收　（schematic.json ["shanghai_1937_p4_arrow1"]）


### D-013　DATA-REQUESTS 對照與裁示紀錄（照抄原 `DATA-REQUESTS-crosswalk.md`，2026-12-01）

- 日期：2026-12-01（搬移日；內容是原檔記錄當時的裁示）
- Tai 原話：「繼續」（(c) 照建議：筆記併進 decisions.md／PLAN.md，抄完刪原檔）
- 說明：下面是原檔全文照抄，只把標題降兩級；內容沒有改寫。原檔已刪除（G2、G8）。

### DATA-REQUESTS 對照與裁示紀錄（淞滬 1937）

對照：展示 worktree `demos/battle-v2.5/DATA-REQUESTS.md` 淞滬一節（唯讀）與主管 2026-11-13 14:58 指示、15:33 裁示。有出入時以本檔為準。

#### 與需求清單不同之處（以本檔為準）

| 項目 | DATA-REQUESTS 原寫 | 本專案執行 | 依據 |
|---|---|---|---|
| 主期 | 結束日 11/26 | 1937-08-13 至 11-26 | 主管 14:58 |
| 疆界切片 | 未明定 | 8/13 ＋ 主權資料實際有變的日期 | 主管 14:58 |
| 來源等級 | A／B | A／B 才當戰役事實；C 只當候選；單一來源降一級，降到 C 不當事實 | 主管 14:03 |
| 獨立來源 | 未定 | 依來源家族（`battle.config.json`）；至少一個中方、一個日方家族 | 主管 14:58 |
| R2 地圖 | 「請確認有沒有可引用的圖」 | JM-179 Map No. 1；mnd2017 轉載蔣緯國附圖 6 張；逐張配準，P95 ≤ 2 km 才可用 | 主管 12:05、15:33 |
| 控制點排除 | 未定 | 理由須在看殘差前確定；看殘差後才捨棄 → 整張僅參考（georef.py 強制） | 主管 15:33 |
| R4 頂點 | 蘇州河防線、吳福線、錫澄線 | 有圖過門檻才取圖上頂點；否則文字頂點（推估） | PLAN §2 |
| R7 | 從 leaders 中提到淞滬的 8 檔對人物 | 同；缺者列清單，本輪不補 | 主管 14:58 |
| 舊考證檔 | 部分當來源 | 只當候選線索 | 主管 14:58 |
| 工具 | 展示頁 tools | 只用主專案 `tools/battles/`；本資料夾只放設定 | 主管 14:58 |
| 中文名 | 未定 | 保留繁體；出處記 `field_sources.nameZh` | 主管 14:58 |

#### 來源取得紀錄
- 國防部史政編譯局《抗日戰史》淞滬各冊：無合法線上全文 → gaps；mnd2017 有轉引（表三、表四與戰況敘述）。
- 戦史叢書 086：NIDS 只公開目次 → gaps；以 JACAR 防衛研究所藏原始檔案（目錄頁「内容」欄翻刻）作日方 A 級家族。
- Harmsen《Shanghai 1937》：商業書，無全文 → 不用。
- Hsu Long-hsuen, *History of the Sino-Japanese War*：無可取得全文 → gaps。
- JACAR 影像檢視器（地圖影像）：需互動檢視器，不抓。


### D-014　線上史料改道：進度與裁示（照抄原 `ONLINE-SOURCES-PROGRESS.md`，2026-12-01）

- 日期：2026-12-01（搬移日；內容是原檔記錄當時的裁示）
- Tai 原話：「繼續」（(c) 照建議：筆記併進 decisions.md／PLAN.md，抄完刪原檔）
- 說明：下面是原檔全文照抄，只把標題降兩級；內容沒有改寫。原檔已刪除（G2、G8）。

### 淞滬 1937 線上史料改道：進度（暫停於 2026-11-13 20:23，主管 20:22 改先做波蘭）

取代 MANUAL-SOURCES.md 的圖書館取頁路線（Tai 不拍照）。本檔只記錄已查到的線上來源與缺口；尚未改動任何 builder、資料或檢查數字（仍為 35/74/72）。

#### 已查到、可用（JACAR 目錄頁「内容」欄，jp-jacar 家族，A；尚未寫入 sources.json）
- C11111926900 歩兵第34連隊 大場鎮附近戦闘詳報「戦闘及戦闘成果ノ概要」：十月二十五日「同日正午頃敵ノ主陣地ヲ奪取シタリ」、「二十七日蘇州河ニ敵ヲ圧迫セリ」。未明載大場鎮陷落日 → 大場仍維持「十月下旬」裁示（10/25、10/26 皆為候選）。
- C11111935000 歩兵第38連隊 滸浦鎮附近戦闘詳報第1号（11/14–15）：情報「佐々木支隊ハ本十三日重藤兵団ニ続イテ上陸シ」。支持重藤兵團、佐佐木支隊 11/13（或之前）登陸，但未出現「白茆口」地名，且同段轉錄作「十二月十三日夜徐六経口沖ニ着」（月份與標題 11/14–15 矛盾）→ 白茆口日期仍留空，11/13 候選加此 A 級旁證。
- 其他可引內容欄：C11111751300／C11111967600（第9師団作戦経過 第2章）、C11111803500（歩68 I 大場鎮）、C11111812400（歩68 III 大場鎮）、C11111855500/855600（独立攻城重砲兵第2大隊 11/10–15、上軍作命甲第172号）、C11111920500（中支方面地上作戦経過 目次，含「第十六師団、重藤支隊ノ白茆口上陸」章名）。
- 限制：JACAR 内容欄只轉錄約 300 字；全文需看影像（未做 OCR）。

#### 缺口（不繞過）
- NIDS 戦史叢書 086 全文（SoshoView?kanno=086）：「メンテナンス中」並有 JS 指紋反機器人腳本。
- 國史館 www.drnh.gov.tw、ahonline.drnh.gov.tw：2026-11-13 約 20:20 連線逾時（HTTP 000／504）。事略稿本 40 補編無線上 PDF。
- 中研院 MHDB（近代史全文資料庫，含中華民國史事日誌）：需帳號登入。
- 近史所檔案館 archives.sinica.edu.tw：可連線，但館藏以外交／經濟檔為主，未完成檢索即暫停。
- JACAR 中方鹵獲文件：檢索未找到淞滬戰役的中方命令譯文。
- 結論（暫停時）：尚無獨立於 tw-roc 的中方 A/B 家族；中方事實維持 B→C。

#### 剩餘工作
1. 將上列 JACAR 條目加入 config texts.readable/cite 與 sources.json（jp-jacar，A），fetch_readable 抓取。
2. builders 加引文與日期旁證；gaps builder 追加上列缺口。
3. 重跑 verify_quotes / crosscheck / mark_fields，對照 35/74/72。
4. MANUAL-SOURCES.md 以補丁標作廢並指向本檔（已加作廢註記）。

成本：此輪 claude -p $0；淞滬累計 $1.76（上限 $15）。

#### 恢復（2026-11-13 20:56 主管／Tai：找資料；不寫庫）
- JACAR C11111926900、C11111935000 以 builder `tools/battles/builders/shanghai_1937_jacar2.py` 加入（jp-jacar，A），引文加在大場鎮（R5／R6）與白茆口候選旁證（R3／R5／R6）、重藤支隊（R1）；五項檢查重跑後仍為 35/74/72（同屬 jp-jacar 家族，且所掛紀錄原本已是多家族或同家族）。commit b220a68。
- 新獨立家族 **us-frus**（評 B）：美國國務院 FRUS 1937 The Far East 公開單篇文件頁，builder `tools/battles/builders/shanghai_1937_frus.py`。
  - Vol. III Doc. 590（9/14 電）：羅店—北站線 → R4 cn-front-1937-09-14。
  - Vol. III Doc. 698（10/27 電）：前夜攻占大場、閘北—江灣全面撤退、晨見北站日旗 → R6 閘北、R6 大場鎮、R5 閘北八百壯士。
  - Vol. III Doc. 709（11/1 電）：30 日夜閘北守軍被逐、300 人退入英軍防線 → R5 閘北八百壯士（止日只作候選 10/30，與通說不一）。
- 中方紀錄升級：R5 zhabei-800、R6 閘北 由 C（tw-roc 單一來源降級）→ B 已查證；R4 9/14 國軍守勢線 C → B（前線仍為推估、待查證）。日方 R6 大場鎮 → A 已查證（日期欄依 Q6 不改；FRUS 指 10/26，待主管裁示）。
- 檢查：已查證 38、單一來源 70、單一且只有 B（降 C）69（原 35/74/72）；引文 261 筆全 verbatim。
- 缺口（gaps.json，tool=shanghai_1937_frus.py，9 筆）：國史館逾時、二檔館連不上且彙編無公開全文、國防部史政站連不上且屬 tw-roc、近史所 2015 何智霖／蘇聖雄 PDF 屬 tw-roc、MHDB 需登入、nlpi《共赴國難》為 C、臺灣記憶未見淞滬中方紀錄、CNKI 需登入、FRUS 未載中方番號／指揮官／吳興。
- 仍無：中方 R1 部隊（26）、R7 指揮官（13）、R7 待補人物（5）的獨立家族。
- 成本：claude -p $0；淞滬累計 $1.76（上限 $15）。

#### 主管 2026-11-13 21:24 裁示與寫庫前準備（不寫庫）
- 裁示寫入 `shanghai_1937_rulings.py`（rulings["2026-11-13 21:24"]，含逐筆 overrides，由 r356 builder 套用）：
  (a) 大場鎮日期改 1937-10-26，只由 FRUS 支持 → `confidenceRuling.basisFamilies=["us-frus"]`（crosscheck.py 新支援），待查證、單一來源、有效等級 C；「十月下旬」留在 dateNote／dateRange。
  (b) 閘北八百壯士：10/30 只作 endCandidate，寫入 conflict，period.end 留空。(c) 波蘭 9/1 標籤不處理。
- 五項檢查（crosscheck 以 --apply 重寫各檔 confidence；前兩輪 b220a68／181258e 漏了 --apply，本次一併補回）：已查證 37、單一來源 71、單一且只有 B（降 C）70；引文 261 筆全 verbatim。
- 寫庫準備：`shanghai_1937_dbconfig.py`（db.sideRegimes：axis＝empire-of-japan、allied＝republic-of-china-nationalist）、`osm_coords.py`（補 20 個座標）、`write_battle_sql.py shanghai_1937`、`db_write.py shanghai_1937` dry-run（交易內 ROLLBACK；之後重數：未留下任何列）。報告見 `db/`。實寫待 Tai 另行同意。

### D-015　第十軍杭州灣登陸箭頭、第 5 段「中國軍全線西撤」補出處（2026-12-01）

- 日期：2026-12-01
- Tai 原話：「依照建議處理」（箭頭收；第 5 段摘要選 (a) 只寫有出處的部分）
- 決定：
  - 箭頭 `shanghai_1937_p4_arrow1`（金山衛 → 松江，第 4 段 11/5–11/11，方依名冊 jp-10-army）：引文改用 JACAR C11112056100 原文「五日午前三時三十分金出衛城南方予定泊地ニ投錨ヲ完了セリ」（照原文「金出衛」，不改字；是目錄本身誤植或轉錄錯字無法判斷）、mnd2017「11月5日拂曉，日軍以其第10軍在金山」「過黃埔江向松江進攻」。補回 D-012 時不收的那一支。
  - 第 5 段 `shanghai_1937_p5`（1937-11-12–1937-11-26）：起日 JM-179「12 November, the Expeditionary Army began a full-scale pursuit and」；轉進 mnd2017「下令向吳福線轉進」（原文這段沒寫日期）；19 日進抵、26 日吳興失陷用 r6 已核對的 mnd2017 引文。摘要只寫有出處的部分；data/campaigns 原摘要的「錫澄線」「無錫」在已快取來源找不到，不寫。關閉缺口 phase:shanghai_1937:5。
  - 引文全部取自已快取原文的逐字片段（§2b 核對通過），候選由一次性腳本組出，不花模型費用。

合併：c-33620dddfac8 收　（schematic.json ["shanghai_1937_p4_arrow1"]）
合併：c-fe432d211913 收　（phases.json ["shanghai_1937_p5"]）

### D-016　抄文字一輪（2026-12-01）

- 日期：2026-12-01
- Tai 原話：「好」（4 次 Sonnet，實際約 13 萬 token、0.60 美元；寫入自動合併 2 筆與查無 50；修改先收來源都已登記的 3 筆）
- 決定：`battle_run run` 4 次（sh-1～sh-4）：58 個缺口抄到 8 筆、查無 50（寫進 gaps.json）。自動合併：jp-10-army 1937-11-08 得勝口（mnd2017）、jp-shigeto-det 1937-11-13 Paimaokou（JM-70）。修改收 3 筆：白茆口登陸、蘇州河交戰、第十軍司令官柳川平助加引文。第三戰區馮玉祥、顧祝同兩筆用到未登記的 lin2016-nccu，等登記決定後再合併。白茆口 11/13 易手一筆缺 place，退件。

合併：c-df54f330a3ae 收　（r5-engagements.json ["baimao-landing"]）
合併：c-0b64fd8c2f90 收　（r5-engagements.json ["suzhou-creek"]）
合併：c-2b3e7bb34140 收　（r7-commanders.json ["jp-10-army", "Heisuke Yanagawa"]）

### D-017　登記 lin2016-nccu（2026-12-01）

- 日期：2026-12-01
- Tai 原話：「好」
- 決定：林桶法〈淞滬會戰期間的決策與指揮權之問題〉，《政大歷史學報》第 45 期（2016 年 5 月），頁 165–192（取自原文首頁）登記為 B、家族 tw-roc（Tai 2026-11-18 裁示）。登記後合併 D-016 擱著的兩筆（第三戰區馮玉祥、顧祝同加引文）。

合併：c-efb309e763d8 收　（source-registry ["lin2016-nccu"]）
合併：c-d6f123967964 收　（r7-commanders.json ["cn-3rd-war-zone", "fengyuxiang"]）
合併：c-904a85554bfa 收　（r7-commanders.json ["cn-3rd-war-zone", "guzhutong"]）
