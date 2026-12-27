# Run: python3.13 board_contrast.py  (after make_boards.py; about 5 min; writes 02-boards/board-contrast.json)
"""ring contrast of every must-read text on the boards (the reviewer's ring method), from boxes re-measured by world_at"""
import sys, os, json
sys.path.insert(0, '/home/claude/q4/wt/studio/scripts/boards'); sys.path.insert(0, '/home/claude/q4/wt/studio/scripts/plan_checks')
import numpy as np
import bpy
from PIL import Image
from scipy.ndimage import binary_dilation
import make_boards as MB, campath, timeline as TL
from boards_lines import LINES
from gpdraw import Cam, Canvas
want = ['hero line', 'hamburger', 'strip', 'her answer', 'room ', 'Spanish', 'paper title', 'board:', 'message', 'river', 'son']
lin = lambda c: np.where(c <= 0.04045, c/12.92, ((c+0.055)/1.055)**2.4)
out = []
for b in MB.KEYS+LINES:
    t = b['t']; p, pi, ya, f = campath.cam_at(t)
    cam = Cam(p, pi, ya, f, near=b.get('near')); cv = Canvas(cam); TL.world_at(cv, cam, t)
    path = os.path.join('/home/claude/q4/wt/studio/02-boards', 'key' if b['id'].startswith('K') else 'boards', b['id']+'.jpg')
    im = np.asarray(Image.open(path).convert('RGB')).astype(np.float32)/255
    for m in cv.measures:
        if not any(m['name'].startswith(w) for w in want) or m['em'] < 63:
            continue
        x0, y0, x1, y1 = m['box']
        X0, Y0, X1, Y1 = int(max(0, x0))+192, int(max(0, y0))+180, int(min(1920, x1))+192, int(min(1080, y1))+180
        if X1-X0 < 8 or Y1-Y0 < 8: continue
        c = lin(im[Y0:Y1, X0:X1]); L = 0.2126*c[..., 0]+0.7152*c[..., 1]+0.0722*c[..., 2]
        med = np.median(L); light = (np.quantile(L, 0.97)-med) > (med-np.quantile(L, 0.03))
        core = np.median(L[L >= np.quantile(L, 0.93)]) if light else np.median(L[L <= np.quantile(L, 0.07)])
        mid = 0.5*(core+med)
        g = binary_dilation(L > mid if light else L < mid, iterations=4)
        ring = binary_dilation(g, iterations=9) & ~g
        if ring.sum() < 10: continue
        rv = np.quantile(L[ring], 0.95 if light else 0.05)
        r = (max(core, rv)+0.05)/(min(core, rv)+0.05)
        out.append((b['id'], m['name'], m['em'], round(float(r), 2)))
        print(b['id'], m['name'], m['em'], round(float(r), 2), flush=True)
json.dump(out, open('/home/claude/q4/wt/studio/02-boards/board-contrast.json', 'w'), indent=0)
