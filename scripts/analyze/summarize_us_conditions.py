#!/usr/bin/env python3
"""Summarise the US-IP condition-test captures (step names r3-*) (mobile + click id, reject / GPC, repeat loads).

Usage: python3 scripts/analyze/summarize_us_conditions.py [--site <site>] [--root us-conditions] [--prefix r3]
Reads <root>/<site>/<prefix>-*.har and .state.json, prints one block per step and writes
<root>/summary.json and <root>/summary.md (all sites, unless --site is given).
"""
import argparse, base64, glob, json, os, re, sys
from urllib.parse import urlparse, parse_qsl

HERE = os.path.dirname(os.path.abspath(__file__))
TEST_CLICK_ID = 'E.C.P.TESTCLICKID123'
AUTO_EVENTS = {'LandingPageView', 'EngagedSession', 'EnrichAM', 'EnrichIpv6', 'Metadata', 'Click', 'Direct', 'Pf'}
PRIVACY_KEY = re.compile(r'consent|limited_data|(^|_)ldu($|_)|gpc|opt_?out|do_not_sell|privacy', re.I)
TT_HOST = re.compile(r'(^|\.)(tiktok\.com|tiktokw\.us|tiktok\.us|tiktokcdn\.com|tiktokcdn-us\.com|ttwstatic\.com)$')
ID_KEYS = ('email', 'phone_number', 'external_id', 'sha256_email', 'sha256_phone_number')


def body_of(req):
    pd = req.get('postData') or {}
    txt = pd.get('text')
    if txt is None and pd.get('params'):
        return {p['name']: p.get('value', '') for p in pd['params']}
    if not txt:
        return None
    if pd.get('encoding') == 'base64':
        try:
            txt = base64.b64decode(txt).decode('utf-8', 'replace')
        except Exception:
            pass
    t = txt.strip()
    if t[:1] in '{[':
        try:
            return json.loads(t)
        except Exception:
            pass
    if '=' in t and not t.startswith('<'):
        d = dict(parse_qsl(t, keep_blank_values=True))
        if d:
            return d
    return t


def walk(o, path=''):
    if isinstance(o, dict):
        for k, v in o.items():
            yield path + '.' + k, k, v
            yield from walk(v, path + '.' + k)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v, path + '[]')


def load_state(f):
    try:
        d = json.load(open(f, encoding='utf-8', errors='replace'))
        while isinstance(d, str):
            d = json.loads(d)
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def step_summary(har_path):
    st = load_state(har_path[:-4] + '.state.json')
    ck = st.get('adCookies') or {}
    out = dict(step=os.path.basename(har_path)[:-4], url=(st.get('url') or '')[:160], mobile_ua='iPhone' in (st.get('ua') or ''),
               width=st.get('vw'), gpc_js=(st.get('globals') or {}).get('gpc'), ttp=ck.get('_ttp'), ttclid_cookie=ck.get('ttclid'),
               fbp='_fbp' in ck, pixels=(st.get('ttq') or {}).get('pixelIds'))
    try:
        ents = json.load(open(har_path, encoding='utf-8', errors='replace'))['log']['entries']
    except Exception as e:
        out['error'] = 'HAR unreadable: %s' % e
        return out
    out['requests'] = len(ents)
    out['blocked'] = bool(ents) and ents[0].get('response', {}).get('status') in (401, 403, 429, 503)
    gpc_hdr = tt_req = 0
    sdk = False
    tt_ev, meta_ev, privacy = [], [], set()
    for en in ents:
        req = en['request']
        u = urlparse(req['url'])
        host = u.hostname or ''
        if any(h.get('name', '').lower() == 'sec-gpc' for h in req.get('headers') or []):
            gpc_hdr += 1
        if TT_HOST.search(host):
            tt_req += 1
            if re.search(r'/pixel/(events\.js|static/main)', u.path) and en.get('response', {}).get('status') == 200:
                sdk = True
            if re.search(r'/api/v\d+/', u.path):
                b = body_of(req)
                for it in (b if isinstance(b, list) else [b]):
                    if not isinstance(it, dict):
                        continue
                    for e in (it.get('batch') if isinstance(it.get('batch'), list) else [it]):
                        if not isinstance(e, dict):
                            continue
                        privacy |= {k for _, k, _ in walk(e) if PRIVACY_KEY.search(k)}
                        name = e.get('event') or e.get('action')
                        if not name or not re.search(r'/pixel(/act)?/?' + '$', u.path):
                            continue
                        ctx = e.get('context') or {}
                        cb = (ctx.get('ad') or {}).get('callback') or ''
                        user = ctx.get('user') or {}
                        tt_ev.append(dict(event=name, auto=name in AUTO_EVENTS, event_id=bool(e.get('event_id')),
                                          click_id='test' if cb.startswith(TEST_CLICK_ID) else ('other' if cb else 'none'),
                                          ids=sorted(k for k in ID_KEYS if user.get(k))))
        elif re.search(r'(^|\.)facebook\.com$', host) and re.match(r'^/tr/?$', u.path):
            p = dict(parse_qsl(u.query, keep_blank_values=True))
            b = body_of(req)
            if isinstance(b, dict):
                p.update({k: v for k, v in b.items() if isinstance(v, str)})
            if p.get('ev'):
                meta_ev.append(dict(event=p['ev'], ldu='LDU' in (p.get('dpo') or ''), event_id=bool(p.get('eid')), fbc=bool(p.get('fbc'))))
    out.update(sdk_loaded=sdk, sec_gpc_requests=gpc_hdr, tiktok_requests=tt_req, tiktok_events=tt_ev, tiktok_privacy_keys=sorted(privacy), meta_events=meta_ev)
    return out


def line(s):
    if s.get('error'):
        return '  ' + s['error']
    tt = s['tiktok_events']
    site_ev = [e for e in tt if not e['auto']]
    cb = sum(1 for e in tt if e['click_id'] == 'test')
    me = s['meta_events']
    rows = [
        '  url=%s' % s['url'][:110],
        '  browser: mobileUA=%s width=%s gpc(js)=%s requests=%s with Sec-GPC header=%s%s' % (s['mobile_ua'], s['width'], s['gpc_js'], s['requests'], s['sec_gpc_requests'], '  ** FIRST RESPONSE BLOCKED **' if s['blocked'] else ''),
        '  cookies: _ttp=%s ttclid=%s _fbp=%s' % ((s['ttp'] or '-')[:18], s['ttclid_cookie'] or '-', s['fbp']),
        '  TikTok: sdkLoaded=%s requests=%s events=%s | carrying the test click id %s/%s | site events with event_id %s/%s | privacy keys=%s' % (
            s['sdk_loaded'], s['tiktok_requests'], ','.join(e['event'] for e in tt) or '(none)', cb, len(tt),
            sum(e['event_id'] for e in site_ev), len(site_ev), s['tiktok_privacy_keys'] or 'none'),
        '  Meta:   events=%s | with LDU %s/%s | with event id %s/%s' % (','.join(e['event'] for e in me) or '(none)', sum(e['ldu'] for e in me), len(me), sum(e['event_id'] for e in me), len(me)),
    ]
    return '\n'.join(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--site')
    ap.add_argument('--root', default='us-conditions')
    ap.add_argument('--prefix', default='r3')
    a = ap.parse_args()
    root = a.root if os.path.isabs(a.root) else os.path.join(HERE, '..', '..', 'data', 'raw', 'captures', a.root)
    sites = [a.site] if a.site else sorted(d for d in os.listdir(root) if os.path.isdir(os.path.join(root, d))) if os.path.isdir(root) else []
    allsum = {}
    for site in sites:
        hars = sorted(glob.glob(os.path.join(root, site, a.prefix + '-*.har')), key=os.path.getmtime)
        if not hars:
            continue
        print('\n### %s (%d steps)' % (site, len(hars)))
        allsum[site] = []
        for h in hars:
            s = step_summary(h)
            allsum[site].append(s)
            print(' %s' % s['step'])
            print(line(s))
        ttps = {s.get('ttp') for s in allsum[site] if s.get('ttp')}
        print('  (distinct _ttp values across steps: %d; one per `start` is expected)' % len(ttps))
    if not allsum:
        print('no %s-* captures under %s' % (a.prefix, root))
        return 1
    if not a.site:
        json.dump(allsum, open(os.path.join(root, 'summary.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        with open(os.path.join(root, 'summary.md'), 'w', encoding='utf-8') as f:
            for site, steps in allsum.items():
                f.write('## %s\n\n' % site)
                for s in steps:
                    f.write('**%s**\n\n```\n%s\n```\n\n' % (s['step'], line(s)))
        print('\nwrote %s and summary.md' % os.path.join(root, 'summary.json'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
