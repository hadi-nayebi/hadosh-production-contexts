import json,os,copy
W=os.path.expanduser('~/workspace/section-zero/polish/pipeline/wt/system/scenes/')
_cache={}
def jf(f):
    if f not in _cache: _cache[f]=json.load(open(W+f))
    return _cache[f]
def ptr(doc,p):
    for k in [x for x in p.split('/') if x]:
        k=k.replace('~1','/').replace('~0','~')
        doc=doc[int(k)] if isinstance(doc,list) else doc[k]
    return doc
def at(ref):
    f,p=ref.split('#'); return copy.deepcopy(ptr(jf(f),p))
def resolve(o):
    if isinstance(o,dict):
        if '$include' in o:
            refs=o['$include']; refs=[refs] if isinstance(refs,str) else refs
            out={}
            for r in refs: out.update(resolve(at(r)))
            for k,v in o.items():
                if k!='$include': out[k]=resolve(v)
            return out
        return {k:resolve(v) for k,v in o.items()}
    if isinstance(o,list):
        out=[]
        for x in o:
            if isinstance(x,dict) and set(x.keys())=={'$include'}:
                g=resolve(at(x['$include']))
                if isinstance(g,list): out.extend(g); continue
                out.append(g); continue
            out.append(resolve(x))
        return out
    return o
def scene(): return resolve(jf('section-zero-b001-035.final.json'))
def mapclock(c,T):
    if not c: return T
    if T<=c[0][0]: return c[0][1]+(T-c[0][0])
    for (a,b),(a2,b2) in zip(c,c[1:]):
        if T<=a2: return b+(T-a)*(b2-b)/(a2-a)
    a,b=c[-1]; return b+(T-a)
class Cues:
    def __init__(s,c): s.c=c
    def t(s,v,seen=()):
        if isinstance(v,(int,float)): return float(v)
        if isinstance(v,list): return s.t(v[0],seen)+v[1]
        if v in seen: raise Exception('loop '+v)
        return s.t(s.c[v],seen+(v,))
def smooth(x): return x*x*(3-2*x)
def trackval(keys,t,cues,shared,default):
    if keys is None: return default
    if isinstance(keys,dict) and 'use' in keys: keys=shared[keys['use']]
    if isinstance(keys,(int,float)): return keys
    if not isinstance(keys,list) or not keys: return default
    ks=[(cues.t(k[0]),k[1],k[2] if len(k)>2 else 'smooth') for k in keys]
    if t<=ks[0][0]: return ks[0][1]
    for (a,va,_),(b,vb,e) in zip(ks,ks[1:]):
        if t<b:
            if not isinstance(va,(int,float)) or not isinstance(vb,(int,float)): return va
            x=(t-a)/(b-a) if b>a else 1
            if e=='hold': return va
            if e!='linear': x=smooth(x)
            return va+(vb-va)*x
    return ks[-1][1]
