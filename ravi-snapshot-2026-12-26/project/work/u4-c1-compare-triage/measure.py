#!/usr/bin/env python3
"""U4-C1-COMPARE-TRIAGE measurements: drawn runs, settled arrow errors, grid basis.
From PROJ: render-slot/cpulock --job U4-C1-COMPARE-TRIAGE -- nice -n 15 python3 work/u4-c1-compare-triage/measure.py
"""
import collections, json, os, re
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

def load(prefix):
    h = json.load(open(prefix + '.json'))
    NF, NO = h['n_frames'], len(h['keys'])
    mw = np.fromfile(prefix + '.mw.f32', '<f4').reshape(NF, NO, 3, 4).astype(float)
    pres = np.fromfile(prefix + '.pres.u8', 'u1').reshape(NF, NO)
    sc = np.linalg.norm(mw[:, :, :, :3], axis=2).max(2)
    return h, mw, (pres == 1) & (sc > 1e-3)
rh, rmw, rdrawn = load(os.path.join(ROOT, 'unit4-build', 'dump', 'v3'))
gh, gmw, gdrawn = load(os.path.join(HERE, 'gen-c01-680', 'gen'))

def runs(h, drawn, name, hi=680):
    if name not in h['keys']:
        return 'absent'
    idx = np.nonzero(drawn[:hi, h['keys'].index(name)])[0] + h['frames'][0]
    idx = idx[idx <= hi]
    if not len(idx):
        return 'never'
    breaks = np.split(idx, np.nonzero(np.diff(idx) > 1)[0] + 1)
    return ', '.join('%d-%d' % (b[0], b[-1]) if len(b) > 1 else str(b[0]) for b in breaks)
print('-- drawn runs 1-680 v3 | GEN-new')
for name in ['Filament | speedboat', 'Filament | houseboat', 'Filament | galleon',
             'Filament | cutter', 'Leader thread | houseboat', 'Leader thread | carrack',
             'B035 | Copper line', 'Right angle', 'Right angle.001', 'Right angle#2',
             'B047 | Right angle', 'Shaft | cutter', 'Arrowhead | cutter',
             'B007 | LANGUAGE MODELS', 'B007 | LANGUAGE MODELS#2', 'Tag | SPEED',
             'Origin grid | Grid • size and history | axes', 'Major axis', 'Scale notch',
             'Porcelain pin.090', 'Speed grid | Grid', 'B037 | Parallel to size']:
    print('  %-46s v3 %-24s gen %s' % (name, runs(rh, rdrawn, name), runs(gh, gdrawn, name)))

print('\n-- basis norms + pos, GEN vs v3')
for name in ['B037 | Parallel to size', 'Principal measure', 'Drop | warm core',
             'Porcelain pin.090', 'Scale notch', 'Focus ring', 'B037 | Radial light']:
    for f in (60, 100, 200, 306, 400, 680):
        def one(h, mw):
            if name not in h['keys']:
                return 'absent'
            M = mw[f - h['frames'][0], h['keys'].index(name)]
            return 'pos%s basis%s' % (np.round(M[:, 3], 3), np.round(np.linalg.norm(M[:, :3], axis=0), 3))
        print('  %-26s f%-4d gen %-42s v3 %s' % (name, f, one(gh, gmw), one(rh, rmw)))

# settled arrow errors from full fail list at f680 and median f600-680
p = json.load(open(os.path.join(HERE, 'compare-c01-680-full.json')))
print('\n-- shaft/head errors at f680 (settled) and worst axis frame')
for kind in ('boat-shaft-geometry', 'head-geometry'):
    rows = [x for x in p['fails'] if x[2] == kind]
    for name in sorted({x[1] for x in rows}):
        at680 = [x for x in rows if x[1] == name and x[0] == 680]
        worst = max(rows, key=lambda x: float(dict(re.findall(r"'(\w+)': ([\d.eE+-]+)", x[3])).get('shaft_axis', dict(re.findall(r"'(\w+)': ([\d.eE+-]+)", x[3])).get('head_axis', 0))) if x[1] == name else 0)
        print('  %-22s %-18s f680 %s' % (kind, name, at680[0][3] if at680 else 'PASS'))
