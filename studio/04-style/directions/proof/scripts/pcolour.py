"""Colour step check (G7): each frame's mean CIE L*a*b* (D65) and hue spread, v2 against v3, and the pairwise
Delta E76 between the four frames of each (the colour script asks the acts to differ: act 1 lavender dusk, act 2 rose
dusk, act 3 blue hour into night). usage: python3 pcolour.py"""
import json
import numpy as np
from PIL import Image

P = '/home/claude/q4/wt/studio/04-style/directions/proof'


def lab(img):
    c = np.asarray(Image.open(img).convert('RGB').resize((480, 270), Image.LANCZOS)).astype(np.float64) / 255
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c.reshape(-1, 3) @ M.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    L = 116 * f[:, 1] - 16; a = 500 * (f[:, 0] - f[:, 1]); b = 200 * (f[:, 1] - f[:, 2])
    return np.stack([L, a, b], 1)


out = {}
for v in ('v2', 'v3'):
    for k in ('01', '02', '12', '20'):
        p = f'{P}/v2/P_KF{k}.png' if v == 'v2' else f'{P}/renders/P_KF{k}.png'
        x = lab(p)
        out[f'{v}_KF{k}'] = dict(mean_Lab=[round(float(q), 1) for q in x.mean(0)], hue_deg=round(float(np.degrees(np.arctan2(x[:, 2].mean(), x[:, 1].mean()))), 1))
for v in ('v2', 'v3'):
    m = {k: np.array(out[f'{v}_KF{k}']['mean_Lab']) for k in ('01', '02', '12', '20')}
    out[f'{v}_deltaE'] = {f'{a}-{b}': round(float(np.linalg.norm(m[a] - m[b])), 1) for a in m for b in m if a < b}
json.dump(out, open(f'{P}/renders/colour_check.json', 'w'), indent=1)
print(json.dumps(out, indent=1))
