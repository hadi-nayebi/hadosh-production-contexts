"""Quadrillion stage 3: how lights read through the glow (plan line 23: 3:1 or more). Each light core (a local maximum
at least 1.25 x its 25 px local median, and standing out of a 7 px grey opening, so wider cloud cells are not counted) against that median, as a WCAG ratio, by band of the frame.
Usage: python3.13 lights_measure.py frame.png y0:y1 [y0:y1 ...]"""
import sys, json
import numpy as np
from PIL import Image
from scipy import ndimage as ndi


def lum(img):
    c = img[..., :3]/255.0
    c = np.where(c <= 0.04045, c/12.92, ((c+0.055)/1.055)**2.4)
    return 0.2126*c[..., 0]+0.7152*c[..., 1]+0.0722*c[..., 2]


L = lum(np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float))
med = ndi.median_filter(L, size=25)
mx = ndi.maximum_filter(L, size=5)
th = L-ndi.grey_opening(L, size=(7, 7))            # small bright features only (light sprites are 1-3 px; cloud cells are wider)
core = (L == mx) & (L > 1.25*med) & (th > 0.25*med) & (L > 0.01)
out = {}
for band in sys.argv[2:]:
    y0, y1 = map(int, band.split(':'))
    m = core.copy(); m[:y0] = False; m[y1:] = False
    r = (L[m]+0.05)/(med[m]+0.05)
    q = np.percentile(r, [25, 50, 75]) if r.size else [0, 0, 0]
    out[band] = dict(n=int(r.size), wcag_p25=round(float(q[0]), 2), wcag_median=round(float(q[1]), 2), wcag_p75=round(float(q[2]), 2),
                     lum_ratio_median=round(float(np.median(L[m]/np.maximum(med[m], 1e-4))), 2) if r.size else 0)
print(json.dumps(out))
