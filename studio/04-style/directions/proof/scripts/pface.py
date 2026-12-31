"""v4.1 (review-proof-v4 item 1): skin under screen light. For each face, fixed patches (1080p pixel boxes, chosen
from the key frame, clear of brows, eyes, nose, blush and mouth): median sRGB of the lit cheek (R > G > B, B/R 0.72-0.80),
and the skin blotch contrast: the band-pass (gaussian 1.2 px minus gaussian 7 px) of luma inside the cheek and forehead
patches, its standard deviation over the patch's mean luma (the dabs are 8-28 px on these faces; shading is removed by
the 7 px low-pass). usage: python3 pface.py img_kf01 img_kf12 [out.json]"""
import sys, json
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

PATCH = {
    'KF01': dict(cheek=(832, 712, 858, 730), forehead=(850, 625, 905, 642), cheek2=(905, 712, 935, 734)),
    'KF12': dict(cheek=(1168, 645, 1200, 670), forehead=(1195, 565, 1255, 580), cheek2=(1235, 655, 1262, 672)),
}


def lum(a):
    return a @ np.array([0.2126, 0.7152, 0.0722])


def measure(path, key):
    im = np.asarray(Image.open(path).convert('RGB')).astype(np.float64)
    L = lum(im)
    bp = gaussian_filter(L, 1.2) - gaussian_filter(L, 7.0)
    out = {}
    for nm, (x0, y0, x1, y1) in PATCH[key].items():
        c = np.median(im[y0:y1, x0:x1].reshape(-1, 3), 0)
        out[nm] = dict(rgb=[round(float(v), 1) for v in c], b_over_r=round(float(c[2] / c[0]), 3),
                       order_RgtGgtB=bool(c[0] > c[1] > c[2]),
                       blotch_pct=round(float(bp[y0:y1, x0:x1].std() / L[y0:y1, x0:x1].mean() * 100), 2))
    out['blotch_mean_pct'] = round(float(np.mean([out[n]['blotch_pct'] for n in PATCH[key]])), 2)
    return out


if __name__ == '__main__':
    r = {'KF01': measure(sys.argv[1], 'KF01'), 'KF12': measure(sys.argv[2], 'KF12')}
    print(json.dumps(r, indent=1))
    if len(sys.argv) > 3:
        json.dump(r, open(sys.argv[3], 'w'), indent=1)
