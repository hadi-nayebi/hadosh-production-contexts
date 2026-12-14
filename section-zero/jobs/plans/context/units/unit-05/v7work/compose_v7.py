#!/usr/bin/env python3
"""Unit 5 v7 TARGET panels (UPDF-99-U05-V7, 2026-12-14). Reuses compose_v6e (same banner/band/tag/no13 guard, same
look); renders from v7work/render (Blender, scene_u05_v7.py, shots_u05_v7.json). No balloons on TARGET panels.
New: P104 (Gemini V4 item 2), P108 (F4+F5), P122 (F7), P124 (F8), P126 (F13 at B054 + F11), P134 (F14), P135 (F16);
re-coloured P101/P102/P103/P107 (F7 one colour map); P131/P132 with the full wire set (carrack + speedboat, row 30145).
usage: compose_v7.py [names… | all]"""
import sys, os, json, textwrap
H = os.path.dirname(os.path.abspath(__file__)); U = os.path.dirname(H)
sys.path.insert(0, os.path.join(U, 'v6ework'))
import compose_v6e as C
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
R7 = os.path.join(H, 'render'); OUT = os.path.join(H, 'panels'); os.makedirs(OUT, exist_ok=True)
C.OUT = OUT; C.FLEET = os.path.join(H, 'fleet')
W, HH, VOID, fnt, band, banner, tag, px, PLACED, HAND, SANS = C.W, C.HH, C.VOID, C.fnt, C.band, C.banner, C.tag, C.px, C.PLACED, C.HAND, C.SANS
D = json.load(open(os.path.join(H, 'data_u05_v6.json'))); FW = {w['name']: w['film_word'] for w in D['words']}   # straight/phantom renders: data name -> boat word at that tip
rimg = lambda n: Image.open(os.path.join(R7, 'p%d.png' % n)).convert('RGB')
rproj = lambda n: json.load(open(os.path.join(R7, 'p%d.proj.json' % n)))
NAMES = ['canoe', 'carrack', 'coracle', 'cutter', 'galleon', 'houseboat', 'hovercraft', 'kayak', 'longship', 'runabout', 'speedboat', 'trireme', 'yacht']   # the full boat set, one wire per arrow (B055.md:418)
assert all(os.path.exists(os.path.join(C.FLEET, n + '.png')) for n in NAMES)

def strip(frames, labels, title, foot=None, foot2=None, cols=None):
    """n frames side by side (2 rows if 4), each captioned; one title line; one or two foot lines; banner."""
    im = Image.new('RGB', (W, HH), VOID); d = ImageDraw.Draw(im); n = len(frames)
    d.text((20, 70), title, font=fnt(25), fill=(235, 238, 245))
    if n == 3: fw, fh = 404, 227; pos = [(20 + i * (fw + 24), 120) for i in range(3)]
    elif n == 2: fw, fh = 610, 343; pos = [(20, 120), (20 + fw + 20, 120)]
    else: fw, fh = 1240, 520; pos = [(20, 120)]
    for (x, y), fr, l in zip(pos, frames, labels):
        im.paste(fr.resize((fw, fh), Image.LANCZOS), (x, y)); d.rectangle([x, y, x + fw, y + fh], outline=(90, 110, 140), width=2)
        for j, ll in enumerate(textwrap.wrap(l, int(fw / 11.5))): d.text((x + 4, y + fh + 10 + j * 28), ll, font=fnt(21, False), fill=(200, 210, 225))
        if (x, y) != pos[-1]: d.polygon([(x + fw + 3, y + fh // 2 - 9), (x + fw + 17, y + fh // 2), (x + fw + 3, y + fh // 2 + 9)], fill=(255, 243, 196))
    FL = [(l, col, sz) for t, col, sz in ((foot, (255, 210, 120), 22), (foot2, (170, 185, 205), 20)) if t for l in textwrap.wrap(t, 108)]
    if len(FL) > 3: raise ValueError('strip foot wraps to %d lines (max 3): %r' % (len(FL), (foot, foot2)))
    yy = HH - 16 - 30 * len(FL)
    for l, col, sz in FL: d.text((20, yy), l, font=fnt(sz, False), fill=col); yy += 30
    if d.textlength(title, font=fnt(25)) > W - 40: raise ValueError('strip title too wide: %r' % title)
    banner(im); return im

def recolour():
    """F7: P101/P102/P103/P107 as in v6e/v6, rendered with the one colour map (boat word -> print/film colour)."""
    C.R = R7
    a = rimg(101); b = Image.open(os.path.join(U, 'v6cwork', 'render', 'p191.png')).convert('RGB'); pj = json.load(open(os.path.join(U, 'v6cwork', 'render', 'p191.proj.json'))); w, h = a.size
    for n in ('houseboat', 'hovercraft', 'speedboat', 'yacht'):   # printed tags laid above the tubes (same patching as v6e)
        xs = [pj[f'{n}_{c}'][0] * w for c in ('tl', 'br', 'tr', 'bl')]; ys = [(1 - pj[f'{n}_{c}'][1]) * h for c in ('tl', 'br', 'tr', 'bl')]
        box = (int(min(xs)) - 2, int(min(ys)) - 2, int(max(xs)) + 3, int(max(ys)) + 3); patch = b.crop(box); sh = Image.new('RGB', patch.size, (0, 0, 0))
        a.paste(Image.blend(a.crop((box[0] + 3, box[1] + 3, box[2] + 3, box[3] + 3)), sh, 0.35), (box[0] + 3, box[1] + 3)); a.paste(patch, box[:2])
    band(a, 'B049 · the print comes close; its own arrows lift a hair off the paper as lit tubes, each in its boat\'s one colour for the whole unit. '
            'The cream tags lift with them and sit on top.').save(os.path.join(OUT, 'p101.jpg'), quality=92)
    band(rimg(102), 'B049 · the print background fades (25%); the arrows stay registered, same camera, no flip; one colour per boat word').save(os.path.join(OUT, 'p102.jpg'), quality=92)
    band(rimg(103), 'B049.1 · print gone; only its arrows remain where the print drew them, then the camera eases oblique').save(os.path.join(OUT, 'p103.jpg'), quality=92)
    C.p107()   # reads C.R = R7 (the re-coloured p107 render)

def p104():
    im = rimg(1040)
    band(im, 'B048→B049 · both kept workshop photographs return in the void: the first print (B033) comes forward, the speed print (B040) '
             'waits dimmed behind for B050; next their backgrounds go and only the arrows stay.').save(os.path.join(OUT, 'p104.jpg'), quality=92)

def p108():
    fr = []
    for k in range(3):
        f = rimg(1081 + k).resize((W, HH), Image.LANCZOS); pj = rproj(1081 + k); dd = ImageDraw.Draw(f)
        if 'axis-speed' in pj:
            x_, y_ = px(pj['axis-speed']); dd.text((x_ + 14, y_ - 10), 'speed', font=ImageFont.truetype(HAND, 40), fill=(214, 220, 232))
        fr.append(f.crop((140, 40, 1140, 600)))
    strip(fr, ['0.2 s "Then we gave speed its own axis": a thin lit axis grows up out of the origin', '≈3.0 s "That third number lifted some arrows above…": they start to rise and sink',
               '≈4.6 s "…and sent others below it": full lift; faint flat ghosts on the three fastest and three slowest only'],
          'B050 · low side camera: up and down on screen ARE above and below the plane',
          'Low, level camera: "above the plane / below it" reads from the picture alone; one smooth lift (F4, F5). Then the camera rises to the speed print\'s view (P120).',
          'Ghosts: three fastest (speedboat, hovercraft, runabout), three slowest (houseboat, coracle, canoe).').save(os.path.join(OUT, 'p108.jpg'), quality=92)

def p122():
    fr = [rimg(1221 + k).resize((W, HH), Image.LANCZOS).crop((160, 40, 1120, 580)) for k in range(3)]
    strip(fr, ['0.0 s: the P121 three-quarter view (axes fade out)', '≈1.5 s: one smooth swing, same arrows, same colours', '≈3.0 s "…perpendicular to all three": head-on = the speed print\'s pattern'],
          'B052 · one swing from three-quarter to head-on; every arrow keeps its colour',
          'P9 → P10 become one move: the head-on fan of the film (P10) is this end frame, not a new object (F7).',
          'Colour = the boat word\'s print/film colour from the first lift (P101) to the end of the unit.').save(os.path.join(OUT, 'p122.jpg'), quality=92)

def p124():
    a = rimg(1241).resize((W, HH), Image.LANCZOS).crop((120, 0, 1160, 585)); b = rimg(1242).resize((W, HH), Image.LANCZOS).crop((120, 0, 1160, 585))
    strip([a, b], ['"In the workshop there was no room for it.": the print\'s frame returns as a ghost around the head-on fan (the workshop\'s limit)',
                   '"In here, there is.": the camera eases aside, the frame widens and fades, and the fourth direction (warm white) runs out of its plane'],
          'B052 · the workshop\'s frame, then room beyond it',
          'A visual meaning for "room" with no new narration (F8). The new direction is the shaft the whole bundle shares from B052.1 on.').save(os.path.join(OUT, 'p124.jpg'), quality=92)

def p126():
    a = rimg(1261).resize((W, HH), Image.LANCZOS).crop((100, 30, 1180, 640))
    b = Image.open(os.path.join(U, 'v6work', 'render', 'p105.png')).convert('RGB').resize((W, HH), Image.LANCZOS).crop((0, 60, 1280, 660))
    strip([a, b], ['0.0 s "On the tray, those tips looked far apart…": the tips (P123 view) with a faint ghost of the first print behind them',
                   '≈5.6 s "They\'ve been pointing the same way all along.": pull back to the SAME far side shot as P105, origin left'],
          'B054 · the tray recalled behind the tips, then the same far side shot',
          'The tray ghost makes "on the tray" a recall the viewer sees (F13); returning to the P105 camera, not a new view, keeps the origin on the left (F11).',
          'Frame 2 = the P105 render (same camera by design), shown small so the image is not repeated.').save(os.path.join(OUT, 'p126.jpg'), quality=92)

def p134():
    """F14: three wide strips stacked (the bundle is a long thin shape in the far side shot, so frames are cropped to it)."""
    im = Image.new('RGB', (W, HH), VOID); d = ImageDraw.Draw(im)
    d.text((20, 70), 'B055 · the average arrives: it grows out of the origin through the middle of the bundle', font=fnt(25), fill=(235, 238, 245))
    srcs = [rimg(1341), rimg(1342), Image.open(os.path.join(U, 'v6work', 'render', 'p109.png')).convert('RGB')]
    labs = ['0.1 s "This middle arrow…": a warm-white arrow starts out of the far origin (a third of its length)',
            '≈0.8 s: it grows along the middle of the bundle, thicker than the others, which ease down',
            '≈1.6 s "…is their average.": full length and brightest; the coloured arrows at 60% (the P131 base)']
    for k, (f, l) in enumerate(zip(srcs, labs)):
        f = f.resize((W, HH), Image.LANCZOS).crop((40, 226, 1240, 366)).resize((1240, 125), Image.LANCZOS); y = 112 + k * 168
        im.paste(f, (20, y)); d.rectangle([20, y, 1260, y + 125], outline=(90, 110, 140), width=2)
        d.text((24, y + 130), l, font=fnt(21, False), fill=(200, 210, 225))
    d.text((20, HH - 76), 'Far side shot, origin left (the P131/P132 camera), so the new arrow is visibly in the middle (F14).', font=fnt(22, False), fill=(255, 210, 120))
    d.text((20, HH - 46), 'Recipe: ChatGPT computer/notes.py shot 50 (B055.md:196). Frames cropped to the bundle; full frame = P131.', font=fnt(20, False), fill=(170, 185, 205))
    banner(im); im.save(os.path.join(OUT, 'p134.jpg'), quality=92)

def boat_tag(im, xy, glow, ring=0):
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); f = ImageFont.truetype(SANS, 40); t = 'boatness'
    tw = d.textlength(t, font=f); x, y = xy[0] - tw / 2 - 14, xy[1] - 92
    g = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).rounded_rectangle([x - 14, y - 14, x + tw + 42, y + 74], 16, fill=(255, 236, 170, glow))
    base = Image.alpha_composite(im.convert('RGBA'), g.filter(ImageFilter.GaussianBlur(14)))
    if ring:
        rr = Image.new('RGBA', im.size, (0, 0, 0, 0)); cx, cy = x + tw / 2 + 14, y + 30
        ImageDraw.Draw(rr).ellipse([cx - ring, cy - ring * 0.55, cx + ring, cy + ring * 0.55], outline=(255, 240, 200, 170), width=4)
        base = Image.alpha_composite(base, rr.filter(ImageFilter.GaussianBlur(1.5)))
    d = ImageDraw.Draw(base); d.rounded_rectangle([x, y, x + tw + 28, y + 60], 7, fill=(242, 236, 214, 255), outline=(255, 246, 220, 255), width=3)
    d.text((x + 14, y + 6), t, font=f, fill=(40, 36, 30))
    for k in range(0, 16, 2): d.line([(xy[0], y + 60 + (xy[1] - y - 60) * k / 16), (xy[0], y + 60 + (xy[1] - y - 60) * (k + 1) / 16)], fill=(255, 246, 220), width=2)
    return base.convert('RGB')

def p135():
    pj = rproj(1350); fr = []
    for k, (glow, ring) in enumerate([(120, 0), (210, 120)]):
        f = rimg(1350).resize((W, HH), Image.LANCZOS); PLACED.clear()
        ax, ay = px(pj['average']); PLACED.append((ax - 160, ay - 170, ax + 160, ay + 6))
        for n, v in pj.items():
            if '@' in n or n in ('average', 'far_origin') or n.startswith(('axis', 'sphere')): continue
            f = tag(f, px(v), FW[n], size=22, alpha=0.35)
        f = boat_tag(f, (ax, ay), glow, ring); fr.append(f.crop((200, 60, 1280, 668)))
    strip(fr, ['"Still, you can guess what it means…": the other tags dim, the boatness tag keeps a steady warm glow',
               '"Hold on to that word.": one soft pulse ring from the boatness tag, then the steady glow stays into B056'],
          'B055 · the keepsake: boatness is the word to hold',
          'A setup with a visual hook (F16): this tag look comes back in Unit 10 (B091.2), reveal 1 of 4.',
          'Close on the tips (P106 camera); coloured arrows dimmed, the average bright; tag text = each tip\'s boat word.').save(os.path.join(OUT, 'p135.jpg'), quality=92)

def p131_132():
    """row 30145: the full wire set; P131 stream, P132 the last wire at top-centre as boatness lands (same layout as v6/v6e)."""
    base = C.load(os.path.join(U, 'v6work', 'render', 'p109.png')); im = base.copy()
    for i, x in enumerate([90 + i * 92 for i in range(13)]):
        s = C.wire(NAMES[i], h=58); im.paste(s, (int(x - s.width / 2), 64), s)
    C.note(im, 'B055 "Here in concept space, it stands for what these boats share": one wire diagram per boat arrow streams right→left across the top while the shaft holds', 676)
    banner(im); im.save(os.path.join(OUT, 'p131.jpg'), quality=92)
    pj = json.load(open(os.path.join(U, 'v6work', 'render', 'p109.proj.json'))); im = base.copy(); d = ImageDraw.Draw(im)
    for x, n in [(640, NAMES[-1]), (440, NAMES[-2]), (240, NAMES[-3])]:
        s = C.wire(n, h=70); im.paste(s, (int(x - s.width / 2), 58), s)
    ax, ay = pj['average'][0] * 1280, (1 - pj['average'][1]) * 720; tx, ty = 640, 150; f = fnt(34, False); w = d.textlength('boatness', font=f)
    d.rounded_rectangle([tx - w / 2 - 14, ty, tx + w / 2 + 14, ty + 50], 6, fill=(240, 232, 205), outline=(255, 246, 220), width=2); d.text((tx - w / 2, ty + 6), 'boatness', font=f, fill=(40, 36, 30))
    for k in range(0, 40, 2):
        p0 = (tx + (ax - tx) * k / 40, ty + 50 + (ay - ty - 50) * k / 40); p1 = (tx + (ax - tx) * (k + 1) / 40, ty + 50 + (ay - ty - 50) * (k + 1) / 40); d.line([p0, p1], fill=(255, 246, 220), width=2)
    C.note(im, '"We\'ll call it boatness.": the word lands top-centre as the LAST wire boat (yacht) passes it; its leader drops to the average arrow', 676)
    banner(im); im.save(os.path.join(OUT, 'p132.jpg'), quality=92)

def p120():
    """v7: the v6e P120 composition unchanged except its foot caption raised clear of the frame (fresh check v7 OFF)."""
    import inspect
    src = inspect.getsource(C.p120).replace('(20, HH - 28)', '(20, HH - 36)').replace('fw, fh = 492, 274', 'fw, fh = 468, 260')
    g = dict(vars(C)); exec(src, g); g['OUT'] = OUT; g['p120']()

ALL = {'p120': p120, 'recolour': recolour, 'p104': p104, 'p108': p108, 'p122': p122, 'p124': p124, 'p126': p126, 'p134': p134, 'p135': p135, 'p131_132': p131_132}
if __name__ == '__main__':
    w = sys.argv[1:] or ['all']
    for n, fn in ALL.items():
        if 'all' in w or n in w: fn(); print('composed', n)
