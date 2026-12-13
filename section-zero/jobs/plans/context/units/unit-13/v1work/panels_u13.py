#!/usr/bin/env python3
"""Unit 13 v1 panels: Blender renders (v1work/render/p##.png, 1280x720) upscaled to 2048x1152, code-placed handwritten words
(sentence words, candidate names, family names) at projected 3D positions (render/p##.proj.json), Unit 1 lettering balloons
placed only where the picture is empty (balloon box + pad contains no picture content). Copied from unit-11 panels_u11.py.
usage: panels_u13.py [panel,...]"""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); U = os.path.join(H, '..')
sys.path.insert(0, os.path.join(U, '..', 'unit-01')); import lettering as Lt
R = os.path.join(H, 'render'); O = os.path.join(U, 'panels_v1'); os.makedirs(O, exist_ok=True)
D = json.load(open(os.path.join(U, 'desc_v1.json'))); SH = {s['panel']: s for s in json.load(open(os.path.join(H, 'shots_u13_v1.json')))['shots']}
W, HH = 2048, 1152
HAND = os.path.join(U, '..', 'unit-01', 'fonts', 'Kalam-Bold.ttf')
def sent(n, key='w', size=40, words=None):
    ws = words or [w for w, _ in SH[n]['sentence']['words']]
    return [(f'{key}{i}', w, 0, -size * 0.2, size, 1.0) for i, w in enumerate(ws) if w != '____']
C3 = lambda dim_v=1.0: [('c_fields', 'fields', 0, -44, 44, 1.0), ('c_town', 'town', 0, -46, 46, 1.0), ('c_village', 'village', 0, -44, 44, dim_v)]
LAB = {  # key in proj, text, dx, dy (px at 2048), size, brightness
 1: sent(1), 2: [(k, t, dx, dy, s, 0.55) for k, t, dx, dy, s, b in sent(2)], 3: sent(3),
 4: sent(4, size=22),
 7: C3(), 8: C3(),
 9: [('bank', 'bank', -20, -60, 46, 1.0)] + C3()[1:], 10: [('bank', 'bank', -20, -60, 46, 1.0)] + C3()[1:],
 11: [('bank', 'bank', -20, -60, 46, 1.0)] + C3(0.5)[1:],
 12: sent(12), 13: sent(13, size=36),
 14: [('real', 'fields', 0, -48, 46, 1.0)] + sent(14, size=22, words='The river rose over its bank, and flooded the'.split()),
 16: [('__row', 'The river rose over its bank, and flooded the town before dawn', 0, -34, 30, 1.0)],   # tiny row: one sentence label, words would overlap
 18: sent(18, 'r', 40, [w for w, _ in SH[18]['s_river']]) + sent(18, 'c', 40, [w for w, _ in SH[18]['s_cash']]) +
     [('fam_water', 'water', 0, 0, 44, 1.0), ('fam_money', 'money', 0, 0, 44, 1.0)],
}
F = lambda s: ImageFont.truetype(HAND, s)
def label(img, xy, text, size=44, b=1.0):
    d = ImageDraw.Draw(img); f = F(size); tw = d.textlength(text, font=f)
    x = min(max(xy[0] - tw / 2, 12), W - tw - 12); y = min(max(xy[1] - size / 2, 12), HH - size * 1.4 - 12)
    for o in range(3, 0, -1): d.text((x, y), text, font=f, fill=(0, 0, 0), stroke_width=max(1, o * size // 22), stroke_fill=(5, 6, 8))
    d.text((x, y), text, font=f, fill=tuple(int(c * b + 40 * (1 - b)) for c in (245, 238, 214))); return (x, y, x + tw, y + size * 1.3)
BG_TEXTURE = {16}   # P16 sea of text is unlabelled background texture over the whole frame (STANDARDS: texture); balloons may sit on it, never on the bright sentence
def mask(img, n=0):
    L = img.convert('L'); a = np.asarray(L, float); e = np.asarray(L.filter(ImageFilter.FIND_EDGES), float)
    m0 = (((a > 60) | (e > 50)) if n not in BG_TEXTURE else (a > 225)).astype('uint8') * 255
    d = np.asarray(Image.fromarray(m0).filter(ImageFilter.BoxBlur(4)), float) / 255
    return d > 0.06
def fits(m, x, y, w, h, pad=22):
    H_, W_ = m.shape; x0, y0, x1, y1 = int(x - pad), int(y - pad), int(x + w + pad), int(y + h + pad)
    if x0 < 0 or y0 < 0 or x1 > W_ or y1 > H_: return False
    return not m[y0:y1, x0:x1].any()
def place(img, balloons, n=0):
    m = mask(img, n).copy(); out = []
    for bi, t in enumerate(balloons):
        done = False
        for Bz in (Lt.B_MAIN, 48, 46, 44, 42, 40, 38):
            for mw in (0.40, 0.48, 0.56, 0.34, 0.64, 0.30, 0.26, 0.72, 0.22, 0.20):
                L = Lt.layout(t, mw * W, Bz); w, h = int(L['w']), int(L['h'])
                ys = list(range(int(0.03 * HH), HH - h - 10, 16))
                if bi: ys = [yy for yy in ys if yy >= out[-1][1]] + [yy for yy in ys if yy < out[-1][1]]
                for yy in ys:
                    xs = range(int(0.02 * W), W - w - 10, 16)
                    if bi and abs(yy - out[-1][1]) < out[-1][3]: xs = [xx for xx in xs if xx > out[-1][0]] or list(xs)
                    for xx in xs:
                        if fits(m, xx, yy, w, h):
                            out.append((xx, yy, w, h, L)); m[max(0, yy - 24):yy + h + 24, max(0, xx - 24):xx + w + 24] = True; done = True; break
                    if done: break
                if done: break
            if done: break
        if not done: raise SystemExit(f'no clear balloon spot: {t}')
    area = sum(o[2] * o[3] for o in out) / (W * HH); assert area <= 0.20, area
    for xx, yy, w, h, L in out: Lt.draw(img, L, xx, yy)
    return [[round(xx / W, 3), round(yy / HH, 3), round((xx + w) / W, 3), round((yy + h) / HH, 3)] for xx, yy, w, h, L in out], area
log = []
only = set(sys.argv[1].split(',')) if len(sys.argv) > 1 else None
for p in D['panels']:
    n = p['panel']
    if only and str(n) not in only: continue
    src = os.path.join(R, 'p%02d.png' % n)
    if not os.path.exists(src): print('missing render', n); continue
    img = Image.open(src).convert('RGB').resize((W, HH), Image.LANCZOS)
    pj = json.load(open(os.path.join(R, 'p%02d.proj.json' % n)))
    tags = []
    for k, text, dx, dy, size, b in LAB.get(n, []):
        if k == '__row':
            ws_ = [v for kk, v in pj.items() if kk[0] == 'w' and kk[1:].isdigit()]
            x, y = sum(v[0] for v in ws_) / len(ws_) * W, (1 - ws_[0][1]) * HH
        elif k not in pj: print('  no proj key', n, k); continue
        else: x, y = pj[k][0] * W, (1 - pj[k][1]) * HH
        tags.append(text); label(img, (x + dx, y + dy), text, size, b)
    bx, area = place(img, p['balloons'], n) if p['balloons'] else ([], 0)
    img.save(os.path.join(O, p['img']), quality=92)
    log.append(dict(panel=n, beat=p['beat'], img=p['img'], visual='new', balloons=p['balloons'], tags=tags, balloon_boxes=bx, area=round(area, 3)))
    print(n, p['beat'], len(p['balloons']), 'balloons area', round(area, 3), 'tags', len(tags))
pf = os.path.join(U, 'panels_v1.json'); old = json.load(open(pf))['panels'] if os.path.exists(pf) else []
keep = {x['panel']: x for x in old}; keep.update({x['panel']: x for x in log})
json.dump(dict(version='v1', panels=[keep[k] for k in sorted(keep)]), open(pf, 'w'), indent=1, ensure_ascii=False)
