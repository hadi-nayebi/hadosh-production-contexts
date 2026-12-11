import sys,json;sys.path.insert(0,'.')
from load import *
S=scene(); cues=Cues(S.get('cues',{})); shared=S.get('tracks',{})
json.dump(S,open('/tmp/scene_resolved.json','w'))
leaves=[]
def walk(n,anc,top):
    kids=n.get('children') if isinstance(n.get('children'),list) else []
    a2=anc+[n]
    if n.get('type')!='group' or not kids:
        leaves.append((top,a2))
    for k in kids: walk(k,a2,top if top else k.get('id'))
for k in S['root']['children']: walk(k,[S['root']],k.get('id'))
def op(chain,T):
    t=T; o=1.0
    for n in chain:
        t=mapclock(n.get('clock'),t) if n.get('clock') else t
        tm=n.get('time')
        if tm:
            a,b=cues.t(tm[0]),cues.t(tm[1])
            if not (a<=t<b): return 0
        tr=n.get('tracks') if isinstance(n.get('tracks'),dict) else {}
        v=trackval(tr.get('opacity'),t,cues,shared,1.0)
        if not isinstance(v,(int,float)): v=1
        o*=v
        if o<=0.01: return 0
    return o
print('leaves',len(leaves))
import collections
dur=S['duration']; step=0.1
res=collections.defaultdict(list)
T=0.0
out=[]
while T<dur:
    tops=collections.defaultdict(float)
    for top,ch in leaves:
        try: v=op(ch,T)
        except Exception as e: v=-1
        if v>tops[top]: tops[top]=v
    out.append((round(T,2),{k:round(v,2) for k,v in tops.items() if v>0.02}))
    T+=step
json.dump(out,open('/tmp/vis_timeline.json','w'))
