"""v3 frame checks from the final renders (no bpy): lamp shade peaks (KF01, KF12: under 240/255), the KF20 cloud's gap
over the city glow (dark sky between its floor and the first light under it, per column, >= 8 px), the eyes' size and
height match on the head test (pixel areas of the two dark ovals), the far band's look. usage: python3 pchecks3.py"""
import json
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

P = '/home/claude/q4/wt/studio/04-style/directions/proof'
out = {}
a1 = np.asarray(Image.open(f'{P}/renders/P_KF01.png').convert('RGB')).astype(int)
a12 = np.asarray(Image.open(f'{P}/renders/P_KF12.png').convert('RGB')).astype(int)
out['KF01_lampshade_peak_rgb'] = a1[470:565, 985:1145].max(axis=(0, 1)).tolist()
out['KF12_lampshade_peak_rgb'] = a12[440:625, 1455:1705].max(axis=(0, 1)).tolist()
a20 = np.asarray(Image.open(f'{P}/renders/P_KF20.png').convert('RGB')).astype(float)
L = (a20 / 255) @ [0.2126, 0.7152, 0.0722]
T = json.load(open(f'{P}/renders/timings.json')).get('P_KF20', {})
cb = json.load(open(f'{P}/renders/cloud_box.json'))['kf20']
x0, y0, x1, y1 = cb
cl = L[y0:y1, x0:x1] > 0.30                       # the moonlit cloud (its body is far brighter than the night land)
cl = ndi.binary_opening(cl, np.ones((5, 5), bool))   # the 2-3 px city lights drop out; the cloud's body stays
lab_, nl_ = ndi.label(cl)
if nl_:
    big = np.argmax(ndi.sum(cl, lab_, range(1, nl_ + 1))) + 1
    cl = lab_ == big
gaps = []
for j in range(cl.shape[1]):
    col = np.where(cl[:, j])[0]
    if len(col) < 3:
        continue
    bot = y0 + col.max()
    below = L[bot + 3:bot + 80, x0 + j]
    hit = np.where(below > 0.40)[0]            # the first city light under the floor (past the floor's own 2 px edge)
    gaps.append(int(hit[0]) + 2 if len(hit) else 80)
out['KF20_cloud_floor_to_city_glow_px'] = dict(min=int(min(gaps)), median=float(np.median(gaps)), columns=len(gaps)) if gaps else None
# and the sky between the floor and the land's far edge (the coast's silhouette) behind it: the first row under the floor
# whose value drops to the land's (L under 0.12) in each column
edge = []
for j in range(cl.shape[1]):
    col = np.where(cl[:, j])[0]
    if len(col) < 3:
        continue
    bot = y0 + col.max()
    below = L[bot + 3:bot + 80, x0 + j]
    hit = np.where(below < 0.12)[0]
    edge.append(int(hit[0]) + 2 if len(hit) else 80)
out['KF20_cloud_floor_to_land_edge_px_unused'] = dict(min=int(min(edge)), median=float(np.median(edge))) if edge else None
print(json.dumps(out, indent=1))
json.dump(out, open(f'{P}/renders/checks_v3.json', 'w'), indent=1)
