#!/usr/bin/env python3
"""Recompute the key numbers quoted in the report from the raw captures and public-scan data.

Usage: python3 scripts/analyze/verify_claims.py [--json data/derived/evidence_index.json]
Reads data/raw/captures/us-funnel/<site>/*.har (US-IP captures), data/raw/captures/us-conditions/<site>/*.har (US-IP condition tests of 2026-12-23),
data/derived/urlscan_landing.json and the merged site matrix.
Prints one line per claim: id, value stated in the report, recomputed value, OK or DIFF.
"""
import base64, glob, json, os, re, sys
from collections import defaultdict
from urllib.parse import urlparse, parse_qsl

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'data', 'raw', 'captures', 'us-funnel')
EMPTY_SHA256 = 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'
DIRS = {'sephora': ['sephora'], 'crocs': ['crocs'], 'gymshark': ['gymshark'], 'fashionnova': ['fashionnova'],
        'samsung': ['samsung'], 'nike': ['nike'], 'statefarm': ['statefarm'], 'ulta': ['ulta', 'ulta.com'],
        'att': ['att.com'], 'verizon': ['verizon.com'], 'libertymutual': ['libertymutual.com'], 'uber': ['uber.com'],
        'capitalone': ['capitalone.com'], 'target': ['target.com'], 'apple': ['apple.com'], 'dollartree': ['dollartree.com'],
        'hellofresh': ['hellofresh']}
PIXEL_SITES = ['sephora', 'crocs', 'gymshark', 'fashionnova', 'samsung', 'nike', 'statefarm', 'ulta']
AUTO_EVENTS = {'LandingPageView', 'EngagedSession', 'EnrichAM', 'EnrichIpv6', 'Metadata', 'Click', 'Direct', 'Pf'}
PRIVACY_KEY = re.compile(r'consent|limited_data|(^|_)ldu($|_)|gpc|opt_?out|do_not_sell|privacy', re.I)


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


def har_files(site):
    fs = []
    for d in DIRS[site]:
        fs += sorted(glob.glob(os.path.join(OUT, d, '*.har')))
    return fs


def requests_of(site):
    for f in har_files(site):
        try:
            har = json.load(open(f, encoding='utf-8', errors='replace'))
        except Exception as e:
            print('  cannot read', f, e, file=sys.stderr)
            continue
        for en in har['log']['entries']:
            req = en['request']
            u = urlparse(req['url'])
            yield os.path.basename(f), u, dict(parse_qsl(u.query, keep_blank_values=True)), req


def tiktok_events(site):
    """Yield (file, endpoint path, event dict) for every TikTok payload."""
    for f, u, q, req in requests_of(site):
        if not re.search(r'(analytics(-ipv6)?\.tiktok\.com|tiktokw\.us|analytics\.tiktok\.us)$', u.hostname or ''):
            continue
        if not re.search(r'/api/v\d+/', u.path) and 'ipv6' not in u.path:
            continue
        b = body_of(req)
        items = b if isinstance(b, list) else [b]
        for it in items:
            if not isinstance(it, dict):
                continue
            batch = it.get('batch') if isinstance(it.get('batch'), list) else [it]
            for e in batch:
                if isinstance(e, dict):
                    yield f, u.path, e


def meta_events(site):
    for f, u, q, req in requests_of(site):
        if not re.search(r'(^|\.)facebook\.com$', u.hostname or '') or not re.match(r'^/tr/?$', u.path):
            continue
        b = body_of(req)
        p = dict(q)
        if isinstance(b, dict):
            p.update({k: v for k, v in b.items() if isinstance(v, str)})
        if p.get('ev'):
            yield f, p


def main():
    R = {}
    tt = {s: list(tiktok_events(s)) for s in PIXEL_SITES}

    ver = {s: sorted({str(v) for _, _, e in tt[s] for p, k, v in walk(e) if p.endswith('.library.version')}) for s in PIXEL_SITES}
    R['sdk_version'] = ver
    names = {s: {e.get('event') or e.get('action') for _, _, e in tt[s]} for s in PIXEL_SITES}
    R['auto_engaged'] = sum(1 for s in PIXEL_SITES if 'EngagedSession' in names[s])
    R['auto_lpv'] = sum(1 for s in PIXEL_SITES if 'LandingPageView' in names[s])
    R['metadata_sites'] = sorted(s for s in PIXEL_SITES if 'Metadata' in names[s])
    R['privacy_keys'] = {s: sorted({k for _, _, e in tt[s] for p, k, v in walk(e) if PRIVACY_KEY.search(k)}) for s in PIXEL_SITES}
    R['partner'] = {s: sorted({str(v) for _, _, e in tt[s] for p, k, v in walk(e) if k == 'partner' and isinstance(v, str) and v}) for s in PIXEL_SITES}

    eid = {}
    for s in PIXEL_SITES:
        site_ev = [(e.get('event'), bool(e.get('event_id'))) for _, path, e in tt[s]
                   if '/pixel' in path and '/act' not in path and '/inter' not in path and e.get('event') and e.get('event') not in AUTO_EVENTS]
        by = defaultdict(lambda: [0, 0])
        for n, has in site_ev:
            by[n][1] += 1
            by[n][0] += has
        eid[s] = dict(total=len(site_ev), with_id=sum(h for _, h in site_ev), by={k: f'{a}/{b}' for k, (a, b) in sorted(by.items())})
    R['tiktok_event_id'] = eid

    meta = {}
    for s in DIRS:
        ev = list(meta_events(s))
        if not ev:
            continue
        meta[s] = dict(total=len(ev), ldu=sum(1 for _, p in ev if 'LDU' in (p.get('dpo') or '')), eid=sum(1 for _, p in ev if p.get('eid')),
                       ext=sum(1 for _, p in ev if re.fullmatch(r'[0-9a-f]{64}', p.get('ud[external_id]') or '')))
    R['meta'] = meta

    g = [e for _, _, e in tt['gymshark']]
    flagged = lambda e: any(k == 'raw_email' and isinstance(v, dict) and v.get('label') == 'valid' and 'domain_typo' in (v.get('abnormal_types') or [])
                            for p, k, v in walk(e))
    R['gymshark_valid_all'] = sum(1 for _, _, e in tt['gymshark'] if flagged(e))
    R['gymshark_valid_pixel'] = sum(1 for _, path, e in tt['gymshark'] if path.endswith('/pixel') and flagged(e))
    idk = ('email', 'phone_number', 'external_id', 'sha256_email', 'sha256_phone_number')
    R['sephora_us_ids'] = sum(1 for _, path, e in tt['sephora'] if path.endswith('/pixel') and e.get('event') not in AUTO_EVENTS
                              and any(((e.get('context') or {}).get('user') or {}).get(k) for k in idk))
    R['sephora_local_empty_hash'] = local_empty_hash()
    dl, pv = set(), set()
    for f, path, e in tt['crocs']:
        if 'monitor' in path and 'ga_data_detected' in json.dumps(e):
            dl.add(f)
        if e.get('event') == 'Pageview':
            pv.add(f)
    R['crocs_datalayer_loads'], R['crocs_pageview_loads'] = len(dl), len(pv)
    R['load_times'] = {s: sdk_load_times(s) for s in ('crocs', 'statefarm')}

    sys.path.insert(0, os.path.join(ROOT, 'report'))
    from merge import merged_sites, coverage
    S = merged_sites()
    cov = {r['key']: (r['n'], r['total']) for r in coverage(S)}
    top = [s for s in S if s['rank']]
    R['coverage'] = {k: cov[k] for k in ('tiktok', 'meta', 'google')}
    R['top25'] = (sum(1 for s in top if s['scan'] == 'full' and s['tiktok'] == 'present'), sum(1 for s in top if s['scan'] == 'full'), len(top))
    L = json.load(open(os.path.join(ROOT, 'data', 'derived', 'urlscan_landing.json')))
    R['urlscan'] = {k: (v['scans'], v['with_tt']) for k, v in L['brands'].items()}
    R['ttclid'] = (L['ttclid']['all']['total'], L['ttclid']['with_tt']['total'])
    R['r3'] = r3_stats()
    return R


def sdk_load_times(site):
    out = []
    for f, path, e in tiktok_events(site):
        if 'monitor' not in path:
            continue
        for p, k, v in walk(e):
            if k == 'time_to_navigation_start' and isinstance(v, (int, float)):
                out.append((f, round(v / 1000.0, 1)))
    return sorted({v for _, v in set(out)}, reverse=True)


def local_empty_hash():
    steps = []
    for f in sorted(glob.glob(os.path.join(ROOT, 'data', 'raw', 'captures', 'local-calls', 'sephora', '*.calls.json'))):
        if EMPTY_SHA256 in open(f, encoding='utf-8', errors='replace').read():
            steps.append(os.path.basename(f).replace('.calls.json', ''))
    return steps


# ---------- US-IP condition tests of 2026-12-23 (data/raw/captures/us-conditions) ----------
R3 = os.path.join(ROOT, 'data', 'raw', 'captures', 'us-conditions')
TEST_CLICK_ID = 'E.C.P.TESTCLICKID123'
R3_SITES = ['sephora', 'crocs', 'gymshark', 'fashionnova', 'samsung', 'nike', 'statefarm', 'ulta']
GPC_SITES = ['sephora', 'gymshark', 'samsung', 'crocs', 'statefarm', 'ulta']
TT_HOST = re.compile(r'(^|\.)(tiktok\.com|tiktokw\.us|tiktok\.us|tiktokcdn\.com|tiktokcdn-us\.com|ttwstatic\.com)$')


def _ts(s):
    from datetime import datetime
    s = s.rstrip('Z')
    if '.' in s:
        a, b = s.split('.')
        s = a + '.' + b[:6]
    return datetime.fromisoformat(s).timestamp()


def r3_step(site, step):
    """One capture of the condition tests: browser mode, cookies, TikTok and Meta events, timing."""
    f = os.path.join(R3, site, step + '.har')
    if not os.path.exists(f):
        return None
    try:
        st = json.load(open(f[:-4] + '.state.json', encoding='utf-8', errors='replace'))
        while isinstance(st, str):
            st = json.loads(st)
    except Exception:
        st = {}
    ents = json.load(open(f, encoding='utf-8', errors='replace'))['log']['entries']
    o = dict(n=len(ents), first=ents[0]['response'].get('status') if ents else None, mobile='iPhone' in (st.get('ua') or ''), vw=st.get('vw'),
             gpc=bool((st.get('globals') or {}).get('gpc')), cookies=st.get('adCookies') or {}, cookie_names=st.get('cookieNames') or [],
             gpc_hdr=0, tt_req=0, tt=[], meta=[], privacy=set(), clicks=[], receipts=[], t_tt=None, t_meta=None)
    t0 = _ts(ents[0]['startedDateTime']) if ents else 0
    for en in ents:
        req = en['request']
        u = urlparse(req['url'])
        host = u.hostname or ''
        if any(h.get('name', '').lower() == 'sec-gpc' for h in req.get('headers') or []):
            o['gpc_hdr'] += 1
        if TT_HOST.search(host):
            o['tt_req'] += 1
            if not re.search(r'/api/v\d+/', u.path):
                continue
            b = body_of(req)
            for it in (b if isinstance(b, list) else [b]):
                if not isinstance(it, dict):
                    continue
                for e in (it.get('batch') if isinstance(it.get('batch'), list) else [it]):
                    if not isinstance(e, dict):
                        continue
                    o['privacy'] |= {k for _, k, _ in walk(e) if PRIVACY_KEY.search(k)}
                    name = e.get('event') or e.get('action')
                    if not name or not re.search(r'/pixel(/act)?/?$', u.path):
                        continue
                    cb = ((e.get('context') or {}).get('ad') or {}).get('callback') or ''
                    o['tt'].append(dict(ev=name, test=cb.startswith(TEST_CLICK_ID), cb=bool(cb), eid=bool(e.get('event_id'))))
                    if re.search(r'/pixel/?$', u.path) and o['t_tt'] is None:
                        o['t_tt'] = _ts(en['startedDateTime']) - t0
                    if name == 'Click':
                        el = (e.get('auto_collected_properties') or {}).get('trigger_element') or {}
                        if el.get('inner_text'):
                            o['clicks'].append(el['inner_text'])
        elif re.search(r'(^|\.)facebook\.com$', host) and re.match(r'^/tr/?$', u.path):
            p = dict(parse_qsl(u.query, keep_blank_values=True))
            b = body_of(req)
            if isinstance(b, dict):
                p.update({k: v for k, v in b.items() if isinstance(v, str)})
            if p.get('ev'):
                o['meta'].append(dict(ev=p['ev'], ldu='LDU' in (p.get('dpo') or ''), eid=bool(p.get('eid'))))
                if o['t_meta'] is None:
                    o['t_meta'] = _ts(en['startedDateTime']) - t0
        elif host == 'privacyportal.onetrust.com' and 'consentreceipts' in u.path and req['method'] == 'POST':
            b = body_of(req)
            if isinstance(b, dict):
                o['receipts'].append(sorted(p.get('TransactionType') for p in b.get('purposes') or []))
    return o


def r3_all():
    out = {}
    for s in R3_SITES:
        steps = sorted(glob.glob(os.path.join(R3, s, 'r3-*.har')), key=os.path.getmtime)
        out[s] = {os.path.basename(f)[:-4]: r3_step(s, os.path.basename(f)[:-4]) for f in steps}
    return out


def r3_stats():
    A = r3_all()
    names = lambda o: ' '.join(e['ev'] for e in o['tt']) or 'none'
    site_ev = lambda o: ' '.join(e['ev'] for e in o['tt'] if e['ev'] not in AUTO_EVENTS) or 'none'
    mnames = lambda o: ' '.join(sorted({m['ev'] for m in o['meta']})) or 'none'
    med = lambda v: sorted(v)[len(v) // 2] if len(v) % 2 else sum(sorted(v)[len(v) // 2 - 1:len(v) // 2 + 1]) / 2
    R = dict(captures=sum(len(v) for v in A.values()))
    # Test A: mobile user agent plus ad-click parameters
    land = [e for s in R3_SITES for k in ('r3-m-1-land', 'r3-m-1b-accept') if A[s].get(k) for e in A[s][k]['tt']]
    deep = [e for s in R3_SITES for e in A[s]['r3-m-2-deep']['tt']]
    R['a_land'] = (sum(e['test'] for e in land), len(land))
    R['a_deep'] = (sum(e['test'] for e in deep), len(deep))
    R['a_cookies'] = sum(1 for s in R3_SITES if A[s]['r3-m-2-deep']['cookies'].get('_ttp') and A[s]['r3-m-2-deep']['cookies'].get('ttclid'))
    R['a_same_ttp'] = sum(1 for s in R3_SITES if A[s]['r3-m-2-deep']['cookies'].get('_ttp') == (A[s].get('r3-m-1b-accept') or A[s]['r3-m-1-land'])['cookies'].get('_ttp'))
    R['a_mode'] = sum(1 for s in R3_SITES for k, o in A[s].items() if k.startswith('r3-m-') and o['mobile'] and o['vw'] == 390), sum(1 for s in R3_SITES for k in A[s] if k.startswith('r3-m-'))
    R['a_other_cb'] = sum(e['cb'] for s in R3_SITES for k, o in A[s].items() if not k.startswith('r3-m-') for e in o['tt'])
    R['a_by_site'] = {s: (names(A[s].get('r3-m-1b-accept') or A[s]['r3-m-1-land']), names(A[s]['r3-m-2-deep'])) for s in R3_SITES}
    # Test B2: GPC on
    g = [(s, k, A[s][k]) for s in GPC_SITES for k in ('r3-gpc-1-land', 'r3-gpc-2-deep')]
    R['gpc_valid'] = sum(1 for _, _, o in g if o['gpc'] and o['gpc_hdr'] > 0), len(g)
    R['gpc_blocked'] = [f'{s} {k[7:]}' for s, k, o in g if o['first'] in (401, 403, 429, 503)]
    R['gpc_tt_req'] = sum(o['tt_req'] for _, _, o in g)
    R['gpc_meta'] = [f"{s} {m['ev']}{' LDU' if m['ldu'] else ' no LDU'}" for s, _, o in g for m in o['meta']]
    R['gpc_cookies'] = {s: sorted(n for n in A[s]['r3-gpc-1-land']['cookie_names'] if re.search(r'gpc|ENSIGHTEN_PRIVACY', n)) for s in GPC_SITES}
    R['ctl_tt'] = {s: len(A[s]['r3-rej-1-land']['tt']) for s in GPC_SITES}
    # Test B1: reject or opt out
    R['rej'] = {s: (sum(A[s][k]['tt_req'] for k in ('r3-rej-2-after', 'r3-rej-3-deep')), sum(len(A[s][k]['meta']) for k in ('r3-rej-2-after', 'r3-rej-3-deep'))) for s in ('gymshark', 'samsung')}
    u = A['ulta']
    R['ulta_receipts'] = u['r3-rej-2b-confirm']['receipts']
    R['ulta_after'] = (names(u['r3-rej-3-deep']), ' '.join(f"{m['ev']}{' LDU' if m['ldu'] else ' no LDU'}" for m in u['r3-rej-3-deep']['meta']))
    R['optout_clicks'] = {s: A[s][k]['clicks'] for s, k in (('ulta', 'r3-rej-2b-confirm'), ('sephora', 'r3-rej-2a-open'), ('statefarm', 'r3-rej-2a-open'))}
    # Test C: three repeat loads
    rep = {}
    for s in ('nike', 'statefarm', 'ulta', 'samsung'):
        first = 'r3-rep%d-1b-accept' if s == 'samsung' else 'r3-rep%d-1-home'
        homes = {names(A[s][first % n]) for n in (1, 2, 3)}
        deeps = {site_ev(A[s]['r3-rep%d-2-deep' % n]) + ' | Meta ' + mnames(A[s]['r3-rep%d-2-deep' % n]) for n in (1, 2, 3)}
        rep[s] = (sorted(homes), sorted(deeps))
    R['rep'] = rep
    R['deep_cmp'] = {s: (site_ev(A[s]['r3-m-2-deep']), mnames(A[s]['r3-m-2-deep'])) for s in R3_SITES}
    # Timing of the first event of each vendor on full page loads without GPC.
    # Sephora's r3-m-2-deep was reached by an in-page click, so it has no navigation start to measure from.
    pairs = [(s, k, o['t_tt'], o['t_meta']) for s in R3_SITES for k, o in A[s].items()
             if re.search(r'-(land|home|deep)$', k) and not o['gpc'] and (s, k) != ('sephora', 'r3-m-2-deep') and o['t_tt'] is not None and o['t_meta'] is not None]
    R['timing'] = (len(pairs), round(med([p[2] for p in pairs]), 1), round(med([p[3] for p in pairs]), 1))
    late = [(s, k[3:], round(a - b, 1)) for s, k, a, b in pairs if a - b >= 3]
    R['timing_late'] = (len(late), sorted({s for s, _, _ in late}), late)
    R['timing_meta_late'] = sum(1 for s, k, a, b in pairs if b - a >= 3)
    # Privacy keys and Meta data-processing options
    ev_all = [(s, e) for s in R3_SITES for o in A[s].values() for e in o['tt']]
    R['r3_events'] = len(ev_all)
    R['r3_privacy_sites'] = sum(1 for s in R3_SITES if any(o['privacy'] for o in A[s].values()))
    R['r3_ldu'] = {s: (sum(m['ldu'] for o in A[s].values() for m in o['meta']), sum(len(o['meta']) for o in A[s].values())) for s in R3_SITES}
    return R


def claims(R):
    m, t, u = R['meta'], R['tiktok_event_id'], R['urlscan']
    frac = lambda d, k: f"{d[k]}/{d['total']}"
    C = []
    add = lambda cid, stated, got, src, how: C.append(dict(id=cid, stated=stated, got=got, ok=(stated == got), src=src, how=how))
    HAR = 'data/raw/captures/us-funnel/<site>/*.har'
    add('E01', '2.2.1 x8', ' '.join(sorted({v for s in R['sdk_version'].values() for v in s})) + f" x{sum(1 for s in R['sdk_version'].values() if s)}", HAR, 'context.library.version in every TikTok payload')
    add('E02', '8/8, 8/8', f"{R['auto_engaged']}/8, {R['auto_lpv']}/8", HAR, 'sites whose TikTok payloads include EngagedSession, LandingPageView')
    add('E03', 'crocs gymshark samsung sephora statefarm ulta', ' '.join(R['metadata_sites']), HAR, 'sites with a Metadata action on /api/v2/pixel/act')
    add('E04', '0/8', f"{sum(1 for v in R['privacy_keys'].values() if v)}/8", HAR, 'any key matching consent, limited_data, ldu, gpc, opt_out, privacy in TikTok payloads')
    add('E05', 'sephora 9/9, samsung 10/10, statefarm 2/4, att 3/3, crocs 0/13', ', '.join(f"{s} {frac(m[s], 'ldu')}" for s in ('sephora', 'samsung', 'statefarm', 'att', 'crocs')), HAR, 'facebook.com/tr events whose dpo parameter contains LDU')
    add('E06', 'sephora 9/9, crocs 13/13, fashionnova 6/6, nike 3/3, samsung 8/10, ulta 3/3, statefarm 2/4, att 3/3, gymshark 11/40',
        ', '.join(f"{s} {frac(m[s], 'eid')}" for s in ('sephora', 'crocs', 'fashionnova', 'nike', 'samsung', 'ulta', 'statefarm', 'att', 'gymshark')), HAR, 'facebook.com/tr events with an eid parameter')
    add('E07', 'sephora 5/8, crocs 11/11, fashionnova 4/4, nike 1/3, gymshark 0/12, samsung 0/2, statefarm 0/2, ulta 0/3',
        ', '.join(f"{s} {t[s]['with_id']}/{t[s]['total']}" for s in ('sephora', 'crocs', 'fashionnova', 'nike', 'gymshark', 'samsung', 'statefarm', 'ulta')), HAR, 'site-configured TikTok events (SDK-generated ones excluded) with event_id')
    add('E08', '22 (10 on the event endpoint)', f"{R['gymshark_valid_all']} ({R['gymshark_valid_pixel']} on the event endpoint)", 'data/raw/captures/us-funnel/gymshark/*.har', 'TikTok payloads whose raw_email diagnostic label is valid with a domain_typo flag')
    add('E09', 's4-pdp s5-add-to-cart s6-cart s7-checkout-start', ' '.join(R['sephora_local_empty_hash']), 'data/raw/captures/local-calls/sephora/*.calls.json', 'logged ttq.identify calls whose external_id equals SHA-256 of the empty string')
    add('E10', '0 identifiers in 8 events', f"{R['sephora_us_ids']} identifiers in {t['sephora']['total']} events", 'data/raw/captures/us-funnel/sephora/*.har', 'email, phone or external_id in context.user of site events (US captures)')
    add('E11', '7/7', f"{R['crocs_datalayer_loads']}/{R['crocs_pageview_loads']}", 'data/raw/captures/us-funnel/crocs/*.har', 'captures with a ga_data_detected monitor message, out of captures with a TikTok Pageview')
    add('E12', 'crocs Tealium, ulta Tealium, fashionnova Blotout', ', '.join(f"{s} {' '.join(R['partner'][s])}" for s in ('crocs', 'ulta', 'fashionnova') if R['partner'][s]), HAR, 'partner field in TikTok payloads')
    add('E13', 'crocs 13, fashionnova 6, att 3, verizon 8', ', '.join(f"{s} {m[s]['ext']}" for s in ('crocs', 'fashionnova', 'att', 'verizon')), HAR, 'facebook.com/tr events with a 64-hex ud[external_id]')
    lt = R['load_times']['crocs']
    add('E14', 'crocs 7 loads 13.2 to 54.1 median 42.3, statefarm 37.7', f"crocs {len(lt)} loads {lt[-1]} to {lt[0]} median {lt[len(lt) // 2]}, statefarm {' '.join(map(str, R['load_times']['statefarm'][:1]))}", HAR, 'time_to_navigation_start in /api/v2/monitor, seconds, one value per capture')
    add('E15', 'tiktok 9/24, meta 13/24, google 15/24', ', '.join(f"{k} {v[0]}/{v[1]}" for k, v in R['coverage'].items()), 'report/merge.py', 'sites with the vendor among completely scanned sites')
    add('E16', '3/17 of 22', f"{R['top25'][0]}/{R['top25'][1]} of {R['top25'][2]}", 'report/merge.py', 'top-25 sites with a captured TikTok pixel among completely scanned top-25 sites')
    add('E17', 'adobe 672/3538, doordash 136/229, samsung 90/715, disneyplus 11/78, walmart 0/205, target 0/161, verizon 0/155, capitalone 0/146',
        ', '.join(f"{k} {u[k][1]}/{u[k][0]}" for k in ('adobe', 'doordash', 'samsung', 'disneyplus', 'walmart', 'target', 'verizon', 'capitalone')), 'data/derived/urlscan_landing.json', 'urlscan.io search API, last 365 days, page.apexDomain')
    add('E18', '24/106', f"{R['ttclid'][1]}/{R['ttclid'][0]}", 'data/derived/urlscan_landing.json', 'urlscan.io pages with ttclid in the URL, last 365 days, with a TikTok request')
    r3 = R['r3']
    R3H = 'data/raw/captures/us-conditions/<site>/*.har'
    add('E19', 'landing 27/27, next page 25/25, cookies 8/8, mode 18/18',
        f"landing {r3['a_land'][0]}/{r3['a_land'][1]}, next page {r3['a_deep'][0]}/{r3['a_deep'][1]}, cookies {r3['a_cookies']}/8, mode {r3['a_mode'][0]}/{r3['a_mode'][1]}", R3H,
        'TikTok events whose context.ad.callback starts with the test click id; _ttp and ttclid cookies after the second step; iPhone user agent and 390 px viewport in every r3-m step')
    add('E20', 'valid 12/12, blocked: sephora 2-deep, TikTok requests 0, Meta: gymshark ViewContent no LDU',
        f"valid {r3['gpc_valid'][0]}/{r3['gpc_valid'][1]}, blocked: {' '.join(r3['gpc_blocked'])}, TikTok requests {r3['gpc_tt_req']}, Meta: {'; '.join(r3['gpc_meta'])}", R3H,
        'r3-gpc captures with navigator.globalPrivacyControl true and Sec-GPC request headers; requests to TikTok hosts; facebook.com/tr events')
    add('E21', 'sephora 4, crocs 5, statefarm 5, ulta 4, gymshark 0, samsung 0', ', '.join(f"{s} {r3['ctl_tt'][s]}" for s in ('sephora', 'crocs', 'statefarm', 'ulta', 'gymshark', 'samsung')), R3H,
        'TikTok events on the same landing page without GPC and before any consent click (r3-rej-1-land)')
    add('E22', 'gymshark 0 TikTok requests 0 Meta events, samsung 0 TikTok requests 0 Meta events; ulta 2 receipts with 2 OPT_OUT each, then TikTok Pageview Metadata, Meta PageView no LDU',
        ', '.join(f"{s} {r3['rej'][s][0]} TikTok requests {r3['rej'][s][1]} Meta events" for s in ('gymshark', 'samsung'))
        + f"; ulta {len(r3['ulta_receipts'])} receipts with {' and '.join(sorted({str(x.count('OPT_OUT')) for x in r3['ulta_receipts']}))} OPT_OUT each, then TikTok {r3['ulta_after'][0]}, Meta {r3['ulta_after'][1]}", R3H,
        'captures after the reject click and on the next page; OneTrust consent receipts posted during the Ulta opt-out; events on the next page')
    add('E23', 'nike 1/1: Pageview ViewContent | Meta PageView ViewContent; statefarm 1/1: Pageview | Meta PageView; ulta 1/1: Pageview | Meta PageView; samsung 1/1: Pageview | Meta Lead PageView ViewContent',
        '; '.join(f"{s} {len(r3['rep'][s][0])}/{len(r3['rep'][s][1])}: {r3['rep'][s][1][0]}" for s in ('nike', 'statefarm', 'ulta', 'samsung')), R3H,
        'distinct TikTok event lists over three fresh sessions (first page / second page), and the site-configured TikTok events against Meta events on the second page')
    t = r3['timing']
    add('E24', '38 loads, TikTok median 41.8, Meta median 39.9, TikTok 3 s or more later in 13, Meta in 0',
        f"{t[0]} loads, TikTok median {t[1]}, Meta median {t[2]}, TikTok 3 s or more later in {r3['timing_late'][0]}, Meta in {r3['timing_meta_late']}", R3H,
        'seconds from the first request of the capture to the first TikTok /pixel event and the first Meta /tr event, full page loads without GPC')
    add('E25', 'ulta: Reject Non-Functional; Confirm My Choices | sephora: Your Privacy Choices | statefarm: Do Not Sell or Share My PersonalInformation',
        ' | '.join(f"{s}: {'; '.join(r3['optout_clicks'][s])}" for s in ('ulta', 'sephora', 'statefarm')), R3H,
        'inner_text of the element in automatic Click events sent to TikTok while the opt-out controls were clicked')
    add('E26', '0/8 sites, 152 events', f"{r3['r3_privacy_sites']}/8 sites, {r3['r3_events']} events", R3H,
        'any key matching consent, limited_data, ldu, gpc, opt_out, privacy in the TikTok payloads of the condition tests')
    return C


if __name__ == '__main__':
    R = main()
    if '--raw' in sys.argv:
        print(json.dumps(R, ensure_ascii=False, indent=1, default=list))
        sys.exit(0)
    C = claims(R)
    for c in C:
        print(f"{c['id']} {'OK  ' if c['ok'] else 'DIFF'} stated: {c['stated']}\n          got:    {c['got']}")
    bad = [c['id'] for c in C if not c['ok']]
    print(f"{len(C) - len(bad)}/{len(C)} claims reproduced" + (f"; DIFF: {' '.join(bad)}" if bad else ''))
    if '--json' in sys.argv:
        p = sys.argv[sys.argv.index('--json') + 1]
        json.dump(C, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('wrote', p)
    sys.exit(1 if bad else 0)
