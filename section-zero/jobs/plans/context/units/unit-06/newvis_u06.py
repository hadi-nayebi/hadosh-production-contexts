#!/usr/bin/env python3
"""Unit 6 v1 NEW VISUAL bases (Hadi 2026-12-13 00:23, UNIT.md § 80% GATE = ACTUAL VISUALS): where our film has no picture yet
(B059.1 slot machine not built, B060's new axes not built, B063 copy-and-grow not built, B065 cluster not built) a NEW panel is
composed BY CODE from our own staging frames + the staging JSON geometry (fan origin, boatness/houseboat tips, step, house arrow),
so it is an extension of our established shots, not an invention. Each base then gets the same comic restyle as every film panel
(PROMPTS.md), and every word placed here is restored pixel-exact after grading (restore_boxes_v1.json entries written below).
Sources: HADI_WALKTHROUGH_20261211-1352.md step 13 ("scrolling three choice slot machine ... chooses three values and then these
arrows they change ... land on the one that organizes them based on purpose") and step 14 (purpose direction = direction of the
house, grow it, reveal the house vector when we zoom at it); assets-intake/computer/purpose_return.py (groups sport/patrol/
transport/home, purpose is a combination, cluster of house arrows with spread around the mean, home_space house_plane spread);
TRANSCRIPT_LOCKED.md B059.1/B060/B063/B065. Labelled 'NEW VISUAL (not yet in film)' on the page by build_pdf_u06.py.
Writes groundtruth/v1/newvis/pNN.jpg (+ copies over nocap_p/pNN.jpg after keeping the film nocap as nocap_p/pNN_film.jpg)."""
import os, json, math, shutil, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(H, 'groundtruth/v1'); NV = os.path.join(G, 'newvis'); os.makedirs(NV, exist_ok=True)
W, HH = 1280, 720
FR = os.path.join(G, 'nocap_p')
def film(n):
    p = os.path.join(FR, f'p{n:02d}_film.jpg')
    if not os.path.exists(p): shutil.copy(os.path.join(FR, f'p{n:02d}.jpg'), p)
    return Image.open(p).convert('RGB')
F_REG = '/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf'; F_SB = '/usr/share/fonts/truetype/noto/NotoSans-SemiBold.ttf'
LAB = (203, 215, 207)                     # b057 axis-label ink, measured from assets/computer/b057/label-speed.png
VOID = None
def void_bg():
    # empty computer void from our own frame (P16 = B063 void only), used to paint out labels
    return Image.open(os.path.join(FR, 'p16_film.jpg') if os.path.exists(os.path.join(FR, 'p16_film.jpg')) else os.path.join(FR, 'p16.jpg')).convert('RGB')
def erase(im, box, pad=6):
    x, y, w, h = box; v = void_bg(); b = (int(x - pad), int(y - pad), int(x + w + pad), int(y + h + pad))
    im.paste(v.crop(b), b[:2])
RB = json.load(open(os.path.join(H, 'restore_boxes_v1.json')))
NEWBOX = {}
def text(im, xy, s, size, col=LAB, font=F_REG, anchor='mm', n=None):
    d = ImageDraw.Draw(im); f = ImageFont.truetype(font, size); d.text(xy, s, font=f, fill=col, anchor=anchor)
    bb = d.textbbox(xy, s, font=f, anchor=anchor)
    if n is not None: NEWBOX.setdefault(str(n), []).append([bb[0], bb[1], bb[2] - bb[0], bb[3] - bb[1]])
    return bb
def arrow(d, a, b, col, w=4.6, head=18, edge=None):
    ax, ay = a; bx, by = b; L = math.hypot(bx - ax, by - ay); ux, uy = (bx - ax) / L, (by - ay) / L
    sx, sy = bx - ux * head, by - uy * head
    if edge: d.line([a, (sx, sy)], fill=edge, width=int(w * 2.1))
    d.line([a, (sx, sy)], fill=col, width=int(round(w)))
    px, py = -uy, ux
    d.polygon([(bx, by), (sx + px * head * .45, sy + py * head * .45), (sx - px * head * .45, sy - py * head * .45)], fill=col)
def dashed(d, a, b, col, w=4, dash=9, gap=6, head=8):
    ax, ay = a; bx, by = b; L = math.hypot(bx - ax, by - ay); ux, uy = (bx - ax) / L, (by - ay) / L; s = 0
    while s < L - head:
        e = min(s + dash, L - head); d.line([(ax + ux * s, ay + uy * s), (ax + ux * e, ay + uy * e)], fill=col, width=w); s += dash + gap
    px, py = -uy, ux; sx, sy = bx - ux * head * 1.6, by - uy * head * 1.6
    d.polygon([(bx, by), (sx + px * head * .6, sy + py * head * .6), (sx - px * head * .6, sy - py * head * .6)], fill=col)
AX = {'speed': [569.5, 68.8, 141, 58], 'size': [944.0, 357.4, 94, 58], 'age': [311.4, 375.6, 93, 58]}
# ---------- slot machine (three windows, top centre, where the B059 '?' slots sat: y 80) ----------
WIN = [(330, 'price'), (640, 'carrying'), (950, 'time on board')]
def slot_strip(im, n, landed):
    d = ImageDraw.Draw(im, 'RGBA')
    d.rounded_rectangle([170, 26, 1110, 132], 18, fill=(18, 24, 30, 235), outline=(96, 110, 118, 255), width=2)
    rolls = [['weight', 'colour', 'price', 'length'], ['crew', 'engine', 'carrying', 'sails'], ['hull', 'age', 'time on board', 'speed']]
    for (cx, word), roll in zip(WIN, rolls):
        d.rounded_rectangle([cx - 140, 38, cx + 140, 120], 10, fill=(8, 12, 16, 255), outline=(150, 160, 160, 255), width=2)
        if landed:
            d.rectangle([cx - 136, 62, cx + 136, 96], fill=(36, 46, 52, 255))
            text(im, (cx, 79), word, 32, n=n)
            text(im, (cx, 47), roll[1], 18, col=(80, 88, 90), n=None); text(im, (cx, 112), roll[3], 18, col=(80, 88, 90), n=None)
        else:
            lay = Image.new('RGB', (276, 78), (8, 12, 16)); ld = ImageDraw.Draw(lay)
            spin = [w for w in roll if w != word]                                   # still rolling: the landing word is not shown yet
            for k, wd in enumerate(spin + spin[:1]):
                ld.text((138, 8 + k * 30), wd, font=ImageFont.truetype(F_REG, 30), fill=LAB, anchor='mm')
            lay = lay.resize((276, 4), Image.BOX).resize((276, 78), Image.BICUBIC).filter(ImageFilter.GaussianBlur(2))   # strong vertical smear = dial spinning
            im.paste(lay, (cx - 138, 40))
        d = ImageDraw.Draw(im, 'RGBA')
    # lever on the right, the visual cue of a slot machine
    d.line([(1124, 104), (1150, 52)], fill=(150, 160, 160, 255), width=6); d.ellipse([1138, 34, 1164, 60], fill=(230, 183, 94, 255))
    if not landed: NEWBOX.setdefault(str(n), [])
def p08():   # B059.1 'So let's choose a different three.' + ~2 s roll: dials spinning, old axis words gone, arrows start to change
    im = film(7)
    for k in ('speed', 'size', 'age'): erase(im, AX[k])
    # arrows begin to change while the dials roll: faint ghost of the purpose pose the fan will land on (our own B061 frame)
    gh = film(11).copy()
    for b in RB['11']: erase(gh, b, pad=10)
    for b in [[959.0, 92.5, 292, 95], [519, 50, 140, 60], [460, 40, 220, 80]]: erase(gh, b, pad=4)
    g = np.asarray(gh, float); a = np.asarray(im, float); m = ((g.max(2, keepdims=True) - g.min(2, keepdims=True)) > 45) * 0.24   # coloured arrows only, no grey leaders
    im = Image.fromarray((a * (1 - m) + g * m).clip(0, 255).astype('uint8'))
    slot_strip(im, 8, landed=False)
    return im
def p09():   # B060 sentence 1 'Try price, how much a boat can carry, and the time people spend on board.': dials land, axes renamed
    im = film(7)
    for k in ('speed', 'size', 'age'): erase(im, AX[k])
    slot_strip(im, 9, landed=True)
    text(im, (640, 152), 'price', 30, n=9)                    # the up axis (was speed), placed clear of the slot strip
    text(im, (1012, 386), 'carrying', 30, n=9)               # right axis (was size)
    text(im, (300, 405), 'time on board', 30, n=9)           # left axis (was age)
    return im
# ---------- B063: copy of the step slides to the common origin, then grows, same direction (B062 geometry, staging JSON) ----------
O = (551.2, 396.8); BT = (717.2, 378.6); HT = (928.4, 194.2); STEP = (HT[0] - BT[0], HT[1] - BT[1])
def p16():   # 'Let's take a copy of that little step back to the common origin.'
    im = film(15); d = ImageDraw.Draw(im)
    # ghost of the copy's path: faint dashes from the step to the origin (the move), then the copy at the origin
    d2 = ImageDraw.Draw(im, 'RGBA')
    for t in (0.33, 0.66):
        a = (BT[0] + (O[0] - BT[0]) * t, BT[1] + (O[1] - BT[1]) * t)
        dashed(d2, a, (a[0] + STEP[0], a[1] + STEP[1]), (244, 245, 235, 60), w=3)
    dashed(d, O, (O[0] + STEP[0], O[1] + STEP[1]), (244, 245, 235), w=4)
    return im
def p17():   # 'As the copy grows, it still points the same way.'
    im = film(15); d = ImageDraw.Draw(im); k = 1.75
    tip = (O[0] + STEP[0] * k, O[1] + STEP[1] * k)
    d2 = ImageDraw.Draw(im, 'RGBA'); dashed(d2, O, (O[0] + STEP[0], O[1] + STEP[1]), (244, 245, 235, 70), w=3)   # where it started
    arrow(d, O, tip, (255, 238, 196), w=6, head=24, edge=(150, 132, 92))
    return im
# ---------- B065: drawing closer, the house arrow resolves into a cluster (13 arrows), its average = the arrow we followed ----------
HO = (278.0, 510.1); HTIP = (421.3, 208.5); HCOL = (246, 207, 117); HEDGE = (178, 150, 84)
def cluster(im, zoom, spread_show, n):
    d = ImageDraw.Draw(im, 'RGBA')
    # zoomed view: centre on the house tip; the origin sits far off-frame below-left (we are flying toward the tip)
    cx, cy = 700, 330; ux, uy = (HTIP[0] - HO[0]), (HTIP[1] - HO[1]); L = math.hypot(ux, uy); ux, uy = ux / L, uy / L
    far = (cx - ux * 900 * zoom, cy - uy * 900 * zoom)
    rng = np.random.default_rng(13)                                       # 13-arrow rule: the cluster is 13 house examples
    pts = rng.normal(0, 1, (13, 2)); pts -= pts.mean(0); pts *= np.array([150, 95]) * zoom * spread_show
    for i, (px, py) in enumerate(pts):
        tip = (cx + px, cy + py)
        arrow(d, far, tip, HCOL + (int(150 + 60 * spread_show),), w=2.6, head=14)
    arrow(d, far, (cx, cy), HCOL + (255,), w=6.5, head=28, edge=HEDGE + (255,))           # the mean = the arrow we followed
    d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=(255, 244, 214, 255))
def paste_label(im, at):
    lab = film(19).crop((172, 46, 362, 152)); a = np.asarray(lab.convert('L'), float)
    m = Image.fromarray(((a > 70) * 255).astype('uint8')).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1))
    im.paste(lab, at, m)                                                    # the film's own 'house' glyphs only, no box
def p20():   # 'As we draw closer, the house arrow resolves into a cluster.'
    im = film(20); cluster(im, 0.8, 0.55, 20)
    paste_label(im, (790, 150)); NEWBOX['20'] = [[800, 160, 170, 86]]
    ImageDraw.Draw(im).line([(805, 240), (740, 312)], fill=(104, 102, 106), width=2)
    return im
def p21():   # 'The direction we followed was its average.'
    im = film(21); cluster(im, 1.0, 0.8, 21)
    paste_label(im, (790, 150)); NEWBOX['21'] = [[800, 160, 170, 86]]
    ImageDraw.Draw(im).line([(805, 240), (712, 322)], fill=(104, 102, 106), width=2)
    return im
MAKE = {8: p08, 9: p09, 16: p16, 17: p17, 20: p20, 21: p21}
for n in list(MAKE) + [7, 11, 15, 19]: film(n)
for n, f in MAKE.items():
    im = f(); im.save(os.path.join(NV, f'p{n:02d}.jpg'), quality=95); im.save(os.path.join(FR, f'p{n:02d}.jpg'), quality=95)
# restore boxes: new-visual panels keep only the words placed here (+ chips still visible in the frame they were built from)
rb = json.load(open(os.path.join(H, 'restore_boxes_v1.json')))
rb['8'] = [[284.7, 523.9, 270, 64], [619.7, 522.0, 172, 64]] + NEWBOX.get('8', [])
rb['9'] = [[284.7, 523.9, 270, 64], [619.7, 522.0, 172, 64]] + NEWBOX.get('9', []); rb['8'].append([168, 24, 1000, 112]); rb['9'].append([168, 24, 1000, 112])   # slot strip + lever exact
rb['16'] = RB['15']; rb['17'] = RB['15']; rb['20'] = NEWBOX['20']; rb['21'] = NEWBOX['21']
json.dump(rb, open(os.path.join(H, 'restore_boxes_v1.json'), 'w'), indent=0)
json.dump(sorted(MAKE), open(os.path.join(H, 'newvis_panels_v1.json'), 'w'))
print('new visual bases', sorted(MAKE), {k: len(v) for k, v in NEWBOX.items()})
