# Half-max ascender height of descender-free boat words (baseline -> top of l/h/b/k), JOIN34 method.
# python3 asc_measure.py IMG 'word:x0,y0,x1,y1' ...
import sys, json
import numpy as np
from PIL import Image
img = np.asarray(Image.open(sys.argv[1]).convert('L')).astype(float)
out = {}
for spec in sys.argv[2:]:
    w, b = spec.split(':'); x0, y0, x1, y1 = map(int, b.split(','))
    a = img[y0:y1, x0:x1]
    bg = np.percentile(a, 80); ink = np.percentile(a, 2); thr = (bg + ink) / 2
    rows = np.where((a < thr).sum(1) >= 1)[0]
    out[w] = dict(h=int(rows[-1] - rows[0] + 1) if len(rows) else None, bg=round(bg), ink=round(ink),
                  top=int(rows[0] + y0) if len(rows) else None, bot=int(rows[-1] + y0) if len(rows) else None)
print(json.dumps(out))
