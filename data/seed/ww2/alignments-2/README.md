# 陣營歸屬（regime_alignments）第二批：二戰軸心、同盟、共同交戰

> **狀態：只準備好，未寫入。** 2026-11-24 整理。預設 dry-run：`python3 send_seed.py`（已跑過：3 個來源＋53 筆切片，無錯誤）。
> 只寫開發庫（worldline-borders-dev，DB 5442，API 預設 `http://127.0.0.1:5052`）；腳本拒絕送往 5051。Tai 同意後才 `--send`。
> 送出前請先決定文末「待拍板」各題；決定改變日期的，改 `build/make_requests.py` 後重跑（它會重新逐字核對引文）。

## 依據

- 憲法 §6「陣營」（2026-11-24 分體系）：二戰體系分軸心、同盟、共同交戰／合作、中立／未結盟；只依有紀錄、最嚴謹的正式加入文件判定（三國同盟條約簽署／加入議定書、聯合國家宣言簽署）；宣戰日只作補充。未正式加入但共同作戰或合作者歸「共同交戰／合作」。每段都附來源。
- `docs/source-rules.md` §6：陣營最低等級 **A**。本批 primary 引用全是 A（官方外交文書彙編、美國國務院條約彙編）；Avalon、Wikipedia、Wikidata 只拿來找候選，沒有引用。
- API 檢查（`RegimeAlignmentsEndpoints.Create`、`CitationPolicy.WhyNotQualifiedAlignmentPrimary`）：primary 要有 locator、授權在允許清單；同政權同體系不可重疊。`send_seed.py` 在 dry-run 時做同樣的檢查，另查本批內部有無重疊。每筆都明寫 `"system": "ww2"`。
- 開發庫既有切片不動：deutsches-reich axis 兩段、united-kingdom allies 1942-01-01、french-state-vichy co_belligerent 1940-07-11。本批 53 個政權目前都沒有切片，不會重疊。

## 來源

| placeholder | 來源 | 等級 | 授權 | 狀態 |
|---|---|---|---|---|
| SRC_FRUS_1942_I | FRUS 1942 vol. I（國務院／GPO 1960） | A | us_federal_pd | **沿用**開發庫 `01a194fb-c3ee-…`（AL_UK_ALLIES_1942 用的那一筆；庫裡另有一筆同書 `01a1943f-2cc0-…` 評 B，未用） |
| SRC_FRUS_JAPAN_V2 | FRUS Japan 1931–41 vol. II（國務院／GPO 1943） | A | us_federal_pd | **沿用** `01a194fb-c4b9-…` |
| SRC_BEVANS_V3 | Bevans, *Treaties and Other International Agreements of the USA 1776–1949*, vol. 3: Multilateral 1931–1945（國務院 1969） | A | us_federal_pd | 新增；國會圖書館 PDF 全文核對 |
| SRC_DGFP_D11_HMSO | DGFP Series D vol. XI（HMSO 1961） | A | pd_expired（皇家著作權 50 年，2011 年底屆滿；比照 SRC_DGFP_D6） | 新增；archive.org 全文核對 |
| SRC_DGFP_D12_GPO | DGFP Series D vol. XII（國務院 Publication 7384，GPO 1962） | A | us_federal_pd | 新增；archive.org 全文核對 |

新來源都帶 `grade`、`gradeBasis`、`family`。Bevans 與 FRUS 同屬美國國務院（family `us-state-dept`／`us-frus`），不算兩個獨立家族；本批每筆只靠一筆 A，依 §5 已足以「已查證」。

## 切片（53 筆）

區間是半開 [start, end)。引文都是逐字複製、≤80 字，`build/make_requests.py` 對 `build/extracts/` 的原文逐條比對過。

### 軸心（6）

| 政權 | 期間 | 依據文件 | primary（等級） | 引文 |
|---|---|---|---|---|
| kingdom-of-italy | 1940-09-27 – 1943-09-03 | 三國同盟條約簽署；迄日＝對義停戰協定生效 | FRUS Japan v. II Doc. 100, pp. 165–166（A）；迄日 Bevans v. 3 p. 769（A）；date_check Bevans p. 697 註 2 | "Pact Between Japan, Germany, and Italy, Signed at Berlin, September 27, 1940"；"Entered into force September 3, 1943" |
| empire-of-japan | 1940-09-27 – 未定 | 三國同盟條約簽署 | 同上 Doc. 100（A）；date_check Bevans p. 697 | 同上；"The present Pact shall come into effect immediately upon signature" |
| kingdom-of-hungary | 1940-11-20 – 未定 | 加入議定書（維也納） | DGFP XI pp. 208–209 編者註（A） | "The protocol of accession to the Pact was signed by Hungary on November 20, 1940" |
| kingdom-of-romania | 1940-11-23 – 1944-09-12 | 加入議定書（柏林）；迄日＝對羅停戰協定生效（**待拍板**） | DGFP XI pp. 208–209（A）；迄日 Bevans p. 901（A） | "signed by Hungary on November 20, 1940, by Rumania on November 23"；"Entered into force September 12, 1944" |
| slovak-state-1939 | 1940-11-24 – 未定 | 加入議定書（柏林） | DGFP XI pp. 208–209（A） | "by Rumania on November 23, and by Slovakia on November 24" |
| tsardom-of-bulgaria | 1941-03-01 – 1944-10-28 | 加入議定書（維也納）；迄日＝對保停戰協定生效（**待拍板**） | DGFP XII Doc. 114, p. 203 註 1（A）；迄日 Bevans p. 909（A） | "For the text of the protocol of accession, signed at Vienna on Mar. 1, 1941"；"Entered into force October 28, 1944" |

- DGFP XI 的編者註說三國加入文件本身未收入該冊，原文刊在 *Monatshefte für Auswärtige Politik* 1940 年 12 月號 pp. 951–952（沒有取得）。依據是官方彙編的編者註，不是議定書原文。
- 義大利迄日：Bevans 記停戰協定「Entered into force September 3, 1943」，所以採 9-03，不採 9-08 公開宣布日。

### 同盟（46）

**創始簽署國（25，另有 united-kingdom 已在庫裡）**：起日都是 1942-01-01，迄日未定。primary 都是 FRUS 1942 v. I, Doc. 18, pp. 25–26（A），引文都有 "Done at Washington January First, 1942." 再加各國的簽署欄：

| 政權 | 簽署欄引文 |
|---|---|
| united-states-of-america | "The United States of America by Franklin D. Roosevelt" |
| soviet-union | "Union of Soviet Socialist Republics Maxim Litvinoff" |
| republic-of-china-nationalist | "National Government of the Republic of China Tse-Vung Soong" |
| commonwealth-of-australia | "The Commonwealth of Australia by R. G. Casey" |
| kingdom-of-belgium ※ | "The Kingdom of Belgium by Cte E. v. Straten" |
| canada | "Canada by Leighton McCarthy" |
| costa-rica | "The Republic of Costa Rica by Luis Fernández" |
| cuba | "The Republic of Cuba by Aurelio F. Concheso" |
| czechoslovak-republic ※ | "Czechoslovak Republic by V. S. Hurban" |
| dominican-republic | "The Dominican Republic by J. M. Troncoso" |
| el-salvador | "The Republic of El Salvador by C. A. Alfaro" |
| kingdom-of-greece ※ | "The Kingdom of Greece by Cimon P. Diamantopoulos" |
| guatemala | "The Republic of Guatemala by:— Enrique Lopez-Herrarte" |
| haiti | "La Republique d'Haiti par Fernand Dennis" |
| honduras | "The Republic of Honduras by Julián R. Cáceres" |
| british-raj（簽署名義 India） | "India by Girja Shankar Bajpai" |
| grand-duchy-of-luxembourg ※ | "The Grand Duchy of Luxembourg by Hugues Le Gallais" |
| kingdom-of-the-netherlands ※ | "The Kingdom of the Netherlands A. Loudon" |
| dominion-of-new-zealand | "Govt of the Dominion of New Zealand by Frank Langstone" |
| nicaragua | "The Republic of Nicaragua by León De Bayle" |
| kingdom-of-norway ※ | "The Kingdom of Norway by W. Munthe Morgenstierne" |
| panama | "The Republic of Panamá by Jaén Guardia" |
| polish-republic ※ | "The Republic of Poland by Jan Ciechanowski" |
| union-of-south-africa | "The Union of South Africa by Ralph W. Close" |
| kingdom-of-yugoslavia ※ | "The Kingdom of Yugoslavia by Constantin A. Fotitch" |

※ 流亡政府簽署。這些政權在 1942-01-01 的開發庫裡沒有領土紀錄，切片寫入後地圖上不會顯色；比利時、荷蘭、挪威、盧森堡、希臘、捷克斯洛伐克日後回到同一政權，波蘭、南斯拉夫則由別的政權接續（見待拍板 4）。

**後續簽署國（21）**：primary 都是 Bevans v. 3 p. 698 宣言文末的方括號附註（A），開頭為 "The declaration was subsequently signed for"。起日取**宣言簽署日**，迄日未定。

| 政權 | 起日 | 引文 |
|---|---|---|
| mexico | 1942-06-14 | "Mexico and the Philippines (June 14, 1942)" |
| commonwealth-of-the-philippines | 1942-06-14 | 同上 |
| kingdom-of-iraq | 1943-04-10 | "Iraq and Brazil (April 10, 1943)" |
| brazil | 1943-04-10 | 同上 |
| bolivia | 1943-05-05 | "Bolivia (May 5, 1943)" |
| imperial-state-of-iran | 1943-09-14 | "Iran (September 14, 1943)" |
| colombia | 1944-01-17 | "Colombia (January 17, 1944)" |
| ethiopian-empire | 1944-03-07 | "Ethiopia (March 7, 1944)" |
| liberia | 1944-04-10 | "Liberia (April 10, 1944)" |
| provisional-government-french-republic | 1945-01-01 | "France (January 1, 1945)" |
| ecuador | 1945-02-14 | "Ecuador, Paraguay, Peru, and Chile (February 14, 1945)" |
| paraguay | 1945-02-14 | 同上 |
| peru | 1945-02-14 | 同上 |
| chile | 1945-02-14 | 同上 |
| united-states-of-venezuela | 1945-02-20 | "Venezuela (February 20, 1945)" |
| uruguay | 1945-02-24 | "Uruguay (February 24, 1945)" |
| republic-of-turkey | 1945-02-28 | "Turkey and Egypt (February 28, 1945)" |
| kingdom-of-egypt | 1945-02-28 | 同上 |
| kingdom-of-saudi-arabia | 1945-04-12 | "Saudi Arabia, Syria, and Lebanon (April 12, 1945)" |
| syrian-republic-mandate | 1945-04-12 | 同上 |
| lebanese-republic-mandate | 1945-04-12 | 同上 |

### 共同交戰／合作（1）

| 政權 | 期間 | 依據文件 | primary（等級） | 引文 |
|---|---|---|---|---|
| kingdom-of-thailand | 1941-12-21 – 未定 | 泰日同盟條約簽署（憲法 §6 明列泰國） | FRUS 1942 v. I, Doc. 803, p. 913 及註 3（A） | "the conclusion of a Treaty of Alliance between the Thai Government and Japan"；註 3 "Signed at Bangkok, December 21, 1941." |

## 沒有準備的（暫緩或排除）

| 政權／情況 | 原因 |
|---|---|
| kingdom-of-yugoslavia **軸心** 1941-03-25 | 有 A 出處（DGFP XII Doc. 205, p. 353：「Yugoslavia's accession to the Tripartite Pact today」，維也納 1941-03-25），但 3-27 政變後新政府沒有正式退出的文件，4-06 遭入侵；迄日沒有文件可依。依指示列為暫緩（待拍板 3）。同盟切片（1942-01-01）照常準備，兩者不衝突，只要日後軸心切片的迄日不晚於 1942-01-01 |
| independent-state-of-croatia 軸心 | 找不到 A 出處載明簽署日。DGFP XII Doc. 629（p. 1028）只說議定書「to be signed at Venice in the middle of June」；索引層的資料有 6-15 與 6-27 兩種說法。ALEX（奧地利國家圖書館的帝國法律公報掃描）有機器人驗證，沒有繞過 |
| kingdom-of-italy 1939-05-22 – 1940-09-27（鋼鐵條約） | Tai 2026-10-30 只對德國拍板以鋼鐵條約為前段依據；義大利是同一條約的另一方，但要不要比照沒有拍板（待拍板 5）。出處可沿用 SRC_DGFP_D6_GPO Doc. No. 426 |
| kingdom-of-italy 1943-10 以後、kingdom-of-romania 1944-09 以後、tsardom-of-bulgaria 1944-10 以後 | 停戰後都站到同盟國一方作戰，但沒有簽聯合國家宣言。是否歸「共同交戰」牽涉陣營值不分站哪一方（待拍板 1） |
| republic-of-finland 共同交戰 1941–44 | 憲法明列，但起日沒有正式文件可依（1941-06 開戰屬參戰日，只能作補充；1944-06 里蒂—里賓特洛甫協議是後期才有的），也還沒找到 A 出處。迄日可依 1944-09-19 莫斯科停戰協定，但美國不是締約方，Bevans 沒有收 |
| italian-social-republic、manchukuo、reorganized-national-government-nanjing、mengjiang、state-of-burma、second-philippine-republic、occupied-greece-hellenic-state 等附從政權 | 都沒有加入三國同盟條約。要歸「共同交戰」需要逐一找合作文件的 A 出處，本批沒做 |
| kingdom-of-hungary 迄日 | 1945-01-20 停戰協定（Bevans p. 995）由「匈牙利臨時國民政府」簽署，那是庫裡另一個政權（hungarian-provisional-national-government），所以王國的切片迄日留空 |
| empire-of-japan、slovak-state-1939 迄日 | 沒有正式退出文件，迄日留空，不推測（與德國 AL_DE_AXIS 一致） |
| argentina | 1945 年前沒有簽聯合國家宣言（Bevans 名單沒有），不列同盟。宣戰日只作補充 |
| kingdom-of-denmark、spanish-state 等 | 簽反共產國際協定不構成三國同盟條約成員，不列軸心 |

缺的政權：本批需要的政權開發庫都有（萬一要做 1945-04 以前的「法國」，宣言是 1945-01-01 由 provisional-government-french-republic 簽的，自由法國、法蘭西民族解放委員會都不是簽署方）。

## 待拍板（沒有自行決定）

1. **「共同交戰」不分站哪一方。** 二戰的陣營值只有 axis／allies／co_belligerent／neutral。維琪法國、泰國、芬蘭（跟軸心一方）和 1943 年後的義大利、1944 年後的羅馬尼亞與保加利亞（跟同盟一方）都會是同一個 `co_belligerent`，陣營視角的蒙版會是同一種顏色。要不要分成兩個值（例：`co_belligerent_axis`／`co_belligerent_allies`）或加一欄註明站哪一方？
2. **停戰的迄日取哪一天。** 本批預設取停戰協定**生效日**（義 1943-09-03、羅 1944-09-12、保 1944-10-28）。另有選擇：羅馬尼亞協定第 1 條記 1944-08-24 凌晨 4 時起退出戰爭；保加利亞第 1(a) 條記 9-06 與德國斷交、9-09 停火；義大利 9-08 公開宣布。
3. **南斯拉夫 1941-03-25 加入後，軸心切片在哪天結束？** 選項：3-27 政變（沒有退出文件）、4-06 遭入侵、或不建軸心切片。
4. **流亡政府的同盟切片。** 波蘭、南斯拉夫等以流亡政府簽署；庫裡把流亡政府當同一政權、只是當時沒有領土。本批照這個模式寫在原政權上。可以這樣嗎？
5. **義大利要不要比照德國，以 1939-05-22 鋼鐵條約當軸心前段？**
6. **後續加入國用簽署日還是遞交加入照會的日期？** Bevans 記的是在宣言上簽署的日期；不少國家更早就以照會表示加入（照會日期沒有用 A 出處核對，所以本批沒有列）。憲法說「最嚴謹的正式加入文件」，本批預設簽署日。
7. **泰國的起日。** 本批取 1941-12-21 泰日同盟條約（正式合作文件）；1942-01-25 對英美宣戰只作補充。

## 檔案

- `requests/`：依檔名順序送出。01＝來源，02＝軸心，03＝同盟創始國，04＝同盟後續簽署國，05＝共同交戰。
- `prior-ids.json`：既有政權與既有來源的 id（2026-11-24 從開發庫唯讀 SELECT 查出）。
- `send_seed.py`：dry-run 預設；做與 API 相同的檢查；`--send` 時每成功一筆就寫入 `sent-ids.json`，補送時跳過已送的。
- `build/make_requests.py`：產生 requests，並把每段引文對 `build/extracts/`（公有領域原文摘錄）逐字比對；改日期後重跑：`python3 -I build/make_requests.py . build/extracts`。
