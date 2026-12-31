"""proof v4: painting weave check (review-proof-v3 item 3: period >= 4 px on screen, amplitude < 1 %).
For a flat canvas patch: luma (sRGB Rec.709), detrend by a quadratic fitted inside the patch, average the residual along rows and along
columns (render noise averages out, a weave would not), then the dominant period of each profile by FFT and its
amplitude (half peak-to-peak of the band-passed profile) as a share of the patch mean.  Usage: pweave.py img x0 y0 x1 y1 [tag]"""
import sys, json
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, gaussian_filter1d

def check(path, box):
    a = np.asarray(Image.open(path).convert('RGB')).astype(float)
    x0, y0, x1, y1 = box
    L = (0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2])
    P = L[y0:y1, x0:x1]
    # detrend by a quadratic surface fitted inside the patch (the painting's sky gradient), nothing outside it
    yy, xx = np.mgrid[0:P.shape[0], 0:P.shape[1]].astype(float)
    A = np.stack([np.ones_like(xx), xx, yy, xx * xx, yy * yy, xx * yy], -1).reshape(-1, 6)
    c, *_ = np.linalg.lstsq(A, P.reshape(-1), rcond=None)
    res = P - (A @ c).reshape(P.shape)
    out = {}
    for ax, nm in ((1, 'rows'), (0, 'cols')):
        prof = res.mean(axis=ax)
        prof = prof - prof.mean()
        F = np.abs(np.fft.rfft(prof * np.hanning(len(prof))))
        fr = np.fft.rfftfreq(len(prof))
        k = 1 + int(np.argmax(F[1:]))
        per = 1.0 / fr[k]
        # amplitude of all content with a period under 4 px (the aliasing band) and of the whole profile
        sm = gaussian_filter1d(prof, 1.0)
        out[nm] = dict(dominant_period_px=round(float(per), 1),
                       amp_pct=round(float((np.percentile(prof, 98) - np.percentile(prof, 2)) / 2 / P.mean() * 100), 3),
                       amp_under4px_pct=round(float(np.std(prof - sm) * 1.414 / P.mean() * 100), 3))
    out['pixel_noise_pct'] = round(float(res.std() / P.mean() * 100), 3)
    return out

if __name__ == '__main__':
    p = sys.argv[1]; box = tuple(int(v) for v in sys.argv[2:6])
    r = check(p, box); r['box'] = box; r['img'] = p
    print(json.dumps(r))
