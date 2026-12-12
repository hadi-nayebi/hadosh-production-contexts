#!/usr/bin/env python3
"""Colour census: distinct hex colours per scene fragment + film, hue families, contrast of top colours vs near-black/cream."""
import glob,re,colorsys,collections,os
BASE=os.path.dirname(os.path.abspath(__file__))+"/../../../pipeline/wt/system/scenes/section-zero"
def lum(hexc):
    r,g,b=[int(hexc[i:i+2],16)/255 for i in (1,3,5)]
    f=lambda c:c/12.92 if c<=0.03928 else ((c+0.055)/1.055)**2.4
    return 0.2126*f(r)+0.7152*f(g)+0.0722*f(b)
def cr(a,b):
    la,lb=lum(a),lum(b); hi,lo=max(la,lb),min(la,lb); return (hi+0.05)/(lo+0.05)
allc=collections.Counter()
for f in sorted(glob.glob(BASE+"/b0*.json")):
    txt=open(f,errors='ignore').read().lower()
    cols=re.findall(r'#[0-9a-f]{6}\b',txt); c=collections.Counter(cols); allc.update(c)
    fams=set()
    for h in c:
        r,g,b=[int(h[i:i+2],16)/255 for i in (1,3,5)]; hue,s,v=colorsys.rgb_to_hsv(r,g,b)
        fams.add('grey' if s<0.15 else int(hue*12))
    print(os.path.basename(f),'distinct',len(c),'hue_families',len(fams),'top',c.most_common(5))
print('FILM distinct',len(allc),'total mentions',sum(allc.values()))
for h,n in allc.most_common(12):
    print(h,n,'CR_vs_#020409 %.2f'%cr(h,'#020409'),'CR_vs_#f8e7c6 %.2f'%cr(h,'#f8e7c6'))
