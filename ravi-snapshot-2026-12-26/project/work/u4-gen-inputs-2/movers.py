"""U4-GEN-INPUTS-2: classify every visible mover in v3 frames LO..HI (frame f vs f-1) by story-order element
(work/u4-story-order-audit/table.csv). Visible = presence 1 and min axis scale > 1e-3 in either frame.
Movers belonging to the speed-reference grid (SO-1: delayed to B037 onset ~f143 in GEN) are listed apart.
Prints per frame: total movers, non-grid movers (names), and the largest non-grid world-matrix delta."""
import json, csv, sys, numpy as np
D = 'unit4-build/dump/'; m = json.load(open(D + 'v3.json')); S = m['shapes']; keys = m['keys']
mw = np.fromfile(D + 'v3.mw.f32', np.float32).reshape(S['mw.f32'])
col = np.fromfile(D + 'v3.col.f32', np.float32).reshape(S['col.f32'])
pr = np.fromfile(D + 'v3.pres.u8', np.uint8).reshape(S['pres.u8'])
sc = np.linalg.norm(mw.reshape(S['mw.f32'][0], -1, 3, 4)[:, :, :, :3], axis=2).min(axis=2)
el = {r['object']: r['element'] for r in csv.DictReader(open('work/u4-story-order-audit/table.csv'))}
GRID = ('speed-reference grid',)
lo, hi = int(sys.argv[1]), int(sys.argv[2])
plant = int(sys.argv[sys.argv.index('--plant') + 1]) if '--plant' in sys.argv else None
if plant:   # known-bad: move a visible non-grid object (the camera's sibling 'Tag | SIZE') at the planted frame
    j = keys.index('Tag | SIZE'); mw[plant - 1:, j, 3] += 1e-3
ci = keys.index(m['camera_key'])
for f in range(lo, hi + 1):
    a, b = f - 2, f - 1
    vis = ((sc[a] > 1e-3) | (sc[b] > 1e-3)) & ((pr[a] == 1) | (pr[b] == 1))
    d = np.maximum(np.abs(mw[b] - mw[a]).max(axis=1), np.abs(col[b] - col[a]).max(axis=1)); d[~vis] = 0
    flip = np.nonzero((pr[a] != pr[b]) & ((sc[a] > 1e-3) | (sc[b] > 1e-3)))[0]
    mv = np.nonzero(d > 1e-6)[0]
    ng = [j for j in mv if not el.get(keys[j], '').startswith(GRID) and 'speed-reference grid' not in el.get(keys[j], '')]
    cam = float(np.abs(mw[b, ci] - mw[a, ci]).max())
    print(f'f{f} movers {len(mv)} grid {len(mv)-len(ng)} nongrid {len(ng)} flips {len(flip)} cam {cam:.2g} max_nongrid {max([d[j] for j in ng], default=0):.3g} '
          + '; '.join(f'{keys[j]} [{el.get(keys[j], "?")}]' for j in ng[:6]))
