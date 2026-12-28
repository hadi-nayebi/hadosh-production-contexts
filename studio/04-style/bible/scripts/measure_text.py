"""Must-read text check on a frame: em from the camera geometry (printed by the scene script), ring contrast as the
v3 reviewer measures it: WCAG ratio of the glyph core (mask eroded 2 px, median) against the ring 2-6 px outside the
glyphs (95th percentile behind light text); halo/patch check: ring median vs the 6-14 px band beyond it.
usage: python3.13 measure_text.py IMAGE x0 y0 x1 y1 [threshold]"""
import sys
import json
import numpy as np
from PIL import Image, ImageFilter
from measure_skin import lum
p = sys.argv[1]; x0, y0, x1, y1 = (int(v) for v in sys.argv[2:6]); th = float(sys.argv[6]) if len(sys.argv) > 6 else 0.62
L = lum(Image.open(p))[y0:y1, x0:x1]
m = (L > th).astype(np.uint8)*255
M = Image.fromarray(m)
core = np.asarray(M.filter(ImageFilter.MinFilter(5))) > 0
d2 = np.asarray(M.filter(ImageFilter.MaxFilter(5))) > 0
d6 = np.asarray(M.filter(ImageFilter.MaxFilter(13))) > 0
d14 = np.asarray(M.filter(ImageFilter.MaxFilter(29))) > 0
ring = d6 & ~d2
band = d14 & ~d6
lc = float(np.median(L[core])); lr = float(np.percentile(L[ring], 95)); lb = float(np.median(L[band]))
ys = np.where(m.any(axis=1))[0]
print(json.dumps(dict(core_L=round(lc, 3), ring_p95_L=round(lr, 3), ratio=round((lc+0.05)/(lr+0.05), 2),
                      ring_median=round(float(np.median(L[ring])), 3), band_median=round(lb, 3), ink_rows=[int(ys.min()+y0), int(ys.max()+y0)])))
