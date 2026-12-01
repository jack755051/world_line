#!/usr/bin/env python3
"""產生 data/seed/civil-war-china-1927-1937/requests/*.json（國共內戰 1927–1937 研究稿），並逐字核對每段引文。

用法（在本資料夾）：python3 -I build/make_requests.py .
原文從共用快取讀（tools/source_fetch.py，~/wl-source-cache/store/，附 SHA-256；source-rules §2a），不連網；
快取沒有就中止，先用 source_fetch.py get <網址> 抓。build/extracts/ 只是給人看的摘錄，不再拿來核對。
逐字核對用共用的 tools/battles/verify_quotes.check_quote（§2b：NFC、統一引號破折號、斷行連字號接回、≤80 字、不可跨頁）。
evidenceNote 裡每一段「」都要通過，不只第一段。
HOLD 裡的請求寫到 requests/held/（send_seed.py 不讀），等 Tai 決定 README「待拍板」後再移出。
"""
import json, os, re, sys

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../..'))
sys.path[:0] = [os.path.join(REPO, 'tools'), os.path.join(REPO, 'tools', 'battles')]
import source_fetch as F  # noqa: E402
import verify_quotes as V  # noqa: E402

OUT = sys.argv[1]
REQ = os.path.join(OUT, 'requests')
HELD = os.path.join(REQ, 'held')
for d in (REQ, HELD):
    os.makedirs(d, exist_ok=True)
    for f in os.listdir(d):
        if f.endswith('.json'):
            os.remove(os.path.join(d, f))

FRUS = 'https://raw.githubusercontent.com/HistoryAtState/frus/master/volumes/%s.xml'
IA = 'https://archive.org/download/%s/%s_djvu.txt'
# 掃描的 OCR 文字層照 PDF 文字層處理（斷行連字號接回）——README 待拍板 10，Tai 未決定前沿用。
# archive.org 的 OCR 文字沒有換頁符，跨頁檢查只對 FRUS（<pb/>）有效。
SRC = {  # 鍵：(網址, FRUS 文件 id 或 None, 是否 OCR)
    **{f'f{v[6:8]}_{d}': (FRUS % v, f'd{d}', False) for v, ds in {
        'frus1927v02': (7, 327), 'frus1928v02': (85,), 'frus1930v02': (17, 154), 'frus1933v03': (74,),
        'frus1934v03': (243, 253), 'frus1935v03': (700,), 'frus1936v04': (63, 405, 435, 452),
        'frus1937v03': (586, 609)}.items() for d in ds},
    'lytton': (IA % ('service-gdc-gdcwdl-wd-l_-11-60-1-wdl_11601-wdl_11601', 'service-gdc-gdcwdl-wd-l_-11-60-1-wdl_11601-wdl_11601'), None, True),
    'loc': (IA % ('chinacountrystud00word', 'chinacountrystud00word'), None, True),
    'cyb35': ('https://archive.org/download/china-year-book-1935/The China Year Book 1935_djvu.txt', None, True),
    'chyb37': (IA % ('chinese-year-book-1937', 'chinese-year-book-1937'), None, True),
}


def load(url, doc):
    r = F.get(url, network=False)
    if r['status'] != 'cached':
        sys.exit(f'共用快取沒有原文：{url}——先跑 python3 -I tools/source_fetch.py get <網址>')
    t = open(r['path'], encoding='utf-8', errors='replace').read()
    if doc:   # FRUS TEI：只取該文件；<pb/> 換成換頁符供跨頁檢查；行內標籤直接拿掉，其餘標籤換空白
        m = re.search(r'<div[^>]*xml:id="%s"[^>]*>' % doc, t)
        n = re.search(r'<div[^>]*type="document"', t[m.end():])
        t = t[m.start(): m.end() + (n.start() if n else len(t))]
        t = re.sub(r'<pb\b[^>]*/>', '\f', t)
        t = re.sub(r'(?i)</?(?:hi|persName|placeName|orgName|gloss|date|ref|term|rs)(?:\s[^>]*)?>', '', t)
        t = re.sub(V.INLINE_TAG, '', t)
        t = re.sub(r'<[^>]+>', ' ', t)
    return t


TEXT = {k: (load(u, d), ocr) for k, (u, d, ocr) in SRC.items()}


def q(key, quote):
    t, ocr = TEXT[key]
    st, why = V.check_quote(quote, [t], ocr)
    if st != 'verbatim':
        sys.exit(f'引文未通過 §2b（{key}）：{why}：{quote}')
    return quote


files, held = [], []
HOLD = set()   # 待拍板 1 已決定另立政權（Tai 2026-12-01「依照建議」），政權與成立事件放行


def emit(prefix, n, ph, post, body, meta=None):
    name = f'{prefix}-{n}-{ph.lower()}' if prefix.startswith('01') else f'{prefix}-{n:02d}-{ph.lower()}' if prefix.startswith('03') else f'{prefix}-{n}-{body.get("slug", ph.lower())}'
    req = {'_placeholder': ph, '_post': post}
    if meta: req['_meta'] = meta
    req['body'] = body
    target = HELD if name in HOLD else REQ
    json.dump(req, open(os.path.join(target, name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    (held if target == HELD else files).append(name)


# ───────────── 來源 ─────────────
FRUS_URL = 'https://history.state.gov/historicaldocuments/{v}'
FRUS_RAW = 'https://raw.githubusercontent.com/HistoryAtState/frus/master/volumes/{v}.xml'
FRUS_BASIS = ('美國國務院當時的外交電報與報告（第三方當時的官方紀錄），由國務院史料室編印；'
              '記美方在華使領館的觀察與轉述，不是國共任何一方自己的文件，評 B。對國共雙方都是第三方。')
FRUS_NEW = [
    ('SRC_FRUS_1927V2', 'frus1927v02', 'Papers Relating to the Foreign Relations of the United States, 1927, Volume II', '1942'),
    ('SRC_FRUS_1928V2', 'frus1928v02', 'Papers Relating to the Foreign Relations of the United States, 1928, Volume II', '1943'),
    ('SRC_FRUS_1930V2', 'frus1930v02', 'Papers Relating to the Foreign Relations of the United States, 1930, Volume II', '1945'),
    ('SRC_FRUS_1933V3', 'frus1933v03', 'Foreign Relations of the United States, Diplomatic Papers, 1933, The Far East, Volume III', '1949'),
    ('SRC_FRUS_1934V3', 'frus1934v03', 'Foreign Relations of the United States, Diplomatic Papers, 1934, The Far East, Volume III', '1950'),
    ('SRC_FRUS_1935V3', 'frus1935v03', 'Foreign Relations of the United States, Diplomatic Papers, 1935, The Far East, Volume III', '1953'),
    ('SRC_FRUS_1936V4', 'frus1936v04', 'Foreign Relations of the United States, Diplomatic Papers, 1936, The Far East, Volume IV', '1954'),
]
n = 0
for ph, v, title, year in FRUS_NEW:
    n += 1
    emit('01-source', n, ph, '/api/v1/sources', {
        'sourceKind': 'official_record', 'title': title,
        'publisher': 'United States Government Printing Office, Washington（Department of State）',
        'publishedText': year, 'licenseCode': 'us_federal_pd',
        'licenseEvidenceUrl': 'https://history.state.gov/about/faq', 'url': FRUS_URL.format(v=v), 'archiveUrl': FRUS_RAW.format(v=v),
        'catalogId': v, 'grade': 'B', 'gradeBasis': FRUS_BASIS, 'family': 'us-frus',
        'note': '美國聯邦政府著作（17 U.S.C. §105），無著作權。2026-11-26 從 Office of the Historian TEI 原檔抽出逐件全文，摘錄在 build/extracts/。'})
SRC = {
    'SRC_LYTTON_1932': {
        'sourceKind': 'official_record',
        'title': 'Appeal by the Chinese Government: Report of the Commission of Enquiry（Lytton Report；Official No. C. 663. M. 320. 1932. VII）',
        'publisher': 'League of Nations, Geneva', 'publishedText': '1932-10-01', 'licenseCode': 'pd_expired',
        'licenseEvidenceUrl': 'https://archive.org/details/service-gdc-gdcwdl-wd-l_-11-60-1-wdl_11601-wdl_11601',
        'url': 'https://archive.org/details/service-gdc-gdcwdl-wd-l_-11-60-1-wdl_11601-wdl_11601',
        'catalogId': 'C. 663. M. 320. 1932. VII', 'grade': 'B', 'family': 'lon-lytton-1932',
        'gradeBasis': '國際聯盟調查團（李頓調查團）向國聯行政院提出的正式報告，第三方國際機構的當時官方紀錄，評 B。'
                      '共產主義一節部分依據國民政府提供的資料（文中「The Nanking Government considered…」），涉及中共方的事實仍算第三方，但引用時在註記寫明。',
        'note': '國際聯盟官方出版品，比照開發庫既有 League of Nations Treaty Series 各卷記 pd_expired。掃描為美國國會圖書館／World Digital Library 藏本，'
                'archive.org OCR 全文；引文取 Chapter I（原書 pp. 21–23）。OCR 有錯字（例如句首 ‘The），引文避開這些位置。'},
    'SRC_LOC_CHINA_1988': {
        'sourceKind': 'official_history',
        'title': 'China: A Country Study（4th ed., DA Pam 550-60；Robert L. Worden, Andrea Matles Savada, Ronald E. Dolan eds.）',
        'publisher': 'Federal Research Division, Library of Congress（Headquarters, Department of the Army）', 'publishedText': '1988',
        'licenseCode': 'us_federal_pd',
        'licenseEvidenceUrl': 'https://tile.loc.gov/storage-services/master/frd/frdcstdy/ch/chinacountrystud00word/chinacountrystud00word.pdf',
        'url': 'https://tile.loc.gov/storage-services/master/frd/frdcstdy/ch/chinacountrystud00word/chinacountrystud00word.pdf',
        'catalogId': 'LCCN 87-600493', 'grade': 'B', 'family': 'us-loc-frd',
        'gradeBasis': '美國國會圖書館聯邦研究處具名編者的研究著作（政府研究機構的二手研究），評 B；與 FRUS 不同機構、不同底稿，算另一個家族。對國共雙方都是第三方。',
        'note': '國會圖書館聯邦研究處人員以職務完成的聯邦政府著作（17 U.S.C. §105）。版權頁印有「Copyright ©1988 United States Government as represented by the Secretary of the Army」，'
                '授權判定列 README 待拍板 6。精度只到月或年（例如「late 1931」「October 1934」）。'},
    'SRC_CYB_1935': {
        'sourceKind': 'encyclopedia',
        'title': 'The China Year Book 1935, Chapter V — The Kuomintang',
        'publisher': 'The North-China Daily News & Herald, Shanghai（H. G. W. Woodhead ed.）', 'publishedText': '1935',
        'licenseCode': 'pd_expired', 'licenseEvidenceUrl': 'https://archive.org/details/china-year-book-1935',
        'url': 'https://archive.org/details/china-year-book-1935', 'catalogId': 'China Year Book 1935, pp. 89–90',
        'grade': 'B', 'family': 'china-year-book-woodhead',
        'gradeBasis': '具名編者（Woodhead）主編的年鑑；「The Kuomintang」章用語（Communist-bandits、bogus Communist government）顯示依國民政府、國民黨方面資料撰寫，'
                      '對國民政府自己的行動算己方出處，對中共方的事實算對手方出處。等級列 README 待拍板 5。',
        'note': '1935 年在中國出版的團體著作；授權理由見 README 待拍板 6（原出版地保護期 50 年，1985 年屆滿，未因 URAA 回復）。archive.org 標公有領域標章。'},
    'SRC_CHYB_1937': {
        'sourceKind': 'encyclopedia',
        'title': 'The Chinese Year Book 1937 Issue（Third Year of Publication），History 章',
        'publisher': 'The Council of International Affairs, Nanking（Prepared from Official Sources）；The Commercial Press, Shanghai', 'publishedText': '1937',
        'licenseCode': 'pd_expired', 'licenseEvidenceUrl': 'https://archive.org/details/chinese-year-book-1937',
        'url': 'https://archive.org/details/chinese-year-book-1937', 'catalogId': 'Chinese Year Book 1937, pp. 128–130',
        'grade': 'B', 'family': 'cn-council-intl-affairs',
        'gradeBasis': '南京國際事務研究會「依官方資料」編的年鑑，國民政府方面的半官方編纂物：對國民政府自己的行動與決議是己方出處，對中共方的事實是對手方出處。'
                      '不是政府公報本身，先評 B（README 待拍板 5）。',
        'note': '1937 年在中國出版的團體著作；授權理由見 README 待拍板 6。'},
}
for ph, body in SRC.items():
    n += 1
    emit('01-source', n, ph, '/api/v1/sources', body)

# ───────────── 政權（待拍板 1 (a)：另立，只在控制軸出現；Tai 2026-12-01「依照建議」） ─────────────
emit('02-regime', 1, 'REGIME_CSR', '/api/v1/regimes', {
    'slug': 'chinese-soviet-republic',
    'names': [{'nameKind': 'self', 'originalText': '中華蘇維埃共和國', 'originalLang': 'zh',
               'display': {'zh-Hant': '中華蘇維埃共和國', 'en': 'Chinese Soviet Republic'}, 'isPrimary': True}],
}, {'decision': 'README 待拍板 1 (a)、2、3（Tai 2026-12-01「依照建議」）：另立政權，名稱只用主名；起 1931 年、迄 1937 年 9 月記在事件與 README，均待查證'})

# ───────────── 事件 ─────────────
B_FRUS = '美國駐華使領館當時的電報或報告（第三方當時官方紀錄），B。'
B_LYT = '國聯調查團正式報告（第三方國際機構官方紀錄），B。'
B_LOC = '美國國會圖書館聯邦研究處的研究著作（第三方二手研究），B。'
B_CYB = '具名編者年鑑，該章依國民政府方面資料（待拍板 5），B。'
B_CHYB = '國民政府方面半官方年鑑（待拍板 5），B。'
ROC = '{{REGIME_ROC_NATIONALIST}}'
CSR = '{{REGIME_CSR}}'   # 待拍板 1 (a)：只補到 EV_CW、EV_CSR_FOUND、EV_ENC_5、EV_LONG_MARCH、EV_UF_1937


def cite(src, loc, key, quote, note, grade, basis):
    for extra in re.findall('「([^」]+)」', note):
        if re.search('[A-Za-z]', extra): q(key, extra)   # 註記裡的英文引文也要核對；中文「」是我的註記，不是引文
    return {'sourceId': '{{%s}}' % src, 'locator': loc, 'evidenceNote': f'「{q(key, quote)}」{note}', 'grade': grade, 'gradeBasis': basis}


def ev(i, ph, kind, start, end, prec, zh, en, cites, parent='EV_CW', parts=(ROC,), time_note=None, meta=None):
    body = {'eventKind': kind, 'occurred': {'start': start, 'end': end}, 'datePrecision': prec,
            'summary': {'zh-Hant': zh, 'en': en},
            'participants': [{'regimeId': r, 'role': 'belligerent' if kind in ('civil_war', 'battle', 'campaign', 'operation') else 'other'} for r in parts],
            'citations': cites}
    if parent: body['parentEventId'] = '{{%s}}' % parent
    if time_note: body['timeNote'] = time_note
    emit('03-event', i, ph, '/api/v1/events', body, meta)


ev(1, 'EV_CW', 'civil_war', '1927-04-01', '1937-10-01', 'month',
   '國共內戰（1927–1937）：國民黨清黨、第一次國共合作破裂起，至 1937 年 9 月中共宣言取消蘇維埃政府、紅軍改編為國民革命軍止',
   'Chinese Civil War, 1927–1937: from the Kuomintang purge of the Communists to the Communist manifesto of September 1937 abolishing the Soviet governments',
   [cite('SRC_LYTTON_1932', 'Chapter I, p. 21', 'lytton', 'the Nanking Government ordered the immediate purification of the Army',
         '——南京國民政府（1927-04-10 起）下令清除軍隊與文官中的共產黨人；起月依據之一。', 'B', B_LYT),
    cite('SRC_FRUS_1927V2', 'Doc. 7, p. 7', 'f27_7', 'On April 15th a move against the communists occurred at Canton',
         '——美國公使館 1927-05-10 政治報告；起月依據之二。', 'B', B_FRUS),
    cite('SRC_FRUS_1937V3', 'Doc. 609, pp. 548–549', 'f37_609', 'abolished all existing Soviet governments',
         '——漢口總領事 1937-09-24 電報轉述漢口報紙刊出的中共中央宣言；迄月依據（只有這一家族到月，待查證）。', 'B', B_FRUS),
    cite('SRC_LOC_CHINA_1988', 'p. 37', 'loc', 'the formal announcement of the second Guomindang-CCP united front',
         '——1937 年 7 月 7 日以後正式宣布第二次國共合作；只到年。', 'B', B_LOC)],
   parent=None, parts=(ROC, CSR),
   time_note={'zh-Hant': '起月 1927-04 有兩個獨立家族（李頓報告書、FRUS）；常見的 4 月 12 日（上海）沒有找到合格出處。迄月 1937-09 只有 FRUS（待查證），LoC 只到年。',
              'en': 'Start month (April 1927) from two independent families; the commonly cited 12 April (Shanghai) not yet sourced. End month (September 1937) from FRUS only (pending).'})

ev(2, 'EV_PURGE_1927', 'political', '1927-04-01', '1927-05-01', 'month',
   '國民黨在上海、廣州等地清黨，搜捕共產黨人', 'The Kuomintang purges the Communists in Shanghai, Canton and elsewhere',
   [cite('SRC_FRUS_1927V2', 'Doc. 7, p. 7', 'f27_7', 'On April 15th a move against the communists occurred at Canton', '——廣州 4 月 15 日。', 'B', B_FRUS),
    cite('SRC_FRUS_1927V2', 'Doc. 327, p. 291', 'f27_327', 'the raids on Communist headquarters in Shanghai and Canton',
         '——漢口總領事 1927-04-17 電報：上海、廣州已搜查共產黨總部。', 'B', B_FRUS),
    cite('SRC_LYTTON_1932', 'Chapter I, p. 21', 'lytton', 'the Nanking Government ordered the immediate purification of the Army', '', 'B', B_LYT)])

ev(3, 'EV_WUHAN_SPLIT_1927', 'political', '1927-07-15', '1927-07-16', 'day',
   '武漢國民黨中央執行委員會議決將共產黨人逐出國民黨、蘇聯顧問離華', 'The Kuomintang Central Executive at Wuhan resolves to exclude the Communists and dismiss the Soviet advisers',
   [cite('SRC_LYTTON_1932', 'Chapter I, p. 21', 'lytton', 'adopted a resolution excluding Communists from the Kuomintang',
         '——同段「On July 15th, the majority of the Central Executive of the Kuomintang at Wu-Han」。只有一個家族，待查證。', 'B', B_LYT)])

ev(4, 'EV_NANCHANG_1927', 'battle', '1927-07-30', '1927-08-02', 'day',
   '南昌起事：駐南昌部隊在共產黨人策動下反叛國民政府（日期說法衝突：7 月 30 日／8 月 1 日）',
   'Nanchang rising: units at Nanchang revolt against the National Government under Communist direction (date conflict: 30 July / 1 August)',
   [cite('SRC_LYTTON_1932', 'Chapter I, p. 21', 'lytton', 'On July 30th, 1927, the garrison at Nanchang', '——李頓報告書記 7 月 30 日。', 'B', B_LYT),
    cite('SRC_LOC_CHINA_1988', 'p. 545（PLA 章）', 'loc', 'traces its origins to the August 1 , 1927, Nanchang Uprising',
         '——LoC 記 8 月 1 日（OCR 照錄，逗號前空格為原文排版）。兩說並列，不選一個（README 待拍板 7）。', 'B', B_LOC)],
   time_note={'zh-Hant': '說法衝突：李頓報告書 1927-07-30、LoC 1927-08-01，兩個都留；期間取兩說的範圍。',
              'en': 'Conflicting dates kept: 30 July (Lytton Report) and 1 August 1927 (LoC); the range spans both.'})

ev(5, 'EV_CANTON_1927', 'battle', '1927-12-11', '1927-12-12', 'day',
   '廣州起事：共產黨人在廣州起事，控制市區約兩天', 'Canton rising: Communists seize control of Canton for about two days',
   [cite('SRC_FRUS_1928V2', 'Doc. 85, p. 125', 'f28_85', 'the Communist outbreak in Canton on December 11th', '', 'B', B_FRUS),
    cite('SRC_LYTTON_1932', 'Chapter I, p. 21', 'lytton', 'On December 11th, a Communist rising at Canton delivered control of the city',
         '——同句「for two days into their hands」。', 'B', B_LYT)])

ev(6, 'EV_CHANGSHA_1930', 'battle', '1930-07-28', '1930-07-29', 'day',
   '彭德懷率紅軍攻佔長沙', 'Communist forces under Peng Dehuai take Changsha',
   [cite('SRC_FRUS_1930V2', 'Doc. 17, p. 26', 'f30_17', 'On July 28th, a band of some ten thousand communists, under Peng Teh-hwai,',
         '——同句「took the city of Changsha」。', 'B', B_FRUS),
    cite('SRC_FRUS_1930V2', 'Doc. 154, p. 151', 'f30_154', 'About 10,000 Communists under Peng Teh-hwai who took city on July 28',
         '——漢口領事 1930-07-29 電報。與 Doc. 17 同屬 FRUS 一個家族，待查證。', 'B', B_FRUS)])

ev(7, 'EV_ENC_1_3', 'campaign', '1930-11-01', '1931-10-01', 'month',
   '國民政府對江西等地紅軍的第一至第三次圍剿（第一次失敗、第二次受挫、第三次在 1931 年 7 月中攻下主要據點，九一八後中止）',
   'National Government campaigns against the Red armies in Kiangsi (first to third), suspended after September 1931',
   [cite('SRC_LYTTON_1932', 'Chapter I, p. 21（November 1930）', 'lytton', 'Only in November 1930', '——同段「able to take up the suppression of Communism in earnest」。', 'B', B_LYT),
    cite('SRC_LYTTON_1932', 'Chapter I, p. 21（July 1931）', 'lytton', 'By the middle of July 1931, the most important Communist strongholds',
         '——第三次圍剿；其後因石友三叛變、九一八事變撤兵（p. 22）。只有一個家族，待查證。', 'B', B_LYT)])

ev(8, 'EV_CSR_FOUND', 'political', '1931-01-01', '1932-01-01', 'year',
   '中華蘇維埃共和國在江西瑞金成立，毛澤東任主席（常見日期 1931-11-07 尚無合格出處）',
   'The Chinese Soviet Republic is proclaimed at Ruijin, Jiangxi, with Mao Zedong as chairman',
   [cite('SRC_LOC_CHINA_1988', 'p. 36', 'loc', 'In late 1931 he was able to proclaim the establishment of the Chinese Soviet',
         '——只到「1931 年底」。', 'B', B_LOC)],
   parts=(CSR,))

ev(9, 'EV_ENC_5', 'campaign', '1933-08-01', '1934-12-01', 'month',
   '國民政府第五次圍剿：以公路、碉堡與經濟封鎖包圍中央蘇區，1934 年 11 月 10 日攻佔瑞金，佔領江西蘇區',
   'Fifth encirclement campaign: blockhouses, roads and blockade; Ruijin taken 10 November 1934 and the Kiangsi soviet area occupied',
   [cite('SRC_CYB_1935', 'Chapter V, p. 89', 'cyb35', 'fifth anti-Communist campaign started in August, 1933',
         '——起月只有這一個出處（國民政府方面己方出處；待查證）。', 'B', B_CYB),
    cite('SRC_CYB_1935', 'Chapter V, p. 89（summary）', 'cyb35', 'culminating in the capture of Juichin on November 10',
         '——迄：1934-11-10 攻佔瑞金。', 'B', B_CYB),
    cite('SRC_FRUS_1934V3', 'Doc. 253, p. 345', 'f34_253', 'his occupation during the autumn of the Chinese soviet area in Kiangsi Province',
         '——美國代辦 1935-01-09 年度報告：1934 年秋國軍佔領江西蘇區；迄的第三方依據（只到季）。', 'B', B_FRUS)],
   parts=(ROC, CSR),
   time_note={'zh-Hant': '起月 1933-08 只有《China Year Book 1935》（待查證；常見說法 9 月）；迄 1934-11 有 FRUS 與該年鑑兩個家族。',
              'en': 'Start (August 1933) from one source only (pending); end (November 1934) from two families.'})

ev(10, 'EV_LONG_MARCH', 'operation', '1934-10-01', '1935-11-01', 'month',
   '長征：中央紅軍突破封鎖撤出江西，經西南各省，1935 年 10 月抵陝北',
   'The Long March: the Central Red Army breaks out of Kiangsi and reaches northern Shensi in October 1935',
   [cite('SRC_FRUS_1934V3', 'Doc. 243, p. 334', 'f34_243', 'began on October 21st an attack against Kwangtung and Kwangsi forces',
         '——美國代辦 1934-12-07 電報：10 月 21 日向贛南粵桂軍進攻突圍（第三方記的日；常見的 10 月 10 日／16 日出發尚無合格出處）。', 'B', B_FRUS),
    cite('SRC_FRUS_1935V3', 'Doc. 700, p. 695', 'f35_700', 'moved into Kansu in September en route to northern Shensi', '——1935 年 9 月入甘肅。', 'B', B_FRUS),
    cite('SRC_LOC_CHINA_1988', 'p. 36', 'loc', 'Long March of his Red Army and its supporters, which began in October 1934', '', 'B', B_LOC),
    cite('SRC_LOC_CHINA_1988', 'p. 36（arrival）', 'loc', 'areas) arrived in October 1935', '——同段「some 8,000 survivors of the original group from Jiangxi」。迄月只有 LoC，待查證。', 'B', B_LOC)],
   parts=(ROC, CSR),
   time_note={'zh-Hant': '起月 1934-10 有 FRUS、LoC 兩個家族；迄月 1935-10 只有 LoC（待查證）。',
              'en': 'Start month from two families; end month (October 1935) from LoC only (pending).'})

ev(11, 'EV_XIAN_1936', 'political', '1936-12-12', '1936-12-26', 'day',
   '西安事變：張學良、楊虎城在西安扣留蔣中正，要求停止內戰；12 月 25 日釋放',
   'Xi\'an Incident: Zhang Xueliang and Yang Hucheng detain Chiang Kai-shek at Xi\'an demanding an end to the civil war; released 25 December',
   [cite('SRC_FRUS_1936V4', 'Doc. 435, p. 440', 'f36_435', 'allegedly issued by Chang Hsueh-liang on December 12 at Sian', '——張學良 12 月 12 日通電。', 'B', B_FRUS),
    cite('SRC_FRUS_1936V4', 'Doc. 452, p. 449', 'f36_452', 'The Generalissimo in company with Madame Chiang and Donald',
         '——南京大使 1936-12-26 電報：蔣當日抵南京。', 'B', B_FRUS),
    cite('SRC_CHYB_1937', 'History, p. 128', 'chyb37', 'Early in the morning of December 12', '——國民政府方面年鑑（己方出處）。', 'B', B_CHYB),
    cite('SRC_CHYB_1937', 'History, p. 129', 'chyb37', 'released General Chiang on Christmas Day', '——12 月 25 日釋放。', 'B', B_CHYB)])

ev(12, 'EV_KMT_RES_1937', 'political', '1937-02-21', '1937-02-22', 'day',
   '國民黨五屆三中全會通過「根絕赤禍案」，提出收編紅軍、取消「中華蘇維埃共和國」等四項條件',
   'The Third Plenary Session of the Fifth KMT Central Executive Committee adopts the resolution on eradicating Communism, setting four conditions',
   [cite('SRC_CHYB_1937', 'History, p. 130', 'chyb37', 'Resolution for the Eradication of Communism—was reached on February 21',
         '——國民黨自己的決議，國民政府方面己方出處；只有一個家族，待查證。', 'B', B_CHYB)])

ev(13, 'EV_UF_1937', 'political', '1937-09-01', '1937-10-01', 'month',
   '中共中央宣言：取消一切蘇維埃政府、紅軍改編為國民革命軍（第八路軍），第二次國共合作',
   'Communist manifesto: all Soviet governments abolished and the Red Army reorganized as the Eighth Route Army of the National Revolutionary Army',
   [cite('SRC_FRUS_1937V3', 'Doc. 609, pp. 548–549', 'f37_609', 'Hankow vernacular press has published manifesto', '——漢口總領事 1937-09-24 電報。', 'B', B_FRUS),
    cite('SRC_FRUS_1937V3', 'Doc. 609, p. 549', 'f37_609', 'abolished all existing Soviet governments', '', 'B', B_FRUS),
    cite('SRC_FRUS_1937V3', 'Doc. 586, p. 522', 'f37_586', 'reorganized into Government forces as the Eighth Route Army',
         '——南京大使 1937-09-13 電報：官方證實朱德、彭德懷任第八路軍正副總指揮。同屬 FRUS 一個家族，月份待查證。', 'B', B_FRUS)],
   parts=(ROC, CSR),
   time_note={'zh-Hant': '常見日期：宣言 9 月 22 日由中央社發表、蔣中正 9 月 23 日談話；紅軍改編 8 月下旬。目前只有 FRUS 9 月 13、24 日電報，記月、待查證。',
              'en': 'Commonly 22 September (manifesto) / 23 September (Chiang statement); only FRUS telegrams of 13 and 24 September so far — month precision, pending.'})

# 不送、只記在 README 的佐證（政權存在）：
q('f33_74', 'chairman of the Provisional Soviet Government of China')
q('lytton', 'It possesses its own law, army and government, and its own territorial')  # p. 23
q('lytton', 'two provincial Communist governments only have been organised')  # p. 22
q('f35_700', 'Head of the Chinese Soviet regime.')  # 編者註
q('f36_63', "the arrival there of the forces of Hsü Hai-tung, P'eng Teh-huai and Mao Tse-tung")
q('chyb37', 'the so-called')

print(f'requests: {len(files)}；held: {len(held)}')
for f in files: print('  ', f)
for f in held: print('  HOLD', f)
