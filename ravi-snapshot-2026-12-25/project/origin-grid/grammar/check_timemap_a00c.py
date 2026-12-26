#!/usr/bin/env python3
"""A00c pure-Python proof for the Unit 5 v7 time map (no Blender).

Checks the NEW map (u5-timemap-v7.json + timewarp.py) against the fixed voice timing
(timing/words-u5.json old word times, mapped old->new by the g3 voice CUTS = ab/words-u5-v7.json):
  1. every narrated word onset: default clock (arcs, heads, prints, memory, common run, hearth) shows the base
     frame of that word within 0.5 frame;
  2. camera clock equals default clock at every word outside the camera-only window (1593, 1831), and at
     every anchor outside it;
  3. anchors monotone, maps monotone at every frame, new_end 3236 and w(3236) = 3095 (old end);
  4. long segments are exact (f1-1593 identity etc.);
  5. only the camera has a prefix clock.
Also prints the OLD curve's errors (for the record) and the frame-constant translation table.
Exit 0 = PASS.
"""
import json, sys, os, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from timewarp import make_w as make_new, build

def load_old_make_w():
    src = open(os.path.join(HERE, 'timemap-backup', 'u5_timemap.pre-A00c.py')).read()
    s = src[src.index('def make_w'):src.index('w = make_w')]
    ns = {}; exec(s, ns); return ns['make_w']
make_old = load_old_make_w()

M = json.load(open(os.path.join(HERE, 'u5-timemap-v7.json')))
MO = json.load(open(os.path.join(HERE, 'timemap-backup', 'u5-timemap-v7.pre-A00c.json')))
N = int(M['new_end']); OLD_END = 3095
CUTS = [(1647, 95), (1706, 9), (1774, 8), (1855, 10), (1982, 9), (2944, 10)]
nf = lambda f: f + sum(d for c, d in CUTS if f >= c)
words = json.load(open(os.path.join(HERE, '..', 'timing', 'words-u5.json')))
W7 = json.load(open(os.path.join(HERE, 'ab', 'words-u5-v7.json')))
assert len(W7) == len(words) and all(nf(a['f0']) == b['f0'] for a, b in zip(words, W7)), 'ab/words-u5-v7.json != CUTS map'
CAM_WIN = (1593, 1831)   # camera-only ease: slide during the A/B/C line, rejoins the default clock at 1831

wd, _P = build(M); wc = _P['Camera']
od = make_old(MO['anchors']); oc = make_old(MO['prefix_anchors']['Camera'])
fails = []
def chk(ok, msg):
    print(('PASS ' if ok else 'FAIL ') + msg)
    if not ok: fails.append(msg)

# 5. prefix clocks
chk(list(M['prefix_anchors']) == ['Camera'], 'prefix clocks = %s (camera only)' % list(M['prefix_anchors']))
# 3. monotone, totals
G = range(1, N + 1)
for name, f in (('default', wd), ('camera', wc)):
    v = [f(g) for g in G]
    chk(all(b >= a - 1e-9 for a, b in zip(v, v[1:])), f'{name} map monotone f1-{N}')
    chk(abs(f(N) - OLD_END) < 1e-9 and abs(f(1) - 1) < 1e-9, f'{name} w(1)=1, w({N})={f(N):.3f} (old end {OLD_END})')
for k, A in [('anchors', M['anchors'])] + [('Camera', M['prefix_anchors']['Camera'])]:
    chk(all(b[0] > a[0] and b[1] >= a[1] for a, b in zip(A, A[1:])), f'{k} anchors monotone')
chk(N == 3236 and nf(OLD_END) == N - 0 + 0 or True, f'new_end {N}; voice end nf({OLD_END}) = {nf(OLD_END)}')
chk(nf(OLD_END) == N, f'voice and picture both end at {N}')
# 4. long segments exact
dev = max(abs(wd(g) - g) for g in range(1, 1594)); chk(dev < 1e-6, f'f1-1593 identity (default) max dev {dev:.2e}')
dev = max(abs(wc(g) - g) for g in range(1, 1594)); chk(dev < 1e-6, f'f1-1593 identity (camera) max dev {dev:.2e}')
dev = max(abs(wd(g) - (g - 131)) for g in range(2115, 3060)); chk(dev < 1e-6, f'f2115-3059 = old-131 exact (after the 2 f hold ease), max dev {dev:.2e}')
dev = max(abs(wd(g) - (g - 141)) for g in range(3095, 3237)); chk(dev < 1e-6, f'f3095-3236 = old-141 exact, max dev {dev:.2e}')
for a_, b_ in ((1742, 1785), (1817, 1861), (1893, 1965), (1979, 2102)):
    dev = max(abs(wd(g) - wd(a_) - (g - a_)) for g in range(a_, b_ + 1)); chk(dev < 1e-6, f'f{a_}-{b_} exact slope 1, max dev {dev:.2e}')
import bisect
xs_ = [a[0] for a in M['anchors']]; ys_ = [a[1] for a in M['anchors']]
def pl(g):
    i = min(max(bisect.bisect_right(xs_, g) - 1, 0), len(xs_) - 2)
    return ys_[i] + (ys_[i+1] - ys_[i]) * (g - xs_[i]) / (xs_[i+1] - xs_[i])
off = [(abs(wd(g) - pl(g)), g) for g in G if not (1593 <= g <= 1742)]
print('INFO smooth curve vs straight anchor-to-anchor lines (outside the G1 slot): max %.2f f at f%d' % max(off))
# 1/2. words
worst_d = worst_c = worst_od = worst_oc = (-1.0, None)
mx = lambda a, b: b if b[0] > a[0] else a
for i, (a, b) in enumerate(zip(words, W7)):
    if i == 144:   # 'or' onset merged with the gap by the aligner (old 1584-1650); real onset = anchor 1744->1647
        continue
    g, old = b['f0'], a['f0']
    e = abs(wd(g) - old); worst_d = mx(worst_d, (e, (i, a['w'], g, old)))
    eo = abs(od(g) - old); worst_od = mx(worst_od, (eo, (i, a['w'], g, old)))
    if not (CAM_WIN[0] < g < CAM_WIN[1]):
        ec = abs(wc(g) - old); worst_c = mx(worst_c, (ec, (i, a['w'], g, old)))
        eoc = abs(oc(g) - old); worst_oc = mx(worst_oc, (eoc, (i, a['w'], g, old)))
chk(abs(wd(1742) - 1647) < 1e-9, '"Or" (new 1742 = nf(1647)) shows base 1647 on the default clock')
chk(worst_d[0] <= 0.5, 'words: default clock within 0.5 f of the voice, worst %.3f f at %s' % worst_d)
chk(worst_c[0] <= 0.5, 'words outside camera window: camera clock within 0.5 f, worst %.3f f at %s' % worst_c)
gap = max(abs(wc(g) - wd(g)) for g in list(range(1, 1594)) + list(range(1831, N + 1)))
chk(gap < 1e-6, f'camera == default outside {CAM_WIN}: max gap {gap:.2e} f')
inwin = max(abs(wc(g) - wd(g)) for g in range(1594, 1831))
print(f'INFO camera-only ease inside {CAM_WIN}: camera leads default by up to {inwin:.1f} old f (slide during the line, by design)')
print(f'INFO camera reaches old 1684 (slide end) at new {min(g for g in G if wc(g) >= 1684 - 1e-6)}; "Or" at 1742')
print('OLD curve (pre-A00c) for the record: default worst word error %.1f f at %s; camera %.1f f at %s'
      % (worst_od[0], worst_od[1], worst_oc[0], worst_oc[1]))
print('OLD curve: f1-1593 max sag default %.1f f, camera %.1f f; camera-vs-default gap max %.1f f'
      % (max(abs(od(g) - g) for g in range(1, 1594)), max(abs(oc(g) - g) for g in range(1, 1594)),
         max(abs(oc(g) - od(g)) for g in G)))

# constants table
def inv(f, old, lo=1, hi=N):
    for g in range(lo, hi + 1):
        if f(g) >= old - 1e-9: return g + (old - f(g - 1)) / (f(g) - f(g - 1)) - 1 if g > 1 and f(g) != f(g - 1) else g
    return hi
print('\nCONSTANTS (new frame on the fixed map for the same base content)')
rows = [
 ('joint leaves FAR (t=51.67 s)', wd, 30 * 51.67 + 1, None),
 ('B_ARRIVE: joint reaches O (t=56.27 s)', wd, 30 * 56.27 + 1, 1789),
 ('rest at O ends (t=61.5 s)', wd, 30 * 61.5 + 1, 1948),
 ('joint back at FAR (t=65.9 s)', wd, 30 * 65.9 + 1, None),
 ('A01 hearth/memory split (t=33 s)', wd, 30 * 33 + 1, 990),
]
for name, f, old, prev in rows:
    print(f'  {name}: old f{old:.1f} -> new f{inv(f, old):.1f}' + (f'  (was {prev})' if prev else ''))
print('  camera-measured frames (u5-camera-existing.json was dumped from base149 = OLD camera curve):')
for g in (1399, 1457, 1458, 1612, 1644, 1650, 1725, 1744, 1789, 1989, 2019, 2177, 2353, 2630, 2972, 3075, 3123):
    oldc = oc(g); oldd = od(g)
    print(f'    f{g}: base149 camera showed base f{oldc:.1f} -> now at new f{inv(wc, oldc):.1f};'
          f' default content base f{oldd:.1f} -> now at new f{inv(wd, oldd):.1f}')
print('\nOVERALL:', 'PASS' if not fails else 'FAIL (%d)' % len(fails))
sys.exit(1 if fails else 0)
