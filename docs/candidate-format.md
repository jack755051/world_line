# 候選檔格式（全專案共用）

日期：2026-11-30。狀態：**已決定**（Tai 2026-11-30「都照建議」「好」）。
用途：取資料（找來源、抄文字、讀圖）交給合併的唯一格式。所有資料種類共用：戰役、人物生平、疆界、控制、事件……。合併工具只認這一種。
- 來源規則（等級、取得、逐字核對、可信程度、各類資料的例外）在 `docs/source-rules.md`。候選檔只負責「交資料」，不帶任何規則判斷。
- 各類資料只各自定兩樣：`target` 可以寫哪些檔、`record` 長什麼樣。戰役的定義在 `demos/battle-v2.5/DATA-WORKFLOW.md`；其他類資料等工具整合輪到時，寫在各自的流程文件。
- 合併工具先只做戰役。

## 1. 為什麼要這份格式（2026-11-30 盤點）

以波蘭為例（`~/wl-battle-staging/poland_1939/`）：
- 抄文字的工具產出 4 種候選檔，每筆混著 7 種只在 staging 用的欄位。
- 讀圖沒有候選檔，直接寫進 seed。
- 合併靠人照 `MERGE-NOTES.md` 的 6 個步驟手動做：刪欄位、複製原文快取、另外查 OSM、再用 `--apply` 跑三支檢查，最後寫了一支波蘭專用的建置程式。
- Tai 的裁示寫在那份說明裡，沒有進 seed。

## 2. 原則

1. **候選紀錄和 seed 紀錄同一個格式**：`record` 就是 seed 裡那一筆的樣子，合併時原樣寫入，不轉換、不刪欄位。staging 專用的資訊放在 `record` 外面。
2. **產出端只交資料，不下判斷**（Tai 2026-11-30）：
   - 產出端不填可信程度、不填「要不要列給 Tai」。
   - 這些由合併工具跑同一組檢查算出來。
   - 產出端自己的驗收結果可以附上供參考（`producerCheck`），合併工具會重跑，不採信。
3. **每筆有固定編號**：由內容算出，同一筆重跑得到同一個編號；合併過的不會重複合併。
4. **原文附雜湊**：每筆引文都指向共用快取裡的原文（`source-rules.md` §2a），合併時不用再複製快取。
5. **一批一個檔**：一次執行產出一個檔，不覆寫舊檔。
6. **修改、撤掉既有紀錄一律列給 Tai**，只有新增的紀錄可能自動合併。

## 3. 檔案

位置：`<staging>/<domain>/<key>/candidates/<runId>.json`
- `<staging>`：repo 外的暫存區，預設 `~/wl-staging/`。戰役現有的 `~/wl-battle-staging/<battle>/` 在工具整合時搬過來。
- `runId`：`<日期>-<stage>-<流水號>`，例：`2026-11-30-text-01`。

```json
{
  "schema": "wl-candidates/1",
  "domain": "battle",
  "key": "poland_1939",
  "stage": "source | text | map",
  "run": {
    "runId": "2026-11-30-text-01",
    "tool": "tools/battles/battle_run/run.py",
    "model": "sonnet",
    "producedOn": "2026-11-30",
    "reading": null,
    "usage": {"tokens": 7700}
  },
  "candidates": [ … ],
  "notFound": [ … ],
  "rejected": [ … ]
}
```

| 欄位 | 意思 |
|---|---|
| `domain` | 資料種類：`battle`、`leader`、`border`、`control`、`event`…… |
| `key` | 哪一筆主體：戰役代號、人物代號、地區代號…… |
| `stage` | 哪一段交的：找來源、抄文字、讀圖 |
| `run.reading` | 讀圖才用：第 `1` 或第 `2` 次讀圖 |
| `candidates` | 要合併的紀錄 |
| `notFound` | 查過、確定找不到的缺口：寫明試過哪些來源、卡在哪裡。合併時寫進缺口檔，避免下次重查 |
| `rejected` | 產出端自己退掉的，只留作紀錄，不合併 |

## 4. 每一筆候選

```json
{
  "cid": "c-3f9a1e2b7c4d",
  "target": "r3-unit-positions.json",
  "op": "add",
  "replaces": null,
  "gapId": "r3:de-iii-ak",
  "record": {
    "unitKey": "de-iii-ak",
    "date": "1939-09-06",
    "placeAsInSource": "Bromberg",
    "place": {"nameOsm": "Bydgoszcz", "osm": {"type": "relation", "id": 2456288}},
    "citations": [
      {
        "sourceKey": "da-digests-poland-1942",
        "locator": "…",
        "quote": "The III Corps, constituting the right wing element",
        "quoteLang": "en",
        "url": "https://ibiblio.org/hyperwar/Germany/DA-Poland/DA-Poland.html",
        "grade": "B",
        "rawSha256": "…",
        "accessedOn": "2026-11-18"
      }
    ]
  },
  "producerCheck": {"status": "pass", "tool": "battle_run verify"},
  "note": null
}
```

（例子是戰役的部隊位置；`target` 和 `record` 的內容依資料種類而定，其餘欄位所有資料種類相同。）

| 欄位 | 意思 |
|---|---|
| `cid` | 固定編號：`domain`＋`key`＋`target`＋`op`＋紀錄的識別欄位＋每筆引文的「網址＋引文雜湊」＋整筆紀錄內容的雜湊，算 SHA-256 取前 12 碼。內容相同重跑得到同一個編號；內容改了或 op 不同就是新編號（2026-12-01：來源登記這類沒有引文的紀錄，原本修改後編號不變，會被當成已合併） |
| `target` | 要寫進 seed 的哪個檔，必須在該類資料的固定清單裡 |
| `op` | `add` 新增；`change` 修改既有紀錄；`retract` 撤掉既有紀錄。後兩種一律列給 Tai |
| `replaces` | `change`、`retract` 時，指向既有紀錄的識別欄位 |
| `gapId` | 這筆是補哪個缺口（可空） |
| `record` | 和 seed 同格式的紀錄，合併時原樣寫入 |
| `producerCheck` | 產出端自己的驗收結果，只供參考 |

引文規定（所有資料種類相同）：
- `grade` 照來源登記抄，不在候選裡另評；和登記不同的，合併工具列給 Tai（`source-rules.md` §2）。
- `rawSha256` 是共用快取裡原文的雜湊。沒有雜湊、或快取裡找不到的，算沒核對（§2a）。
- 地名沒有 OSM 編號時，`place.osm` 留 `null`。合併工具不查 OSM，列為缺口；查 OSM 是抄文字那一段的工作。

## 5. 三段各自交什麼（所有資料種類相同）

| 段 | `stage` | `record` 是什麼 |
|---|---|---|
| 找來源 | `source` | 一份來源：`sourceKey`、書目、網址、版本、`grade`、`gradeBasis`、`family`、`side`、`rawSha256`。格式照 `docs/source-registry.md`，`target` 是 `source-registry`。新來源、改等級、改家族一律列給 Tai |
| 抄文字 | `text` | 一筆紀錄 |
| 推導 | `derived` | 由 seed 既有資料算出的**整個檔**（例：`build_r4.py` 推出的 `r4-fronts.json`），`target` 是那個檔，`op` 是 `add` 或 `change`。合併工具比對時不計 `confidence` 等計算欄；一律列給 Tai（2026-12-01） |
| 讀圖 | `map` | **一整張圖**的讀圖結果（控制點、標註、線），格式同 seed 的 `digitized/<mapKey>.readings.json`；`target` 是 `digitized/<mapKey>.json`。配準是整張圖一起算的，拆成單筆就失去精度依據（Tai 2026-11-30）。讀兩次時 `run.reading` 記 `2`，`record.secondReading` 放第二次讀到的標註。比對兩次、配準都由合併工具重算（產出端只附預覽），寫進 seed 的 `readings.json`、`<mapKey>.json`、`checks/label-reading2/<mapKey>.json`。工具：`tools/battles/map_run/cli.py`（2026-12-01） |

## 6. 合併工具怎麼用這個格式

1. 讀候選檔，跳過已合併過的 `cid`。
2. 每筆跑同一組檢查：格式、引文（§2b）、可信程度（§5）。檢查只在合併工具做，產出端的結果只供參考（Tai 2026-11-30）。
3. 照分流規則判斷。規則依資料種類而定，戰役見 `DATA-WORKFLOW.md` 第 2 節；共通的是：
   - `change`、`retract`、說法衝突、來源等級或家族問題，一律列給 Tai。
4. 自動合併的寫進 seed，`notFound` 寫進缺口檔。
5. 寫兩樣東西：
   - **合併報告**：新增幾筆、列給 Tai 幾筆、各自的理由。
   - **合併紀錄** `merge-log.jsonl`（Tai 2026-11-30）：放在每個主體的 seed 資料夾，只新增不刪改；每筆記 `cid`、結果（已合併／列給 Tai／退件）、日期。

列給 Tai 的，Tai 決定後記進該主體的決定紀錄（戰役是 `decisions.md`），一筆一行：「合併：<cid> 收」或「合併：<cid> 不收」，放在那一筆決定（`### D-NNN`）底下；再跑一次合併工具就依編號寫入或退件。
- 修改：換掉同一識別的紀錄，原本的內容記進合併紀錄的 `previous`（合併紀錄只新增，等於留下修改前版本）。
- 撤掉：不刪，紀錄加 `retracted`（日期、決定編號、理由）；讀資料的程式一律跳過。

### 6a. 事件類（`domain`＝`event`，2026-12-01）

同一支合併工具 `tools/battles/merge.py`（`docs/event-acquisition-plan.md` E2：全專案只留一支）。和戰役不同的地方：

| 項目 | 事件類 |
|---|---|
| 主體資料夾 | `data/seed/<key>/`（例：`civil-war-china-1927-1937/`），內有 `events.json`、`regimes.json`、`gaps.json`、`decisions.md`、`merge-log.jsonl` |
| 合法的 `target` | 只有 `events.json`、`regimes.json`、`source-registry`；其他一律退件 |
| 檔案格式 | `events.json`、`regimes.json` 是頂層陣列；`record` 和 seed 那一筆同格式（送 API 的 body＋`key`＋`names`） |
| 識別欄位 | 事件用 `key`；政權用 `key`，沒有才用 `slug` |
| 引文 | 紀錄裡所有引文都檢查，包括 `names` 底下的；`sourceKey` 一律查登記簿（事件類沒有 `sources.json`） |
| 自動合併 | 只有新增事件、和 seed 不衝突、每筆引文都過 §2b 且來源已登記、等級一致 |
| 一律列給 Tai | 政權（新建或修改；沒有引文也列給 Tai，Tai 2026-12-01）、`change`、`retract`、說法衝突、來源未登記或等級不一致、來源登記 |
| 退件 | 事件沒有任何引文、`target` 不合法、格式或編號不符、引文沒過核對 |
| 編號 | `make_cid("event", key, target, record, op)` |

## 7. 舊的候選檔

已有的候選檔（例：`~/wl-battle-staging/` 下的 `r3-candidates.json` 等）照舊格式，不轉換。要合併時，用一次性的轉換程式轉成本格式，再走合併工具，不另寫建置程式（Tai 2026-11-30）。
