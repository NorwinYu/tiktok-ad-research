"""Merge the three scan sources into one site x vendor matrix."""
import json, os
from sites import SITES, URLSCAN_TT, SITE_NOTES

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VENDORS = [
    ("tiktok", "TikTok", "ad"), ("meta", "Meta", "ad"), ("google", "Google Ads / CM360", "ad"),
    ("microsoft", "Microsoft Ads", "ad"), ("pinterest", "Pinterest", "ad"), ("snapchat", "Snapchat", "ad"),
    ("reddit", "Reddit", "ad"), ("ttd", "The Trade Desk", "ad"), ("amazon_ads", "Amazon Ads", "ad"),
    ("criteo", "Criteo", "ad"), ("x", "X", "ad"), ("linkedin", "LinkedIn", "ad"),
]
PROXY_KEY = {"samsung": "samsung.com"}


def merged_sites():
    local = json.load(open(f'{ROOT}/data/derived/local_scan_matrix.json'))
    proxy = json.load(open(f'{ROOT}/data/derived/us-agent/vendor_matrix.json'))['sites']
    urlscan = json.load(open(f'{ROOT}/data/derived/urlscan_matrix.json'))['sites']
    traffic = json.load(open(f'{ROOT}/data/derived/us-agent/traffic.json'))['sites']
    out = []
    for key, name, domain, cat, rank, scan, tiktok, pixel, tms in SITES:
        seen = set(local.get(key, {}).get('vendors') or [])
        p = proxy.get(PROXY_KEY.get(key, key + '.com')) or {}
        for phase in ('noconsent', 'consent'):
            seen |= {k for k, v in (p.get(phase) or {}).items() if v}
        if 'google_ads' in seen or 'google_cm' in seen:
            seen.add('google')
        if key == 'walmart':
            # The only Google hit was an ad creative being displayed, not a tag.
            seen.discard('google')
        us = (urlscan.get(key) or {})
        usv = dict(us.get('vendors') or {})
        usv['google'] = max(usv.get('google_ads', 0), usv.get('google_cm', 0))
        cells = {}
        for vk, _, _ in VENDORS:
            if vk == 'tiktok':
                cells[vk] = {'present': 1, 'inconsistent': 3, 'thirdparty': 2, 'absent': 0, 'unknown': None}[tiktok]
                if tiktok == 'unknown' and URLSCAN_TT.get(key, (0, 0))[1] >= 3:
                    cells[vk] = 2
            elif vk in seen:
                cells[vk] = 1
            elif scan == 'full':
                cells[vk] = 0
            else:
                cells[vk] = 2 if usv.get(vk, 0) >= 3 else None
        t = traffic.get(domain.split('/')[0]) or {}
        us_share = next((c['share'] for c in (t.get('countries') or []) if c.get('cc') == 'US'), None)
        out.append(dict(
            key=key, name=name, domain=domain, cat=cat, rank=rank, scan=scan, tiktok=tiktok, pixel=pixel, tms=tms,
            vendors=cells, urlscan=URLSCAN_TT.get(key), visits=t.get('visits'), mobile=t.get('mobile_share'),
            us_share=us_share, note=SITE_NOTES[key]))
    return out


def coverage(sites):
    full = [s for s in sites if s['scan'] == 'full']
    rows = []
    for vk, vn, _ in VENDORS:
        n = sum(1 for s in full if s['vendors'][vk] in (1, 3))
        rows.append(dict(key=vk, name=vn, n=n, total=len(full)))
    return rows


if __name__ == '__main__':
    S = merged_sites()
    full = [s for s in S if s['scan'] == 'full']
    print('sites', len(S), 'full', len(full), 'blocked', len(S) - len(full))
    for r in coverage(S):
        print(f"  {r['name']:20} {r['n']:>2}/{r['total']}  {r['n'] / r['total']:.0%}")
    top = [s for s in S if s['rank']]
    topfull = [s for s in top if s['scan'] == 'full']
    print('top25 scanned', len(top), 'full', len(topfull), 'tiktok present', [s['name'] for s in topfull if s['tiktok'] == 'present'])
    print('top25 full without tiktok but with meta:', [s['name'] for s in topfull if s['tiktok'] == 'absent' and s['vendors']['meta'] == 1])
    print('top25 full without tiktok, google only / none:', [(s['name'], [k for k, v in s['vendors'].items() if v == 1]) for s in topfull if s['tiktok'] == 'absent' and s['vendors']['meta'] != 1])
    print('non-top:', [(s['name'], s['tiktok']) for s in S if not s['rank']])
    for s in S:
        print(f"  {s['name']:15} {s['scan']:8} {s['tiktok']:13}", ''.join({1: 'X', 0: '.', None: '?', 2: 'u', 3: '~'}[s['vendors'][v[0]]] for v in VENDORS), s['visits'], s['mobile'], s['us_share'])
    meta_n = sum(1 for s in full if s['vendors']['meta'] == 1)
    print('meta & not tiktok among full:', [s['name'] for s in full if s['vendors']['meta'] == 1 and s['tiktok'] == 'absent'])
    print('tiktok & not meta among full:', [s['name'] for s in full if s['vendors']['meta'] != 1 and s['tiktok'] in ('present', 'inconsistent')])
