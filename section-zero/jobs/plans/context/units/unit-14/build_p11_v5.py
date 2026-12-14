#!/usr/bin/env python3
"""UPDF-FIX2-U14P11-1214: rebuild P11 v5 from p11_v3 (candidate fwd0353 rejected as input:
flat page overlapping LLM + visible rectangular patch right of icon + faint trail).
Page centred on track end (x1747) above speech icon, glow trail along track behind it,
icon pixels untouched (no draw in icon bbox), sliver erased with feathered desk clone."""
import os, hashlib, math, random
from PIL import Image, ImageDraw, ImageFilter
H=os.path.dirname(os.path.abspath(__file__))
base=Image.open(os.path.join(H,'panels_v4/p11_v3.jpg')).convert('RGB')
W,Hh=base.size; img=base.copy()
# --- erase sliver right of icon: feathered polygon clone of desk top (offset -600,-140)
poly=[(1838,928),(1968,938),(2008,998),(1986,1032),(1822,1032),(1822,992),(1838,958)]
mask=Image.new('L',(W,Hh),0); ImageDraw.Draw(mask).polygon(poly,fill=255)
mask=mask.filter(ImageFilter.GaussianBlur(6))
# keep icon intact: zero mask left of x1836
md=ImageDraw.Draw(mask); md.rectangle([0,0,1821,990],fill=0)
# painted desk: vertical gradient + grain (clone sources all carried icon/sliver artefacts)
src=Image.new('RGB',(W,Hh)); sd=ImageDraw.Draw(src)
for yy in range(Hh):
    t=max(0,min(1,(yy-900)/160)); sd.line([(0,yy),(W,yy)],fill=(int(186-34*t),int(128-26*t),int(84-20*t)))
random.seed(42)
for _ in range(130):
    y=random.randint(920,1100); x=random.randint(1750,2050); ln=random.randint(30,150)
    sd.line([(x,y),(x+ln,y+random.randint(-2,2))],fill=(148,98,62),width=random.randint(1,3))
for _ in range(60):
    y=random.randint(920,1100); x=random.randint(1750,2050)
    sd.line([(x,y),(x+random.randint(20,90),y)],fill=(196,140,94),width=2)
sd.line([(1750,958),(2050,958)],fill=(90,56,32),width=3)   # track rails
sd.line([(1750,990),(2050,990)],fill=(90,56,32),width=3)
src=src.filter(ImageFilter.GaussianBlur(2.2))
img=Image.composite(src,img,mask)
# lower sliver below front edge, right of icon: clone front face same-y
poly2=[(1808,998),(1932,1018),(1922,1092),(1808,1092),(1808,1042),(1800,1018)]
mask2=Image.new('L',(W,Hh),0); ImageDraw.Draw(mask2).polygon(poly2,fill=255)
mask2=mask2.filter(ImageFilter.GaussianBlur(6))
src2=src
img=Image.composite(src2.point(lambda v:int(v*0.94)),img,mask2)
d=ImageDraw.Draw(img,'RGBA')
# redraw table edges through patched area (front edge + right corner), ink-brown
d.line([(1968,940),(2008,998),(1988,1019)],fill=(70,42,22,200),width=4)
# wood grain strokes in patch
random.seed(1214)
for i in range(14):
    y=950+i*5+random.randint(-2,2); x0=1850+random.randint(0,40)
    d.line([(x0,y),(x0+90+random.randint(0,50),y+random.randint(-3,3))],fill=(105,66,36,90),width=2)
# --- glow trail along track y973, last marker x1418 -> icon left edge x1602 (behind icon/page)
glow=Image.new('RGBA',(W,Hh),(0,0,0,0)); gd=ImageDraw.Draw(glow)
for wd,al in [(70,58),(44,88),(22,128)]:
    for x in range(1418,1555,6):
        a=int(al*(0.35+0.65*(x-1418)/137))
        gd.ellipse([x-wd//2,973-wd//2,x+wd//2,973+wd//2],fill=(255,192,84,a))
glow=glow.filter(ImageFilter.GaussianBlur(13))
img=Image.alpha_composite(img.convert('RGBA'),glow)
d=ImageDraw.Draw(img,'RGBA')
# --- page: 224x126 centred (1747,758), rotated -3deg, cream gradient, ink border, ruled lines
pw,ph=224,126
page=Image.new('RGBA',(pw+40,ph+40),(0,0,0,0)); pd=ImageDraw.Draw(page)
# shadow
pd.rounded_rectangle([26,30,pw+24,ph+28],10,fill=(30,18,8,110))
page=page.filter(ImageFilter.GaussianBlur(6)); pd=ImageDraw.Draw(page)
for yy in range(ph):
    t=yy/ph; c=(int(252-14*t),int(244-20*t),int(222-28*t),255)
    pd.line([(20,20+yy),(20+pw,20+yy)],fill=c)
pd.rounded_rectangle([20,20,20+pw,20+ph],8,outline=(62,44,30,255),width=4)
pd.line([(20+pw-26,20),(20+pw,20+26)],fill=(62,44,30,255),width=3)  # folded corner
pd.polygon([(20+pw-26,20),(20+pw,20+26),(20+pw-26,20+26)],fill=(232,214,182,255))
for i,yy in enumerate([48,76,104]):
    pd.line([(42,20+yy),(20+pw-34-(18 if i==2 else 0),20+yy)],fill=(120,104,88,255),width=3)
random.seed(7)
for _ in range(350):
    x,y=random.randint(24,20+pw-4),random.randint(24,20+ph-4)
    pd.point((x,y),fill=(196,172,138,55))
page=page.rotate(3,expand=True,resample=Image.BICUBIC)
# warm halo behind page
halo=Image.new('RGBA',(W,Hh),(0,0,0,0)); hd=ImageDraw.Draw(halo)
hd.ellipse([1747-190,758-95,1747+190,758+62],fill=(255,196,92,64))
halo=halo.filter(ImageFilter.GaussianBlur(34))
ImageDraw.Draw(halo).rectangle([0,824,W,Hh],fill=(0,0,0,0))  # icon intact
img=Image.alpha_composite(img,halo)
img.alpha_composite(page,(1747-page.size[0]//2,750-page.size[1]//2))
out=os.path.join(H,'panels_v5/p11_v5.jpg'); os.makedirs(os.path.dirname(out),exist_ok=True)
img.convert('RGB').save(out,quality=92)
b=open(out,'rb').read(); print(out,len(b),hashlib.sha256(b).hexdigest())
# frozen checks: icon bbox + balloon bbox diff vs base (jpeg noise aside, measure mean abs)
import numpy as np
a=np.asarray(base,float); c=np.asarray(Image.open(out).convert('RGB'),float)
for name,(x0,y0,x1,y1) in {'icon':(1605,832,1835,1030),'balloon':(60,40,1340,175),'words':(380,850,760,960)}.items():
    print(name,'meanabsdiff',round(float(abs(a[y0:y1,x0:x1]-c[y0:y1,x0:x1]).mean()),3))
diff=(abs(a-c).max(axis=2)>28)
ys,xs=np.where(diff); print('changed bbox x',xs.min(),xs.max(),'y',ys.min(),ys.max(),'px',int(diff.sum()))
