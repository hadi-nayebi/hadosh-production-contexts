"""Measurement tool (local): for each frame of the reference cut, find the best-matching frame of a
system render, to derive the JSON clock (retime) map and per-beat match numbers. Reads PNG folders."""
import sys, glob, json, numpy as np, cv2
cut_dir, src_dir, out = sys.argv[1], sys.argv[2], sys.argv[3]
def load(d, size=(320, 180)):
    fs = sorted(glob.glob(d + '/*.png'))
    return np.stack([cv2.resize(cv2.imread(f), size, interpolation=cv2.INTER_AREA).astype(np.float32) for f in fs])
C = load(cut_dir); S = load(src_dir)
# remove global grade difference: per-channel linear fit on frame 0
g = []
for ch in range(3):
    A = np.vstack([S[0, :, :, ch].ravel(), np.ones(S[0, :, :, ch].size)]).T
    g.append(np.linalg.lstsq(A, C[0, :, :, ch].ravel(), rcond=None)[0])
Sg = np.stack([S[..., ch] * g[ch][0] + g[ch][1] for ch in range(3)], -1)
# emphasise changing regions: pixels that differ from frame 0 in either clip
act = (np.abs(C - C[0]).max(-1) > 14).any(0) | (np.abs(S - S[0]).max(-1) > 14).any(0)
act = cv2.dilate(act.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
M = act[None, :, :, None].astype(np.float32); nm = M.sum() * 3
best = []
for i in range(len(C)):
    lo, hi = max(0, i - 60), min(len(S), i + 60)
    d = (((Sg[lo:hi] - C[i]) ** 2) * M).sum(axis=(1, 2, 3)) / nm
    j = lo + int(np.argmin(d))
    best.append([i, j, float(10 * np.log10(255 ** 2 / max(d.min(), 1e-6))), float(10 * np.log10(255 ** 2 / max(((Sg[min(i, len(S)-1)] - C[i]) ** 2).mean(), 1e-6)))])
json.dump({'grade': [list(map(float, x)) for x in g], 'best': best}, open(out, 'w'))
print('grade', g)
for i, j, p, p0 in best[::10]: print(i, j, j - i, round(p, 2), round(p0, 2))
