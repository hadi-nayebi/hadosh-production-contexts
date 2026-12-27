"""Two dark-space options for Unit 7's FLOOR AREA / AGE / MATERIAL axis colours (research only).
A) PILL (kit axis_title default, Unit 5 precedent): PAPER lettering on a pill in the axis colour.
   Needs PAPER-on-pill >= 4.5:1; pill vs dark space >= 2.2:1 (no worse than SIZE teal, already accepted
   on dark in Unit 5) against the median space colour #071A24.
B) LUMINOUS TEXT (Unit 6 drum precedent): the capitals themselves glow in the axis colour, no pill.
   Needs text vs the brightest space colour #0F2330 >= 7:1 (the drum cream measured ~7:1).
Both: min dE76 >= 20 to every reserved role colour (as-is AND its bright tint, so hues are not reused)
and to each other, normal + deut/prot/trit; MATERIAL also >= 20 from the planned material inks' hues
(amber, rose, blue-grey) so the axis is not mistaken for one of its values."""
import itertools, math, colorsys, json, sys
from axis_colours import dE, RES, style, hx
BG_MED, BG_BRIGHT='#071A24','#0F2330'
def tint(c, target=7.0):
    r,g,b=[int(c[i:i+2],16)/255 for i in (1,3,5)]
    for t in [x/100 for x in range(0,101)]:
        cc=hx(r+(1-r)*t,g+(1-g)*t,b+(1-b)*t)
        if style.contrast(cc,BG_BRIGHT)>=target: return cc
    return '#FFFFFF'
REF=dict(RES); REF.update({k+'_tint':tint(v) for k,v in RES.items() if k!='label_ink'}); REF['glow_cream']=style.PAPER
MAT={'wood_amber':'#D9A050','brick_rose':'#C8645F','stone_bluegrey':'#8C9BAA'}  # stand-ins for the planned inks (unspecified in PLAN)
def search(ok):
    c=[]
    for h in range(0,360,3):
        for s in (0.35,0.45,0.55,0.65,0.75,0.85,0.95):
            for v in [x/100 for x in range(20,101,2)]:
                x=hx(*colorsys.hsv_to_rgb(h/360,s,v))
                if ok(x):
                    m=min(dE(x,r) for r in REF.values())
                    if m>=20: c.append((m,h,x))
    bins={}
    for m,h,x in c:
        b=h//10
        if b not in bins or m>bins[b][0]: bins[b]=(m,h,x)
    pool=list(bins.values()); best=None
    for t in itertools.permutations(pool,3):
        cs=[x[2] for x in t]
        matd=min(dE(cs[2],v) for v in MAT.values())
        m=min([x[0] for x in t]+[dE(a,b) for a,b in itertools.combinations(cs,2)]+[matd])
        if best is None or m>best[0]: best=(m,cs)
    return len(c),sorted(h for _,h,_ in pool),best
A=search(lambda x: style.contrast(style.PAPER,x)>=4.5 and style.contrast(x,BG_MED)>=2.2)
B=search(lambda x: style.contrast(x,BG_BRIGHT)>=7.0)
def rep(c,mode):
    d=dict(colour=c,min_dE_reserved=round(min(dE(c,r) for r in REF.values()),1),closest=min(REF,key=lambda k:dE(c,REF[k])))
    if mode=='A': d.update(paper_on_pill=round(style.contrast(style.PAPER,c),2),pill_vs_space=round(style.contrast(c,BG_MED),2),pill_vs_space_bright=round(style.contrast(c,BG_BRIGHT),2))
    else: d.update(text_vs_space_bright=round(style.contrast(c,BG_BRIGHT),2),text_vs_space_median=round(style.contrast(c,BG_MED),2))
    return d
out={}
for name,(n,bins,best),mode in (('A_pill',A,'A'),('B_luminous',B,'B')):
    names=['FLOOR AREA','AGE','MATERIAL']
    out[name]=dict(candidates=n,hue_bins=bins,min_dE_overall=round(best[0],1),
        colours={names[i]:rep(c,mode) for i,c in enumerate(best[1])},
        pairwise={f'{names[i]} vs {names[j]}':round(dE(best[1][i],best[1][j]),1) for i,j in itertools.combinations(range(3),2)},
        material_vs_inks={k:round(dE(best[1][2],v),1) for k,v in MAT.items()})
out['reference_tints']={k:v for k,v in REF.items() if k.endswith('_tint')}
print(json.dumps(out,indent=1))
json.dump(out,open('axis-colours.json','w'),indent=1)
