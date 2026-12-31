"""v4.1 (item 1): skin blotch contrast isolated against a clean reference render of the same face (dab 0, skin AO 0,
the shadow share smoothed 30 passes at 48 rays): luma ratio image/reference, band-passed (gaussian 1 px minus 8 px),
standard deviation in % over the face's skin (the reference's skin pixels: inside the face box, gradient of the
reference's luma under a threshold, so features and outlines are left out). usage: pface_ref.py img ref box_x0 box_y0 box_x1 box_y1"""
import sys, json
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, sobel, binary_erosion


def lum(p):
    a = np.asarray(Image.open(p).convert('RGB')).astype(np.float64)
    return a @ np.array([0.2126, 0.7152, 0.0722]), a


def blotch(img, ref, box):
    Li, _ = lum(img); Lr, ar = lum(ref)
    h_, w_ = min(Li.shape[0], Lr.shape[0]), min(Li.shape[1], Lr.shape[1])
    Li, Lr, ar = Li[:h_, :w_], Lr[:h_, :w_], ar[:h_, :w_]
    x0, y0, x1, y1 = box
    g = np.hypot(sobel(gaussian_filter(Lr, 1.0), 0), sobel(gaussian_filter(Lr, 1.0), 1))
    skin = (ar[..., 0] > ar[..., 1] * 1.05) & (ar[..., 1] > ar[..., 2] * 0.95) & (g < 12.0) & (Lr > 40)
    m = np.zeros_like(skin); m[y0:y1, x0:x1] = True
    skin = binary_erosion(skin & m, iterations=3)
    r = Li / np.maximum(Lr, 1.0)
    bp = gaussian_filter(r, 1.0) - gaussian_filter(r, 8.0)
    return dict(blotch_pct=round(float(bp[skin].std() * 100), 3), n_px=int(skin.sum()))


if __name__ == '__main__':
    print(json.dumps(blotch(sys.argv[1], sys.argv[2], [int(v) for v in sys.argv[3:7]])))
