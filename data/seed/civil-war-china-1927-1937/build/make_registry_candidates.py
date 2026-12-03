#!/usr/bin/env python3
"""把本稿用到的 12 份來源做成來源登記簿的候選檔（README 待拍板 12；Tai 2026-12-01「依照建議」）。

格式照 docs/candidate-format.md（wl-candidates/1，stage＝source，target＝source-registry）與 docs/source-registry.md 2.2。
只產出候選檔，不寫 data/source-registry.jsonl：登記簿只經合併工具寫入，新來源一律列給 Tai。
合併工具（tools/battles/merge.py）目前只收 domain＝battle，事件類輪到整合時才能合併這個檔。

用法（repo 根目錄）：python3 -I data/seed/civil-war-china-1927-1937/build/make_registry_candidates.py [--stage ~/wl-staging]
不連網：原文雜湊從共用快取查（tools/source_fetch.py），快取沒有就中止。一批一個檔，不覆寫舊檔。
"""
import datetime, glob, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.dirname(HERE)
REPO = os.path.abspath(os.path.join(D, '../../..'))
sys.path[:0] = [os.path.join(REPO, 'tools'), os.path.join(REPO, 'tools', 'battles')]
import source_fetch as F  # noqa: E402
from merge import make_cid  # noqa: E402

STAGE = os.path.expanduser(sys.argv[sys.argv.index('--stage') + 1] if '--stage' in sys.argv else '~/wl-staging')
TODAY = datetime.date.today().isoformat()
DOMAIN, KEY = 'event', 'civil-war-china-1927-1937'
FRUS_RAW = 'https://raw.githubusercontent.com/HistoryAtState/frus/master/volumes/%s.xml'
IA = 'https://archive.org/download/%s/%s_djvu.txt'
DECISION = 'README 待拍板 5、6、12（Tai 2026-12-01「依照建議」）'
FRUS_CONFLICT = ('等級衝突（README 待拍板 11）：人物生平研究檔把同一卷評 A；本稿評 B（對中國的事件是第三方當時官方紀錄）。'
                 '兩說都列，由 Tai 決定（source-rules §2 每份來源只評一次）。')

# placeholder → (登記代碼, version, side, 讀到的原文網址, 備註)
META = {
    'SRC_FRUS_1927V2': ('frus-1927-v02', 'edition', 'third', FRUS_RAW % 'frus1927v02', FRUS_CONFLICT),
    'SRC_FRUS_1928V2': ('frus-1928-v02', 'edition', 'third', FRUS_RAW % 'frus1928v02', None),
    'SRC_FRUS_1930V2': ('frus-1930-v02', 'edition', 'third', FRUS_RAW % 'frus1930v02', None),
    'SRC_FRUS_1933V3': ('frus-1933-v03', 'edition', 'third', FRUS_RAW % 'frus1933v03', None),
    'SRC_FRUS_1934V3': ('frus-1934-v03', 'edition', 'third', FRUS_RAW % 'frus1934v03', None),
    'SRC_FRUS_1935V3': ('frus-1935-v03', 'edition', 'third', FRUS_RAW % 'frus1935v03', FRUS_CONFLICT),
    'SRC_FRUS_1936V4': ('frus-1936-v04', 'edition', 'third', FRUS_RAW % 'frus1936v04', FRUS_CONFLICT),
    'SRC_LYTTON_1932': ('lon-lytton-report-1932', 'scan', 'third',
                        IA % (('service-gdc-gdcwdl-wd-l_-11-60-1-wdl_11601-wdl_11601',) * 2), None),
    'SRC_LOC_CHINA_1988': ('loc-china-country-study-1988', 'scan', 'third', IA % ('chinacountrystud00word', 'chinacountrystud00word'),
                           '讀的是 archive.org 上同一份掃描（LoC 提供、識別碼相同）的 OCR 文字層；tile.loc.gov 的 PDF 67 MB 超過共用快取上限，沒存。'),
    'SRC_CYB_1935': ('china-year-book-1935', 'scan', 'roc-nationalist',
                     'https://archive.org/download/china-year-book-1935/The China Year Book 1935_djvu.txt', None),
    'SRC_CHYB_1937': ('chinese-year-book-1937', 'scan', 'roc-nationalist', IA % ('chinese-year-book-1937', 'chinese-year-book-1937'), None),
}
# 開發庫既有、本稿引用的來源（prior-ids.json）：登記簿也還沒有，一起登記，帶 dbId
PRIOR = {
    'SRC_FRUS_1937V3': ('frus-1937-v03', 'edition', 'third', FRUS_RAW % 'frus1937v03', None, {
        'title': 'Foreign Relations of the United States, Diplomatic Papers, 1937, The Far East, Volume III',
        'publisher': 'United States Government Printing Office, Washington（Department of State）', 'publishedText': '1954',
        'url': 'https://history.state.gov/historicaldocuments/frus1937v03', 'grade': 'B', 'family': 'us-frus',
        'licenseCode': 'us_federal_pd',
        'gradeBasis': '開發庫既有來源（sources.grade＝B、family＝us-frus）；美國國務院當時的外交電報與報告，對國共雙方是第三方當時的官方紀錄。'}),
}


def sha(url):
    r = F.get(url, network=False)
    if r['status'] != 'cached':
        sys.exit(f'共用快取沒有原文：{url}')
    return r['sha256']


def record(key, version, side, raw_url, note, b, db_id=None):
    alt = [u for u in (b.get('archiveUrl'), raw_url) if u and u != b['url']]
    if key.startswith('loc-'):
        alt = [raw_url]   # url 已是 tile.loc.gov 的 PDF
    return {
        'key': key, 'work': key, 'title': b['title'], 'authors': None, 'publisher': b['publisher'],
        'year': (b.get('publishedText') or '')[:4] or None, 'edition': None,
        'url': b['url'], 'altUrls': list(dict.fromkeys(alt)), 'version': version,
        'archiveSnapshot': None, 'manual': None,
        'grade': b['grade'], 'gradeBasis': b['gradeBasis'], 'family': b['family'], 'side': side,
        'license': b.get('licenseCode'), 'rawSha256': [sha(raw_url)], 'dbId': db_id,
        'registeredOn': TODAY, 'decision': DECISION, **({'note': note} if note else {}),
    }


recs = []
for p in sorted(glob.glob(os.path.join(D, 'requests', '01-source-*.json'))):
    req = json.load(open(p, encoding='utf-8'))
    recs.append(record(*META[req['_placeholder']], req['body']))
prior = json.load(open(os.path.join(D, 'prior-ids.json'), encoding='utf-8'))
for ph, (key, version, side, raw_url, note, b) in PRIOR.items():
    recs.append(record(key, version, side, raw_url, note, b, prior[ph]))

cands = [{'cid': make_cid(DOMAIN, KEY, 'source-registry', r), 'target': 'source-registry', 'op': 'add', 'replaces': None,
          'gapId': None, 'record': r, 'producerCheck': None, 'note': r.get('note')} for r in recs]
out_dir = os.path.join(STAGE, DOMAIN, KEY, 'candidates')
os.makedirs(out_dir, exist_ok=True)
n = 1
while os.path.exists(os.path.join(out_dir, f'{TODAY}-source-{n:02d}.json')):
    n += 1
run_id = f'{TODAY}-source-{n:02d}'
env = {'schema': 'wl-candidates/1', 'domain': DOMAIN, 'key': KEY, 'stage': 'source',
       'run': {'runId': run_id, 'tool': 'data/seed/civil-war-china-1927-1937/build/make_registry_candidates.py', 'model': None,
               'producedOn': TODAY, 'reading': None, 'usage': None},
       'candidates': cands, 'notFound': [], 'rejected': []}
path = os.path.join(out_dir, run_id + '.json')
json.dump(env, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f'{len(cands)} 筆來源登記候選 → {path}')
