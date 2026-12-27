#!/usr/bin/env python3
"""REFV5-2 proof: no speedboat-word snap (Unit 4 C1).

Reads an evaluated dump (<dir>/<label>.json + <label>.mw.f32, mw rows = world matrix 3x4 row-major,
translation at cols 3,7,11) by memmap, and limits how fast the per-frame travel of 'Word | speedboat'
(and its card parts Rim/Glaze when present) may change over a frame window (default f13-60).

Measured per frame f (world units):
  step[f]   = |p[f] - p[f-1]|                       travel into frame f
  dstep[f]  = |step[f] - step[f-1]|                 change in step size (reviewer's metric)
  accel[f]  = |p[f+1] - 2 p[f] + p[f-1]|            vector second difference; >= dstep, also catches
                                                     a direction snap at constant speed
Gate: max accel over the window <= THRESH (0.02 u/frame^2). Since dstep <= accel (triangle inequality),
the gate also bounds dstep.

Why 0.02: a resting card launched on sparse eased keys (Blender BEZIER, AUTO_CLAMPED end handles, i.e. the
CC-1 / RD-J28 'sparse eased keys' route) follows y = D*(3u^2 - 2u^3) per segment, whose largest per-frame
second difference is about 6*D/N^2 (D = segment travel, N = segment frames). The self-test below evaluates
that curve exactly: 0.02 allows e.g. 1.1 u (the whole v5 f14-60 travel) in one 20-frame segment
(6*1.1/400 = 0.0165). The v3 snap (rest -> 0.0609 u/frame in one frame) is 3x over; the watched v5 is
~2.7x under (0.0075 at f49).

Usage:  python3 refv5_2_check.py --dump DIR --label LABEL [--from 13 --to 60] [--thresh 0.02] [--keys K ...]
Exit 0 = PASS, 1 = FAIL, 2 = input error (missing key/file).  --selftest runs synthetic allowed/known-bad shapes.
"""
import argparse, json, os, sys
import numpy as np

THRESH = 0.02
DEFAULT_KEYS = ['Word | speedboat', 'Rim | speedboat', 'Glaze | speedboat']
REQUIRED_KEY = 'Word | speedboat'


def measure(t, f0, fa, fb):
    """t: (F,3) translations for frames f0..f0+F-1. Returns per-frame arrays over fa..fb and worst values."""
    t = np.asarray(t, float)
    step = np.r_[np.nan, np.linalg.norm(np.diff(t, axis=0), axis=1)]            # step[i]: into row i
    dstep = np.r_[np.nan, np.abs(np.diff(step))]
    acc = np.r_[np.nan, np.linalg.norm(t[2:] - 2 * t[1:-1] + t[:-2], axis=1), np.nan]  # centred at row i
    rows = np.arange(fa - f0, fb - f0 + 1)
    a, d = acc[rows], dstep[rows]
    ia, idd = int(np.nanargmax(a)), int(np.nanargmax(d))
    return dict(max_accel=float(a[ia]), max_accel_frame=int(fa + ia),
                max_dstep=float(d[idd]), max_dstep_frame=int(fa + idd),
                max_step=float(np.nanmax(step[rows])),
                steps=[round(float(x), 5) for x in step[rows]],
                over=[int(fa + j) for j in range(len(rows)) if a[j] > THRESH_RUN])


def run_dump(dump, label, fa, fb, keys):
    hp = os.path.join(dump, '%s.json' % label)
    mp = os.path.join(dump, '%s.mw.f32' % label)
    if not (os.path.exists(hp) and os.path.exists(mp)):
        print('INPUT ERROR: missing %s or %s' % (hp, mp)); return 2, None
    h = json.load(open(hp))
    idx = {n: i for i, n in enumerate(h['keys'])}
    shape = tuple(h['shapes']['mw.f32'])
    f0 = int(h['frames'][0]); fl = int(h['frames'][1])
    assert shape[0] == fl - f0 + 1 and shape[2] == 12, shape
    if not (f0 <= fa - 1 and fb + 1 <= fl):
        print('INPUT ERROR: window f%d-%d needs frames %d..%d, dump has %d..%d' % (fa, fb, fa - 1, fb + 1, f0, fl)); return 2, None
    if REQUIRED_KEY not in idx:
        print('INPUT ERROR: key %r not in dump' % REQUIRED_KEY); return 2, None
    keys = [REQUIRED_KEY] + [k for k in keys if k != REQUIRED_KEY]   # the word itself is always gated
    m = np.memmap(mp, np.float32, 'r', shape=shape)
    lo, hi = fa - 1 - f0, fb + 1 - f0 + 1            # rows for frames fa-1 .. fb+1
    out = dict(label=label, dump=os.path.abspath(dump), window=[fa, fb], thresh=THRESH_RUN, keys={}, missing=[])
    ok = True
    for k in keys:
        if k not in idx:
            out['missing'].append(k); continue
        t = np.asarray(m[lo:hi, idx[k]][:, [3, 7, 11]], float)
        r = measure(t, fa - 1, fa, fb)
        r['pass'] = r['max_accel'] <= THRESH_RUN
        ok &= r['pass']
        out['keys'][k] = r
        print('%-20s %s  max|d2p| %.4f @f%d  max|dstep| %.4f @f%d  max step %.4f  frames over %s'
              % (k, 'PASS' if r['pass'] else 'FAIL', r['max_accel'], r['max_accel_frame'],
                 r['max_dstep'], r['max_dstep_frame'], r['max_step'], r['over'][:12]))
    w = out['keys'][REQUIRED_KEY]['steps']
    print('Word | speedboat steps f%d-%d: %s' % (fa, min(fb, fa + 11), w[:12]))
    if out['missing']:
        print('note: optional keys absent: %s' % out['missing'])
    out['verdict'] = 'PASS' if ok else 'FAIL'
    out['frames_judged'] = fb - fa + 1; out['keys_judged'] = len(out['keys'])
    print('frames judged %d of window %d, keys judged %d, keys absent %d' % (fb - fa + 1, fb - fa + 1, len(out['keys']), len(out['missing'])))
    print('REFV5-2 %s on %s (thresh %.3f u/frame^2, f%d-%d)' % (out['verdict'], label, THRESH_RUN, fa, fb))
    return (0 if ok else 1), out


def selftest():
    """Allowed eased launch must pass, snap shapes must fail. Exact Blender AUTO_CLAMPED 2-key bezier = smoothstep."""
    def bez(D, N, start=14, F=80):
        p = np.zeros((F, 3)); f = np.arange(F) + 1
        u = np.clip((f - start) / N, 0, 1); p[:, 0] = D * (3 * u ** 2 - 2 * u ** 3); return p
    cases = []
    cases.append(('eased 1.1 u / 20 f (v5 travel, one segment)', bez(1.1, 20), True))
    cases.append(('eased 0.5 u / 12 f', bez(0.5, 12), True))
    snap = np.zeros((80, 3)); s = np.r_[np.zeros(13), [0.0609] * 4, [0.0038] * 63]; snap[:, 0] = np.cumsum(s)
    cases.append(('v3-shaped snap 0.0609 x4', snap, False))
    lin = np.zeros((80, 3)); lin[:, 0] = np.clip(np.arange(80) - 13, 0, None) * 0.025
    cases.append(('linear launch 0.025 u/frame from rest', lin, False))
    turn = np.zeros((80, 3)); v = np.where(np.arange(80)[:, None] < 30, [0.015, 0, 0], [0, 0.015, 0])
    turn[1:] = np.cumsum(v[1:], axis=0)
    cases.append(('90-degree direction snap at constant 0.015', turn, False))
    bad = 0
    for name, p, want in cases:
        r = measure(p, 1, 13, 60); got = r['max_accel'] <= THRESH_RUN
        print('selftest %-45s max|d2p| %.4f  -> %s (want %s)%s' % (name, r['max_accel'], 'pass' if got else 'fail',
              'pass' if want else 'fail', '' if got == want else '  WRONG'))
        bad += got != want
    print('selftest %s' % ('OK' if not bad else 'BROKEN (%d wrong)' % bad))
    return 1 if bad else 0


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--dump'); ap.add_argument('--label')
    ap.add_argument('--from', dest='fa', type=int, default=13); ap.add_argument('--to', dest='fb', type=int, default=60)
    ap.add_argument('--thresh', type=float, default=THRESH)
    ap.add_argument('--keys', nargs='+', default=DEFAULT_KEYS)
    ap.add_argument('--json', help='write result JSON here')
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    THRESH_RUN = a.thresh
    if a.selftest:
        sys.exit(selftest())
    if not (a.dump and a.label):
        ap.error('--dump and --label required')
    rc, out = run_dump(a.dump, a.label, a.fa, a.fb, a.keys)
    if out is not None and a.json:
        json.dump(out, open(a.json, 'w'), indent=1)
    sys.exit(rc)
