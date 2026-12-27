"""Unit 2 v1 on-screen text QA on the RENDERED video (the lesson labels are printed card textures, not Blender text
objects, so qa_labels_scene.py only sees the cover and dictionary print).
For settled frames: find text strokes (dark ink on light card, or light ink on dark plate), group them into words,
measure glyph height in px at 720p and the WCAG contrast ratio against the plate right around them.
Spelling: every label word (from the inventory / scene names) vs the locked transcript Words.csv.
Writes logs/qa_text_v1.json and qa-text-sheet.jpg (boxes with px and ratio)."""
import json, csv, re, subprocess as sp, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
H = '/home/hatch/workspace/projects/section-zero-blender/'; W = H + 'unit2-ravi-v1/'
V = W + 'Unit-02-Ravi-v1.mp4'
FRAMES = {150: 'ID cards + 2/4/8', 380: 'counter 4 tied to yacht', 690: '"twice" token', 840: 'trade cards',
          1650: 'size cards + SIZE guide', 1800: '"c. 1600" era ticket', 2330: 'order keys', 2745: '[8] tag'}
def frame(f):
    raw = sp.run(['ffmpeg', '-v', 'error', '-ss', '%.4f' % ((f - 1) / 30 + .005), '-i', V, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=sp.PIPE).stdout
    return np.frombuffer(raw, np.uint8).reshape(720, 1280, 3)
def L(rgb):
    c = rgb / 255.0; c = np.where(c <= .03928, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    return .2126 * c[..., 0] + .7152 * c[..., 1] + .0722 * c[..., 2]
def words(lum, ink):
    lab, n = nd.label(ink); objs = nd.find_objects(lab); keep = np.zeros_like(ink)
    for i, sl in enumerate(objs, 1):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if 8 <= h <= 60 and w <= 60 and (lab[sl] == i).sum() >= 12: keep[sl] |= lab[sl] == i
    grp, m = nd.label(nd.binary_dilation(keep, np.ones((5, 19), bool)))
    out = []
    for j, sl in enumerate(nd.find_objects(grp), 1):
        mask = (grp[sl] == j) & keep[sl]
        if mask.sum() < 40: continue
        ys, xs = np.nonzero(mask); y0, y1 = sl[0].start + ys.min(), sl[0].start + ys.max() + 1; x0, x1 = sl[1].start + xs.min(), sl[1].start + xs.max() + 1
        if x1 - x0 > 420: continue
        out.append((x0, y0, x1, y1))
    return out, keep
res = []; tiles = []
for f, what in FRAMES.items():
    img = frame(f); lum = L(img.astype(float))
    found = []
    for mode in ('dark', 'light'):
        ink = (lum < .12) if mode == 'dark' else (lum > .55)
        boxes, keep = words(lum, ink)
        for x0, y0, x1, y1 in boxes:
            X0, Y0, X1, Y1 = max(0, x0 - 5), max(0, y0 - 5), min(1280, x1 + 5), min(720, y1 + 5)
            reg = lum[Y0:Y1, X0:X1]; k = keep[Y0:Y1, X0:X1]
            bg = reg[~k & ~nd.binary_dilation(k, iterations=1)]
            if bg.size < 30: continue
            if mode == 'dark':
                Li, Lb = np.percentile(reg[k], 20), np.percentile(bg, 70)
                if Lb < .45: continue           # dark ink must sit on a light plate
            else:
                Li, Lb = np.percentile(reg[k], 80), np.percentile(bg, 30)
                if Lb > .08: continue           # light ink only on a dark plate
            ratio = (max(Li, Lb) + .05) / (min(Li, Lb) + .05)
            found.append(dict(frame=f, scene=what, mode=mode, box=[int(x0), int(y0), int(x1), int(y1)], height_px=int(y1 - y0), contrast=round(float(ratio), 2)))
    res += found
    im = Image.fromarray(img.copy()); d = ImageDraw.Draw(im)
    for r in found:
        x0, y0, x1, y1 = r['box']; col = (220, 30, 30) if r['height_px'] < 20 or r['contrast'] < 3 else ((230, 150, 0) if r['height_px'] < 24 else (20, 160, 60))
        d.rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], outline=col, width=2); d.text((x0, max(0, y0 - 12)), '%dpx %.1f:1' % (r['height_px'], r['contrast']), fill=col)
    d.text((8, 8), 'F%d  %s' % (f, what), fill=(255, 255, 255))
    tiles.append(im.resize((640, 360)))
sheet = Image.new('RGB', (1280, 360 * ((len(tiles) + 1) // 2)))
for i, t in enumerate(tiles): sheet.paste(t, ((i % 2) * 640, (i // 2) * 360))
sheet.save(W + 'qa-text-sheet.jpg', quality=88)
# spelling
vocab = {re.sub(r"[^a-z0-9']", '', w['Word'].lower()) for w in csv.DictReader(open(H + 'work/cut13/Guide/Words.csv', encoding='utf-8-sig'))}
LABELS = ['canoe', 'yacht', 'galleon', 'anything', 'twice', 'smaller', 'size', 'larger', 'c. 1600', '2', '4', '8', 'LLM', 'dictionary', 'English']
NUM = {'2': 'two', '4': 'four', '8': 'eight'}
spell = []
for w in LABELS:
    toks = [re.sub(r"[^a-z0-9']", '', t.lower()) for t in w.split()]
    ok = all(t in vocab or NUM.get(t, '#') in vocab or t in ('c', '1600') for t in toks if t)
    spell.append(dict(label=w, in_transcript=ok))
small = [r for r in res if r['height_px'] < 20]; low = [r for r in res if r['contrast'] < 3]
out = dict(text=res, spelling=spell, n_words=len(res), min_height=min(r['height_px'] for r in res), min_contrast=min(r['contrast'] for r in res),
           under_20px=small, under_3to1=low, under_24px=[r for r in res if r['height_px'] < 24])
json.dump(out, open(W + 'logs/qa_text_v1.json', 'w'), indent=1)
print('words', len(res), 'min px', out['min_height'], 'min contrast', out['min_contrast'], 'under20', len(small), 'under24', len(out['under_24px']), 'low contrast', len(low))
for r in small + low: print('  FLAG', r)
print('spelling', [s for s in spell if not s['in_transcript']] or 'all labels are transcript words')
