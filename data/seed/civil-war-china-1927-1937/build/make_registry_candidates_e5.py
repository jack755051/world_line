#!/usr/bin/env python3
"""E5 兩岸出處的來源登記候選（Tai 2026-12-02「好」開始 E5）。只產出候選檔，不寫登記簿；新來源一律列給 Tai。

用法（repo 根目錄）：python3 -I data/seed/civil-war-china-1927-1937/build/make_registry_candidates_e5.py [--stage ~/wl-staging]
一套書＝一筆登記；rawSha256 列出實際讀到的每一頁（大事長編按年分頁的查詢結果、文件選集逐篇網頁）。
"""
import datetime, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.dirname(HERE)
REPO = os.path.abspath(os.path.join(D, '../../..'))
sys.path[:0] = [os.path.join(REPO, 'tools'), os.path.join(REPO, 'tools', 'battles')]
import source_fetch as F  # noqa: E402
from merge import make_cid  # noqa: E402

STAGE = os.path.expanduser(sys.argv[sys.argv.index('--stage') + 1] if '--stage' in sys.argv else '~/wl-staging')
TODAY = datetime.date.today().isoformat()
DOMAIN, KEY = 'event', 'civil-war-china-1927-1937'
SM = json.load(open(os.path.join(D, 'source-map.json'), encoding='utf-8'))
DECISION = 'E5 書單（Tai 2026-12-01「好」；2026-12-02「好」開始）。等級、立場待 Tai 決定'

RECS = {
    'ccfd-jks': {
        'title': '總統蔣公大事長編初稿（秦孝儀總編纂，卷一至卷四上，1927–1937 部分）', 'authors': ['秦孝儀（總編纂）'],
        'publisher': '原書：中國國民黨中央委員會黨史委員會（台北，1978）；網路版：財團法人中正文教基金會', 'year': '1978',
        'url': 'http://www.ccfd.org.tw/ccef001/web/', 'version': 'transcription',
        'grade': 'B', 'family': 'kmt-party-history-committee', 'side': 'roc-nationalist', 'license': None,
        'gradeBasis': '國民黨黨史委員會依蔣中正檔案、日記編的逐日紀事，是國府方（蔣中正本人）的官方編纂物；讀到的是中正文教基金會網站的逐字轉錄（每條附原書卷頁），'
                      '照「原件是 A 的轉錄本記 B」建議 B。對國府自己的行動是己方出處，對中共方的事實是對手方出處（只有它時待查證）。',
        'note': '用語是國府方的（共匪、僭稱、清黨、剿匪），照錄、在事件的 names 註明是國府方用語。網站查詢介面公開、無登入；有幾頁 JSON 引號沒跳脫，讀取時只補跳脫（tools/events/texts.py）。'},
    'ccp-wenjian-xuanji': {
        'title': '中共中央文件選集（中央檔案館編）第三至第七冊（1927–1931）', 'authors': ['中央檔案館（編）'],
        'publisher': '原書：中共中央黨校出版社（北京，1989–1992）；網路版：中文馬克思主義文庫（marxists.org）', 'year': '1989',
        'url': 'https://www.marxists.org/chinese/reference-books/ccp-1921-1949/index.htm', 'version': 'transcription',
        'grade': 'B', 'family': 'ccp-central-archives', 'side': 'ccp', 'license': None,
        'gradeBasis': '中共中央的決議、通告、宣言，由中央檔案館依原件編印，是中共方自己的文件；讀到的是中文馬克思主義文庫的逐篇轉錄（簡體，篇末註原件出處），'
                      '照「原件是 A 的轉錄本記 B」建議 B。對中共自己的行動是己方出處，對國府方的事實是對手方出處。',
        'note': '第八至十一冊（1932–1938）網站只有影像 PDF、沒有文字層，本機沒有 OCR，未用（記缺口）。用語是中共方的（起義、屠殺、反動），照錄並註明。'},
}


def shas(key):
    urls = sorted({d['url'] for d in SM[key]['docs'].values()})
    out = []
    for u in urls:
        r = F.get(u, network=False)
        if r['status'] != 'cached':
            sys.exit(f'共用快取沒有原文：{u}')
        out.append(r['sha256'])
    return sorted(set(out))


cands = []
for key, b in RECS.items():
    rec = {'key': key, 'work': key, **{k: b[k] for k in ('title', 'authors', 'publisher', 'year', 'url', 'version')},
           'edition': None, 'altUrls': [], 'archiveSnapshot': None, 'manual': None,
           **{k: b[k] for k in ('grade', 'gradeBasis', 'family', 'side', 'license')},
           'rawSha256': shas(key), 'dbId': None, 'registeredOn': TODAY, 'decision': DECISION, 'note': b['note']}
    cands.append({'cid': make_cid(DOMAIN, KEY, 'source-registry', rec), 'target': 'source-registry', 'op': 'add', 'replaces': None,
                  'gapId': None, 'record': rec, 'producerCheck': None, 'note': b['note']})
out_dir = os.path.join(STAGE, DOMAIN, KEY, 'candidates')
n = 1
while os.path.exists(os.path.join(out_dir, f'{TODAY}-source-{n:02d}.json')):
    n += 1
run_id = f'{TODAY}-source-{n:02d}'
env = {'schema': 'wl-candidates/1', 'domain': DOMAIN, 'key': KEY, 'stage': 'source',
       'run': {'runId': run_id, 'tool': 'data/seed/civil-war-china-1927-1937/build/make_registry_candidates_e5.py', 'model': None,
               'producedOn': TODAY, 'reading': None, 'usage': None},
       'candidates': cands, 'notFound': [], 'rejected': []}
json.dump(env, open(os.path.join(out_dir, run_id + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f'{len(cands)} 筆來源登記候選 → {run_id}.json；rawSha256：' + '、'.join(f"{c['record']['key']} {len(c['record']['rawSha256'])} 份" for c in cands))
