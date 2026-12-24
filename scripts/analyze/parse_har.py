#!/usr/bin/env python3
"""Extract ad-vendor events from a HAR file.

Usage: python3 parse_har.py <file.har> [--json out.json] [--raw-tiktok] [--ttclid-expected]
  --ttclid-expected  the session landed with a ttclid earlier, so flag TikTok events that carry no click ID
Prints one row per vendor event and a list of TikTok data-quality flags.
"""
import json, re, sys, base64
from urllib.parse import urlparse, parse_qsl, unquote

EMPTY_SHA256 = 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'
LEGACY = {'CompletePayment': 'Purchase', 'SubmitForm': 'Lead', 'ClickButton': '(sunset 2027)', 'PlaceAnOrder': '(sunset 2027)'}
COMMERCE = {'ViewContent', 'AddToCart', 'AddToWishlist', 'InitiateCheckout', 'AddPaymentInfo', 'Purchase', 'CompletePayment', 'PlaceAnOrder'}

VENDORS = [
    ('tiktok', r'(^|\.)(analytics(-ipv6)?\.tiktok\.com|tiktokw\.us|analytics\.tiktok\.us)$', r'/api/v\d+/(pixel|track|event)'),
    ('meta', r'(^|\.)facebook\.com$', r'^/tr/?$'),
    ('snap', r'^tr\.snapchat\.com$', r'^/(p|cm/p)'),
    ('pinterest', r'^ct\.pinterest\.com$', r'^/(v3|user)'),
    ('reddit', r'(^|\.)(alb\.reddit\.com|pixel-config\.reddit\.com|conversions-config\.reddit\.com)$', r''),
    ('google_ads', r'(googleadservices\.com|googleads\.g\.doubleclick\.net)$', r'/pagead/(conversion|viewthroughconversion|1p-conversion)'),
    ('google_ads', r'(^|\.)google\.com$', r'^/(rmkt/collect|ccm/collect|pagead/1p-)'),
    ('floodlight', r'(fls\.doubleclick\.net|ad\.doubleclick\.net)$', r'/activity'),
    ('ga4', r'.*', r'/g/collect$'),
    ('microsoft', r'^bat\.bing\.com$', r'^/action'),
    ('x', r'(analytics\.twitter\.com|t\.co)$', r'/i/adsct|/1/i/adsct'),
    ('linkedin', r'px\.ads\.linkedin\.com$', r''),
    ('ttd', r'adsrvr\.org$', r''),
    ('criteo', r'criteo\.(com|net)$', r'/(event|sid|syncframe|dis)'),
    ('amazon_ads', r'amazon-adsystem\.com$', r''),
]

def body_of(req):
    pd = req.get('postData') or {}
    txt = pd.get('text')
    if txt is None and pd.get('params'):
        return {p['name']: p.get('value', '') for p in pd['params']}
    if not txt:
        return None
    if pd.get('encoding') == 'base64':
        try: txt = base64.b64decode(txt).decode('utf-8', 'replace')
        except Exception: pass
    t = txt.strip()
    if t[:1] in '{[':
        try: return json.loads(t)
        except Exception: pass
    if '=' in t and not t.startswith('<'):
        d = dict(parse_qsl(t, keep_blank_values=True))
        if d: return d
    return t[:4000]

def find(obj, key):
    """First value for key anywhere in a nested structure."""
    if isinstance(obj, dict):
        if key in obj: return obj[key]
        for v in obj.values():
            r = find(v, key)
            if r is not None: return r
    elif isinstance(obj, list):
        for v in obj:
            r = find(v, key)
            if r is not None: return r
    return None

def short(v, n=70):
    s = v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)
    return s if len(s) <= n else s[:n] + '…'

def tiktok_rows(url, q, body, landing_has_ttclid):
    rows = []
    items = body if isinstance(body, list) else [body]
    for b in items:
        if not isinstance(b, dict): continue
        batch = b.get('batch') or b.get('data') if isinstance(b.get('batch') or b.get('data'), list) else [b]
        for e in batch:
            if not isinstance(e, dict): continue
            ev = e.get('event') or find(e, 'event') or find(e, 'action') or '?'
            ctx = e.get('context') or {}
            user = ctx.get('user') or find(e, 'user') or {}
            props = e.get('properties') or {}
            ad = ctx.get('ad') or {}
            flags = []
            eid = e.get('event_id')
            in_props = isinstance(props, dict) and props.get('event_id')
            if not eid and in_props: flags.append('event_id only inside properties'); eid = f'(props) {in_props}'
            elif not eid: flags.append('no event_id')
            elif in_props: flags.append('event_id also inside properties')
            if ev in LEGACY: flags.append(f'legacy name -> {LEGACY[ev]}')
            if isinstance(user, dict):
                for k, v in user.items():
                    if v == EMPTY_SHA256: flags.append(f'user.{k} = sha256("")')
                    if k in ('email', 'phone_number') and isinstance(v, str) and v and not re.fullmatch(r'[0-9a-f]{64}', v):
                        flags.append(f'user.{k} not a sha256 hex')
                idkeys = [k for k, v in user.items() if v and k in ('email', 'phone_number', 'external_id', 'sha256_email', 'sha256_phone_number')]
                if not idkeys: flags.append('no advanced-matching identifiers')
            callback = ad.get('callback') if isinstance(ad, dict) else None
            if landing_has_ttclid and not callback and not find(e, 'ttclid'): flags.append('ttclid not attached')
            if ev in COMMERCE and isinstance(props, dict):
                if not (props.get('contents') or props.get('content_id') or props.get('content_ids')): flags.append('no contents/content_id')
                if ev in ('AddToCart', 'InitiateCheckout', 'Purchase', 'CompletePayment', 'PlaceAnOrder'):
                    if props.get('value') in (None, '', 0, '0', '0.00'): flags.append('value missing or zero')
                    if not props.get('currency'): flags.append('currency missing')
            rows.append({'vendor': 'tiktok', 'event': ev, 'account': (ctx.get('pixel') or {}).get('code') or q.get('sdkid') or find(e, 'pixel_code'),
                         'event_id': eid, 'user_keys': sorted(user.keys()) if isinstance(user, dict) else None,
                         'click_id': callback, 'params': props, 'flags': flags, 'raw': e})
    return rows

def generic_row(vendor, u, q, body):
    b = body if isinstance(body, dict) else {}
    g = lambda *ks: next((x for x in (q.get(k) or b.get(k) for k in ks) if x), None)
    r = {'vendor': vendor, 'event': None, 'account': None, 'event_id': None, 'user_keys': None, 'click_id': None, 'params': {}, 'flags': []}
    allp = {**q, **{k: v for k, v in b.items() if isinstance(v, (str, int, float))}}
    if vendor == 'meta':
        r.update(event=g('ev'), account=g('id'), event_id=g('eid'), click_id=g('fbc'))
        r['user_keys'] = sorted(k for k in allp if k.startswith('ud[') or k == 'udff[em]' or k.startswith('udff['))
        r['params'] = {k: allp[k] for k in allp if k.startswith('cd[')}
    elif vendor == 'snap':
        r.update(event=g('ev', 'event', 'e_et'), account=g('pid', 'p_id'), event_id=g('cdid', 'client_dedup_id', 'e_cdid'))
        r['user_keys'] = sorted(k for k in allp if k.startswith('u_'))
        r['params'] = {k: allp[k] for k in allp if k.startswith('e_')}
    elif vendor == 'pinterest':
        r.update(event=g('event'), account=g('tid'), event_id=find(_j(g('ed')), 'event_id'))
        r['user_keys'] = sorted((_j(g('pd')) or {}).keys()) if isinstance(_j(g('pd')), dict) else None
        r['params'] = _j(g('ed')) or {}
    elif vendor == 'reddit':
        r.update(event=g('event'), account=g('id', 'a2'), event_id=g('m.conversionId', 'conversionId', 'uuid'))
        r['params'] = {k: allp[k] for k in allp if k.startswith('m.')}
    elif vendor == 'google_ads':
        m = re.search(r'/(\d{6,})/?', u.path)
        r.update(event=g('en') or ('conversion' if '/conversion/' in u.path else 'remarketing'), account=m.group(1) if m else g('tid'), event_id=g('oid'))
        r['params'] = {k: allp[k] for k in ('label', 'value', 'currency_code', 'data', 'em', 'ecsid') if k in allp}
        if 'em' in allp: r['user_keys'] = ['em']
    elif vendor == 'floodlight':
        d = dict(p.split('=', 1) for p in u.path.split(';')[1:] if '=' in p)
        r.update(event=f"{d.get('type')}/{d.get('cat')}", account=d.get('src'), event_id=d.get('ord'))
    elif vendor == 'ga4':
        r.update(event=g('en'), account=g('tid'))
        if isinstance(body, str):
            ens = re.findall(r'(?:^|[&\n])en=([^&\n]+)', body)
            if ens: r['event'] = ','.join(ens[:8])
    elif vendor == 'microsoft':
        r.update(event=g('ea') or g('evt'), account=g('ti'), click_id=g('msclkid'))
        r['params'] = {k: allp[k] for k in ('gv', 'gc', 'ec', 'el', 'pagetype', 'prodid') if k in allp}
    else:
        r.update(event=g('event', 'ev', 'e', 'txn_id') or u.path[:40], account=g('adv', 'pid', 'a', 'id', 'p'))
    return r

def _j(s):
    if not s: return None
    try: return json.loads(s)
    except Exception:
        try: return json.loads(unquote(s))
        except Exception: return None

def main():
    if len(sys.argv) < 2: sys.exit(__doc__)
    har = json.load(open(sys.argv[1]))
    entries = har['log']['entries']
    landing = next((e['request']['url'] for e in entries if (e.get('response', {}).get('content', {}).get('mimeType') or '').startswith('text/html')), entries[0]['request']['url'] if entries else '')
    has_ttclid = 'ttclid=' in landing or '--ttclid-expected' in sys.argv
    rows = []
    for e in entries:
        req = e['request']; u = urlparse(req['url'])
        if req.get('method') == 'OPTIONS': continue
        for vendor, hp, pp in VENDORS:
            if re.search(hp, u.hostname or '') and (not pp or re.search(pp, u.path)):
                q = dict(parse_qsl(u.query, keep_blank_values=True)); body = body_of(req)
                new = tiktok_rows(req['url'], q, body, has_ttclid) if vendor == 'tiktok' and body is not None else [generic_row(vendor, u, q, body)]
                for r in new:
                    r['time'] = e.get('startedDateTime', '')[11:23]; r['status'] = e.get('response', {}).get('status'); r['url'] = req['url'][:200]; r['method'] = req.get('method')
                    r['has_body'] = body is not None
                rows += new
                break
    print(f'HAR: {sys.argv[1]}  entries={len(entries)}  landing={landing[:120]}  landing_has_ttclid={has_ttclid}')
    tt_hosts = sorted({urlparse(e['request']['url']).hostname for e in entries if 'tiktok' in (urlparse(e['request']['url']).hostname or '')})
    print('TikTok hosts contacted:', tt_hosts or 'NONE')
    sdk = [e for e in entries if re.search(r'tiktok\.com/i18n/pixel/(events|static|sdk)', e['request']['url'])]
    print('TikTok SDK requests:', [(urlparse(e['request']['url']).path[-40:], e.get('response', {}).get('status')) for e in sdk][:6])
    print(f"\n{'time':12} {'vendor':10} {'event':28} {'account':22} {'st':>3} {'event_id':26} user_keys / params")
    seen = {}
    for r in rows:
        key = (r['vendor'], str(r['event']), str(r['account']), str(r['event_id']))
        seen[key] = seen.get(key, 0) + 1
        r['_dup'] = seen[key] > 1 and r['vendor'] != 'tiktok'
    for r in rows:
        if r['vendor'] in ('ttd', 'criteo', 'amazon_ads', 'linkedin') or r['_dup']: continue
        print(f"{r['time']:12} {r['vendor']:10} {short(str(r['event']), 28):28} {short(str(r['account']), 22):22} {str(r['status']):>3} {short(str(r['event_id']), 26):26} {short(r['user_keys'] or '', 60)} | {short(r['params'] or '', 110)}")
    print('(repeat requests with the same vendor/event/account/event_id are collapsed; status 0 = no response recorded, e.g. blocked, aborted or a beacon)')
    from collections import Counter
    print('\nRequests per vendor:', dict(Counter(r['vendor'] for r in rows)))
    tt = [r for r in rows if r['vendor'] == 'tiktok']
    print(f'\nTikTok events: {len(tt)}')
    for r in tt:
        print(f"  {r['event']:22} pixel={r['account']} event_id={r['event_id']} click_id={'yes' if r['click_id'] else 'no'} user_keys={r['user_keys']}")
        for f in r['flags']: print('     FLAG:', f)
        if '--raw-tiktok' in sys.argv: print('     RAW:', json.dumps(r.get('raw'), ensure_ascii=False)[:3000])
    if not tt:
        print('  none parsed. If TikTok hosts were contacted above, inspect those requests by hand: the payload format may differ from what this parser expects.')
    if '--json' in sys.argv:
        out = sys.argv[sys.argv.index('--json') + 1]
        json.dump(rows, open(out, 'w'), ensure_ascii=False, indent=1)
        print('wrote', out)

if __name__ == '__main__':
    main()
