"""U4-GEN-INPUTS-2: for each candidate cut P (drop P+1..P+n, n=9 default, --n N), the jump the viewer would see between kept
frames P and P+n+1 in the v3 evaluated dump: per visible object, origin displacement in pixels (camera from the
dump, lens 35 / sensor 36 horizontal fit, 1280x720) and relative scale change; colour delta; presence flips;
camera delta. Speed-grid members (SO-1, delayed to >= f143 in GEN) reported apart.
Known-bad: --plant moves 'Porcelain pin.089' (visible, non-grid) 0.05 u from frame 125 on (must show a non-grid jump > 1.06 px for every P in 115..124 and none for P <= 114 beyond baseline)."""
import json, csv, sys, numpy as np
D = sys.argv[sys.argv.index('--dir')+1] if '--dir' in sys.argv else 'unit4-build/dump/'; L = sys.argv[sys.argv.index('--label')+1] if '--label' in sys.argv else 'v3'; m = json.load(open(D + L + '.json')); S = m['shapes']; keys = m['keys']; N = S['mw.f32'][0]
mw = np.fromfile(D + L + '.mw.f32', np.float32).reshape(S['mw.f32']).astype(np.float64)
col = np.fromfile(D + L + '.col.f32', np.float32).reshape(S['col.f32'])
pr = np.fromfile(D + L + '.pres.u8', np.uint8).reshape(S['pres.u8'])
M = mw.reshape(N, -1, 3, 4); sc = np.linalg.norm(M[:, :, :, :3], axis=2)      # per-axis scale
el = {r['object']: r['element'] for r in csv.DictReader(open('work/u4-story-order-audit/table.csv'))}
grid = np.array(['speed-reference grid' in el.get(k, '') for k in keys])
if '--plant' in sys.argv: M[124:, keys.index('Porcelain pin.089'), 0, 3] += 0.05
ci = keys.index(m['camera_key']); W, H = m['res']; fpx = 35.0 / 36.0 * W
def px(f):
    R = M[f - 1, ci, :, :3] / sc[f - 1, ci][None, :]; t = M[f - 1, ci, :, 3]
    p = (M[f - 1, :, :, 3] - t) @ R           # camera-local coords (R columns = cam axes)
    z = -p[:, 2]; ok = z > 1e-3
    return np.stack([W / 2 + fpx * p[:, 0] / np.where(ok, z, 1), H / 2 - fpx * p[:, 1] / np.where(ok, z, 1)], 1), ok
lo, hi = int(sys.argv[1]), int(sys.argv[2]); n = int(sys.argv[sys.argv.index('--n') + 1]) if '--n' in sys.argv else 9
for P in range(lo, hi + 1):
    a, b = P - 1, P + n                         # 0-based kept frames P and P+10
    vis = ((sc[a].min(1) > 1e-3) | (sc[b].min(1) > 1e-3)) & ((pr[a] == 1) | (pr[b] == 1))
    pa, oka = px(P); pb, okb = px(P + n + 1)
    inf = oka & okb & (np.abs(pa - W / 2).max(1) < W) & (np.abs(pb - H / 2).max(1) < 2 * H)
    dpx = np.linalg.norm(pb - pa, axis=1); dpx[~(vis & inf)] = 0
    dsc = np.abs(sc[b] - sc[a]).max(1) / np.maximum(sc[a].max(1), 1e-6); dsc[~vis] = 0
    dc = np.abs(col[b] - col[a]).max(1); dc[~vis] = 0
    flips = int(((pr[a] != pr[b]) & vis).sum()); cam = float(np.abs(M[b, ci] - M[a, ci]).max())
    ng = ~grid
    j = int(np.argmax(np.where(ng, dpx, 0))); k = int(np.argmax(np.where(ng, dsc, 0)))
    print(f'P={P} drop {P+1}-{P+n}: cam {cam:.2g} flips {flips} | nongrid max_px {dpx[ng].max():.2f} ({keys[j]}) '
          f'max_rel_scale {dsc[ng].max():.3f} ({keys[k]}) max_col {dc[ng].max():.3g} | grid max_px {dpx[grid].max():.1f} max_rel_scale {dsc[grid].max():.2f}')
