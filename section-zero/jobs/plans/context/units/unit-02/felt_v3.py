#!/usr/bin/env python3
"""Unit 2 v3 felt clean-up (deterministic, frame-driven, no generation). fresh_recheck_v2.md: P5/P10/P12/P14/P23 OFF
for invented felt specks, a dot band (P12) and a cream glow behind the boats (P10/P23); P5 'galleon' n smeared.
Method: panels_v2 are already aligned to their frame (grade_v2). Where the FRAME is plain felt at pixel scale
(local detail low within a 5 px neighbourhood, inside the tray), any comic pixel that departs from the cel-softened
frame by > TOL luma (a speck, dot or glow the frame does not have) takes the softened frame value. Objects, labels,
lines and ink stay comic because the frame has detail there. P5 also gets the label exact-content patch (frame,
regular weight) used for P3 in grade_v2. usage: felt_v3.py <in_dir> <out_dir> img...   (e.g. p05 p10 p12 p14 p22)"""
import sys, os, numpy as np
from PIL import Image, ImageFilter, ImageOps, ImageDraw
H = os.path.dirname(os.path.abspath(__file__)); src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
W, HH, TOL = 1280, 720, 10
TRAY = (285, 70, 1110, 665)          # felt interior of the fixed tray camera (rim excluded)
TRAYS = {'p01': (395, 305, 1035, 640)}   # P1 = wide room view, tray smaller (fresh_recheck_v3: P1 tray specks)
BAND = {'p03': [], 'p05': [(730, 385, 810, 445)], 'p10': [(600, 495, 625, 515)], 'p12': [], 'p13': [(528, 418, 558, 444)], 'p14': []}
L_ = [(0, 616, 268, 628), (1128, 616, 1279, 628)]
RAWBOX = {'p04': L_ + [(140, 86, 268, 96), (1128, 86, 1279, 96)], 'p09': L_ + [(124, 205, 265, 215), (1126, 205, 1279, 215), ],
          'p14': L_, 'p16': L_ + [(0, 510, 180, 519)], 'p23': [(0, 295, 128, 524)], 'p24': [(0, 295, 128, 524)], 'p25': [(0, 295, 128, 524)]}
STROKE = {'p09': [(0, 356, 272, 370), (1118, 356, 1280, 371)]}
SHADOW = {'p22'}   # fresh_check_v3: P23 hatched shadow ovals + ghost galleon outline
LABEL = {'p05': [(900, 345, 1075, 405)], 'p13': [(888, 334, 1082, 404)], 'p12': [(893, 228, 1082, 330)], 'p22': [(905, 360, 1035, 398)]}   # re-inked labels
PATCH = {'p03': [(944, 462, 1022, 560)],   # fresh_check_v3 minor: the 8 is still fading in on the frame
         'p05': [(582, 262, 738, 338), (770, 405, 830, 470), (752, 450, 800, 474)],   # fresh_check_v3: yacht portholes (frame), ghost disc by the 4 marker
         'p13': [(972, 424, 997, 460)],   # black diamond dots on the lines under the ruler
         'p22': [(446, 318, 494, 344), (1013, 300, 1042, 324)]}   # P23 residual hatch strokes (canoe shadow, galleon hull edge)
def soft(fr):
    sm = fr.filter(ImageFilter.SMOOTH_MORE); return Image.blend(sm, ImageOps.posterize(sm, 5), 0.3)
for nm in sys.argv[3:]:
    gt = 'groundtruth/v2' if nm.endswith('a') and os.path.exists(os.path.join(H, 'groundtruth/v2', nm + '.jpg')) else 'groundtruth/v1'   # MAP: p20a/p21a frames live in v2
    fr = Image.open(os.path.join(H, gt, nm + '.jpg')).convert('RGB').resize((W, HH))
    if nm == 'p01':   # recheck4: wide room view = cel-softened frame whole (v2 wood strokes drew lines off the tray, yellow book pages)
        soft(fr).save(os.path.join(out, nm + '.jpg'), quality=93); print('p01: cel-softened frame'); continue
    pa = Image.open(os.path.join(src, nm + '.jpg')).convert('RGB').resize((W, HH))
    # object mask: frame pixels that differ from the local felt colour (grain removed by a small blur first);
    # felt grain itself is not detail, so every felt pixel away from an object is restored from the frame
    fa = np.asarray(fr.filter(ImageFilter.GaussianBlur(1.5)), float)
    x0, y0, x1, y1 = TRAYS.get(nm, TRAY); reg = fa[y0:y1, x0:x1].reshape(-1, 3)
    med = np.median(reg, 0); near = reg[np.abs(reg - med).max(1) < 14]; felt = np.median(near, 0)[None, None, :]
    dist = np.abs(fa - felt).max(2)
    if nm in SHADOW:   # frame drop shadows = felt darkened evenly in R,G,B: treat as felt so the comic's hatched shadow ovals go
        rt = fa / felt; lum = rt.mean(2); shade = (rt.max(2) - rt.min(2) < 0.07) & (lum > 0.55) & (lum < 0.97)
        dist = np.where(shade, 0, dist)
    obj = Image.fromarray(((dist > 24) * 255).astype('uint8')).filter(ImageFilter.MaxFilter(3))
    plain = np.asarray(obj, float) < 128
    inside = np.zeros(dist.shape, bool); x0, y0, x1, y1 = TRAYS.get(nm, TRAY); inside[y0:y1, x0:x1] = True
    so = np.asarray(soft(fr), float); o = np.asarray(pa, float)
    diff = np.abs(o.mean(2) - so.mean(2)); g = diff
    bad = plain & inside & (diff > TOL)
    m = np.asarray(Image.fromarray((plain & inside).astype('uint8') * 255).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2)), float) / 255
    # whole plain felt takes the soft frame (felt texture = frame's), feathered at object edges
    w = m[..., None]
    o2 = o * (1 - w) + so * w
    pm = Image.new('L', (W, HH), 0); dd = ImageDraw.Draw(pm)
    for bx in PATCH.get(nm, []): dd.rectangle(bx, fill=255)
    pm = np.asarray(pm.filter(ImageFilter.GaussianBlur(4)), float)[..., None] / 255
    o2 = o2 * (1 - pm) + so * pm
    lm = Image.new('L', (W, HH), 0); dl = ImageDraw.Draw(lm)
    for bx in LABEL.get(nm, []): dl.rectangle(bx, fill=255)
    lm = np.asarray(lm.filter(ImageFilter.GaussianBlur(3)), float)[..., None] / 255
    o2 = o2 * (1 - lm) + np.asarray(fr, float) * lm      # labels: the frame itself, sharp (P13 'anything' softer than frame)
    # small-blob gate (fresh_recheck_v3 + recheck2): any isolated mark under 80 px, lighter OR darker than the RAW frame
    # by >35 luma, anywhere in the tray, takes the raw frame (not the softened one — that blurred text and broke axes).
    # Long comic outlines are big connected blobs and stay. Applied to every panel, every run.
    from scipy import ndimage
    fa = np.asarray(fr, float)
    dk = (np.abs(fa.mean(2) - o2.mean(2)) > 35) & inside
    lab, nl = ndimage.label(dk); sz = ndimage.sum(dk, lab, range(1, nl + 1))
    small = np.isin(lab, np.where(sz < 80)[0] + 1)
    small = ndimage.binary_dilation(small, iterations=2)[..., None]
    o2 = np.where(small, fa, o2)
    print(f'  {nm}: gated blobs {int((sz < 80).sum())}')
    # RAW BAND (fresh_recheck2_v3): on panels whose ruler/axis/'4' disc came out speckled or uneven in the cel pass,
    # the axis + ruler rows (found from the frame's own green/gold pixels) and named boxes take the raw frame.
    fa0 = np.asarray(fr, float); _x0, _y0, _x1, _y1 = TRAYS.get(nm, TRAY); _d = (fa0.mean(2)[:, _x0:_x1] < 110).sum(1); _d[:_y0 + 70] = 0; _d[_y1 - 70:] = 0
    if nm in BAND or _d.max() > 500:   # recheck3: every panel that has the axis gets the raw band, not a hand list
        fa = np.asarray(fr, float); r, g, bb = fa[..., 0], fa[..., 1], fa[..., 2]
        green = (g > r + 15) & (g < 110) & (bb < 110); gold = (r > 150) & (g > 100) & (bb < 90) & (r - bb > 80)
        bm = np.zeros(green.shape, bool); x0, y0, x1, y1 = TRAYS.get(nm, TRAY)
        dkr = (fa.mean(2)[:, x0:x1] < 110).sum(1); dkr[:y0 + 70] = 0; dkr[y1 - 70:] = 0; ax = int(dkr.argmax())   # the axis = the longest dark row (measured: y 453-456)
        allr = [ax - 41, ax + 1]                                   # ruler + pins sit in the 40 rows above the axis
        if allr: bm[min(allr) - 9:max(allr) + 10, x0:x1] = True     # one contiguous span: ruler, pins and axis together
        for bx in BAND.get(nm, []): bm[bx[1]:bx[3], bx[0]:bx[2]] = True
        bmf = np.asarray(Image.fromarray((bm * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(2)), float)[..., None] / 255
        o2 = o2 * (1 - bmf) + fa * bmf
        print(f'  {nm}: raw band rows {int(bm.any(1).sum())} axis y {ax}')
    # OBJECTS RAW (fresh_recheck3_v3): boats, tags, discs, clips keep the frame's own pixels (the cel pass added specks,
    # halos, blotches, doubled clip outlines); a 7 px ring around each object also takes the frame (halos).
    # The comic look stays as one deterministic ink outline traced from the frame's own object edge.
    fa = np.asarray(fr, float); ob = (np.asarray(obj) > 127) & inside
    lab, nl = ndimage.label(ob); szo = ndimage.sum(ob, lab, range(1, nl + 1)) if nl else np.array([])
    big = np.isin(lab, np.where(szo > 300)[0] + 1)
    ring = ndimage.binary_dilation(big, iterations=7)
    rf = np.asarray(Image.fromarray((ring * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.5)), float)[..., None] / 255
    o2 = o2 * (1 - rf) + fa * rf
    sl = ndimage.find_objects(lab)
    keep = [i + 1 for i in range(nl) if szo[i] > 1500 and min(sl[i][0].stop - sl[i][0].start, sl[i][1].stop - sl[i][1].start) >= 30]  # no letters
    huge = np.isin(lab, keep); huge = ndimage.binary_fill_holes(huge)
    edge = huge & ~ndimage.binary_erosion(huge, iterations=2)
    core = np.zeros(edge.shape, bool); tx0, ty0, tx1, ty1 = TRAYS.get(nm, TRAY); core[ty0 + 6:ty1 - 6, tx0 + 6:tx1 - 6] = True
    edge &= core      # recheck4: never ink the tray box itself (solid rectangle across the rounded rim)
    o2 = np.where(edge[..., None], fa * 0.45, o2)
    print(f'  {nm}: objects raw {int((szo > 300).sum())}, inked {int((szo > 1500).sum())}')
    # RAW BOXES (fresh_recheck5_v3): straight dark lines the v2 wood styling drew across the wood, and the recoloured
    # leaf/key cards on the wood, take the frame's own pixels (feathered)
    if nm in RAWBOX:
        rm = Image.new('L', (W, HH), 0); dq = ImageDraw.Draw(rm)
        for bx in RAWBOX[nm]: dq.rectangle(bx, fill=255)
        rm = np.asarray(rm.filter(ImageFilter.GaussianBlur(2)), float)[..., None] / 255
        o2 = o2 * (1 - rm) + np.asarray(fr, float) * rm
        print(f'  {nm}: raw boxes {len(RAWBOX[nm])}')
    # STROKE FIX (fresh_recheck6_v3): a straight wood stroke is removed by a vertical median of the panel itself, so the
    # cel wood colour stays (a raw-frame box would show photo wood inside cel wood)
    for (a, b_, c, e) in STROKE.get(nm, []):
        reg = o2[b_ - 8:e + 8, a:c]; med = ndimage.median_filter(reg, size=(17, 1, 1))
        wv = np.zeros(reg.shape[:2]); wv[8:-8] = 1; wv = ndimage.gaussian_filter(wv, 2)[..., None]
        o2[b_ - 8:e + 8, a:c] = reg * (1 - wv) + med * wv
        print(f'  {nm}: stroke fix {a, b_, c, e}')
    res = Image.fromarray(o2.clip(0, 255).astype('uint8')); dr = ImageDraw.Draw(res)
    L = np.asarray(fr.convert('L'), float)
    for (a, b, c, e) in []:          # recheck4: tilted tags got a floating flat outline; objects are now ink-traced instead. re-ink the patched label's outline like every other comic label
        ys, xs = np.where(L[b:e, a:c] > 200)
        if len(xs) > 50:
            bb = (a + xs.min() - 1, b + ys.min() - 1, a + xs.max() + 1, b + ys.max() + 1); dr.rounded_rectangle(bb, 7, outline=(58, 44, 30), width=2)
    res.save(os.path.join(out, nm + '.jpg'), quality=93)
    print(f'{nm}: plain-felt px {int((plain & inside).sum())}, departures fixed {int(bad.sum())}, label patch {nm in LABEL} patches {len(PATCH.get(nm, []))}')
