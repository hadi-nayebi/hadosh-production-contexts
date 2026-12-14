#!/usr/bin/env python3
"""Unit 5 v6e TARGET panels (v6e: no "13"/"thirteen" in any on-panel text, enforced by no13() on every ImageDraw.text call; P112 + P131 re-composed here from v6work renders; P120 from the v6b render). v6d: band() refuses captions over 2 lines; P107 caption shortened to fit; P121 tags kept inside each frame crop). v6c (fix round 2: P107 no cutter tag = print has none; P121 speed label + F4 lit axes; P123 ~35 deg off-axis, fading shafts). v6b: (fix round 1 of fresh_check_v6_independent.md). Code-placed from real renders; no balloons;
every panel keeps the blue 'TARGET — not yet in film' badge. Captions sit in a dark band BELOW the picture (P101 clip fix).
usage: compose_v6e.py [p101 p120 p114 p107 p121 p123 p133 p141 p112 p131 | all]"""
import sys, os, json, math, re, textwrap
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); U = os.path.dirname(H); R = os.path.join(U, 'v6cwork', 'render'); OUT = os.path.join(H, 'panels'); os.makedirs(OUT, exist_ok=True)   # v6e: same renders as v6c/v6b/v6 (no re-render)
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; F = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
SANS = '/usr/share/fonts/truetype/noto/NotoSans-Medium.ttf'; SANS = SANS if os.path.exists(SANS) else F
HAND = os.path.join(U, '..', 'unit-01', 'fonts', 'Kalam-Regular.ttf'); HAND = HAND if os.path.exists(HAND) else F
fnt = lambda s, b=True: ImageFont.truetype(FB if b else F, s)
VOID = (9, 11, 14); W, HH = 1280, 720
PHOTO2 = os.path.join(U, 'v6work', 'ref', 'speed_photo_cut321.jpg'); R6B = os.path.join(U, 'v6bwork', 'render'); R6 = os.path.join(U, 'v6work', 'render')
FLEET = os.path.expanduser('~/workspace/section-zero/assets-intake/computer/fleet')

# v6e guard (re-check round 4 OFF 4): the digit 13 / the word thirteen is banned in balloons, captions, notes, labels
# and spoken lines. Every string drawn on a panel goes through ImageDraw.text, so the check lives there and in band()/note().
BAN13 = re.compile(r'\b(13|thirteen)\b', re.I)
def no13(txt):
    if BAN13.search(str(txt)): raise ValueError('banned "13"/"thirteen" in on-panel text: %r' % (txt,))
    return txt
_draw_text = ImageDraw.ImageDraw.text
def _guarded_text(self, xy, text, *a, **k): no13(text); return _draw_text(self, xy, text, *a, **k)
ImageDraw.ImageDraw.text = _guarded_text

def banner(im, txt='TARGET — not yet in film'):
    d = ImageDraw.Draw(im); f = fnt(30); w = d.textlength(txt, font=f)
    d.rounded_rectangle([im.width - w - 46, 14, im.width - 14, 62], 10, fill=(30, 90, 200)); d.text((im.width - w - 30, 20), txt, font=f, fill='white')

def band(pic, txt, title=None):
    """picture scaled into the area above a 92 px caption band; every caption line fits inside the 1280x720 panel."""
    im = Image.new('RGB', (W, HH), VOID); top = 72 if title else 0; bh = 92; ah = HH - bh - top
    s = min(W / pic.width, ah / pic.height); pw, ph = int(pic.width * s), int(pic.height * s)
    im.paste(pic.resize((pw, ph), Image.LANCZOS), ((W - pw) // 2, top + (ah - ph) // 2)); d = ImageDraw.Draw(im)
    no13(txt); no13(title or '')   # v6e
    if title: d.text((20, 74 - 46), title, font=fnt(24), fill=(235, 238, 245))
    f = fnt(22, False); L = textwrap.wrap(txt, 104)
    if len(L) > 2: raise ValueError('band caption wraps to %d lines (max 2), shorten it: %r' % (len(L), txt))   # v6d: no silent truncation (P107 clip, re-check round 3)
    y = HH - bh + (bh - 30 * len(L)) // 2
    for i, l in enumerate(L): d.text((20, y + i * 30), l, font=f, fill=(185, 198, 215))
    banner(im); return im

def px(p, w=W, h=HH): return (p[0] * w, (1 - p[1]) * h)

PLACED = []
def tag(im, xy, text, size=20, alpha=1.0, off=(10, -30), box=None):
    """cream tag past its tip; tries offsets around the tip so no two tags overlap (PLACED); leader if moved far."""
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); f = ImageFont.truetype(SANS, size)
    tw = d.textlength(text, font=f); bw, bh = tw + 14, size * 1.3; best = None
    X0, Y0, X1, Y1 = box or (0, 0, im.width, im.height)   # v6d: optional visible box (P121 frames are cropped)
    for dist in (8, 20, 36, 56, 80):
        for ang in (-0.6, 0.6, -1.2, 1.2, 0, 3.14, -2.4, 2.4, -1.9, 1.9):
            cx = xy[0] + math.cos(ang) * (dist + bw / 2); cy = xy[1] + math.sin(ang) * (dist + bh / 2); x, y = cx - bw / 2, cy - bh / 2
            if x < X0 + 6 or y < Y0 + 6 or x + bw > X1 - 6 or y + bh > Y1 - 6: continue
            if not any(x < q[2] and q[0] < x + bw and y < q[3] and q[1] < y + bh for q in PLACED): best = (x, y, dist); break
        if best: break
    if best is None: best = (min(max(xy[0] + off[0], X0 + 6), X1 - bw - 6), min(max(xy[1] + off[1], Y0 + 6), Y1 - bh - 6), 0)
    x, y, dist = best; PLACED.append((x - 3, y - 3, x + bw + 3, y + bh + 3))
    if dist >= 36: d.line([(min(max(xy[0], x), x + bw), min(max(xy[1], y), y + bh)), xy], fill=(242, 236, 214, int(200 * alpha)), width=2)
    a = int(255 * alpha); d.rounded_rectangle([x, y, x + tw + 14, y + size * 1.3], 5, fill=(242, 236, 214, a), outline=(120, 110, 80, a))
    d.text((x + 7, y + 1), text, font=f, fill=(48, 44, 36, a)); base = im.convert('RGBA'); base.alpha_composite(lay); return base.convert('RGB')

def p101():
    """item 2 stage 1. Fix: caption in its own band (both lines in the PDF); the printed tags that the heads used to cover
    (houseboat, hovercraft, speedboat, yacht) are taken from the print-only twin render (same camera, p191) and laid
    ABOVE the tubes, so the tags lift with their arrows and stay readable."""
    a = Image.open(os.path.join(U, 'v6work', 'render', 'p101.png')).convert('RGB'); b = Image.open(os.path.join(R, 'p191.png')).convert('RGB')
    pj = json.load(open(os.path.join(R, 'p191.proj.json'))); w, h = a.size
    for n in ('houseboat', 'hovercraft', 'speedboat', 'yacht'):
        xs = [pj[f'{n}_{c}'][0] * w for c in ('tl', 'br', 'tr', 'bl')]; ys = [(1 - pj[f'{n}_{c}'][1]) * h for c in ('tl', 'br', 'tr', 'bl')]
        box = (int(min(xs)) - 2, int(min(ys)) - 2, int(max(xs)) + 3, int(max(ys)) + 3)
        patch = b.crop(box); sh = Image.new('RGB', patch.size, (0, 0, 0))
        a.paste(Image.blend(a.crop((box[0] + 3, box[1] + 3, box[2] + 3, box[3] + 3)), sh, 0.35), (box[0] + 3, box[1] + 3)); a.paste(patch, box[:2])
    im = band(a, 'B049 · the print comes close; its own arrows lift a hair off the paper as lit tubes, exactly on the printed lines. '
                 'The cream tags lift with them and sit on top, so no arrowhead covers a word.')
    im.save(os.path.join(OUT, 'p101.jpg'), quality=92)

def p120():
    """item 2, second photograph: REAL camera match (fit_p120.json): our lit 3D arrows rendered through the print's
    camera; origin pixel = print origin, every tip on its printed tip. Four steps; title fits the panel."""
    ph = Image.open(PHOTO2).convert('RGBA'); ar = Image.open(os.path.join(R6B, 'p120.png')).convert('RGBA')   # v6e: the v6b render (missing from v6cwork/render)
    s1 = ph.convert('RGB')
    s2 = ph.copy(); s2.alpha_composite(ar); s2 = s2.convert('RGB')
    dark = Image.new('RGBA', ph.size, VOID + (255,)); s3 = Image.blend(dark, ph, 0.28); s3.alpha_composite(ar); s3 = s3.convert('RGB')
    s4 = dark.copy(); s4.alpha_composite(ar); s4 = s4.convert('RGB')
    im = Image.new('RGB', (W, HH), VOID); d = ImageDraw.Draw(im)
    d.text((20, 78), 'B050 · second photograph: 3D turned to the print, shown, dissolved, arrows kept', font=fnt(25), fill=(235, 238, 245))
    fw, fh = 492, 274; x0 = (W - 2 * fw - 28) // 2; pos = [(x0, 122), (x0 + fw + 28, 122), (x0, 122 + fh + 16), (x0 + fw + 28, 122 + fh + 16)]
    labs = ['1 · the speed print comes close (cut frame 321.3 s)', '2 · our lit 3D arrows ON its arrows: same origin, same tips',
            '3 · print fades to ~28%, arrows stay put', '4 · print gone: only its arrows (no flip)']
    for (x, y), fr, l in zip(pos, (s1, s2, s3, s4), labs):
        im.paste(fr.resize((fw, fh), Image.LANCZOS), (x, y)); d.rectangle([x, y, x + fw, y + fh], outline=(90, 110, 140), width=2)
        d.rounded_rectangle([x + 6, y + fh - 30, x + 8 + d.textlength(l, font=fnt(17, False)) + 10, y + fh - 6], 6, fill=(9, 11, 14))
        d.text((x + 12, y + fh - 28), l, font=fnt(17, False), fill=(220, 228, 238))
    F = json.load(open(os.path.join(H, 'fit_p120.json')))
    d.text((20, HH - 28), f"camera fitted to the print (lens {F['lens_mm']:.0f} mm): origin on the printed origin, every printed tip on our tip (fit_p120.json)", font=fnt(18, False), fill=(170, 185, 205))
    banner(im); im.save(os.path.join(OUT, 'p120.jpg'), quality=92)

def wrap(rn, out, txt, src=R):
    band(Image.open(os.path.join(src, 'p%d.png' % rn)).convert('RGB'), txt).save(os.path.join(OUT, out), quality=92)

def p114():
    wrap(114, 'p114.jpg', 'B056 "toward the local origin": the SAME ghosted marker as P111-P113 reappears where the fan opens (one marker, no other glow); '
                         'camera off-axis so every head is a cone, then it settles toward the axis (P141)')

def p107():
    """F2 + F3: B049.1 end: print gone, camera eased oblique, the print's own cream tags ride with their tips at ~45%."""
    PLACED.clear(); im = Image.open(os.path.join(R, 'p107.png')).convert('RGB').resize((W, HH), Image.LANCZOS); pj = json.load(open(os.path.join(R, 'p107.proj.json')))
    for n, v in pj.items():
        if '@' in n or n.startswith(('axis', 'sphere')): continue
        if n == 'cutter': continue   # v6c: the print has no cutter tag (P2: unlabelled dot; P101: 12 tags), so its arrow stays untagged here too
        im = tag(im, px(v), n, size=19, alpha=0.5)
    band(im, 'B049.1 (silent) · print gone; camera eased from top-down to a low oblique angle; the arrows stand as objects. '
             'The print\'s 12 tags ride with their tips, dimmed; cutter stays untagged, as on the print').save(os.path.join(OUT, 'p107.jpg'), quality=92)   # v6d: (F2, F3) moved to the panel label (target_for)

def p121():
    """F6 + F4: B051 one continuous orbit from the print camera to a 3/4 view; same arrows, same colours, tags ride on their own tips."""
    im = Image.new('RGB', (W, HH), VOID); d = ImageDraw.Draw(im)
    d.text((20, 66), 'B051 · one continuous orbit: tags ride on their own tips, nothing reshuffles', font=fnt(25), fill=(235, 238, 245))
    fw, fh = 480, 270; labs = ['0.0 s: P120 end view', '≈1.1 s: orbit 35°', '≈2.2 s: 3/4 view, 3 dim lit axes']
    for k in range(3):
        fr = Image.open(os.path.join(R, 'p%d.png' % (1210 + k))).convert('RGB').resize((W, HH), Image.LANCZOS)
        pj = json.load(open(os.path.join(R, 'p%d.proj.json' % (1210 + k))))
        PLACED.clear(); labs_ax = []
        if k == 2:   # v6c: axis labels + the vertical speed axis are reserved BEFORE the tags, so no tag covers the speed cone or its label
            hf = ImageFont.truetype(HAND, 36); dd = ImageDraw.Draw(fr)
            for a in ('size', 'history', 'speed'):
                if 'axis-' + a not in pj: continue
                x_, y_ = px(pj['axis-' + a]); tw = dd.textlength(a, font=hf)
                if a == 'speed':
                    ox, oy = px(pj['origin']); x_, y_ = x_ - tw - 20, max(y_ - 4, 140)   # label left of the speed cone, inside the crop (top 126)
                    PLACED.append((ox - 22, y_ - 6, ox + 22, oy - 40))                     # the speed shaft + cone column
                PLACED.append((x_ - 6, y_ - 4, x_ + tw + 6, y_ + 48)); labs_ax.append((x_, y_, a))
        for n in ('runabout', 'speedboat', 'trireme', 'carrack', 'houseboat'):   # five tags followed through the move (every tag rides in film)
            fr = tag(fr, px(pj[n]), n, size=30, box=(224, 126, 1056, 594))   # v6d: keep every tag inside the frame crop (carrack was clipped)
        for x_, y_, a in labs_ax: ImageDraw.Draw(fr).text((x_, y_), a, font=ImageFont.truetype(HAND, 36), fill=(214, 220, 232))
        x, y = [(20, 104), (540, 104), (20, 104 + fh + 40)][k]; fr = fr.crop((224, 126, 1056, 594)); im.paste(fr.resize((fw, fh), Image.LANCZOS), (x, y)); d.rectangle([x, y, x + fw, y + fh], outline=(90, 110, 140), width=2)
        d.text((x + 4, y + fh + 6), labs[k], font=fnt(20, False), fill=(200, 210, 225))
        if k == 0: d.polygon([(x + fw + 6, y + fh // 2 - 10), (x + fw + 26, y + fh // 2), (x + fw + 6, y + fh // 2 + 10)], fill=(255, 243, 196))
    for i, l in enumerate(textwrap.wrap('Same arrows and colours as the speed print (P120). The camera never cuts: P7 → P8 → P9 become one move.', 46)):
        d.text((540, 440 + i * 32), l, font=fnt(22, False), fill=(255, 210, 120))
    for i, l in enumerate(textwrap.wrap('Five tags are tracked here across the three frames; in the film every tag rides on its tip.', 52)):
        d.text((540, 560 + i * 28), l, font=fnt(20, False), fill=(170, 185, 205))
    banner(im); im.save(os.path.join(OUT, 'p121.jpg'), quality=92)

def p123():
    wrap(123, 'p123.jpg', 'B052.1 "Keep the tips where they are, and follow the arrows back": camera ~39° off axis, cones show their sides; '
                         'shafts fade into the dark; far origin out of frame: no meeting point, no glow (F9, F10)')

def p133():
    """F15: kind·ness / dark·ness / boat·ness stacked as a column, the ·ness parts aligned; boat· is the odd one out."""
    base = Image.open(os.path.join(U, 'v5work', 'render', 'p24.png')).convert('RGB').resize((W, HH), Image.LANCZOS)
    pj = json.load(open(os.path.join(U, 'v5work', 'render', 'p24.proj.json'))); ax, ay = px(pj['average'])
    d = ImageDraw.Draw(base, 'RGBA'); hf = ImageFont.truetype(HAND, 46); sf = ImageFont.truetype(SANS, 40)
    cx = 960; y0 = 170; rows = [('kind', hf, (236, 232, 218, 235)), ('dark', hf, (236, 232, 218, 235)), ('boat', sf, (48, 44, 36, 255))]
    for i, (word, f, col) in enumerate(rows):
        y = y0 + i * 78; tw = d.textlength(word, font=f)
        if word == 'boat':
            tot = tw + d.textlength('·ness', font=sf)
            g = Image.new('RGBA', base.size, (0, 0, 0, 0)); ImageDraw.Draw(g).rounded_rectangle([cx - tw - 22, y - 12, cx + tot - tw + 22, y + 62], 12, fill=(255, 236, 170, 110))
            base = Image.alpha_composite(base.convert('RGBA'), g.filter(ImageFilter.GaussianBlur(10))); d = ImageDraw.Draw(base, 'RGBA')
            d.rounded_rectangle([cx - tw - 12, y - 4, cx + d.textlength('·ness', font=sf) + 12, y + 56], 6, fill=(242, 236, 214, 255), outline=(120, 110, 80, 255))
            d.text((cx - tw, y), word, font=sf, fill=col); d.text((cx, y), '·ness', font=sf, fill=col)
        else:
            d.text((cx - tw, y), word, font=f, fill=col); d.text((cx, y), '·ness', font=f, fill=col)
    for k in range(0, 30, 2):   # dashed leader from the boat·ness tag to the average arrow tip
        sx, sy = cx - d.textlength('boat', font=sf) - 12, y0 + 156 + 26; p0 = (sx + (ax - sx) * k / 30, sy + (ay - sy) * k / 30); p1 = (sx + (ax - sx) * (k + 1) / 30, sy + (ay - sy) * (k + 1) / 30); d.line([p0, p1], fill=(255, 246, 220, 200), width=2)
    band(base.convert('RGB'), 'B055 "Ness usually goes on qualities, like kindness or darkness, not on things like boats": the three stack as a column, '
                              '·ness aligned; boat· (a thing, not a quality) is the odd one, glowing (F15)').save(os.path.join(OUT, 'p133.jpg'), quality=92)

def p141():
    """F13 payoff on the v6b marker render (P114 identity, no stray glow): second print ghost at 20%, its origin on the marker."""
    base = Image.open(os.path.join(R, 'p1141.png')).convert('RGB').resize((W, HH), Image.LANCZOS); pj = json.load(open(os.path.join(R, 'p1141.proj.json')))
    mx, my = px(pj['marker']); phc = Image.open(PHOTO2).convert('RGB'); sc = 1.15; phc = phc.resize((int(phc.width * sc), int(phc.height * sc)))
    ph = Image.new('RGB', (W, HH), (0, 0, 0)); ph.paste(phc, (int(mx - 499 * sc), int(my - 239 * sc)))
    im = Image.blend(base, ph, 0.2); im = Image.fromarray(np.maximum(np.asarray(im), np.asarray(base)))
    band(im, 'B056 "…the pattern from our second photograph comes back into view": ghost of the second print at 20%, its origin on the marker, '
             'under the opened fan for ~1 s, then gone (F13)').save(os.path.join(OUT, 'p141.jpg'), quality=92)

def note(im, txt, y=None):
    """v6 caption over the bottom of the picture (as compose_v6.note), now guarded: no 13, at most 2 lines."""
    no13(txt); d = ImageDraw.Draw(im); f = fnt(22, False); L = textwrap.wrap(txt, 100)
    if len(L) > 2: raise ValueError('note wraps to %d lines (max 2), shorten it: %r' % (len(L), txt))
    y = im.height - 14 - 30 * len(L)
    for i, l in enumerate(L): d.text((20, y + i * 30), l, font=f, fill=(170, 185, 205))

def load(p): return Image.open(p).convert('RGB').resize((W, HH), Image.LANCZOS)

def p112():
    """v6e: P112 re-composed from the v6 render exactly as compose_v6 did; caption drops the digit."""
    im = load(os.path.join(R6, 'p112.png'))
    note(im, '"…where they differ only at their tips": camera on the marker, the short arrows fan in 3 local directions', 676)
    banner(im); im.save(os.path.join(OUT, 'p112.jpg'), quality=92)

WIRES = ['canoe', 'coracle', 'cutter', 'galleon', 'houseboat', 'hovercraft', 'kayak', 'longship', 'runabout', 'trireme', 'yacht']  # 11 wires exist; carrack + speedboat owed (B055.md:418)
def wire(n, h=70):
    s = Image.open(os.path.join(FLEET, n + '.png')).convert('RGBA'); w = int(s.width * h / s.height); s = s.resize((w, h), Image.LANCZOS)
    a = np.asarray(s).astype(float); a[..., :3] = np.clip(a[..., :3] * 1.38 + 12, 0, 255); return Image.fromarray(a.astype('uint8'))

def p131():
    """v6e: P131 re-composed from the v6 render + fleet wires exactly as compose_v6.t3('a'); caption drops the digit."""
    im = load(os.path.join(R6, 'p109.png'))
    for i, x in enumerate([130 + i * 150 for i in range(9)]):
        s = wire(WIRES[i % len(WIRES)]); im.paste(s, (int(x - s.width / 2), 58), s)
    note(im, 'B055 "This middle arrow is their average": wire diagrams of the boats stream right→left across the top while the whole shaft holds', 676)
    banner(im); im.save(os.path.join(OUT, 'p131.jpg'), quality=92)

if __name__ == '__main__':
    w = sys.argv[1:] or ['all']
    if 'selftest' in w:   # planted cases: each must raise
        for bad in ('13 tips', 'the Thirteen boats', 'all 13.'):
            try: no13(bad); print('GUARD FAILED', bad); sys.exit(1)
            except ValueError: pass
        for ok in ('F13', 'P113', 'B013x', '1300 px'): no13(ok)
        try: ImageDraw.Draw(Image.new('RGB', (10, 10))).text((0, 0), 'thirteen', fill='white'); print('GUARD FAILED draw'); sys.exit(1)
        except ValueError: pass
        print('selftest ok: 4 planted bad strings refused, F13/P113/B013x/1300 px allowed'); sys.exit(0)
    for n, fn in [('p101', p101), ('p120', p120), ('p114', p114), ('p107', p107), ('p121', p121), ('p123', p123), ('p133', p133), ('p141', p141), ('p112', p112), ('p131', p131)]:
        if n in w or 'all' in w:
            try: fn(); print('ok', n)
            except FileNotFoundError as e: print('MISSING', n, e)
