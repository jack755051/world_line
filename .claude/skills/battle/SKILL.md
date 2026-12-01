---
name: battle
description: 戰役資料總流程（六段：找來源、抄文字、讀圖、合併、自檢、匯入）。開一場新戰役、補一場戰役的資料、問「這場戰役下一步做什麼」「離上線差什麼」時用。只調度：每段呼叫既有工具，寫明每段交什麼、在哪裡停下等 Tai。抄文字那段細節在 battle-run 技能。
---

# 戰役資料總流程（G9）

這份只寫「哪一段用哪支工具、交什麼、在哪裡停」。標準本身在：
- 來源規則：`docs/source-rules.md`（操作版是 `source-rules` 技能，開工前先讀）
- 戰役標準：`demos/battle-v2.5/DATA-WORKFLOW.md`（六段、三級、上線條件、固定檔清單）
- 候選檔格式：`docs/candidate-format.md`；來源登記簿：`docs/source-registry.md`
- 這場戰役的計畫與決定：`data/seed/battles/<battle>/PLAN.md`、`decisions.md`

有出入時以上面的文件為準，不以本技能為準。

## 一定要守的

- **只有第 4 段寫 seed**（`tools/battles/merge.py --apply`）。其他工具只寫 staging（`~/wl-battle-staging/<battle>/`）或檢查報告。不手改 seed，不寫建置程式。
- **不寫資料庫**。第 6 段的資料庫寫入另外要 Tai 同意，而且屬於另一個 session 的範圍（要備份、預演）。
- **要花模型費用的步驟先報估計用量，等 Tai 同意**：`discover`、`run`、`map_run read`。各自有 `--dry`。
- **每次回報附這個 session 的大約用量**；`battle_run tokens --stop-tokens` 超過門檻就停。
- **只在 Tai 說要提交時才 commit。**
- 不繞過 Cloudflare、403、登入頁；不推算日期、不用預設值填空、不在兩個說法之間自己選。
- 改 JSON 設定檔用文字編輯，不整檔重寫。

## 開工前

```bash
cd <repo>; export PYTHONDONTWRITEBYTECODE=1 CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0
B=<battle>; ST=$HOME/wl-battle-staging/$B
python3 -I tools/battles/check_format.py $B     # 固定檔清單與欄位（5a）
python3 -I tools/battles/check_launch.py $B     # 離上線差多少（5d）
```
看 `PLAN.md`（起訖、層級、預計出處與地圖）和 `decisions.md`。缺 `phases.json`、關鍵時刻（decisions.md 的「關鍵時刻：YYYY-MM-DD」）時，先列給 Tai，不自己定。

## 六段

| 段 | 工具 | 交什麼 | 停下等 Tai |
|---|---|---|---|
| 1 找來源 | `battle_run plan` → `context` → `discover`（花費）→ `fetch` → `register` | `candidates/<日期>-source-NN.json`（target `source-registry`） | `discover` 前報用量；新來源一律列給 Tai |
| 2 抄文字 | `battle-run` 技能：`prep` → `run`（花費）→ `verify` | `candidates/<日期>-text-NN.json` | `run` 前報用量 |
| 3 讀圖 | `map_run prep` → `read`（花費，兩次各一個 session）→ `assemble`；缺地名用 `osm_lookup` | `candidates/<日期>-map-NN.json`（一整張圖一筆） | `read` 前報用量；整張圖一律列給 Tai |
| 4 合併 | `merge.py <候選檔>` 預演 → 報告 → `--apply` | seed、`merge-log.jsonl`、`checks/merge-<runId>.md` | 「列給 Tai」的等 Tai 在 `decisions.md` 記「合併：<cid> 收／不收」後再跑 |
| 5 自檢 | 見下 | `checks/` 下的報告 | 有錯先回報 |
| 6 匯入 | 展示頁：`demos/battle-v2.5/tools/import_battle_data.py`；資料庫：`write_battle_sql` → `db_write`（預演） | 展示頁資料；SQL 與預演報告 | 寫資料庫要 Tai 同意 |

### 1 找來源

```bash
python3 -I tools/battles/battle_run/cli.py plan     --repo "$PWD" --battle $B --stage $ST
python3 -I tools/battles/battle_run/cli.py context  --repo "$PWD" --battle $B --stage $ST
python3 -I tools/battles/battle_run/cli.py discover --repo "$PWD" --battle $B --stage $ST --dry      # 先看提示詞字數
python3 -I tools/battles/battle_run/cli.py discover --repo "$PWD" --battle $B --stage $ST --budget 1 # Tai 同意後
python3 -I tools/battles/battle_run/cli.py fetch    --repo "$PWD" --battle $B --stage $ST
python3 -I tools/battles/battle_run/cli.py register --repo "$PWD" --battle $B --stage $ST
```
- 先把已有來源讀完，再找新來源。`--informal` 找 C 級（§6b E1 非正式資料），X 級不收。
- 抓取一律經 `tools/source_fetch.py`（§2a）。被擋記 blocked，不繞過。
- `register` 只交原文已在共用快取的來源；discover 沒給的欄位留空，合併工具會退件並寫明缺什麼。

### 2 抄文字

照 `battle-run` 技能。輸出 `candidates/<日期>-text-NN.json`，舊格式的 staging 候選用 `tools/battles/convert_candidates.py` 轉，轉來的一律列給 Tai。

### 3 讀圖

```bash
python3 -I tools/battles/map_run/cli.py prep     --battle $B --map <mapKey> --reading 1
python3 -I tools/battles/map_run/cli.py read     --battle $B --map <mapKey> --reading 1 --dry   # 估用量
python3 -I tools/battles/map_run/cli.py read     --battle $B --map <mapKey> --reading 1         # Tai 同意後
#（上線要讀兩次：--reading 2 再 prep、read 一次）
python3 -I tools/battles/map_run/cli.py assemble --battle $B --map <mapKey> --reading 1|2
```
- 圖要先在 `map-catalog.json` 登記（出處、等級、圖上日期）；原圖要和 `maps/SHA256SUMS.txt` 一致。
- 全戰區圖的分級（`scaleClass`）要在配準前寫進圖目錄（§6a），不能因為過不了門檻才改。
- `assemble` 列出 `osm-places.json` 沒有的地名。要補就跑 `python3 -I tools/battles/osm_lookup.py $B 名稱=查詢字串`（連網，寫地名快取），再 `assemble` 一次。
- 2026-12-01 實測（波蘭 kennedy-map-8，1196×782，6 塊）：每讀一次約 1.5 萬 token、0.10 美元。

### 4 合併

```bash
python3 -I tools/battles/merge.py $ST/candidates/<runId>.json           # 預演：報告寫在候選檔旁
python3 -I tools/battles/merge.py $ST/candidates/<runId>.json --apply   # 自動合併的寫進 seed
```
- 自動合併只有：新增、A／B、引文核對通過、和既有資料不衝突的文字紀錄。其他（修改、撤掉、衝突、來源、讀圖、階段、第一筆非正式資料、舊格式轉換）都列給 Tai。
- 把「列給 Tai」的清單原樣給 Tai，不替 Tai 決定。Tai 決定後記進 `decisions.md` 的那一筆 `### D-NNN` 底下，再跑一次。

### 5 自檢（只寫報告）

```bash
python3 -I tools/battles/check_format.py   $B   # 5a 格式
python3 -I tools/battles/verify_quotes.py  $B   # 5b 引文逐字（§2b）
python3 -I tools/battles/crosscheck.py     $B   # 5c 可信程度（§5）
python3 -I tools/battles/compare_readings.py $B # 兩次讀圖比對
python3 -I tools/battles/match_units.py    $B   # 圖上標註對名冊
python3 -I tools/battles/check_launch.py   $B   # 5d 上線標準
python3 -I tools/source_registry.py check-citations data/seed/battles/$B   # 引文等級和登記簿一致
```

### 6 匯入

- 展示頁：`cd demos/battle-v2.5 && python3 -I tools/import_battle_data.py <battle-id>`。
- 資料庫：`write_battle_sql.py` 只產生 SQL；`db_write.py` 預設預演。`--apply` 要 Tai 同意，並由負責資料庫的 session 做。

## 推導資料（不屬於六段）

- `tools/battles/build_r4.py <battle>`：由已合併的讀圖前線與文字頂點推 `r4-fronts.json`，寫到 `$ST/derived/` 並交候選檔（`candidates/<日期>-derived-r4-NN.json`，整個檔一筆），走合併工具、一律列給 Tai。和 seed 相同就不交。
- `tools/battles/build_r8.py`：當年疆界參照清單，要讀 5052 開發 API（2026-11-30 回 500），直接寫 seed，用之前先問 Tai。
- `tools/battles/build_campaign.py <battle>`：由 seed 產生 `data/campaigns/<battle>.json`（G3；名稱 name.json、起訖與交戰方等 battle.config.json 的 mainPhase／campaign、階段 phases.json、示意圖形 schematic.json、據點 campaign.strongpoints 列的 r6 紀錄）。`data/campaigns/` 不手改。之後 `tools/campaigns/build.py` 產生前端靜態檔（動 `frontend/` 前問 Tai）。
- 既有階段資料一次性轉換：`tools/battles/convert_phases.py <battle> [--main campaigns|research] [--max-seq N]`，交 `phases.json` 候選。

## 回報格式

每段結束回報：做了什麼、產出檔案、數字（候選幾筆、列給 Tai 幾筆、退件幾筆與理由）、這個 session 的大約用量、下一步要 Tai 決定什麼。
