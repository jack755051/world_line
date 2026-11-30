# 多來源比對：dunkirk_1940

由 `tools/battles/crosscheck.py` 產生，不要手改。規則見 `docs/source-rules.md`：已查證＝一筆 A 或兩個獨立家族的 A/B；來源等級不因來源數目更動；對手方出處不能單獨成立。

來源家族（battle.config.json）：ellis-war-in-france-flanders→uk-army-official-bef；gort-gazette-35305→uk-army-official-bef；ramsay-gazette-38017→uk-navy-dover-ramsay；ndb-deutsche-biographie→ndb；rothbrust-cut-of-the-scythe→us-cgsc-rothbrust-xix-ktb；halder-war-journal-omgus→de-okh-halder-journal；140fdreg-cassel-1940→uk-140fdreg-memorial-site

來源立場：uk-army-official-bef＝allied；uk-navy-dover-ramsay＝allied；ndb＝third；us-cgsc-rothbrust-xix-ktb＝third；de-okh-halder-journal＝axis；uk-140fdreg-memorial-site＝allied

| 種類 | 已查證 | 待查證 | 推估 | 查無 | 單一來源 | 只有對手方說法 | 不到 A/B（不寫入） |
|---|---|---|---|---|---|---|---|
| R1 部隊 | 29 | 37 | 0 | 26 | 64 | 37 | 0 |
| R3 部隊位置（文字） | 100 | 39 | 0 | 1 | 140 | 39 | 1 |
| R4 前段前線（文字） | 0 | 7 | 0 | 0 | 7 | 0 | 0 |
| R4 主期前線（文字） | 0 | 1 | 0 | 0 | 1 | 0 | 0 |
| R4 主期前線（地圖） | 0 | 0 | 27 | 0 | 0 | 0 | 0 |
| R5 交戰 | 17 | 0 | 0 | 11 | 17 | 0 | 0 |
| R6 據點易手 | 23 | 0 | 0 | 0 | 23 | 0 | 0 |
| R7 指揮官 | 31 | 10 | 0 | 0 | 38 | 7 | 0 |
| R7 待補人物 | 21 | 1 | 0 | 0 | 21 | 0 | 0 |
| 前段階段 | 5 | 0 | 0 | 0 | 5 | 0 | 0 |
| **合計** | 226 | 95 | 27 | 38 | 316 | 83 | 1 |

沒有逐字核對結果的引文：0 筆（不算通過；先跑 `tools/battles/verify_quotes.py dunkirk_1940`）
