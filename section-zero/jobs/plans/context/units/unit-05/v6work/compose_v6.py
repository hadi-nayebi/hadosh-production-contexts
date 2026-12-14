#!/usr/bin/env python3
"""Unit 5 v6 TARGET panel composites (code-placed from real assets; no balloons; banner 'TARGET — not yet in film').
usage: compose_v6.py <which...>   which in: t1 t2b t3a t3b f13 all"""
import sys, os, json, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); U = os.path.dirname(H); OUT = os.path.join(H, 'panels'); os.makedirs(OUT, exist_ok=True)
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; F = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
fnt = lambda s, b=True: ImageFont.truetype(FB if b else F, s)
PRINT = os.path.join(U, 'v4work', 'photo_print.png'); FLEET = os.path.expanduser('~/workspace/section-zero/assets-intake/computer/fleet')
VOID = (9, 11, 14)
def banner(im, txt='TARGET — not yet in film'):
    d = ImageDraw.Draw(im); f = fnt(30); w = d.textlength(txt, font=f)
    d.rounded_rectangle([im.width - w - 46, 14, im.width - 14, 62], 10, fill=(30, 90, 200)); d.text((im.width - w - 30, 20), txt, font=f, fill='white')
def note(im, txt, y=None):
    import textwrap
    d = ImageDraw.Draw(im); f = fnt(22, False); L = textwrap.wrap(txt, 100); y = im.height - 14 - 30 * len(L)
    for i, l in enumerate(L): d.text((20, y + i * 30), l, font=f, fill=(170, 185, 205))
def glow_dot(im, c, r, col=(255, 243, 196)):
    g = Image.new('RGB', im.size, (0, 0, 0)); d = ImageDraw.Draw(g)
    for k in range(12, 0, -1):
        rr = r * (1 + k * 0.5); a = int(255 * (0.08 + 0.92 * (1 - k / 12) ** 2))
        d.ellipse([c[0] - rr, c[1] - rr, c[0] + rr, c[1] + rr], fill=tuple(int(v * a / 255) for v in col))
    g = g.filter(ImageFilter.GaussianBlur(r * 0.6))
    return Image.fromarray(__import__('numpy').maximum(__import__('numpy').asarray(im), __import__('numpy').asarray(g)))
def load(p, size=(1280, 720)): return Image.open(p).convert('RGB').resize(size, Image.LANCZOS)

def t1():
    """item 1: camera push into the screen + dot growing into the FIRST photograph, one continuous move, one speed."""
    W, Hh = 1280, 720; im = Image.new('RGB', (W, Hh), VOID); fw, fh = 300, 169; y0 = 150
    p1 = load(os.path.join(U, 'panels_v5', 'p01.jpg'))
    frames = []
    frames.append(p1.crop((150, 60, 1130, 611)).resize((fw, fh)))                      # 0.0 s: screen approaching (hinge comic)
    a = Image.new('RGB', (fw, fh), VOID); a = glow_dot(a, (fw // 2, fh // 2), 3); frames.append(a)  # 0.8 s: screen = frame, dot
    pr = Image.open(PRINT).convert('RGB')
    for sc in (0.22, 0.62):                                                           # 1.6 s / 2.4 s: dot opens into the print
        b = Image.new('RGB', (fw, fh), VOID); w = int(fw * sc); h = int(w * pr.height / pr.width)
        b.paste(pr.resize((w, h), Image.LANCZOS), ((fw - w) // 2, (fh - h) // 2)); b = glow_dot(b, (fw // 2, fh // 2), 1.5); frames.append(b)
    d = ImageDraw.Draw(im); labels = ['0.0 s camera pushes into the screen', '≈0.8 s screen fills frame: the dot', '≈1.6 s dot opens into the print', '≈2.4 s print near full: P2']
    for i, fr in enumerate(frames):
        x = 20 + i * (fw + 13); im.paste(fr, (x, y0)); d.rectangle([x, y0, x + fw, y0 + fh], outline=(90, 110, 140), width=2)
        for j, l in enumerate(__import__('textwrap').wrap(labels[i], 26)): d.text((x + 4, y0 + fh + 10 + j * 26), l, font=fnt(20, False), fill=(200, 210, 225))
        if i < 3: d.polygon([(x + fw + 2, y0 + fh // 2 - 8), (x + fw + 11, y0 + fh // 2), (x + fw + 2, y0 + fh // 2 + 8)], fill=(255, 243, 196))
    # one ease curve under all four = one speed, no hold
    gx0, gx1, gy0, gy1 = 40, 1240, 470, 640; d.line([gx0, gy1, gx1, gy1], fill=(90, 100, 120), width=2); d.line([gx0, gy0, gx0, gy1], fill=(90, 100, 120), width=2)
    pts = [(gx0 + (gx1 - gx0) * t, gy1 - (gy1 - gy0) * (t * t * (3 - 2 * t))) for t in [k / 60 for k in range(61)]]
    d.line(pts, fill=(255, 210, 120), width=5)
    d.text((gx0 + 12, gy0 - 6), 'camera depth + dot→print scale on ONE ease (no hold on the dot, no pop)', font=fnt(22), fill=(255, 210, 120))
    d.text((gx0 + 12, gy0 + 26), 'cut reference: dot held ~3 s (305.5–308.5 s), then a tile pops in = the fault', font=fnt(20, False), fill=(200, 120, 120))
    d.text((20, 80), 'B048 → B049 · computer into the first photograph, one move', font=fnt(28), fill=(235, 238, 245))
    banner(im); im.save(os.path.join(OUT, 'p100.jpg'), quality=92)

def t2b():
    """item 2b: second (speed) photograph: 3D arrows turned to its camera, photo appears, then vanishes leaving its arrows."""
    W, Hh = 1280, 720; im = Image.new('RGB', (W, Hh), VOID); d = ImageDraw.Draw(im)
    cut = Image.open('/tmp/u5/cut/c2_321.3.jpg').convert('RGB') if os.path.exists('/tmp/u5/cut/c2_321.3.jpg') else None
    ph = Image.open(os.path.join(H, 'ref', 'speed_photo_cut321.jpg')).convert('RGB')
    r104 = Image.open(os.path.join(H, 'render', 'p104.png')).convert('RGB')
    fw, fh = 400, 225; y0 = 190
    a = r104.resize((fw, fh)); b = Image.blend(ph.resize((fw, fh)), r104.resize((fw, fh)), 0.45); c = ph.resize((fw, fh))
    seq = [(c, '1 · the speed photograph comes close (workshop print)'), (b, '2 · its arrows lift out as lit 3D arrows, same camera angle'), (a, '3 · print background gone: only its arrows stay')]
    for i, (fr, l) in enumerate(seq):
        x = 20 + i * (fw + 20); im.paste(fr, (x, y0)); d.rectangle([x, y0, x + fw, y0 + fh], outline=(90, 110, 140), width=2)
        for j, ll in enumerate(__import__('textwrap').wrap(l, 34)): d.text((x + 4, y0 + fh + 12 + j * 28), ll, font=fnt(22, False), fill=(200, 210, 225))
    d.text((20, 80), 'B050 · second photograph: orient the 3D to the photo, show it, dissolve it, keep its arrows', font=fnt(26), fill=(235, 238, 245))
    d.text((20, 560), 'No flip: the 3D camera is set to the photograph\'s viewpoint BEFORE the print appears, so arrows never jump.', font=fnt(22, False), fill=(255, 210, 120))
    d.text((20, 600), 'Stage 2 here is a blend sketch; the exact camera match to the print is the film job (row in LAYER family).', font=fnt(20, False), fill=(170, 185, 205))
    banner(im); im.save(os.path.join(OUT, 'p120.jpg'), quality=92)

NAMES13 = ['canoe', 'coracle', 'cutter', 'galleon', 'houseboat', 'hovercraft', 'kayak', 'longship', 'runabout', 'trireme', 'yacht']  # 11 of the 13 exist as wires; carrack + speedboat owed (B055.md:418)
def wire(n, h=70):
    s = Image.open(os.path.join(FLEET, n + '.png')).convert('RGBA'); w = int(s.width * h / s.height); s = s.resize((w, h), Image.LANCZOS)
    import numpy as np
    a = np.asarray(s).astype(float); a[..., :3] = np.clip(a[..., :3] * 1.38 + 12, 0, 255); return Image.fromarray(a.astype('uint8'))
def stream(im, xs, last_centre=False):
    for i, x in enumerate(xs):
        if x is None: continue
        s = wire(NAMES13[i % len(NAMES13)]); im.paste(s, (int(x - s.width / 2), 58), s)
def t3(stage):
    base = load(os.path.join(H, 'render', 'p109.png')); pj = json.load(open(os.path.join(H, 'render', 'p109.proj.json')))
    im = base.copy(); d = ImageDraw.Draw(im)
    if stage == 'a':
        xs = [130 + i * 150 for i in range(9)]; stream(im, xs)
        note(im, 'B055 "This middle arrow is their average": wire diagrams of the 13 boats stream right→left across the top while the whole shaft holds', 676)
    else:
        xs = [None] * 10 + [640]; stream(im, xs); stream(im, [None] * 9 + [440, None])
        ax, ay = pj['average'][0] * 1280, (1 - pj['average'][1]) * 720
        tx, ty = 640, 150; f = fnt(34, False); w = d.textlength('boatness', font=f)
        d.rounded_rectangle([tx - w / 2 - 14, ty, tx + w / 2 + 14, ty + 50], 6, fill=(240, 232, 205), outline=(255, 246, 220), width=2)
        d.text((tx - w / 2, ty + 6), 'boatness', font=f, fill=(40, 36, 30))
        for k in range(0, 40, 2):
            p0 = (tx + (ax - tx) * k / 40, ty + 50 + (ay - ty - 50) * k / 40); p1 = (tx + (ax - tx) * (k + 1) / 40, ty + 50 + (ay - ty - 50) * (k + 1) / 40); d.line([p0, p1], fill=(255, 246, 220), width=2)
        note(im, '"We\'ll call it boatness.": the word lands top-centre as the LAST wire boat passes it, its leader drops to the average arrow', 676)
    banner(im); im.save(os.path.join(OUT, 'p13%d.jpg' % (1 if stage == 'a' else 2)), quality=92)

def f13():
    """flag F13: B056 payoff: the second photograph's tag pattern fades in registered under the marker fan, then fades."""
    base = load(os.path.join(H, 'render', 'p114.png')); ph = Image.open(os.path.join(H, 'ref', 'speed_photo_cut321.jpg')).convert('RGB').resize((1280, 720))
    pj = json.load(open(os.path.join(H, 'render', 'p114.proj.json'))); mx, my = pj['marker'][0] * 1280, (1 - pj['marker'][1]) * 720
    phc = Image.open(os.path.join(H, 'ref', 'speed_photo_cut321.jpg')).convert('RGB'); sc = 1.15; phc = phc.resize((int(phc.width * sc), int(phc.height * sc)))
    ox, oy = 498 * sc, 237 * sc; ph = Image.new('RGB', (1280, 720), (0, 0, 0)); ph.paste(phc, (int(mx - ox), int(my - oy)))
    im = Image.blend(base, ph, 0.2); im = Image.fromarray(__import__('numpy').maximum(__import__('numpy').asarray(im), __import__('numpy').asarray(base)))
    note(im, 'B056 "…the pattern from our second photograph comes back into view": ghost of the second print (20%, its origin on the marker) under the opened fan for ~1 s, then gone', 676)
    banner(im); im.save(os.path.join(OUT, 'p141.jpg'), quality=92)

def wrap_render(pn, out, txt):
    im = load(os.path.join(H, 'render', 'p%d.png' % pn)); note(im, txt, 676); banner(im); im.save(os.path.join(OUT, out), quality=92)

if __name__ == '__main__':
    w = sys.argv[1:] or ['all']
    if 't1' in w or 'all' in w: t1()
    if 't2b' in w or 'all' in w: t2b()
    if 't3a' in w or 'all' in w: t3('a')
    if 't3b' in w or 'all' in w: t3('b')
    if 'f13' in w or 'all' in w: f13()
    if 'renders' in w or 'all' in w:
        for pn, out, txt in [(101, 'p101.jpg', 'B049 · the print comes close; its own arrows lift a hair off the paper as lit tubes, exactly on the printed lines'),
                             (102, 'p102.jpg', 'B049 · the print background fades (25%); the arrows stay registered, same camera, no flip'),
                             (103, 'p103.jpg', 'B049.1 · print gone; only its arrows remain where the print drew them, then the camera eases oblique'),
                             (105, 'p105.jpg', 'B053 · zoom WAY out: the whole shaft; tips differ by ~3% of the length: one direction'),
                             (106, 'p106.jpg', 'B053 → B053.1 · zoom back IN at the tips: the small separation the far shot hid'),
                             (110, 'p110.jpg', 'B053.1 "As straight lines from the distant origin": far shot, one straight bundle'),
                             (111, 'p111.jpg', '"Or curving in toward a local origin": a ghosted origin marker splits off and glides up the shaft'),
                             (112, 'p112.jpg', '"…where they differ only at their tips": camera on the marker, 13 short arrows fan in 3 local directions'),
                             (113, 'p113.jpg', '"We\'ll stay with the straight lines…": the marker slides back home, the fan collapses'),
                             (114, 'p114.jpg', 'B056 "toward the local origin": the same marker reappears and the fan opens into the second photograph pattern')]:
            if os.path.exists(os.path.join(H, 'render', 'p%d.png' % pn)): wrap_render(pn, out, txt)
