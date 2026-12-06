#!/usr/bin/env python3
"""Colour step across unit joins (STANDARDS I14), video-agnostic.

For each join between consecutive units in video.json (or a film given with --video), renders the last frame before
the join and the first after it (tools/render.mjs stills), and reports the mean colour of a band of the frame in
CIELAB (D65, sRGB) on each side and the step between them, ΔE*ab. Joins named with --same-light (ids "a/b", the units
either side; default: video.json qa.sameLightJoins) are checked against I14's limit (default 2.3, one just-noticeable difference) and fail above it; the
others are reported only (a cut between different places may change colour on purpose).

  python3 tools/cut_colour.py [--video video.json] [--band top|full] [--frac 0.15] [--same-light u1-sky/u2-street,...]
                              [--limit 2.3] [--out dir]
Exit 1 if a same-light join fails.
"""
import argparse, json, os, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from PIL import Image

CUT = Path(__file__).resolve().parent.parent

def srgb_to_lab(rgb):   # rgb: mean sRGB in 0..255, D65 white
    c = np.asarray(rgb, float) / 255
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    M = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750], [0.0193339, 0.1191920, 0.9503041]])
    xyz = M @ c / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > (6 / 29) ** 3, np.cbrt(xyz), xyz / (3 * (6 / 29) ** 2) + 4 / 29)
    return np.array([116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])])

def band_mean(path, band, frac):
    a = np.asarray(Image.open(path).convert('RGB'), float)
    if band == 'top': a = a[:max(1, int(a.shape[0] * frac))]
    return a.reshape(-1, 3).mean(0)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--video', default='video.json'); ap.add_argument('--band', default='top', choices=['top', 'full'])
    ap.add_argument('--frac', type=float, default=0.15); ap.add_argument('--same-light', default=''); ap.add_argument('--limit', type=float, default=2.3)
    ap.add_argument('--out', default=None); a = ap.parse_args()
    vpath = (CUT / a.video) if not os.path.isabs(a.video) else Path(a.video); v = json.loads(vpath.read_text()); fps = v['fps']
    units, t, joins = [u for u in v['units'] if u.get('src')], 0.0, []
    for i, u in enumerate(units):
        d = json.loads((vpath.parent / u['src']).read_text())['duration']; t += d
        if i + 1 < len(units): joins.append((u['id'], units[i + 1]['id'], round(t * fps)))
    out = Path(a.out or tempfile.mkdtemp(prefix='cutcolour-')); out.mkdir(parents=True, exist_ok=True)
    times = sorted({f / fps for _, _, j in joins for f in (j - 1, j)})
    cmd = ['node', str(CUT / 'tools/render.mjs'), 'stills', str(out), ','.join(f'{x:.4f}' for x in times)]
    if a.video != 'video.json': cmd += ['--video', a.video]
    subprocess.run(cmd, cwd=CUT, check=True, stdout=subprocess.DEVNULL)
    still = lambda x: out / ('t' + f'{x:.2f}'.zfill(7) + '.jpg')   # render.mjs stills names
    same = {s for s in (a.same_light.split(',') if a.same_light else v.get('qa', {}).get('sameLightJoins', [])) if s}; fail = 0
    print(f'join                          film s    before (L a b)          after (L a b)           ΔE*ab  check')
    for ua, ub, j in joins:
        pa, pb = still((j - 1) / fps), still(j / fps)
        la, lb = srgb_to_lab(band_mean(pa, a.band, a.frac)), srgb_to_lab(band_mean(pb, a.band, a.frac)); de = float(np.linalg.norm(la - lb))
        key = f'{ua}/{ub}'; chk = ('PASS' if de <= a.limit else 'FAIL') if key in same else 'report'
        fail += chk == 'FAIL'
        print(f'{key:30s}{j / fps:7.2f}   {la[0]:5.1f} {la[1]:5.1f} {la[2]:6.1f}      {lb[0]:5.1f} {lb[1]:5.1f} {lb[2]:6.1f}     {de:5.1f}  {chk}')
    missing = same - {f'{ua}/{ub}' for ua, ub, _ in joins}
    if missing: print('not a join in this film:', ', '.join(sorted(missing))); fail += 1
    print(f'stills in {out}'); print('I14 FAIL' if fail else 'I14 PASS' if same else 'report only'); sys.exit(1 if fail else 0)

if __name__ == '__main__': main()
