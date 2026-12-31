"""v4.1 (review-proof-v4 item 2): edge softness at the cloud's own lobe edges (renders/kf02_silhouettes_v41.json,
from psil41.py). At each sampled silhouette point, the luma profile along its outward screen normal (-32..+32 px,
0.5 px steps) is fitted with a linear ramp plus an error-function step; the edge width is the step's 10-90 % width
(2.563 sigma). Fits with a step under 4 luma levels (no visible edge) or the centre more than 12 px off the
silhouette are left out. Median and quartiles per kind (inner: the edge lies over another lobe; outer: over sky).
usage: pcfit41.py img [img ...]"""
import sys, json
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
from scipy.optimize import curve_fit
from scipy.special import erf

SIL = json.load(open(__file__.rsplit('/', 2)[0] + '/renders/kf02_silhouettes_v41.json'))


def model(x, a, b, c, x0, s):
    return a + b * x + c * 0.5 * (1 + erf((x - x0) / (1.4142 * s)))


def fit(L, p):
    t = np.arange(-32, 32.01, 0.5)
    xs = p['u'] + p['nx'] * t; ys = p['v'] + p['ny'] * t
    pr = map_coordinates(L, [ys, xs], order=1, mode='nearest')
    best = None
    for s0 in (1.5, 4.0, 10.0):
        try:
            pp, _ = curve_fit(model, t, pr, p0=[pr[:20].mean(), 0.0, pr[-20:].mean() - pr[:20].mean(), 0.0, s0],
                              bounds=([-1e3, -20, -400, -12, 0.3], [1e3, 20, 400, 12, 30]), maxfev=4000)
        except Exception:
            continue
        r = ((model(t, *pp) - pr) ** 2).mean()
        if best is None or r < best[1]:
            best = (pp, r)
    if best is None:
        return None
    pp = best[0]
    if abs(pp[2]) < 4.0 or abs(pp[3]) > 11.5:
        return None
    return 2.563 * pp[4]


def run(path):
    a = np.asarray(Image.open(path).convert('RGB')).astype(float)
    if a.shape[1] != 1920:
        full = np.zeros((1080, 1920, 3)); full[50:50 + a.shape[0], 300:300 + a.shape[1]] = a; a = full
    L = a @ np.array([0.2126, 0.7152, 0.0722])
    out = {}
    for kind, P in SIL.items():
        w = [fit(L, p) for p in P]
        w = np.array([x for x in w if x is not None])
        out[kind] = dict(n=int(len(w)), of=len(P), median_px=round(float(np.median(w)), 1), q25=round(float(np.percentile(w, 25)), 1),
                         q75=round(float(np.percentile(w, 75)), 1), share_8_to_15=round(float(((w >= 8) & (w <= 15)).mean()), 2),
                         share_under_4=round(float((w < 4).mean()), 2))
    return out


if __name__ == '__main__':
    r = {p.split('/')[-1] + ('' if 'v4/' not in p else ' (v4)'): run(p) for p in sys.argv[1:]}
    print(json.dumps(r, indent=1))
