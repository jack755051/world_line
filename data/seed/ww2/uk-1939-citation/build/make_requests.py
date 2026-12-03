#!/usr/bin/env python3
"""Build data/seed/ww2/uk-1939-citation/requests/*.json：替既有事件「1939-09-03 英國對德宣戰」補引用（研究稿）。

用法：python3 -I build/make_requests.py . build/extracts
每段引文 ≤80 字，且必須逐字（正規化空白、斷行連字號、彎引號後）出現在 build/extracts/ 的原文摘錄裡，否則中止。
02 號請求打 POST /api/v1/events/{id}/citations（追加事件引用，比照 AppendParticipant；Tai 2026-11-25 拍板選項 (a)），
body 含必填的多語 note（追加理由）。API 未部署該端點時 send_seed.py 會拒絕送出。
"""
import json, os, re, sys

OUT, DL = sys.argv[1], sys.argv[2]
REQ = os.path.join(OUT, 'requests')
os.makedirs(REQ, exist_ok=True)
for f in os.listdir(REQ):
    if f.endswith('.json'):
        os.remove(os.path.join(REQ, f))


def norm(s):
    s = s.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    s = re.sub(r'-\s*\n\s*', '', s)
    return re.sub(r'\s+', ' ', s)


TEXT = {'cmd6106': norm(open(os.path.join(DL, 'cmd6106_no118-120.txt'), encoding='utf-8').read())}


def q(key, quote):
    assert len(quote) <= 80, (len(quote), quote)
    assert norm(quote) in TEXT[key], f'quote not found in {key}: {quote}'
    return quote


def emit(name, obj):
    json.dump(obj, open(os.path.join(REQ, name), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    return name


files = [
    emit('01-source-src_cmd6106.json', {
        "_placeholder": "SRC_CMD6106", "_post": "/api/v1/sources",
        "body": {
            "sourceKind": "official_record",
            "title": "Documents concerning German-Polish Relations and the Outbreak of Hostilities between Great Britain and Germany on September 3, 1939（Miscellaneous No. 9 (1939), Cmd. 6106）",
            "publisher": "His Majesty's Stationery Office, London（Presented by the Secretary of State for Foreign Affairs to Parliament by Command of His Majesty）",
            "publishedText": "1939",
            "licenseCode": "pd_expired",
            "licenseEvidenceUrl": "https://archive.org/details/in.ernet.dli.2015.166713",
            "url": "https://archive.org/details/in.ernet.dli.2015.166713",
            "catalogId": "Cmd. 6106（Miscellaneous No. 9, 1939）",
            "grade": "A",
            "gradeBasis": "英國外交大臣奉敕提交國會的敕令文書（英國藍皮書），刊載英國外交部自己的電報、照會與首相國會演說全文（當事機關的原始文件）。",
            "family": "uk-command-papers",
            "note": "1939 年皇家著作權出版品，保護期出版後 50 年，1989 年底屆滿。2026-11-25 在 archive.org 全文（Digital Library of India 掃描本）核對：書名頁「Miscellaneous No. 9 (1939)」「Cmd. 6106」（OCR 切掉，以掃描 page/n1 目視確認）；No. 118（p. 175）Halifax 致 Henderson 電，1939-09-03 05:00；No. 120（pp. 178–179）首相 1939-09-03 下議院演說。與一戰 Cmd. 671 同屬英國敕令文書家族。"
        }}),
    emit('02-citation-ev_uk_de_war_1939.json', {
        "_placeholder": "CITE_UK_DE_WAR_1939", "_post": "/api/v1/events/{{EV_UK_DE_WAR_1939}}/citations",
        "_endpointStatus": "POST /api/v1/events/{id}/citations（AppendEventCitation，Tai 2026-11-25 拍板 (a)）",
        "body": {
            "sourceId": "{{SRC_CMD6106}}",
            "locator": "No. 118, p. 175（Halifax 致 Henderson 電，1939-09-03 05:00）；No. 120, pp. 178–179（首相下議院演說，1939-09-03）",
            "evidenceNote": (
                f"英國最後通牒：除非「{q('cmd6106', 'not later than 11 a.m. , British Summer Time, to-day 3rd September')}」收到德國保證，"
                f"「{q('cmd6106', 'a state of war will exist between the two countries as from that hour')}」（No. 118；電報日期 1939-09-03 05:00，"
                f"本頁 OCR 把 3、1939 誤認成 8、1989，導言 p. xvi 另述「{q('cmd6106', 'between the United Kingdom and Germany (No. 118, p. 175)')}」）。"
                f"首相同日在下議院：「{q('cmd6106', 'No such undertaking was received by the time stipulated, and, consequently, this')}」"
                f"「{q('cmd6106', 'country is at war with Germany')}」（No. 120）。證明 1939-09-03 上午 11 時起英德進入戰爭狀態；英國己方文件。"),
            "grade": "A",
            "gradeBasis": "英國政府提交國會的敕令文書（Cmd. 6106），刊載英國外交部電報與首相國會演說本文——當事方英國自己的原始文件。逐字核對 archive.org 全文，2026-11-25。",
            "note": {
                "zh-Hant": "此事件建立時沒有附引用（timeNote 記「未找到正式出處（待查證）」），事後補上英國己方原始文件 Cmd. 6106 為出處；事件欄位與參與方不變（Tai 2026-11-25 拍板 (a)）。",
                "en": "Appended because the event was created without a citation (its timeNote says no formal source had been found); adds the UK's own primary document Cmd. 6106 as the source. Event fields and participants are unchanged (approved by Tai, 2026-11-25, option (a))."
            }
        }}),
]
print(len(files), 'files written; all quotes verified')
