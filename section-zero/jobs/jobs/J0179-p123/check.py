import sys,json
sys.path.insert(0,'system/capture'); import scene_include as s
sc=s.load('system/scenes/section-zero-b001-035.final.json')
sig=sc['signals']; cues=sc.get('cues',{})
def T(v):
    if isinstance(v,(int,float)): return v
    n,o=(v if isinstance(v,list) else [v,0]); return T(cues[n])+o
P=[]
for k,v in sig.items():
    if v.get('type')!='pulse': continue
    a0=v['at']
    if isinstance(a0,list) and len(a0)==2 and isinstance(a0[0],str) and isinstance(a0[1],(int,float)): ats=[a0]
    elif isinstance(a0,list): ats=a0
    else: ats=[a0]
    for a in ats: P.append((T(a)+v.get('attack',0.08),k))
P.sort()
win=[p for p in P if 236<p[0]<275]
for p in win: print('%.3f'%p[0],p[1])
bad=[(a,b) for a,b in zip(P,P[1:]) if b[0]-a[0]<0.5 and 236<a[0]<275]
print('spacing<0.5 in 236-275:',bad)
