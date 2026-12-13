"""Measured text contrast on the rendered film (WCAG 2.2 SC 1.4.3: 4.5:1, 3:1 for titles).
For every readable label, a still is taken once the label is fully revealed; inside the label's box the
pixels close to the text colour are the text; the local background is the ring of pixels within 8 px of
the text strokes. The worst case is used: the 75th-percentile background for light text, the 25th for
dark text, so an uneven patch behind the text counts against it. The box is searched with a 40 px margin,
because a label printed on a set piece moves with the camera. Usage: contrast.py [units...]"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
units = sys.argv[1:] or ['u1', 'u2', 'u3', 'u4']
def lin(c): c = c/255.0; return np.where(c <= 0.04045, c/12.92, ((c+0.055)/1.055)**2.4)
def lum(rgb): r, g, b = lin(rgb[..., 0]), lin(rgb[..., 1]), lin(rgb[..., 2]); return 0.2126*r+0.7152*g+0.0722*b
def hexrgb(h):
    h = h.lstrip('#'); return np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], float)
jobs = []
for u in units:
    for l in json.load(open(os.path.join(ROOT, 'qa', f'labels-{u}.json')))['labels']:
        if l.get('tier') == 'texture' or not l.get('color', '').startswith('#'): continue
        t0, t1 = l['t']; t = t0 + 0.9 if t1 is None else min(t0 + 0.9, (t0 + t1)/2)
        jobs.append((u, l, round(t, 2)))
times = sorted({j[2] for j in jobs}); d = os.path.join(ROOT, '..', 'contrast_stills')
subprocess.run(['node', os.path.join(ROOT, 'tools', 'render.mjs'), '--stills', ','.join(map(str, times)), '--dir', '../contrast_stills'], check=True, capture_output=True)
rows, bad = [], 0
for u, l, t in jobs:
    im = np.asarray(Image.open(os.path.join(d, f't{t:07.2f}.png')).convert('RGB'), float)
    H, W = im.shape[:2]; m = 40
    x0, y0, x1, y1 = [int(round(v)) for v in l['box']]
    x0, y0, x1, y1 = max(0, x0-m), max(0, y0-m), min(W, x1+m), min(H, y1+m)
    reg = im[y0:y1, x0:x1]; tc = hexrgb(l['color']); dist = np.linalg.norm(reg - tc, axis=2)
    tmask = dist < 60
    ring = np.asarray(Image.fromarray((tmask*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(17))) > 0
    txt = reg[tmask]; bg = reg[ring & (dist > 110)]
    if len(txt) < 20 or len(bg) < 20: rows.append((u, l['text'], t, None, l['tier'])); continue
    Lt = np.median(lum(txt)); Lbg = lum(bg)
    Lb = np.percentile(Lbg, 25) if Lt < np.median(Lbg) else np.percentile(Lbg, 75)
    cr = (max(Lt, Lb)+0.05)/(min(Lt, Lb)+0.05); need = 3.0 if l['tier'] == 'title' else 4.5
    ok = cr >= need; bad += not ok; rows.append((u, l['text'], t, round(cr, 2), l['tier'] if ok else l['tier']+' FAIL'))
# a label still fading in at its first look (no separable text) is measured again later in its window
retry = [(i, u, l, round(min(l['t'][0] + 1.8, l['t'][0] + 0.8*(l['t'][1] - l['t'][0])), 2)) for i, (u, l, t) in enumerate(jobs) if rows[i][3] is None]
if retry:
    subprocess.run(['node', os.path.join(ROOT, 'tools', 'render.mjs'), '--stills', ','.join(sorted({str(r[3]) for r in retry})), '--dir', '../contrast_stills'], check=True, capture_output=True)
    for i, u, l, t in retry:
        im = np.asarray(Image.open(os.path.join(d, f't{t:07.2f}.png')).convert('RGB'), float); H, W = im.shape[:2]; m = 40
        x0, y0, x1, y1 = [int(round(v)) for v in l['box']]; x0, y0, x1, y1 = max(0, x0-m), max(0, y0-m), min(W, x1+m), min(H, y1+m)
        reg = im[y0:y1, x0:x1]; dist = np.linalg.norm(reg - hexrgb(l['color']), axis=2); tmask = dist < 60
        if tmask.sum() < 20:   # drawn dimmer than its nominal colour (a parent fade or grade): use the rendered stroke colour
            flat = reg.reshape(-1, 3); light = lum(hexrgb(l['color'])[None])[0] > 0.18
            tc = np.median(flat[np.argsort(flat.sum(1))[-max(20, len(flat)//200):]] if light else flat[np.argsort(flat.sum(1))[:max(20, len(flat)//200)]], axis=0)
            dist = np.linalg.norm(reg - tc, axis=2); tmask = dist < 60
        ring = np.asarray(Image.fromarray((tmask*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(17))) > 0
        txt = reg[tmask]; bg = reg[ring & (dist > 110)]
        if len(txt) < 20 or len(bg) < 20: rows[i] = (u, l['text'], t, None, l['tier']); continue
        Lt = np.median(lum(txt)); Lbg = lum(bg); Lb = np.percentile(Lbg, 25) if Lt < np.median(Lbg) else np.percentile(Lbg, 75)
        cr = (max(Lt, Lb)+0.05)/(min(Lt, Lb)+0.05); need = 3.0 if l['tier'] == 'title' else 4.5
        ok = cr >= need; bad += not ok; rows[i] = (u, l['text'], t, round(cr, 2), l['tier'] if ok else l['tier']+' FAIL')
out = ['| Unit | Text | At (s) | Contrast | Tier / result |', '|---|---|---|---|---|'] + [f'| {r[0]} | {r[1]} | {r[2]} | {"n/a (could not separate)" if r[3] is None else r[3]} | {r[4]} |' for r in rows]
open(os.path.join(ROOT, 'reviews', 'contrast-table.md'), 'w').write('\n'.join(out)+'\n')
print('\n'.join(o for o in out if 'FAIL' in o or 'n/a' in o)); print(f'{len(rows)} labels, {bad} below the WCAG minimum')
