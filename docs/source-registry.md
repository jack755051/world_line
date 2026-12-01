# 來源登記簿

日期：2026-12-01。狀態：**已決定**（Tai 2026-12-01「好，照建議做」：R1–R4 照第 4 節建議）。
依據：`docs/source-rules.md` §2「每份來源只評一次等級……登記簿的位置與格式在工具整合時決定」。

## 1. 現況（2026-12-01 盤點，只讀不改）

| 位置 | 內容 |
|---|---|
| 人物生平 seed（`data/seed/leaders/**/research.json` 等，不含 prefilter、aligned） | 10,638 筆來源宣告，每個人、每一批各自登記一次 |
| 戰役 `sources.json` | 敦克爾克 7、波蘭 10、上海 13 筆。等級另外寫在每筆引文上，家族和立場寫在 `battle.config.json` 的 `sourceFamilies` |
| 資料庫 `sources` 表 | 2,297 筆，其中 1,132 筆有等級（§9a、D4）；有 `grade`、`grade_basis`、`family` 欄 |

全部 seed 合計：
- 有網址的宣告 9,816 筆，不同網址 4,816 個。
- 2,085 個網址登記超過一次。最多的一個登記了 127 次，分散在 16 個檔。
- **69 個網址在不同地方評了不同等級**，例如 A 和 B、B 和 C。照 §2，這些都要列給 Tai，不由程式選。
- 戰役三場：同一網址的引文等級都一致，沒有衝突。

## 2. 建議

### 2.1 放哪裡：repo 裡一個檔，資料庫從它產生

`data/source-registry.jsonl`，一行一份來源。

- 跟其他資料一樣，seed 是正本，資料庫照 seed 寫入。資料庫 `sources` 表的 id 記在登記簿那一筆的 `dbId`。
- 不選「資料庫當正本」：寫資料庫是另一個 session 的範圍，而且各流程取資料時都不連資料庫。
- 用 JSONL：新增是加一行。修改用文字編輯改那一行，不整檔重寫。

### 2.2 每一筆的格式

單位是「作品＋實際讀到的版本」（§2）。同一份作品的轉錄本和掃描是兩筆，用 `work` 連起來。

```json
{"key": "da-digests-poland-1942",
 "work": "da-digests-poland-1942",
 "title": "…", "authors": "…", "publisher": "…", "year": "1942", "edition": null,
 "url": "https://…", "altUrls": [],
 "version": "transcription",
 "archiveSnapshot": null,
 "manual": null,
 "grade": "B", "gradeBasis": "…", "family": "…", "side": "…",
 "license": null,
 "rawSha256": ["…"],
 "dbId": null,
 "registeredOn": "2026-12-01", "decision": null}
```

| 欄位 | 意思 |
|---|---|
| `key` | 來源代碼，全專案唯一，各流程的引文用 `sourceKey` 指向它 |
| `work` | 同一份作品的不同版本填同一個值 |
| `version` | `scan`（掃描、原件影像）、`transcription`（轉錄本）、`edition`（排印本）、`web`（網頁本身就是原件）。§2 的「轉錄本和掃描分別評等」靠這一欄 |
| `archiveSnapshot` | 原站失效、改用封存快照時記 `{url, date}`（§2a） |
| `manual` | Tai 親手取得被擋的頁面時，記 `{by, on}`（§2a 人工取得） |
| `grade`、`gradeBasis` | 等級與評等依據。只評一次；要改由 Tai 決定 |
| `family` | 家族代號：同機構、同底稿或互相轉引的填同一個 |
| `side` | 立場（交戰哪一方、或中立）。現在只有戰役在用，寫在 `battle.config.json` |
| `rawSha256` | 共用快取裡讀到的原文雜湊（§2a），可以有好幾份 |
| `dbId` | 資料庫 `sources.id`，寫進資料庫後才有 |
| `decision` | 等級或家族是依哪一筆 Tai 的決定定的，例如戰役 `D-012`、`source-rules §2` |

### 2.3 怎麼用

- **引文**：照樣帶 `sourceKey` 和 `grade`。`grade` 照登記簿抄，合併工具比對，不一樣就列給 Tai（`candidate-format.md` §4）。
- **新登記**：找來源的那一段交 `stage: source` 的候選，`target` 是登記簿。合併工具先用網址和 `work` 查有沒有登記過：
  - 有：沿用，不新增。
  - 沒有：新來源一律列給 Tai（新家族、新等級，`DATA-WORKFLOW.md` 第 2 節），Tai 收了才寫入。
- **改等級、改家族**：交 `op: change` 的候選，一律列給 Tai，舊內容留在合併紀錄。
- **工具**：`tools/source_registry.py`，提供查詢（依代碼、依網址）、檢查（引文等級和登記簿不一致、同一網址登記兩次、缺評等依據），不提供直接寫入；寫入只經合併工具。

### 2.4 戰役現有的檔

戰役的 `sources.json` 和 `battle.config.json` 的 `sourceFamilies` 搬進登記簿後怎麼處理，等**套用既有資料**的階段再做，現在不動。工具先兩邊都讀：登記簿有就用登記簿，沒有就照舊。

## 3. 這一步只做工具，不搬資料

這一步做了（2026-12-01）：
- 本文
- 空的 `data/source-registry.jsonl`
- `tools/source_registry.py`：`get`、`url`、`check`、`check-citations`，只讀
- 合併工具接上：`target: source-registry`；新增、修改、撤掉都列給 Tai；同一網址同一版本登記兩次（已登記的或同一批裡的）另外註明；引文的 `sourceKey` 先查登記簿，沒有再查戰役 `sources.json`

這一步不做，留到套用既有資料的階段：
- 把 10,638＋30 筆舊宣告去重後建成登記簿
- 69 個等級衝突列給 Tai
- 對上資料庫 `sources` 的 2,297 筆、填 `dbId`
- 戰役引文改指登記簿

## 4. Tai 的決定（2026-12-01「好，照建議做」，四項都照建議）

| # | 問題 | 決定 |
|---|---|---|
| R1 | 登記簿放哪裡 | repo 裡的 `data/source-registry.jsonl` 當正本，資料庫從它產生 |
| R2 | 單位與版本 | 「作品＋實際讀到的版本」一筆，用 `version` 區分掃描和轉錄本，`work` 串起同一份作品 |
| R3 | 立場 `side` 放進登記簿 | 放。立場是來源本身的性質，不是某一場戰役的設定 |
| R4 | 戰役 `sources.json`、`sourceFamilies` | 這一步不動，套用既有資料時再搬 |
