"""G2 check: the plaster on the near walls, v1 against v2, on a plain wall patch of each face frame.
  fine   std of L minus its 2 px blur, over the mean (the tooth and the small dabs)
  mid    std of the 3 px blur minus the 12 px blur, over the mean (dabs and washes)
  flecks pixels per 10k whose warmth (R minus B, 8-bit) exceeds the patch's local (15 px) median by 10 or more
usage: python3 pwall.py"""
import json
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

P = '/home/claude/q4/wt/studio/04-style/directions/proof'
PATCH = {('v1', '01'): (1280, 80, 1900, 760), ('v2', '01'): (1470, 80, 1900, 900),
         ('v1', '12'): (20, 80, 330, 700), ('v2', '12'): (20, 80, 320, 1000)}
out = {}
for (v, k), b in PATCH.items():
    p = f'{P}/v1/P_KF{k}.png' if v == 'v1' else f'{P}/renders/P_KF{k}.png'
    a = np.asarray(Image.open(p).convert('RGB'), float)[b[1]:b[3], b[0]:b[2]]
    c = a / 255; c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    L = 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]
    m = L.mean()
    fine = float((L - ndi.gaussian_filter(L, 2)).std() / m)
    mid = float((ndi.gaussian_filter(L, 3) - ndi.gaussian_filter(L, 12)).std() / m)
    warm = a[..., 0] - a[..., 2]
    fl = float(((warm - ndi.median_filter(warm, 15)) >= 10).mean() * 1e4)
    out[f'{v}_KF{k}'] = dict(patch=b, fine_pct=round(100 * fine, 2), mid_pct=round(100 * mid, 2), flecks_per_10k=round(fl, 1))
json.dump(out, open(f'{P}/renders/wall_check.json', 'w'), indent=1)
print(json.dumps(out, indent=1))
