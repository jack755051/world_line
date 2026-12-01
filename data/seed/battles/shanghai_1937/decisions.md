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
