# 匯入報告：dunkirk-1940

由 `tools/import_battle_data.py` 產生，來源 `data/seed/battles/dunkirk_1940/`。這份報告列出「來源檔有、但展示頁用不上或只能降級使用」的部分，是給主線補資料用的。

| 項目 | 來源檔 | 匯入 | 說明 |
|---|---|---|---|
| 名冊單位（R1） | 92 | 91 | 未匯入 1 個標為查無：de-luftflotte-2；只有一個來源的 64 個；其中非正式（依圖上標號推定身分）25 個 |
| 指揮官（R7） | 41 | 41 | |
| 文字位置（R3） | 243 | 242 | 其中 125 筆畫上地圖（該單位當天沒有圖上位置、且關係表示部隊所在）；其餘只顯示在單位卡片 |
| 非正式位置（只有 C 級出處） | 1 | 0 | 標「非正式」、不入庫、不算上線標準；同日已有正式位置而不上圖 1 筆：uk-bef 1940-05-26 Cassel |
| 態勢圖 | 16 | 12 | 未通過配準門檻不用：usma-13-4jun；同日多張只取一張的標註 |
| 圖上標註 | 763 | 496 | **已對到名冊 371 個**；其餘 0 個位置歸成 0 個「圖上標註」 |
| 前線（R4 主期，讀圖） | 27 | 27 | 推估，虛線 |
| 前線（R4 文字：前段＋主期無圖日） | 7＋1 | 9 | 推估，城鎮連線 |
| 交戰（R5） | 28 | 18 | 未匯入：cand-hannut（第二輪待補（兩輪搜尋查無，Tai 2026-11-24））；cand-sedan（第二輪待補（兩輪搜尋查無，Tai 2026-11-24））；cand-dinant（第二輪待補（兩輪搜尋查無，Tai 2026-11-24））；cand-gembloux（第二輪待補（兩輪搜尋查無，Tai 2026-11-24））；cand-stonne（第二輪待補（兩輪搜尋查無，Tai 2026-11-24））；cand-montcornet（第二輪待補（兩輪搜尋查無，Tai 2026-11-24））；cand-abbeville（第二輪待補（兩輪搜尋查無，Tai 2026-11-24））；cand-arras（第二輪待補（兩輪搜尋查無，Tai 2026-11-24））；cand-aa（第二輪待補（兩輪搜尋查無，Tai 2026-11-24））；cand-boulogne（第二輪待補（兩輪搜尋查無，Tai 2026-11-24））；cand-abb2（第二輪待補（兩輪搜尋查無，Tai 2026-11-24）） |
| 據點（R6） | 23 | 22 筆／15 處 | 控制方未載的 8 筆照樣帶入，標待查證 |

## 沒有上圖的圖上標註

師以下（旅、團、營）不上圖（憲法 Decision 5）：56 個位置、52 種標號：1 GDS B?、1 Gds Bde、1 HAA Regt、10 BDE、11 BDE、11 Mot Bde、110 RI、12 BDE、126 BDE、129 RI、137 RI、138 BDE、139 BDE、139 Bde、14 A/Tk Regt、14 Ter Regt、145 Bde Gp、15 Regional Regt、150 BDE、150 RI、151 BDE、151 Bde、16 & 53 Fd Regts、16 Fd Regt、18 Fd Regt、19 Fd Regt、2 Fd Regt、208 RI、22 Fd Regt、225 RI、27 A Fd Regt、270 RI、3 BDE、30 Fd Regt、310 RI、341 RI、407 AR、48 RI、53 Fd Regt、65 RI、7 & 76 Fd Regt、7 Gds Bde、8 BDE、8 Zouaves、88 A Fd Regt、9 BDE、91 & 92 Fd Regts、92 Fd Regt、GRD 9?、Mot Regt "Grossdeutschland"、Recce G? GRD 92、SS "Adolf Hitler" Regt。

## 沒對到名冊的圖上標註（待辦）

設計規則 R2：不上圖、不進清單。142 個位置、100 種標號。補上 `unitKey` 後重跑就會掛到名冊單位上。
德「?」×6、盟「THIRD」×4、德「2」×3、德「C」×3、盟「FOURTH」×3、盟「I」×3、盟「NINTH」×3、德「SECOND」×3、盟「SECOND」×3、盟「SEVENTH」×3、盟「SFF」×3、德「SIXTEENTH」×3、盟「1 DWR」×2、盟「1 E Lan R」×2、盟「1 KSLI」×2、盟「1 Loyals」×2、德「1, 28, 8, 83」×2、盟「2 Hamps」×2、盟「2/5 Foresters」×2、盟「2/5 Leicesters」×2、盟「5 Border」×2、盟「9 Foresters」×2、盟「III」×2、德「NINTH」×2、盟「SIXTH」×2、德「TWELVE」×2、盟「」×1、德「1 ARMY」×1、盟「1 Coldm Gds」×1、盟「1 Gren Gds」×1、盟「1 KOSB」×1、盟「1 S Lan R」×1、盟「1 Suffolk」×1、盟「1/6 S Staffords」×1、盟「1/6 Surreys」×1、德「12」×1、德「12 ARMY」×1、德「16 ARMY」×1、德「2 ARMY」×1、盟「2 Bedfs Herts」×1、盟「2 C?」×1、盟「2 DCLI」×1、盟「2 E Yorks」×1、盟「2 Gren Gds」×1、盟「2 Lincolns」×1、盟「2 RF」×1、盟「2 RUR」×1、盟「21 C.I.DIV」×1、盟「3 Gren Gds」×1、盟「4 E Yorks」×1、盟「4 Green Howards」×1、盟「4 NF」×1、盟「4 R Berks」×1、盟「5 Green Howards」×1、德「6 (Flank-guard)」×1、盟「6 Bw」×1、盟「6 DLI」×1、盟「6 Lincolns」×1、盟「6 Y&L」×1、德「68 DIV」×1、德「7 ARMY」×1、盟「8 DLI」×1、盟「88 A Fd R?」×1、盟「9 DLI」×1、盟「? Own」×1、盟「ADAMFORCE」×1、德「ARMY GROUP C」×1、盟「Det 2 Foresters」×1、盟「EIGHTH」×1、盟「FIFTH」×1、德「FIRST」×1、盟「FRENCH FIRST ARMY」×1、盟「FRENCH SECOND ARMY」×1、盟「FRENCH SEVENTH ARMY」×1、盟「FRENCH SIXTH ARMY」×1、德「I」×1、盟「I & II」×1、德「II」×1、德「III」×1、德「IV」×1、盟「IX CORPS」×1、盟「King's Own」×1、德「SEVENTH」×1、盟「SIXTH RES.」×1、盟「TENTH」×1、德「TWELFTH」×1、德「V」×1、盟「V」×1、德「VI」×1、德「VII」×1、德「VIII」×1、德「XI」×1、德「XIII」×1、德「XVII」×1、德「XVIII」×1、德「XXVII」×1、德「XXX?VIII」×1、德「XXXX」×1、德「XXXX?III」×1、德「XXXXII」×1

## 示意圖形

示意箭頭與航線 7 個（取自 `data/campaigns/dunkirk_1940.json` 的進攻箭頭與主線資料夾的 `schematic.json`，每個都掛在官方戰史引文上；只表示方向或走向，不是實際路線）。
沒有畫的 5 支：dunkirk_1940_p1_line1（示意線：allied_west_flank，不是接觸線，展示頁還沒有畫法）；dunkirk_1940_p2_line1（示意線：allied_perimeter，不是接觸線，展示頁還沒有畫法）；dunkirk_1940_p3_line1（示意線：allied_perimeter，不是接觸線，展示頁還沒有畫法）；dunkirk_1940_p4_line1（示意線：allied_perimeter_forward，不是接觸線，展示頁還沒有畫法）；dunkirk_1940_p4_line2（示意線：french_intermediate_line，不是接觸線，展示頁還沒有畫法）。

## 還缺什麼

1. **圖上標註沒有對到名冊**：0 個位置的 `unitKey` 都是空的。補上之後重跑，這些位置就會直接掛到名冊單位上，卡片才看得到指揮官與出處。
2. **沒有控制區**：來源檔沒有可以圍成面的前線（主期各日是分段的線，5/30 之後沒有線），所以地圖不塗陣營底色。
3. **疆界（R8）只有紀錄編號**，沒有幾何；展示頁離線讀不到，底圖仍是現代國界。
4. **查不到座標的地名**：無。
5. **主期六個階段沒有摘要文字**（研究檔只有名稱與起訖）。
