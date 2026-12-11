"""V077 fix: B078->B082a ball crossfade (557.0-557.9) showed two offset balls because the two cameras
diverged up to 0.7 u. Blend s078's camera into s082's from 556.2 (smoothstep) and follow s082's exact keys
from 557.055 to s078's end, so both balls are drawn from one camera during the dissolve."""
import json
F='wt/system/scenes/section-zero/b078-082.json'; FB='wt/system/scenes/section-zero/b082a-082d.json'
a=json.load(open(F)); b=json.load(open(FB))
def samp(ks,G):
    if G<=ks[0][0]: return ks[0][1]
    if G>=ks[-1][0]: return ks[-1][1]
    for (x,va),(y,vb) in zip([(k[0],k[1]) for k in ks],[(k[0],k[1]) for k in ks[1:]]):
        if x<=G<=y:
            u=(G-x)/(y-x) if y>x else 1; return [va[i]+(vb[i]-va[i])*u for i in range(3)]
T0,T1=556.2,557.055
for tr in ['eye','target']:
    A=a['spaces']['s078']['camera']['tracks'][tr]; B=b['spaces']['s082']['camera']['tracks'][tr]
    assert all(isinstance(k[0],(int,float)) for k in A+B)
    end=A[-1][0]
    new=[k for k in A if k[0]<T0]
    new.append([T0,samp(A,T0),'linear'])
    for k in A:
        if T0<k[0]<T1:
            u=(k[0]-T0)/(T1-T0); s=u*u*(3-2*u); va=samp(A,k[0]); vb=samp(B,k[0])
            new.append([k[0],[round(va[i]+(vb[i]-va[i])*s,5) for i in range(3)],'linear'])
    new+= [[k[0],k[1],'linear'] for k in B if T1<=k[0]<=end]
    if new[-1][0]<end: new.append([end,[round(v,5) for v in samp(B,end)],'linear'])
    a['spaces']['s078']['camera']['tracks'][tr]=new
    print(tr,len(A),'->',len(new))
a['spaces']['s078']['camera']['why_v077']=__doc__
json.dump(a,open(F,'w'),ensure_ascii=False,indent=1); open(F,'a').write('\n')
