#!/usr/bin/env python3
"""U4-WHOLE film checks on the built whole dump (plain Python, listed not held)."""
import json, math, os, sys
sys.path.insert(0, 'unit3-build')
import check_photo_reexpose as cpr
import numpy as np

PREFIX = sys.argv[1] if len(sys.argv) > 1 else 'unit4-build/dump-gen-whole/gen'
h, mw, pres, idx = cpr.load_dump(PREFIX)
f0, f1 = h['frames'][0], h['frames'][-1]
print('dump', PREFIX, 'frames', f0, f1, 'keys', len(h['keys']), 'blend', h.get('sha256_before'))

def drawn(name, f):
    if name not in idx or f < f0 or f > f1:
        return None
    i = idx[name]
    M = np.asarray(mw[f - f0, i], float)
    scale = max(np.linalg.norm(M[:3, k]) for k in range(3))
    return bool(pres[f - f0, i]) and scale > 1e-3

def spans(name):
    out, start = [], None
    for f in range(f0, f1 + 2):
        d = drawn(name, f) if f <= f1 else False
        if d and start is None:
            start = f
        if not d and start is not None:
            out.append([start, f - 1]); start = None
    return out

checks = []
def chk(name, ok, detail):
    checks.append((name, bool(ok), detail))
    print(('PASS' if ok else 'FAIL'), name, detail)

# story: SPEED pill first drawn 185
for n in ['B036 | Speed heading', 'Tag | SPEED']:
    s = spans(n)
    chk('story speed pill %s' % n, s and s[0][0] == 185, 'spans %s' % s[:3])
for n in ['B047 | Right angle', 'Right angle', 'Right angle.001']:
    s = spans(n)
    chk('story early right-angle never %s' % n, not s, 'spans %s' % s)
# FOURTH 1592-1621 (+ bracket episode later allowed)
s = spans('Indicator | FOURTH')
chk('FOURTH first drawn 1592', s and s[0][0] == 1592, 'spans %s' % s)
# register from 1325
for n in ['Coordinate register']:
    s = spans(n)
    chk('register from 1325', s and s[0][0] == 1325, 'spans %s' % s[:3])
# leaders: fine leaders removed
fine = [k for k in h['keys'] if 'Fine leader' in k]
drawn_fine = {k: spans(k) for k in fine}
drawn_fine = {k: v for k, v in drawn_fine.items() if v}
chk('fine leaders never drawn', not drawn_fine, 'drawn %s' % drawn_fine)
# amber 1950-1962
s = spans('Amber • CRT phosphor')
chk('amber drawn 1950-1962', s == [[1950, 1962]], 'spans %s' % s)
if 'Amber • CRT phosphor' in idx:
    i = idx['Amber • CRT phosphor']; ci = idx[h['camera_key_exact']]
    for f in (1950, 1962):
        P = np.asarray(mw[f - f0, i], float); C = np.asarray(mw[f - f0, ci], float)
        print(' amber f%d world loc %s scale %.5f cam dist %.4f' % (
            f, np.round(P[:3, 3], 4), np.linalg.norm(P[:3, 0]),
            np.linalg.norm(P[:3, 3] - C[:3, 3])))
# photo02 viewfinder corners + counter f692-701: B040 drawn then
s = spans('B040')
chk('viewfinder B040 spans include 692-701', any(a <= 692 and b >= 701 for a, b in s), 'spans %s' % s)
# print in frame: project Photo | Full frame centre+corners approx via bbox record if present
s = spans('Photo | Full frame')
chk('print drawn spans', bool(s), 'spans %s' % s)
if 'Photo | Full frame' in idx:
    i = idx['Photo | Full frame']
    print(' print f750 world loc', np.round(np.asarray(mw[750 - f0, i], float)[:3, 3], 4),
          'scale', round(float(np.linalg.norm(np.asarray(mw[750 - f0, i], float)[:3, 0])), 4))
# houseboat glow channels finite + Bounce peak f1064
chans = h.get('channels') or []
print('channels type', type(chans), len(chans) if hasattr(chans, '__len__') else '')
# ch file: load via cpr if available
try:
    ch = np.memmap(PREFIX + '.ch.f32', dtype='<f4', mode='r')
    print('ch floats', ch.size)
except Exception as e:
    print('ch unreadable', e)
# look params in spec for houseboat glow
look = json.load(open('unit4-build/spec/look.json'))
for p in look['params']:
    if 'houseboat' in p['owner'] and 'glow' in p['owner']:
        vals = [(k['co'][0], k['co'][1]) for k in p['keys']]
        finite = all(math.isfinite(v) for _, v in vals)
        peak = max(vals, key=lambda t: t[1]) if vals else None
        print(' look', p['owner'], p.get('node'), p.get('input'), p['index'], 'finite', finite, 'peak', peak)
# DOF in spec
cam = json.load(open('unit4-build/spec/camera.json'))
chk('DOF on', cam['data'].get('dof') is True and bool(cam.get('dof_settings')),
    'fstop %s focus %s' % (cam['dof_settings']['fstop_keys'], cam['dof_settings']['focus_keys']))
# houseboat label below tray arrows: world z of label vs arrow tip approx at f680
for n in ['Rim | houseboat', 'Tag | houseboat', 'houseboat']:
    if n in idx:
        M = np.asarray(mw[680 - f0, idx[n]], float)
        print(' label-ish', n, 'loc', np.round(M[:3, 3], 3), 'drawn680', drawn(n, 680))
print('SUMMARY pass %d fail %d' % (sum(1 for _, ok, _ in checks if ok),
                                  sum(1 for _, ok, _ in checks if not ok)))
