#!/usr/bin/env python3
"""U6-AXIS-DASH: derive the axis-dash fill from the accepted v5g dump.

Reference: 60 baked pieces 'Axis j i' (j=0..2, i=-10..9), static world centres,
camera static over their life. GEN replacement: 3 GN screen-dash lines
(origin-grid/stability/dashes/gn_screen_dash.py, FA-J32; NOT kit/ink_dash.py,
which is object-space ink for printed surfaces). Per-axis dash/gap px are the
reference screen period x duty (duty = piece length / centre step, both from
the dump matrix column norms: rod mesh is unit length/radius, so col Z norm =
dash world length, col X norm = radius). Width px likewise from radius/depth.
GEN frames: map B inserts after v5g 53/296/502 (+9/+9/+10, picture holds).
"""
import json, math, os, sys
import numpy as np
sys.path.insert(0, 'origin-grid/stability/dashes')
import dashmath as dm

PROJ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(PROJ)
d = json.load(open('unit6-build/dump/v5g.json')); keys = d['keys']
mw = np.memmap('unit6-build/dump/v5g.mw.f32', dtype='<f4').reshape(2346, 617, 12)
col = np.memmap('unit6-build/dump/v5g.col.f32', dtype='<f4').reshape(2346, 617, 4)
pres = np.memmap('unit6-build/dump/v5g.pres.u8', dtype='u1').reshape(2346, 617)
cam_i = keys.index(d['camera_key'])

def gen(f):
    return f + (9 if f > 53 else 0) + (9 if f > 296 else 0) + (10 if f > 502 else 0)

def alpha_keys(a):
    """Sparse LINEAR keys (GEN frames) reproducing dump alpha within 0.01 (RDP)."""
    pts = [(f, float(a[f - 1])) for f in range(300, 690)]
    def rdp(p, tol=0.008):
        if len(p) <= 2: return p
        (x0, y0), (x1, y1) = p[0], p[-1]
        dev = [abs(y - (y0 + (y1 - y0) * (x - x0) / (x1 - x0))) for x, y in p]
        k = int(np.argmax(dev))
        if dev[k] <= tol: return [p[0], p[-1]]
        return rdp(p[:k + 1], tol)[:-1] + rdp(p[k:], tol)
    keep = [p for p in rdp(pts) if p[1] > 0.0005 or 315 < p[0] < 675]
    out = []
    for f, v in keep:
        out.append([gen(f), round(v, 4)])
        if f == 502:  # picture hold during the +10 insert
            out.append([gen(f) + 10, round(v, 4)])
    # dedupe / strictly increasing
    res = []
    for k in out:
        if res and k[0] <= res[-1][0]: continue
        res.append(k)
    return res

items, replaces = [], []
for j in range(3):
    names = ['Axis %d %d' % (j, i) for i in range(-10, 10)]
    replaces += names
    idx = [keys.index(n) for n in names]
    f = 400
    loc = mw[f - 1, idx].reshape(20, 3, 4)[:, :, 3].astype(float)
    # static check over drawn life
    loc2 = mw[649, idx].reshape(20, 3, 4)[:, :, 3].astype(float)
    assert np.abs(loc - loc2).max() < 1e-6, (j, 'centres move')
    step_vec = np.median(np.diff(loc, axis=0), axis=0)
    step = float(np.linalg.norm(step_vec)); direction = step_vec / step
    M = mw[f - 1, idx[10]].reshape(3, 4).astype(float)
    dash_world = float(np.linalg.norm(M[:, 2])); radius = float(np.linalg.norm(M[:, 0]))
    duty = dash_world / step
    C = np.eye(4); C[:3, :] = mw[f - 1, cam_i].reshape(3, 4)
    S, z = dm.project(loc, C)
    period_px = float(np.median(np.linalg.norm(np.diff(S, axis=0), axis=1)))
    dash_px, gap_px = period_px * duty, period_px * (1 - duty)
    width_px = 2 * radius / float(np.median(z)) * (35.0 / 36.0 * 1280)
    start = loc[0] - direction * step / 2
    end = loc[-1] + direction * step / 2
    a = col[:, idx[10], 3].astype(float)
    drawn = np.where((pres[:, idx[10]] > 0) & (a > 0.001))[0] + 1
    rgb = [round(float(x), 4) for x in col[f - 1, idx[10], :3]]
    items.append({
        'id': 'axis-%d' % j, 'start': [round(float(x), 6) for x in start],
        'end': [round(float(x), 6) for x in end],
        'dash_px': round(dash_px, 3), 'gap_px': round(gap_px, 3),
        'phase_px': round(gap_px / 2, 3), 'width_px': round(max(width_px, 1.5), 3),
        'material': 'Glass • object emission', 'color': rgb + [1.0],
        'alpha_keys': alpha_keys(a),
        'drawn_runs': [[gen(int(drawn.min())), gen(int(drawn.max()))]],
        '_ref': {'pieces': 20, 'period_px_at_v5g_f400': round(period_px, 3),
                 'duty': round(duty, 4), 'width_px_measured': round(width_px, 3),
                 'centre': [round(float(x), 6) for x in loc.mean(0)],
                 'direction': [round(float(x), 6) for x in direction]}})
    print(items[-1]['id'], 'period_px', round(period_px, 2), 'dash', round(dash_px, 2),
          'gap', round(gap_px, 2), 'width', round(width_px, 3), 'runs', items[-1]['drawn_runs'],
          'alpha_keys', len(items[-1]['alpha_keys']))

fill = {
    '_status': 'U6-AXIS-DASH spec-pending fill: merge into spec/arrows.json as axis_dashes '
               'when U6-GEN-C1 merges arrows (tip_arrows shaft_d still TODO owner U5-ARROW-3D, '
               'so arrows.json cannot merge yet); builder consumer kit/arrow_layer.plan_axis_dashes',
    'axis_dashes': {'items': [{k: v for k, v in it.items() if k != '_ref'} for it in items]},
    'replaces': sorted(replaces),
    'reference': {it['id']: it['_ref'] for it in items},
    # consumer shape (compare_u6.py, U6-AXIS-DASH-2): per-piece removed entries
    # + gen_only built lines, exact object names, per-axis spans; no prose row
    'intended_difference': {'entries': [
        e for j, it in enumerate(items) for e in (
            # removed span = full GEN film [1,2323]: ref pres all frames
            # (alpha 0 outside the visible run), compare drawn ignores alpha,
            # and GEN drops the pieces entirely (U6-AXIS-DASH-2 probe)
            [{'object': 'Axis %d %d' % (j, i), 'channel': 'presence',
              'span_gen': [1, 2323], 'kind': 'removed_v6/must_not_draw_gen',
              'reason': "MF13 baked axis piece replaced by GN screen-dash line "
                        "'Axis dash | axis-%d' (dash/gap constant on screen, "
                        "width floored 1.5px); ref pres all frames with alpha 0 "
                        "outside GEN %d-%d and GEN drops the piece entirely, so "
                        "removed span is the full film"
                        % (j, it['drawn_runs'][0][0], it['drawn_runs'][0][1])}
             for i in range(-10, 10)] +
            [{'object': 'Axis dash | axis-%d' % j, 'channel': 'presence',
              'span_gen': it['drawn_runs'][0], 'kind': 'gen_only',
              'reason': 'MF13 GN screen-dash line replacing 20 baked Axis %d pieces; '
                        'dash count changes as camera nears (MF9 rig), '
                        'alpha/colour/endpoints from dump' % j}])],
        'note': 'declared in spec/intended-differences.json (U6-AXIS-DASH-2): 60 '
                'per-piece removed_v6/must_not_draw_gen + 3 gen_only Axis dash '
                'lines, shape compare_u6.py parses'},
    'blender_proof_owed': 'GN evaluation in Blender (island count vs dashmath, radius driver, '
                          'alpha keys) in the U6-GEN-C1 session after U4 C1 build (Ravi slot order); '
                          'no Blender session in U6-AXIS-DASH',
}
out = 'unit6-build/spec-pending/u6-axis-dash-fill.json'
json.dump(fill, open(out, 'w'), indent=1, ensure_ascii=False)
print('wrote', out, 'replaces', len(replaces))
