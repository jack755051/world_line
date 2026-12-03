#!/usr/bin/env python3
"""產生 data/seed/civil-war-china-1927-1937/requests/*.json（國共內戰 1927–1937），並逐字核對每段引文。

用法（在本資料夾）：python3 -I build/make_requests.py .
正本（E4，Tai 2026-12-01）：events.json（事件）、regimes.json（政權與佐證引文）、source-map.json（來源代碼 → placeholder、原文網址）。
來源的 API body 仍寫在本檔（登記簿合併後改由登記簿產生）。
原文從共用快取讀、用共用 §2b 核對（tools/events/texts.py），不連網；evidenceNote 裡的英文「」引文也逐一核對。
HOLD 裡的請求寫到 requests/held/（send_seed.py 不讀）。
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
sys.path.insert(0, os.path.join(REPO, 'tools'))
from events import texts as T  # noqa: E402

OUT = sys.argv[1]
REQ = os.path.join(OUT, 'requests')
HELD = os.path.join(REQ, 'held')
for d in (REQ, HELD):
    os.makedirs(d, exist_ok=True)
    for f in os.listdir(d):
        if f.endswith('.json'):
            os.remove(os.path.join(d, f))

SMAP = T.source_map(OUT)
EVENTS = json.load(open(os.path.join(OUT, 'events.json'), encoding='utf-8'))
REGIMES = json.load(open(os.path.join(OUT, 'regimes.json'), encoding='utf-8'))


def q(source_key, doc, quote):
    st, why = T.check(quote, T.url_for(SMAP[source_key], doc), doc)
    if st != 'verbatim':
        sys.exit(f'引文未通過 §2b（{source_key} {doc or ""}）：{why}：{quote}')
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

# ───────────── 政權（regimes.json） ─────────────
for i, r in enumerate(REGIMES, 1):
    for ev_ in r.get('evidence', []):   # 不送、只記在 README 的佐證，也要過核對
        q(ev_['sourceKey'], ev_.get('docId'), ev_['quote'])
    emit('02-regime', i, r['key'], '/api/v1/regimes', {'slug': r['slug'], 'names': r['names']}, r.get('meta'))

# ───────────── 事件（events.json） ─────────────
for i, e in enumerate(EVENTS, 1):
    cites = []
    for c in e['citations']:
        for extra in re.findall('「([^」]+)」', c['note']):
            if re.search('[A-Za-z]', extra): q(c['sourceKey'], c.get('docId'), extra)   # 中文「」是註記，不是引文
        cites.append({'sourceId': '{{%s}}' % SMAP[c['sourceKey']]['placeholder'], 'locator': c['locator'],
                      'evidenceNote': f"「{q(c['sourceKey'], c.get('docId'), c['quote'])}」{c['note']}",
                      'grade': c['grade'], 'gradeBasis': c['gradeBasis']})
    body = {'eventKind': e['eventKind'], 'occurred': e['occurred'], 'datePrecision': e['datePrecision'], 'summary': e['summary'],
            'participants': [{'regimeId': '{{%s}}' % p['regime'], 'role': p['role']} for p in e['participants']],
            'citations': cites}
    if e.get('parent'): body['parentEventId'] = '{{%s}}' % e['parent']
    if e.get('timeNote'): body['timeNote'] = e['timeNote']
    emit('03-event', i, e['key'], '/api/v1/events', body, e.get('meta'))

print(f'requests: {len(files)}；held: {len(held)}')
for f in files: print('  ', f)
for f in held: print('  HOLD', f)
