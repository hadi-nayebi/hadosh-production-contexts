#!/usr/bin/env python3
"""Unit 14 v9: v3 assembly set (desc_v4 + panels_v9) with P11 v9 re-centred over icon (UPDF-FIX3-U14P11-1214 row 40131).
Mirrors v3 PDF shape: status, 2x2 storyboard x4, maker-note page. Score 74 cap79 until Hadi visual pass + fresh check."""
import json, os, sys, math, textwrap, hashlib
from PIL import Image, ImageDraw, ImageFont
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,'..')); import visual_gate as VG
IMG={1:'p01_v3.jpg',2:'p02.jpg',3:'p03.jpg',4:'p04_v3.jpg',5:'p05.jpg',6:'p06_v3.jpg',7:'p07_v3.jpg',8:'p08_v3.jpg',9:'p09.jpg',10:'p10.jpg',11:'p11_v9.jpg',12:'p12.jpg',13:'p13_v3.jpg'}
D=json.load(open(os.path.join(H,'desc_v4.json'))); P=D['panels']
for p in P: p['img']=IMG[p['panel']]
fr=os.path.join(H,'panels_v9')
ok,gate=VG.gate(P,fr,fresh=os.path.join(H,'fresh_check_v3_fwd2003.md'))
ok2,gate2=VG.gate(P,fr)
print('visual_gate with fresh_check_v3 (P11 verdict stale, old panel):',ok,gate['fails'])
print('visual_gate existence/one-copy only:',ok2,gate2['fails'])
W,HH=3508,2480; MM=W/297
F='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; FB='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
fnt=lambda s,b=False: ImageFont.truetype(FB if b else F,s)
mar,gut,strip=int(10*MM),int(5*MM),int(8*MM); pw=(W-2*mar-gut)//2; ph=int(pw*9/16)
GREY,INK,BLUE=(105,105,105),(25,25,25),(30,60,150); pages=[]
def newp(t):
    pg=Image.new('RGB',(W,HH),'white'); d=ImageDraw.Draw(pg)
    d.text((mar,36),f'Section Zero · Unit 14 · The answer + invitation · v9 · {t}',font=fnt(40,True),fill=GREY); return pg,d
pg,d=newp('status')
d.rounded_rectangle([mar,110,W-mar,520],40,fill=(250,244,226),outline=(200,160,60),width=8)
d.text((mar+60,140),'Consolidated: 74% (cap 79)',font=fnt(150,True),fill=INK)
d.text((mar+60,340),'P11 fix3 only: page re-centred over speech icon/track end (cx1747), clear of keyboard/computer; other panels = v3 set',font=fnt(46,True),fill=(120,80,10))
d.text((mar+60,420),'visual_gate re-run in builder; Reviews fresh check owed (producer excluded) — maker claims no PASS',font=fnt(34,True),fill=BLUE)
y=600
for l in ['What changed v8 -> v9 (UPDF-FIX3-U14P11-1214 row 40131, maker check, checker != maker owed):',
'• P11 (B107.2, 52.03-55.16s): parchment page bbox x1692-1802 cx1747 y774-833 centred over speech icon (cx~1745),',
'  clear of keyboard right tip + computer base, above icon top; v8 seamless desk patch + glow trail kept.',
'• v8 page (150x84 cx1788) sat right of computer, disconnected from track end; background restored from p11_v3,',
'  same parchment texture perspective-warped smaller (build_p11_v9.py).',
'• Frozen: balloon "What changed along the way, and what stayed the same." box [0.03,0.035,0.636,0.144], tags [],',
'  4 unlabelled timeline markers, LLM / WORDS / 1,2,3 props, icon, timing. No other panel moves (sha manifest last page).',
'Left to 99%: different-worker fresh check of P11 at phone size; Hadi visual pass (cap 79 until then, no stamp ask);',
'audio row 12840; film build. Score held at v3 honest 74 — maker does not raise own score.']:
    d.text((mar,y),l,font=fnt(38),fill=(45,45,45)); y+=56
pages.append(pg)
top=120+(HH-120-2*(ph+strip)-gut)//2-60
for s in range(0,len(P),4):
    pg,d=newp(f'storyboard {s//4+1}/4')
    for k,p in enumerate(P[s:s+4]):
        x,yv=mar+(k%2)*(pw+gut),top+(k//2)*(ph+strip+gut)
        pg.paste(Image.open(os.path.join(fr,p['img'])).convert('RGB').resize((pw,ph)),(x,yv))
        d.rectangle([x,yv,x+pw,yv+ph],outline=BLUE,width=12)
        d.text((x+4,yv+ph+16),f"P{p['panel']} · Unit 14 v9 · NEW VISUAL (not yet in film)",font=fnt(32,True),fill=BLUE)
    pages.append(pg)
pg,d=newp('maker note + manifest (not a fresh check)'); y=140
lines=['Maker note UPDF-FIX3-U14P11-1214 row 40131 (2026-12-14): base p11_v8.jpg 917113B sha256 c13ddd8a Drive 1zD5VucE0NZIei3LSfcNICtKrr1YbHurM',
'download-verified exact; old page erased with p11_v3 same-frame background, page re-centred cx1747 (build_p11_v9.py).',
'Build: desc_v4.json + panels_v9/ (build_pdf_u14_v9.py); other 12 panels sha = v3 assembly manifest below.',
'Maker phone-size check (640px): page centred over icon, clear of keyboard/computer/icon, balloon/markers/props unchanged.',
'Acceptance still owed: fresh checker (not maker) + Hadi visual pass; cap 79, score 74 held.','',
'Panel manifest (sha256 prefix, bytes):']
for p in P:
    f=os.path.join(fr,p['img']); b=open(f,'rb').read()
    lines.append(f"P{p['panel']} {p['img']} {hashlib.sha256(b).hexdigest()[:8]} {len(b)}")
for l in lines: d.text((mar,y),l,font=fnt(36),fill=(45,45,45)); y+=52
pages.append(pg)
out=os.path.join(H,'unit-14-storyboard-v9.pdf')
pages[0].save(out,save_all=True,append_images=pages[1:],resolution=300)
print(len(pages),'pages',os.path.getsize(out),'bytes',hashlib.sha256(open(out,'rb').read()).hexdigest())
