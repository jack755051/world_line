# 陣營歸屬（regime_alignments）一戰研究稿：協約國、同盟國、共同交戰

> **狀態：已寫入開發庫 5442**（2026-11-25 由 Tai 執行 `send_seed.py --send`，送往 127.0.0.1:5051：4 個來源＋8 筆切片，無錯誤；寫入前備份 `.dev/backup/pre-ww1-alignments-20261125.dump`；寫入紀錄在 `sent-ids.json`）。 2026-11-25 Tai 回覆「照建議」（文末 15 項依建議決定，已寫進憲法 §6「陣營」一戰判定細則）。唯一不照原建議的是待拍板 10：Martens 是學者編的轉錄彙編，依 source-rules「第三方逐字轉錄本記 B」改記 **B**，只作 date_check；因此只有 Martens 當 primary 的 4 筆（德國、奧匈、日本加入、羅馬尼亞），加上 primary 是美國公使轉發的 2 筆（中國；日本共同交戰的迄日依附日本加入，一併暫緩）共 6 筆暫緩（`build/make_requests.py` 的 `HOLD`），找到 A 級原件再補。本次送出 4 個來源＋8 筆切片（協約國 5、同盟國 1、共同交戰 2）；寫入後 bothCampsFrom＝1914-09-05。註記裡的「待拍板 N」已改成「README 決定 N（Tai 2026-11-25 照建議）」。

> **2026-11-25 補研究（未寫庫，待 Tai 送出）：** 替暫緩的 6 筆找 A 級原件。**解除暫緩 3 筆**：德意志帝國、奧匈（同盟國，primary 改為德國外交部委託出版的《Die Große Politik》Bd. 3，A；1888-02-03《Reichs-Anzeiger》官報公布本作 date_check）、中華民國北洋（共同交戰，primary 改為中國外交部 1918 年自己出版的 *Official Documents Relating to the War*，A；FRUS 轉發改為 date_check）。**仍暫緩 3 筆**：日本加入倫敦宣言、日本共同交戰（迄日依附加入日）、羅馬尼亞，找不到 A（見「缺口」）。**準備好可送**：新來源 3（SRC_GROSSE_POLITIK_3、SRC_REICHSANZEIGER_1888_30、SRC_CN_MFA_1917）＋切片 3（AL1_AH_CENTRAL、AL1_DE_EMP_CENTRAL、AL1_CN_COBELL）；`send_seed.py` 依 `sent-ids.json` 跳過已寫入的 4 來源＋8 切片，dry-run 只提出這 6 筆。

> **2026-11-26 補研究（未寫庫，待 Tai 送出）：** 替仍暫緩的日本、羅馬尼亞與沒有準備的保加利亞找 A 級原件。新找到 **義大利外交部《Trattati e convenzioni fra il Regno d'Italia e gli altri Stati》vol. 23（Roma 1930，A）**：義大利是 1915-11-30 五國宣言與 1916-08-17 羅馬尼亞同盟條約的締約方。**解除暫緩 2 筆**：日本協約國（1915-10-19 起，primary 改為同書 No. XV 五國宣言前言所記的日本加入日，日本大使簽署；Martens 換文改為 date_check）與日本共同交戰（[1914-08-23, 1915-10-19)，起日原本就有 A，迄日依附的加入日現在有 A）。**仍暫緩 1 筆**：羅馬尼亞——起日 1916-08-17 已有 A（同書 No. XI 條約全文），但迄日 1918-03-05 布夫泰預備和約仍只有 B（待拍板 19）。**保加利亞**：起日 1915-09-06 仍沒有 A，沒有建切片。**準備好可送**：新來源 1（SRC_TRATTATI_IT_23）＋切片 2（AL1_JP_ENTENTE、AL1_JP_COBELL）；需 Tai 先決定待拍板 18。

> **2026-11-26 第 4 批（已寫入 5442：Tai 2026-11-26 執行 `--send`，新來源 7＋共同交戰切片 8，無錯誤；一戰共 22 筆：協約國 7、同盟國 3、共同交戰 12）：** 保加利亞與只宣戰／被宣戰的國家。**準備好可送**：新來源 5（SRC_NEUILLY_CA_1920、SRC_CD7627、SRC_PLAIN_SPEAKING_PT_1917、SRC_MRE_BR_1918、SRC_RECOPILACION_GT_1918）＋共同交戰切片 7：保加利亞（**站同盟國一方**，[1915-10-11, 1918-09-29)，待拍板 20、21）、比利時 [1914-08-04, )（待拍板 22）、葡萄牙 [1916-03-09, )（待拍板 23）、巴西 [1917-10-26, )、古巴 [1917-04-07, )、巴拿馬 [1917-04-07, )（古巴、巴拿馬待拍板 24）、瓜地馬拉 [1918-04-20, )（待拍板 25）。**備好但暫緩**（`HOLD`）：蒙特內哥羅（來源 2＋切片 1，待拍板 26）、海地（切片 1，決定 13）。**仍只有 B 或查不到**：保加利亞 1915-09-06 同盟條約、希臘、暹羅、利比瑞亞、尼加拉瓜（待拍板 27）、哥斯大黎加、宏都拉斯（見「缺口」）。寫入後 bothCampsFrom 不變（1914-09-05）。

## 依據

- 憲法 §6「陣營」（2026-11-24 分體系）：一戰體系分協約國（entente）、同盟國（central）、共同交戰／合作（co_belligerent）、中立（neutral）。只依有紀錄、最嚴謹的正式加入文件判定（憲法舉例：1914 年《倫敦宣言》、1915 年《倫敦條約》、德鄂同盟條約）。只對同盟國宣戰、沒有簽同盟或加入文件的國家（憲法舉例：美國、中國、巴西、暹羅）歸共同交戰／合作，記站哪一邊（side = entente），宣戰日作補充註記。退出：比照二戰細則取停戰協定或和約的簽署／生效日；一戰特有的問題列在待拍板。
- `docs/source-rules.md` §6：陣營最低等級 **A**。本稿每筆 primary 都是 A：當事政府的文件、條約或停戰本文，或任務指示列為 A 的國家級彙編（Martens 的等級另列待拍板 10）。Wikipedia、Wikidata、Avalon 都沒有使用，連索引也沒用到；候選從 FRUS 全文、archive.org 書目檢索找。
- API 檢查（`RegimeAlignmentsEndpoints.Create`、`CitationPolicy.WhyNotQualifiedAlignmentPrimary`）：primary 要有 locator、授權在允許清單；同政權同體系不可重疊；只有 co_belligerent 填 side（ww1 為 entente／central）。`send_seed.py` 在 dry-run 時做同樣的檢查，另查本批內部有無重疊；每筆都明寫 `"system": "ww1"`。共同交戰切片的 `basisEventId` 指向既有宣戰事件，作為補充註記。
- 開發庫目前沒有任何 ww1 切片（2026-11-25 唯讀查詢 `regime_alignments where system='ww1'` 為 0）。一戰陣營體系期間是 1914-07-28 到 1918-11-11（事件 `01a192dc-9109-…`、`01a19333-4fdb-…`）。照本稿寫入後，`GET /alignments/systems` 的 bothCampsFrom 會是 **1914-09-05**（協約國最早 1914-09-05，同盟國最早 1914-07-28，取較晚者）。

## 來源

| placeholder | 來源 | 等級 | 授權 | 狀態 |
|---|---|---|---|---|
| SRC_CMD671 | *Agreement between France, Russia, Great Britain and Italy, signed at London, April 26, 1915*，Miscellaneous No. 7 (1920)，Cmd. 671（HMSO 1920） | A：英國政府提交國會的敕令文書，刊載英國自己簽署的條約與宣言本文 | pd_expired（皇家著作權 50 年，1970 年底屆滿） | **新增**；archive.org `agreementbetween00franrich` 全文核對 |
| SRC_LIVRE_JAUNE_1914 | *Documents diplomatiques 1914 : La guerre européenne, I*（法國外交部黃皮書，Paris 1914） | A：法國外交部自己出版，引用法國外長的通電 | pd_expired | **新增**；archive.org `documentsdiplo01fran`。庫裡另有 AJIL 刊的同書英譯第 IV 章（`01a192dc-604e-…`），屬同一家族 |
| SRC_KAUTSKY_3 | *Die deutschen Dokumente zum Kriegsausbruch*, Bd. 3（Im Auftrage des Auswärtigen Amtes, Charlottenburg 1919） | A：德國外交部委託出版的外交部檔案；引用德國大使電報與所附條約本文 | pd_expired（編者 1935、1938 年歿） | **新增**；archive.org `diedeutschendoku03germ` |
| SRC_MARTENS_NRG3_X | Martens/Triepel, *Nouveau recueil général de traités*, 3e série, t. X（Leipzig 1920；掃描本為 1960 年照相重印） | B（Tai 2026-11-25：學者編的轉錄彙編，只作 date_check） | pd_expired（Triepel 1946 年歿） | 已寫入；archive.org `nouveaurecueilgn10mart` |
| SRC_GROSSE_POLITIK_3 | *Die Große Politik der Europäischen Kabinette 1871–1914*, Bd. 3（Im Auftrage des Auswärtigen Amtes, Berlin 1922） | A：德國外交部委託出版的外交部檔案集，與已評 A 的 Kautsky 同性質（同一機構，算同一家族）；引用條約本文（Nr. 485 擬稿＋編者註「簽署本與之逐字相同」）、首相電報 Nr. 501、1883 延長議定書 Nr. 582 | pd_expired（編者 1926、1936、1938 年歿；美國 1929 年前出版） | **新增（2026-11-25 補）**；archive.org `diegrossepolitik03germ` 全文核對 |
| SRC_REICHSANZEIGER_1888_30 | *Deutscher Reichs-Anzeiger und Königlich Preußischer Staats-Anzeiger* Nr. 30, 1888-02-03 Abends, S. 1 | A：帝國官報 amtlicher Teil（「Deutsches Reich.」欄，在 Nichtamtliches 之前），德奧兩國政府決定公布的同盟條約全文 | pd_expired | **新增（2026-11-25 補）**；曼海姆大學圖書館掃描。OCR 只剩片段，extract 是 Claude 對照掃描影像逐字轉寫（**非 OCR**，檔頭附可重看影像的網址；待拍板 16） |
| SRC_CN_MFA_1917 | *Official Documents Relating to the War (For the Year 1917)*，Ministry of Foreign Affairs, Peking（1918） | A：中國（北洋）外交部自己出版；No. 12 大總統宣戰布告、No. 13 大總統令，外交部自己的英譯 | pd_expired（1918 年政府出版品；美國 1929 年前出版） | **新增（2026-11-25 補）**；archive.org `officialdocument00chin`（美國國會圖書館藏本）全文核對 |
| SRC_TRATTATI_IT_23 | *Trattati e convenzioni fra il Regno d'Italia e gli altri Stati*, vol. 23（atti 1914–1918），R. Ministero degli Affari Esteri, Roma 1930 | A：義大利外交部自己編印的官方條約集；所引兩件義大利都是締約方：No. XV 1915-11-30 倫敦五國宣言（含日本大使 Inouye 簽署）、No. XI 1916-08-17 布加勒斯特同盟條約全文 | pd_expired（義大利著作權法第 5 條官方文書本文不受保護；第 11 條國家出版品 20 年，1950 年屆滿；archive.org 標 NOT_IN_COPYRIGHT） | **新增（2026-11-26 補）**；archive.org `trattatieconvenz23ital`（UCLA 藏本）ABBYY OCR 全文核對；摘錄 `build/extracts/trattati23_xv_xi.txt` |
| SRC_NEUILLY_CA_1920 | *Treaty of Peace between the Allied and Associated Powers and Bulgaria, and Protocol, Signed at Neuilly-sur-Seine, November 27, 1919*，Canada Sessional Paper No. 42（Ottawa 1920，Printed by Order of Parliament） | A：和約本文，保加利亞首相簽署，締約方加拿大國會印行（同敕令文書性質） | pd_expired（加拿大皇家著作權 50 年，1970 年底屆滿） | **新增（第 4 批）**；archive.org `treatyofpeacebet00alliuoft`；摘錄 `bg_neuilly_ottawa1920.txt` |
| SRC_CD7627 | *Diplomatic Correspondence respecting the War, published by the Belgian Government*，Miscellaneous No. 12 (1914), Cd. 7627（HMSO 1914） | A：英國敕令文書全文翻印比利時外交部灰皮書（法文原文＋英譯）；所引 No. 40 是比利時外長自己的照會（待拍板 22） | pd_expired（1914 年皇家著作權，1964 年底屆滿） | **新增（第 4 批）**；archive.org `diplomaticcorres00grea`；摘錄 `eu_cd7627_belgian_grey_book.txt` |
| SRC_PLAIN_SPEAKING_PT_1917 | *Republic of Portugal. Plain Speaking: Reasons for the Military Intervention of Portugal in the European War*（節譯自《Diário do Governo》1917-01-17 第 9 號，London 1917） | A：葡萄牙內閣署名的政府文告；英文節本、只有印刷商（待拍板 23） | pd_expired（1917 年政府出版品，美國 1929 年前出版） | **新增（第 4 批）**；archive.org `plainspeakingrea00port`；摘錄 `eu_plainspeaking_portugal_1917.txt` |
| SRC_MRE_BR_1918 | 巴西外交部《Relatorio … 1 de Maio de 1917 a 3 de Maio de 1918》vol. I、vol. II Annexo especial（Imprensa Nacional 1920） | A：巴西外交部自己出版；vol. I 刊巴西 Decreto n. 3.361；vol. II 逐字刊古巴、巴拿馬政府主動致巴西的照會（待拍板 24） | pd_expired（1920 年巴西政府出版品；Public Domain Mark） | **新增（第 4 批）**；archive.org `RelatoriosdoItamaraty`；摘錄 `am_mre_br_relatorio1918v1.txt`、`am_mre_br_relatorio1918v2_annexo.txt` |
| SRC_RECOPILACION_GT_1918 | *Recopilación de las Leyes de la República de Guatemala, 1918–1919*, t. XXXVII（Tipografía Nacional 1925） | A：國家印刷局印行的國家法令彙編，刊 Decreto número 976 全文 | pd_expired（1925 年政府出版品；NOT_IN_COPYRIGHT） | **新增（第 4 批）**；archive.org `recopilacinde37unseguat`；摘錄 `gt_recopilacion1918-19_dec976.txt` |
| SRC_OEU_DOKUMENTE_1923 | *Diplomatische Aktenstücke zur Vorgeschichte des Krieges 1914 / Die Österreichisch-Ungarischen Dokumente zum Kriegsausbruch*, Teil III（Staatsamt für Äußeres, Wien；Berlin 1923） | A，但對蒙特內哥羅是對手方出處（單獨只能待查證） | pd_expired（美國 1929 年前出版） | **新增・暫緩（待拍板 26）**；archive.org `diplomatischeakt1914aust`；摘錄 `eu_oeu_dokumente_1914_nr158.txt` |
| SRC_MONTENEGRO_MAE_1921 | *Le rôle de la France dans l'annexion forcée du Monténégro*（蒙特內哥羅外交部，Rome 1921） | A：當事政府（流亡）外交部出版，但為事後說帖、宣戰日自相矛盾 | pd_expired（1921；NOT_IN_COPYRIGHT） | **新增・暫緩（待拍板 26）**；archive.org `leroledelafranc00mont`；摘錄 `eu_montenegro_mae_1921.txt` |
| SRC_FRUS_1916S | FRUS 1916, Supplement, The World War | 整冊未評；所引 Doc. 12 是美國公使電（B），只作葡萄牙 date_check | us_federal_pd | **沿用** `01a19333-4d25-…` |
| SRC_FRUS_1914S | FRUS 1914, Supplement, The World War | 整冊未評；所引 Doc. 314、315 是日本政府的電報與詔書，評 A | us_federal_pd | **沿用** `01a19333-4d17-…` |
| SRC_FRUS_1917S1 | FRUS 1917, Supplement 1, The World War | 整冊 A；Doc. 240（美國總統宣告）A；Doc. 653（美國公使轉發的中國外交部照會）依 Tai 2026-11-25 記第三方 B，中國那筆改為 date_check | us_federal_pd | **沿用** `01a19333-9b57-…` |
| SRC_FRUS_1917S2V1 | FRUS 1917, Supplement 2, The World War, Vol. I | 整冊 B；所引 Doc. 75 是俄國代辦照會，評 A | us_federal_pd | **沿用** `01a19333-9b60-…` |
| SRC_FRUS_1918S1V1 | FRUS 1918, Supplement 1, The World War, Vol. I | 整冊 B；所引 Doc. 368（穆德羅斯停戰條件全文）A（庫裡逐份評等也是 A），Doc. 828（塞爾維亞首相電）評 A | us_federal_pd | **沿用** `01a19333-4d36-…` |
| SRC_FRUS_1919P2 | FRUS, The Paris Peace Conference 1919, Vol. II | 整冊 B；所引 Doc. 110（對奧匈停戰條件本文，轉印自參議院文件 S. Doc. 147）評 A | us_federal_pd | **沿用** `01a193a2-bdb9-…` |

- 新來源都帶 `grade`、`gradeBasis`、`family`。FRUS 各冊同屬 `us-frus` 家族。
- 「整冊等級」與「所引那一件的等級」不同的，見待拍板 11。陣營引用目前沒有逐筆等級欄位。
- `tools/source_audit.py`：沒有違規（回傳 0）。本稿使「來源登記：落差：沒有等級」加 4（稽核程式不讀 request 裡的 `grade` 欄位，二戰那批也一樣計入），「陣營：有引文（沒有等級欄位）」加 14（結構上沒有欄位）。

## 切片（14 筆：協約國 7、同盟國 3、共同交戰 4）

區間是半開 [start, end)。引文都逐字複製，長度不超過 80 字；`build/make_requests.py` 會把每段引文對 `build/extracts/`（公有領域原文摘錄）逐條比對。掃描 OCR 的錯字照原樣抄錄，並在 evidenceNote 註明。

### 協約國（7）

| 政權 | 期間 | 依據文件 | primary（等級） | 引文（摘） |
|---|---|---|---|---|
| united-kingdom-of-great-britain-and-ireland | 1914-09-05 – 未定 | 1914 年《倫敦宣言》簽署國 | Cmd. 671 p. 7（A）；date_check：Martens No. 107 pp. 326–327、黃皮書第 VII 章 | "accede to the Declaration made at London, the 5th September, 1914"；"Done at London, in triplicate, this 5th day of September, 1914." |
| french-third-republic | 1914-09-05 – 未定 | 同上 | 同上 | 同上；黃皮書 "Paris, le 4 septembre 1914." "…a été signée ce matin au Foreign Office, à Londres."（**說法衝突**，待拍板 1） |
| russian-empire | 1914-09-05 – 1917-03-15 | 同上；迄日為政權存續迄日（截斷） | 同上 | 同上 |
| russian-provisional-government-1917 | 1917-03-15 – 1917-11-07 | 外長照會表示繼續履行對盟國的義務（不是加入文件；待拍板 5） | FRUS 1917 S2 v. I Doc. 75, p. 54（本件 A） | "continue the strict observance of the engagements assumed toward Russia's allies" |
| kingdom-of-italy | 1915-04-26 – 未定 | 《倫敦條約》第 II 號宣言：義大利加入 1914 年宣言（秘密；待拍板 3） | Cmd. 671 pp. 7–8（A）；date_check：Martens No. 108 p. 328（1915-11-30 公開版） | "decided to participate in the present war with the French, British and Russian"；"Done at London, in quadruplicate, the 26th day of April, 1915." |
| empire-of-japan（**可送，待拍板 18**） | 1915-10-19 – 未定 | 加入 1914 年宣言（1915-11-30 五國宣言前言所記加入日） | 義大利外交部 *Trattati* vol. 23 No. XV p. 320（A）；date_check：Martens No. 107 pp. 326–327（B，換文本身） | "a adhéré également le gouvernement japonais en date dii 19 octobre 1915"；"Fait à Londres, en quintuple originai, le 30 novembre 1915."；"Signé : Inouye"（OCR 原樣） |
| kingdom-of-romania（**暫緩，待拍板 19**） | 1916-08-17 – 1918-03-05 | 與英法義俄的同盟條約（布加勒斯特）；迄日＝布夫泰預備和約（決定 6） | 起日：義大利外交部 *Trattati* vol. 23 No. XI pp. 412–414（A）；date_check：同書 No. XII p. 415；迄日：只有 Martens No. 228 p. 855（B） | "La Roumanie s'engage à déclarer la guerre et à attaquer l'Autriche-Hongrie"；"Fait en cinq exemplaires à Bucarest le 4-17 aoùt 1916."；Martens "Ausgefertigt in fûnf fâcher Urschrift in Buftea am 5. Mârz 1918"（OCR 原樣） |

＊ Martens 依 Tai 2026-11-25 記 B，只作 date_check。

- 倫敦宣言：Cmd. 671 是英國官方文書，其中第 II 號宣言明寫 1914 年宣言的日期與締約三國，所以當英法俄三筆的 primary；宣言全文（含「5th day of September」）另以 Martens 所載日本換文對照。
- 俄國：開發庫把帝俄、臨時政府、俄羅斯蘇維埃聯邦社會主義共和國分成三個政權。帝俄切片在 1917-03-15 依政權存續截斷（不是退出文件）。蘇俄沒有建切片（待拍板 5）。
- 義大利 1915-05-23 對奧匈宣戰在加入之後，不另建切片。

### 同盟國（3）

| 政權 | 期間 | 依據文件 | primary（等級） | 引文（摘） |
|---|---|---|---|---|
| austria-hungary（**可送**） | 1914-07-28 – 1918-11-04 | 1879 年德奧同盟條約；起日取一戰陣營體系起日（決定 2）；迄日＝Villa Giusti 停戰生效（決定 7） | 《Die Große Politik》Bd. 3 Nr. 485 pp. 101–103、Nr. 501 p. 118（A）；date_check：同書 Nr. 582、Reichsanzeiger 1888-02-03（A）、Martens No. 1（B）；迄日 FRUS Paris 1919 II Doc. 110, pp. 175–178（本件 A） | "einander mit der gesamten Kriegsmacht Ihrer Reiche beizustehen und"；"Da die Vertragsausfertigung vom 7. Oktober wörtlich mit dem unter Nr. 485"；"Prinz Reuß meldet telegraphisch, daß die Unterschrift des Vertrages"；Reichsanzeiger "Geschehen zu Wien, am 7. Oktober 1879."；"Terms of the Armistice With Austria-Hungary, Signed November 3, 1918"；"at 3 o'clock on November 4 (Central European time)" |
| german-empire（**可送**） | 1914-07-28 – 1918-11-09 | 同上；迄日為政權存續迄日（截斷；決定 8） | 同上（《Die Große Politik》A）；date_check 另加 Kautsky Bd. 3 Nr. 733 | 同上；"Constantinople, le 2 aoüt 1914"（OCR 原樣） |
| ottoman-empire | 1914-08-02 – 1918-10-31 | 德鄂同盟條約（憲法 §6 明列），簽署即生效；迄日＝穆德羅斯停戰生效（待拍板 7） | Kautsky Bd. 3 Nr. 733, pp. 183–185（A）；date_check：Nr. 726 p. 180；迄日 FRUS 1918 S1 v. I Doc. 368, p. 441（本件 A） | "Constantinople, le 2 aoüt 1914"；"entre en vigueur des sa signature"（OCR 原樣，原文 dès）；"Bündnisvertrag heute nachm. vier Uhr gezeichnet."；"which took effect from 12 noon, October 31, 1918"；"at Port Mudros, Lemnos, Oct. 30, 1918." |

- 德國停戰 1918-11-11 由接續政權 deutsches-reich 簽署（FRUS Paris 1919 II Doc. 1, p. 7：「The present armistice was signed on the 11th day of November, 1918, at 5 o'clock a.m.」，摘錄在 `build/extracts/frus1919p2_d1.txt`），沒有用來結束德意志帝國的切片。
- 鄂圖曼 1914-10-29 實際參戰（既有事件 `01a19333-4edc-…`）只作補充。
- 保加利亞沒有準備（見缺口）。保加利亞的停戰本文已找到：FRUS Paris 1919 II Doc. 162, pp. 241–242，「The Bulgarian Armistice Convention, Signed September 29, 1918」，停火命令在簽署時下達，摘錄在 `build/extracts/frus1919p2_d162.txt`。

### 共同交戰／合作，站協約國一方（4）

| 政權 | 期間 | 依據 | primary（等級） | 引文（摘） | basisEventId |
|---|---|---|---|---|---|
| empire-of-japan（**可送**，迄日依附日本加入，見待拍板 18） | 1914-08-23 – 1915-10-19 | 對德宣戰，加入倫敦宣言之前（待拍板 4） | FRUS 1914 S Doc. 315, p. 175（A，天皇詔書）；date_check：Doc. 314 pp. 174–175 | "We hereby declare war against Germany"；"a state of war exists between Japan and Germany from noon, August 23, 1914" | 庫裡沒有這場宣戰的事件，留空 |
| united-states-of-america | 1917-04-06 – 未定 | 只宣戰、未簽加入文件（憲法 §6 明列） | FRUS 1917 S1 Doc. 240, pp. 207–208（A，總統宣告） | "a state of war exists between the United States and the Imperial German" | `01a19333-9be2-…`（美國對德宣戰） |
| republic-of-china-beiyang（**可送**） | 1917-08-14 – 未定 | 同上（憲法 §6 明列） | 中國外交部 *Official Documents Relating to the War* 1917, No. 12 pp. 13–15、No. 13 p. 15（A）；date_check：FRUS 1917 S1 Doc. 653（B） | "Therefore, it is hereby declared, that a state of war exists"；"commencing from ten o'clock of this, the 14th day of"；"the 8th month of the 6th year of the Republic of China."；"[August 14th 1917.]" | 庫裡沒有這場宣戰的事件，留空 |
| kingdom-of-serbia | 1914-07-28 – 未定 | 被奧匈宣戰而參戰，沒有加入文件（待拍板 12） | FRUS 1918 S1 v. I Doc. 828, p. 822（A，塞爾維亞首相電） | "Just four years ago to-day Austria declared war on Serbia"；"[Received July 28, 1918.]" | `01a192dc-9109-…`（奧匈對塞宣戰，也是體系起日） |

- 塞爾維亞在 1915-11-28 到 1918-09-29 之間，開發庫裡沒有領土紀錄（被佔領），地圖上不會顯色。
- 美國 1917-12-07 對奧匈宣戰（事件 `01a19333-9c25-…`）只作補充。

### 第 4 批：共同交戰／合作（2026-11-26，未寫庫）

| 政權 | 期間 | 依據 | primary（等級） | 引文（摘） | basisEventId |
|---|---|---|---|---|---|
| tsardom-of-bulgaria（**站同盟國**，待拍板 20、21） | 1915-10-11 – 1918-09-29 | 1915-09-06 同盟條約沒有 A；改依保加利亞簽署的 Neuilly 和約：對塞爾維亞開戰、與德奧土結盟 | Neuilly 和約加拿大國會本，前言、Art. 62–63、121（A）；date_check：FRUS Paris 1919 II Doc. 162（停戰本文，A） | "hostilities opened by Bulgaria against (Serbia on October 11, 1915,"；"by Germany in alliance with Austria"；"an Armistice was granted to Bulgaria on September 29," | 留空（既有事件 `01a19333-4f3a-…` 記 10-14） |
| kingdom-of-belgium（待拍板 22） | 1914-08-04 – 未定 | 被德軍入侵而參戰（比照塞爾維亞，決定 12） | Cd. 7627 No. 40, p. 38（比利時外長照會，A） | "regret to have to announce to your Excellency that this morning"；"the armed forces of Germany entered Belgian territory in." | `01a19333-4e79-…`（德軍入侵比利時） |
| portuguese-republic（待拍板 23） | 1916-03-09 – 未定 | 被德國宣戰 | Plain Speaking pp. 20–23（葡萄牙政府文告，A）；date_check：FRUS 1916 S Doc. 12（B） | "communication took the form of a Note declaring war, bearing date 9th March 1916" | `01a19333-9ba7-…`（德國對葡萄牙宣戰） |
| brazil | 1917-10-26 – 未定 | 憲法 §6 明列；Decreto n. 3.361 承認並宣告戰爭狀態 | 巴西外交部年報 vol. I pp. 90–92、Annexo C p. 4（A）；date_check：FRUS 1917 S1 Doc. 516（B） | "Decreto n. 3.361 — de 26 de Outubro de 1917"；"Fica reconhecido e proclamado o estado de" | 留空（庫裡沒有） |
| cuba（待拍板 24） | 1917-04-07 – 未定 | 國會決議、總統宣告與德國處於戰爭狀態 | 巴西外交部年報 vol. II N. 180, p. 204：古巴國務院照會 N. 219（A）；date_check：同書 N. 178 | "ITabana, Abril 7 de 1917."；"Senor Presidente ha proclamado, que existe un estado de guerra" | 留空 |
| panama（待拍板 24） | 1917-04-07 – 未定 | 國民議會 1917-11-07 決議與 Ley 61 回溯承認自 4 月 7 日起戰爭狀態 | 巴西外交部年報 vol. II N. 176 pp. 197–201：巴拿馬外交部照會 No. 3313 與附件（A） | "el Império Alemán desde el 7 de abril, fecha de la Proclama" | 留空 |
| guatemala（待拍板 25） | 1918-04-20 – 未定 | Decreto 976：「asume la misma actitud beligerante de los Estados Unidos」 | 瓜地馬拉法令彙編 t. XXXVII（A）；date_check：FRUS 1918 S1 v. I Doc. 637（瓜地馬拉公使轉發總統電，A） | "Guatemala, el veinte de abril de mil novecientos diez y ocho."；"By a decree of this day of the National Legislative Assembly, Guatemala" | 留空 |
| kingdom-of-montenegro（**暫緩**，待拍板 26） | 1914-08-05 – 1918-11-26 | 對奧匈開戰；迄日為政權存續迄日（截斷） | 奧地利外交部出版 Teil III Nr. 158（對手方 A）；date_check：蒙特內哥羅外交部 1921（A，記 8 月 7 日／8 日，說法衝突） | "mir am 5. 1. M. um 5*/2 Uhr nachmittags zugestellte"；"8 Août 1914 et quelques jours après à l'Allemagne." | 留空（既有事件 `01a19333-4e9a-…` 記 08-09） |
| haiti（**暫緩**，決定 13） | 1918-07-12 – 未定 | 海地公使照會 | FRUS 1918 S1 v. I Doc. 672（A）；date_check：Doc. 673（B） | "between the Republic of Haiti and the Empire of Germany as from July 12 instant." | 留空 |

- 政權對照（2026-11-26 唯讀查詢 `regimes`＋`sovereignty_records`）：比利時 `kingdom-of-belgium`（1914-08-20 後仍有領土紀錄）；葡萄牙 `portuguese-republic`（1910-10-05 起）；保加利亞 `tsardom-of-bulgaria`；巴西、古巴（1909-02-06 起）、巴拿馬、瓜地馬拉同名政權；蒙特內哥羅 `kingdom-of-montenegro`（1916-01-13 至 1918-11-03 沒有領土紀錄，地圖不顯色）；海地 `haiti` 在 1915-07-28 至 1934-08-01 沒有領土紀錄（`us-occupation-of-haiti`）。希臘 `kingdom-of-greece`、暹羅 `kingdom-of-thailand`、利比瑞亞 `liberia`、尼加拉瓜 `nicaragua`、哥斯大黎加 `costa-rica`、宏都拉斯 `honduras` 都有政權，缺的是 A 級出處。
- 自治領與殖民地（比屬剛果、葡屬各殖民地、英國自治領等）依決定 15 不建切片。

## 沒有準備的（缺口與試過的來源）

2026-11-26 補研究的結果在本表最後三列；更早的嘗試保留在原列。

| 政權／情況 | 原因與試過的來源 |
|---|---|
| tsardom-of-bulgaria 同盟國（1915-09-06 德保同盟條約與軍事協定） | 沒有找到 A 級原文。FRUS 1915–1918 各冊（全文 TEI 逐冊檢索）只有美國外交官轉述，Martens 3e série t. IX、X 沒有收這份條約，Kautsky 文件集只到 1914 年 8 月。可補：保加利亞外交部 *Diplomaticheski dokumenti po namesata na Balgariya v evropeyskata voyna*（1920–21），archive.org 檢索沒有找到。迄日的停戰本文已有（見上）。 |
| 巴西（1917-10-26）、暹羅（1917-07-22）——憲法 §6 明列（2026-11-26 第 4 批：巴西已找到 A；暹羅仍缺） | 巴西：FRUS 1917 S1、S2 v. I–II、1918 S1、S2 都沒有 10 月宣戰的照會或宣告（只有 6 月撤銷中立的照會，不是宣戰）。暹羅：只有美國代辦電報 FRUS 1917 S1 Doc. 644, p. 453（「Siam declared war against Germany and Austria about 6 o'clock a.m. to-day」），屬第三方紀錄 B，不到陣營門檻；泰國《政府公報》（ราชกิจจานุเบกษา）的網站搜尋沒有找到該期 PDF。 |
| 比利時、蒙特內哥羅、葡萄牙、希臘（2026-11-26 第 4 批：比利時、葡萄牙已找到 A；蒙特內哥羅暫緩；希臘仍缺） | 都沒有簽倫敦宣言，應歸共同交戰（協約國方），但只找到 B：比利時 FRUS 1914 S Doc. 157（比利時公使照會，沒寫德軍入境日期）、Doc. 172（奧匈對比宣戰，8 月 28 日）；蒙特內哥羅 Doc. 120（美國大使電，B）；葡萄牙 FRUS 1916 S Doc. 12（B）；希臘 FRUS 1917 S2 v. I Doc. 159、165（美國公使電，B）。 |
| 古巴、巴拿馬、利比瑞亞、瓜地馬拉、尼加拉瓜、哥斯大黎加、宏都拉斯（2026-11-26 第 4 批：古巴、巴拿馬、瓜地馬拉已找到 A；其餘見下方第 4 批各列） | FRUS 1917 S1、1918 S1 v. I 大多是美國外交官電報（B）。有當事方照會的只有：古巴代辦 1917-12-21 照會（對奧匈宣戰，S1 Doc. 583, p. 393），對德宣戰（1917-04-07）只有美國公使電報（Doc. 316）。都沒有準備，留待下一批找各國公報或照會。 |
| 海地（1918-07-12） | 有當事方照會（FRUS 1918 S1 v. I Doc. 672, p. 708，海地公使：「a state of war exists between the Republic of Haiti and the Empire of Germany as from July 12 instant」，A），但開發庫裡的 haiti 政權在 1915-07-28 結束，當時的政權是 us-occupation-of-haiti，要先決定掛在哪個政權（待拍板 13）。 |
| 羅馬尼亞 1918-11-10 重新參戰 | FRUS Paris 1919 II Doc. 313 是羅馬尼亞代辦轉發的最後通牒與動員令，沒有宣戰；沒有找到 A 級宣戰文件（待拍板 6）。 |
| russian-sfsr-1917 | 沒有加入或確認文件（蘇俄以和平法令、停戰退出），沒有建切片；布列斯特—立陶夫斯克和約（1918-03-03，Martens No. 220 收有 *Reichsgesetzblatt* 1918 No. 77 本文；既有事件 `01a19333-9c31-…`）只作補充（待拍板 5）。 |
| **2026-11-25 補研究：日本加入倫敦宣言（1915-10-19）** | 仍沒有 A。英國 Treaty Series No. 9 (1915)（FCDO 條約庫 `treaties.fcdo.gov.uk/data/Library2/pdf/TS0009.1915.pdf`，網路搜尋確認存在）連線回 504，Wayback 沒有存檔；*British and Foreign State Papers* vol. 109（1915）archive.org 沒有掃描（只到 v.101），HathiTrust 全文檢索有 Cloudflare 驗證（403），沒有繞過；日本《官報》、國立國會圖書館數位典藏沒有可用的 API 檢索到該期；FRUS 1915、1916 Supplement 全文檢索只有美國大使轉述（B）。archive.org 全文檢索找到的只有 AJIL 1916 Supplement「Official Documents」轉載（學會期刊轉錄，B）與 Martens（B）。可補：FCDO 恢復後下載 TS 9 (1915)；或人工到 NDL 查大正 4 年 10–12 月《官報》外務省告示。 |
| **2026-11-25 補研究：羅馬尼亞（1916-08-17 同盟條約、1918-03-05 布夫泰預備和約）** | 仍沒有 A。1916 年條約當時保密，archive.org 全文檢索只有 Clark *United Roumania*、Cooke *Readings* 等學者轉載（B）與 Martens（原刊《Le Temps》報紙）；BFSP 相應卷沒有掃描。布夫泰：《Reichs-Anzeiger》1918-03-06 Nr. 56 第一附張刊有全文（「Ausgefertigt in fünffacher Urschrift in Buftea am 5. März 1918」），但在 **Nichtamtliches** 欄、轉載 W.T.B. 通訊社電，不是官報的官方部分，評 B，不夠陣營門檻；《Reichsgesetzblatt》只收 5 月 7 日布加勒斯特和約（未批准）。可補：羅馬尼亞《Monitorul Oficial》1918-03、英國 Cmd. 文書或法國黃皮書所刊 1916 年條約本文。 |
| **2026-11-25 補研究：保加利亞同盟國（1915-09-06）** | 仍沒有 A。archive.org 全文檢索「Bündnisvertrag Bulgarien 6. September 1915」只有後世史書（B／C）。Reichsanzeiger 全文檢索沒有找到條約本文（條約保密）。 |
| **2026-11-25 補研究：奧地利側公布本** | 《Wiener Zeitung》1888-02-03 amtlicher Teil（ÖNB ANNO）有 Cloudflare Turnstile 驗證，沒有繞過；德奧條約改用德國外交部出版物與德國官報，對奧匈也成立（雙邊條約，德國是締約方）。 |
| **2026-11-26 補研究：日本加入（已解決，待拍板 18）** | 找到 A：義大利外交部 *Trattati* vol. 23 No. XV（五國宣言，日本大使簽署，前言記日本 1915-10-19 加入）。10-19 換文本身仍沒有 A：FCDO 條約庫 `TS0009.1915.pdf`（兩種網址）仍回 504；UK Hansard（api.parliament.uk/historic-hansard）逐日掃 1915-10 到 1916-02 的議程，只有 1915-10-19「JAPAN AND BRITISH ALLIES」（Cecil 拒絕提交文件）、1916-02-29「ALLIES (NO SEPARATE PEACE)」（Lloyd George 拒絕說明），都沒有提到加入或日期；1915-12-01、12-23、1916-01-06、02-21 的「Declaration of London」是 1909 年海戰法宣言，不相關。archive.org 全文檢索 Treaty Series 1915 沒有掃描本，換文文字只出現在 Martens、AJIL 1916 Supplement（B）與報紙（Daily Racing Form、St. Louis Post-Dispatch 1915-10，C）。Gallica（Journal officiel）SRU 回 Cloudflare 403，沒有繞過；Fauchille *La Guerre de 1914* t. 2（私人彙編）所載五國宣言沒有註 Journal officiel 出處（同頁其他件有），推測 JO 沒有刊。NDL Search OpenSearch 先回 429、重試回 200 但沒有取得可用結果；`dl.ndl.go.jp/api/item/search` 回 405，沒有查到大正 4 年《官報》外務省告示。 |
| **2026-11-26 補研究：羅馬尼亞（起日已解決，迄日仍缺，待拍板 19）** | 起日找到 A：義大利外交部 *Trattati* vol. 23 No. XI（同盟條約全文）、No. XII（軍事協定）。archive.org 另找到 *Les documents secrets des archives du Ministère des affaires étrangères de Russie*（`documentssecrets00lalo`，1919，蘇俄 НКИД 出版物的法譯本，第三方譯本，B）、*L'Action diplomatique de la Roumanie pendant la guerre*（1922，著者私人著作，B）；蘇俄原版《Сборник секретных документов》在 archive.org 只見於後世引用。**布夫泰迄日仍沒有 A**：de.wikisource 的 *Reichsgesetzblatt* 1918 全年目錄只有布列斯特、烏克蘭、芬蘭和約與批准公告，**沒有**布夫泰或布加勒斯特和約（更正上一輪「RGBl 只收布加勒斯特和約」的說法）；奧地利 RGBl（ALEX，alex.onb.ac.at）有 ÖNB「Sicherheitsüberprüfung」驗證頁，沒有繞過；德國國會紀錄（reichstagsprotokolle.de）與 BSB digitale-sammlungen 都有 Anubis 驗證，沒有繞過；archive.org 全文檢索「Buftea」只有後世史書、羅馬尼亞期刊與《Das Echo》等報紙轉載（B／C）；Martens No. 229 布加勒斯特和約前言也記 Buftea 3 月 5 日，但同屬 Martens（B）。可補：羅馬尼亞《Monitorul Oficial》1918-03（沒有找到可讀的數位版）、《Wiener Zeitung》1918-03-06 amtlicher Teil（ANNO 有 Turnstile）。 |
| **2026-11-26 補研究：保加利亞同盟國（仍沒有 A）** | 保加利亞外交部《Дипломатически документи по намесата на България в европейската война》（1920–21）：archive.org 全文檢索只有後世書目與引用，沒有掃描本；保加利亞國家圖書館數位館 `digital.nationallibrary.bg` 連線被重設；Google Books API 回 429（當日配額用完）；HathiTrust 目錄回 403（Cloudflare），沒有繞過。德文、法文全文檢索「6. September 1915 Bulgarien Bündnisvertrag」只有後世史書（B／C）。義大利 *Trattati* 不含（義大利不是締約方）。迄日的薩洛尼卡停戰本文 FRUS Paris 1919 II Doc. 162 依決定 11 的規則同 Doc. 110 評 A（停戰協定本文），但沒有 A 級起日，不建切片。 |
| **2026-11-26 第 4 批：保加利亞同盟條約（1915-09-06）** | 仍沒有 A，也沒有任何可讀原文：FRUS 1915 S 只有美國公使報告（B）；保加利亞外交部 1920–21 文件集 archive.org 沒有掃描；`digital.nationallibrary.bg` 連線失敗；《Държавен вестник》1915 archive.org 只有 1990 年代以後；德法英全文檢索只有後世史書。保加利亞自己的 1915-10-14 宣戰文件也沒有 A（US Naval War College *International Law Documents 1917* 轉引《Times》，B）。改用 Neuilly 和約（待拍板 20）。FRUS Paris 1919 vol. XIII 只有凡爾賽和約；英國 Treaty Series 1920 No. 5 沒有掃描。 |
| **2026-11-26 第 4 批：希臘（1917-06-29／07-02）** | 只有 B：FRUS 1917 S2 v. I Doc. 165（美國公使：「Greece at war Germany」）、Doc. 212（美國公使轉述希臘政府：依前臨時政府在薩洛尼卡的宣戰處於戰爭狀態）。希臘白皮書（archive.org `greekwhitebookdi00gree` 美希學會英譯 B、`lelivreblancgrec00gree` 1918 法文本）只到 1917 年 6 月前；FRUS 希臘使館照會沒有日期；希臘政府公報 ΦΕΚ（search.et.gr）有 reCAPTCHA，沒有繞過。開發庫沒有薩洛尼卡臨時政府的政權。 |
| **2026-11-26 第 4 批：暹羅（1917-07-22）** | ratchakitcha.soc.go.th 回 Cloudflare 403，沒有繞過；Wikimedia Commons 找不到該期《政府公報》；FRUS 只有美國代辦 Doc. 644（B）；美國國務院 1919 年宣戰文件彙編也只轉述（B）；巴西外交部年報沒有暹羅照會。可補：2460 年第 34 卷《政府公報》宣戰布告。 |
| **2026-11-26 第 4 批：利比瑞亞（1917-08-04）** | 美國國務院 1919 年彙編 pp. 50–51 刊兩院聯合決議全文（「Approved August 4th, 1917.」，標出處 *Acts passed by the Legislature of the Republic of Liberia, 1917*），屬第三方轉錄（B，摘錄 `am_us_declarationsofwar1919.txt`）；原書 archive.org 沒有掃描；FRUS 只有美國公使電（B）。 |
| **2026-11-26 第 4 批：尼加拉瓜（1918-05-06／08）** | 候選：Biblioteca Enrique Bolaños 的「CLAD - 1917-1919」doc. 194 掃描（法令全文，註「Publicado en la página 849 del número 106 de La Gaceta」，摘錄 `am_ni_clad1917-1919_194.txt`），但網站沒有說明 CLAD 是哪部印本、誰出版，暫評 B（待拍板 27）。眾議院 05-06 通過、參議院與總統 05-08。FRUS Doc. 641（B）；Justia 轉錄（B）；國會 Normaweb 查不到。 |
| **2026-11-26 第 4 批：哥斯大黎加（1918-05-23）** | 只有 B：FRUS 1918 S1 v. I Doc. 650、美國國務院彙編 pp. 21–22（Tinoco 行政令英譯）；法規系統 SCIJ（pgrweb.go.cr）回 403，沒有繞過。另注意 Tinoco 政權當時沒有得到美國承認，日後找到 A 時要先確認掛在 `costa-rica`。 |
| **2026-11-26 第 4 批：宏都拉斯（1918-07-19）** | Decree No. 58 全文只見於 FRUS 1918 S1 v. I Doc. 675（美國代辦轉發，B）；宏都拉斯致美照會「not printed」（Doc. 676）；巴西外交部年報只收 1917 年斷交法令；瓜地馬拉雜誌《La Actualidad》（C）。 |
| **2026-11-26 第 4 批：葡萄牙、比利時、巴拿馬的原件** | 葡萄牙《Diário do Governo》（diariodarepublica.pt 單頁應用取不到內容）、外交部 1920 年《Livro Branco》（archive.org 沒有）；Reichsanzeiger 1916-03-10 的德國宣戰只在 Nichtamtliches（B）。比利時原版灰皮書 archive.org 沒有。巴拿馬《Gaceta Oficial》（gacetaoficial.gob.pa）有 Incapsula 驗證，沒有繞過。 |
| **2026-11-26 第 4 批：瓜地馬拉 FRUS** | FRUS 1918 S1 v. I Doc. 637 是瓜地馬拉公使轉發總統電（A），但只寫「a decree of this day」；法令號與日期改由國家法令彙編確定（已解決）。 |
| 倫敦宣言、日本加入、五國宣言的英國官方原件 | 英國 Treaty Series 1915（FCDO 條約庫 `treaties.fcdo.gov.uk` 的 PDF）回應 504／403，Wayback 沒有存檔；日本外務省《日本外交文書》大正 3–5 年（mofa.go.jp）回應 403。都沒有繞過，改用 Martens 所載文本與 Cmd. 671。 |
| 自治領、殖民地；只斷交未宣戰的國家（祕魯、烏拉圭、玻利維亞、厄瓜多等）；中立國 | 本稿不處理（待拍板 14、15）。 |

## 待拍板（請 Tai 決定；括號內為建議）

1. **倫敦宣言是 9 月 4 日還是 5 日簽署（說法衝突）。** 英國敕令文書與宣言文本（日本換文所引）都是 1914-09-05；法國黃皮書是外長 9 月 4 日的通電，說宣言「今晨在外交部簽署」。兩者都是 A。草稿取 09-05，黃皮書以 date_check 附上並註明衝突。（建議：取 09-05，因為那是文書本身記的日期；兩個出處都保留。）
2. **德國、奧匈的同盟國起日。** 依據是 1879 年德奧同盟條約，但它是防禦性條約，早於本專案的期間。選項：(a) 兩國都取 1914-07-28（一戰陣營體系起日＝奧匈對塞宣戰）；(b) 奧匈取 07-28、德國取 1914-08-01 對俄宣戰；(c) 取資料起點 1908-01-01（同盟條約當時已生效）；(d) 不建切片，改以德鄂條約當德國依據（1914-08-02）。草稿用 (a)。（建議：(a)。）
3. **義大利的依據。** 1915-04-26《倫敦條約》第 II 號宣言（義大利加入 1914 年宣言，秘密，Cmd. 671 有本文）或 1915-11-30 五國公開宣言（只有 Martens 轉載私人彙編 Fauchille 的本文）。草稿用 04-26。（建議：04-26，那是正式加入文件的簽署日。）
4. **日本加入前的共同交戰切片。** 日本 1914-08-23 對德宣戰，1915-10-19 才加入倫敦宣言。草稿把中間這段列為共同交戰（協約國方）。另一選項是以 1911 年英日同盟為依據，把協約國切片提前到 1914-08-23，但英日同盟是雙邊同盟，不是加入協約國的文件，也還沒有 A 出處。（建議：照草稿。）
5. **俄國政權接續。** 帝俄的協約國切片在 1917-03-15 依政權存續截斷；臨時政府沒有另簽加入文件，但 1917-05-01 外長照會表示繼續履行對盟國的義務，草稿以政權存續期間 [1917-03-15, 1917-11-07) 建切片；蘇俄不建切片，布列斯特和約只作補充。（建議：照草稿。若 Tai 認為照會不是加入文件，就刪掉臨時政府那筆。）
6. **羅馬尼亞的退出與重新參戰。** 選項：1917-12-09 Focșani 停戰協定（後於 1918-03-02 被廢止、03-05 失效）；1918-03-05 布夫泰預備和約（簽署即生效）；1918-05-07 布加勒斯特和約（Martens 註「Non ratifié」，沒有批准）。草稿用 03-05。1918-11-10 重新參戰沒有找到 A 級文件，沒有建切片。（建議：03-05；重新參戰等找到文件再補，屆時歸共同交戰，因為協約國後來主張 1916 年條約已因單獨媾和失效。）
7. **停戰取簽署日還是生效日。** 鄂圖曼 10-30 簽署、10-31 中午生效；奧匈 11-03 簽署、11-04 15 時生效；保加利亞 09-29 簽署即停火；德國 11-11 同日。草稿取生效日（鄂 1918-10-31、奧匈 1918-11-04）。（建議：生效日，與二戰採 Bevans「Entered into force」一致。）
8. **德意志帝國的迄日與 deutsches-reich。** 開發庫的 german-empire 在 1918-11-09 結束，11-11 停戰由接續政權簽署。草稿把帝國切片截斷在 11-09，不替 deutsches-reich 建 11-09 到 11-11 的切片（它沒有加入文件）。另一選項是建這兩天的同盟國切片，以停戰為迄日依據。（建議：照草稿。）
9. **協約國與共同交戰國的迄日。** 草稿都留空（與二戰同盟切片一致）。選項：統一截在 1918-11-11，或取各國的和約生效日。（建議：留空；陣營體系本身已有 1918-11-11 的迄日。）
10. **Martens 的等級。** 任務指示把 Martens 列為 A，但它是學者（Triepel）編的彙編，每件註明原刊處；依 source-rules「轉錄本記 B」可能應記 B。受影響的有：日本加入（原刊英國 Treaty Series）、德奧同盟（原刊 Pribram 的檔案版）、羅馬尼亞同盟條約（原刊《Le Temps》報紙）、布夫泰預備和約（Copie officielle）。（建議：日本、德奧照 A 送出；羅馬尼亞那筆的原刊是報紙，先暫緩，等找到羅馬尼亞或英國的官方文本再送。）
11. **FRUS 整冊等級與所引那一件的等級不同。** FRUS 1917 S2 v. I、1918 S1 v. I、Paris 1919 II 在來源登記評 B（逐份評等取最低），1914 S 未評；本稿所引的都是當事政府自己的照會、詔書，或停戰條件本文，依 events-60 的評等規則屬 A。中國那筆是美國公使逐字轉發中國外交部照會，評 A 有爭議。陣營引用目前沒有逐筆等級欄位。（建議：比照 `event_citation_grades` 加陣營引用的逐筆等級；在加之前，以本 README 的逐件等級為準。中國那筆若 Tai 認為轉發算第三方，就改列缺口。）
12. **塞爾維亞的起日由收文日推得。** 塞爾維亞首相電報寫「四年前的今天奧匈對塞宣戰」，國務院 1918-07-28 收文，起日與既有事件 1914-07-28 一致。（建議：接受；以 basisEventId 指向既有事件。）
13. **海地要掛在哪個政權。** 宣戰照會有 A 出處，但開發庫在 1915-07-28 以後是 us-occupation-of-haiti。（建議：先不建，等政權資料確認海地共和國在美國佔領期間是否另立政權。）
14. **只找到 B 的宣戰國怎麼處理**（比利時、蒙特內哥羅、葡萄牙、希臘、巴西、暹羅、古巴、巴拿馬、利比瑞亞、瓜地馬拉、尼加拉瓜、哥斯大黎加、宏都拉斯）。陣營最低 A，不能寫入。（建議：下一批找各國官方公報或照會原件；只斷交未宣戰的國家不建切片。）
15. **自治領、殖民地與中立國。** 加拿大、澳洲等沒有單獨簽倫敦宣言（二戰時它們單獨簽了聯合國家宣言）；中立國可依中立宣告建 neutral 切片。（建議：自治領、殖民地不建切片；中立另開一批。）
16. **（2026-11-25 新增）Reichsanzeiger 引文來自 Claude 的掃描轉寫。** 曼海姆的 OCR 因欄位裁切只剩片段，引文所在段落由 Claude 對照掃描影像逐字轉寫德文尖角體，存成 `build/extracts/reichsanzeiger_1888-02-03_nr30.txt`（檔頭附區域放大網址）。primary 用的是有機器 OCR 的《Die Große Politik》，Reichsanzeiger 只作 date_check。（建議：接受；若 Tai 認為轉寫不算「存檔原文」，就把德奧兩筆的 DUAL_RA 引用拿掉，primary 不受影響。）
17. **（2026-11-25 新增）《Die Große Politik》的條約本文是擬稿 Nr. 485＋編者註。** 書中不重印簽署本，編者註明「1879-10-07 簽署本與 Nr. 485 擬稿逐字相同」；簽署日另有 Nr. 501 首相電報（「Unterschrift des Vertrages … heut morgen stattgefunden」）與 Nr. 582 延長議定書（「7. Oktober 1879 unterzeichneten, am 21. desselben Monats ratifizierten」）。（建議：接受，評 A；官報公布本作對照。）
18. **（2026-11-26 新增）日本加入日的 A 出處是後一份文件的前言。** 1915-10-19 換文本身只有 Martens（B）；義大利外交部條約集刊載的 1915-11-30 五國宣言由日本大使 Inouye 簽署，前言寫明日本政府「en date du 19 octobre 1915」加入 1914 年宣言。這是日本自己簽署的文件記載自己的加入日，刊在締約方義大利的官方條約集。（建議：接受當日本協約國切片與日本共同交戰迄日的 primary，評 A；Martens 換文作 date_check。若不接受，日本兩筆繼續暫緩。）同書把 1914 年宣言記為 9 月 4 日，與法國黃皮書相同，已在決定 1 並列。
19. **（2026-11-26 新增）羅馬尼亞起日有 A、迄日只有 B。** 選項：(a) 照草稿送出 [1916-08-17, 1918-03-05)，起日 primary 用義大利條約集（A），迄日以 Martens No. 228（B）作 date_check，註記標「迄日待查證」；(b) 繼續暫緩，等找到布夫泰的 A 級本文（《Monitorul Oficial》、《Wiener Zeitung》amtlicher Teil 等）；(c) 迄日留空——不建議，會讓羅馬尼亞在 1918-03 以後仍顯示為協約國。（建議：(a)。陣營歸類本身（加入協約國）有 A，只有迄日的精確日期支持較弱，依 source-rules「一件事和它的精確日期分開判定」處理；API 只要求 primary 是 A。）

20. **（2026-11-26 新增）保加利亞記共同交戰、站同盟國一方。** 1915-09-06 德保同盟條約與軍事協定找不到 A 級本文，不能建同盟國（central）切片。找到的 A 是保加利亞自己簽署的 Neuilly 和約（加拿大國會印行）：前言記保加利亞 1915-10-11 對塞爾維亞開啟敵對行動，戰爭由「Germany in alliance with Austria-Hungary, with Turkey and with Bulgaria」進行；Art. 121 保加利亞承認「joining in the war of aggression」。這不是加入文件。選項：(a) 記 co_belligerent，side = central，[1915-10-11, 1918-09-29)；(b) 繼續不建，等條約本文。（建議：(a)。憲法 §6 的共同交戰可以站同盟國一方（二戰的泰國、維琪法國站軸心是先例）；這會是第一筆站同盟國的一戰共同交戰切片。日後找到條約 A 本文，改以「撤回＋重寫」換成 central [1915-09-06, 1918-09-29)。）
21. **（2026-11-26 新增）保加利亞起日 10-11 還是 10-14。** 10-11 是保加利亞簽署的和約記的開戰日，和約也拿它當條約失效起點（Art. 62、63）；10-14 是一般所記的宣戰日，目前只有 B（Naval War College 彙編轉引《Times》）。開發庫事件「保加利亞進攻塞爾維亞，保加利亞參戰」記 10-14。（建議：取 10-11；basisEventId 留空，註記寫明事件日期不同。若 Tai 偏好掛事件，可補 basisEventId 並在註記說明。）
22. **（2026-11-26 新增）比利時灰皮書用英國敕令文書翻印本。** Cd. 7627 是英國政府向國會提出的文書，全文刊比利時外交部出版的灰皮書（法文原文＋英譯）；比利時原版 archive.org 沒有掃描。（建議：評 A——比照 Cmd. 671，敕令文書屬任務規則明列的 A，且所引是比利時政府自己的照會。若 Tai 認為應是比利時自己的出版品，比利時這筆暫緩。）
23. **（2026-11-26 新增）葡萄牙的依據是政府文告的英文節本。** 內閣署名、節譯自《Diário do Governo》，但只有印刷商、沒有出版機關。（建議：評 A，屬當事政府自己的出版品；若不接受，葡萄牙暫緩，等《Diário do Governo》1916-03-10 或 1920 年《Livro Branco》。）
24. **（2026-11-26 新增）第三國官方出版品逐字刊出的當事方照會。** 古巴、巴拿馬的照會是兩國政府主動寄給巴西政府的，刊在巴西外交部年報（巴西國家印刷局）。這和 FRUS 刊當事方致美照會評 A 是同一邏輯。巴拿馬另有一點：4 月 7 日的總統宣告本身只說與美國合作，「自 4 月 7 日起處於戰爭狀態」是國民議會 1917-11-07 決議與 Ley 61 的回溯認定，由巴拿馬照會附送。（建議：接受評 A；巴拿馬起日照巴拿馬政府自己的認定取 1917-04-07，註記已寫明是回溯認定。）
25. **（2026-11-26 新增）瓜地馬拉取議會通過日還是公布日。** Decreto 976 由立法議會 1918-04-20 通過（宣戰權屬議會），總統 04-23「Publíquese y cúmplase」；瓜地馬拉總統電報說「a decree of this day」，公使 04-21 收到，與 04-20 相符。（建議：取 04-20，與巴西取國會決議／法令日、美國取國會決議日一致；04-23 寫在引文裡作補充。若 Tai 偏好公布生效日，改 04-23。）
26. **（2026-11-26 新增）蒙特內哥羅起日說法衝突。** 奧方當時電報（奧地利外交部出版，對手方 A）：蒙方照會 1914-08-05 下午送達；蒙方自己的 1921 年說帖（A）記 8 月 7 日（p. 12）或 8 月 8 日（p. 120），書中自相矛盾；開發庫事件記 08-09（奧匈宣戰）。陣營歸類本身（站協約國一方作戰）有蒙方自己的 A。選項：(a) 送 [1914-08-05, 1918-11-26)，primary 奧方電報，蒙方說帖作 date_check 並列說法衝突，註記待查證；(b) 繼續暫緩，等蒙特內哥羅當時的公報或照會。請求已備好（`HOLD`）。（建議：(a)，依 source-rules「一件事和它的精確日期分開判定」；迄日依政權存續截斷，比照帝俄。）
27. **（2026-11-26 新增）尼加拉瓜 CLAD 掃描算不算 A。** 掃描是印本法令頁，有原刊《La Gaceta》第 106 號頁碼，但網站沒有說明 CLAD 是哪部印本、由誰出版。（建議：查明出版者前不算 A，尼加拉瓜維持缺口；若能確認是政府出版的法令彙編，再評 A，起日取 05-08 參議院與總統批准日。）

## 檔案

- `requests/`：依檔名順序送出。01＝新來源，02＝協約國，03＝同盟國，04＝共同交戰（第 4 批接續編號：01-source-9～15、04-cobelligerent-5～13）。
- `prior-ids.json`：既有政權、既有來源、既有事件的 id（2026-11-25 從開發庫唯讀 SELECT 查出）。
- `send_seed.py`：預設 dry-run；做與 API 相同的檢查；`--check-api` 另以 GET 確認既有 ww1 切片不重疊、既有來源與事件存在；要加 `--send` 才寫入，每成功一筆寫入 `sent-ids.json`，補送時跳過已送的。
- `build/make_requests.py`：產生 requests，並把每段引文對 `build/extracts/` 逐字比對；改日期後重跑：`python3 -I build/make_requests.py . build/extracts`。
- `build/extracts/`：公有領域原文摘錄。FRUS 取自 HistoryAtState 的 TEI 全文（`[p.N]` 為頁碼標記），其他是 archive.org 的 OCR 全文。

## 2026-11-26 第 4 批 dry-run

`python3 -I build/make_requests.py . build/extracts`：33 files written; all quotes verified; held: 01-source-6（Reichsanzeiger，決定 16）、01-source-14、01-source-15、04-cobelligerent-12（蒙特內哥羅，待拍板 26）、04-cobelligerent-13（海地，決定 13）。
`python3 -I send_seed.py --check-api`（只發 GET，API 正常）：SKIP 已寫入的 7 來源＋14 切片；POST 新來源 5（SRC_CD7627、SRC_PLAIN_SPEAKING_PT_1917、SRC_MRE_BR_1918、SRC_RECOPILACION_GT_1918、SRC_NEUILLY_CA_1920）、切片 7（AL1_BG_COBELL co_belligerent/central [1915-10-11, 1918-09-29)、AL1_BE_COBELL [1914-08-04, )、AL1_PT_COBELL [1916-03-09, )、AL1_BR_COBELL [1917-10-26, )、AL1_CU_COBELL [1917-04-07, )、AL1_PA_COBELL [1917-04-07, )、AL1_GT_COBELL [1918-04-20, )，後六筆 co_belligerent/entente）；與既有切片無重疊，引用的既有來源與事件都存在；無錯誤。
`python3 -I tools/source_audit.py`：回傳 0，沒有違規；「來源登記：落差：沒有等級」144→149、「陣營：有引文（沒有等級欄位）」73→80（結構上沒有欄位，與前幾批相同）。
`prior-ids.json` 補上 9 個政權、FRUS 1916 S 與 2 個事件的 id（2026-11-26 唯讀 SELECT）；`send_seed.py` 的既有來源授權表補 SRC_FRUS_1916S。

## 2026-11-26 補研究 dry-run

`python3 -I build/make_requests.py . build/extracts`：20 files written; all quotes verified; held: 01-source-6（Reichsanzeiger，決定 16）、02-entente-7（羅馬尼亞，待拍板 19）。
`python3 -I send_seed.py`（本機檢查）：SKIP 已寫入的 6 來源＋11 切片；POST 新來源 1（SRC_TRATTATI_IT_23）、切片 2（AL1_JP_ENTENTE entente [1915-10-19, )、AL1_JP_COBELL co_belligerent/entente [1914-08-23, 1915-10-19)）；無錯誤。
`python3 -I send_seed.py --check-api`：本機 API（127.0.0.1:5051）當時無回應——`GET /regimes/{id}/alignments` 回 500、`GET /sources/{id}` 逾時，連既有來源都被判「不存在」，是 API／資料庫容器沒有回應，不是資料問題（開發庫唯讀查詢同時逾時）。同日稍早的唯讀查詢確認 empire-of-japan 沒有任何 ww1 切片，不會重疊。送出前請 Tai 在 API 正常時重跑 `--check-api`。
`python3 -I tools/source_audit.py`：回傳 0，沒有違規。

## 2026-11-25 補研究 dry-run

`python3 -I build/make_requests.py . build/extracts`：18 files written; all quotes verified; held: 日本加入、羅馬尼亞、日本共同交戰。
`python3 -I send_seed.py --check-api`：SKIP 已寫入的 4 來源＋8 切片；POST 新來源 3（SRC_GROSSE_POLITIK_3、SRC_REICHSANZEIGER_1888_30、SRC_CN_MFA_1917）、切片 3（AL1_AH_CENTRAL central [1914-07-28, 1918-11-04)、AL1_DE_EMP_CENTRAL central [1914-07-28, 1918-11-09)、AL1_CN_COBELL co_belligerent/entente [1917-08-14, )）；無錯誤（只發 GET）。寫入後 bothCampsFrom 仍是 1914-09-05。

## 2026-11-25 dry-run（第一次）

`python3 -I send_seed.py --check-api`：來源 4、entente 7、central 3、co_belligerent 4，無錯誤（只發 GET，沒有寫入）。

## 2026-11-25 Tai「照建議」（待拍板 16、17）

- 16：Reichsanzeiger 1888 的引文是依掃描人工轉寫，不算存檔原文——**不送**（`HOLD` 含 `01-source-6`，德奧切片拿掉 DUAL_RA）；primary 不受影響。
- 17：《Die Große Politik》Nr. 485 擬稿加編者註「簽署本逐字相同」，**接受**當條約本文，評 A。
- **已寫入 5442**（2026-11-25 Tai 執行，無錯誤）：來源 2（SRC_GROSSE_POLITIK_3、SRC_CN_MFA_1917）＋切片 3（奧匈、德意志帝國 central；中國北洋 co_belligerent/entente）。dry-run 無錯誤。

## 2026-11-26 Tai「照建議」（待拍板 18、19）

- 18：日本加入日以 1915-11-30 五國宣言前言（日本大使簽署、義大利外交部《Trattati e convenzioni》vol. 23 所刊）為 primary，評 A——**接受**；日本協約國與日本共同交戰兩筆解除暫緩。
- 19：羅馬尼亞選 (a)，照送 [1916-08-17, 1918-03-05)，迄日以 Martens 作 date_check，註記標「迄日待查證」；解除暫緩。
- **已寫入 5442**（2026-11-26 Tai 執行，無錯誤）：來源 1（SRC_TRATTATI_IT_23）＋切片 3。dry-run 無錯誤。寫入前備份 `.dev/backup/pre-ww1-alignments-3-20261126.dump`。

## 2026-11-26 Tai「照建議」（待拍板 20–27）

- 20：保加利亞記共同交戰、站同盟國一方 [1915-10-11, 1918-09-29)，依 Neuilly 和約（A）；找到 1915-09-06 條約 A 本文再撤回重寫成 central。
- 21：保加利亞起日取 10-11（和約所記開戰日），basisEventId 留空。
- 22：Cd. 7627 翻印的比利時灰皮書評 A。
- 23：葡萄牙 *Plain Speaking* 評 A。
- 24：巴西外交部年報所刊古巴、巴拿馬照會評 A；巴拿馬取政府回溯認定的 1917-04-07。
- 25：瓜地馬拉取議會通過日 04-20，公布日 04-23 寫在引文裡。
- 26：蒙特內哥羅選 (a)，送 [1914-08-05, 1918-11-26)，primary 奧方電報，蒙方說帖作 date_check，說法衝突、待查證；**解除暫緩**。
- 27：尼加拉瓜 CLAD 掃描查明出版者前不評 A，維持缺口。
- 規則寫進憲法 §6 一戰判定細則（修訂紀錄「2026-11-26 使用者拍板：一戰保加利亞與只宣戰國家（第 4 批）」）。
- 重跑 build：36 files written; all quotes verified; held: 01-source-6（Reichsanzeiger）、04-cobelligerent-13（海地）。`send_seed.py --check-api`：新來源 7＋共同交戰切片 8（保加利亞、比利時、葡萄牙、巴西、古巴、巴拿馬、瓜地馬拉、蒙特內哥羅），無錯誤（只發 GET）。寫入前備份 `.dev/backup/pre-ww1-alignments-4-20261126.dump`。**已寫入 5442**（2026-11-26 Tai 執行，無錯誤；開發庫 ww1：entente 7、central 3、co_belligerent 12）。
