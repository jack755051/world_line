#!/usr/bin/env python3
"""依序送出 requests/*.json：替既有事件「1939-09-03 英國對德宣戰」補引用（研究稿）。

**研究稿，未寫庫。** 預設只做 dry-run：列出要送的請求並做本機檢查，不寫任何東西。
--check-api：dry-run 時另以 GET（只讀）確認事件存在、目前沒有引用、API 是否已有 POST /api/v1/events/{id}/citations（讀 /openapi/v1.json；Tai 2026-11-25 拍板 (a)）。
--send：真的送出；只接受 http://127.0.0.1:5051（本分支 API，連開發庫 5442），而且 API 必須已有追加引用的端點，否則拒絕。
API key 從 --env 指定的檔案（WORLDLINE_API_KEY）安靜讀取，不會印出；dry-run 不讀。
用法：python3 -I send_seed.py [--check-api] [--send] [--env <env 檔>]
"""
import argparse, glob, json, os, re, sys, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = 'http://127.0.0.1:5051'
ap = argparse.ArgumentParser()
ap.add_argument('--send', action='store_true', help='真的送出（預設 dry-run）')
ap.add_argument('--check-api', action='store_true', help='dry-run 時以 GET 檢查事件與端點（只讀）')
ap.add_argument('--base', default=BASE)
ap.add_argument('--env', default=os.path.join(HERE, '../../../../.env'))
ap.add_argument('--ids', default=os.path.join(HERE, 'sent-ids.json'))
a = ap.parse_args()
if a.base.rstrip('/') != BASE:
    sys.exit(f'拒絕：這批只送本分支的 API（{BASE}，連開發庫 5442）。')

LICENSES = {'us_federal_pd', 'pd_expired', 'cc0', 'cc_by', 'cc_by_sa'}
UUID = re.compile(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}')
APPEND = '/api/v1/events/{id}/citations'


def get(path):
    try:
        return json.load(urllib.request.urlopen(BASE + path, timeout=20))
    except urllib.error.HTTPError as e:
        return {'_status': e.code}


def api_key():
    for line in open(a.env, encoding='utf-8'):
        if line.startswith('WORLDLINE_API_KEY='):
            return line.split('=', 1)[1].strip()
    sys.exit('找不到 WORLDLINE_API_KEY')


prior = json.load(open(os.path.join(HERE, 'prior-ids.json'), encoding='utf-8'))
mine = json.load(open(a.ids, encoding='utf-8')) if os.path.exists(a.ids) else {}
ids, known, licenses, bad = {**prior, **mine}, set(prior) | set(mine), {}, 0
has_append = None
if a.check_api or a.send:
    spec = get('/openapi/v1.json')
    has_append = APPEND in spec.get('paths', {}) and 'post' in spec['paths'][APPEND]
    print(f"API 追加引用端點 POST {APPEND}：{'有' if has_append else '沒有（API 未部署追加引用端點；02 號請求送不出去）'}")
    if a.send and not has_append:
        sys.exit('拒絕：API 沒有追加事件引用的端點，不送出任何請求（避免只寫入來源、引用卻掛不上）。')
key = api_key() if a.send else None

for path in sorted(glob.glob(os.path.join(HERE, 'requests', '*.json'))):
    req = json.load(open(path, encoding='utf-8'))
    name, ph, b, errs = os.path.basename(path), req['_placeholder'], req['body'], []
    if req['_post'] == '/api/v1/sources':
        if not b.get('title') or not b.get('publisher') or not b.get('sourceKind'): errs.append('來源缺 title／publisher／sourceKind')
        if b.get('licenseCode') not in LICENSES: errs.append(f"授權不在允許清單：{b.get('licenseCode')}")
        licenses[ph] = b.get('licenseCode')
    else:
        if not (b.get('locator') or '').strip(): errs.append('缺 locator')
        if not (b.get('evidenceNote') or '').strip(): errs.append('缺 evidenceNote')
        if b.get('grade') and b['grade'] not in ('A', 'B', 'C'): errs.append('grade 不合法')
        if b.get('grade') and not (b.get('gradeBasis') or '').strip(): errs.append('有 grade 要附 gradeBasis')
        n = b.get('note') or {}
        if not isinstance(n, dict) or not (n.get('zh-Hant') or '').strip() or not (n.get('en') or '').strip():
            errs.append('缺 note（追加理由，zh-Hant／en）')
        sp = re.fullmatch(r'\{\{(\w+)\}\}', b.get('sourceId') or '')
        if sp and licenses.get(sp.group(1), 'pd_expired' if sp.group(1) in known else None) not in LICENSES:
            errs.append(f"來源授權不在允許清單：{b.get('sourceId')}")
    raw, post = json.dumps(b, ensure_ascii=False), req['_post']
    missing = [m for m in re.findall(r'\{\{(\w+)\}\}', raw + post) if m not in known]
    if missing: errs.append(f'缺少前置 id：{missing}')
    known.add(ph)
    if errs:
        bad += 1; print(f'ERROR {name}：' + '；'.join(errs)); continue
    if ph in mine:
        print(f'SKIP {name}（已寫入：{ph}）'); continue
    for k, v in ids.items():
        raw = raw.replace('{{%s}}' % k, v); post = post.replace('{{%s}}' % k, v)
    print(f'POST {post}  ← {name}  （→ {ph}）')
    if a.check_api and not a.send and '/events/' in post:
        eid = UUID.search(post).group(0)
        r = get(f'/api/v1/events/{eid}')
        if r.get('_status'):
            bad += 1; print(f'   ERROR 事件不存在：{eid}（{r["_status"]}）')
        else:
            d = r['data']
            print(f"   事件：{d['occurred']['start']} {d['summary'].get('zh-Hant')}；既有引用 {len(d['citations'])} 筆")
            loc = json.loads(raw)['locator']
            if any(c.get('locator') == loc for c in d['citations']):
                bad += 1; print('   ERROR 同一 locator 的引用已存在')
    if not a.send: continue
    r = urllib.request.Request(BASE + post, data=raw.encode(), method='POST',
                               headers={'Content-Type': 'application/json', 'X-API-Key': key})
    try:
        body = json.load(urllib.request.urlopen(r))
    except urllib.error.HTTPError as e:
        sys.exit(f'失敗 {e.code}：{e.read().decode()[:500]}')
    mine[ph] = ids[ph] = (body.get('data') or {}).get('id') or 'sent'
    json.dump(mine, open(a.ids, 'w'), indent=2)
    print('   id =', ids[ph])
print('\n' + (f'錯誤 {bad}' if bad else '無錯誤'))
if bad: sys.exit(1)
if not a.send:
    print('（dry-run，未送出。由 Tai 加 --send 實際寫入。）')
