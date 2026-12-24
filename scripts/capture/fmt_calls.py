#!/usr/bin/env python3
"""Pretty-print a local call-level capture (output of calldump.js via agent-browser eval).
Usage: fmt_calls.py <dump.json> [--full]"""
import json, sys
raw = open(sys.argv[1]).read().strip()
try:
    d = json.loads(raw)
except Exception:
    print('UNPARSEABLE', raw[:400]); sys.exit(1)
if isinstance(d, dict) and 'data' in d and isinstance(d['data'], dict) and 'result' in d['data']:
    d = d['data']['result']
while isinstance(d, str):
    d = json.loads(d)
LIM = 100000 if '--full' in sys.argv else 600
print('URL  ', d['url']); print('TITLE', d['title'], '| age', d.get('ageSec'), 's')
print('cookies', json.dumps(d['adCookies']))
print('ttq', json.dumps(d['ttq'])); print('globals', json.dumps(d['globals']), 'tealium_event', d.get('tealiumEvent'))
if d.get('dataLayerEvents'): print('dataLayer', ','.join(map(str, d['dataLayerEvents'])))
for name, calls in d['queues'].items():
    print(f'\n[{name}] {len(calls)} calls')
    for a in calls:
        s = json.dumps(a, ensure_ascii=False)
        print('   ', s if len(s) <= LIM else s[:LIM] + '…')
