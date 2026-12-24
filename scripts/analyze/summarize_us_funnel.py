import json, glob, os, sys, re
import os
T=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'raw', 'captures', 'us-funnel')
def load_state(f):
    try:
        d=json.load(open(f))
        while isinstance(d,str): d=json.loads(d)
        return d
    except Exception as e:
        return None
def tt_events(har):
    out=[]
    try: H=json.load(open(har))
    except Exception as e: return None
    ents=H['log']['entries']
    land=''
    for e in ents:
        r=e['request']; u=r['url']
        if 'analytics.tiktok.com/api/v2/pixel' in u and r['method']=='POST' and not u.rstrip('/').endswith(('/act','/inter')) and '/pixel/act' not in u and '/pixel/inter' not in u:
            try: b=json.loads(r.get('postData',{}).get('text') or '{}')
            except Exception: continue
            c=b.get('context',{})
            out.append(dict(ev=b.get('event'), eid=(b.get('event_id') or '')[:14], cb=(c.get('ad',{}).get('callback') or '')[:26], user=sorted(c.get('user',{}).keys()), email=(c.get('user',{}).get('email') or '')[:12], ext=(c.get('user',{}).get('external_id') or '')[:30], props=b.get('properties') or {}, url=(c.get('page',{}).get('url') or '')[:70]))
    hosts=sorted({re.sub(r'^https?://([^/]+).*',r'\1',e['request']['url']) for e in ents if 'tiktok' in e['request']['url']})
    meta=[]
    for e in ents:
        u=e['request']['url']
        if 'facebook.com/tr' in u:
            m=re.search(r'[?&]ev=([^&]+)',u)
            if not m and e['request'].get('postData'): m=re.search(r'(?:^|&|name="ev"\s+)ev=?([A-Za-z]+)', e['request']['postData'].get('text') or '')
            if m: meta.append(m.group(1))
    return out,hosts,sorted(set(meta)),len(ents)
site=sys.argv[1]; filt=sys.argv[2] if len(sys.argv)>2 else ''
files=sorted(glob.glob(f'{T}/{site}/r2-*.har'), key=os.path.getmtime)
for har in files:
    step=os.path.basename(har)[:-4]
    if filt and not re.search(filt, step): continue
    st=load_state(har[:-4]+'.state.json') or {}
    r=tt_events(har)
    ck=st.get('adCookies',{})
    print(f"\n### {step}  [{os.path.getmtime(har):.0f}]  url={str(st.get('url'))[:95]}")
    print(f"   title={str(st.get('title'))[:50]!r} _ttp={ck.get('_ttp','-')[:28]} ttclid_cookie={'ttclid' in ck} pixels={(st.get('ttq') or {}).get('pixelIds')} sdkLoaded={st.get('tiktokSdkLoaded')}")
    dl=st.get('dataLayerEvents') or []
    key=[x for x in dl if re.search(r'productView|OneTrustLoaded|OptanonLoaded|historyChange$|addToCart|checkout',str(x))]
    if key: print('   dl:', ','.join(map(str,key))[:230])
    if r is None: print('   HAR unreadable'); continue
    evs,hosts,meta,n=r
    print(f"   har entries={n} tiktok_hosts={hosts} meta_ev={meta}")
    for e in evs:
        p=e['props']; ps=json.dumps(p,ensure_ascii=False)
        print(f"     {str(e['ev']):<18} eid={e['eid'] or '(empty)':<15} cb={'Y' if e['cb'] else 'N'} user={e['user']} email={e['email']} ext={e['ext']} props={ps[:170]}")
