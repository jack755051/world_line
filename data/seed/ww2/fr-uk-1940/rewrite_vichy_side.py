#!/usr/bin/env python3
"""維琪法國共同交戰切片補 side（憲法 §6，Tai 2026-11-24）：I5 不可改，只能撤回後重寫。

內容（期間、依據事件、註記、引文）原樣沿用，只多 side = axis。撤回前的切片存到 .dev/backup/vichy-alignment-before-side.json。
只送本分支 API（127.0.0.1:5051，連開發庫 5442）。完成後驗證 ck_regime_alignments_side。
用法：python3 rewrite_vichy_side.py --env <含 WORLDLINE_API_KEY 的 env 檔> [--send]
"""
import argparse, json, os, subprocess, sys, urllib.error, urllib.request

ap = argparse.ArgumentParser()
ap.add_argument('--env', required=True)
ap.add_argument('--send', action='store_true')
a = ap.parse_args()
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../..'))
B = 'http://127.0.0.1:5051/api/v1'
R, A = '01a18e71-cb9b-790b-8f4b-671d0e7359bc', '01a194fb-c450-7050-b18e-a4ded3dbbbcc'
key = next((l.split('=', 1)[1].strip() for l in open(a.env, encoding='utf-8') if l.startswith('WORLDLINE_API_KEY=')), None) or sys.exit('找不到 WORLDLINE_API_KEY')

def call(m, p, body=None):
    r = urllib.request.Request(B + p, data=json.dumps(body).encode() if body is not None else None, method=m,
                               headers={'Content-Type': 'application/json', 'X-API-Key': key})
    try:
        with urllib.request.urlopen(r) as x: return x.status, json.load(x)
    except urllib.error.HTTPError as e: return e.code, e.read().decode()[:400]

_, d = call('GET', f'/regimes/{R}/alignments?system=ww2')
old = next((x for x in d['data'] if x['id'] == A), None) or sys.exit('舊切片已不在（已撤回？）')
body = {'system': 'ww2', 'camp': 'co_belligerent', 'side': 'axis', 'validPeriod': old['validPeriod'],
        'basisEventId': old['basisEventId'], 'note': old['note'],
        'citations': [{k: c[k] for k in ('sourceId', 'role', 'locator', 'evidenceNote')} for c in old['citations']]}
print(json.dumps(body, ensure_ascii=False, indent=1)[:1500])
if not a.send: sys.exit('（dry-run，未送出。加 --send。）')
json.dump(old, open(os.path.join(ROOT, '.dev/backup/vichy-alignment-before-side.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
s, _ = call('POST', f'/regimes/{R}/alignments/{A}/retraction',
            {'reason': 'I5 撤回後重寫：憲法 §6（Tai 2026-11-24）共同交戰須記站哪一邊；本切片原無 side，內容不變另寫一筆 side = axis（與軸心合作）。'})
print('retract', s)
if s != 200: sys.exit(1)
s, d = call('POST', f'/regimes/{R}/alignments', body)
print('create', s, d['data']['id'] if s == 201 else d)
if s != 201: sys.exit(1)
subprocess.run(['docker', 'exec', 'worldline-borders-dev-db', 'psql', '-U', 'worldline', '-d', 'worldline_borders_dev', '-c',
                'ALTER TABLE regime_alignments VALIDATE CONSTRAINT ck_regime_alignments_side;'], check=True)
print('ck_regime_alignments_side 已驗證')
