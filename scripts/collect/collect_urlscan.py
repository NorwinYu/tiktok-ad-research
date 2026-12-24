#!/usr/bin/env python3
"""Collect ad-vendor presence per site from urlscan.io public search (last 30 days). Resumable."""
import json, os, sys, time, urllib.request, urllib.parse, urllib.error

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'derived', 'urlscan_matrix.json')

SITES = [
    # key, display name, hosts, category, AdCurrent top-25 rank (None if not listed)
    ('amazon', 'Amazon', ['www.amazon.com'], '零售电商', 1),
    ('walmart', 'Walmart', ['www.walmart.com'], '零售电商', 2),
    ('target', 'Target', ['www.target.com'], '零售电商', 4),
    ('vinted', 'Vinted', ['www.vinted.com'], '零售电商', 7),
    ('dollartree', 'Dollar Tree', ['www.dollartree.com'], '零售电商', 11),
    ('ulta', 'Ulta Beauty', ['www.ulta.com'], '零售电商', 12),
    ('lego', 'Lego', ['www.lego.com'], '零售电商', 15),
    ('apple', 'Apple', ['www.apple.com'], '零售电商', 19),
    ('heb', 'H-E-B', ['www.heb.com'], '零售电商', 22),
    ('samsung', 'Samsung', ['www.samsung.com'], '零售电商', 23),
    ('sephora', 'Sephora', ['www.sephora.com'], '零售电商', None),
    ('shein', 'Shein', ['us.shein.com', 'www.shein.com'], '零售电商', None),
    ('temu', 'Temu', ['www.temu.com'], '零售电商', None),
    ('nike', 'Nike', ['www.nike.com'], '零售电商', None),
    ('crocs', 'Crocs', ['www.crocs.com'], '零售电商', None),
    ('gymshark', 'Gymshark', ['www.gymshark.com'], '零售电商', None),
    ('fashionnova', 'Fashion Nova', ['www.fashionnova.com'], '零售电商', None),
    ('wayfair', 'Wayfair', ['www.wayfair.com'], '零售电商', None),
    ('hellofresh', 'HelloFresh', ['www.hellofresh.com'], '零售电商', None),
    ('libertymutual', 'Liberty Mutual', ['www.libertymutual.com'], '金融保险', 3),
    ('allstate', 'Allstate', ['www.allstate.com'], '金融保险', 6),
    ('capitalone', 'Capital One', ['www.capitalone.com'], '金融保险', 18),
    ('statefarm', 'State Farm', ['www.statefarm.com'], '金融保险', 20),
    ('adobe', 'Adobe', ['www.adobe.com'], '软件科技', 5),
    ('disneyplus', 'Disney+', ['www.disneyplus.com'], '媒体娱乐', 8),
    ('supercell', 'Supercell', ['supercell.com'], '游戏', 21),
    ('keytruda', 'Keytruda', ['www.keytruda.com'], '医药', 9),
    ('att', 'AT&T', ['www.att.com'], '电信', 10),
    ('verizon', 'Verizon', ['www.verizon.com'], '电信', 17),
    ('mcdonalds', "McDonald's", ['www.mcdonalds.com'], '餐饮外卖', 24),
    ('doordash', 'DoorDash', ['www.doordash.com'], '餐饮外卖', 25),
    ('uber', 'Uber', ['www.uber.com'], '餐饮外卖', None),
]

VENDORS = [
    # key, display name, group, request domains that identify the vendor's tag
    ('tiktok', 'TikTok', 'ad', ['analytics.tiktok.com']),
    ('meta', 'Meta', 'ad', ['connect.facebook.net']),
    ('google_ads', 'Google Ads', 'ad', ['googleads.g.doubleclick.net', 'www.googleadservices.com']),
    ('google_cm', 'Google CM360/Floodlight', 'ad', ['ad.doubleclick.net']),
    ('pinterest', 'Pinterest', 'ad', ['ct.pinterest.com', 's.pinimg.com']),
    ('snapchat', 'Snapchat', 'ad', ['tr.snapchat.com', 'sc-static.net']),
    ('reddit', 'Reddit', 'ad', ['alb.reddit.com', 'www.redditstatic.com', 'pixel-config.reddit.com']),
    ('microsoft', 'Microsoft Ads', 'ad', ['bat.bing.com']),
    ('x', 'X (Twitter)', 'ad', ['static.ads-twitter.com', 'analytics.twitter.com']),
    ('linkedin', 'LinkedIn', 'ad', ['snap.licdn.com', 'px.ads.linkedin.com']),
    ('criteo', 'Criteo', 'ad', ['static.criteo.net', 'dynamic.criteo.com', 'gum.criteo.com', 'sslwidget.criteo.com']),
    ('ttd', 'The Trade Desk', 'ad', ['js.adsrvr.org', 'insight.adsrvr.org', 'match.adsrvr.org']),
    ('amazon_ads', 'Amazon Ads', 'ad', ['s.amazon-adsystem.com', 'c.amazon-adsystem.com']),
    ('gtm', 'Google Tag Manager / gtag', 'tms', ['www.googletagmanager.com']),
    ('adobe_launch', 'Adobe Launch', 'tms', ['assets.adobedtm.com']),
    ('tealium', 'Tealium', 'tms', ['tags.tiqcdn.com']),
]

def grp(items):
    return items[0] if len(items) == 1 else '(' + ' OR '.join(items) + ')'

def search_total(query):
    url = 'https://urlscan.io/api/v1/search/?' + urllib.parse.urlencode({'q': query, 'size': 1})
    for attempt in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'research-script'}), timeout=40) as r:
                return json.load(r).get('total')
        except urllib.error.HTTPError as e:
            if e.code == 429:
                wait = int(e.headers.get('X-Rate-Limit-Reset-After', '30')) + 2
                print(f'  429 window={e.headers.get("X-Rate-Limit-Window")} wait={wait}s', flush=True)
                time.sleep(wait)
                continue
            print('  HTTP', e.code, flush=True); time.sleep(5)
        except Exception as e:
            print('  ERR', str(e)[:100], flush=True); time.sleep(5)
    return None

data = json.load(open(OUT)) if os.path.exists(OUT) else {'sites': {}}
data['meta'] = {
    'source': 'urlscan.io public search API, scans from the last 30 days, page.status:200 only',
    'collected': time.strftime('%Y-%m-%d'),
    'sites': [dict(key=k, name=n, hosts=h, category=c, rank=r) for k, n, h, c, r in SITES],
    'vendors': [dict(key=k, name=n, group=g, domains=d) for k, n, g, d in VENDORS],
}
def save():
    json.dump(data, open(OUT, 'w'), ensure_ascii=False, indent=1)

PACE = 2.15
# Sites that refuse this machine's IP have no local browser data, so they are collected first.
PRIORITY = ['walmart', 'ulta', 'shein', 'temu', 'nike', 'wayfair', 'hellofresh', 'vinted', 'adobe', 'statefarm', 'heb', 'allstate', 'disneyplus']
for key, name, hosts, cat, rank in sorted(SITES, key=lambda s: PRIORITY.index(s[0]) if s[0] in PRIORITY else len(PRIORITY)):
    rec = data['sites'].setdefault(key, {'vendors': {}})
    base = f'page.domain:{grp(hosts)} AND page.status:200'
    if rec.get('scans') is None:
        rec['scans'] = search_total(base); save(); time.sleep(PACE)
    if not rec['scans']:
        print(f'{name}: scans={rec["scans"]} (skip vendors)', flush=True)
        continue
    for vkey, vname, vgroup, domains in VENDORS:
        if rec['vendors'].get(vkey) is None:
            rec['vendors'][vkey] = search_total(f'{base} AND domain:{grp(domains)}'); save(); time.sleep(PACE)
    print(f'{name}: scans={rec["scans"]} ' + ' '.join(f'{k}={v}' for k, v in rec['vendors'].items()), flush=True)
print('DONE', flush=True)
