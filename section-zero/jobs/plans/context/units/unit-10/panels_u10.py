#!/usr/bin/env python3
"""Unit 10 v1 panels: real 3D Blender renders (v1work/render/pNN.png, 1280x720 -> 2048x1152 LANCZOS) + code-placed name tags
at projected 3D positions (pNN.proj.json) + Unit 1 lettering balloons placed where the picture is empty (density mask, +6 px).
B088.5 counter: the number printed is the count of leaf directions actually drawn AND inside the frame (asserted == 50)."""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'unit-01')); import lettering as Lt
R = os.path.join(H, 'v1work', 'render'); O = os.path.join(H, 'panels_v1'); os.makedirs(O, exist_ok=True)
TAGF = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 38)
CNTF = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 64)
D = json.load(open(os.path.join(H, 'desc_v1.json')))
# tag list per panel: (text, proj key, dx, dy)
TAGS = {1: [('boatness', 'boatness'), ('houseness', 'houseness'), ('wood', 'wood'), ('size', 'size'), ('sport', 'sport')],
        2: [('boatness', 'boatness')], 3: [('boatness', 'boatness')],
        4: [('boat', 'boat'), ('ness', 'ness'), ('boatness', 'boatness')], 5: [('boat', 'boat'), ('ness', 'ness')],
        6: [('boat', 'boat'), ('ness', 'ness_boat')], 7: [('boat', 'boat')],
        8: [('inventions', 'node_inventions'), ('boat', 'boat')], 9: [('house', 'house'), ('houseness', 'ness_house'), ('boatness', 'ness_boat')],
        10: [('boatness', 'ness_boat'), ('houseness', 'ness_house')], 11: [('ideas', 'node_ideas')],
        12: [('newness', 'ness_new'), ('usefulness', 'ness_useful'), ('cleverness', 'ness_clever')], 13: [],
        14: [('ness', 'ness_c0')], 15: [('ness', 'nessnode_ideas')], 16: [], 17: [('boat', 'boat')], 18: [('boat', 'boat')],
        19: [('center', 'node_G')], 20: [('inventions', 'node_inventions'), ('ideas', 'node_ideas'), ('nature', 'node_nature')],
        21: [('inventions', 'node_inventions')], 22: [], 23: [('boat', 'boat')], 24: [('token space', None)], 25: []}
def proj(n): return json.load(open(os.path.join(R, f'p{n:02d}.proj.json')))
def tag(img, text, x, y, keep):
    d = ImageDraw.Draw(img); w = d.textlength(text, font=TAGF)
    best = None
    for dx, dy in ((24, -70), (24, 14), (-w - 52, -70), (-w - 52, 14), (24, -130), (-w - 52, 70)):
        x0 = min(max(10, x + dx), img.width - w - 40); y0 = min(max(10, y + dy), img.height - 66)
        bx = (x0, y0, x0 + w + 28, y0 + 54)
        if not any(not (bx[2] < k[0] or k[2] < bx[0] or bx[3] < k[1] or k[3] < bx[1]) for k in keep): best = bx; break
    best = best or bx
    d.rounded_rectangle(best, 10, fill=(250, 238, 200), outline=(200, 170, 90), width=2)
    d.text((best[0] + 14, best[1] + 4), text, font=TAGF, fill=(40, 34, 20)); return best
def mask(img):
    L = img.convert('L'); a = np.asarray(L, float); e = np.asarray(L.filter(ImageFilter.FIND_EDGES), float)
    m0 = ((a > 60) | (e > 50)).astype('uint8') * 255
    d = np.asarray(Image.fromarray(m0).filter(ImageFilter.BoxBlur(4)), float) / 255
    return d > 0.08
def fits(m, x, y, w, h, pad=8):
    H_, W_ = m.shape; x0, y0, x1, y1 = int(x - pad), int(y - pad), int(x + w + pad), int(y + h + pad)
    if x0 < 0 or y0 < 0 or x1 > W_ or y1 > H_: return False
    return not m[y0:y1, x0:x1].any()
def split(t):
    import re
    s = re.split(r'(?<=[.?!:])\s+', t)
    if len(s) == 1: return [t]
    # two balloons: first sentence(s) / rest, balanced by length
    best = min(range(1, len(s)), key=lambda k: abs(len(' '.join(s[:k])) - len(' '.join(s[k:]))))
    return [' '.join(s[:best]), ' '.join(s[best:])]
def place(img, balloons, keep):
    m = mask(img).copy()
    for k in keep:
        k = [int(v) for v in k]; m[max(0, k[1] - 10):k[3] + 10, max(0, k[0] - 10):k[2] + 10] = True
    iw, ih = img.size; out = []
    for bi, t in enumerate(balloons):
        done = False
        for B in (Lt.B_MAIN, 48, 46, 44, 42, 40, 38):
            for mw in (0.40, 0.48, 0.34, 0.56, 0.30, 0.64, 0.26):
                L = Lt.layout(t, mw * iw, B); w, h = int(L['w']), int(L['h'])
                ys = list(range(int(0.03 * ih), ih - h - 10, 16))
                if bi: ys = [yy for yy in ys if yy >= out[-1][1]] + [yy for yy in ys if yy < out[-1][1]]
                xs = list(range(int(0.02 * iw), iw - w - 10, 16))
                if bi: xs = [xx for xx in xs if xx >= out[-1][0]] + [xx for xx in xs if xx < out[-1][0]]
                for yy in ys:
                    for xx in xs:
                        if fits(m, xx, yy, w, h):
                            out.append((xx, yy, w, h, L)); m[max(0, yy - 20):yy + h + 20, max(0, xx - 20):xx + w + 20] = True; done = True; break
                    if done: break
                if done: break
            if done: break
        if not done: raise SystemExit(f'no clear balloon spot: {t}')
    area = sum(o[2] * o[3] for o in out) / (iw * ih); assert area <= 0.20, area
    for xx, yy, w, h, L in out: Lt.draw(img, L, xx, yy)
    return [[round(xx / iw, 3), round(yy / ih, 3), round((xx + w) / iw, 3), round((yy + h) / ih, 3)] for xx, yy, w, h, L in out], area
log = []; count_note = None
for p in D['panels']:
    n = p['panel']; img = Image.open(os.path.join(R, f'p{n:02d}.png')).convert('RGB').resize((2048, 1152), Image.LANCZOS)
    pr = proj(n); keep = []
    for text, key, *_ in TAGS[n]:
        if key is None: keep.append(tag(img, text, 1700, 60, keep)); continue
        x, y = pr[key][0] * 2048, (1 - pr[key][1]) * 1152
        keep.append(tag(img, text, int(x), int(y), keep))
    if p['beat'] == 'B088.5':
        data = json.load(open(os.path.join(H, 'v1work', 'data_u10_v1.json')))
        inframe = [l['name'] for l in data['leaves'] if l['name'] in pr and 0.01 < pr[l['name']][0] < 0.99 and 0.01 < pr[l['name']][1] < 0.99 and pr[l['name']][2] > 0]
        assert pr['_leaves_drawn'] == 50, pr['_leaves_drawn']
        cnt = len(inframe); count_note = dict(drawn=pr['_leaves_drawn'], tips_in_frame=cnt, missing=[l['name'] for l in data['leaves'] if l['name'] not in inframe])
        d = ImageDraw.Draw(img); txt = f'{cnt}'; lab = 'directions on screen'
        x0, y0 = 1560, 900; d.rounded_rectangle([x0, y0, x0 + 440, y0 + 200], 22, fill=(16, 22, 30), outline=(240, 214, 140), width=4)
        d.text((x0 + 30, y0 + 18), txt, font=CNTF, fill=(255, 236, 170)); d.text((x0 + 30, y0 + 120), lab, font=TAGF, fill=(230, 220, 190))
        keep.append((x0, y0, x0 + 440, y0 + 200))
    bal = [] if not p['balloons'] else split(p['balloons'][0])
    bx, area = place(img, bal, keep) if bal else ([], 0)
    img.save(os.path.join(O, p['img']), quality=92)
    log.append(dict(panel=n, beat=p['beat'], img=p['img'], src=f'v1work/render/p{n:02d}.png', visual='new', balloons=bal, tags=[t[0] for t in TAGS[n]], balloon_boxes=bx, area=round(area, 3)))
    print(n, p['beat'], len(bal), 'balloons area', round(area, 3), 'tags', len(TAGS[n]))
json.dump(dict(version='v1', panels=log, dimension_count=count_note), open(os.path.join(H, 'panels_v1.json'), 'w'), indent=1, ensure_ascii=False)
print('COUNT', count_note)
