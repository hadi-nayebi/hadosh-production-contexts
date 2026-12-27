#!/usr/bin/env python3
"""REV-U6-AXIS-DASH independent probes (plain Python, no Blender)."""
import copy, json, math, os, sys
import numpy as np
PROJ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(PROJ); sys.path.insert(0, 'kit'); sys.path.insert(0, 'origin-grid/stability/dashes')
import arrow_layer as AL

fill = json.load(open('unit6-build/spec-pending/u6-axis-dash-fill.json'))
items = fill['axis_dashes']['items']
d = json.load(open('unit6-build/dump/v5g.json')); keys = d['keys']
mw = np.memmap('unit6-build/dump/v5g.mw.f32', dtype='<f4').reshape(2346, 617, 12)
col = np.memmap('unit6-build/dump/v5g.col.f32', dtype='<f4').reshape(2346, 617, 4)
pres = np.memmap('unit6-build/dump/v5g.pres.u8', dtype='u1').reshape(2346, 617)
print('camera_key', d['camera_key'])

# 1. per-piece uniformity the extract assumed (alpha/rgb/runs identical within axis?)
for j in range(3):
    idx = [keys.index('Axis %d %d' % (j, i)) for i in range(-10, 10)]
    a = col[:, idx, 3].astype(float); rgb = col[399, idx, :3].astype(float)
    runs = []
    for k in idx:
        dr = np.where((pres[:, k] > 0) & (col[:, k, 3] > 0.001))[0] + 1
        runs.append((int(dr.min()), int(dr.max())) if len(dr) else None)
    # centres static over whole life + step/duty recomputed independently
    loc = mw[399, idx].reshape(20, 3, 4)[:, :, 3].astype(float)
    loc_all = mw[:, idx].reshape(2346, 20, 3, 4)[:, :, :, 3].astype(float)
    steps = np.linalg.norm(np.diff(loc, axis=0), axis=1)
    M = mw[399, idx[10]].reshape(3, 4).astype(float)
    print('axis-%d alpha_spread_max %.5f rgb_spread %.5f runs_unique %s centre_move_max %.2e '
          'step_med %.6f step_spread %.2e duty %.4f radius %.6f' % (
          j, np.abs(a - a[:, [10]]).max(), np.abs(rgb - rgb[10]).max(), sorted(set(runs)),
          np.abs(loc_all - loc).max(), np.median(steps), steps.max() - steps.min(),
          np.linalg.norm(M[:, 2]) / np.median(steps), np.linalg.norm(M[:, 0])))

# 2. endpoints vs outer centres +/- half step; centre vs hub-ish reference
for j, it in enumerate(items):
    idx = [keys.index('Axis %d %d' % (j, i)) for i in range(-10, 10)]
    loc = mw[399, idx].reshape(20, 3, 4)[:, :, 3].astype(float)
    step_vec = np.median(np.diff(loc, axis=0), axis=0)
    print(it['id'], 'start_err %.2e end_err %.2e len_world %.6f dash+gap %.3f phase-gap/2 %.4f' % (
        np.linalg.norm(np.array(it['start']) - (loc[0] - step_vec / 2)),
        np.linalg.norm(np.array(it['end']) - (loc[-1] + step_vec / 2)),
        math.dist(it['start'], it['end']), it['dash_px'] + it['gap_px'],
        it['phase_px'] - it['gap_px'] / 2))

# 3. alpha keys: GEN frame mapping at inserts + value at drawn start/end (held ends)
for it in items:
    ak = it['alpha_keys']
    print(it['id'], 'drawn', it['drawn_runs'], 'alpha_first', ak[0], 'alpha_last', ak[-1],
          'mono', all(ak[i][0] < ak[i+1][0] for i in range(len(ak)-1)))

# 4. backward compat: no axis_dashes -> [] ; axis-only plan_arrows; tip+axis; map-less shapes
print('no axis_dashes ->', AL.plan_axis_dashes({}), AL.plan_axis_dashes({'map_arrows': {}}))
print('axis-only plan_arrows ->', AL.plan_arrows({'axis_dashes': fill['axis_dashes']}, None, None))
for spec in ('unit2-build/spec', 'unit3-build/spec', 'unit4-build/spec', 'unit5-build/spec', 'unit6-build/spec'):
    if not os.path.isdir(spec):
        print(spec, 'absent'); continue
    try:
        p = AL.plan_layer(spec)
        print(spec, 'plan', None if p is None else (len(p['arrows']), len(p.get('axis_dashes') or []),
              sorted(p.keys())))
    except Exception as e:
        print(spec, 'refused', type(e).__name__, str(e)[:160])

# 5. hostile shapes builder did not probe
def probe(mut, label):
    bad = copy.deepcopy(fill['axis_dashes']); mut(bad)
    try:
        r = AL.plan_axis_dashes({'axis_dashes': bad})
        print('ACCEPTED', label, '->', [(x['dash_px'], x['gap_px'], x['phase_px'], x['width_px']) for x in r][:1])
    except AL.LayerError as e:
        print('refused', label, ':', str(e)[:110])
probe(lambda b: b['items'][0].update(phase_px=-5), 'phase negative')
probe(lambda b: b['items'][0].update(phase_px=1e9), 'phase huge')
probe(lambda b: b['items'][0].update(dash_px=0.001, gap_px=0.001), 'dash/gap 0.001px')
probe(lambda b: b['items'][0].update(width_px=0.2), 'width below floor (build floors)')
probe(lambda b: b['items'][0].update(width_px=500), 'width 500px')
probe(lambda b: b['items'][0].update(drawn_runs=[[0, 99999]]), 'runs beyond unit')
probe(lambda b: b['items'][0].update(alpha_keys=[[500, 0.5], [500, 0.6]]), 'alpha dup frame')
probe(lambda b: b['items'][0].update(color=[0.4, 0.6, 0.6, 0.0]), 'color alpha 0')
probe(lambda b: b['items'][0].update(id=' axis-9 '), 'id edge spaces')
probe(lambda b: b.update(items='axis-0'), 'items string')
probe(lambda b: b['items'][0].update(start=[0, 0, float('inf')]), 'start inf')
print('PROBE DONE')
