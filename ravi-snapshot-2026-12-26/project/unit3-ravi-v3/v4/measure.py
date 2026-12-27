"""measure.py img.png name x0 y0 x1 y1 ... : height of the tallest dark connected stroke component
(ascender letters l/h/k/d/b) and of the digit run inside each box. Prints JSON."""
import sys, json
import numpy as np
from PIL import Image
from scipy import ndimage
img = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(int)
out = {}
a = sys.argv[2:]
for i in range(0, len(a), 5):
    n = a[i]; x0, y0, x1, y1 = map(int, a[i+1:i+5])
    r = img[y0:y1, x0:x1]
    dark = r.sum(2) < 230          # ink #231A12 / navy digits on cream
    lab, k = ndimage.label(dark)
    comps = []
    for j, sl in enumerate(ndimage.find_objects(lab), 1):
        h = sl[0].stop - sl[0].start; w = sl[1].stop - sl[1].start
        if (lab[sl] == j).sum() < 8: continue
        comps.append(dict(h=h, w=w, top=sl[0].start+y0, bot=sl[0].stop+y0, x=sl[1].start+x0))
    comps.sort(key=lambda c: -c['h'])
    rows = np.where(dark.any(1))[0]
    out[n] = dict(tallest=comps[:3], ink_rows=[int(rows.min())+y0, int(rows.max())+y0] if len(rows) else None)
print(json.dumps(out))
