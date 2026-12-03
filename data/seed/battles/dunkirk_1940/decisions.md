# dunkirk_1940 決定紀錄

格式照 `demos/battle-v2.5/DATA-WORKFLOW.md` 第 6 節（G8，Tai 2026-11-30）：每筆附編號、日期、原話、內容、影響哪些檔案；只新增不刪改，改決定就新增一筆並註明取代哪一筆。來源規則寫在 `docs/source-rules.md`，這裡只引用條號。

## 搬自已退役的建置程式（2026-11-30）

G1（Tai 2026-11-30「選Ａ」）：seed 是唯一的資料來源，建置程式退役。這些程式已無法重跑（seed 格式改過、需要的原文不在 `.dev/`），所以沒有比對輸出，直接刪除；程式碼留在 git 歷史（刪除前最後一版：commit `185a2519`）。
下面逐字照抄程式裡的說明與決定相關註解。文中的「主管」照原文保留，它指誰沒有另外查證。日期與原話照原文，沒有另外查證。這些決定的結果已經在 seed 裡（各筆的 note、`battle.config.json`、`gaps.json`）。

### D-001　dunkirk_1940_gaps_arrows.py

- 日期：2026-11-13
- 原話：見下方逐字摘錄（搬自程式，非直接取自 Tai）
- 影響的檔案：見說明

程式說明：

```
dunkirk_1940：前端靜態 JSON 的進攻箭頭沒有通過驗證的 A/B 引文，依主管 2026-11-13 20:54「不寫庫，記成 gap」寫入 gaps.json。
只追加、以 target 去重；不改靜態 JSON、不寫資料庫。
用法：python3 -I tools/battles/builders/dunkirk_1940_gaps_arrows.py dunkirk_1940
```

決定相關的程式行：

```
L18: "note": f"P{p.get('phase')} 進攻箭頭 {p.get('from')} → {p.get('to')}（{p.get('unit') or '—'}）沒有通過驗證的 A/B 引文；依主管 2026-11-13 20:54 不寫入資料庫，只標待查證缺口",
```

### D-002　dunkirk_1940_gaps_bios.py

- 日期：2026-11-13
- 原話：見下方逐字摘錄（搬自程式，非直接取自 Tai）
- 影響的檔案：見說明

程式說明：

```
dunkirk_1940：r7-missing-people 的 22 位指揮官尚無生平主檔，依主管 2026-11-13 20:44（Tai 20:43 同意寫庫）「不補，只標 gap」寫入 gaps.json。
只追加、以 target 去重；不改 r7 檔、不建生平。
用法：python3 -I tools/battles/builders/dunkirk_1940_gaps_bios.py dunkirk_1940
```

決定相關的程式行：

```
L18: "note": f"{p['name']}（{p.get('nameZh') or '—'}，{p.get('unitKey') or '—'}）尚無 leader_bios 生平主檔；依主管 2026-11-13 20:44 不補，只標待查證缺口",
```

### D-003　dunkirk_1940/tools/patch_ellis_catalogue.py（2026-11-30 刪除）

- 日期：2026-11-13
- 原話：見下方逐字摘錄（搬自程式，非直接取自 Tai）
- 影響的檔案：`sources.json` 的 Ellis 條、`gaps.json` 的出版年條（11-13 已套用）

一次性修補，已套用過；G2 戰役資料夾不放程式，程式刪除（最後一版在 commit `9d70e7c2`）。程式說明逐字照抄：

```
Ellis 出版年：以美國國會圖書館（LoC）目錄紀錄核實 HMSO 初版（主管 2026-11-13 11:38 Q8）。

紀錄：LCCN 54001808（LoC 紀錄號 6044946），MODS https://lccn.loc.gov/54001808/mods，2026-11-13 取用：
  出版地 London；出版者 H.M. Stat. Off.；dateIssued 1953；xviii, 425 p. illus., ports., maps (part fold. col., 1 in pocket) 25 cm；附勘誤條。
HyperWar 封面頁的 1954 視為再印或轉錄差異，不採。只改 sources.json 的 ellis 條與 gaps.json 的出版年條。
```

## 退役的建置程式（全部）

`dunkirk_1940_gaps_arrows.py`, `dunkirk_1940_gaps_bios.py`


### D-004　階段 phases.json 建立、轉錄本等級改 B（2026-12-01）

- 日期：2026-12-01
- Tai 原話：「依照建議」（同日先後回覆「好」「依照建議」「依照建議」）
- 決定：
  - 主期 6 段照研究檔（Tai 2026-12-01 選「6 段（研究檔）」）＋前導期 5 段照 phase-leadin.json，用 part 區分；迄日改為含當天。由 `tools/battles/convert_phases.py` 轉換（G3：階段由戰役資料夾持有，`data/campaigns/` 之後改由它產生）。
  - 沒過 §2b 的引文用 `tools/battles/requote.py` 從原文摘逐字片段（原引文留在 `originalQuote`）；逐筆對照在 staging 的 `*-requote.md`。
  - HyperWar 上的轉錄本照 `source-rules.md` §2「轉錄本記 B」記 B，登記進全專案來源登記簿（`data/source-registry.jsonl`）。
- 影響：`phases.json`（新建）、`data/source-registry.jsonl`、`merge-log.jsonl`。

合併：c-b52277b8558b 收　（2026-12-01-source-grade-01.json：source-registry ellis-war-in-france-flanders）
合併：c-336a42819f78 收　（2026-12-01-text-phases-01-requote.json：phases.json allied-advance-belgium）
合併：c-88d59c63fe23 收　（2026-12-01-text-phases-01-requote.json：phases.json meuse-breakthrough-dutch-surrender）
合併：c-ca66ee654347 收　（2026-12-01-text-phases-01-requote.json：phases.json withdrawal-to-escaut）
合併：c-fee7685f2605 收　（2026-12-01-text-phases-01-requote.json：phases.json german-reach-channel）
合併：c-e1d722b7f37d 收　（2026-12-01-text-phases-01-requote.json：phases.json canal-line-arras-channel-ports）
合併：c-8e6813ca7e5d 收　（2026-12-01-text-phases-01-requote.json：phases.json dunkirk_1940_main_1）
合併：c-f6e34944d9b2 收　（2026-12-01-text-phases-01-requote.json：phases.json dunkirk_1940_main_2）
合併：c-18488cfd29c1 收　（2026-12-01-text-phases-01-requote.json：phases.json dunkirk_1940_main_3）
合併：c-3c1e0d9e4a31 收　（2026-12-01-text-phases-01-requote.json：phases.json dunkirk_1940_main_4）
合併：c-f734aadd0bd4 收　（2026-12-01-text-phases-01-requote.json：phases.json dunkirk_1940_main_5）
合併：c-7a4b9d6c23da 收　（2026-12-01-text-phases-01-requote.json：phases.json dunkirk_1940_main_6）


### D-005　關鍵時刻（2026-12-01）

- 日期：2026-12-01
- Tai 原話：「繼續」後，Tai 2026-12-01 在選單中勾選（每場 4 個）
- 決定：上線標準的關鍵日＝階段起訖（phases.json）＋下列關鍵時刻（Q3、design R6）。出處指向 seed 既有紀錄，可信程度照 crosscheck 判定。上線前另做截圖確認（Q15）。
- 影響：`checks/launch-check.json`（關鍵日）。

關鍵時刻：1940-05-26　加萊失守（出處：r6-site-control.json Calais 1940-05-26（易手→axis））
關鍵時刻：1940-05-28　尼烏波特戰鬥（出處：r5-engagements.json 尼烏波特戰鬥 1940-05-28）
關鍵時刻：1940-05-29　卡塞爾失守（出處：r6-site-control.json Cassel 1940-05-29（易手→axis））
關鍵時刻：1940-06-04　敦克爾克陷落（出處：r6-site-control.json Dunkirk 1940-06-04（易手→axis）；r5-engagements.json 敦克爾克法軍餘部投降（6/4））


### D-006　Ellis（HMSO 1953） HyperWar 轉錄本引文改記 B（2026-12-01）

- 日期：2026-12-01
- Tai 原話：「好」（要照規則整批改嗎？→ 好；85 筆重摘引文 → 好）
- 決定：照 `source-rules.md` §2「轉錄本記 B」（Tai 2026-11-29），seed 各檔引用 Ellis（HMSO 1953） HyperWar 轉錄本的引文由 A 改 B（`gradeNote` 記原等級）。由 `tools/battles/regrade.py` 產生修改候選；沒過 §2b 的引文用 `tools/battles/requote.py` 換成原文逐字片段（原引文留在 `originalQuote`）。修改前版本存在 `merge-log.jsonl` 的 `previous`。
- 沒改的：合併預演退件的（附錄小型大寫字母抽字斷開）照舊；`phase-leadin.json` 已由 `phases.json` 取代、`name.json` 不是合併目標；推導檔 `r4-fronts.json` 另以 `build_r4.py` 重推。
- 影響：可信程度——只靠這份來源的紀錄由已查證變待查證。上線標準檢查不受影響（B 照算）。

合併：c-ae0b51074a2b 收　（r1-units.json ["uk-bef"]）
合併：c-272c0f3a4f59 收　（r1-units.json ["uk-i-corps"]）
合併：c-5772438ec85e 收　（r1-units.json ["uk-ii-corps"]）
合併：c-fcd8339bdafe 收　（r1-units.json ["uk-iii-corps"]）
合併：c-2fc6596223c1 收　（r1-units.json ["uk-1-div"]）
合併：c-5e0eeb35419b 收　（r1-units.json ["uk-2-div"]）
合併：c-0a16306a3c45 收　（r1-units.json ["uk-3-div"]）
合併：c-c8866c0c050f 收　（r1-units.json ["uk-4-div"]）
合併：c-bb925a5b0d71 收　（r1-units.json ["uk-5-div"]）
合併：c-7577b39a6137 收　（r1-units.json ["uk-42-div"]）
合併：c-733408521012 收　（r1-units.json ["uk-44-div"]）
合併：c-b681ff7c3393 收　（r1-units.json ["uk-46-div"]）
合併：c-249ea50b237d 收　（r1-units.json ["uk-48-div"]）
合併：c-c705803d7c56 收　（r1-units.json ["uk-50-div"]）
合併：c-d0726db4f151 收　（r1-units.json ["uk-dover-command"]）
合併：c-828878fb89cf 收　（r1-units.json ["uk-fighter-command"]）
合併：c-098f32c56075 收　（r1-units.json ["uk-11-group"]）
合併：c-86b1e9d69636 收　（r1-units.json ["fr-1-gpe-armees"]）
合併：c-3a0d6dec0d0d 收　（r1-units.json ["fr-1-armee"]）
合併：c-d220d1bde4dc 收　（r1-units.json ["fr-iii-ca"]）
合併：c-10659fe62e1e 收　（r1-units.json ["fr-iv-ca"]）
合併：c-facbc6ca58f8 收　（r1-units.json ["fr-cavalry-corps"]）
合併：c-c295e36130b8 收　（r1-units.json ["fr-xvi-ca"]）
合併：c-6b83c3f18baf 收　（r1-units.json ["fr-admiral-nord"]）
合併：c-ec6035860409 收　（r1-units.json ["fr-2-dlm"]）
合併：c-440be555bbeb 收　（r1-units.json ["fr-60-di"]）
合併：c-ed4fcd39a862 收　（r1-units.json ["fr-12-di"]）
合併：c-61bb076549e2 收　（r1-units.json ["be-armee"]）
合併：c-d9a62d970257 收　（r1-units.json ["de-hgr-a"]）
合併：c-2f7a6394fe30 收　（r1-units.json ["de-hgr-b"]）
合併：c-121a35bb8a03 收　（r1-units.json ["de-4-armee"]）
合併：c-a67e3c3d541a 收　（r1-units.json ["de-6-armee"]）
合併：c-896e89262bb0 收　（r1-units.json ["de-18-armee"]）
合併：c-606603ab5ab0 收　（r1-units.json ["de-kleist-gr"]）
合併：c-8331206ba79a 收　（r1-units.json ["de-hoth-gr"]）
合併：c-e28bf59885ac 收　（r1-units.json ["de-xix-ak"]）
合併：c-343c6e0d3247 收　（r1-units.json ["de-xxxxi-ak"]）
合併：c-4019be4d1443 收　（r1-units.json ["de-xxxix-ak"]）
合併：c-1b7ed7672b55 收　（r1-units.json ["de-xvi-ak"]）
合併：c-e0520f14f569 收　（r1-units.json ["de-ix-ak"]）
合併：c-de79dcd95f53 收　（r1-units.json ["de-x-ak"]）
合併：c-d0878c5d8187 收　（r1-units.json ["de-xiv-ak"]）
合併：c-0996bb44d94a 收　（r1-units.json ["de-xxvi-ak"]）
合併：c-8de5d843644e 收　（r1-units.json ["de-14-id"]）
合併：c-04cd0d01f6db 收　（r1-units.json ["de-18-id"]）
合併：c-0e17d1950ee2 收　（r1-units.json ["de-56-id"]）
合併：c-5f2c3d5f87c8 收　（r1-units.json ["de-216-id"]）
合併：c-a9c3051d521d 收　（r1-units.json ["de-254-id"]）
合併：c-a33aaee85f18 收　（r1-units.json ["de-256-id"]）
合併：c-632080c863c0 收　（r1-units.json ["de-61-id"]）
合併：c-30d1dff45b11 收　（r1-units.json ["de-3-pzdiv"]）
合併：c-bb2c221eb5b5 收　（r1-units.json ["de-4-pzdiv"]）
合併：c-77dd0210ab8f 收　（r1-units.json ["de-7-pzdiv"]）
合併：c-6e043251fa0f 收　（r1-units.json ["de-8-pzdiv"]）
合併：c-3162db951710 收　（r1-units.json ["de-6-pzdiv"]）
合併：c-84b3d395088e 收　（r1-units.json ["de-1-pzdiv"]）
合併：c-d2f337b1c9a8 收　（r1-units.json ["de-2-pzdiv"]）
合併：c-f4ba17cc29b6 收　（r1-units.json ["de-10-pzdiv"]）
合併：c-ca26c833004e 收　（r1-units.json ["de-5-pzdiv"]）
合併：c-1e637fbcb84d 收　（r1-units.json ["de-9-pzdiv"]）
合併：c-c6b88cdde02d 收　（r1-units.json ["de-20-mot-div"]）
合併：c-8223d984bf28 收　（r1-units.json ["de-ss-v-div"]）
合併：c-b70fece62b17 收　（r1-units.json ["de-ss-t-div"]）
合併：c-32c60d789bda 收　（r1-units.json ["de-viii-fliegerkorps"]）
合併：c-5d7d961ee6eb 收　（r1-units.json ["uk-23-div"]）
合併：c-a10f0181dc34 收　（r1-units.json ["de-31-id"]）
合併：c-d507563effca 收　（r3-unit-positions.json ["uk-ii-corps", "1940-05-26"]）
合併：c-1ce733617b8e 收　（r3-unit-positions.json ["uk-i-corps", "1940-05-26"]）
合併：c-f538802b605a 收　（r3-unit-positions.json ["uk-iii-corps", "1940-05-26"]）
合併：c-280de87ffd88 收　（r3-unit-positions.json ["uk-5-div", "1940-05-26"]）
合併：c-c952555cdb38 收　（r3-unit-positions.json ["uk-50-div", "1940-05-26"]）
合併：c-4762541db613 收　（r3-unit-positions.json ["uk-48-div", "1940-05-26"]）
合併：c-0e91583e25a9 收　（r3-unit-positions.json ["uk-44-div", "1940-05-26"]）
合併：c-cab98116fd29 收　（r3-unit-positions.json ["uk-46-div", "1940-05-26"]）
合併：c-4b1df6a6ba9c 收　（r3-unit-positions.json ["uk-2-div", "1940-05-26"]）
合併：c-beef212318dc 收　（r3-unit-positions.json ["de-hgr-b", "1940-05-26"]）
合併：c-ea71f7410c40 收　（r3-unit-positions.json ["de-hgr-a", "1940-05-26"]）
合併：c-79824611d924 收　（r3-unit-positions.json ["fr-xvi-ca", "1940-05-26"]）
合併：c-98734a88f3f5 收　（r3-unit-positions.json ["fr-xvi-ca", "1940-05-27"]）
合併：c-8ef1f2b7d166 收　（r3-unit-positions.json ["fr-admiral-nord", "1940-05-27"]）
合併：c-383629ba479f 收　（r3-unit-positions.json ["fr-1-gpe-armees", "1940-05-27"]）
合併：c-ab5a92c60b2a 收　（r3-unit-positions.json ["fr-xvi-ca", "1940-05-27"]）
合併：c-6d0fb3ce7b02 收　（r3-unit-positions.json ["fr-1-armee", "1940-05-27"]）
合併：c-234590d2b229 收　（r3-unit-positions.json ["uk-48-div", "1940-05-27"]）
合併：c-c4c37892bb80 收　（r3-unit-positions.json ["uk-48-div", "1940-05-27"]）
合併：c-33e5f356cd9f 收　（r3-unit-positions.json ["uk-44-div", "1940-05-27"]）
合併：c-402f98264348 收　（r3-unit-positions.json ["uk-46-div", "1940-05-27"]）
合併：c-b9b2019e78a3 收　（r3-unit-positions.json ["uk-2-div", "1940-05-27"]）
合併：c-476f7fa6a301 收　（r3-unit-positions.json ["uk-5-div", "1940-05-27"]）
合併：c-f21e3654c61f 收　（r3-unit-positions.json ["uk-ii-corps", "1940-05-27"]）
合併：c-470ce411dc78 收　（r3-unit-positions.json ["uk-i-corps", "1940-05-27"]）
合併：c-218f82abbc94 收　（r3-unit-positions.json ["uk-50-div", "1940-05-27"]）
合併：c-29216f791f5f 收　（r3-unit-positions.json ["uk-3-div", "1940-05-27"]）
合併：c-f3e0454b0043 收　（r3-unit-positions.json ["uk-4-div", "1940-05-27"]）
合併：c-408342ae6981 收　（r3-unit-positions.json ["uk-1-div", "1940-05-27"]）
合併：c-51570b181db4 收　（r3-unit-positions.json ["uk-42-div", "1940-05-27"]）
合併：c-e1b4dee4ab89 收　（r3-unit-positions.json ["uk-bef", "1940-05-27"]）
合併：c-799505f1663d 收　（r3-unit-positions.json ["uk-bef", "1940-05-27"]）
合併：c-9844ffda0738 收　（r3-unit-positions.json ["be-armee", "1940-05-27"]）
合併：c-49113990a340 收　（r3-unit-positions.json ["de-kleist-gr", "1940-05-27"]）
合併：c-7a404d9ced60 收　（r3-unit-positions.json ["de-hoth-gr", "1940-05-27"]）
合併：c-f14785baa16c 收　（r3-unit-positions.json ["de-hgr-b", "1940-05-27"]）
合併：c-27d95e71d57e 收　（r3-unit-positions.json ["de-6-armee", "1940-05-27"]）
合併：c-9cf676fde68a 收　（r3-unit-positions.json ["de-3-pzdiv", "1940-05-27"]）
合併：c-16f597dfaf32 收　（r3-unit-positions.json ["de-4-pzdiv", "1940-05-27"]）
合併：c-99a964aaec07 收　（r3-unit-positions.json ["de-7-pzdiv", "1940-05-27"]）
合併：c-b504b345ed4b 收　（r3-unit-positions.json ["de-ss-t-div", "1940-05-27"]）
合併：c-2123664b654a 收　（r3-unit-positions.json ["de-8-pzdiv", "1940-05-27"]）
合併：c-b77b6dd4ff86 收　（r3-unit-positions.json ["de-6-pzdiv", "1940-05-27"]）
合併：c-7548826af25f 收　（r3-unit-positions.json ["de-ss-v-div", "1940-05-27"]）
合併：c-0b144b4c590b 收　（r3-unit-positions.json ["de-xxxix-ak", "1940-05-27"]）
合併：c-3a53cfc187a6 收　（r3-unit-positions.json ["uk-bef", "1940-05-28"]）
合併：c-98f9596405dd 收　（r3-unit-positions.json ["uk-5-div", "1940-05-28"]）
合併：c-123ec20bcc36 收　（r3-unit-positions.json ["uk-50-div", "1940-05-28"]）
合併：c-895a2a9c1fef 收　（r3-unit-positions.json ["uk-3-div", "1940-05-28"]）
合併：c-793562a8318b 收　（r3-unit-positions.json ["uk-ii-corps", "1940-05-28"]）
合併：c-f509c5a52d6b 收　（r3-unit-positions.json ["uk-5-div", "1940-05-28"]）
合併：c-b6ac2fe56a78 收　（r3-unit-positions.json ["uk-42-div", "1940-05-28"]）
合併：c-08b950e78bf3 收　（r3-unit-positions.json ["uk-50-div", "1940-05-28"]）
合併：c-23798ee1f248 收　（r3-unit-positions.json ["uk-3-div", "1940-05-28"]）
合併：c-dab5b26ac0ad 收　（r3-unit-positions.json ["uk-1-div", "1940-05-28"]）
合併：c-ee5c13eb7c48 收　（r3-unit-positions.json ["uk-i-corps", "1940-05-28"]）
合併：c-c22629b033ec 收　（r3-unit-positions.json ["uk-iii-corps", "1940-05-28"]）
合併：c-1e5b98621bae 收　（r3-unit-positions.json ["uk-48-div", "1940-05-28"]）
合併：c-f166607b22c8 收　（r3-unit-positions.json ["uk-48-div", "1940-05-28"]）
合併：c-93e55f655377 收　（r3-unit-positions.json ["uk-44-div", "1940-05-28"]）
合併：c-443a23b2eb70 收　（r3-unit-positions.json ["uk-44-div", "1940-05-28"]）
合併：c-1fd0575da9f4 收　（r3-unit-positions.json ["uk-46-div", "1940-05-28"]）
合併：c-dc9025b9819f 收　（r3-unit-positions.json ["uk-2-div", "1940-05-28"]）
合併：c-0837eaa40304 收　（r3-unit-positions.json ["fr-iii-ca", "1940-05-28"]）
合併：c-a94f82a9156c 收　（r3-unit-positions.json ["fr-cavalry-corps", "1940-05-28"]）
合併：c-1762f3d007fd 收　（r3-unit-positions.json ["fr-iv-ca", "1940-05-28"]）
合併：c-c9242a67fe39 收　（r3-unit-positions.json ["fr-1-armee", "1940-05-28"]）
合併：c-312becd26af2 收　（r3-unit-positions.json ["fr-iii-ca", "1940-05-28"]）
合併：c-2b7f788b8be1 收　（r3-unit-positions.json ["fr-60-di", "1940-05-28"]）
合併：c-033e35ef2873 收　（r3-unit-positions.json ["fr-2-dlm", "1940-05-28"]）
合併：c-647ead0678c1 收　（r3-unit-positions.json ["de-xix-ak", "1940-05-28"]）
合併：c-a1bbbaaf8113 收　（r3-unit-positions.json ["de-xix-ak", "1940-05-28"]）
合併：c-e48378051ab6 收　（r3-unit-positions.json ["de-4-armee", "1940-05-28"]）
合併：c-d54269644e61 收　（r3-unit-positions.json ["de-6-armee", "1940-05-28"]）
合併：c-a006896d43e5 收　（r3-unit-positions.json ["uk-44-div", "1940-05-29"]）
合併：c-f6b0435d5fb4 收　（r3-unit-positions.json ["uk-48-div", "1940-05-29"]）
合併：c-2a886750a94a 收　（r3-unit-positions.json ["uk-50-div", "1940-05-29"]）
合併：c-1b6c1b36de59 收　（r3-unit-positions.json ["uk-3-div", "1940-05-29"]）
合併：c-2fc1384a9ed2 收　（r3-unit-positions.json ["uk-48-div", "1940-05-29"]）
合併：c-21762853ea89 收　（r3-unit-positions.json ["uk-42-div", "1940-05-29"]）
合併：c-79568d291be0 收　（r3-unit-positions.json ["uk-42-div", "1940-05-29"]）
合併：c-ad5c8d804dfb 收　（r3-unit-positions.json ["uk-5-div", "1940-05-29"]）
合併：c-72ed84551021 收　（r3-unit-positions.json ["uk-4-div", "1940-05-29"]）
合併：c-46192c7ddf3a 收　（r3-unit-positions.json ["de-hgr-b", "1940-05-29"]）
合併：c-e31b02637270 收　（r3-unit-positions.json ["de-6-armee", "1940-05-29"]）
合併：c-67f1770a4c4e 收　（r3-unit-positions.json ["de-20-mot-div", "1940-05-29"]）
合併：c-9d9937ba33ac 收　（r3-unit-positions.json ["uk-bef", "1940-05-30"]）
合併：c-18ca2400998d 收　（r3-unit-positions.json ["uk-i-corps", "1940-05-30"]）
合併：c-382284c5b8bb 收　（r3-unit-positions.json ["uk-ii-corps", "1940-05-30"]）
合併：c-dd01fb1aa2eb 收　（r3-unit-positions.json ["uk-iii-corps", "1940-05-30"]）
合併：c-871ee3c0f0b7 收　（r3-unit-positions.json ["uk-1-div", "1940-05-30"]）
合併：c-446ee632982b 收　（r3-unit-positions.json ["uk-3-div", "1940-05-30"]）
合併：c-73ec66130654 收　（r3-unit-positions.json ["uk-42-div", "1940-05-30"]）
合併：c-d3c8cfa0cc85 收　（r3-unit-positions.json ["uk-2-div", "1940-05-30"]）
合併：c-d438123fd511 收　（r3-unit-positions.json ["uk-5-div", "1940-05-30"]）
合併：c-200b910b418c 收　（r3-unit-positions.json ["uk-46-div", "1940-05-30"]）
合併：c-65ba77373625 收　（r3-unit-positions.json ["fr-admiral-nord", "1940-05-30"]）
合併：c-630fae293a10 收　（r3-unit-positions.json ["de-4-armee", "1940-05-30"]）
合併：c-f354a1751318 收　（r3-unit-positions.json ["de-kleist-gr", "1940-05-30"]）
合併：c-c658702b0e6e 收　（r3-unit-positions.json ["de-viii-fliegerkorps", "1940-05-30"]）
合併：c-68d9369bc0f7 收　（r3-unit-positions.json ["de-20-mot-div", "1940-05-30"]）
合併：c-e96c431ac5fc 收　（r3-unit-positions.json ["uk-bef", "1940-05-31"]）
合併：c-8d9176a6ef60 收　（r3-unit-positions.json ["fr-admiral-nord", "1940-05-31"]）
合併：c-3e26797a8d0d 收　（r3-unit-positions.json ["fr-xvi-ca", "1940-05-31"]）
合併：c-76a378902004 收　（r3-unit-positions.json ["fr-iii-ca", "1940-05-31"]）
合併：c-b580c9e7bbf2 收　（r3-unit-positions.json ["uk-ii-corps", "1940-05-31"]）
合併：c-29a3a9d64b75 收　（r3-unit-positions.json ["uk-i-corps", "1940-05-31"]）
合併：c-5620c7c66f4b 收　（r3-unit-positions.json ["uk-50-div", "1940-05-31"]）
合併：c-9a478e0187f1 收　（r3-unit-positions.json ["uk-3-div", "1940-05-31"]）
合併：c-e285aabbd6ba 收　（r3-unit-positions.json ["uk-4-div", "1940-05-31"]）
合併：c-b774aa6c32ed 收　（r3-unit-positions.json ["de-18-armee", "1940-05-31"]）
合併：c-1be2b141dc0f 收　（r3-unit-positions.json ["de-ix-ak", "1940-05-31"]）
合併：c-e7c67abda6da 收　（r3-unit-positions.json ["de-x-ak", "1940-05-31"]）
合併：c-7e9568895e4c 收　（r3-unit-positions.json ["de-xiv-ak", "1940-05-31"]）
合併：c-617e18216bbb 收　（r3-unit-positions.json ["de-xxvi-ak", "1940-05-31"]）
合併：c-bc858454f06b 收　（r3-unit-positions.json ["de-14-id", "1940-05-31"]）
合併：c-8032127381bc 收　（r3-unit-positions.json ["de-18-id", "1940-05-31"]）
合併：c-8eb0eecf9f0e 收　（r3-unit-positions.json ["de-56-id", "1940-05-31"]）
合併：c-b371c6a2c298 收　（r3-unit-positions.json ["de-216-id", "1940-05-31"]）
合併：c-33eeeba61bfc 收　（r3-unit-positions.json ["de-254-id", "1940-05-31"]）
合併：c-bf57d03764f2 收　（r3-unit-positions.json ["de-256-id", "1940-05-31"]）
合併：c-a6b50342c1f6 收　（r3-unit-positions.json ["de-61-id", "1940-05-31"]）
合併：c-26f91afcbe82 收　（r3-unit-positions.json ["uk-i-corps", "1940-06-01"]）
合併：c-33cb815110d0 收　（r3-unit-positions.json ["fr-xvi-ca", "1940-06-01"]）
合併：c-00afcca51dce 收　（r3-unit-positions.json ["uk-46-div", "1940-06-01"]）
合併：c-50a2f9dc8a4a 收　（r3-unit-positions.json ["uk-1-div", "1940-06-01"]）
合併：c-82e112f43dc4 收　（r3-unit-positions.json ["fr-12-di", "1940-06-01"]）
合併：c-84f53c03dd68 收　（r3-unit-positions.json ["uk-50-div", "1940-06-01"]）
合併：c-c490145f5879 收　（r3-unit-positions.json ["uk-i-corps", "1940-06-02"]）
合併：c-a5ff1a77be8f 收　（r3-unit-positions.json ["uk-1-div", "1940-06-02"]）
合併：c-33691c8a26b7 收　（r3-unit-positions.json ["uk-i-corps", "1940-06-03"]）
合併：c-a3d34c2a89cc 收　（r3-unit-positions.json ["fr-admiral-nord", "1940-06-03"]）
合併：c-bd31eedd74d5 收　（r3-unit-positions.json ["fr-xvi-ca", "1940-06-03"]）
合併：c-e5859869871f 收　（r3-unit-positions.json ["fr-iii-ca", "1940-06-03"]）
合併：c-7bc5e9495b70 收　（r3-unit-positions.json ["fr-xvi-ca", "1940-06-03"]）
合併：c-32a9f3b58dcf 收　（r3-unit-positions.json ["de-hgr-b", "1940-06-03"]）
合併：c-50891fd31e05 收　（r3-unit-positions.json ["fr-xvi-ca", "1940-06-04"]）
合併：c-a64ca1bc2305 收　（r3-unit-positions.json ["de-18-armee", "1940-06-04"]）
合併：c-7a73ab7696df 收　（r3-unit-positions.json ["uk-11-group", "1940-05-26"]）
合併：c-79cbf3b40e23 收　（r4-text-fronts.json ["1940-05-31", "allied", null]）
合併：c-ca96683c55b6 收　（r5-engagements.json ["calais"]）
合併：c-f0ed908a3301 收　（r5-engagements.json ["lille"]）
合併：c-03330ac73f3a 收　（r5-engagements.json ["lys"]）
合併：c-11957ae9cb57 收　（r5-engagements.json ["beach-air-26"]）
合併：c-5077dd34d999 收　（r5-engagements.json ["beach-air-31"]）
合併：c-880c636dae47 收　（r5-engagements.json ["ypres-front"]）
合併：c-686a82597c0f 收　（r5-engagements.json ["bridgehead-defence"]）
合併：c-a6e001d5fb43 收　（r5-engagements.json ["dunkirk-fall"]）
合併：c-667f4ef98afd 收　（r5-engagements.json ["cassel"]）
合併：c-e78d5c5f13a3 收　（r5-engagements.json ["wormhoudt"]）
合併：c-fc1df1531a69 收　（r5-engagements.json ["hazebrouck"]）
合併：c-5e257d5dbabd 收　（r5-engagements.json ["2nd-div-canal-line"]）
合併：c-8f8abbfd13eb 收　（r5-engagements.json ["44th-div-hazebrouck-line"]）
合併：c-13dddd9f2aa5 收　（r5-engagements.json ["nieuport"]）
合併：c-fc59e1be03b1 收　（r5-engagements.json ["furnes-canal"]）
合併：c-3f86c299b687 收　（r5-engagements.json ["bergues-hoymille"]）
合併：c-55efb323c08e 收　（r5-engagements.json ["gravelines-aa"]）
合併：c-f4859346c0ba 收　（r6-site-control.json ["Calais", "1940-05-26"]）
合併：c-bda6ea55cce8 收　（r6-site-control.json ["Gravelines", "1940-05-27"]）
合併：c-a6631c992ce5 收　（r6-site-control.json ["Cassel", "1940-05-27"]）
合併：c-18b72035106a 收　（r6-site-control.json ["Cassel", "1940-05-28"]）
合併：c-729d222af4d1 收　（r6-site-control.json ["Cassel", "1940-05-29"]）
合併：c-b5edcaa18fe6 收　（r6-site-control.json ["Hazebrouck", "1940-05-27"]）
合併：c-d27d611c8ce9 收　（r6-site-control.json ["Hazebrouck", "1940-05-28"]）
合併：c-5f7b0e68759e 收　（r6-site-control.json ["Soex", "1940-05-28"]）
合併：c-4c538dcd5b45 收　（r6-site-control.json ["Wormhoudt", "1940-05-28"]）
合併：c-5680e45de440 收　（r6-site-control.json ["Merville", "1940-05-27"]）
合併：c-5b3921cbacd7 收　（r6-site-control.json ["St Venant", "1940-05-27"]）
合併：c-91b231c1d266 收　（r6-site-control.json ["Nieuport", "1940-05-28"]）
合併：c-aa4f7a9b3d0f 收　（r6-site-control.json ["Nieuport", "1940-05-31"]）
合併：c-05536b7acd32 收　（r6-site-control.json ["Furnes", "1940-05-30"]）
合併：c-c2047ecee34c 收　（r6-site-control.json ["Furnes", "1940-05-31"]）
合併：c-5535d1c25a21 收　（r6-site-control.json ["La Panne", "1940-05-28"]）
合併：c-9347beae0a87 收　（r6-site-control.json ["La Panne", "1940-05-31"]）
合併：c-cfecdadfa3e4 收　（r6-site-control.json ["Bergues", "1940-05-29"]）
合併：c-ddadb83394d8 收　（r6-site-control.json ["Bergues", "1940-06-01"]）
合併：c-4315de424ec7 收　（r6-site-control.json ["Hoymille", "1940-06-01"]）
合併：c-672fcf6cbbf2 收　（r6-site-control.json ["Malo-les-Bains (Male les Bains)", "1940-06-01"]）
合併：c-035b8b297311 收　（r6-site-control.json ["Dunkirk", "1940-06-04"]）
合併：c-ae4595ba4375 收　（r6-site-control.json ["Lille area", "1940-05-31"]）
合併：c-d95d9080e189 收　（r7-commanders.json ["uk-bef", "johnvereker6thviscountgort"]）
合併：c-03949a4f6701 收　（r7-commanders.json ["uk-bef", "haroldalexander1stearlalexanderoftunis"]）
合併：c-73132a8b2d3b 收　（r7-commanders.json ["uk-bef", "Lt-Gen Sir Ronald Adam, Bt."]）
合併：c-fcab12418e41 收　（r7-commanders.json ["uk-i-corps", "Lt-Gen M. G. H. Barker"]）
合併：c-7f0f51af7589 收　（r7-commanders.json ["uk-i-corps", "haroldalexander1stearlalexanderoftunis"]）
合併：c-9f99dbe48eb8 收　（r7-commanders.json ["uk-ii-corps", "alanbrooke1stviscountalanbrooke"]）
合併：c-da2d9e85344a 收　（r7-commanders.json ["uk-ii-corps", "bernardmontgomery1stviscountmontgomeryofalamein"]）
合併：c-5836c6a837ee 收　（r7-commanders.json ["uk-iii-corps", "Lt-Gen Wason"]）
合併：c-27e76eb04e90 收　（r7-commanders.json ["uk-1-div", "haroldalexander1stearlalexanderoftunis"]）
合併：c-a0e2f6a7c6c6 收　（r7-commanders.json ["uk-2-div", "Maj-Gen N. M. S. Irwin"]）
合併：c-93d63ad36dbe 收　（r7-commanders.json ["uk-3-div", "bernardmontgomery1stviscountmontgomeryofalamein"]）
合併：c-c551622b3499 收　（r7-commanders.json ["uk-3-div", "Brig K. A. N. Anderson"]）
合併：c-f7aeef360e8c 收　（r7-commanders.json ["uk-5-div", "Maj-Gen H. E. Franklyn"]）
合併：c-a3c7f12b4cf3 收　（r7-commanders.json ["uk-42-div", "Maj-Gen W. G. Holmes"]）
合併：c-00a560173185 收　（r7-commanders.json ["uk-44-div", "Maj-Gen Osborne"]）
合併：c-3e67884271fa 收　（r7-commanders.json ["uk-46-div", "Maj-Gen H. O. Curtis"]）
合併：c-b4754c9e49c8 收　（r7-commanders.json ["uk-48-div", "Maj-Gen A. F. A. N. Thorne"]）
合併：c-740eb320071d 收　（r7-commanders.json ["uk-50-div", "Maj-Gen G. le Q. Martel"]）
合併：c-fef7c5c9a6fa 收　（r7-commanders.json ["uk-dover-command", "bertramramsay"]）
合併：c-df8b5abb15f2 收　（r7-commanders.json ["uk-dover-command", "Rear-Adm W. F. Wake-Walker"]）
合併：c-cdde77ea4291 收　（r7-commanders.json ["uk-11-group", "keithpark"]）
合併：c-65b027ed2a72 收　（r7-commanders.json ["fr-1-gpe-armees", "Blanchard"]）
合併：c-2a8a3ce12ec4 收　（r7-commanders.json ["fr-1-armee", "Prioux"]）
合併：c-6a22fe72d1c6 收　（r7-commanders.json ["fr-iii-ca", "de la Laurencie"]）
合併：c-8f3a3af27cae 收　（r7-commanders.json ["fr-xvi-ca", "Fagalde"]）
合併：c-81d229d9b43e 收　（r7-commanders.json ["fr-admiral-nord", "Abrial"]）
合併：c-5a853236c569 收　（r7-commanders.json ["be-armee", "Leopold III, King of the Belgians"]）
合併：c-65f1dfe6c82a 收　（r7-commanders.json ["de-hgr-a", "gerdvonrundstedt"]）
合併：c-0b850cd1f37e 收　（r7-commanders.json ["de-kleist-gr", "paulludwigewaldvonkleist"]）
合併：c-d9db55129624 收　（r7-commanders.json ["de-hoth-gr", "hermannhoth"]）
合併：c-f9bba047227d 收　（r7-commanders.json ["de-xix-ak", "heinzguderian"]）
合併：c-a8797bea7763 收　（r7-commanders.json ["de-xxxxi-ak", "Lt-Gen Reinhardt"]）
合併：c-ad6ae2e38fd2 收　（r7-commanders.json ["de-xvi-ak", "General Hoepner"]）
合併：c-a6a12def931a 收　（r7-commanders.json ["de-xxxix-ak", "General Schmidt"]）
合併：c-24f05432f95e 收　（r7-commanders.json ["de-viii-fliegerkorps", "wolframvonrichthofen"]）
合併：c-21389bc907d5 收　（r7-missing-people.json ["Abrial"]）
合併：c-44c0e505d1fd 收　（r7-missing-people.json ["Blanchard"]）
合併：c-7d5319d6eb5b 收　（r7-missing-people.json ["Fagalde"]）
合併：c-f605c54666f8 收　（r7-missing-people.json ["General Hoepner"]）
合併：c-78af39d9bb5d 收　（r7-missing-people.json ["Lt-Gen M. G. H. Barker"]）
合併：c-f6d1aaed2681 收　（r7-missing-people.json ["Lt-Gen Reinhardt"]）
合併：c-f65387abbdd6 收　（r7-missing-people.json ["Lt-Gen Sir Ronald Adam, Bt."]）
合併：c-f3e760580cc1 收　（r7-missing-people.json ["Lt-Gen Wason"]）
合併：c-7259b7198736 收　（r7-missing-people.json ["Prioux"]）
合併：c-356b19397ce4 收　（r7-missing-people.json ["de la Laurencie"]）
合併：c-4b77f4706866 收　（r7-missing-people.json ["General Schmidt"]）
合併：c-a06e456e58df 收　（r7-missing-people.json ["Maj-Gen A. F. A. N. Thorne"]）
合併：c-9cfa3cb8ca73 收　（r7-missing-people.json ["Maj-Gen G. le Q. Martel"]）
合併：c-d2ca25c9f37f 收　（r7-missing-people.json ["Maj-Gen H. E. Franklyn"]）
合併：c-405382bb2e6f 收　（r7-missing-people.json ["Maj-Gen N. M. S. Irwin"]）
合併：c-5899c1cebdcc 收　（r7-missing-people.json ["Rear-Adm W. F. Wake-Walker"]）
合併：c-68667992ad7b 收　（r7-missing-people.json ["Brig K. A. N. Anderson"]）
合併：c-da0331dc77f3 收　（r7-missing-people.json ["Maj-Gen H. O. Curtis"]）
合併：c-d4074d821282 收　（r7-missing-people.json ["Maj-Gen Osborne"]）
合併：c-2e5b5a38721f 收　（r7-missing-people.json ["Maj-Gen W. G. Holmes"]）
合併：c-b486810b2f68 收　（r3-leadin-positions.json ["uk-bef", "1940-05-10"]）
合併：c-29c5ddc1db0f 收　（r3-leadin-positions.json ["uk-bef", "1940-05-11"]）
合併：c-26a374b2e22f 收　（r3-leadin-positions.json ["uk-bef", "1940-05-14"]）
合併：c-c50d47720789 收　（r3-leadin-positions.json ["uk-bef", "1940-05-15"]）
合併：c-62d559b80ed7 收　（r3-leadin-positions.json ["uk-bef", "1940-05-16"]）
合併：c-6da03e029a44 收　（r3-leadin-positions.json ["uk-bef", "1940-05-17"]）
合併：c-381a8e77ca35 收　（r3-leadin-positions.json ["uk-bef", "1940-05-18"]）
合併：c-6e1fb2dc0ff8 收　（r3-leadin-positions.json ["uk-bef", "1940-05-19"]）
合併：c-8a503171af84 收　（r3-leadin-positions.json ["uk-bef", "1940-05-20"]）
合併：c-e973037362cd 收　（r3-leadin-positions.json ["uk-bef", "1940-05-21"]）
合併：c-048e5f58353e 收　（r3-leadin-positions.json ["uk-bef", "1940-05-22"]）
合併：c-88887f8443c2 收　（r3-leadin-positions.json ["uk-bef", "1940-05-23"]）
合併：c-3ceea7a333c2 收　（r3-leadin-positions.json ["uk-bef", "1940-05-25"]）
合併：c-40e7064bb571 收　（r3-leadin-positions.json ["uk-i-corps", "1940-05-15"]）
合併：c-83f6669037c7 收　（r3-leadin-positions.json ["uk-i-corps", "1940-05-20"]）
合併：c-69ba77662d90 收　（r3-leadin-positions.json ["uk-i-corps", "1940-05-23"]）
合併：c-ab12e896484a 收　（r3-leadin-positions.json ["uk-ii-corps", "1940-05-23"]）
合併：c-e0285bc50b1d 收　（r3-leadin-positions.json ["uk-2-div", "1940-05-15"]）
合併：c-37bb716216e3 收　（r3-leadin-positions.json ["uk-2-div", "1940-05-25"]）
合併：c-6b70fd245d9d 收　（r3-leadin-positions.json ["uk-3-div", "1940-05-14"]）
合併：c-66a8025a0737 收　（r3-leadin-positions.json ["uk-3-div", "1940-05-15"]）
合併：c-bb450e83aa40 收　（r3-leadin-positions.json ["uk-3-div", "1940-05-16"]）
合併：c-18eb07f1707f 收　（r3-leadin-positions.json ["uk-4-div", "1940-05-15"]）
合併：c-bc712f3b2a0f 收　（r3-leadin-positions.json ["uk-5-div", "1940-05-19"]）
合併：c-4970323509a9 收　（r3-leadin-positions.json ["uk-5-div", "1940-05-23"]）
合併：c-a6b386c15525 收　（r3-leadin-positions.json ["uk-42-div", "1940-05-21"]）
合併：c-5ed47bbc307c 收　（r3-leadin-positions.json ["uk-44-div", "1940-05-21"]）
合併：c-c3e58ceaec78 收　（r3-leadin-positions.json ["uk-48-div", "1940-05-25"]）
合併：c-3ad239452f58 收　（r3-leadin-positions.json ["uk-50-div", "1940-05-20"]）
合併：c-d636dbaf504a 收　（r3-leadin-positions.json ["uk-50-div", "1940-05-23"]）
合併：c-a8e24b538586 收　（r3-leadin-positions.json ["fr-1-armee", "1940-05-15"]）
合併：c-580673798d9d 收　（r3-leadin-positions.json ["fr-1-armee", "1940-05-20"]）
合併：c-ed06698ba5e5 收　（r3-leadin-positions.json ["fr-1-armee", "1940-05-23"]）
合併：c-6fa2570c12ef 收　（r3-leadin-positions.json ["fr-1-armee", "1940-05-24"]）
合併：c-89de5ec64b1c 收　（r3-leadin-positions.json ["fr-1-armee", "1940-05-25"]）
合併：c-216149b2e9e7 收　（r3-leadin-positions.json ["fr-cavalry-corps", "1940-05-14"]）
合併：c-fab10370cc57 收　（r3-leadin-positions.json ["fr-cavalry-corps", "1940-05-20"]）
合併：c-14e4f44571db 收　（r3-leadin-positions.json ["fr-cavalry-corps", "1940-05-23"]）
合併：c-84a00c283980 收　（r3-leadin-positions.json ["be-armee", "1940-05-10"]）
合併：c-6e302ef259b2 收　（r3-leadin-positions.json ["be-armee", "1940-05-18"]）
合併：c-1c4469ff10a4 收　（r3-leadin-positions.json ["be-armee", "1940-05-24"]）
合併：c-12ee6db24728 收　（r3-leadin-positions.json ["be-armee", "1940-05-25"]）
合併：c-ddbc63b19d2c 收　（r3-leadin-positions.json ["de-hgr-a", "1940-05-20"]）
合併：c-7a07ceb57cd8 收　（r3-leadin-positions.json ["de-hgr-a", "1940-05-23"]）
合併：c-9d38c138854c 收　（r3-leadin-positions.json ["de-hgr-b", "1940-05-21"]）
合併：c-013c6371a8f9 收　（r3-leadin-positions.json ["de-hgr-b", "1940-05-23"]）
合併：c-ee0f36e99786 收　（r3-leadin-positions.json ["de-hgr-b", "1940-05-24"]）
合併：c-e60692e86a16 收　（r3-leadin-positions.json ["de-4-armee", "1940-05-16"]）
合併：c-43fc226948e7 收　（r3-leadin-positions.json ["de-4-armee", "1940-05-23"]）
合併：c-a082474beb89 收　（r3-leadin-positions.json ["de-4-armee", "1940-05-25"]）
合併：c-978de27759f6 收　（r3-leadin-positions.json ["de-6-armee", "1940-05-15"]）
合併：c-a31b29617f33 收　（r3-leadin-positions.json ["de-kleist-gr", "1940-05-22"]）
合併：c-fe616cf6299c 收　（r3-leadin-positions.json ["de-kleist-gr", "1940-05-25"]）
合併：c-45329f51fd75 收　（r3-leadin-positions.json ["de-hoth-gr", "1940-05-25"]）
合併：c-0967f30b2b84 收　（r3-leadin-positions.json ["de-xix-ak", "1940-05-14"]）
合併：c-b1bef9917219 收　（r3-leadin-positions.json ["de-xix-ak", "1940-05-23"]）
合併：c-ddf465d0a317 收　（r3-leadin-positions.json ["de-3-pzdiv", "1940-05-23"]）
合併：c-5f2426f3667c 收　（r3-leadin-positions.json ["de-4-pzdiv", "1940-05-11"]）
合併：c-8850037d3f57 收　（r3-leadin-positions.json ["de-4-pzdiv", "1940-05-23"]）
合併：c-c911458a00bd 收　（r3-leadin-positions.json ["de-7-pzdiv", "1940-05-19"]）
合併：c-7ee377b01652 收　（r3-leadin-positions.json ["de-7-pzdiv", "1940-05-20"]）
合併：c-a22990e904aa 收　（r3-leadin-positions.json ["de-7-pzdiv", "1940-05-21"]）
合併：c-194bf1dc0eab 收　（r3-leadin-positions.json ["de-7-pzdiv", "1940-05-23"]）
合併：c-6de91d3db9d8 收　（r3-leadin-positions.json ["de-7-pzdiv", "1940-05-23"]）
合併：c-91eccf7e5ead 收　（r3-leadin-positions.json ["de-8-pzdiv", "1940-05-19"]）
合併：c-21a8192f511f 收　（r3-leadin-positions.json ["de-8-pzdiv", "1940-05-20"]）
合併：c-97a909ca6fd9 收　（r3-leadin-positions.json ["de-8-pzdiv", "1940-05-23"]）
合併：c-37b79e2b0560 收　（r3-leadin-positions.json ["de-6-pzdiv", "1940-05-16"]）
合併：c-c6f22f70aa84 收　（r3-leadin-positions.json ["de-6-pzdiv", "1940-05-19"]）
合併：c-b16363133ba4 收　（r3-leadin-positions.json ["de-6-pzdiv", "1940-05-20"]）
合併：c-45270c3366f4 收　（r3-leadin-positions.json ["de-6-pzdiv", "1940-05-22"]）
合併：c-eb67dd2b16c3 收　（r3-leadin-positions.json ["de-6-pzdiv", "1940-05-23"]）
合併：c-aeae97ffd07e 收　（r3-leadin-positions.json ["de-6-pzdiv", "1940-05-23"]）
合併：c-7fb03877d7fe 收　（r3-leadin-positions.json ["de-1-pzdiv", "1940-05-18"]）
合併：c-049f29dc5a5c 收　（r3-leadin-positions.json ["de-1-pzdiv", "1940-05-19"]）
合併：c-4082aa742023 收　（r3-leadin-positions.json ["de-1-pzdiv", "1940-05-20"]）
合併：c-85bb90a6cf22 收　（r3-leadin-positions.json ["de-1-pzdiv", "1940-05-22"]）
合併：c-78a5d136f5e3 收　（r3-leadin-positions.json ["de-1-pzdiv", "1940-05-23"]）
合併：c-8b6ec45da1c8 收　（r3-leadin-positions.json ["de-1-pzdiv", "1940-05-23"]）
合併：c-139c51159b2e 收　（r3-leadin-positions.json ["de-1-pzdiv", "1940-05-24"]）
合併：c-724a311de1d9 收　（r3-leadin-positions.json ["de-2-pzdiv", "1940-05-19"]）
合併：c-64cfc3c79e19 收　（r3-leadin-positions.json ["de-2-pzdiv", "1940-05-20"]）
合併：c-890ada529a5f 收　（r3-leadin-positions.json ["de-2-pzdiv", "1940-05-22"]）
合併：c-0a1a4b74d5fa 收　（r3-leadin-positions.json ["de-2-pzdiv", "1940-05-23"]）
合併：c-3016ca36ff7d 收　（r3-leadin-positions.json ["de-2-pzdiv", "1940-05-23"]）
合併：c-9a81eb612d79 收　（r3-leadin-positions.json ["de-2-pzdiv", "1940-05-25"]）
合併：c-2d0e1c06ffdd 收　（r3-leadin-positions.json ["de-10-pzdiv", "1940-05-23"]）
合併：c-593b0fd46507 收　（r3-leadin-positions.json ["de-10-pzdiv", "1940-05-23"]）
合併：c-e3592b507319 收　（r3-leadin-positions.json ["de-10-pzdiv", "1940-05-24"]）
合併：c-61905e3a4b97 收　（r3-leadin-positions.json ["de-10-pzdiv", "1940-05-25"]）
合併：c-e0e2f5c07274 收　（r3-leadin-positions.json ["de-5-pzdiv", "1940-05-21"]）
合併：c-c32cde9fc452 收　（r3-leadin-positions.json ["de-5-pzdiv", "1940-05-23"]）
合併：c-96553143876b 收　（r3-leadin-positions.json ["de-5-pzdiv", "1940-05-23"]）
合併：c-83ab2f5af5bd 收　（r4-leadin-fronts.json ["1940-05-10", "allied", "D 計畫目標線（色當—默茲河—那慕爾—代爾河—安特衛普）"]）
合併：c-fd4f61382560 收　（r4-leadin-fronts.json ["1940-05-17", "allied", "森訥河線"]）
合併：c-7e79f46c482d 收　（r4-leadin-fronts.json ["1940-05-18", "allied", "登德爾河線"]）
合併：c-1ff72dbd0221 收　（r4-leadin-fronts.json ["1940-05-19", "allied", "斯海爾德河線（Escaut line）"]）
合併：c-b97cb0850b9a 收　（r4-leadin-fronts.json ["1940-05-23", "allied", "法比邊界防線（英軍縮短後前線）"]）
合併：c-52a2e522fa94 收　（r4-leadin-fronts.json ["1940-05-23", "allied", "運河線（Canal Line）"]）
合併：c-64b7a42024f4 收　（r4-leadin-fronts.json ["1940-05-24", "german", "德軍裝甲部隊止步線（Lens—Béthune—Aire—St Omer—Gravelines）"]）
合併：c-72805cc39871 收　（schematic.json ["front-albert-canal-meuse"]）
合併：c-d6e827d36a2a 收　（schematic.json ["arrow-meuse-to-abbeville"]）
合併：c-7a78c0de1da8 收　（schematic.json ["arrow-abbeville-to-boulogne"]）
合併：c-87bdbd67e1e5 收　（schematic.json ["route-z"]）
合併：c-897cf7ed69f7 收　（schematic.json ["route-y"]）
合併：c-a02f509fee56 收　（schematic.json ["country-netherlands"]）
合併：c-9fdf540cbe05 收　（schematic.json ["country-belgium"]）


### D-007　r4-fronts.json 重推（2026-12-01）

- 日期：2026-12-01
- Tai 原話：「好」（照建議：波蘭收、敦克爾克不收）
- 決定：`tools/battles/build_r4.py` 重推的 `r4-fronts.json`：只差精度說明少「約 1.5–3 km」，保留原本較詳細的說明。
- 影響：`r4-fronts.json`。

合併：c-23ef371100ff 不收


### D-008　前導期併進主檔（2026-12-01）

- 日期：2026-12-01
- Tai 原話：「好」（三項照建議：全部收、退件那筆拿掉比對不到的引文後收、搬完刪三個舊檔）
- 決定（G2：前導期和主期放同一個檔，用欄位區分）：
  - `r3-leadin-positions.json` 的部隊位置併進 `r3-unit-positions.json`，`r4-leadin-fronts.json` 的前線併進 `r4-text-fronts.json`，都加 `part: "leadIn"`；沒有 `part` 的是主期。
  - `r3-leadin-positions.json` 的查無清單（notFound）寫進 `gaps.json`。
  - `phase-leadin.json` 的階段已在 D-004 收進 `phases.json`。
  - de-xix-ak 1940-05-12 拿掉一筆引文（archive.org OCR 文字檔比對不到），留另一筆通過的。
  - 三個舊檔刪除。
- 舊檔的說明（note 欄，照抄）：
  - `r3-leadin-positions.json`：前導期 5/10–5/25；全部引自英國官方戰史（Ellis，HyperWar 轉錄，第 III–X 章），引文逐字（含轉錄錯字）。地點只給出處地名＋OSM 編號，不含座標；河線／防線取原文點名的一個城鎮為 place，其餘列 alsoPlaces。德軍各筆為對方（英方）史料，標 sourceSide=opposing。命令、意圖不列為位置，改記 notFound。司令部駐地（GHQ Arras、Command Post 等）未列入。datePrecision=approx 表示原文未明寫該日，理由見 attributionNote。2026-11-15 補：另自同書 Supplement（The Planning and Conduct of the German Campaign，p.333–353）與 Appendix II（書中引文的德文原文，只取 Supplement 部分）補入德軍 5/23 各筆；Appendix III（5/24 編組）無地點。Supplement 對 5/10–22 無任何可定位記載。 2026-11-18 補：德軍第 19、41 軍 5/10–5/22 的位置 10 筆，取自 Rothbrust 的美國陸軍指參學院碩士論文（依第 19 軍戰爭日誌，B，第三方）與 Halder 日記的美軍官方英譯本（B，己方）；兩者都讀 archive.org 的 OCR 文字，引文含 OCR 錯字，關鍵地名與日期另對過掃描頁。第 16、39 軍在這兩份出處裡沒有可定位記載，見 notFound。
- 影響：`r3-unit-positions.json`、`r4-text-fronts.json`、`gaps.json`；刪除 `r3-leadin-positions.json`、`r4-leadin-fronts.json`、`phase-leadin.json`。

合併：c-06967dd45c69 收　（r3-unit-positions.json ["uk-bef", "1940-05-10"]）
合併：c-9f47c6bde716 收　（r3-unit-positions.json ["uk-bef", "1940-05-11"]）
合併：c-e96c8f6777aa 收　（r3-unit-positions.json ["uk-bef", "1940-05-14"]）
合併：c-24b529edf2ad 收　（r3-unit-positions.json ["uk-bef", "1940-05-15"]）
合併：c-02b58f9cc771 收　（r3-unit-positions.json ["uk-bef", "1940-05-16"]）
合併：c-6d356b773721 收　（r3-unit-positions.json ["uk-bef", "1940-05-17"]）
合併：c-5a641e500353 收　（r3-unit-positions.json ["uk-bef", "1940-05-18"]）
合併：c-560e576aec0c 收　（r3-unit-positions.json ["uk-bef", "1940-05-19"]）
合併：c-3e2131bdc1c5 收　（r3-unit-positions.json ["uk-bef", "1940-05-20"]）
合併：c-716fe1c81151 收　（r3-unit-positions.json ["uk-bef", "1940-05-21"]）
合併：c-460ee56b91eb 收　（r3-unit-positions.json ["uk-bef", "1940-05-22"]）
合併：c-52527703d08f 收　（r3-unit-positions.json ["uk-bef", "1940-05-23"]）
合併：c-cd9d3648c564 收　（r3-unit-positions.json ["uk-bef", "1940-05-25"]）
合併：c-2aa00a1deede 收　（r3-unit-positions.json ["uk-i-corps", "1940-05-15"]）
合併：c-f0b7e8dc2cae 收　（r3-unit-positions.json ["uk-i-corps", "1940-05-20"]）
合併：c-960a1de7f04c 收　（r3-unit-positions.json ["uk-i-corps", "1940-05-23"]）
合併：c-cfa6bdea0abb 收　（r3-unit-positions.json ["uk-ii-corps", "1940-05-23"]）
合併：c-15ffe93cd16f 收　（r3-unit-positions.json ["uk-2-div", "1940-05-15"]）
合併：c-9b581d0fd03a 收　（r3-unit-positions.json ["uk-2-div", "1940-05-25"]）
合併：c-dbf8fb0e7008 收　（r3-unit-positions.json ["uk-3-div", "1940-05-14"]）
合併：c-eae4f81ef428 收　（r3-unit-positions.json ["uk-3-div", "1940-05-15"]）
合併：c-24aa41726b0b 收　（r3-unit-positions.json ["uk-3-div", "1940-05-16"]）
合併：c-97a56591a51a 收　（r3-unit-positions.json ["uk-4-div", "1940-05-15"]）
合併：c-15fa4cb93b4e 收　（r3-unit-positions.json ["uk-5-div", "1940-05-19"]）
合併：c-8c122ff3bb6e 收　（r3-unit-positions.json ["uk-5-div", "1940-05-23"]）
合併：c-455043040d1d 收　（r3-unit-positions.json ["uk-42-div", "1940-05-21"]）
合併：c-ead21912a0c5 收　（r3-unit-positions.json ["uk-44-div", "1940-05-21"]）
合併：c-b860d4e508a4 收　（r3-unit-positions.json ["uk-48-div", "1940-05-25"]）
合併：c-f6be33352a1d 收　（r3-unit-positions.json ["uk-50-div", "1940-05-20"]）
合併：c-c02db9670231 收　（r3-unit-positions.json ["uk-50-div", "1940-05-23"]）
合併：c-c1d8c69dd33c 收　（r3-unit-positions.json ["fr-1-armee", "1940-05-15"]）
合併：c-16331b6a45f1 收　（r3-unit-positions.json ["fr-1-armee", "1940-05-20"]）
合併：c-026b09aed4e2 收　（r3-unit-positions.json ["fr-1-armee", "1940-05-23"]）
合併：c-11fa6c4ba18a 收　（r3-unit-positions.json ["fr-1-armee", "1940-05-24"]）
合併：c-26e4a778be62 收　（r3-unit-positions.json ["fr-1-armee", "1940-05-25"]）
合併：c-91c2aa4cd325 收　（r3-unit-positions.json ["fr-cavalry-corps", "1940-05-14"]）
合併：c-e6751e4310c7 收　（r3-unit-positions.json ["fr-cavalry-corps", "1940-05-20"]）
合併：c-c3f5fff3adf8 收　（r3-unit-positions.json ["fr-cavalry-corps", "1940-05-23"]）
合併：c-77c63bfaea97 收　（r3-unit-positions.json ["be-armee", "1940-05-10"]）
合併：c-59322569b6f2 收　（r3-unit-positions.json ["be-armee", "1940-05-18"]）
合併：c-e26f0bb30d79 收　（r3-unit-positions.json ["be-armee", "1940-05-24"]）
合併：c-c7a674d47628 收　（r3-unit-positions.json ["be-armee", "1940-05-25"]）
合併：c-e03d013f9b7c 收　（r3-unit-positions.json ["de-hgr-a", "1940-05-20"]）
合併：c-1e35fce7d26a 收　（r3-unit-positions.json ["de-hgr-a", "1940-05-23"]）
合併：c-c1e563aa44ac 收　（r3-unit-positions.json ["de-hgr-b", "1940-05-21"]）
合併：c-e17bce304403 收　（r3-unit-positions.json ["de-hgr-b", "1940-05-23"]）
合併：c-7007475347d6 收　（r3-unit-positions.json ["de-hgr-b", "1940-05-24"]）
合併：c-fc412af4c991 收　（r3-unit-positions.json ["de-4-armee", "1940-05-16"]）
合併：c-f83cc9faec84 收　（r3-unit-positions.json ["de-4-armee", "1940-05-23"]）
合併：c-707a68894f3e 收　（r3-unit-positions.json ["de-4-armee", "1940-05-25"]）
合併：c-7de3dc484097 收　（r3-unit-positions.json ["de-6-armee", "1940-05-15"]）
合併：c-a382e483b359 收　（r3-unit-positions.json ["de-kleist-gr", "1940-05-22"]）
合併：c-85acf07c3b65 收　（r3-unit-positions.json ["de-kleist-gr", "1940-05-25"]）
合併：c-14ab63723caa 收　（r3-unit-positions.json ["de-hoth-gr", "1940-05-25"]）
合併：c-565f00553f85 收　（r3-unit-positions.json ["de-xix-ak", "1940-05-14"]）
合併：c-c51c2df16eb0 收　（r3-unit-positions.json ["de-xix-ak", "1940-05-23"]）
合併：c-892a3a444fec 收　（r3-unit-positions.json ["de-3-pzdiv", "1940-05-23"]）
合併：c-2adce02cec43 收　（r3-unit-positions.json ["de-4-pzdiv", "1940-05-11"]）
合併：c-af9f779086a9 收　（r3-unit-positions.json ["de-4-pzdiv", "1940-05-23"]）
合併：c-d8231c42458f 收　（r3-unit-positions.json ["de-7-pzdiv", "1940-05-19"]）
合併：c-4b692d6d9c25 收　（r3-unit-positions.json ["de-7-pzdiv", "1940-05-20"]）
合併：c-f95bb5460791 收　（r3-unit-positions.json ["de-7-pzdiv", "1940-05-21"]）
合併：c-546f5e5b52f7 收　（r3-unit-positions.json ["de-7-pzdiv", "1940-05-23"]）
合併：c-d99982748b45 收　（r3-unit-positions.json ["de-7-pzdiv", "1940-05-23"]）
合併：c-5a03e8563e7c 收　（r3-unit-positions.json ["de-8-pzdiv", "1940-05-19"]）
合併：c-ca99e056547e 收　（r3-unit-positions.json ["de-8-pzdiv", "1940-05-20"]）
合併：c-9319402380ed 收　（r3-unit-positions.json ["de-8-pzdiv", "1940-05-23"]）
合併：c-3025d524dfd1 收　（r3-unit-positions.json ["de-6-pzdiv", "1940-05-16"]）
合併：c-abee082237f6 收　（r3-unit-positions.json ["de-6-pzdiv", "1940-05-19"]）
合併：c-5b2e02d40118 收　（r3-unit-positions.json ["de-6-pzdiv", "1940-05-20"]）
合併：c-55496e398bbf 收　（r3-unit-positions.json ["de-6-pzdiv", "1940-05-22"]）
合併：c-e5ba08b3c451 收　（r3-unit-positions.json ["de-6-pzdiv", "1940-05-23"]）
合併：c-a236c1b7d321 收　（r3-unit-positions.json ["de-6-pzdiv", "1940-05-23"]）
合併：c-4c599e68824f 收　（r3-unit-positions.json ["de-1-pzdiv", "1940-05-18"]）
合併：c-9f1be8da13d1 收　（r3-unit-positions.json ["de-1-pzdiv", "1940-05-19"]）
合併：c-f89672bbdb2a 收　（r3-unit-positions.json ["de-1-pzdiv", "1940-05-20"]）
合併：c-e7e45f1bb2f5 收　（r3-unit-positions.json ["de-1-pzdiv", "1940-05-22"]）
合併：c-3846a4401099 收　（r3-unit-positions.json ["de-1-pzdiv", "1940-05-23"]）
合併：c-d84af3228ea2 收　（r3-unit-positions.json ["de-1-pzdiv", "1940-05-23"]）
合併：c-c7e39da75f3f 收　（r3-unit-positions.json ["de-1-pzdiv", "1940-05-24"]）
合併：c-85752d123e6d 收　（r3-unit-positions.json ["de-2-pzdiv", "1940-05-19"]）
合併：c-c2c73585894e 收　（r3-unit-positions.json ["de-2-pzdiv", "1940-05-20"]）
合併：c-3b9fc8c1429c 收　（r3-unit-positions.json ["de-2-pzdiv", "1940-05-22"]）
合併：c-544d0cdce13a 收　（r3-unit-positions.json ["de-2-pzdiv", "1940-05-23"]）
合併：c-63f8be13b6f2 收　（r3-unit-positions.json ["de-2-pzdiv", "1940-05-23"]）
合併：c-e749cbefb326 收　（r3-unit-positions.json ["de-2-pzdiv", "1940-05-25"]）
合併：c-d935f12bae59 收　（r3-unit-positions.json ["de-10-pzdiv", "1940-05-23"]）
合併：c-f3eba73fc4c3 收　（r3-unit-positions.json ["de-10-pzdiv", "1940-05-23"]）
合併：c-5b492590821b 收　（r3-unit-positions.json ["de-10-pzdiv", "1940-05-24"]）
合併：c-1781d4af2a38 收　（r3-unit-positions.json ["de-10-pzdiv", "1940-05-25"]）
合併：c-9a083fff00d5 收　（r3-unit-positions.json ["de-5-pzdiv", "1940-05-21"]）
合併：c-938ac0471788 收　（r3-unit-positions.json ["de-5-pzdiv", "1940-05-23"]）
合併：c-61ed86f568e3 收　（r3-unit-positions.json ["de-5-pzdiv", "1940-05-23"]）
合併：c-0e69aacc3fe1 收　（r3-unit-positions.json ["de-xix-ak", "1940-05-10"]）
合併：c-a558775d560e 收　（r3-unit-positions.json ["de-xix-ak", "1940-05-11"]）
合併：c-6d8746429e75 收　（r3-unit-positions.json ["de-xix-ak", "1940-05-12"]）
合併：c-2fa43ee7c7d8 收　（r3-unit-positions.json ["de-xix-ak", "1940-05-13"]）
合併：c-818c34228294 收　（r3-unit-positions.json ["de-xix-ak", "1940-05-14"]）
合併：c-a43e2565861f 收　（r3-unit-positions.json ["de-xix-ak", "1940-05-15"]）
合併：c-1d8591e9f5f2 收　（r3-unit-positions.json ["de-xix-ak", "1940-05-16"]）
合併：c-bbe7c7e7189f 收　（r3-unit-positions.json ["de-xxxxi-ak", "1940-05-13"]）
合併：c-82cf98fba443 收　（r3-unit-positions.json ["de-xxxxi-ak", "1940-05-16"]）
合併：c-89f5dca7365d 收　（r3-unit-positions.json ["de-xxxxi-ak", "1940-05-22"]）
合併：c-e4a5efb935c6 收　（r4-text-fronts.json ["1940-05-10", "allied", null]）
合併：c-40fe9c006ca3 收　（r4-text-fronts.json ["1940-05-17", "allied", null]）
合併：c-da5fd76d5a73 收　（r4-text-fronts.json ["1940-05-18", "allied", null]）
合併：c-32f1a342764e 收　（r4-text-fronts.json ["1940-05-19", "allied", null]）
合併：c-3d1a5e1d2a0a 收　（r4-text-fronts.json ["1940-05-23", "allied", null]）
合併：c-3644e630f967 收　（r4-text-fronts.json ["1940-05-23", "allied", null]）
合併：c-2a13996393c2 收　（r4-text-fronts.json ["1940-05-24", "german", null]）


### D-009　圖目錄 map-catalog.json 建立（2026-12-01）

- 日期：2026-12-01
- Tai 原話：「繼續」（三項照建議）
- 決定：由 digitized/*.readings.json 與 maps/SHA256SUMS.txt 整理 16 張圖（出處、等級照讀圖時所記、圖上日期、本機檔名、全戰區圖分級、是否讀過兩次）；配準結果仍以 digitized/<mapKey>.json 為準。ellis-sm-24may 的圖檔不在 SHA256SUMS、本機也沒有，file 留空。

合併：c-b1912eb5d669 收　（map-catalog.json ["map-catalog.json"]）


### D-010　DATA-REQUESTS 對照與裁示紀錄（照抄原 `DATA-REQUESTS-crosswalk.md`，2026-12-01）

- 日期：2026-12-01（搬移日；內容是原檔記錄當時的裁示）
- Tai 原話：「繼續」（(c) 照建議：筆記併進 decisions.md／PLAN.md，抄完刪原檔）
- 說明：下面是原檔全文照抄，只把標題降兩級；內容沒有改寫。原檔已刪除（G2、G8）。

### DATA-REQUESTS 對照與裁示紀錄（敦克爾克 1940）

對照對象：`world_line-battle-demo/demos/battle-v2.5/DATA-REQUESTS.md`（2026-11-13，唯讀；本檔不修改它）。
裁示來源：World Line 主管 2026-11-13 11:38 核准 `PLAN.md`（commit 9a1f0ab）並裁示 8 項待決；依據 Tai 2026-11-13 11:03。

#### 與需求清單不同之處（以本檔為準）

| 需求清單原文 | 本專案做法 | 依據 |
|---|---|---|
| 共同規則「只收 A／B 級出處」 | 戰役事實（R1–R7 的 citations）**只收 A／B**；C 級只放 `leads`（線索），不進 citations、不進 battle_* 引文表；不做 C 級 migration。指揮官生平仍照 §20（生平可收具名 C） | 主管 11:38 Q1 |
| 「地點給出處裡的地名加 OSM 物件編號，不要給推估的座標」 | 允許從公有領域態勢圖**數位化**座標，一律標 `estimate:"推估"`，並記 `mapRef`（圖號／圖頁）、配準方法（二次多項式、控制點數）、誤差（留一中位數／95 百分位）、`precision_m`。文字來源的位置仍只給出處地名＋OSM 編號 | 主管 11:38 Q2；Tai 11:03 做法 |
| R2「西點軍校圖集」等級未定 | USMA Campaign Atlas 列 **B** | 主管 11:38 Q3 |
| R1 層級「集團軍／軍／師」 | 陸軍到師；海、空軍**只列指揮層級**（不列艦艇、中隊） | 主管 11:38 Q4 |
| 比軍（未特別規定） | 無 A／B 師級出處時停在**軍級**，缺口記 gaps | 主管 11:38 Q5 |
| R7「能對到人物就附代號」 | 有 bio 的附 personKey／bioId；缺的只列 `r7-missing-people.json`，本輪不研究其生平 | 主管 11:38 Q6 |
| R8「戰役起始日疆界」 | 5/10 完整切片＋ 5/10～6/4 間主權資料**實際有變**的日期切片（腳本逐日掃描得：5/15、5/18、6/1）；前線走 R4 | 主管 11:38 Q7 |
| 敦克爾克「5/10–5/25 前段是否納入請 Tai 決定」 | 主期 5/26–6/4 做到師；前段只做疆界、概略前線、階段說明，不做單位細節 | 主管 11:31 規則（PLAN §0） |
| （研究檔 gap）Ellis 出版年、戰役名稱 | 本輪以圖書館目錄核 HMSO 初版年；名稱用 Ellis／Gort／Ramsay 原文用語，查無則記 gap | 主管 11:38 Q8 |

#### 試數位化閘門

先數位化 Ellis 態勢圖 1 張（28 May，facing p. 214），記配準誤差；精度可接受才做其餘 6 張，否則停下回報（主管 11:38）。
可接受門檻（主管 2026-11-13 12:05 訂，取代執行者原提的 ≤ 5 km）：**留一法 95 百分位 ≤ 2 km**。超過門檻的圖只作參考，**不得**用於部隊位置或前線頂點。georef 輸出檔的 `threshold.passes`／features 的 `usable` 依此判定。

#### 執行中更正

- PLAN.md 寫 Gort 報告為 London Gazette Supplement 37573（1946-10-10）——**有誤**。實查 37573 是 Brooke 的報告；Gort 報告為 Supplement 35305（1941）。以 `sources.json` 的 `gort-gazette-35305` 為準（見 gaps.json）。
- Ellis 出版年：LoC 目錄 LCCN 54001808 作 London, H.M. Stat. Off., **1953**（HMSO 初版），結案（`tools/patch_ellis_catalogue.py`）。
- 試數位化閘門結果：28 May 圖 77 控制點、留一 95 百分位 0.93 km（≤ 2 km 門檻內），已續做其餘各圖。

### D-011　附錄小型大寫字母引文重摘（2026-12-01）

- 日期：2026-12-01
- Tai 原話：「好」（3 筆收）
- 決定：Ellis 附錄標題是小型大寫字母，抄錄時首字母被拆開（例「4 TH D IVISION」），§2b 核對沒過，D-006 改等級時因此退件。由 `tools/battles/requote.py --from-report dunkirk_1940` 換成原文逐字片段（原引文留在 `originalQuote`），補原文雜湊，HyperWar 轉錄本照 D-006 改記 B。
- 沒改的：`name.json` 3 筆 A 級（不是合併目標）、r3 衝突紀錄內 10 筆 A 級引文、`citationsDropped` 裡 1 筆沒過的引文（沒當出處）。
- 影響：可信程度——這 3 筆的引文由沒核對變已核對。

合併：c-94accc9ad87f 收　（r7-commanders.json ["uk-4-div", "Maj-Gen D. G. Johnson"]）
合併：c-efd373a7884d 收　（r7-commanders.json ["uk-fighter-command", "hughdowding"]）
合併：c-773672600d5f 收　（r7-missing-people.json ["Maj-Gen D. G. Johnson"]）

### D-012　data/campaigns 示意箭頭與示意線轉進 schematic.json（2026-12-01）

- 日期：2026-12-01
- Tai 原話：「好」（照建議：出處完整的 8 筆收；原檔註明推定、未核實的 4 支箭頭不收）
- 決定：由 `tools/battles/convert_schematic.py` 轉換 `data/campaigns/dunkirk_1940.json` 第 1–4 段的 attack_arrows（7）與 front_lines（5，記 kind＝line，不是接觸線）；超過 80 字的 Ellis 引文以 `tools/battles/requote.py --split` 拆成原文逐字片段（跨頁的分頁各摘一段），原引文留在 `originalQuote`。G3：示意圖形由戰役資料夾持有。
- 不收的 4 支：p2_arrow1（起點 Diksmuide、番號推定）、p3_arrow1、p3_arrow2（方向、番號推定）、p4_arrow1（終點 Teteghem 推定）。之後有出處再補，或改成只標攻擊地點。
- 線的 side 留 null（原檔只有 allied_perimeter／french_intermediate_line 標記，轉換程式只認明寫國別）；原標記留在 lineLabel。

合併：c-5472f250aca0 收　（dunkirk_1940_p1_arrow1）
合併：c-e97757ab46a0 收　（dunkirk_1940_p1_arrow2）
合併：c-ef85af3981f4 收　（dunkirk_1940_p1_arrow3）
合併：c-d127a866d839 收　（dunkirk_1940_p1_line1）
合併：c-5c287eb0c3b6 收　（dunkirk_1940_p2_line1）
合併：c-be801f440361 收　（dunkirk_1940_p3_line1）
合併：c-956f5d053050 收　（dunkirk_1940_p4_line1）
合併：c-79754de697ef 收　（dunkirk_1940_p4_line2）
合併：c-c1abf80a473a 不收　（dunkirk_1940_p2_arrow1）
合併：c-af74529f8cd9 不收　（dunkirk_1940_p3_arrow1）
合併：c-a37f533c320a 不收　（dunkirk_1940_p3_arrow2）
合併：c-fb467b268554 不收　（dunkirk_1940_p4_arrow1）

### D-013　ellis-sm-24may 原圖補回（2026-12-01）

- 日期：2026-12-01
- Tai 原話：「依照建議執行」「好」
- 決定：`UK-NWE-Flanders-14.jpg` 經 `tools/source_fetch.py` 從 HyperWar 原網址抓回（HTTP 200，sha256 dae4eca8…，1200×919，與 `digitized/ellis-sm-24may.json` 記的原圖尺寸相同），放進 `maps/`（不進版控）並登記於 `maps/SHA256SUMS.txt`；圖目錄 `file` 填上、拿掉 imageNote。
- 影響：`compare_readings.py` 第一次能比對這張圖的兩次讀圖（57 筆：一致 45、標字不同 7、第二次沒找到 4、只有第二次有 6），未逐筆處理。

合併：c-08279b0eba77 收　（map-catalog.json）

### D-014　D-006 漏改的 HyperWar 轉錄本引文補改 B（2026-12-01）

- 日期：2026-12-01
- Tai 原話：「好」（照建議 (a) 照 D-006 改；12 筆 收）
- 決定：D-006 當時合併工具不認得的位置——`name.json`（3 句）、r3 衝突對照 `conflictsWith`（1 句）、r3 `unmatchedUnits`（9 句）——裡的 HyperWar 轉錄本引文照 source-rules §2「轉錄本記 B」改 B（`gradeNote` 記原等級），缺原文雜湊的補上。由 `tools/battles/regrade.py` 產生；`merge.py` 增加 `name.json`（整個檔一筆）與「檔名#欄位」目標。
- 沒改的：uk-bef 1940-05-26 那筆的說明仍寫「Ellis（A）…以 A 為準」；改 B 後結論不變（B 仍高於 C），說明文字未改。

合併：c-afed0555ffa1 收　（r3-unit-positions.json ["uk-bef", "1940-05-26"]）
合併：c-a566fd6eccb3 收　（r3-unit-positions.json#unmatchedUnits ["23rd Division (British)", "1940-05-27", "behind the 46th/48th Divisions"]）
合併：c-7e44d3ea3478 收　（r3-unit-positions.json#unmatchedUnits ["1st Light Armoured Reconnaissance Brigade (Brig. C. W. Norman)", "1940-05-27", "Cassel / Hondegham"]）
合併：c-931fb8e31d98 收　（r3-unit-positions.json#unmatchedUnits ["12th Lancers", "1940-05-26", "Ypres"]）
合併：c-f87df014e5da 收　（r3-unit-positions.json#unmatchedUnits ["Usherforce", "1940-05-26", "Bergues"]）
合併：c-9d5ce9ea59b3 收　（r3-unit-positions.json#unmatchedUnits ["1st Army Tank Brigade (remnant, GHQ reserve)", "1940-05-27", "GHQ reserve"]）
合併：c-890caede6774 收　（r3-unit-positions.json#unmatchedUnits ["Regiment Grossdeutschland (motorised)", "1940-05-29", "Bergues area"]）
合併：c-087fe0c1ea3e 收　（r3-unit-positions.json#unmatchedUnits ["S.S. Adolf Hitler Regiment", "1940-05-29", "Bergues area"]）
合併：c-1ebd46518e70 收　（r3-unit-positions.json#unmatchedUnits ["9th and 11th Motorised Brigades (German)", "1940-05-31", "Dunkirk (under Eighteenth Army)"]）
合併：c-3b706f05b0b7 收　（r3-unit-positions.json#unmatchedUnits ["French V Corps", "1940-05-28", "Lille area"]）
合併：c-b2d01b545943 收　（name.json ["name.json"]）

### D-015　sources.json 的 Ellis 改記 B（2026-12-01）

- 日期：2026-12-01
- Tai 原話：「依照建議處理」
- 決定：D-006 只改了引文；戰役 `sources.json` 的 `ellis-war-in-france-flanders` 仍記 A，`battle_run verify` 照它標新引文等級，和登記簿（B）不一致。照 source-rules §2「轉錄本記 B」改 B（原等級與依據記在 gradeNote）；補上登記簿已有的家族 uk-army-official-bef（必要欄位）。

合併：c-054aacae0a87 收　（sources.json ["ellis-war-in-france-flanders"]）

### D-016　ellis-sm-24may 讀圖不一致處裁定（2026-12-01）

- 日期：2026-12-01
- Tai 原話：「好」（照建議：兩次以上一致且清楚的三處採用，其餘維持待查證）
- 決定：兩次讀圖不一致 14 處，以 `tools/battles/map_run/adjudicate.py` 第三次判讀（只看小塊、看不到前兩次讀法；約 1.2 萬 token、0.07 美元）。採用：(378,560) XVI（第一次 XVI、第二次 XV、第三次 XVI）；(750,654) XXXXII（第二次帶 ?）；(682,704) XXXVIII（第一次 XXX?VIII、第二次在 (700,705) 讀到 XXXVIII、第三次 XXXVIII）。原讀法留在 labelAsRead，裁定記在 adjudication；compare_readings 視為一致。其餘（XXXXIII 的 X 數、三個淡字、XX?X、11. Sch.Brig 附近、50(?) DIV、旗形符號）維持待查證。

合併：c-398637943468 收　（digitized/ellis-sm-24may.json）

### D-017　上線比例推不動，敦克爾克等人工取得的來源（2026-12-02）

- 日期：2026-12-02
- Tai 原話：先「好」（原本照建議先停敦克爾克、做淞滬；人工取得與 SHD 數位圖書館記成待辦）；隨後改為「B」（敦克爾克要先達到上線門檻，各方 80%）、「兩個都做」（Tai 取得 Jacobsen／Frieser；開 SHD 數位圖書館看有沒有公開全文）。淞滬不做，敦克爾克先完成。
- 現況：上線檢查 同盟國 55／183（30.1%）、軸心國 70／257（27.2%），門檻各 80%。空格 316 格：完全沒有紀錄 210、前後 1–2 天有位置但當天沒有 87（規則不內插）、圖有但不算 19。
- 已做：已快取 49 份原文對 111 個缺口再抄一輪（4 次 Sonnet，約 10.4 萬 token、US$0.47），全部查無，63 個缺口寫進 gaps.json（merge-2026-12-02-text-01）；找新來源一次（約 7.1 萬 token、US$0.25），沒有可合法取得的新全文（比利時官方記述已在快取、Cut of the Scythe 是同一份文件換網址；Jacobsen 英譯本與 Frieser 付費；德國聯邦檔案館軍級 KTB 只有目錄；Guderian 回憶錄到不了 B）。
- usma-13-4jun：Tai 同意補定全戰區圖，但分級在配準之後（decidedBeforeFit＝false）且只讀過一次，合併工具照規則只當參考；候選 ~/wl-battle-staging/dunkirk_1940/candidates/2026-12-02-map-theatre-01.json 不合併，擱著（最多 8 格，需 Tai 另准例外＋第二次讀圖）。
- 待辦：
  - (a) Tai 人工取得 Jacobsen《Dunkirk: German Operations in France 1940》或 Frieser《Blitzkrieg-Legende》後登記、抄錄。
    - 要能讀出文字的檔案（PDF 或無 DRM 的 EPUB；紙本則拍或掃描相關章節，附頁碼）。Everand 只能線上看，不適用；不解除 DRM。
    - 交檔時附取得日期與版本（出版社、年份、ISBN）；等級與來源家族列給 Tai 決定。
    - source_fetch.py 目前只能從網址抓，收本機檔案進共用快取需加一個不連網的小功能，改之前先請 Tai 同意。
  - (b) 法國國防部數位圖書館（bibliotheques-numeriques.defense.gouv.fr）：2026-12-02 程式連線被拒（ECONNREFUSED，文件頁與首頁都一樣），記為 blocked，不繞過。同日 Tai 同意（「兩個都做，2 設 0.5 美元上限」）另找 NARA 繳獲德軍文件膠捲（T-311～T-315）的公開掃描：一次 Sonnet 約 4 萬 token、US$0.18，只找到目錄（archives.gov 膠捲指南、聯邦檔案館條目），沒有可直接開的作戰日誌掃描。同日 Tai 用自己的瀏覽器開首頁也打不開（Tai 原話：「A的那個網址打不開」），這條路暫時不通。Tai 若之後用自己的瀏覽器打得開，有 1940 年 5–6 月法國北部的作戰文件全文，就存檔交來，登記為人工取得。
