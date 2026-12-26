"""Unit 7 axis-colour search (research only; changes no kit file).
Axis pill = PAPER lettering on a pill filled with the axis colour (kit style.LABEL_ROLES['axis']).
Needs: PAPER on pill >= 4.5:1 (16 px text); pill vs dark space >= 3:1 against the brightest measured
background (Unit 5/6 frames, p80 = #0F2330); min dE76 >= 20 to every reserved role colour and to each
other, in normal vision and simulated deut/prot/trit (Machado 2009, same matrices as kit selftest)."""
import itertools, math, colorsys, json, sys
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/kit')
import style
M = {'norm': [[1,0,0],[0,1,0],[0,0,1]],
     'deut': [[0.367322,0.860646,-0.227968],[0.280085,0.672501,0.047413],[-0.011820,0.042940,0.968881]],
     'prot': [[0.152286,1.052583,-0.204868],[0.114503,0.786281,0.099216],[-0.003882,-0.048116,1.051998]],
     'trit': [[1.255528,-0.076749,-0.178779],[-0.078411,0.930809,0.147602],[0.004733,0.691367,0.303900]]}
def lin(c): c/=255; return c/12.92 if c<=0.04045 else ((c+0.055)/1.055)**2.4
def lab(l):
    X=(0.4124*l[0]+0.3576*l[1]+0.1805*l[2])/0.95047; Y=0.2126*l[0]+0.7152*l[1]+0.0722*l[2]
    Z=(0.0193*l[0]+0.1192*l[1]+0.9505*l[2])/1.08883
    f=lambda t: t**(1/3) if t>0.008856 else 7.787*t+16/116
    return (116*f(Y)-16, 500*(f(X)-f(Y)), 200*(f(Y)-f(Z)))
def sim(h,k):
    l=[lin(int(h.strip('#')[i:i+2],16)) for i in (0,2,4)]
    return [max(0,min(1,sum(M[k][i][j]*l[j] for j in range(3)))) for i in range(3)]
def dE(a,b): return min(math.dist(lab(sim(a,k)),lab(sim(b,k))) for k in M)
BG_MED, BG_BRIGHT = '#071A24', '#0F2330'
RES = dict(size_teal=style.TEAL, time_navy=style.INK, speed_violet=style.SPEED, focus_honey=style.FOCUS,
           context_grey=style.CONTEXT, label_ink=style.LABEL_INK)
def hx(r,g,b): return '#%02X%02X%02X'%(round(r*255),round(g*255),round(b*255))
cands=[]
for h in range(0,360,4):
  for s in (0.45,0.55,0.65,0.75,0.85):
    for v in [x/100 for x in range(30,80,2)]:
      c=hx(*colorsys.hsv_to_rgb(h/360,s,v))
      if style.contrast(style.PAPER,c)>=4.5 and style.contrast(c,BG_BRIGHT)>=3.0:
        m=min(dE(c,r) for r in RES.values())
        if m>=20: cands.append((m,h,c))
# best triple: maximise min pairwise dE (within triple and to reserved)
best=None
pool=sorted(cands,reverse=True)
# thin pool by hue bins
bins={}
for m,h,c in pool:
    b=h//12
    if b not in bins or m>bins[b][0]: bins[b]=(m,h,c)
pool=list(bins.values())
for t in itertools.combinations(pool,3):
    cs=[x[2] for x in t]
    m=min([x[0] for x in t]+[dE(a,b) for a,b in itertools.combinations(cs,2)])
    if best is None or m>best[0]: best=(m,cs)
print('candidates',len(cands),'hue bins',sorted((h for _,h,_ in pool)))
print('best triple min dE',round(best[0],1),best[1])
def report(c):
    return dict(colour=c, paper_on_pill=round(style.contrast(style.PAPER,c),2),
                pill_vs_space_median=round(style.contrast(c,BG_MED),2), pill_vs_space_bright=round(style.contrast(c,BG_BRIGHT),2),
                min_dE_to_reserved=round(min(dE(c,r) for r in RES.values()),1),
                closest_reserved=min(RES,key=lambda k:dE(c,RES[k])))
out={'best':[report(c) for c in best[1]],
     'pairwise':{f'{a} vs {b}':round(dE(a,b),1) for a,b in itertools.combinations(best[1],2)},
     'reserved_on_dark':{k:dict(colour=v,pill_vs_space_median=round(style.contrast(v,BG_MED),2),paper_on_pill=round(style.contrast(style.PAPER,v),2)) for k,v in RES.items()},
     'bins':[(h,c,round(m,1)) for m,h,c in sorted(pool,key=lambda x:x[1])]}
if len(sys.argv)>1:
    out['manual']=[report(c) for c in sys.argv[1:]]
    out['manual_pairwise']={f'{a} vs {b}':round(dE(a,b),1) for a,b in itertools.combinations(sys.argv[1:],2)}
print(json.dumps(out,indent=1))
