#!/usr/bin/env python3
"""Unit 14 v1 panels: workshop panels = image-edit results (gen/*.webp, prompts in PROMPTS.md) and Blender renders (render/p05,p06),
upscaled to 2048x1152; balloons by unit-01 lettering.place in the top band, never over keep-out boxes (props that carry the beat);
one code-placed word: 'transformers' on P8 (B107: name lettered once)."""
import os, sys, json, glob
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); U = os.path.join(H, '..')
sys.path.insert(0, os.path.join(U, '..', 'unit-01')); import lettering as Lt
O = os.path.join(U, 'panels_v2'); V1 = os.path.join(U, 'v1work'); os.makedirs(O, exist_ok=True)
D = json.load(open(os.path.join(U, 'desc_v1.json'))); W, HH = 2048, 1152
HAND = os.path.join(U, '..', 'unit-01', 'fonts', 'Kalam-Bold.ttf')
V2SRC = {1: 'u14v2-p01', 3: 'u14v2-p03-empty', 4: 'u14v2-p04-empty', 9: 'u14v2-p09', 10: 'u14v2-p10', 11: 'u14v2-p11', 13: 'u14v2-p13-empty'}
def src(n):
    if n in V2SRC: return sorted(glob.glob(os.path.join(H, 'gen', 'media-generation-%s-0-*.webp' % V2SRC[n])))[0]
    if n in (5, 6): return os.path.join(H, 'render', 'p%02d.png' % n)
    H1 = V1
    stem = {1: 'p01', 2: 'p02', 3: 'p03', 4: 'p04', 7: 'p07', 8: 'p08', 9: 'p09', 10: 'p09b', 11: 'p10', 12: 'p11', 13: 'p12'}.get(n)
    g = sorted(glob.glob(os.path.join(H1, 'gen', 'media-generation-u14-%s-0-*.webp' % stem))) if stem else []
    return g[0]
KEEP = {1: [(0.58, 0.30, 0.86, 0.62)], 2: [(0.48, 0.10, 0.92, 0.62)], 3: [(0.84, 0.0, 1.0, 0.40), (0.0, 0.25, 0.30, 0.75)],
        4: [(0.42, 0.06, 0.70, 0.70)], 5: [], 6: [], 7: [(0.62, 0.30, 0.84, 0.62)], 8: [(0.38, 0.26, 0.86, 0.60)],
        9: [(0.62, 0.30, 0.95, 0.75)], 10: [(0.62, 0.30, 0.95, 0.75)], 11: [(0.62, 0.30, 0.95, 0.75)], 12: [(0.60, 0.235, 0.86, 0.72), (0.20, 0.27, 0.60, 0.40), (0.258, 0.244, 0.353, 0.411), (0.186, 0.342, 0.269, 0.499), (0.025, 0.483, 0.136, 0.744), (0.409, 0.284, 0.638, 0.353), (0.582, 0.447, 0.655, 0.585)], 13: [(0.30, 0.45, 0.80, 0.80)]}
BAND = {9: 0.34, 10: 0.34, 11: 0.34, 12: 0.235}   # v2 P12: both balloons in the top band over the back shelves, clear of stools/bulb
LAB = {8: [('transformers', 0.33, 0.85, 74)]}   # moved off the '1, 2, 3...' prop (grounded 0.44-0.62 x, 0.57-0.62 y) to clear table (fresh check P8)
# tray box (u0, v0, u1, v1) from visual grounding of the empty-tray edits; arrows render/tray_arrows.png composited with origin at the near-left corner
# arrows: render/tray_pNN.png (ortho, 256 px/unit, origin at render centre 512,512, vectors from grounded tray corners);
# pasted 1:1 so the origin lands on the tray's front-left corner (grounded, px in 2048x1152), nudged 1.5% inward.
TRAY = {n: 'tray_p%02d' % n for n in (3, 4, 13)}   # v2: render/tray_pNN.png (2048 canvas, origin at 1024,1024) + tray_pNN.json (origin px from grounded inner corners, already inside the corner)
def tray_arrows(img, t):
    sp = json.load(open(os.path.join(H, t + '.json'))); ox, oy = sp['origin']; a = Image.open(os.path.join(H, 'render', t + '.png')).convert('RGBA')
    img.paste(a, (int(round(ox - 1024)), int(round(oy - 1024))), a)
def vignette(img, k=0.55):   # P13 end card: edge fall-off (v1 got it from the image edit; the v2 tray edit lightened it)
    import numpy as np
    w, h = img.size; yy, xx = np.mgrid[0:h, 0:w]; r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    m = np.clip(1 - k * np.clip(r - 0.55, 0, None) / 0.85, 0.25, 1)[..., None]
    return Image.fromarray((np.asarray(img, float) * m).astype('uint8'))
def label(img, text, u, v, size):
    d = ImageDraw.Draw(img); f = ImageFont.truetype(HAND, size); tw = d.textlength(text, font=f); x, y = u * W - tw / 2, v * HH - size / 2
    d.text((x, y), text, font=f, fill=(255, 241, 194), stroke_width=max(2, size // 14), stroke_fill=(40, 26, 12))
log = []
only = set(sys.argv[1].split(',')) if len(sys.argv) > 1 else None
for p in D['panels']:
    n = p['panel']
    if only and str(n) not in only: continue
    s = src(n)
    if not os.path.exists(s): print('missing', n); continue
    img = Image.open(s).convert('RGB').resize((W, HH), Image.LANCZOS); tags = []
    if n in TRAY: tray_arrows(img, TRAY[n]); tags.append('3D arrows (Blender) from one origin inside the tray corner')
    if n == 13: img = vignette(img)
    for t, u, v, sz in LAB.get(n, []): label(img, t, u, v, sz); tags.append(t)
    pjf = os.path.join(H, 'render', 'p%02d.proj.json' % n)
    if n == 6 and os.path.exists(pjf):   # sentence words at their projected 3D positions (unit-12 panels recipe)
        pj = json.load(open(pjf)); SH = {x['panel']: x for x in json.load(open(os.path.join(H, 'shots_u14_v2.json')))['shots']}
        for i, (w, _) in enumerate(SH[6]['s1']['words']):
            k = 's1%d' % i
            if k in pj: label(img, w, pj[k][0], 1 - pj[k][1] - 0.01, 52); tags.append(w)
    if n == 6:   # sentence row sits in the top band: balloons go below the threads (labels stay readable)
        bl, boxes = Lt.place(img, p['balloons'][:1], [], band=0.99, start_y=0.64)
        y1 = boxes[0][3] / HH + 0.045; bl2, boxes2 = Lt.place(img, p['balloons'][1:], [], band=0.99, start_y=y1)   # v2: 4.5% gap, cloud scallops never touch; bl, boxes = bl + bl2, boxes + boxes2
    else:
      try:
        probe = img.copy(); Lt.place(probe, p['balloons'], KEEP.get(n, []), band=BAND.get(n, 0.30))
        bl, boxes = Lt.place(img, p['balloons'], KEEP.get(n, []), band=BAND.get(n, 0.30))
      except SystemExit:   # two long balloons: second one goes on its own row below the first (unit-02 v3 recipe)
        bl, boxes = Lt.place(img, p['balloons'][:1], KEEP.get(n, []), band=0.30)
        b0 = boxes[0]; y1 = b0[3] / HH + 0.045
        bl2, boxes2 = Lt.place(img, p['balloons'][1:], KEEP.get(n, []) + [(b0[0] / W, b0[1] / HH, b0[2] / W, b0[3] / HH)], band=y1 + 0.22, start_y=y1)
        bl, boxes = bl + bl2, boxes + boxes2
    area = sum((b[2] - b[0]) * (b[3] - b[1]) for b in boxes) / (W * HH)
    assert area <= 0.20, (n, area)
    img.save(os.path.join(O, p['img']), quality=92)
    log.append(dict(panel=n, beat=p['beat'], img=p['img'], visual='new', source=os.path.relpath(s, U), balloons=p['balloons'], tags=tags,
                    balloon_boxes=[[round(b[0] / W, 3), round(b[1] / HH, 3), round(b[2] / W, 3), round(b[3] / HH, 3)] for b in boxes], area=round(area, 3), lettering=bl))
    print(n, p['beat'], 'area', round(area, 3))
pf = os.path.join(U, 'panels_v2.json'); old = json.load(open(pf))['panels'] if os.path.exists(pf) else []
keep = {x['panel']: x for x in old}; keep.update({x['panel']: x for x in log})
json.dump(dict(version='v2', panels=[keep[k] for k in sorted(keep)]), open(pf, 'w'), indent=1, ensure_ascii=False)
