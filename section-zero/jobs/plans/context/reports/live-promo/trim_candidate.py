#!/usr/bin/env python3
"""LIVE-PROMO-PREP: derive the live-candidate ROOT scene from the staging root.
JSON-only transform (no compiler change): keep only the B001-B039 fragments, drop A/B variants
(defaults only), end the film at the end of the last kept beat. Decisions stay in JSON."""
import json,sys,re
src,out=sys.argv[1],sys.argv[2]
KEEP={'b001-005','b006-010','b011-015','b016-020','b021-025','b026-030','b031-035','b036-040'}
def frag(s):
    m=re.match(r'section-zero/([a-z0-9.\-]+)\.json',s); return m.group(1) if m else None
def ok(s): f=frag(s); return f is None or f in KEEP
dropped=[]
def walk(o):
    if isinstance(o,dict):
        if set(o)=={'$include'}:
            v=o['$include']
            if isinstance(v,str):
                if not ok(v): dropped.append(v); return None
            else:
                kept=[x for x in v if ok(x)]; dropped.extend(x for x in v if not ok(x))
                if not kept: return None
                return {'$include':kept if len(kept)>1 else kept[0]} if not isinstance(v,list) else {'$include':kept}
            return o
        r={}
        if '$include' in o and isinstance(o['$include'],list):
            dropped.extend(x for x in o['$include'] if not ok(x))
            o=dict(o); o['$include']=[x for x in o['$include'] if ok(x)]
            if not o['$include']: del o['$include']
        elif '$include' in o and isinstance(o['$include'],str) and not ok(o['$include']):
            dropped.append(o['$include']); o=dict(o); del o['$include']
        for k,v in o.items():
            if k=='$include': r[k]=v; continue
            w=walk(v)
            if w is None and isinstance(v,dict) and set(v)=={'$include'}: continue
            r[k]=w
        return r
    if isinstance(o,list):
        r=[]
        for x in o:
            w=walk(x)
            if w is None and isinstance(x,dict) and set(x)=={'$include'}: continue
            r.append(w)
        return r
    return o
d=json.load(open(src))
d.pop('variants',None)
d=walk(d)
# film end = end of last kept beat (B039)
import os
base=os.path.dirname(src)
last=None
for inc in d['beats']:
    f,_,ptr=inc['$include'].partition('#')
    fr=json.load(open(os.path.join(base,f)))
    for b in fr['beats']: last=b
d['duration']=round(last['end'],6)
order=[]
for inc in d['beats']:
    f,_,ptr=inc['$include'].partition('#')
    order+= [b['id'] for b in json.load(open(os.path.join(base,f)))['beats']]
for u in d.get('units',[]):   # live convention: units past the film end get [], a unit crossing it ends on the last film beat
    rng=u.get('beats') or []
    if rng and rng[0] not in order: u['beats']=[]
    elif rng and rng[1] not in order: u['beats']=[rng[0],last['id']]
m=d.get('music',{}); p=m.get('plan',{})
if 'anchors' in p:
    p['anchors']=[a for a in p['anchors'] if a.get('beat') in order]
if 'ending' in p:
    p['ending']['why']="LIVE-PROMO-PREP 2026-12-13: live candidate ends after %s (%.3f s); the score's own outro closes on its downbeat after the last line, no fade." % (last['id'], last['end'])
if 'gainKeys' in m:
    m['gainKeys']=[k for k in m['gainKeys'] if k[0]<=d['duration']]
d.setdefault('provenance',{})
if isinstance(d['provenance'],dict):
    d['provenance']['live_candidate']={'job':'LIVE-PROMO-PREP','why':'live = staging B001-B039 with A/B variants off (defaults only); B040+ skeleton and forks stay on staging','film_end_beat':last['id']}
open(out,'w').write(json.dumps(d,indent=1,ensure_ascii=False)+'\n')
print(json.dumps({'duration':d['duration'],'last':last['id'],'dropped_includes':len(dropped)}))
