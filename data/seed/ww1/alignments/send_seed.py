#!/usr/bin/env python3
"""依序送出 requests/*.json（一戰陣營研究稿：協約國、同盟國、共同交戰；憲法 §6「陣營」）。

**研究稿，未寫庫。** 預設只做 dry-run：列出要送的請求並做與 API 相同的本機檢查，不寫任何東西。
README「待拍板」由 Tai 決定、依決定重跑 build/make_requests.py 之後，才由 Tai 加 --send。
--check-api：dry-run 時另以 GET（只讀）向 API 確認既有政權的 ww1 切片不重疊、引用的既有來源與事件存在。
**只寫入本機開發資料庫**（worldline-borders-dev，DB 5442）；API 預設 127.0.0.1:5051＝本分支（world_line-battle-demo）的 API。
前置 id（既有政權、既有來源、既有事件）在 prior-ids.json（2026-11-25 從開發庫唯讀 SELECT 查出）；本批新來源的 id 送出後寫入 sent-ids.json。
API key 從 --env 指定的檔案（WORLDLINE_API_KEY）安靜讀取，不會印出；dry-run 不讀。
用法：python3 send_seed.py [--check-api] [--send] [--base http://127.0.0.1:5051] [--env <env 檔>] [--prior prior-ids.json]
"""
import argparse, glob, json, os, re, sys, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument('--send', action='store_true', help='真的送出（預設 dry-run）')
ap.add_argument('--check-api', action='store_true', help='dry-run 時以 GET 檢查既有切片、來源、事件（只讀）')
ap.add_argument('--base', default='http://127.0.0.1:5051')
ap.add_argument('--env', default=os.path.join(HERE, '../../../../.env'))
ap.add_argument('--prior', action='append', default=None, help='前置 id 對照表（可重複；預設 prior-ids.json）')
ap.add_argument('--ids', default=os.path.join(HERE, 'sent-ids.json'), help='本批寫入紀錄（只對應該資料庫）')
a = ap.parse_args()
if a.send and not a.base.rstrip('/').endswith(':5051'):
    sys.exit('拒絕：這批只送本分支的 API（127.0.0.1:5051，連開發庫 5442）。')


def api_key():
    for line in open(a.env, encoding='utf-8'):
        if line.startswith('WORLDLINE_API_KEY='):
            return line.split('=', 1)[1].strip()
    sys.exit('找不到 WORLDLINE_API_KEY')


def get(path):
    try:
        return json.load(urllib.request.urlopen(a.base.rstrip('/') + path, timeout=20))
    except urllib.error.HTTPError as e:
        return {'_status': e.code}


# 與 API 相同的檢查（RegimeAlignmentsEndpoints.Create、CitationPolicy.WhyNotQualifiedAlignmentPrimary）
SYSTEM = 'ww1'
CAMPS = {'entente', 'central', 'co_belligerent', 'neutral'}
SIDES = {'entente', 'central'}
ROLES = {'primary', 'auxiliary_geometry', 'date_check'}
LICENSES = {'us_federal_pd', 'pd_expired', 'cc0', 'cc_by', 'cc_by_sa'}
EXISTING_LICENSE = {'SRC_FRUS_1914S': 'us_federal_pd', 'SRC_FRUS_1917S1': 'us_federal_pd', 'SRC_FRUS_1917S2V1': 'us_federal_pd',
                    'SRC_FRUS_1918S1V1': 'us_federal_pd', 'SRC_FRUS_1919P2': 'us_federal_pd',
                    'SRC_FRUS_1916S': 'us_federal_pd'}  # 開發庫 sources.license_code（2026-11-25）
UUID = re.compile(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}')


def check(name, req, licenses, periods):  # grades：本批新來源的等級（既有來源已在 README 逐件評等）
    b, errs = req['body'], []
    if req['_post'] == '/api/v1/sources':
        if not b.get('title') or not b.get('publisher') or not b.get('sourceKind'): errs.append('來源缺 title／publisher／sourceKind')
        grades[req['_placeholder']] = b.get('grade')
        licenses[req['_placeholder']] = b.get('licenseCode')
        return errs
    if b.get('system') != SYSTEM: errs.append('system 應明寫 ww1')
    if b.get('camp') not in CAMPS: errs.append(f"camp 不屬於 ww1：{b.get('camp')}")
    if b.get('camp') == 'co_belligerent' and b.get('side') not in SIDES: errs.append('co_belligerent 要填 side（entente／central）')
    if b.get('camp') != 'co_belligerent' and 'side' in b: errs.append('只有 co_belligerent 填 side')
    vp = b.get('validPeriod') or {}
    if not vp.get('start'): errs.append('validPeriod.start 必填')
    if vp.get('end') and vp['end'] <= vp['start']: errs.append('迄日不晚於起日')
    be = b.get('basisEventId')
    if be is not None and not (UUID.fullmatch(be) or re.fullmatch(r'\{\{\w+\}\}', be)): errs.append('basisEventId 不是 id')
    cites = b.get('citations') or []
    if not any(c.get('role') == 'primary' for c in cites): errs.append('至少一筆 primary')
    seen = set()
    for c in cites:
        if c.get('role') not in ROLES: errs.append(f"role 不合法：{c.get('role')}")
        if not (c.get('locator') or '').strip(): errs.append('缺 locator')
        if not (c.get('evidenceNote') or '').strip(): errs.append('缺 evidenceNote')
        key = (c.get('sourceId'), c.get('locator'))
        if key in seen: errs.append('同一來源與 locator 重複')
        seen.add(key)
        if c.get('role') == 'primary':
            ph = re.fullmatch(r'\{\{(\w+)\}\}', c.get('sourceId') or '')
            lic = licenses.get(ph.group(1)) if ph else None
            if lic not in LICENSES: errs.append(f"primary 來源授權不在允許清單：{c.get('sourceId')}（{lic}）")
            if ph and grades.get(ph.group(1), 'A') != 'A': errs.append(f"陣營 primary 最低等級 A：{c.get('sourceId')}（{grades.get(ph.group(1))}）")
    regime = re.search(r'\{\{(REGIME_\w+)\}\}', req['_post']).group(1)
    s, e = vp.get('start'), vp.get('end') or '9999-12-31'
    for (s2, e2, other) in periods.get(regime, []):
        if s < e2 and s2 < e: errs.append(f'與本批 {other} 期間重疊')
    periods.setdefault(regime, []).append((s, e, name))
    return errs


priors = a.prior or [os.path.join(HERE, 'prior-ids.json')]
prior = {}
for p in priors:
    if os.path.exists(p): prior.update(json.load(open(p, encoding='utf-8')))
mine = json.load(open(a.ids, encoding='utf-8')) if os.path.exists(a.ids) else {}
ids, key = {**prior, **mine}, (api_key() if a.send else None)
licenses, periods, known, bad = dict(EXISTING_LICENSE), {}, set(ids), 0
grades = {}
counts = {}
for path in sorted(glob.glob(os.path.join(HERE, 'requests', '*.json'))):
    req = json.load(open(path, encoding='utf-8'))
    name, ph = os.path.basename(path), req['_placeholder']
    errs = check(name, req, licenses, periods)
    raw, post = json.dumps(req['body'], ensure_ascii=False), req['_post']
    missing = [m for m in re.findall(r'\{\{(\w+)\}\}', raw + post) if m not in known]
    if missing: errs.append(f'缺少前置 id：{missing}')
    known.add(ph)
    if errs:
        bad += 1; print(f'ERROR {name}：' + '；'.join(errs)); continue
    camp = req['body'].get('camp', 'source')
    counts[camp] = counts.get(camp, 0) + 1
    if ph in mine:
        print(f'SKIP {name}（已寫入：{ph}）'); continue
    for k, v in ids.items():
        raw = raw.replace('{{%s}}' % k, v); post = post.replace('{{%s}}' % k, v)
    vp = req['body'].get('validPeriod')
    span = f"  {camp}{'/' + req['body']['side'] if req['body'].get('side') else ''} [{vp['start']}, {vp['end'] or ''})" if vp else ''
    print(f'POST {post}  ← {name}  （→ {ph}）{span}')
    if a.check_api and not a.send and vp:
        rid = re.search(r'/regimes/([0-9a-f-]{36})/', post).group(1)
        r = get(f'/api/v1/regimes/{rid}/alignments?system={SYSTEM}')
        if r.get('_status'):
            bad += 1; print(f'   ERROR GET 政權 {rid}：{r["_status"]}')
        else:
            s, e = vp['start'], vp['end'] or '9999-12-31'
            for x in r.get('data', []):
                s2, e2 = x['validPeriod']['start'], x['validPeriod'].get('end') or '9999-12-31'
                if s < e2 and s2 < e: bad += 1; print(f"   ERROR 與既有 ww1 切片重疊：{x['camp']} {x['id']}")
        body = json.loads(raw)
        for c in body['citations']:
            if UUID.fullmatch(c['sourceId']) and get(f"/api/v1/sources/{c['sourceId']}").get('_status'):
                bad += 1; print(f"   ERROR 來源不存在：{c['sourceId']}")
        if body.get('basisEventId') and get(f"/api/v1/events/{body['basisEventId']}").get('_status'):
            bad += 1; print(f"   ERROR 事件不存在：{body['basisEventId']}")
    if not a.send: continue
    r = urllib.request.Request(a.base + post, data=raw.encode(), method='POST',
                               headers={'Content-Type': 'application/json', 'X-API-Key': key})
    try:
        body = json.load(urllib.request.urlopen(r))
    except urllib.error.HTTPError as e:
        sys.exit(f'失敗 {e.code}：{e.read().decode()[:500]}')
    mine[ph] = ids[ph] = body['data']['id']
    json.dump(mine, open(a.ids, 'w'), indent=2)  # 每筆成功就記，補寫時不重複
    print('   id =', ids[ph])
print('\n合計：' + '、'.join(f'{k} {v}' for k, v in counts.items()) + (f'；錯誤 {bad}' if bad else '；無錯誤'))
if bad: sys.exit(1)
if not a.send:
    print('（dry-run，未送出。研究稿：待 Tai 拍板 README「待拍板」並重跑 build 後，才由 Tai 加 --send。）')
