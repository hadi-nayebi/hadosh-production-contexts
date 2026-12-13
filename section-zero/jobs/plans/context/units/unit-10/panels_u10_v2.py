#!/usr/bin/env python3
"""Unit 10 v2 panels (2026-12-13, fresh check v1 fixes): tags sit just past THEIR OWN target (<=90 px, thin leader when moved),
never over any arrowhead/origin (proj _heads) or on bright content; balloon pad 14 px + arrowhead obstacles; the second balloon
always follows the first in reading order (below it, or to its right on the same row).
Unit 10 v1 panels: real 3D Blender renders (v1work/render/pNN.png, 1280x720 -> 2048x1152 LANCZOS) + code-placed name tags
at projected 3D positions (pNN.proj.json) + Unit 1 lettering balloons placed where the picture is empty (density mask, +6 px).
B088.5 counter: the number printed is the count of leaf directions actually drawn AND inside the frame (asserted == 50)."""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'unit-01')); import lettering as Lt
R = os.path.join(H, 'v2work', 'render'); O = os.path.join(H, 'panels_v2'); os.makedirs(O, exist_ok=True)
TAGF = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 38)
CNTF = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 64)
D = json.load(open(os.path.join(H, 'desc_v2.json')))
# tag list per panel: (text, proj key, dx, dy)
TAGS = {1: [('boatness', 'boatness'), ('houseness', 'houseness'), ('wood', 'wood'), ('size', 'size'), ('sport', 'sport')],
        2: [('boatness', 'boatness')], 3: [('boatness', 'boatness')],
        4: [('boat', 'boat'), ('ness', 'ness'), ('boatness', 'boatness')], 5: [('boat', 'boat'), ('ness', 'ness')],
        6: [('boat', 'boat'), ('ness', 'ness_boat')], 7: [('boat', 'mark_boat')],
        8: [('inventions', 'node_inventions'), ('boat', 'mark_boat')], 9: [('house', 'house'), ('houseness', 'ness_house'), ('boatness', 'ness_boat')],
        10: [('boatness', 'ness_boat'), ('houseness', 'ness_house'), ('ness', 'nessnode_inventions')], 11: [('ideas', 'node_ideas')],
        12: [('newness', 'ness_new'), ('usefulness', 'ness_useful'), ('cleverness', 'ness_clever')], 13: [],
        14: [('ness', 'ness_c0')], 15: [('ness', 'nessnode_ideas')], 16: [], 17: [('boat', 'boat')], 18: [('boat', 'boat')],
        19: [('center', 'node_G')], 20: [('inventions', 'node_inventions'), ('ideas', 'node_ideas'), ('nature', 'node_nature')],
        21: [('inventions', 'node_inventions')], 22: [], 23: [('boat', 'boat')], 24: [('token space', None)], 25: []}
def proj(n): return json.load(open(os.path.join(R, f'p{n:02d}.proj.json')))
import math
def bright(img):
    return np.asarray(img.convert('L'), float) > 70
def tag(img, text, x, y, keep, obst, B):
    """place the tag just past its own target point (x, y); reject boxes that touch any other arrowhead/origin (obst) or a
    placed tag/counter (keep); among the rest pick the least bright-content cover, nearest first; leader line when moved."""
    d = ImageDraw.Draw(img); w = d.textlength(text, font=TAGF); bw, bh = w + 28, 54
    own = [o for o in obst if abs((o[0] + o[2]) / 2 - x) < 14 and abs((o[1] + o[3]) / 2 - y) < 14]
    others = [o for o in obst if o not in own]
    hit = lambda b, L: any(b[0] < q[2] and q[0] < b[2] and b[1] < q[3] and q[1] < b[3] for q in L)
    cands = []
    for dist in (18, 34, 52, 72, 90):
        for k in range(16):
            ang = 2 * math.pi * k / 16
            cx, cy = x + math.cos(ang) * (dist + bw / 2), y + math.sin(ang) * (dist + bh / 2)
            b = (cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2)
            if b[0] < 10 or b[1] < 10 or b[2] > img.width - 10 or b[3] > img.height - 10: continue
            bb = (b[0] - 6, b[1] - 6, b[2] + 6, b[3] + 6)
            if hit(bb, others) or hit(bb, keep) or (own and hit(bb, own)): continue
            cov = B[int(b[1]):int(b[3]), int(b[0]):int(b[2])].mean()
            cands.append((cov + dist / 900, dist, b))
    if not cands: raise SystemExit(f'no clear tag spot for {text}')
    cov, dist, b = min(cands)
    b = tuple(int(v) for v in b)
    if dist >= 34:
        ex = min(max(x, b[0]), b[2]); ey = min(max(y, b[1]), b[3]); d.line([(ex, ey), (x, y)], fill=(242, 232, 200), width=3)
    d.rounded_rectangle(b, 10, fill=(250, 238, 200), outline=(200, 170, 90), width=2)
    d.text((b[0] + 14, b[1] + 4), text, font=TAGF, fill=(40, 34, 20)); return b, round(cov, 3), dist
def mask(img):
    L = img.convert('L'); a = np.asarray(L, float); e = np.asarray(L.filter(ImageFilter.FIND_EDGES), float)
    m0 = ((a > 60) | (e > 50)).astype('uint8') * 255
    d = np.asarray(Image.fromarray(m0).filter(ImageFilter.BoxBlur(4)), float) / 255
    return d > 0.08
def fits(m, x, y, w, h, pad=14):
    # m may be an integral image (float64, shape H+1 x W+1) for O(1) emptiness tests
    if m.dtype == np.float64:
        H_, W_ = m.shape[0] - 1, m.shape[1] - 1
        x0, y0, x1, y1 = int(x - pad), int(y - pad), int(x + w + pad), int(y + h + pad)
        if x0 < 0 or y0 < 0 or x1 > W_ or y1 > H_: return False
        return m[y1, x1] - m[y0, x1] - m[y1, x0] + m[y0, x0] == 0
    H_, W_ = m.shape; x0, y0, x1, y1 = int(x - pad), int(y - pad), int(x + w + pad), int(y + h + pad)
    if x0 < 0 or y0 < 0 or x1 > W_ or y1 > H_: return False
    return not m[y0:y1, x0:x1].any()
def integral(m): return np.pad(m.astype(np.float64), ((1, 0), (1, 0))).cumsum(0).cumsum(1)
def split(t):
    import re
    s = re.split(r'(?<=[.?!:])\s+', t)
    if len(s) == 1: return [t]
    # two balloons: first sentence(s) / rest, balanced by length
    best = min(range(1, len(s)), key=lambda k: abs(len(' '.join(s[:k])) - len(' '.join(s[k:]))))
    return [' '.join(s[:best]), ' '.join(s[best:])]
def place(img, balloons, keep, obst=()):
    m0 = mask(img).copy()
    for o in obst:
        o = [max(0, int(v)) for v in o]; m0[max(0, o[1] - 12):o[3] + 12, max(0, o[0] - 12):o[2] + 12] = True
    for k in keep:
        k = [max(0, int(v)) for v in k]; m0[max(0, k[1] - 10):k[3] + 10, max(0, k[0] - 10):k[2] + 10] = True
    iw, ih = img.size
    def cands(t, m):
        out, seen = [], set()
        for pad, B in [(14, b) for b in (Lt.B_MAIN, 48, 46, 44, 42, 40, 38)] + [(10, b) for b in (44, 40, 38, 36, 34)] + [(8, b) for b in (38, 36, 34, 32)]:
            for mw in (0.40, 0.48, 0.34, 0.56, 0.30, 0.64, 0.26):
                L = Lt.layout(t, mw * iw, B); w, h = int(L['w']), int(L['h'])
                for yy in range(int(0.03 * ih), ih - h - 10, 16):
                    for xx in range(int(0.02 * iw), iw - w - 10, 16):
                        key = (xx // 96, yy // 96, pad)
                        if key in seen: continue
                        if fits(m, xx, yy, w, h, pad):
                            seen.add(key); out.append((xx, yy, w, h, L))
                            if len(out) >= 30: return out
        return out
    def dfs(bi, m, chosen):
        if bi == len(balloons): return chosen
        for c in cands(balloons[bi], integral(m)):
            if bi:  # reading order: below the first balloon, or right of it on the same row
                px0, py0, pw0, ph0 = chosen[-1][:4]
                if not ((c[1] >= py0 + ph0 + 4 and c[0] >= px0 - 40) or (c[0] >= px0 + pw0 + 4 and abs(c[1] - py0) < ph0)): continue   # below must not start left of the first (v1 P4 OFF)
            m2 = m.copy(); m2[max(0, c[1] - 20):c[1] + c[3] + 20, max(0, c[0] - 20):c[0] + c[2] + 20] = True
            r = dfs(bi + 1, m2, chosen + [c])
            if r: return r
        return None
    out = dfs(0, m0, [])
    if not out: raise SystemExit(f'no clear balloon spot: {balloons}')
    area = sum(o[2] * o[3] for o in out) / (iw * ih); assert area <= 0.20, area
    for xx, yy, w, h, L in out: Lt.draw(img, L, xx, yy)
    return [[round(xx / iw, 3), round(yy / ih, 3), round((xx + w) / iw, 3), round((yy + h) / ih, 3)] for xx, yy, w, h, L in out], area
log = []; count_note = None
for p in D['panels']:
    if os.environ.get('PANELS') and str(p['panel']) not in os.environ['PANELS'].split(','): continue
    n = p['panel']; img = Image.open(os.path.join(R, f'p{n:02d}.png')).convert('RGB').resize((2048, 1152), Image.LANCZOS)
    pr = proj(n); keep = []; tlog = []
    obst = []
    for tp, bp in pr.get('_heads', []):
        for q, r in ((tp, 16), (bp, 14)):
            if q[2] > 0 and -r < q[0] * 2048 < 2048 + r and -r < (1 - q[1]) * 1152 < 1152 + r: X, Y = q[0] * 2048, (1 - q[1]) * 1152; obst.append((X - r, Y - r, X + r, Y + r))   # off-screen heads skipped (negative slice bug)
    for k, v in pr.items():
        if k.startswith('node_') and v[2] > 0 and 0 < v[0] < 1 and 0 < v[1] < 1: X, Y = v[0] * 2048, (1 - v[1]) * 1152; obst.append((X - 26, Y - 26, X + 26, Y + 26))
    B = bright(img)
    for text, key, *_ in TAGS[n]:
        if key is None:
            d = ImageDraw.Draw(img); w = d.textlength(text, font=TAGF); b = (2048 - w - 60, 30, 2048 - 32, 84)
            d.rounded_rectangle(b, 10, fill=(250, 238, 200), outline=(200, 170, 90), width=2); d.text((b[0] + 14, b[1] + 4), text, font=TAGF, fill=(40, 34, 20))
            keep.append(b); tlog.append((text, 'corner caption', 0)); continue
        x, y = pr[key][0] * 2048, (1 - pr[key][1]) * 1152
        assert pr[key][2] > 0 and 0 < x < 2048 and 0 < y < 1152, (n, key, x, y)
        b, cov, dist = tag(img, text, int(x), int(y), keep, obst, B); keep.append(b); tlog.append((text, cov, dist))
    if p['beat'] == 'B088.5':
        data = json.load(open(os.path.join(H, 'v2work', 'data_u10_v2.json')))
        inframe = [l['name'] for l in data['leaves'] if l['name'] in pr and 0.01 < pr[l['name']][0] < 0.99 and 0.01 < pr[l['name']][1] < 0.99 and pr[l['name']][2] > 0]
        assert pr['_leaves_drawn'] == 50, pr['_leaves_drawn']
        cnt = len(inframe); count_note = dict(drawn=pr['_leaves_drawn'], tips_in_frame=cnt, missing=[l['name'] for l in data['leaves'] if l['name'] not in inframe])
        d = ImageDraw.Draw(img); txt = f'{cnt}'; lab = 'directions on screen'
        x0, y0 = 1560, 900; d.rounded_rectangle([x0, y0, x0 + 440, y0 + 200], 22, fill=(16, 22, 30), outline=(240, 214, 140), width=4)
        d.text((x0 + 30, y0 + 18), txt, font=CNTF, fill=(255, 236, 170)); d.text((x0 + 30, y0 + 120), lab, font=TAGF, fill=(230, 220, 190))
        keep.append((x0, y0, x0 + 440, y0 + 200))
    bal = [] if not p['balloons'] else split(p['balloons'][0])
    bx, area = place(img, bal, keep, obst) if bal else ([], 0)
    img.save(os.path.join(O, p['img']), quality=92)
    log.append(dict(panel=n, beat=p['beat'], img=p['img'], src=f'v2work/render/p{n:02d}.png', visual='new', balloons=bal, tags=[t[0] for t in TAGS[n]], tag_place=tlog, balloon_boxes=bx, area=round(area, 3)))
    print(n, p['beat'], len(bal), 'balloons area', round(area, 3), 'tags', len(TAGS[n]))
ONLY = None
json.dump(dict(version='v2', panels=log, dimension_count=count_note), open(os.path.join(H, 'panels_v2.json'), 'w'), indent=1, ensure_ascii=False)
print('COUNT', count_note)
