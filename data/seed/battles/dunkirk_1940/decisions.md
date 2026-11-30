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

## 退役的建置程式（全部）

`dunkirk_1940_gaps_arrows.py`, `dunkirk_1940_gaps_bios.py`
