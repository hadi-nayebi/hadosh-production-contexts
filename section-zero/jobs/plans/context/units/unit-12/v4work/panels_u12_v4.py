#!/usr/bin/env python3
"""Unit 12 v4 panels (row 34606 UPDF-FIX-U12V3-P16, Route A): bake exact desc_v2 balloons
(at desc_v2 balloon_boxes) + word tags (proj.json positions) onto the bare v3 renders
P2/P4/P11/P12/P13/P17, and assemble the re-rendered P16 (8 dim chains + one enlarged
chain, final word 'town.' gold large). Output panels_v4/pNN.jpg 2048x1152 + panels_v4.json.
Assembly method = v2work/panels_u12_v2.py (lettering balloons, Kalam tags); balloons are
placed at the desc_v2 boxes instead of auto-placed, so boxes stay exact.
usage: panels_u12_v4.py [2,4,11,12,13,16,17]"""
import os, sys, json, hashlib
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); U = os.path.join(H, '..')
sys.path.insert(0, os.path.join(U, '..', 'unit-01')); import lettering as Lt
O = os.path.join(U, 'panels_v4'); os.makedirs(O, exist_ok=True)
D = json.load(open(os.path.join(U, 'desc_v2.json')))
SH = {s['panel']: s for s in json.load(open(os.path.join(H, 'shots_u12_v4.json')))['shots']}
W, HH = 2048, 1152
HAND = os.path.join(U, '..', 'unit-01', 'fonts', 'Kalam-Bold.ttf')
SRC = {n: os.path.join(U, 'v3work', 'render') for n in (2, 4, 11, 12, 13, 17)}
SRC[16] = os.path.join(H, 'render')
def sent(n, key='s1', size=40, b=1.0):
    ws = [w for w, _ in SH[n][key]['words']]
    return [(f'{key}{i}', w, 0, -size * 0.2, size, b) for i, w in enumerate(ws) if w != '____']
WORDS16 = ['The', 'river', 'rose', 'over', 'its', 'bank,', 'and', 'flooded', 'the']
LAB = {
 2: sent(2) + sent(2, 's2'),
 4: sent(4) + sent(4, 's2', 40, 0.5),
 11: [(f'r{i}', w, 0, 38, 28, 1.0) for i, (w, _) in enumerate(SH[11]['river'])],  # tags below balloon2 (desc box overlaps raised v3 row)
 12: [(f'r{i}', w, 0, -6, 28, 1.0) for i, (w, _) in enumerate(SH[12]['river'])],
 13: sent(13, size=52),
 16: [(f'big{i}', w, 0, -64 if i % 2 == 0 else -124, 40, 0.82) for i, w in enumerate(WORDS16)],
 17: sent(17, size=44),
}
F = lambda s: ImageFont.truetype(HAND, s)
def label(img, xy, text, size=44, b=1.0, fill=None):
    d = ImageDraw.Draw(img); f = F(size); tw = d.textlength(text, font=f)
    x = min(max(xy[0] - tw / 2, 12), W - tw - 12); y = min(max(xy[1] - size / 2, 12), HH - size * 1.4 - 12)
    for o in range(3, 0, -1): d.text((x, y), text, font=f, fill=(0, 0, 0), stroke_width=max(1, o * size // 22), stroke_fill=(5, 6, 8))
    d.text((x, y), text, font=f, fill=fill or tuple(int(c * b + 40 * (1 - b)) for c in (245, 238, 214)))
    return (x, y, x + tw, y + size * 1.3)
def balloon_at_box(img, text, box):
    """layout at B=50 (desc_v2 boxes were derived at B=50) with maxw tuned so the cloud
    fills the desc_v2 box; draw at box top-left. Returns actual box fractions."""
    bx, by = box[0] * W, box[1] * HH; bw, bh = (box[2] - box[0]) * W, (box[3] - box[1]) * HH
    best = None
    for B in (50, 49, 48, 51, 52, 47, 46, 45, 44, 43, 42, 41, 40, 39, 38):
        for mw in range(int(bw * 0.55), int(bw * 1.05), 4):
            L = Lt.layout(text, mw, B)
            if L['w'] > bw + 6 or L['h'] > bh + 6: continue
            err = abs(L['w'] - bw) + 2 * abs(L['h'] - bh) + 3 * abs(B - 50)
            if best is None or err < best[0]: best = (err, L)
    assert best, f'no layout fits box {box} for {text!r}'
    L = best[1]; Lt.draw(img, L, int(bx), int(by))
    return [round(bx / W, 3), round(by / HH, 3), round((bx + L['w']) / W, 3), round((by + L['h']) / HH, 3)]
log = []
only = set(sys.argv[1].split(',')) if len(sys.argv) > 1 else None
for p in D['panels']:
    n = p['panel']
    if n not in SRC or (only and str(n) not in only): continue
    src = os.path.join(SRC[n], 'p%02d.png' % n)
    img = Image.open(src).convert('RGB').resize((W, HH), Image.LANCZOS)
    pj = json.load(open(os.path.join(SRC[n], 'p%02d.proj.json' % n)))
    tags = []
    for k, text, dx, dy, size, b in LAB.get(n, []):
        assert k in pj, f'panel {n} no proj key {k}'
        x, y = pj[k][0] * W, (1 - pj[k][1]) * HH; tags.append(text); label(img, (x + dx, y + dy), text, size, b)
    extra = {}
    if n == 13:  # BANK first-read stamp, baked (builder overlay must be dropped in v4 assembly); clear of balloons/arcs
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([40, 258, 470, 400], 36, fill=(250, 244, 226), outline=(160, 110, 20), width=10)
        d.text((100, 280), 'BANK', font=F(92), fill=(90, 60, 10))
        extra['bank_stamp_box'] = [round(40 / W, 3), round(258 / HH, 3), round(470 / W, 3), round(400 / HH, 3)]
    if n == 16:  # final word gold + large: 260px Kalam at 2048 wide = ~52px at 412px wide, cap-height >34px there
        x, y = pj['big9_label'][0] * W - 80, (1 - pj['big9_label'][1]) * HH - 36
        glow = Image.new('RGB', (W, HH), (0, 0, 0)); gd = ImageDraw.Draw(glow)
        f = F(260); tw = gd.textlength('town.', font=f)
        gd.text((x - tw / 2, y - 130), 'town.', font=f, fill=(150, 95, 10))
        img = Image.blend(img, Image.blend(img, glow.filter(ImageFilter.GaussianBlur(18)), 0.85), 0.55)
        box = label(img, (x, y), 'town.', 260, 1.0, fill=(255, 182, 39))
        tags.append('town.'); extra['gold_word'] = 'town.'
        extra['gold_word_box'] = [round(v / s, 3) for v, s in zip(box, (W, HH, W, HH))]
        extra['gold_word_font_px_at_2048'] = 260
    bx = [balloon_at_box(img, t, b) for t, b in zip(p['balloons'], p['balloon_boxes'])]
    out = os.path.join(O, 'p%02d.jpg' % n); img.save(out, quality=92)
    sha = hashlib.sha256(open(out, 'rb').read()).hexdigest()
    log.append(dict(panel=n, beat=p['beat'], img='p%02d.jpg' % n, balloons=p['balloons'],
                    balloon_boxes=bx, desc_v2_boxes=p['balloon_boxes'], tags=tags,
                    bytes=os.path.getsize(out), sha256=sha, **extra))
    print(n, p['beat'], 'balloons', bx, 'tags', len(tags), 'sha', sha[:12])
pf = os.path.join(U, 'panels_v4.json')
old = json.load(open(pf))['panels'] if os.path.exists(pf) else []
keep = {x['panel']: x for x in old}; keep.update({x['panel']: x for x in log})
json.dump(dict(version='v4', row=34606, panels=[keep[k] for k in sorted(keep)]), open(pf, 'w'), indent=1, ensure_ascii=False)
print('panels_v4.json', sorted(keep))
