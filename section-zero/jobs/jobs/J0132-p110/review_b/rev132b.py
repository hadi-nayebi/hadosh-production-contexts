import json,sys,math
sys.path.insert(0,'system/capture')
import scene_include as si
d=si.load('system/scenes/section-zero-b001-035.final.json')
beats={b['id']:b for b in d['beats']}
print('duration',d['duration'],'nbeats',len(beats))
# find slates node
def walk(n,out):
    if isinstance(n,dict):
        if n.get('id','').startswith('slate-B') and n.get('type')=='group': out.append(n)
        for v in n.values(): walk(v,out)
    elif isinstance(n,list):
        for v in n: walk(v,out)
sl=[];walk(d['root'],sl)
print('slates',len(sl))
# root order: is slates top
ch=d['root'].get('children') or []
print('root children last ids',[c.get('id') for c in ch][-4:], 'count',len(ch))
# beat windows
bad=[];prev=None;gaps=[]
for s in sl:
    bid=s['id'][6:]; b=beats.get(bid)
    if not b: bad.append(('nobeat',bid));continue
    w=b.get('time') or b.get('window') or [b.get('start'),b.get('end')]
    t=s['time']
    if abs(t[0]-w[0])>0.36 or abs(t[1]-w[1])>0.36: bad.append((bid,t,w))
    if prev and t[0]>prev+1e-6: gaps.append((bid,prev,t[0]))
    prev=t[1]
print('first',sl[0]['time'],'last',sl[-1]['time'])
print('mismatch',bad[:10],len(bad)); print('gaps',gaps)
# beats after 240 without slate
slid={s['id'][6:] for s in sl}
print('post-B035 beats without slate',[k for k,b in beats.items() if (b.get('time') or [0])[0]>=240 and k not in slid])
print('sample beat keys',list(beats['B036'].keys()))
json.dump({'slates':[[s['id'],s['time']] for s in sl]},open('/tmp/rev132b_sl.json','w'))
post=[b for b in d['beats'] if b['start']>=240.0]
print('post beats',len(post),'missing slate',[b['id'] for b in post if b['id'] not in slid], 'retired in beats',[b['id'] for b in post if b['id'] in d['integration']['retired_beats']])
# beat contiguity
pb=sorted(post,key=lambda b:b['start'])
print('beat gaps',[(a['id'],a['end'],c['start']) for a,c in zip(pb,pb[1:]) if abs(a['end']-c['start'])>1e-3], 'last end',pb[-1]['id'],pb[-1]['end'])
# drift tracks
T=d['tracks']
for k in ['slate-drift-x','slate-drift-y','slate-drift-scale']:
    tr=T[k]; keys=tr['keys'] if isinstance(tr,dict) and 'keys' in tr else tr
    print(k,type(tr).__name__, (list(tr.keys()) if isinstance(tr,dict) else ''), str(keys[:3])[:200], len(keys))
