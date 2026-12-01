戰役：{BATTLE}。任務：找能補下面缺口的**公開全文**來源，列出候選網址。下載與確認由另一支程式做，你不必抓網頁。

缺口類型：R3 部隊某日在某城鎮的位置；R4 前線經過的具名城鎮；R5/R6 交戰起訖與據點易手日；R7 指揮官就任日。

等級：{GRADE_RULE}

本次搜尋重點：{FOCUS}

做法（省成本，請照做）：
1. 第一輪就**同時**送出最多 {SEARCHES} 個 WebSearch（一次回覆裡放多個工具呼叫），不要一個一個搜。關鍵字用部隊番號、指揮官、地名、日期，英、法、德文都可以。
2. 看完結果最多再補一輪（最多 3 個搜尋），然後直接輸出 JSON。
3. 只列搜尋結果裡實際出現、看起來能直接拿到文字的網址：PDF 直連、HTML 全文頁、archive.org 書籍掃描（/details/ 頁或 _djvu.txt）。不要編造或猜網址。

不列：Wikipedia、Wikidata、百度、Wayback（web.archive.org）快照、需要登入或付費的、bannedHosts、haveSources 與 alreadyCandidates 已有的、doNotList 裡的。

上下文：
{CONTEXT}

輸出（只輸出這個 JSON，不加說明）：
{"sources":[{"sourceKey":"短代號-小寫","title":"","authors":[""],"publisher":"","year":0,"urls":[""],"lang":"en|fr|de|nl","grade":"{GRADES}","gradeBasis":"一句話：依實際那份文件評等的理由","version":"scan|transcription|edition|web（實際讀到的版本：原件掃描影像／第三方轉錄或 OCR 文字／排印本／網頁本身就是原件）","family":"家族代號","familyBasis":"為何獨立／屬於哪個既有家族","side":"axis|allied|third","covers":["R3"],"coversNote":"預期能補哪些缺口","searchedOn":"{TODAY}"}],
 "rejected":[{"what":"","url":"","why":"登入/付費/禁用/等級不符/非獨立…"}]}
