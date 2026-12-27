import itertools, colorsys, math, json, io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from axis_colours import lab, sim, style, M, hx
from check_set2 import RES, dEn, BG_MED, check
LS={}
def labs(c):
    if c not in LS: LS[c]={k:lab(sim(c,k)) for k in M}
    return LS[c]
def dmin(a,b): A,B=labs(a),labs(b); return min(math.dist(A[k],B[k]) for k in M)
cands=[]
for h in range(0,360,5):
  for s in (0.45,0.55,0.65,0.75):
    for v in [x/100 for x in range(30,72,3)]:
      c=hx(*colorsys.hsv_to_rgb(h/360,s,v))
      if style.contrast(style.PAPER,c)>=4.5 and style.contrast(c,BG_MED)>=2.2 and min(dEn(c,r) for r in RES.values())>=20:
        w=min(dmin(c,style.FOCUS),dmin(c,style.CONTEXT))
        if w>=15: cands.append((w,h,c))
bins={}
for w,h,c in cands:
    b=h//15
    if b not in bins or w>bins[b][0]: bins[b]=(w,h,c)
pool=list(bins.values()); print(len(cands),[(h,c,round(w,1)) for w,h,c in sorted(pool,key=lambda x:x[1])])
best=[]
for t in itertools.combinations(pool,3):
    cs=[x[2] for x in t]
    m=min([x[0] for x in t]+[dmin(a,b) for a,b in itertools.combinations(cs,2)])
    best.append((m,cs))
best.sort(reverse=True)
for m,cs in best[:6]: print(round(m,1),cs)
