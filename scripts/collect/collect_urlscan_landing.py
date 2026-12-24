#!/usr/bin/env python3
"""A6: look beyond homepages using urlscan.io public search.
1. Per top-spender apex domain: all scanned pages (any subdomain/path) in the last 365 days, and those that contacted analytics.tiktok.com.
2. Scans whose page URL carries ttclid (real TikTok ad click-throughs), with and without a TikTok pixel request."""
import json, os, sys, time, urllib.request, urllib.parse, urllib.error
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'derived', 'urlscan_landing.json')
BRANDS = {'amazon': 'amazon.com', 'walmart': 'walmart.com', 'libertymutual': 'libertymutual.com', 'target': 'target.com', 'adobe': 'adobe.com',
          'allstate': 'allstate.com', 'vinted': 'vinted.com', 'disneyplus': 'disneyplus.com', 'keytruda': 'keytruda.com', 'att': 'att.com',
          'dollartree': 'dollartree.com', 'ulta': 'ulta.com', 'lego': 'lego.com', 'verizon': 'verizon.com', 'capitalone': 'capitalone.com',
          'apple': 'apple.com', 'statefarm': 'statefarm.com', 'supercell': 'supercell.com', 'heb': 'heb.com', 'samsung': 'samsung.com',
          'mcdonalds': 'mcdonalds.com', 'doordash': 'doordash.com', 'uber': 'uber.com',
          # Non-top-25 sites, added so every urlscan figure in the report uses the same 365-day apex-domain definition.
          'sephora': 'sephora.com', 'crocs': 'crocs.com', 'gymshark': 'gymshark.com', 'fashionnova': 'fashionnova.com', 'nike': 'nike.com',
          'hellofresh': 'hellofresh.com', 'shein': 'shein.com', 'temu': 'temu.com', 'wayfair': 'wayfair.com'}
def search(q, size=100, after=None):
    p = {'q': q, 'size': size}
    if after: p['search_after'] = after
    url = 'https://urlscan.io/api/v1/search/?' + urllib.parse.urlencode(p)
    for attempt in range(8):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'research-script'}), timeout=45) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 429:
                wait = int(e.headers.get('X-Rate-Limit-Reset-After', '30')) + 2
                print(f'  429 wait={wait}s', flush=True); time.sleep(min(wait, 300)); continue
            print('  HTTP', e.code, q[:80], flush=True); time.sleep(4)
        except Exception as e:
            print('  ERR', str(e)[:100], flush=True); time.sleep(4)
    return {}
def slim(r):
    p = r.get('page', {}); t = r.get('task', {})
    return dict(id=r.get('_id'), url=(p.get('url') or t.get('url') or '')[:300], domain=p.get('domain'), apex=p.get('apexDomain'), time=t.get('time', '')[:10], country=p.get('country'))
res = json.load(open(OUT)) if os.path.exists(OUT) else {'brands': {}, 'ttclid': {}}
W = 'date:>now-365d'
TT = 'domain:analytics.tiktok.com'
for k, apex in BRANDS.items():
    if k in res['brands']:
        # Later addition: pages whose URL mentions tiktok (utm_source=tiktok, affiliate tags), as a trace of web-directed TikTok ads.
        if 'tk' not in res['brands'][k]:
            t = search(f'page.apexDomain:{apex} AND page.url:tiktok AND {W}', 100)
            res['brands'][k]['tk'] = t.get('total'); res['brands'][k]['tk_pages'] = [slim(x) for x in t.get('results', [])]
            print(k, 'tk', res['brands'][k]['tk'], flush=True)
            json.dump(res, open(OUT, 'w'), ensure_ascii=False, indent=1); time.sleep(1.5)
        continue
    a = search(f'page.apexDomain:{apex} AND {W}', 1); b = search(f'page.apexDomain:{apex} AND {TT} AND {W}', 100)
    c = search(f'page.apexDomain:{apex} AND page.url:ttclid AND {W}', 100)
    t = search(f'page.apexDomain:{apex} AND page.url:tiktok AND {W}', 100)
    res['brands'][k] = dict(apex=apex, scans=a.get('total'), with_tt=b.get('total'), tt_pages=[slim(x) for x in b.get('results', [])],
                            ttclid=c.get('total'), ttclid_pages=[slim(x) for x in c.get('results', [])],
                            tk=t.get('total'), tk_pages=[slim(x) for x in t.get('results', [])])
    print(k, res['brands'][k]['scans'], res['brands'][k]['with_tt'], res['brands'][k]['ttclid'], flush=True)
    json.dump(res, open(OUT, 'w'), ensure_ascii=False, indent=1); time.sleep(1.5)
if not res['ttclid'].get('done'):
    for name, q in (('all', f'page.url:ttclid AND {W}'), ('with_tt', f'page.url:ttclid AND {TT} AND {W}')):
        out, after, total = [], None, None
        for page in range(12):
            d = search(q, 100, after)
            rs = d.get('results', [])
            total = d.get('total', total)
            out += [slim(x) for x in rs]
            if len(rs) < 100: break
            after = ','.join(str(x) for x in rs[-1].get('sort', []))
            time.sleep(1.5)
        res['ttclid'][name] = dict(total=total, results=out)
        print('ttclid', name, total, len(out), flush=True)
    res['ttclid']['done'] = True
    json.dump(res, open(OUT, 'w'), ensure_ascii=False, indent=1)
print('DONE', flush=True)
