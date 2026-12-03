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


### D-004　階段 phases.json 建立、轉錄本等級改 B（2026-12-01）

- 日期：2026-12-01
- Tai 原話：「依照建議」（同日先後回覆「好」「依照建議」「依照建議」）
- 決定：
  - 主期 4 段照 data/campaigns/poland_1939.json；迄日改為含當天。由 `tools/battles/convert_phases.py` 轉換（G3：階段由戰役資料夾持有，`data/campaigns/` 之後改由它產生）。
  - 沒過 §2b 的引文用 `tools/battles/requote.py` 從原文摘逐字片段（原引文留在 `originalQuote`）；逐筆對照在 staging 的 `*-requote.md`。
  - HyperWar 上的轉錄本照 `source-rules.md` §2「轉錄本記 B」記 B，登記進全專案來源登記簿（`data/source-registry.jsonl`）。
- 影響：`phases.json`（新建）、`data/source-registry.jsonl`、`merge-log.jsonl`。

合併：c-6d9bf9afe726 收　（2026-12-01-source-grade-01.json：source-registry kennedy-dapam-20-255）
合併：c-c32c88453409 收　（2026-12-01-text-phases-01-requote.json：phases.json poland_1939_p1）
合併：c-7ef59ca4063b 收　（2026-12-01-text-phases-01-requote.json：phases.json poland_1939_p2）
合併：c-a89690a65e2a 收　（2026-12-01-text-phases-01-requote.json：phases.json poland_1939_p3）
合併：c-ee216c83b827 收　（2026-12-01-text-phases-01-requote.json：phases.json poland_1939_p4）


### D-005　關鍵時刻（2026-12-01）

- 日期：2026-12-01
- Tai 原話：「繼續」後，Tai 2026-12-01 在選單中勾選（每場 4 個）
- 決定：上線標準的關鍵日＝階段起訖（phases.json）＋下列關鍵時刻（Q3、design R6）。出處指向 seed 既有紀錄，可信程度照 crosscheck 判定。上線前另做截圖確認（Q15）。
- 影響：`checks/launch-check.json`（關鍵日）。

關鍵時刻：1939-09-09　布楚拉河會戰（出處：r5-engagements.json 布楚拉河會戰（庫特諾包圍戰）1939-09-09）
關鍵時刻：1939-09-21　利沃夫交給蘇軍（出處：r6-site-control.json Lwow 1939-09-21（易手→soviet））
關鍵時刻：1939-09-27　華沙投降（出處：r6-site-control.json Warsaw 1939-09-27（易手→axis））
關鍵時刻：1939-10-06　科克之戰結束（出處：r6-site-control.json Kock 1939-10-06（易手→axis）；r5-engagements.json 科克之戰）


### D-006　Kennedy（DA Pam 20-255） HyperWar 轉錄本引文改記 B（2026-12-01）

- 日期：2026-12-01
- Tai 原話：「好」（要照規則整批改嗎？→ 好；85 筆重摘引文 → 好）
- 決定：照 `source-rules.md` §2「轉錄本記 B」（Tai 2026-11-29），seed 各檔引用 Kennedy（DA Pam 20-255） HyperWar 轉錄本的引文由 A 改 B（`gradeNote` 記原等級）。由 `tools/battles/regrade.py` 產生修改候選；沒過 §2b 的引文用 `tools/battles/requote.py` 換成原文逐字片段（原引文留在 `originalQuote`）。修改前版本存在 `merge-log.jsonl` 的 `previous`。
- 沒改的：合併預演退件的（附錄小型大寫字母抽字斷開）照舊；`phase-leadin.json` 已由 `phases.json` 取代、`name.json` 不是合併目標；推導檔 `r4-fronts.json` 另以 `build_r4.py` 重推。
- 影響：可信程度——只靠這份來源的紀錄由已查證變待查證。上線標準檢查不受影響（B 照算）。

合併：c-f8eac7ece354 收　（r1-units.json ["de-okh"]）
合併：c-c8929e5fdf0f 收　（r1-units.json ["de-hgr-nord"]）
合併：c-4428d05659bb 收　（r1-units.json ["de-hgr-sued"]）
合併：c-539856764334 收　（r1-units.json ["de-3-armee"]）
合併：c-a01d5e530837 收　（r1-units.json ["de-4-armee"]）
合併：c-8591671f93b4 收　（r1-units.json ["de-8-armee"]）
合併：c-afc3e99620b1 收　（r1-units.json ["de-10-armee"]）
合併：c-a010e61c51c7 收　（r1-units.json ["de-14-armee"]）
合併：c-e0de3219e38e 收　（r1-units.json ["de-luftflotte-1"]）
合併：c-bd0c50df9afd 收　（r1-units.json ["de-luftflotte-4"]）
合併：c-75a25138f697 收　（r1-units.json ["de-i-ak"]）
合併：c-957a7d6a1763 收　（r1-units.json ["de-korps-wodrig"]）
合併：c-316f9803df32 收　（r1-units.json ["de-xxi-ak"]）
合併：c-8cfc9ffec651 收　（r1-units.json ["de-korps-brand"]）
合併：c-d3fb886001c7 收　（r1-units.json ["de-xix-ak"]）
合併：c-765736716a78 收　（r1-units.json ["de-ii-ak"]）
合併：c-dffcd2e4584a 收　（r1-units.json ["de-iii-ak"]）
合併：c-dbb8f16fae73 收　（r1-units.json ["de-xiii-ak"]）
合併：c-fd34be2f899e 收　（r1-units.json ["de-x-ak"]）
合併：c-de63ea8e1745 收　（r1-units.json ["de-xv-ak"]）
合併：c-84788e4d5ad6 收　（r1-units.json ["de-iv-ak"]）
合併：c-dc43a657f2f2 收　（r1-units.json ["de-xvi-ak"]）
合併：c-00c20b6f9567 收　（r1-units.json ["de-xi-ak"]）
合併：c-7b961a44d347 收　（r1-units.json ["de-xiv-ak"]）
合併：c-aca31574a1c7 收　（r1-units.json ["de-xviii-ak"]）
合併：c-6081e2f1fb4c 收　（r1-units.json ["de-xvii-ak"]）
合併：c-779a1fd2164b 收　（r1-units.json ["de-viii-ak"]）
合併：c-ae10d1331752 收　（r1-units.json ["de-vii-ak"]）
合併：c-b7e110fcd4b6 收　（r1-units.json ["de-xxii-ak"]）
合併：c-e850b9d985d7 收　（r1-units.json ["de-gruppe-falkenhorst"]）
合併：c-ca9eb7d1ec54 收　（r1-units.json ["de-gruppe-gienanth"]）
合併：c-ff4178017e60 收　（r1-units.json ["de-pz-div-kempf"]）
合併：c-80ebcb2e7f77 收　（r1-units.json ["de-10-pz-div"]）
合併：c-772c11b3d92e 收　（r1-units.json ["de-3-pz-div"]）
合併：c-104d66d032a2 收　（r1-units.json ["de-20-mot-div"]）
合併：c-ae17fe8a9842 收　（r1-units.json ["de-2-mot-div"]）
合併：c-6367ec02ecb3 收　（r1-units.json ["de-4-pz-div"]）
合併：c-b0b0857944f4 收　（r1-units.json ["de-1-pz-div"]）
合併：c-dcdff30bc5a9 收　（r1-units.json ["de-2-pz-div"]）
合併：c-ba8ec2c7f122 收　（r1-units.json ["de-1-geb-div"]）
合併：c-0e83f2ede6a3 收　（r1-units.json ["de-50-inf-div"]）
合併：c-a012ef6c4314 收　（r1-units.json ["pl-naczelny-wodz"]）
合併：c-d380aec8bddb 收　（r1-units.json ["pl-armia-modlin"]）
合併：c-9173b0344557 收　（r1-units.json ["pl-sgo-narew"]）
合併：c-30112f630037 收　（r1-units.json ["pl-armia-pomorze"]）
合併：c-44bcc03e88c6 收　（r1-units.json ["pl-armia-poznan"]）
合併：c-09565dfddffa 收　（r1-units.json ["pl-armia-lodz"]）
合併：c-84e34a02683b 收　（r1-units.json ["pl-armia-krakow"]）
合併：c-d8cc952db09d 收　（r1-units.json ["pl-armia-karpaty"]）
合併：c-51231d166bfd 收　（r1-units.json ["pl-sgo-polesie"]）
合併：c-62e3f1fa98c7 收　（r1-units.json ["pl-obrona-warszawy"]）
合併：c-483237cdf78f 收　（r1-units.json ["pl-obrona-modlina"]）
合併：c-c04b1ab35ede 收　（r1-units.json ["pl-low"]）
合併：c-1a5a26c1e200 收　（r1-units.json ["pl-rejon-umocniony-hel"]）
合併：c-46fbee592f02 收　（r1-units.json ["pl-westerplatte"]）
合併：c-ec497d7a33e2 收　（r1-units.json ["pl-obrona-lwowa"]）
合併：c-3b460c5527ce 收　（r1-units.json ["pl-7-dp"]）
合併：c-2b49f7451a32 收　（r1-units.json ["pl-6-dp"]）
合併：c-7735d241ca89 收　（r1-units.json ["pl-21-dpg"]）
合併：c-d9c3e85f1759 收　（r1-units.json ["pl-23-dp"]）
合併：c-fd0c8cff616e 收　（r1-units.json ["pl-9-dp"]）
合併：c-b16d05471d5b 收　（r1-units.json ["pl-27-dp"]）
合併：c-1e2642262cc9 收　（r1-units.json ["pl-16-dp"]）
合併：c-0433987728f3 收　（r1-units.json ["pl-10-dp"]）
合併：c-3d7f270e5a64 收　（r1-units.json ["pl-28-dp"]）
合併：c-d4a9f5144dc0 收　（r1-units.json ["pl-30-dp"]）
合併：c-f27e5b88501a 收　（r1-units.json ["pl-14-dp"]）
合併：c-5ff3898c05a3 收　（r1-units.json ["pl-25-dp"]）
合併：c-f77cf4bab9a2 收　（r1-units.json ["pl-5-dp"]）
合併：c-86f9244bdd02 收　（r1-units.json ["pl-12-dp"]）
合併：c-3a877810075c 收　（r1-units.json ["su-belorussian-front"]）
合併：c-b88ceabd2a18 收　（r1-units.json ["su-ukrainian-front"]）
合併：c-1fca9763fa17 收　（r3-unit-positions.json ["pl-armia-modlin", "1939-09-01"]）
合併：c-d54eb6759c3e 收　（r3-unit-positions.json ["de-i-ak", "1939-09-02"]）
合併：c-c4ca0ecc0f8f 收　（r3-unit-positions.json ["de-i-ak", "1939-09-03"]）
合併：c-5632024965cf 收　（r3-unit-positions.json ["de-korps-wodrig", "1939-09-03"]）
合併：c-199855c7ac8c 收　（r3-unit-positions.json ["de-xxi-ak", "1939-09-02"]）
合併：c-9a01b67f3cd9 收　（r3-unit-positions.json ["pl-16-dp", "1939-09-03"]）
合併：c-e1a4bcf9244f 收　（r3-unit-positions.json ["de-4-pz-div", "1939-09-08"]）
合併：c-e5371656287c 收　（r3-unit-positions.json ["de-8-armee", "1939-09-07"]）
合併：c-d829485c3c6b 收　（r3-unit-positions.json ["de-8-armee", "1939-09-11"]）
合併：c-c7f34fbce892 收　（r3-unit-positions.json ["pl-armia-poznan", "1939-09-11"]）
合併：c-bda115fb8433 收　（r3-unit-positions.json ["de-10-armee", "1939-09-09"]）
合併：c-1cdac6cddb56 收　（r3-unit-positions.json ["de-hgr-sued", "1939-09-13"]）
合併：c-49cb024148f9 收　（r3-unit-positions.json ["de-10-pz-div", "1939-09-14"]）
合併：c-35ae2711d499 收　（r3-unit-positions.json ["de-20-mot-div", "1939-09-17"]）
合併：c-2c6a4ecc4b4d 收　（r3-unit-positions.json ["de-3-pz-div", "1939-09-17"]）
合併：c-09d2eaf90ac1 收　（r3-unit-positions.json ["de-1-geb-div", "1939-09-12"]）
合併：c-c03ff4a7c9da 收　（r3-unit-positions.json ["de-xviii-ak", "1939-09-14"]）
合併：c-9308990bac64 收　（r3-unit-positions.json ["pl-low", "1939-09-14"]）
合併：c-8ee13951fa13 收　（r3-unit-positions.json ["pl-obrona-warszawy", "1939-09-27"]）
合併：c-b441a8395ed3 收　（r3-unit-positions.json ["pl-obrona-modlina", "1939-09-29"]）
合併：c-600152dee844 收　（r3-unit-positions.json ["pl-rejon-umocniony-hel", "1939-10-01"]）
合併：c-29a3916c2973 收　（r3-unit-positions.json ["pl-sgo-polesie", "1939-10-04"]）
合併：c-091ef16a290d 收　（r3-unit-positions.json ["de-viii-ak", "1939-09-13"]）
合併：c-7cfe15f882a7 收　（r3-unit-positions.json ["de-iv-ak", "1939-09-15"]）
合併：c-16452f28fa25 收　（r4-text-vertices.json ["1939-10-01", "de|su", "de-su-demarcation-1939-10-01"]）
合併：c-e5261daaddff 收　（r4-text-vertices.json ["1939-09-05", "de", "de-advance-1939-09-05-text"]）
合併：c-739d9a5338f5 收　（r4-text-vertices.json ["1939-09-10", "de", "de-advance-1939-09-10-text"]）
合併：c-dcf3cfb7f282 收　（r4-text-vertices.json ["1939-09-17", "de", "de-advance-1939-09-17-text"]）
合併：c-f808dc674508 收　（r4-text-vertices.json ["1939-09-03", "de", "de-front-1939-09-03-text"]）
合併：c-8149e5c55c27 收　（r5-engagements.json ["westerplatte"]）
合併：c-83b53baf436a 收　（r5-engagements.json ["mlawa"]）
合併：c-b7842e5be63f 收　（r5-engagements.json ["tuchola"]）
合併：c-9939aa19759d 收　（r5-engagements.json ["wizna"]）
合併：c-384c52c8bfc1 收　（r5-engagements.json ["warsaw"]）
合併：c-b128e258a3b5 收　（r5-engagements.json ["bzura"]）
合併：c-1e6a58a22a05 收　（r5-engagements.json ["radom"]）
合併：c-8efdcf332b41 收　（r5-engagements.json ["lwow"]）
合併：c-e170e006518b 收　（r5-engagements.json ["brzesc"]）
合併：c-9effbc38bf81 收　（r5-engagements.json ["gdynia-oksywie"]）
合併：c-9f7590b53232 收　（r5-engagements.json ["modlin"]）
合併：c-375071b52f1f 收　（r5-engagements.json ["hel"]）
合併：c-ca47a781fd6b 收　（r5-engagements.json ["kock"]）
合併：c-df61c6256bd4 收　（r6-site-control.json ["Danzig", "1939-09-01"]）
合併：c-5b2537bd9789 收　（r6-site-control.json ["Mlawa defenses", "1939-09-03"]）
合併：c-4e45ebfdce5c 收　（r6-site-control.json ["Wejherowo", "1939-09-09"]）
合併：c-c437a4edb35c 收　（r6-site-control.json ["Puck (Putzig)", "1939-09-09"]）
合併：c-e3b2997db1cf 收　（r6-site-control.json ["Gdynia", "1939-09-14"]）
合併：c-d4abf799178d 收　（r6-site-control.json ["Brzesc (Citadel)", "1939-09-17"]）
合併：c-09abfc311b9d 收　（r6-site-control.json ["Oksywie", "1939-09-19"]）
合併：c-6dfff3cb1cc3 收　（r6-site-control.json ["Lwow", "1939-09-21"]）
合併：c-79c57804f556 收　（r6-site-control.json ["Warsaw", "1939-09-27"]）
合併：c-d04b89c5a52f 收　（r6-site-control.json ["Modlin", "1939-09-29"]）
合併：c-6c69f73a9aa7 收　（r6-site-control.json ["Hela", "1939-10-01"]）
合併：c-686e28181ed8 收　（r6-site-control.json ["Kock", "1939-10-06"]）
合併：c-7222236f2081 收　（r6-site-control.json ["Cracow", "1939-09-06"]）
合併：c-0035bebe9f3c 收　（r7-commanders.json ["de-okh", "walthervonbrauchitsch"]）
合併：c-c9c26086b785 收　（r7-commanders.json ["de-hgr-nord", "fedorvonbock"]）
合併：c-0957b9932ffb 收　（r7-commanders.json ["de-hgr-sued", "gerdvonrundstedt"]）
合併：c-ce5598133a5c 收　（r7-commanders.json ["de-3-armee", "georgvonkuchler"]）
合併：c-dc642119942f 收　（r7-commanders.json ["de-4-armee", "gunthervonkluge"]）
合併：c-39e68677ed31 收　（r7-commanders.json ["de-8-armee", "Johannes Blaskowitz"]）
合併：c-fc36de168bb9 收　（r7-commanders.json ["de-10-armee", "Walther von Reichenau"]）
合併：c-312e32709a38 收　（r7-commanders.json ["de-14-armee", "wilhelmlist"]）
合併：c-450a698917ec 收　（r7-commanders.json ["de-luftflotte-1", "albertkesselring"]）
合併：c-0f7bfcd195c2 收　（r7-commanders.json ["de-luftflotte-4", "Alexander Löhr"]）
合併：c-402bb690a8e9 收　（r7-commanders.json ["de-xix-ak", "heinzguderian"]）
合併：c-25f28660b414 收　（r7-commanders.json ["de-korps-wodrig", "Wodrig"]）
合併：c-07826456a1b7 收　（r7-commanders.json ["de-korps-brand", "Brand"]）
合併：c-9597687f6478 收　（r7-commanders.json ["de-gruppe-falkenhorst", "Falkenhorst"]）
合併：c-4128651ee9b3 收　（r7-commanders.json ["de-gruppe-gienanth", "Gienanth"]）
合併：c-2d1d589adee6 收　（r7-commanders.json ["de-pz-div-kempf", "Kempf"]）
合併：c-b27980a50750 收　（r7-commanders.json ["pl-armia-modlin", "Emil Krukowicz-Przedrzymirski"]）
合併：c-50bf844ed443 收　（r7-commanders.json ["pl-sgo-narew", "Czesław Młot-Fijałkowski"]）
合併：c-a61d29bca203 收　（r7-commanders.json ["pl-armia-pomorze", "Władysław Bortnowski"]）
合併：c-784d1a887f96 收　（r7-commanders.json ["pl-armia-poznan", "Tadeusz Kutrzeba"]）
合併：c-099c5af91345 收　（r7-commanders.json ["pl-armia-lodz", "Juliusz Rómmel"]）
合併：c-e1c661850427 收　（r7-commanders.json ["pl-obrona-warszawy", "Juliusz Rómmel"]）
合併：c-fb073d1f7a56 收　（r7-commanders.json ["pl-armia-krakow", "Antoni Szylling"]）
合併：c-53482e5f5b24 收　（r7-commanders.json ["pl-armia-karpaty", "Kazimierz Fabrycy"]）
合併：c-edd154b3c61f 收　（r7-commanders.json ["pl-obrona-modlina", "Thommée"]）
合併：c-18db56e8b3cd 收　（r7-commanders.json ["pl-rejon-umocniony-hel", "Józef Unrug"]）
合併：c-62702b302ae9 收　（r7-commanders.json ["pl-low", "Stanisław Dąbek"]）
合併：c-cd8b4bf79cdd 收　（r7-commanders.json ["su-belorussian-front", "Kovalev"]）
合併：c-35cbd297d659 收　（r7-commanders.json ["su-ukrainian-front", "semyontimoshenko"]）
合併：c-af35cf18edc8 收　（r7-missing-people.json ["Johannes Blaskowitz"]）
合併：c-eacdb0da2a9c 收　（r7-missing-people.json ["Walther von Reichenau"]）
合併：c-1474c1780901 收　（r7-missing-people.json ["Alexander Löhr"]）
合併：c-a3506a3387a9 收　（r7-missing-people.json ["Wodrig"]）
合併：c-407eddd0bcc3 收　（r7-missing-people.json ["Brand"]）
合併：c-ef05f060597d 收　（r7-missing-people.json ["Falkenhorst"]）
合併：c-5e4b3659998b 收　（r7-missing-people.json ["Gienanth"]）
合併：c-f63947549342 收　（r7-missing-people.json ["Kempf"]）
合併：c-10096820fa7e 收　（r7-missing-people.json ["Emil Krukowicz-Przedrzymirski"]）
合併：c-5552aecd9f1f 收　（r7-missing-people.json ["Czesław Młot-Fijałkowski"]）
合併：c-d2318f6f90e0 收　（r7-missing-people.json ["Władysław Bortnowski"]）
合併：c-7d9d2e47683a 收　（r7-missing-people.json ["Tadeusz Kutrzeba"]）
合併：c-851bbeb6e457 收　（r7-missing-people.json ["Juliusz Rómmel"]）
合併：c-40969b761413 收　（r7-missing-people.json ["Antoni Szylling"]）
合併：c-cc98e016b794 收　（r7-missing-people.json ["Kazimierz Fabrycy"]）
合併：c-47a7d4ded8d7 收　（r7-missing-people.json ["Thommée"]）
合併：c-7862ce0de297 收　（r7-missing-people.json ["Józef Unrug"]）
合併：c-9b8c57f023d8 收　（r7-missing-people.json ["Stanisław Dąbek"]）
合併：c-2bd738afff65 收　（r7-missing-people.json ["Kovalev"]）


### D-007　r4-fronts.json 重推（2026-12-01）

- 日期：2026-12-01
- Tai 原話：「好」（照建議：波蘭收、敦克爾克不收）
- 決定：`tools/battles/build_r4.py` 重推的 `r4-fronts.json`：照新等級重推，前線文字頂點引文等級改 B。
- 影響：`r4-fronts.json`。

合併：c-2e9e204170e7 收


### D-008　示意圖形 schematic.json 建立（2026-12-01）

- 日期：2026-12-01
- Tai 原話：「繼續」（三項照建議）
- 決定：由 data/campaigns/poland_1939.json 的 attack_arrows 與 front_lines 轉換（tools/battles/convert_schematic.py，§6b E3）；5 筆引文換成原文逐字片段（requote）。

合併：c-8b3a79205be9 收　（schematic.json ["poland_1939_p1_arrow1"]）
合併：c-c42f9d062e3f 收　（schematic.json ["poland_1939_p2_arrow1"]）
合併：c-7e7294ba7cf6 收　（schematic.json ["poland_1939_p2_arrow2"]）
合併：c-291b0f599f87 收　（schematic.json ["poland_1939_p2_arrow3"]）
合併：c-f0ecc1c48144 收　（schematic.json ["poland_1939_p2_line1"]）
合併：c-b01030745154 收　（schematic.json ["poland_1939_p3_line1"]）
合併：c-8f88a8b19fe6 收　（schematic.json ["poland_1939_p3_line2"]）


### D-009　DATA-REQUESTS 對照與裁示紀錄（照抄原 `DATA-REQUESTS-crosswalk.md`，2026-12-01）

- 日期：2026-12-01（搬移日；內容是原檔記錄當時的裁示）
- Tai 原話：「繼續」（(c) 照建議：筆記併進 decisions.md／PLAN.md，抄完刪原檔）
- 說明：下面是原檔全文照抄，只把標題降兩級；內容沒有改寫。原檔已刪除（G2、G8）。

### DATA-REQUESTS 對照與裁示紀錄（波蘭 1939）

對照：展示 worktree `demos/battle-v2.5/DATA-REQUESTS.md` 波蘭一節（唯讀）與主管 2026-11-13 14:15 指示。有出入時以本檔為準。

#### 與需求清單不同之處（以本檔為準）

| 項目 | DATA-REQUESTS 原寫 | 本專案執行 | 依據 |
|---|---|---|---|
| 主期 | 未明定（舊檔 9/1–10/7） | 1939-09-01 至 10-06，含 9/17 蘇聯入侵；不設前段 | 主管 14:15 |
| 疆界切片 | 9/1 | 9/1 ＋ 主權資料實際有變的日期 | 主管 14:15 |
| 來源等級 | A／B | A／B 才當戰役事實；C 只當候選；單一來源降一級，降到 C 不當事實 | 主管 14:03 |
| 獨立來源 | 未定 | 依來源家族計算（`battle.config.json`）；至少一個德方、一個波方家族 | 主管 14:15 |
| 地圖精度 | 「誤差中位數約 10 公里」 | 留一法 P95 ≤ 2 km 才可用於位置／前線；否則僅參考 | 主管 12:05 |
| 地點 | 出處地名＋OSM 物件，不給推估座標 | 同；地圖數位化座標另存並標「推估」與精度 | PLAN §3 |
| 西點圖集 | 「第 6 圖、第 7 圖」 | 數位版檔名 WWIIEurope04–07；圖號與圖題以讀圖為準 | R2 |
| 舊考證檔／展示頁 | 部分當來源 | 只當候選線索 | 主管 14:15 |
| 人物 | 38 位全補 | 只對既有生平主檔；缺者列清單，本輪不補 | 主管 14:15 |
| 工具 | 展示頁 tools | 只用主專案 `tools/battles/`；本資料夾只放設定 | 主管 14:15 |

#### 來源取得紀錄
- 波方官方戰史 PSZ t. I：無合法線上全文 → gaps。
- WBH《Przegląd Historyczno-Wojskowy》（phw.wp.mil.pl）與 BazHum：站方反爬蟲（Incapsula／HTTP 403），依規不繞 → gaps；改用 IPN（可取得）。
- 德方官方戰史 DRZW Bd. 2：無線上全文 → 德方家族以 bpb（Vogel、Lieb，ZMSBw）與 DHM LeMO（Scriba）代之。


### D-010　示意圖形更正（2026-12-01）

- 日期：2026-12-01
- Tai 原話：「好」（三條線的種類更正收；克拉科夫→利沃夫箭頭選 (a) 撤掉）
- 決定：
  - D-008 轉入的三條 front_lines（德軍規劃包圍線、9/17 停止線、9/20 德蘇分界線）不是接觸線，`convert_schematic.py` 誤記成 front，改成 line；展示頁不當前線、不推算示意領地。
  - poland_1939_p2_arrow3（德軍第14軍團 XVIII Corps，Kraków→Lwów）撤掉：起點 Kraków 為推定、只有終點有出處；data/campaigns 原標未核實不畫。撤掉只標 retracted，不刪。
- 影響：`schematic.json`。

合併：c-b1414b3eb0ab 收　（schematic.json poland_1939_p2_line1：kind front→line）
合併：c-78d76ced292a 收　（schematic.json poland_1939_p3_line1：kind front→line）
合併：c-f8b956bceeaf 收　（schematic.json poland_1939_p3_line2：kind front→line）
合併：c-99b3c25b53e0 收　（schematic.json poland_1939_p2_arrow3：撤掉）

### D-011　D-006 漏改的 HyperWar 轉錄本引文補改 B（2026-12-01）

- 日期：2026-12-01
- Tai 原話：「好」（照建議 (a) 照 D-006 改；12 筆 收）
- 決定：D-006 當時合併工具不認得的位置——`name.json`（1 句）——裡的 HyperWar 轉錄本引文照 source-rules §2「轉錄本記 B」改 B（`gradeNote` 記原等級），缺原文雜湊的補上。由 `tools/battles/regrade.py` 產生；`merge.py` 增加 `name.json`（整個檔一筆）與「檔名#欄位」目標。

合併：c-b2ad38e46e0b 收　（name.json ["name.json"]）

### D-012　抄文字一輪（2026-12-01）與來源等級補正

- 日期：2026-12-01
- Tai 原話：「好」（7 次 Sonnet 呼叫，估 12–15 萬 token）；「依照建議處理」
- 決定：
  - `battle_run run` 7 次（實際約 17.8 萬 token、0.82 美元）：115 個缺口抄到 6 筆、查無 107（寫進 gaps.json，不重查）。`verify` 加 `--only`，只驗收這次的輸出（out/ 裡十一月的舊輸出已處理過）。
  - `sources.json` 的 `kennedy-dapam-20-255` 改 B（D-006 只改引文；verify 照 sources.json 標等級，造成「等級不一致」）。
  - 新來源 `halder-war-journal-v1-2`（Halder 戰爭日記英譯油印本，archive.org 掃描）登記：B、家族 de-halder-diary、version scan；欄位取自 discover 的 sources-candidates.json。同一份 register 候選檔另外 13 筆來源沒有列給 Tai，未登記。
  - 莫德林 9/29（改等級重新驗收後編號為 c-407c1436cdb0）不收：seed 已有同日同地的投降紀錄，不是不同說法。
  - Częstochowa、Grudziądz、Radom、Kutno、Lwów 9/14 五個據點先不登記為缺口。

合併：c-b99f78bc38df 收　（sources.json ["kennedy-dapam-20-255"]）
合併：c-842fd98397ec 收　（source-registry ["halder-war-journal-v1-2"]）
合併：c-407c1436cdb0 不收　（r3-unit-positions.json ["pl-obrona-modlina", "1939-09-29"]）

### D-013　三筆部隊位置補 OSM 地點（2026-12-01）

- 日期：2026-12-01
- Tai 原話：「好」（三筆收；Strasburg 對到 Brodnica 可以）
- 決定：D-012 寫入的三筆 r3 沒有 OSM 編號，以 `tools/battles/osm_lookup.py`（Nominatim，限波蘭境內）查詢，取第 1 筆：Strasburg → Brodnica（relation 2634535，OSM 的德文別名對到）、Wloclawek → Włocławek（relation 2727653）、Lomza → Łomża（relation 3094355）。座標由 `tools/battles/osm_coords.py` 補進 osm-places.json。

合併：c-d3fa4f629227 收　（r3-unit-positions.json ["de-ii-ak", "1939-09-08"]）
合併：c-cc447a5154f9 收　（r3-unit-positions.json ["de-iii-ak", "1939-09-15"]）
合併：c-87ac0ae413dd 收　（r3-unit-positions.json ["de-gruppe-falkenhorst", "1939-09-07"]）

### D-014　波方新來源 4 筆登記（2026-12-01）

- 日期：2026-12-01
- Tai 原話：「繼續」（discover，實際約 2.8 萬 token、0.16 美元）；「好」（4 筆照建議登記 B；Kozłowski 拆兩筆）
- 決定：discover（重點：波軍各集團軍、作戰群、步兵師逐日位置）找到 5 個、過濾 3 個；fetch 抓回 4 份、bazhum.muzhp.pl 兩篇 HTTP 403（不繞過）、波蘭軍事學院掃描超過 40MB 未存。登記：Majewski《Kresowa Brygada Kawalerii w kampanii 1939 roku》（IPN 2011）、Sztama〈Obrona Wizny〉（IPN 網站；發表年頁面沒寫，留空）、Kozłowski〈Niedoszła akcja Armii „Poznań"…〉（Folia Historica 3, 1981）與〈Wojskowe znaczenie ziemi łódzkiej w 1939 r.〉（Folia Historica 8, 1981）。作者、刊名、年份、DOI 取自原文首頁。同一份 register 候選檔其他 12 筆未列給 Tai，未登記。

合併：c-21616a1efe80 收　（source-registry ["majewski-kresowa-bk-2011"]）
合併：c-697cb35fd66a 收　（source-registry ["sztama-wizna-ipn"]）
合併：c-f201c81fc18f 收　（source-registry ["kozlowski-folia-historica-3-1981"]）
合併：c-ddb6600fda2f 收　（source-registry ["kozlowski-folia-historica-8-1981"]）
- 抄文字（新來源，2026-12-01）：只搜上面 4 份新來源，`battle_run run` 2 次（約 5.2 萬 token、0.23 美元）：37 個有片段的缺口全部查無（片段多為書目、腳註；Majewski 逐日寫的是 Kresowa BK，不在名冊層級），查無寫進 gaps.json（Tai「好」）。Kresowa BK 先不加進名冊。
