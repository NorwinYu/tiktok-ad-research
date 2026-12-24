import re,json,collections,sys
def parse(path):
    s=open(path).read()
    j=s.find('var data = {')+len('var data = ')
    data,end=json.JSONDecoder().raw_decode(s[j:])
    return data
class G:
    def __init__(s,path):
        s.d=parse(path); r=s.d['resource']
        s.tags=r['tags']; s.macros=r['macros']; s.preds=r.get('predicates',[]); s.rules=r.get('rules',[])
    def mstr(s,i,depth=0):
        m=s.macros[i]; f=m['function']
        if depth>3: return f'{{m{i}}}'
        if f=='__v': return 'DL:'+str(m.get('vtp_name'))
        if f=='__e': return 'Event'
        if f=='__u': return 'URL.'+str(m.get('vtp_component'))+(':'+str(m.get('vtp_queryKey')) if m.get('vtp_queryKey') else '')
        if f=='__c': return 'const:'+s.val(m.get('vtp_value'),depth+1)
        if f=='__k': return 'cookie:'+str(m.get('vtp_name'))
        if f=='__jsm': return 'JS{'+s.val(m.get('vtp_javascript'),depth+1)[:700]+'}'
        if f=='__j': return 'jsvar:'+str(m.get('vtp_name'))
        if f in('__smm','__remm'): return f+'('+s.val(m.get('vtp_input'),depth+1)+' -> '+json.dumps(m.get('vtp_map'))[:300]+')'
        return f+':'+json.dumps({k:v for k,v in m.items() if k!='function'})[:200]
    def val(s,v,depth=0):
        if isinstance(v,list):
            if not v: return ''
            h=v[0]
            if h=='macro': return '{{'+s.mstr(v[1],depth+1)+'}}'
            if h=='template': return ''.join(s.val(x,depth) for x in v[1:])
            if h=='escape': return s.val(v[1],depth)
            if h in('list','map'): return json.dumps([s.val(x,depth) for x in v[1:]])
            return json.dumps(v)[:200]
        return str(v)
    def pred(s,i):
        p=s.preds[i]
        return f"{s.val(p.get('arg0'))} {p['function'].strip('_')} {s.val(p.get('arg1'))}"
    def triggers(s,tagidx):
        out=[]
        for r in s.rules:
            adds=[x for x in r if x[0]=='add' and tagidx in x[1:]]
            if not adds: continue
            conds=[];
            for x in r:
                if x[0]=='if': conds+=[s.pred(i) for i in x[1:]]
                if x[0]=='unless': conds+=['NOT('+s.pred(i)+')' for i in x[1:]]
            out.append(' AND '.join(conds))
        return out
