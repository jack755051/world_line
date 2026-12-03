# 補引用：1939-09-03 英國對德宣戰（研究稿）

> **狀態：已寫入 5442**（2026-11-25 套用 migration `EventCitationAppend`（備份 `.dev/backup/pre-event-citation-append-20261125.dump`）、重啟 5051 後由 Tai 執行 `send_seed.py --send`：來源 1＋追加引用 1，無錯誤；英國自 1939-09-03 起出現在 `/alignments/supplements`）。原狀態：未寫庫，待送。 2026-11-25 準備。待拍板 1 Tai 2026-11-25 拍板 (a)：新增 `POST /api/v1/events/{id}/citations`（AppendEventCitation）；02 號請求已補必填的 `note`（追加理由，zh-Hant／en）。端點需等 5051 重啟並套用 migration `EventCitationAppend`（`event_citations` 加 `added_at`、`addition_note`）後才存在；`send_seed.py --send` 在端點不存在時會直接拒絕，連 01 號來源也不送。

## 為什麼要補

事件 `01a1940e-f4a7-7ffe-9ce2-09261dc1f526`（war，1939-09-03，「英國對德國宣戰，英德進入戰爭狀態」，參與方 united-kingdom、deutsches-reich 兩個 belligerent）沒有任何引用，`timeNote` 也寫著「未找到正式出處（待查證）」。陣營視角的「2b」補充（`GET /alignments/supplements`）只取**有引用**的 war 事件，所以這一筆沒有被用到。

## 來源

| placeholder | 來源 | 等級 | 授權 | 狀態 |
|---|---|---|---|---|
| SRC_CMD6106 | *Documents concerning German-Polish Relations and the Outbreak of Hostilities between Great Britain and Germany on September 3, 1939*，Miscellaneous No. 9 (1939)，Cmd. 6106（HMSO 1939，英國藍皮書） | A：英國外交大臣奉敕提交國會的敕令文書，刊載英國外交部電報與首相國會演說全文（當事方英國自己的文件） | pd_expired（皇家著作權 50 年，1989 年底屆滿） | **新增**；archive.org `in.ernet.dli.2015.166713` 全文核對；書名頁 OCR 被切掉，Cmd. 6106 以掃描 page/n1 目視確認 |

- 家族 `uk-command-papers`（與一戰 Cmd. 671 同家族）。
- 對德國而言這是對手方出處；但「英國對德宣戰」是英國自己的行為，英國文件是己方出處，A 一筆即可（source-rules §5）。
- 也查過 FRUS 1939 vol. I（美國第三方，最多 B），沒有用。

## 引用（02 號請求）

- locator：No. 118, p. 175（Halifax 致 Henderson 電，1939-09-03 05:00）；No. 120, pp. 178–179（首相下議院演說）。
- 引文（逐字對 `build/extracts/cmd6106_no118-120.txt`，`build/make_requests.py` 檢查）：
  - "not later than 11 a.m. , British Summer Time, to-day 3rd September"
  - "a state of war will exist between the two countries as from that hour"
  - "between the United Kingdom and Germany (No. 118, p. 175)"（導言 p. xvi）
  - "No such undertaking was received by the time stipulated, and, consequently, this" / "country is at war with Germany"
- No. 118 的電報日期在這份 OCR 裡被認成「September 8, 1989」，evidenceNote 已註明原書為 1939-09-03，沒有引這段錯字。
- grade A，gradeBasis 寫在請求裡（會寫進 `event_citation_grades`）。
- note（追加理由，必填）：事件建立時沒有附引用，事後補上 Cmd. 6106；事件欄位與參與方不變（會寫進 `event_citations.addition_note`，`added_at` 為寫入時間）。

## 其他 1939-09-01～1941-12-31 沒有引用的 war 事件

2026-11-25 唯讀查詢（war、未撤回、occurred 起日在期間內、`event_citations` 0 筆）：共 25 筆 war 事件，3 筆沒有引用：

| 事件 | 日期 | 參與方 | 處理 |
|---|---|---|---|
| `01a1940e-f4a7-…` 英國對德宣戰 | 1939-09-03 | united-kingdom、deutsches-reich | 本稿 |
| `01a191b4-37d9-…` 日軍佔領關島 | 1941-12-10 | 只有 united-states-of-america | 沒有準備：只有一個參與方，2b 補充（要恰兩交戰方）用不到；而且是佔領而非宣戰 |
| `01a191b4-37e3-…` 日軍攻佔威克島 | 1941-12-23 | 只有 united-states-of-america | 同上 |

## 待拍板（請 Tai 決定；括號內為建議）

1. ✅ **已拍板 (a)（Tai 2026-11-25）。** **怎麼把引用掛到既有事件上。** `EventsEndpoints` 只在 `POST /events` 建立事件時收 `citations`，沒有追加引用的端點；`event_citations` 表本身只禁止 UPDATE／DELETE（觸發器），INSERT 是允許的。選項：(a) 比照 `POST /events/{id}/participants`（AppendParticipant）新增 `POST /events/{id}/citations`：事件存在且未撤回、來源存在、locator 必填、授權在允許清單（沿用 `CitationPolicy.WhyNotQualifiedAlignmentPrimary`）、同一來源＋locator 已存在回 409，可帶 grade／gradeBasis 一併寫 `event_citation_grades`；原有欄位都不動（I5）。(b) 依 I5「修正＝新增新事件後撤回舊的」：建一筆含引用的新事件、撤回舊的，參與方要重建，引用舊事件 id 的地方（例：陣營切片的 basisEventId、衝突紀錄）要跟著改。(c) 直接用 SQL INSERT（繞過 API 檢查，不建議）。（建議：(a)；本稿的 02 號請求就是照 (a) 的格式寫的，端點上線後直接重跑 `send_seed.py --check-api` 即可。）
2. 事件的 `timeNote`「未找到正式出處（待查證）」寫入後不能改（I5）。補上引用後這句會跟引用並存。（建議：照 (a) 補引用即可，畫面上以引用為準；若要改 timeNote 只能走 (b)。）

## 檔案

- `requests/`：01＝新來源，02＝追加引用（`POST /api/v1/events/{id}/citations`）。
- `prior-ids.json`：既有事件 id（2026-11-25 從開發庫唯讀查出）。
- `send_seed.py`：預設 dry-run；`--check-api` 以 GET 確認事件存在、目前引用數、並讀 `/openapi/v1.json` 看端點有沒有；`--send` 只接受 `http://127.0.0.1:5051`，而且端點不存在就拒絕。
- `build/make_requests.py`：產生 requests 並逐字比對引文：`python3 -I build/make_requests.py . build/extracts`。

## 2026-11-25 dry-run

`python3 -I send_seed.py --check-api`：端點「沒有」；01 來源、02 引用各 1 筆，無錯誤；事件目前引用 0 筆（只發 GET，沒有寫入）。
