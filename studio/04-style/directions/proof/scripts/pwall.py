"""v3 surface check (review-proof-v2 section 8), the reviewer's method: sRGB luma; fine = L minus its Gaussian blur
(sigma 3 px), mid = blur 3 minus blur 20, both over the local mean (blur 40), as standard deviations in per cent;
flecks = pixels per 10k whose warmth (R minus B, 8-bit) beats the patch's 15 px median by 10 or more. Patches: the
reviewer's two (KF01 right flank, KF12 left flank) and the plain plaster/stone each frame still shows.
Band (bible + review): fine 1.5-2.0 %, mid 3-4 %, zero flecks.
usage: python3 pwall.py [renders dir] [tag]"""
import sys
import json
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

P = '/home/claude/q4/wt/studio/04-style/directions/proof'
RD = sys.argv[1] if len(sys.argv) > 1 else P + '/renders'
TAG = sys.argv[2] if len(sys.argv) > 2 else ''
PATCH = {'KF01_right_flank (review patch; now the folded shutter)': ('01', (1470, 80, 1900, 900)),
         'KF01_left_stone_surround': ('01', (175, 60, 390, 760)),
         'KF01_right_stone_surround': ('01', (1315, 60, 1430, 760)),
         'KF12_left_flank (review patch; now the shutter and the words)': ('12', (20, 80, 320, 1000)),
         'KF12_pilaster_plaster (under the thread)': ('12', (575, 620, 690, 980)),
         'KF12_right_wall_plaster': ('12', (1845, 300, 1915, 880))}
out = {}
for nm, (k, b) in PATCH.items():
    a = np.asarray(Image.open(f'{RD}/P_KF{k}{TAG}.png').convert('RGB'), float)
    a = a[b[1]:b[3], b[0]:b[2]]
    Ls = (a / 255) @ [0.2126, 0.7152, 0.0722]
    lm = ndi.gaussian_filter(Ls, 40)
    fine = float(((Ls - ndi.gaussian_filter(Ls, 3)) / lm).std())
    mid = float(((ndi.gaussian_filter(Ls, 3) - ndi.gaussian_filter(Ls, 20)) / lm).std())
    warm = a[..., 0] - a[..., 2]
    fl = float(((warm - ndi.median_filter(warm, 15)) >= 10).mean() * 1e4)
    out[nm] = dict(patch=b, fine_pct=round(100 * fine, 2), mid_pct=round(100 * mid, 2), flecks_per_10k=round(fl, 1))
print(json.dumps(out, indent=1))
if not TAG:
    json.dump(out, open(f'{P}/renders/wall_check.json', 'w'), indent=1)
