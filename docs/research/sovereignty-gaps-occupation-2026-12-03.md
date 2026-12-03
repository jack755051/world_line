# 主權空白清單：佔領期間主權紀錄中斷（2026-12-03，只列清單，未改資料）

> Tai 2026-12-03「主權空白先列清單」。這份只列出開發庫 5442 的現況，**沒有改任何資料**。要不要補、怎麼補、先補哪些，由 Tai 決定；補的時候照 `docs/source-rules.md` 找出處（R7、I6），不憑這份清單直接寫入。

## 起因

查 1937 年以前的資料完整度時發現：1943-07-01 那天，布魯塞爾、阿姆斯特丹、奧斯陸、華沙、布拉格、巴黎、雅典、貝爾格勒、里加、巴達維亞、馬尼拉、新加坡、仰光、的黎波里都**沒有任何法理主權紀錄**（`layer_status='de_jure'`），只剩佔領當局的紀錄（`not_sovereign`）。哥本哈根什麼都沒有。

憲法 §4 規定「佔領不改變政權狀態」，R6 規定主權主張可多筆並存、標承認方。照這兩條，被佔領期間原主權方（含流亡政府、殖民宗主國）的主張不會消失；資料裡卻在佔領開始那天把它結束掉。推測是匯入 OpenHistoricalMap 時沿用了它的畫法（OHM 多半記實際控制，不是法理主權），**未逐筆核對**。

## 怎麼查的

- 取每一筆在期間內結束的 `de_jure` 主權紀錄，看結束日當天，原本的範圍被哪些 `de_jure` 紀錄蓋住（面積比例）、哪些 `not_sovereign` 紀錄蓋住（≥5% 面積），以及同一政權之後有沒有新的 `de_jure` 紀錄。
- 同一政權在結束日立刻接上新紀錄、且蓋住 ≥99% 的，視為一般的邊界變動，不列。
- 查詢在 `$CLAUDE_JOB_DIR/tmp/gaps.sql`（暫存，未進版控）；可重跑。
- 限制：只看結束日當天；中途的空白（例如紀錄沒結束、但幾何有洞）不在這份清單。`reference_land` 是空的，算不出「陸地有幾成有主權紀錄」。

## 一、整片空白（結束日當天 <50% 有法理主權）——1938–1945，35 筆

**A. 同一政權之後有恢復（中間這段空白）**

| 政權 | 中斷 | 恢復 | 期間只剩 | 面積（千 km²） |
|---|---|---|---|---|
| czechoslovak-republic | 1939-03-15 | 1945-04-04 | protectorate-bohemia-moravia、carpatho-ukraine-1939 | 60 |
| kingdom-of-denmark | 1940-04-09 | 1945-05-05 | kingdom-of-denmark（標 not_sovereign） | 2,194（含格陵蘭） |
| kingdom-of-norway | 1940-04-09 | 1945-05-08 | reichskommissariat-norwegen | 378 |
| kingdom-of-the-netherlands | 1940-05-15 | 1945-05-05 | reichskommissariat-niederlande | 37 |
| kingdom-of-belgium | 1940-06-25 | 1944-09-03 | mil-admin-belgium-northern-france | 31 |
| grand-duchy-of-luxembourg | 1940-07-29 | 1945-05-08 | （無） | 3 |
| kingdom-of-greece | 1941-04-30 | 1944-10-12 | occupied-greece-hellenic-state | 129 |
| brunei-protectorate | 1941-12-16 | 1945-09-10 | japanese-occupied-british-borneo | 6 |
| raj-of-sarawak | 1941-12-16 | 1945-09-10 | japanese-occupied-british-borneo | 123 |
| british-hong-kong | 1941-12-25 | 1945-08-30 | japanese-occupied-hong-kong | 1 |
| british-north-borneo | 1942-01-02 | 1945-09-10 | japanese-occupied-british-borneo | 74 |
| commonwealth-of-the-philippines | 1942-01-03 | 1945-02-27 | japanese-occupied-philippines | 295 |
| british-malaya | 1942-02-15 | 1945-09-12 | japanese-occupied-malaya | 129 |
| straits-settlements | 1942-02-15 | 1945-09-12 | japanese-occupied-malaya | 3 |
| british-burma | 1942-05-01 | 1945-05-03 | japanese-occupied-burma | 664 |

**B. 之後沒有恢復（到 1945-09-30 都是空白，或由別的政權接手）**

| 政權 | 中斷 | 期間只剩 | 面積（千 km²） |
|---|---|---|---|
| french-third-republic | 1940-06-22 | （無；法蘭西國 vichy 另有紀錄，見下） | 2,852 |
| british-somaliland | 1940-08-03 | （無） | 171 |
| kingdom-of-yugoslavia | 1941-04-06 | （無；之後 democratic-federal-yugoslavia） | 247 |
| italian-east-africa | 1941-11-27 | british-military-administration-eritrea、oeta-ethiopia | 1,247 |
| portuguese-timor | 1942-02-20 | japanese-occupied-portuguese-timor | 15 |
| dutch-east-indies | 1942-03-08 | japanese-occupied-dutch-east-indies | 1,884 |
| nauru-mandate | 1942-08-25 | （無） | 0.02 |
| french-state-vichy | 1942-11-08／11-11 | french-north-africa-allied-occupation；本土標 not_sovereign | 2,823／519 |
| principality-of-monaco | 1942-11-11 | italian-occupation-zone-france | 0.002 |
| italian-libya | 1943-01-23 | british-military-administration-libya | 890 |
| new-caledonia | 1943-03-14 | （無） | 19 |
| albania-under-italy | 1943-09-08 | german-occupation-albania | 43 |
| italian-aegean-islands | 1943-09-11 | german-occupation-dodecanese | 3 |
| kingdom-of-hungary | 1944-03-19 | kingdom-of-hungary（標 not_sovereign） | 171 |
| french-indochina | 1945-03-09 | japanese-occupied-indochina | 653 |
| deutsches-reich | 1945-05-08 | allied-occupied-germany、republic-of-austria-1945 | 590 |
| gilbert-and-ellice-islands | 1939-04-06 | （無） | 1 |

**C. 同一天就接回、但當天大半是空白**：imperial-state-of-iran 1941-08-25（只剩 25%；英蘇佔領區）、kingdom-of-italy 1943-09-08（36%）。

## 二、部分空白（50–95%：佔領區從主權範圍挖掉）——1938–1945

| 政權 | 日期 | 有主權 | 被挖掉的部分 |
|---|---|---|---|
| spanish-republic | 1938-04-15、1939-02-10 | 85%、81% | spanish-nationalist-zone（內戰，性質不同） |
| czechoslovak-republic | 1938-10-01 | 79% | sudeten-german-occupation-1938 |
| polish-republic | 1939-10-06 | 52% | german-military-administration-poland（另一半為 soviet-union 的法理紀錄） |
| italian-libya | 1941-02-07、1941-12-24、1942-11-20、1943-01-13 | 90%、90%、90%、63% | british-occupied-cyrenaica-1941、british-military-administration-libya、french-military-territory-fezzan |
| italian-east-africa | 1941-02-25 | 73% | british-military-administration-somaliland |
| kingdom-of-egypt | 1942-06-23 | 90% | axis-occupied-egypt-1942 |
| french-protectorate-tunisia | 1942-11-09 | 66% | axis-occupied-tunisia |
| kingdom-of-italy | 1943-09-17 | 78% | amgot-italy |
| tsardom-of-bulgaria | 1944-08-26 | 73% | occupied-greece-hellenic-state |
| empire-of-japan | 1945-08-24、1945-09-08 | 82%、81% | soviet-civil-administration-korea、usamgik |

## 三、同樣的情形也出現在 1908–1937

| 政權 | 中斷 | 恢復 | 期間只剩 |
|---|---|---|---|
| kingdom-of-belgium | 1914-08-20（31%）、1914-10-10（9%） | — | german-general-government-belgium-1914 |
| german-samoa、german-new-guinea | 1914-08～11 | — | 英、澳、日佔領 |
| haiti | 1915-07-28 | 1934-08-01 | us-occupation-of-haiti |
| kingdom-of-serbia | 1915-11-28 | 1918-09-29 | 奧匈、保加利亞佔領 |
| kingdom-of-montenegro | 1916-01-13 | 1918-11-03 | austro-hungarian-military-government-montenegro |
| dominican-republic | 1916-05-13 | 1924-09-18 | military-government-of-santo-domingo |
| kingdom-of-romania | 1916-12-06（31%） | — | military-administration-romania-1916 |
| ethiopian-empire | 1936-05-09 | 1942-01-31 | （無；義大利併吞多國不承認） |
| spanish-republic | 1936-07-17（36%） | — | spanish-nationalist-zone |

## 四、由別的政權接手法理主權（資料一致，但可能要照 R6 記並存主張或不承認）

不是空白，只列出供參考：奧地利 1938 → 德意志國；但澤 1939 → 德意志國；阿爾巴尼亞 1939 → 義屬阿爾巴尼亞；波羅的海三國 1940 → 蘇維埃加盟共和國 → 蘇聯（美國等不承認）；圖瓦 1944 → 蘇聯；西班牙共和國 1939 → 西班牙國；斯洛伐克國、克羅埃西亞獨立國 1945 → 捷克斯洛伐克、南斯拉夫。

## 待 Tai 決定

1. 這些空白是否照憲法 §4、R6 補回原主權方的主張（佔領期間並存，標承認方），還是有些維持現狀。
2. 範圍：先補一（整片空白），還是一、二、三一起。
3. 由哪個 session 做；補的時候要找出處，可能用到模型費用，開工前先報估計用量。
