#!/usr/bin/env python3
"""P028 ness-highway concept frames: label placement over Meta-image paintings. Concept references only."""
import glob, sys, os
sys.path.insert(0, os.path.expanduser('~/workspace/section-zero/polish/plans/observe/art'))
from PIL import Image, ImageDraw, ImageFont
from compose_frames import glow_text, P, SANS, MONO
SRC='/tmp/p028'; OUT=os.path.expanduser('~/workspace/your_files/section-zero/art/ness-highway'); os.makedirs(OUT,exist_ok=True)
C={'A':dict(a='#FFC46B',v='#B79CFF',i='#FFF1D0',f=SANS),'B':dict(a='#FFB347',v='#C77DFF',i='#FFF4E0',f=SANS),
   'C':dict(a='#FFB000',v='#A98BFF',i='#FFFFFF',f=MONO),'D':dict(a='#FFB86B',v='#B48CFF',i='#FFF4E6',f=SANS)}
# (glob, style, name, tag, labels[(text,(x,y),colourkey,size,alpha)])
J=[
 ('p028-a-cosmic','A','A_cosmic-web_wagon','A · cosmic web · ness highway · concept reference',
  [('boatness',(250,595),'v',44,255),('boat',(410,850),'a',52,255),('houseness',(640,632),'v',34,230),('things people build',(640,170),'i',40,235)]),
 ('p028-b-brainbow','B','B_brainbow_wagon','B · fluorescent neurons · ness highway · concept reference',
  [('boatness',(330,455),'v',44,255),('boat',(372,858),'a',52,255),('houseness',(800,560),'v',34,230),('things people build',(640,140),'i',40,235)]),
 ('p028-c-ikeda','C','C_datamatics_wagon','C · datamatics hairline · ness highway · concept reference',
  [('boatness',(330,640),'v',40,255),('boat',(455,760),'a',48,255),('houseness',(640,400),'v',32,230),('things people build',(560,110),'i',36,235)]),
 ('p028-d-glass','D','D_bioluminescent-glass_wagon','D · bioluminescent glass · ness highway · concept reference',
  [('boatness',(300,470),'v',44,255),('boat',(395,868),'a',52,255),('houseness',(810,300),'v',34,230),('things people build',(560,70),'i',40,235)]),
 ('p028-d-junction','D','D_bioluminescent-glass_junction','D · bioluminescent glass · junction · concept reference',
  [('things people build',(700,170),'i',40,240),('boat',(860,895),'a',52,255),('house',(140,895),'i',48,240),('ship',(330,520),'i',30,150),('hut',(660,505),'i',30,150)]),
 ('p028-c-junction','C','C_datamatics_junction','C · datamatics hairline · junction · concept reference',
  [('things people build',(500,90),'i',36,240),('boat',(150,900),'a',48,255),('house',(860,900),'i',44,240),('ship',(400,520),'i',28,150),('hut',(620,560),'i',28,150)]),
]
def hexa(h,a): h=h.lstrip('#'); return tuple(int(h[k:k+2],16) for k in (0,2,4))+(a,)
for g,st,name,tag,labs in J:
    src=sorted(glob.glob(f'{SRC}/media-generation-{g}-*.webp'))[0]
    im=Image.open(src).convert('RGB').resize((1080,1920),Image.LANCZOS).convert('RGBA'); W,H=im.size; s=C[st]
    for t,pt,ck,sz,al in labs:
        glow_text(im,P(pt,W,H),t,ImageFont.truetype(s['f'],sz),hexa(s[ck],al),'mm',glow=8)
    ImageDraw.Draw(im).text((W/2,H-46),tag,font=ImageFont.truetype(s['f'],22),fill=(255,255,255,110),anchor='mm')
    out=f'{OUT}/ness_{name}_1080x1920.png'; im.convert('RGB').save(out,optimize=True); print(out)
