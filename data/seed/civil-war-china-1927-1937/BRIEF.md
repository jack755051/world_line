# 開工說明：國共內戰 1927–1937（研究稿）

給新開的 session。Tai 2026-11-26 回覆「照建議」決定了範圍與呈現方式（憲法 §6「陣營」內戰一句、修訂紀錄「2026-11-26 使用者拍板：內戰的呈現方式與範圍」）。**先讀憲法這兩段，再讀 `source-rules` skill。**

## 開工必做（Tai 2026-11-26）

1. **新 session 開工時先讀這份 BRIEF.md**，再照上面讀憲法兩段與 `source-rules`。
2. **寫入任何 `civil_war` 事件之前，先重啟 5051 API**，用本資料夾的 `restart-5051.sh`。這就是之前那支，只把 log 路徑改成 `/private/tmp/worldline-api5051.log`，可以用 `LOG=` 指定別的路徑。
   - 原因：目前 5051 是 2026-11-26 13:44 啟動的舊版，不接受 `civil_war`。`bin/Debug` 在 13:59 重建，已經包含 `CivilWar`，所以重啟就好，不用重新 build。如果之後又改了後端，要先 `dotnet build`。
   - 這支腳本會檢查連線字串是不是 5442，不是就停止。結束時應該印出「5051 回應 200」。
   - 重啟前後都要通知 `world-line-battle-demo-87`，因為那個 session 也在用 5051。
   - 確認方式：先跑 `send_seed.py --check-api`，通過了再交給 Tai 執行 `--send`。

## 範圍

- 時間：1927-04（清黨、第一次國共合作破裂）～1937（第二次國共合作、抗戰全面爆發）。1945-09-30 以後不做（§1 第一階段只到這天，改範圍要 Tai 先改憲法）。
- 要做的：
  1. **政權**：中華蘇維埃共和國（1931-11-07 成立～1937 改制）等中共方政權是否另立政權、起迄日，以及與既有 `republic-of-china-nationalist`（國民政府）的關係。開發庫目前**沒有**中共方任何政權。
  2. **控制區**：各蘇區（中央蘇區、鄂豫皖、湘鄂西、川陝、陝甘等）在各時期的實際控制範圍——放在主地圖的「實際控制」軸（主權軸仍是國民政府）。
  3. **事件**：內戰事件一律用新事件類型 **`civil_war`**（不要用 `war`）；圍剿、長征等用 `campaign`／`operation`，戰鬥用 `battle`。
  4. **戰役**：個別戰役（如五次圍剿、長征路線）走既有戰役流程（`demos/battle-v2.5/DATA-WORKFLOW.md`、`battle-run` skill），不另做新視圖。
- 不做：陣營（內戰不建陣營體系）；1937–45 抗戰期間的國共摩擦（皖南事變等，留待之後，也一律 `civil_war`）。

## 規則重點

- 政權、控制、事件最低 A／B；中共方事實只有國府方出處（或反之）時，一律待查證（對手方出處，source-rules）。
- 先查主專案既有資料（`data/seed/ohm-b3-asia-oceania-1908-1937`、`data/seed/battles/shanghai_1937`、憲法來源規則）再找新來源。
- 中共方政權是「政權」還是「控制區」、要不要另立政權，屬於規則問題，**列成待拍板給 Tai**，不要自己決定。

## 交付與協調

- 先交**研究稿**（本資料夾：README、requests、extracts、dry-run），不寫庫；比照 `data/seed/ww1/alignments` 的格式（`build/make_requests.py`＋`send_seed.py` dry-run／`--check-api`／`--send`）。
- 寫庫只寫開發庫 5442，由 Tai 執行 `--send`；每次寫入前後通知 session `world-line-battle-demo-87`。
- 5051 API 要重啟後才接受 `civil_war`（migration `20261126055853_EventKindCivilWar` 已套用到 5442，但執行中的 API 是舊版）。
- git：只提交自己的路徑（`git commit -- <paths>`），不要用裸 `git stash`。
- 不繞過任何驗證頁（Cloudflare、CAPTCHA、403）。

## 之後

國共做完後是俄國內戰（1917–1922，資料庫已有遠東共和國、南俄政府、烏克蘭人民共和國等）。美國南北戰爭在範圍外，等時間範圍延伸。
