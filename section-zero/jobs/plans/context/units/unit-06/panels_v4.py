#!/usr/bin/env python3
"""Unit 6 v4 panels (row 8534): re-render the 10 OFF panels (P1,P2,P5,P6,P7,P8,P9,P18,P19,P20)
as REAL 3D geometry in Blender (blender_u06_v4.py, adapted from unit-07 v3 lit-tube engine):
lit shaded tubes + shaded cone heads, 13 arrowheads per local space, arrows bend near the
local origin (seeded), slot dials = real cylinders + bevelled frame + lever sphere/rod,
no 2D fans / flat planes. Labels/chips (text only) composited by code at measured tip pixels.
Every Blender render goes through tools/render_slot.sh, ONE at a time.
Writes panels_v4/pNN.jpg for the 10 panels (1280x720, same size as panels_v2)."""
import os, json, math, random, subprocess, shutil
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(H, 'panels_v4'); os.makedirs(OUT, exist_ok=True)
BLENDER = os.path.expanduser('~/workspace/tools/blender-4.2.23-linux-x64/blender')
SLOT = os.path.expanduser('~/workspace/section-zero/polish/tools/render_slot.sh')
PAL = [(255,140,120),(150,230,140),(120,200,255),(255,210,110),(220,150,255),(130,255,220),
       (255,170,200),(180,200,255),(255,240,170),(160,255,180)]
GREY = (210,215,220)
F = '/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf'
FSB = '/usr/share/fonts/truetype/noto/NotoSans-SemiBold.ttf'

def fan(scale=1.0, axes=True, pulse_axes=False, seed=6):
    """13 arrows: 3 grey axes (speed/size/age) + 10 coloured, seeded dirs with real depth."""
    rng = random.Random(seed); A = []
    ax = [('speed',(0.05,0.1,1.0),2.55), ('size',(1.0,-0.25,-0.28),2.45), ('age',(-1.0,-0.2,-0.38),2.45)]
    for i,(n,d,l) in enumerate(ax):
        A.append(dict(name=n, dir=list(d), len=l*scale, col=list(GREY), w=0.035 if pulse_axes else 0.026,
                      local_bend=True, seed=100+i, bend_rad=0.30, head=0.20, alpha=1.15 if pulse_axes else 0.9))
    angs = [18,55,95,140,175,215,250,290,325,350]
    for i,a in enumerate(angs):
        r = math.radians(a); d = [math.cos(r), rng.uniform(-0.55,0.55), math.sin(r)*0.92]
        A.append(dict(name=f'f{i}', dir=d, len=rng.uniform(1.7,2.35)*scale, col=list(PAL[i]),
                      w=0.030, local_bend=True, seed=200+i, bend_rad=0.42, head=0.19))
    return A

def spec(arrows, cam_loc=(0,-7.4,1.0), look=(0,0,0.1), **kw):
    s = dict(arrows=arrows, cam=dict(loc=list(cam_loc), look=list(look), lens=42), samples=24, halo_r=0.085)
    s.update(kw); return s

def slot_machine():
    boxes = [dict(name='slotframe', loc=[0,0.30,1.92], size=[5.3,0.35,0.95], col=[62,78,94], bevel=0.09, glow=0.15)]
    cyls = [dict(name=f'dial{i}', loc=[x,-0.02,1.92], r=0.34, len=1.45, col=[78,98,114], glow=0.12)
            for i,x in enumerate((-1.62,0,1.62))]
    extra = [dict(name='lever', **{'from':[2.78,0,1.62],'to':[3.02,0,2.22]}, col=[170,180,185], w=0.035, head=0.01)]
    sph = [dict(name='knob', loc=[3.05,0,2.28], r=0.13, col=[235,190,95], glow=0.7)]
    return boxes, cyls, extra, sph

PANELS = {}
PANELS[1] = spec(fan(scale=0.72))
PANELS[2] = spec(fan(scale=0.72))
PANELS[5] = spec(fan(scale=0.72), cam_loc=(0.45,-7.4,1.15))  # held picture, slight camera drift: not pixel-identical to P2
PANELS[6] = spec(fan(scale=0.72), boxes=[dict(name=f'q{i}', loc=[x,0,1.52], size=[0.42,0.16,0.42],
                                    col=[30,38,46], bevel=0.07, glow=0.2) for i,x in enumerate((-1.95,-1.30,1.30,1.95))])
PANELS[7] = spec(fan(scale=0.72,pulse_axes=True))
for n in (8,9):
    b,c,e,sp = slot_machine()
    PANELS[n] = spec(fan(scale=0.66), cam_loc=(0,-8.2,0.9), look=(0,0,0.45), boxes=b, cylinders=c, extra=e, spheres=sp)
# P18: boatness bundle + house arrow + TWO separated yellow heads (step + houseboat), countable
A = []
for i in range(5):
    A.append(dict(name=f'b{i}', dir=[1.0, (i-2)*0.13, 0.10+(i-2)*0.055], len=2.9, col=list(PAL[i*2]),
                  w=0.026, local_bend=True, seed=300+i, bend_rad=0.3, head=0.17, alpha=0.75))
A.append(dict(name='boatness', dir=[1.0,0.05,0.12], len=3.05, col=[245,240,225], w=0.040,
              local_bend=True, seed=310, bend_rad=0.25, head=0.22))
A.append(dict(name='house', dir=[0.42,0.0,1.0], len=2.9, col=[250,205,95], w=0.045,
              local_bend=True, seed=311, bend_rad=0.25, head=0.24))
# step arrow from boatness tip, and a parallel yellow arrow whose head is separated by ~0.45 in z
A.append(dict(name='step', **{'from':[3.02,0.15,0.37]}, dir=[0.85,0.1,0.75], len=1.05, col=[255,220,90],
              w=0.045, straight=True, head=0.24))
A.append(dict(name='houseboat', dir=[1.0,-0.18,0.34], len=3.55, col=[255,200,60], w=0.045,
              local_bend=True, seed=312, bend_rad=0.25, head=0.24))
PANELS[18] = spec(A, cam_loc=(0.7,-8.6,1.5), look=(1.1,0,0.75), halo_at=[0,0,0])
# P19/P20: cluster of 13 gold lit tubes around the thick average
for n, spread in ((19,0.16),(20,0.30)):
    rng = random.Random(13); A = []
    for i in range(13):
        d = [0.52+rng.gauss(0,spread), rng.gauss(0,0.22), 1.0+rng.gauss(0,spread*0.7)]
        A.append(dict(name=f'c{i}', **{'from':[-1.7,0,-1.9]}, dir=d, len=rng.uniform(3.6,4.3),
                      col=[246,207,117], w=0.030, local_bend=True, seed=400+i, bend_rad=0.3, head=0.20, alpha=0.95))
    A.append(dict(name='average', **{'from':[-1.7,0,-1.9]}, dir=[0.52,0,1.0], len=4.45,
                  col=[255,232,160], w=0.058, local_bend=True, seed=499, bend_rad=0.2, head=0.30, alpha=1.2))
    PANELS[n] = spec(A, cam_loc=(0,-8.4,0.8), look=(0.1,0,0.35), halo_at=[-1.7,0,-1.9], halo_r=0.06)

def chip(d, cx, cy, text, fill, ink=(25,25,25), size=34):
    f = ImageFont.truetype(FSB, size); bb = d.textbbox((0,0), text, font=f)
    w, h = bb[2]-bb[0]+44, bb[3]-bb[1]+26
    for i in range(h):  # vertical shading = lit surface, not a flat plane
        t = i/h; c = tuple(min(255,int(v*(1.18-0.42*t))) for v in fill)
        d.line([(cx-w/2+8,cy-h/2+i),(cx+w/2-8,cy-h/2+i)], fill=c)
    d.rounded_rectangle([cx-w/2,cy-h/2,cx+w/2,cy+h/2], 12, outline=tuple(int(v*0.55) for v in fill), width=3)
    d.line([(cx-w/2+14,cy-h/2+5),(cx+w/2-14,cy-h/2+5)], fill=tuple(min(255,int(v*1.35)) for v in fill), width=3)
    d.text((cx,cy-2), text, font=f, fill=ink, anchor='mm')

def label(d, xy, text, size=36, col=(225,232,225), anchor='mm'):
    f = ImageFont.truetype(F, size)
    d.text((xy[0]+2,xy[1]+2), text, font=f, fill=(0,0,0), anchor=anchor)
    d.text(xy, text, font=f, fill=col, anchor=anchor)

def composite(n, img, tips):
    d = ImageDraw.Draw(img)
    if n in (2,5,6,7):
        label(d, (tips['speed'][0]+58, tips['speed'][1]+16), 'speed')
        label(d, (tips['size'][0]+52, tips['size'][1]), 'size')
        label(d, (tips['age'][0]-46, tips['age'][1]), 'age')
        chip(d, 470, 648, 'houseboat', (244,150,120)); chip(d, 700, 648, 'cutter', (170,220,120))
    if n == 6:
        for i in range(4):
            x,y = tips[f'q{i}']; label(d, (x,y), '?', size=40, col=(235,240,240))
    if n in (8,9):
        chip(d, 470, 648, 'houseboat', (244,150,120)); chip(d, 700, 648, 'cutter', (170,220,120))
        words = ['price','carrying','time on board']
        rolls = [['weight','colour','length'],['crew','engine','sails'],['hull','age','speed']]
        for i in range(3):
            x,y = tips[f'dial{i}']
            if n == 9:
                label(d, (x,y-52), rolls[i][0], size=24, col=(120,132,135))
                label(d, (x,y), words[i], size=36)
                label(d, (x,y+52), rolls[i][2], size=24, col=(120,132,135))
            else:  # spinning: vertically smeared property words on the dial face
                lay = Image.new('RGB',(240,110),(16,22,28)); ld = ImageDraw.Draw(lay)
                for k,wd in enumerate(rolls[i]+rolls[i][:1]):
                    ld.text((120,14+k*30), wd, font=ImageFont.truetype(F,30), fill=(205,218,208), anchor='mm')
                lay = lay.resize((240,5), Image.BOX).resize((240,110), Image.BICUBIC).filter(ImageFilter.GaussianBlur(2))
                img.paste(lay, (int(x-120), int(y-55))); d = ImageDraw.Draw(img)
        if n == 9:
            label(d, (tips['speed'][0]+62, tips['speed'][1]+18), 'price', size=32)
            label(d, (tips['size'][0]+86, tips['size'][1]+6), 'carrying', size=32)
            label(d, (tips['age'][0]-92, tips['age'][1]+6), 'time on board', size=32)
    if n == 18:
        label(d, (tips['house'][0]-72, tips['house'][1]+26), 'house')
        label(d, (tips['houseboat'][0]+6, tips['houseboat'][1]-44), 'houseboat')
        label(d, (850, 568), 'boatness')
    if n in (19,20):
        label(d, (tips['average'][0]+86, tips['average'][1]+6), 'house')
    return img

if __name__ == '__main__':
    only = [int(x) for x in os.sys.argv[1:]] or sorted(PANELS)
    for n in only:  # one render at a time, always through render_slot.sh
        sp = os.path.join(OUT, f'spec_p{n:02d}.json'); png = os.path.join(OUT, f'raw_p{n:02d}.png')
        tp = os.path.join(OUT, f'tips_p{n:02d}.json')
        json.dump(PANELS[n], open(sp,'w'), indent=1)
        cmd = ['bash', SLOT, BLENDER, '-b', '--disable-autoexec', '--factory-startup',
               '-P', os.path.join(H,'blender_u06_v4.py'), '--', sp, png, tp]
        print('RENDER', n, flush=True); r = subprocess.run(cmd, capture_output=True, text=True)
        print(r.stdout[-400:], r.stderr[-400:])
        assert r.returncode == 0 and os.path.exists(png), f'panel {n} render failed rc={r.returncode}'
        img = Image.open(png).convert('RGB'); tips = json.load(open(tp))
        img = composite(n, img, tips)
        img.save(os.path.join(OUT, f'p{n:02d}.jpg'), quality=92)
        print('DONE', n, img.size, flush=True)
