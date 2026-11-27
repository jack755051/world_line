#!/usr/bin/env python3
"""依序送出 requests/*.json（國共內戰 1927–1937 研究稿：來源、事件；政權暫緩在 requests/held/）。

**研究稿，未寫庫。** 預設只做 dry-run：列出要送的請求並做與 API 相同的本機檢查，不寫任何東西。
--check-api：dry-run 時另以 GET（只讀）確認既有政權、來源存在，並確認 5051 行程比 bin/Debug 的 WorldLine.Api.dll 晚啟動
  （舊版 API 不接受 civil_war；BRIEF「開工必做」2）。
**只寫入本機開發資料庫**（worldline_borders_dev，DB 5442），API 127.0.0.1:5051；--send 由 Tai 執行，送前送後通知 world-line-battle-demo-87。
前置 id 在 prior-ids.json（2026-11-26 從開發庫唯讀查出）；本批寫入的 id 記在 sent-ids.json（每筆成功就記，重跑會跳過）。
API key 從 --env 指定的檔案（WORLDLINE_API_KEY）安靜讀取，不會印出；dry-run 不讀。
用法：python3 send_seed.py [--check-api] [--send] [--base http://127.0.0.1:5051] [--env <env 檔>]
"""
import argparse, datetime, glob, json, os, re, subprocess, sys, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../..'))
ap = argparse.ArgumentParser()
ap.add_argument('--send', action='store_true', help='真的送出（預設 dry-run）')
ap.add_argument('--check-api', action='store_true', help='dry-run 時以 GET 檢查既有政權、來源，並檢查 API 版本（只讀）')
ap.add_argument('--base', default='http://127.0.0.1:5051')
ap.add_argument('--env', default='/Users/jack755051/Project/private/world_line/.env')
ap.add_argument('--prior', default=os.path.join(HERE, 'prior-ids.json'))
ap.add_argument('--ids', default=os.path.join(HERE, 'sent-ids.json'))
a = ap.parse_args()
if a.send and not a.base.rstrip('/').endswith(':5051'):
    sys.exit('拒絕：這批只送本分支的 API（127.0.0.1:5051，連開發庫 5442）。')

EVENT_KINDS = {'war', 'campaign', 'battle', 'treaty', 'armistice', 'surrender', 'political', 'atrocity', 'operation', 'civil_war'}
PRECISIONS = {'day', 'month', 'year'}
ROLES = {'belligerent', 'signatory', 'perpetrator', 'other'}
SOURCE_KINDS = {'map', 'atlas_map', 'treaty', 'official_record', 'trial_record', 'peer_reviewed', 'official_history', 'dataset',
                'encyclopedia', 'official_website', 'archive'}
LICENSES = {'us_federal_pd', 'pd_expired', 'cc0', 'cc_by', 'cc_by_sa'}
EXISTING_LICENSE = {'SRC_FRUS_1937V3': 'us_federal_pd'}  # 開發庫 sources.license_code（2026-11-26）
UUID = re.compile(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}')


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
    except Exception as e:  # noqa: BLE001
        return {'_status': str(e)}


def check(req, licenses):
    b, errs = req['body'], []
    if req['_post'] == '/api/v1/sources':
        if not b.get('title') or not b.get('publisher'): errs.append('來源缺 title／publisher')
        if b.get('sourceKind') not in SOURCE_KINDS: errs.append(f"sourceKind 不合法：{b.get('sourceKind')}")
        if b.get('grade') and not b.get('gradeBasis'): errs.append('填了 grade 要寫 gradeBasis')
        licenses[req['_placeholder']] = b.get('licenseCode')
        return errs
    if req['_post'] == '/api/v1/regimes':
        if not b.get('slug') or not b.get('names'): errs.append('政權缺 slug／names')
        return errs
    if b.get('eventKind') not in EVENT_KINDS: errs.append(f"eventKind 不合法：{b.get('eventKind')}")
    if b.get('eventKind') == 'war': errs.append('內戰事件不用 war（BRIEF：一律 civil_war）')
    if b.get('datePrecision') not in PRECISIONS: errs.append('datePrecision 不合法')
    o = b.get('occurred') or {}
    if not o.get('start') or not o.get('end') or o['end'] <= o['start']: errs.append('occurred 要有起訖且迄晚於起')
    seen = set()
    for p in b.get('participants') or []:
        if p.get('role') not in ROLES: errs.append(f"參與方角色不合法：{p.get('role')}")
        if (p.get('regimeId'), p.get('role')) in seen: errs.append('參與方重複')
        seen.add((p.get('regimeId'), p.get('role')))
    cites = b.get('citations') or []
    if not cites: errs.append('沒有出處的事件不寫入（source-rules）')
    seen = set()
    for c in cites:
        if not (c.get('locator') or '').strip(): errs.append('缺 locator')
        if not (c.get('evidenceNote') or '').strip(): errs.append('缺 evidenceNote')
        if c.get('grade') and c['grade'] not in ('A', 'B', 'C'): errs.append('grade 不合法')
        if c.get('grade') and not c.get('gradeBasis'): errs.append('grade 要寫 gradeBasis')
        if (c.get('sourceId'), c.get('locator')) in seen: errs.append('同一來源與 locator 重複')
        seen.add((c.get('sourceId'), c.get('locator')))
        ph = re.fullmatch(r'\{\{(\w+)\}\}', c.get('sourceId') or '')
        if ph and licenses.get(ph.group(1)) not in LICENSES:
            errs.append(f"來源授權不在允許清單：{c.get('sourceId')}（{licenses.get(ph.group(1))}）")
    return errs


def api_is_new():
    """5051 行程的啟動時間要晚於 bin/Debug 的 dll（否則是不接受 civil_war 的舊版）。只讀本機資訊。"""
    dll = os.path.join(REPO, 'backend/src/WorldLine.Api/bin/Debug/net10.0/WorldLine.Api.dll')
    try:
        pid = subprocess.run(['lsof', '-ti', 'tcp:5051', '-sTCP:LISTEN'], capture_output=True, text=True).stdout.split()[0]
        started = subprocess.run(['ps', '-o', 'lstart=', '-p', pid], capture_output=True, text=True).stdout.strip()
        t0 = datetime.datetime.strptime(started, '%a %b %d %H:%M:%S %Y')
    except Exception as e:  # noqa: BLE001
        return False, f'無法取得 5051 行程啟動時間：{e}'
    t1 = datetime.datetime.fromtimestamp(os.path.getmtime(dll))
    return t0 > t1, f'5051 啟動 {t0:%Y-%m-%d %H:%M}；dll 建置 {t1:%Y-%m-%d %H:%M}'


prior = json.load(open(a.prior, encoding='utf-8'))
mine = json.load(open(a.ids, encoding='utf-8')) if os.path.exists(a.ids) else {}
ids, key = {**prior, **mine}, (api_key() if a.send else None)
licenses, known, bad, counts = dict(EXISTING_LICENSE), set(ids), 0, {}
if a.check_api or a.send:
    ok, msg = api_is_new()
    print(('OK  ' if ok else 'ERROR ') + 'API 版本：' + msg + ('' if ok else '——先用 restart-5051.sh 重啟（BRIEF 開工必做 2）'))
    bad += 0 if ok else 1
    if a.send and not ok:
        sys.exit('拒絕送出：5051 是舊版，不接受 civil_war。')
for path in sorted(glob.glob(os.path.join(HERE, 'requests', '*.json'))):
    req = json.load(open(path, encoding='utf-8'))
    name, ph = os.path.basename(path), req['_placeholder']
    errs = check(req, licenses)
    raw, post = json.dumps(req['body'], ensure_ascii=False), req['_post']
    missing = [m for m in re.findall(r'\{\{(\w+)\}\}', raw + post) if m not in known]
    if missing: errs.append(f'缺少前置 id：{missing}')
    known.add(ph)
    if errs:
        bad += 1; print(f'ERROR {name}：' + '；'.join(errs)); continue
    kind = req['body'].get('eventKind') or ('source' if post.endswith('sources') else 'regime')
    counts[kind] = counts.get(kind, 0) + 1
    if ph in mine:
        print(f'SKIP {name}（已寫入：{ph}）'); continue
    for k, v in ids.items():
        raw = raw.replace('{{%s}}' % k, v); post = post.replace('{{%s}}' % k, v)
    o = req['body'].get('occurred')
    span = f"  {kind} [{o['start']}, {o['end']}) {req['body']['datePrecision']}" if o else ''
    print(f'POST {post}  ← {name}  （→ {ph}）{span}')
    if a.check_api and not a.send:
        body = json.loads(raw)
        for p in body.get('participants') or []:
            if UUID.fullmatch(p['regimeId']) and get(f"/api/v1/regimes/{p['regimeId']}").get('_status'):
                bad += 1; print(f"   ERROR 政權不存在：{p['regimeId']}")
        for c in body.get('citations') or []:
            if UUID.fullmatch(c['sourceId']) and get(f"/api/v1/sources/{c['sourceId']}").get('_status'):
                bad += 1; print(f"   ERROR 來源不存在：{c['sourceId']}")
    if not a.send: continue
    r = urllib.request.Request(a.base + post, data=raw.encode(), method='POST',
                               headers={'Content-Type': 'application/json', 'X-API-Key': key})
    try:
        body = json.load(urllib.request.urlopen(r))
    except urllib.error.HTTPError as e:
        sys.exit(f'失敗 {e.code}：{e.read().decode()[:500]}')
    mine[ph] = ids[ph] = body['data']['id']
    json.dump(mine, open(a.ids, 'w'), indent=2)
    print('   id =', ids[ph])
held = sorted(os.path.basename(p) for p in glob.glob(os.path.join(HERE, 'requests', 'held', '*.json')))
print('\n合計：' + '、'.join(f'{k} {v}' for k, v in counts.items()) + (f'；錯誤 {bad}' if bad else '；無錯誤'))
if held: print('暫緩（requests/held/，待拍板）：' + '、'.join(held))
if bad: sys.exit(1)
if not a.send:
    print('（dry-run，未送出。研究稿：待 Tai 看過 README「待拍板」後，才由 Tai 加 --send。）')
