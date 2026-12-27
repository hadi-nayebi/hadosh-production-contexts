"""U6-ARROWS: spec/arrows.json (28 tip arrows + axis_dashes verbatim) + arrow colour
channels into spec/anim.json, from spec-pending full tracks + accepted v5g dump.

shaft_d: kit standard head_len = 8.5*shaft_d (kit/arrows.head_dims) set equal to the
v5g evaluated head length (median head z-column norm over alpha>0.5 frames; the v5g
head is already the x2 upgrade with the stable overlap factor k baked per arrow, so
the kit head keeps that size and overlap shrink stays constant per arrow, never
per-frame). The v5g rod itself is sub-pixel (Rs ~5e-5, ~0.6px at subject distance);
the standard proportion thickens the shaft to ~2-4px at subject distance (MF11/MF12).
Colour: Object.color from dump on GEN timeline (retime map B), sparse refit tol 2e-4
(extractor pattern), MF3 alpha shift/compress for house arrows (nothing house drawn
before GEN 1892). Owners are the kit names Shaft | <id> / Head | <id>.
Run from PROJ: python3 work/u6-arrows/build_u6_arrows.py
"""
import json, os, sys
import numpy as np
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import sparse_keys as S, timing  # noqa
def load(p): return json.load(open(os.path.join(ROOT, p)))
pend = load('unit6-build/spec-pending/spec-full-2323-pending/u6-arrows-pending.json')
items_in = pend['tip_arrows']['items'] + pend['later_arrows']['items']
assert len(items_in) == 28, len(items_in)
ev = load('unit6-build/dump/v5g.json'); K = ev['keys']; ki = {n: i for i, n in enumerate(K)}
F1 = ev['frames'][1] if isinstance(ev.get('frames'), list) else 2346
mw = np.fromfile(os.path.join(ROOT, 'unit6-build/dump/v5g.mw.f32'), np.float32).reshape(-1, len(K), 3, 4).astype(float)
col = np.fromfile(os.path.join(ROOT, 'unit6-build/dump/v5g.col.f32'), np.float32).reshape(-1, len(K), 4).astype(float)
pres = np.fromfile(os.path.join(ROOT, 'unit6-build/dump/v5g.pres.u8'), np.uint8).reshape(-1, len(K))
F1 = mw.shape[0]
retime = load('work/u6-gen-inputs/retime.json'); mb = retime['map_B']
EDITS = [(i['insert_after'], i['frames']) for i in mb['inserts']] + [(c['remove'][0] - 1, -c['frames']) for c in mb['cuts']]
W = timing.remap_fn(EDITS); G1 = W(F1); assert G1 == 2323, G1
removed = set()
for c in mb['cuts']: removed.update(range(c['remove'][0], c['remove'][1] + 1))
GEN2SRC = np.zeros(G1 + 1, int)
for f in range(1, F1 + 1):
    if f not in removed: GEN2SRC[W(f)] = f
for g in range(1, G1 + 1):
    if GEN2SRC[g] == 0: GEN2SRC[g] = GEN2SRC[g - 1]
GV = GEN2SRC[1:G1 + 1] - 1
HOUSE = W(1927); assert HOUSE == 1892, HOUSE

def mf3_alpha(a):
    a = a.copy(); drawn = np.flatnonzero(a > 0.01)
    if len(drawn) == 0: return a
    g0 = int(drawn[0]) + 1
    if g0 >= HOUSE: return a
    if a[:HOUSE - 1].max() >= 0.99:
        d = HOUSE - g0; shifted = np.zeros_like(a); shifted[d:] = a[:-d]
        return np.minimum(shifted, a)
    xs = np.linspace(g0, G1, G1 - HOUSE + 1)
    out = np.zeros_like(a); out[HOUSE - 1:] = np.interp(xs, np.arange(1, G1 + 1), a)
    return out

def _fits(xs, ys, tol):
    for deg in range(3):
        if len(xs) <= deg: return True
        p = np.polyfit(xs - xs[0], ys, deg)
        if np.abs(np.polyval(p, xs - xs[0]) - ys).max() <= tol: return True
    return False
def greedy_breaks(xs, ys, tol):
    n = len(xs); br = [0]; i = 0
    while i < n - 1:
        step = 1; j = i + 1
        while j < n - 1 and _fits(xs[i:min(n, i + 2 * step) + 1], ys[i:min(n, i + 2 * step) + 1], tol):
            j = min(n - 1, i + 2 * step); step *= 2
        lo, hi = j, min(n - 1, i + 2 * step)
        while lo < hi:
            m = (lo + hi + 1) // 2
            if _fits(xs[i:m + 1], ys[i:m + 1], tol): lo = m
            else: hi = m - 1
        i = max(lo, i + 1); br.append(i)
    return [float(xs[k]) for k in br]
def refit(ys, tol=2e-4):
    # RDP piecewise-linear keys (colour curves; extractor greedy polyfit refit is
    # O(n^2) per channel over 2323f). Error proven by linear interp over every frame.
    ys = np.asarray(ys, float)
    if np.abs(ys - ys[0]).max() <= tol: return None, round(float(ys[0]), 9)
    keep = [0, len(ys) - 1]; stack = [(0, len(ys) - 1)]
    while stack:
        a, b = stack.pop()
        if b - a < 2: continue
        t = np.arange(a, b + 1); chord = ys[a] + (ys[b] - ys[a]) * (t - a) / (b - a)
        dev = np.abs(ys[a:b + 1] - chord); k = int(dev.argmax())
        if dev[k] > tol:
            keep.append(a + k); stack += [(a, a + k), (a + k, b)]
    keep = sorted(set(keep))
    err = np.abs(np.interp(np.arange(len(ys)), keep, ys[keep]) - ys).max()
    assert err <= tol, err
    keys = [S.key(float(k + 1), round(float(ys[k]), 9), 'LINEAR') for k in keep]
    S.validate_keys(keys); return keys, None
def hold_hidden(v, vis):
    v = v.copy(); idx = np.flatnonzero(vis)
    if len(idx) == 0: return v
    ar = np.arange(len(v))
    near = idx[np.clip(np.searchsorted(idx, ar), 0, len(idx) - 1)]
    prev = idx[np.clip(np.searchsorted(idx, ar) - 1, 0, len(idx) - 1)]
    pick = np.where(np.abs(prev - ar) <= np.abs(near - ar), prev, near); v[~vis] = v[pick[~vis]]; return v

out_items, channels, static, report = [], [], [], []
for e in items_in:
    hn = e['head_object_v5g']; sn = e.get('shaft_object_v5g', 'Shaft | ' + e['id'])
    a_head = col[:, ki[hn], 3]; drawn = a_head > 0.5
    assert drawn.any(), hn
    head_len = float(np.median(np.linalg.norm(mw[drawn, ki[hn], :, 2], axis=1)))
    shaft_d = round(head_len / 8.5, 9)
    out_items.append(dict(id=e['id'], shaft_d=shaft_d,
                          material=dict(shaft='Glass • object emission', head='Glass • object emission'),
                          hub_spans=[[1, G1, 'Hub | local']], drawn_runs=e['drawn_runs'],
                          tip_keys={c: (v if isinstance(v, list) else
                                        [S.key(1.0, round(float(v), 9), 'CONSTANT')])
                                    for c, v in e['tip_keys'].items()}))
    report.append((e['id'], head_len, shaft_d, e['drawn_runs']))
    for src, owner in ((sn, 'Shaft | ' + e['id']), (hn, 'Head | ' + e['id'])):
        c = col[GV, ki[src]].copy()
        if e['id'].startswith('house '):
            c[:, 3] = mf3_alpha(c[:, 3]); c[:HOUSE - 1, 3] = 0.0
        vis = (pres[GV, ki[src]] > 0) & (c[:, 3] > 0.01)
        if e['id'].startswith('house'):
            vis[:HOUSE - 1] = False
        for idx in range(4):
            ys = hold_hidden(c[:, idx], vis)
            if idx == 3 and e['id'].startswith('house '): ys[:HOUSE - 1] = 0.0
            keys, val = refit(ys)
            row = dict(action=owner + ' | GEN', owner_kind='OBJECT', owner=owner, data=None,
                       path='color', index=idx, extend='CONSTANT',
                       source='v5g eval (refit) U6-ARROWS', fix='MF11 tip arrow colour/fade')
            if keys is None: row.update(keys=None, value=val); static.append(row)
            else: row['keys'] = keys; channels.append(row)

axis = load('unit6-build/spec-pending/u6-axis-dash-fill.json')['axis_dashes']
arrows = dict(_status='U6-ARROWS Dec 26 2026: 28 tip arrows from spec-pending/spec-full-2323-pending tracks; '
                      'shaft_d = v5g evaluated head length/8.5 (kit standard head = v5g x2 head, stable overlap k baked); '
                      'axis_dashes verbatim from spec-pending/u6-axis-dash-fill.json (U6-AXIS-DASH fill, merged here so '
                      'arrows.json is complete; GEN owns facing pending, not merged)',
              layer='arrows', kit='kit/arrow_layer.py tip_arrows (U5-ARROW-3D) + axis_dashes (U6-AXIS-DASH)',
              rules=dict(head='kit standard head off shaft_d, capped at 35% of shortest drawn length',
                         sizing='world only; shaft thickened from sub-pixel v5g rod to standard proportion (MF12 at subject distance)',
                         tail='on Hub | local by construction, hub_spans [[1,2323,Hub | local]]',
                         exits='per asset as v5g: fleet/mean/step alpha fade in anim colour, house alpha held to end, '
                               'house-mean shrink exit not in kit tip rig (named gap), drawn_runs hide_render absence'),
              tip_arrows=dict(items=out_items), axis_dashes=axis)
spec = os.path.join(ROOT, 'unit6-build/spec')
json.dump(arrows, open(os.path.join(spec, 'arrows.json'), 'w'), indent=1, ensure_ascii=False)
anim = load('unit6-build/spec/anim.json')
owners = {r['owner'] for r in channels + static}
anim['channels'] = [c for c in anim['channels'] if c.get('owner') not in owners] + channels
anim['static'] = [c for c in anim.get('static', []) if c.get('owner') not in owners] + static
json.dump(anim, open(os.path.join(spec, 'anim.json'), 'w'), indent=1, ensure_ascii=False)
for r in report: print(r[0], 'head_len %.6f shaft_d %.9f runs %s' % (r[1], r[2], r[3]))
print('items', len(out_items), 'colour channels', len(channels), 'static', len(static), 'axis_dashes', len(axis['items']))
