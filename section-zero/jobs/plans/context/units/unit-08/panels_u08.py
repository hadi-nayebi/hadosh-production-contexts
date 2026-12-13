#!/usr/bin/env python3
"""Unit 8 v1 panels: NEW VISUAL comic images (comic_v1) + code-placed name tags + Unit 1 lettering balloons.
Balloons are placed where the picture is empty: every balloon box +6 px must contain no picture content
(content mask = luminance >40 or edge >40 on the clean image). usage: panels_u08.py"""
import os, sys, json, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'unit-01')); import lettering as Lt
C = os.path.join(H, 'comic_v1'); O = os.path.join(H, 'panels_v1'); os.makedirs(O, exist_ok=True)
g = lambda k: glob.glob(os.path.join(C, f'media-generation-u08-{k}-v1-0-*.webp'))[0]
TAGF = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 40)
P = [
 (1, 'B079.1', 'n01', ["Now add every concept we know, each with a direction of its own."], []),
 (2, 'B079.2', 'n02b', ["Together, they shape a ball. Not an ordinary ball: a hypersphere."], []),
 (3, 'B079.3', 'n03b', ["Remember giving every word one number?", "Language models like GPT, the model behind ChatGPT, give every word, or piece of a word, about twelve thousand."], []),
 (4, 'B079.3', 'n04b', ["Each number is its own direction, and almost all of them are perpendicular."], []),
 (5, 'B079.4', 'n05', ["From out here, each arrow shows up as a single point, where it reaches the surface."], []),
 (6, 'B079.5', 'n06c', ["But every arrow is a whole path through those twelve thousand dimensions.", "Where it begins, and the local maps it passes through on the way, stay hidden."], []),
 (7, 'B079.6', 'n07b', ["Seeing inside takes a new way of looking, and we'll build it later.", "For now, let's stay on the surface."], []),
 (8, 'B080', 'n08b', ["Some neighborhoods up here, we can already read."], []),
 (9, 'B080.1', 'n09b', ["In one, a small step takes man to woman."], [('man', 1120, 560), ('woman', 1180, 760)]),
 (10, 'B080.1', 'n10d', ["Far across the sphere, brother to sister. Somewhere else, king to queen."], [('man → woman', 510, 1075), ('brother → sister', 1465, 790), ('king → queen', 945, 425)]),
 (11, 'B082.1', 'n11c', ["Different places, the same step.", "Each one points toward the idea of gender."], []),
 (12, 'B082.2', 'n12c', ["Other steps repeat too.", "Boat to boats, house to houses: one direction, toward plurality."], [('boat → boats', 420, 960), ('house → houses', 1330, 960)]),
 (13, 'B082.4', 'n13b', [], []),
 (14, 'B082.5', 'n14', ["Look back at a few of these concepts.", "Up close, each seems to point its own way."], []),
 (15, 'B082.6', 'n15', ["But just like our boats, from far enough away, they've been leaning the same way all along."], []),
 (16, 'B082.7', 'n16', [], []),
 (17, 'B082.8', 'n17', ["What they share is English.", "And English is only one language."], [('English', 1640, 640)]),
]
def norm(img, k):
    """center-crop to 16:9 and resize to 2048x1152 (generator outputs vary: 2048x1152, 1920x1280, 2240x1120)"""
    w, h = img.size; tw, th = (w, round(w * 9 / 16)) if w / h < 16 / 9 else (round(h * 16 / 9), h)
    x0, y0 = (w - tw) // 2, (h - th) // 2; img = img.crop((x0, y0, x0 + tw, y0 + th)).resize((2048, 1152), Image.LANCZOS)
    NORM[k] = (x0, y0, 2048 / tw)
    if k == 'n17': img = img.transpose(Image.FLIP_LEFT_RIGHT)  # P16/P17 shared beam must open the same way (fresh_check_v1)
    if k == 'n04b':  # right-angle ticks drawn BY CODE at the centre (generator edit dropped them)
        d = ImageDraw.Draw(img); a = np.asarray(img.convert('L'), float); cy, cx = np.unravel_index(np.argmax(a[300:850, 600:1400]), (550, 800)); cx += 600; cy += 300
        d.line([(cx + 40, cy - 6), (cx + 40, cy - 40), (cx + 6, cy - 40)], fill=(235, 245, 240), width=4)  # ONE small L right-angle mark, upper-right quadrant (re-check round 2)
    if k == 'n03b':  # counter drawn BY CODE (exact digits)
        d = ImageDraw.Draw(img); f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 64)
        d.text((870, 210), '≈ 12,000', font=f, fill=(250, 238, 200)); d.text((870, 290), 'numbers per word', font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 40), fill=(220, 210, 180))
    return img
NORM = {}
def tagxy(k, x, y):
    x0, y0, sc = NORM[k]; return int((x - x0) * sc), int((y - y0) * sc)
def tag(img, text, x, y):
    d = ImageDraw.Draw(img); w = d.textlength(text, font=TAGF); x = min(max(10, x), img.width - w - 40)
    d.rounded_rectangle([x, y, x + w + 28, y + 56], 10, fill=(250, 238, 200), outline=(200, 170, 90), width=2)
    d.text((x + 14, y + 6), text, font=TAGF, fill=(40, 34, 20)); return (x, y, x + w + 28, y + 56)
def mask(img):
    L = img.convert('L'); a = np.asarray(L, float); e = np.asarray(L.filter(ImageFilter.FIND_EDGES), float)
    m0 = ((a > 75) | (e > 60)).astype('uint8') * 255  # isolated specks (stars, grain) are not content: density over 9 px
    d = np.asarray(Image.fromarray(m0).filter(ImageFilter.BoxBlur(4)), float) / 255
    return d > 0.10
PAD = {14: 16}
def fits(m, x, y, w, h, pad=6):
    H_, W_ = m.shape; x0, y0, x1, y1 = int(x - pad), int(y - pad), int(x + w + pad), int(y + h + pad)
    if x0 < 0 or y0 < 0 or x1 > W_ or y1 > H_: return False
    return not m[y0:y1, x0:x1].any()
def place(img, balloons):
    m = mask(img).copy(); iw, ih = img.size; out = []
    for bi, t in enumerate(balloons):
        done = False
        for B in (Lt.B_MAIN, 48, 46, 44, 42):
            for mw in (0.40, 0.48, 0.56, 0.34, 0.64, 0.30, 0.26, 0.22, 0.19):
                L = Lt.layout(t, mw * iw, B); w, h = int(L['w']), int(L['h'])
                ys = range(int(0.03 * ih), ih - h - 10, 16)
                if bi: ys = [yy for yy in ys if yy >= out[-1][1]] + [yy for yy in ys if yy < out[-1][1]]
                for yy in ys:
                    for xx in range(int(0.02 * iw), iw - w - 10, 16):
                        if fits(m, xx, yy, w, h, PAD.get(CUR, 6)):
                            out.append((xx, yy, w, h, L)); m[max(0,yy-20):yy+h+20, max(0,xx-20):xx+w+20] = True; done = True; break
                    if done: break
                if done: break
            if done: break
        if not done: raise SystemExit(f'no clear balloon spot: P? {t}')
    area = sum(o[2] * o[3] for o in out) / (iw * ih); assert area <= 0.20, area
    for xx, yy, w, h, L in out: Lt.draw(img, L, xx, yy)
    return [dict(box=[round(xx / iw, 3), round(yy / ih, 3), round((xx + w) / iw, 3), round((yy + h) / ih, 3)], words=len(L_.get('text', '').split()) if isinstance(L_ := L, dict) else 0) for xx, yy, w, h, L in out], area
log = []
for n, b, k, bal, tags in P:
    CUR = n
    img = Image.open(g(k)).convert('RGB')
    img = norm(img, k)
    if False:  # n06b code fade retired (left a grey band); n06c generator edit replaces it
        a = np.asarray(img).astype(float); hh, ww = a.shape[:2]; bg = np.array([14, 10, 40], float)
        cx, cy, r = 0.775 * ww, 0.505 * hh, 0.30 * ww
        X = np.arange(ww)[None, :]; Y = np.arange(hh)[:, None]
        band = (np.abs(Y - (0.53 * hh - (X - 0.5 * ww) * 0.09)) < 0.035 * hh)
        outside_left = X < (cx - 0.55 * r)
        sel = band & outside_left
        a[sel] = a[sel] * 0.12 + bg * 0.88
        img = Image.fromarray(a.clip(0, 255).astype('uint8'))
    clean = img.copy()
    tb = [tag(img, t[0], *(tagxy(k, t[1], t[2]) if k != 'n17' else (t[1], t[2]))) for t in tags]
    bx, area = place(img, bal) if bal else ([], 0)
    f = f'p{n:02d}.jpg'; img.save(os.path.join(O, f), quality=92)
    log.append(dict(panel=n, beat=b, img=f, src=os.path.basename(g(k)), visual='new', balloons=bal, tags=[t[0] for t in tags], balloon_boxes=bx, area=round(area, 3)))
    print(n, b, k, len(bal), 'balloons', 'area', round(area, 3), 'tags', len(tags))
json.dump(dict(version='v1', panels=log), open(os.path.join(H, 'panels_v1.json'), 'w'), indent=1, ensure_ascii=False)
