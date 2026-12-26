import sys; sys.path.insert(0, '/home/claude/q4/wt/studio/scripts/plan_checks')
import numpy as np
from common import *
# keyed north drift along the board (m from the office's south wall), C2 quintic Hermite as in C5
T = np.array([98.3, 98.9, 99.7, 102.2, 104.6, 106.9, 110.5, 111.8, 113.5])
X = np.array([1.00, 1.01, 1.05, 1.62, 2.50, 3.32, 3.72, 3.88, 4.00])
V = np.array([0.00, 0.03, 0.12, 0.25, 0.42, 0.22, 0.12, 0.12, 0.00])
A = np.gradient(V, T); A[0] = 0; A[-1] = 0
segs = [herm5(X[i], V[i], A[i], X[i+1], V[i+1], A[i+1], T[i+1]-T[i]) for i in range(len(T)-1)]
def p(t, d=0):
    if t < 98.3: return 1.0 if d == 0 else 0.0
    i = min(max(np.searchsorted(T, t, side='right')-1, 0), len(segs)-1); return float(segs[i](t-T[i], d))
tt = np.arange(98.3, 113.5, 0.001); vv = np.array([p(t, 1) for t in tt])
print(f'peak {vv.max():.3f} m/s at {tt[vv.argmax()]:.2f}; min over 98.6-113.0 {vv[(tt>98.9)&(tt<113.0)].min():.3f} m/s; never negative: {vv.min() >= -1e-9}')
def dist(t):    # distance to the board: glide 7.7 -> 5.5 over 96.0-98.6
    return ease(t, 96.3, 98.9, 7.7, 5.5)
PXM = lambda t: pxpm(dist(t), 65)
def ts_half(t): return 0.9*18/65*dist(t)
items = [('English (must-read)', 97.8, 99.6, 0.30, 1.37), ('German/French (recognition)', 97.8, 98.9, 0.45, 1.85),
         ('line 30 sentence', 99.7, 102.2, 0.45, 1.96), ('diagram (line 31)', 103.4, 106.4, 2.15, 2.90),
         ("callout sentence (line 32)", 106.9, 111.8, 3.15, 4.66)]
for name, a, b, x0, x1 in items:
    ts = np.arange(a, b+1e-9, 0.01)
    worst = max(max(abs(x0-p(t)), abs(x1-p(t)))-ts_half(t) for t in ts)
    sp = max(abs(p(t, 1))*PXM(t) for t in ts)
    print(f' {name:28s} {a}-{b}: p {p(a):.2f}->{p(b):.2f}; worst edge past title-safe {worst*100:+.1f} cm (<= 0 passes); drift <= {sp:.0f} px/s')
for t in (98.9, 99.6, 102.2, 103.4, 104.6, 106.4, 106.9, 110.5, 111.8, 113.5):
    print(f'  t={t}: p={p(t):.2f} m, v={p(t,1):.3f} m/s = {p(t,1)*PXM(t):.0f} px/s; frame {p(t)-dist(t)*18/65:.2f}-{p(t)+dist(t)*18/65:.2f} m')
# heights: title-safe band on the board
for (t, pit, d) in ((97.5, -9.4, 6.29), (98.3, -4.0, dist(98.3)), (98.6, -4.0, 5.5)):
    top = 1.75+d*np.tan(np.radians(pit+tsv(65))); bot = 1.75+d*np.tan(np.radians(pit-tsv(65)))
    ftop = 1.75+d*np.tan(np.radians(pit+halfv(65))); fbot = 1.75+d*np.tan(np.radians(pit-halfv(65)))
    print(f' t={t} pitch {pit} d {d:.2f}: title-safe {bot:.2f}-{top:.2f} m; frame {fbot:.2f}-{ftop:.2f} m')
print(' letters 12.7 cm:', 0.127*pxpm(6.29, 65), 0.127*pxpm(5.5, 65))
for s, w in (('English', 675), ('German', 843), ('French', 885), ('next-word', 954)):
    print(f'  {s}: {w/80*0.127:.2f} m wide')
# the review's layout with a uniform drift, for the record
pu = lambda t: 1.0 + 3.0*(t-99.3)/(113.5-99.3)
print(' review layout, uniform drift: line-30 sentence (1.6-3.1) in title-safe from', 99.3+(3.1-1.37-1.0)/(3.0/14.2),
      '; callout sentence (3.30-4.81) from', 99.3+(4.81-1.37-1.0)/(3.0/14.2))
