# poland_1939 決定紀錄

格式照 `demos/battle-v2.5/DATA-WORKFLOW.md` 第 6 節（G8，Tai 2026-11-30）：每筆附編號、日期、原話、內容、影響哪些檔案；只新增不刪改，改決定就新增一筆並註明取代哪一筆。來源規則寫在 `docs/source-rules.md`，這裡只引用條號。

## 搬自已退役的建置程式（2026-11-30）

G1（Tai 2026-11-30「選Ａ」）：seed 是唯一的資料來源，建置程式退役。這些程式已無法重跑（seed 格式改過、需要的原文不在 `.dev/`），所以沒有比對輸出，直接刪除；程式碼留在 git 歷史（刪除前最後一版：commit `185a2519`）。
下面逐字照抄程式裡的說明與決定相關註解。文中的「主管」照原文保留，它指誰沒有另外查證。日期與原話照原文，沒有另外查證。這些決定的結果已經在 seed 裡（各筆的 note、`battle.config.json`、`gaps.json`）。

### D-001　poland_1939_gaps_bios.py

- 日期：2026-11-13
- 原話：見下方逐字摘錄（搬自程式，非直接取自 Tai）
- 影響的檔案：見說明

程式說明：

```
poland_1939：r7-missing-people 的 24 位指揮官尚無生平主檔，依主管 2026-11-13 20:22「不補，只標 gap」寫入 gaps.json。
只追加、以 target 去重；不改 r7 檔、不建生平。
用法：python3 -I tools/battles/builders/poland_1939_gaps_bios.py poland_1939
```

決定相關的程式行：

```
L18: "note": f"{p['name']}（{p.get('nameZh') or '—'}，{p.get('unitKey') or '—'}）尚無 leader_bios 生平主檔；依主管 2026-11-13 20:22 不補，只標待查證缺口",
```

### D-002　poland_1939_r4.py

- 日期：2026-11-13
- 原話：見下方逐字摘錄（搬自程式，非直接取自 Tai）
- 影響的檔案：見說明

程式說明：

```
poland_1939 R4 文字頂點（r4-text-vertices.json）與 battle.config r4.dateGapNotes的建置腳本（由 .dev/battle/poland/build/r4.py 複製；引文經 tools/battles/citelib.py 逐字定位）。
用法：python3 -I tools/battles/builders/poland_1939_r4.py poland_1939（可重跑；重跑後須再跑 verify_quotes／crosscheck／mark_fields --apply）
```

決定相關的程式行：

```
L27: # ── 主管 2026-11-13 20:22：停止配準，改以文字＋地名座標畫近似前線（文字推定、待查證）。點位由 claude -p 自 Kennedy 摘出（.dev/battle/poland/work/fronts/）。
L56: _g.update({"1939-09-01": "9/1 起始態勢＝開戰時國界，見 R8 疆界切片；文字只有 Danzig 一點，不另畫前線（文字推定，主管 20:22）",
```

### D-003　poland_1939_staging.py

- 日期：2026-11-18
- 原話：見下方逐字摘錄（搬自程式，非直接取自 Tai）
- 影響的檔案：見說明

程式說明：

```
poland_1939：併入 2026-11-18 battle_run staging 的候選（只收 usability-review.json 的 usable 清單）。
用法：python3 -I tools/battles/builders/poland_1939_staging.py poland_1939 [--stage DIR]
     預設 DIR＝~/wl-battle-staging/poland_1939。可重跑：先移除上次併入的紀錄（mergedFrom 標記），再重新寫入。
     重跑後跑 tools/battles/osm_coords.py（補座標，必要時再跑一次本檔）、build_r4.py、verify_quotes.py（不加 --apply）、crosscheck.py --apply。
做法（~/wl-battle-staging/poland_1939/MERGE-NOTES.md 第 3 點）：
  - 只取 USABLE 列出的候選，且 verify.status 必須是 pass／pass-reuse；review、notUsable 不併（review 兩筆待 Tai 裁示）。
  - 去掉 staging 專用欄位（gapId、snippet、verify、verifyWarn、verifyFail、staging、reusesExistingCitation、placeOsmNeeded、osmNeeded、placeOsmBy）。
  - Kennedy 引文的 locator／url 依已快取原文（.dev/battle-cache）重新定位到頁碼與實際所在的 HyperWar 檔（staging 一律寫成 Chronology）。
  - 地名一律對 osm-places.json（缺的已用 osm_lookup.py 查過），座標取 coords 或查詢結果。
  - 新來源寫進 sources.json；家族、立場寫在 battle.config.json（手動文字編輯，Tai 2026-11-18／11-25 裁示）。
  - gaps-candidates.json 的 noFind／fetch blocked／sourcesRejected／notes 併入 gaps.json（避免重試）。
```

決定相關的程式行：

```
L181: raise SystemExit(f"{e['key']}：既有止日 {e['period'].get('end')} 與候選 {c['period']['end']} 不同，兩說要並存，先列給 Tai")
L221: continue  # Tai 2026-11-18 已裁示：自成 us-wd-g2-1942
```

## 退役的建置程式（全部）

`poland_1939_gaps_bios.py`, `poland_1939_gaps_r1r7.py`, `poland_1939_name.py`, `poland_1939_r1r7.py`, `poland_1939_r356.py`, `poland_1939_r4.py`, `poland_1939_staging.py`
