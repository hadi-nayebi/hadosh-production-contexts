#!/usr/bin/env python3
"""Unit 11 v1 panels: Blender renders (render/p##.png, 1280x720) upscaled to 2048x1152, code-placed handwritten word labels at
projected 3D positions (render/p##.proj.json), Unit 1 lettering balloons placed only where the picture is empty
(every balloon box + pad must contain no picture content). usage: panels_u11.py"""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); U = os.path.join(H, '..')
sys.path.insert(0, os.path.join(U, '..', 'unit-01')); import lettering as Lt
R = os.path.join(H, 'render'); O = os.path.join(U, 'panels_v1'); os.makedirs(O, exist_ok=True)
D = json.load(open(os.path.join(U, 'desc_v1.json')))
W, HH = 2048, 1152
HAND = os.path.join(U, '..', 'unit-01', 'fonts', 'Kalam-Bold.ttf')
ph = ['A', 'vessel', 'made', 'to', 'travel', 'on', 'water']; ph2 = ['A', 'vessel', 'made', 'to', 'store', 'water']
s1 = ['The', 'boat', 'crossed', 'the', 'lake', 'before', 'dawn', 'to', 'bring', 'the', 'keeper', 'home']; s2 = ['A', 'lantern', 'waited', 'on', 'the', 'far', 'shore']
def words(pref, ws, dy=-62): return [(f'{pref}_w{i}', w, 0, dy if i % 2 == 0 else -dy) for i, w in enumerate(ws)]
LAB = {  # key in proj, text, dx, dy (px at 2048)
 2: [('add_boat', 'boat', -10, 44), ('add_ness', 'ness', 40, 0), ('add_boatness', 'boatness', 30, -40)],
 3: words('c', ph), 4: words('c', ph)[:-1] + [('c_w6', 'water', -10, 70), ('leaf_boat', 'boat', 30, -40)],
 5: [('d0_start', 'boat =', -110, 0), ('d1_start', 'house =', -130, 0), ('d2_start', 'lantern =', -150, 0)],
 6: words('c', ph)[:-1] + [('c_w6', 'water', -10, 70), ('leaf_boat', 'boat', 40, -45), ('leaf_lantern', 'lantern', 60, -60), ('leaf_shore', 'shore', -60, 40)],
 8: words('c', ph2)[:-1] + [('c_w5', 'water', 40, 70)], 9: words('c', ph2)[:-1] + [('c_w5', 'water', 40, 70), ('leaf_container', 'container', 40, 55)],
 10: words('s1', s1, -58) + [('leaf_lake', 'lake', 30, 45), ('leaf_keeper', 'keeper', -60, 40), ('leaf_dawn', 'dawn', -60, -40)],
 11: words('s2', s2, -58) + [('leaf_lantern', 'lantern', 55, -50), ('leaf_shore', 'shore', 30, 45)],
 12: [('leaf_story', 'story', 40, -55)],
 13: [('nest_p0_1', 'paragraph', 0, 60), ('nest_ch0', 'chapter', -20, -60), ('nest_ch1', 'chapter', 10, 60), ('nest_ch2', 'chapter', 10, -60), ('nest_book', 'book', 80, 40)],
 14: [('window_top', 'context window', -120, -50), ('pr_total', 'prompt', 60, 60)],
 15: [('window_top', 'context window', -120, -50), ('pr_w0', 'prompt', -40, 60)],
 17: [('split_word', 'same word', -60, 50)],
}
F = lambda s: ImageFont.truetype(HAND, s)
def label(img, xy, text, size=44):
    d = ImageDraw.Draw(img); f = F(size); tw = d.textlength(text, font=f)
    x = min(max(xy[0] - tw / 2, 12), W - tw - 12); y = min(max(xy[1] - size / 2, 12), HH - size * 1.4 - 12)
    for o in range(3, 0, -1): d.text((x, y), text, font=f, fill=(0, 0, 0), stroke_width=o * 2, stroke_fill=(5, 6, 8))
    d.text((x, y), text, font=f, fill=(245, 238, 214)); return (x, y, x + tw, y + size * 1.3)
def mask(img):
    L = img.convert('L'); a = np.asarray(L, float); e = np.asarray(L.filter(ImageFilter.FIND_EDGES), float)
    m0 = ((a > 60) | (e > 50)).astype('uint8') * 255
    d = np.asarray(Image.fromarray(m0).filter(ImageFilter.BoxBlur(4)), float) / 255
    return d > 0.06
def fits(m, x, y, w, h, pad=10):
    H_, W_ = m.shape; x0, y0, x1, y1 = int(x - pad), int(y - pad), int(x + w + pad), int(y + h + pad)
    if x0 < 0 or y0 < 0 or x1 > W_ or y1 > H_: return False
    return not m[y0:y1, x0:x1].any()
def place(img, balloons):
    m = mask(img).copy(); out = []
    for bi, t in enumerate(balloons):
        done = False
        for Bz in (Lt.B_MAIN, 48, 46, 44, 42, 40, 38):
            for mw in (0.40, 0.48, 0.56, 0.34, 0.64, 0.30, 0.26, 0.72):
                L = Lt.layout(t, mw * W, Bz); w, h = int(L['w']), int(L['h'])
                ys = list(range(int(0.03 * HH), HH - h - 10, 16))
                if bi: ys = [yy for yy in ys if yy >= out[-1][1] + out[-1][3] or abs(yy - out[-1][1]) < out[-1][3]]  # reading order: below, or same row to the right
                elif len(balloons) > 1: ys = [yy for yy in ys if yy < HH * 0.45]  # first of two starts in the top part
                for yy in ys:
                    xs = range(int(0.02 * W), W - w - 10, 16)
                    if bi and abs(yy - out[-1][1]) < out[-1][3]: xs = [xx for xx in xs if xx > out[-1][0] + out[-1][2]]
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
    for k, text, dx, dy in LAB.get(n, []):
        if k not in pj: print('  no proj key', n, k); continue
        x, y = pj[k][0] * W, (1 - pj[k][1]) * HH; tags.append(text); label(img, (x + dx, y + dy), text)
    bx, area = place(img, p['balloons']) if p['balloons'] else ([], 0)
    img.save(os.path.join(O, p['img']), quality=92)
    log.append(dict(panel=n, beat=p['beat'], img=p['img'], visual='new', balloons=p['balloons'], tags=tags, balloon_boxes=bx, area=round(area, 3)))
    print(n, p['beat'], len(p['balloons']), 'balloons area', round(area, 3), 'tags', len(tags))
pf = os.path.join(U, 'panels_v1.json'); old = json.load(open(pf))['panels'] if os.path.exists(pf) else []
keep = {x['panel']: x for x in old}; keep.update({x['panel']: x for x in log})
json.dump(dict(version='v1', panels=[keep[k] for k in sorted(keep)]), open(pf, 'w'), indent=1, ensure_ascii=False)
