#!/usr/bin/env python3
"""J0027: bounding boxes of the cream label plaques (body colour ~ (243,241,218)) per frame.
usage: measure_plaques.py DIR FRAME... -> prints frame, scene s, and each plaque bbox (x0,x1,y0,y1) of components > 2500 px."""
import sys, numpy as np
from PIL import Image
from scipy import ndimage
d = sys.argv[1]
for fr in sys.argv[2:]:
    a = np.asarray(Image.open('%s/%05d.png' % (d, int(fr))).convert('RGB')).astype(int)
    m = (np.abs(a - np.array([243, 241, 218])).max(axis=2) < 9)
    m = ndimage.binary_closing(m, iterations=3)
    lab, n = ndimage.label(m)
    out = []
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        if (lab[sl] == i).sum() > 2500:
            out.append((sl[1].start, sl[1].stop, sl[0].start, sl[0].stop))
    out.sort()
    print(fr, '%.3f' % (int(fr) / 30), out)
