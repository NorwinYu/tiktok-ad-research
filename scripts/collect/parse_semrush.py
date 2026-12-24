import html,json,re,sys,glob,os
def dec(s): return html.unescape(s)
def sl(h,key,n=3000):
    i=h.find(key); return h[i:i+n] if i>=0 else ''
def parse(path):
    h=dec(open(path,encoding='utf-8',errors='ignore').read()); out={}
    ts=sl(h,'"trafficStats":[0,',1500)
    def g(pat,s=ts,g=1):
        m=re.search(pat,s); return m.group(g) if m else None
    out['global_rank']=g(r'"globalRank":\[0,\{"database":\[0,"global"\],"value":\[0,(\d+)\]')
    out['country_rank']=g(r'"countryRank":\[0,\{[^}]*?"value":\[0,(\d+)\]')
    out['authority_score']=g(r'"authorityScore":\[0,\{"value":\[0,(\d+)\]')
    mv=re.search(r'"visits":\[0,\{"value":\[0,(\d+)\],"valueDiffPercent":\[0,([^\]}]+)\]',ts)
    if mv:
        out['visits']=int(mv.group(1)); out['visits_diff_pct']=None if mv.group(2)=='null' else float(mv.group(2))
    dev=sl(h,'"trafficByDevice":[0,',600)
    md=re.search(r'"displayDate":\[0,"([^"]+)"\],"visits":\[0,(\d+)\],"desktopVisits":\[0,(\d+)\],"mobileVisits":\[0,(\d+)\]',dev)
    if md:
        out['device_date']=md.group(1); out['device_visits']=int(md.group(2)); out['desktop_visits']=int(md.group(3)); out['mobile_visits']=int(md.group(4))
        v=out['device_visits'] or 1; out['desktop_share']=round(out['desktop_visits']/v,4); out['mobile_share']=round(out['mobile_visits']/v,4)
    co=sl(h,'"trafficByCountry":[0,',3500)
    cs=[]
    for mm in re.finditer(r'"country":\[0,"([^"]+)"\],"countryName":\[0,"([^"]+)"\][^}]*?"traffic":\[0,(\d+)\],"trafficShare":\[0,([\d.]+)\]',co):
        cs.append({'cc':mm.group(1),'name':mm.group(2),'traffic':int(mm.group(3)),'share':float(mm.group(4))})
    out['countries']=cs[:5]
    tj=sl(h,'"trafficJourney":[0,',6000)
    mi=tj.find('"in":['); mo=tj.find('"out":[')
    inext=tj[mi:(mo if mo>mi else len(tj))]
    items=[]
    for mm in re.finditer(r'"host":\[0,"([^"]+)"\],"share":\[0,([\d.]+)\],"value":\[0,(\d+)\]',inext):
        items.append({'host':mm.group(1),'share':float(mm.group(2)),'value':int(mm.group(3))})
    out['top_sources']=items[:8]
    out['journey_date']= (re.search(r'"display_date":\[0,"([^"]+)"\]',tj).group(1) if re.search(r'"display_date":\[0,"([^"]+)"\]',tj) else None)
    return out
if __name__=='__main__':
    res={}
    for f in sorted(glob.glob(sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'raw', 'traffic', 'semrush', '*.html'))):
        dom=os.path.basename(f)[:-5]; res[dom]=parse(f)
    print(json.dumps(res,ensure_ascii=False)[:2500])
