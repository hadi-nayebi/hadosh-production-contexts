"""working tool: mark the ring pixels at or above the ring's 95th percentile (green) for a text box. ringhot.py img x0 y0 x1 y1 out"""
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation
import zonekit as Z
im = Image.open(sys.argv[1]); box = [float(v) for v in sys.argv[2:6]]
L = Z.lum(im); X0, Y0, X1, Y1 = Z._crop(box)
r = Z.ring(L, box); ratio, rv, core, glyph, _ = r
Lb = L[Y0:Y1, X0:X1]
ringm = binary_dilation(glyph, iterations=6) & ~glyph
rgb = np.asarray(im.convert('RGB'))[Y0:Y1, X0:X1].copy()
rgb[ringm & (Lb >= rv)] = [0, 255, 0]
print(round(ratio, 2), round(rv, 4))
Image.fromarray(rgb).resize(((X1-X0)*3, (Y1-Y0)*3), 0).save(sys.argv[6])
