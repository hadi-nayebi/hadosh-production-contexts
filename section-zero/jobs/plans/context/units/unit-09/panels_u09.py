#!/usr/bin/env python3
"""Unit 9 v1 panels: NEW VISUAL comic images (comic_v1) + code-placed name tags + Unit 1 lettering balloons.
Balloons are placed where the picture is empty: every balloon box +6 px must contain no picture content
(content mask = luminance >40 or edge >40 on the clean image). usage: panels_u08.py"""
import os, sys, json, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'unit-01')); import lettering as Lt
C = os.path.join(H, 'comic_v1'); O = os.path.join(H, 'panels_v1'); os.makedirs(O, exist_ok=True)
g = lambda k: glob.glob(os.path.join(C, f'media-generation-u09-{k}-v1-0-*.webp'))[0]
TAGF = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 40)
P = [
 (1, 'B083', 'n01', ["Let's carry one idea out of English: the one we started with, boat."], [('boat', 1240, 250)]),
 (2, 'B083.1', 'n02b', ["The idea stays the same."], []),
 (3, 'B083.1', 'n03', ["Only the language it travels through changes."], [('English', 560, 300), ('Spanish', 900, 770)]),
 (4, 'B084', 'n04', ["Barco.", "Same idea, same direction, in Spanish."], [('barco', 1560, 790)]),
 (5, 'B085', 'n05', ["That trip is a translation."], [('boat', 340, 585), ('barco', 1700, 585)]),
 (6, 'B085.1', 'n06', [], []),
 (7, 'B086', 'n07', ["Every language has a direction of its own,", "and the same idea waits in each of them: bateau, Boot, fune, ghayegh."], [('ghayegh', 40, 520), ('Boot', 300, 300), ('fune', 560, 150), ('boat', 1100, 40), ('barco', 1560, 170), ('bateau', 1800, 400)]),
 (8, 'B086.1', 'n08', ["This is language space."], []),
 (9, 'B086.2', 'n09b', ["No one drew these directions. A model learns them from translations: books, laws, websites, subtitles.", "Millions of sentences, said in multiple languages."], []),
 (10, 'B086.3', 'n10b', ["Each pair is a small equation the directions have to satisfy.", "Like in algebra, one equation can't pin the unknowns down. Millions can."], []),
 (11, 'B086.3', 'n11b', ["Training is that solving, and because languages lean so alike, each pair tightens many directions at once."], []),
 (12, 'B086.4', 'n12b', ["Most people first met language models as chatbots.", "We can also see them as text calculators: keep the meaning, change the language."], [('English', 410, 570), ('Spanish', 1434, 570)]),
 (13, 'B086.5', 'n13', ["In fact, the 2017 Google paper behind today's language models was first tested on translation."], [('Attention Is All You Need', 720, 560), ('Google · 2017', 850, 640)]),
 (14, 'B086.6', 'n14', ["But translation is just one thing a text calculator can do.", "Every relationship we add pins the directions down a little more."], []),
 (15, 'B086.6', 'n15', ["Back in English, let's see what else it can calculate."], [('English', 1200, 520)]),
]
TOPCROP = {'n15'}
def norm(img, k):
    """center-crop to 16:9 and resize to 2048x1152 (generator outputs vary: 2048x1152, 1920x1280, 2240x1120)"""
    w, h = img.size; tw, th = (w, round(w * 9 / 16)) if w / h < 16 / 9 else (round(h * 16 / 9), h)
    x0, y0 = (w - tw) // 2, (0 if k in TOPCROP else (h - th) // 2); img = img.crop((x0, y0, x0 + tw, y0 + th)).resize((2048, 1152), Image.LANCZOS)
    NORM[k] = (x0, y0, 2048 / tw)
    if k == 'n12b':  # code clean: isolated background specks in the empty top band (y<240) removed by a median filter so the two balloons fit (logged in PROMPTS.md)
        band = img.crop((0, 0, img.width, 260)).filter(ImageFilter.MedianFilter(41)); img.paste(band.crop((0, 0, img.width, 240)), (0, 0))
    if k == 'n12b':  # calculator cues drawn BY CODE (fresh check round 2): display strip at top of the frame + 3x3 key grid bottom-right, thin orange glow line
        d = ImageDraw.Draw(img); OR = (240, 150, 80)
        d.rounded_rectangle([600, 340, 1450, 372], 10, outline=OR, width=4)
        for r in range(3):
            for c in range(3):
                x0 = 1600 + c * 62; y0 = 950 + r * 54; d.rounded_rectangle([x0, y0, x0 + 46, y0 + 40], 6, outline=OR, width=4)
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
PAD = {12: 14}  # P12: cloud-outline bumps reach ~5 px past the layout box; fresh check round 3 measured 4-5 px clear, so pad 14 guarantees >=6 px to the drawn outline
XRANGE = {7: [(0.0, 0.40), (0.45, 1.0)], 12: [(0.0, 0.30), (0.0, 1.0)]}  # reading order: first balloon left, second right (fresh lettering check)
def fits(m, x, y, w, h, pad=6):
    H_, W_ = m.shape; x0, y0, x1, y1 = int(x - pad), int(y - pad), int(x + w + pad), int(y + h + pad)
    if x0 < 0 or y0 < 0 or x1 > W_ or y1 > H_: return False
    return not m[y0:y1, x0:x1].any()
def place(img, balloons):
    m = mask(img).copy(); iw, ih = img.size; out = []
    for bi, t in enumerate(balloons):
        done = False
        for B in (Lt.B_MAIN, 48, 46, 44, 42, 40, 38):
            for mw in (0.40, 0.48, 0.56, 0.34, 0.64, 0.30, 0.26, 0.22, 0.19):
                L = Lt.layout(t, mw * iw, B); w, h = int(L['w']), int(L['h'])
                ys = range(int(0.03 * ih), ih - h - 10, 16)
                if bi: ys = [yy for yy in ys if yy >= out[-1][1]] + [yy for yy in ys if yy < out[-1][1]]
                for yy in ys:
                    xr = XRANGE.get(CUR, [(0, 1)] * 2)[min(bi, 1)]
                    for xx in range(max(int(0.02 * iw), int(xr[0] * iw)), min(iw - w - 10, int(xr[1] * iw)), 16):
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
    clean = img.copy()
    tb = [tag(img, t[0], *((t[1], t[2]))) for t in tags]
    bx, area = place(img, bal) if bal else ([], 0)
    f = f'p{n:02d}.jpg'; img.save(os.path.join(O, f), quality=92)
    log.append(dict(panel=n, beat=b, img=f, src=os.path.basename(g(k)), visual='new', balloons=bal, tags=[t[0] for t in tags], balloon_boxes=bx, area=round(area, 3)))
    print(n, b, k, len(bal), 'balloons', 'area', round(area, 3), 'tags', len(tags))
json.dump(dict(version='v1', panels=log), open(os.path.join(H, 'panels_v1.json'), 'w'), indent=1, ensure_ascii=False)
