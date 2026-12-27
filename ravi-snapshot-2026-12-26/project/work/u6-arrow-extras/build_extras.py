"""U6-ARROW-EXTRAS: pin/nucleus, mean edge MF6 fade, house-mean shrink, shaft floor MF12,
mean below floors f1, base caps declared. From accepted v5g dump (unit6-build/dump/v5g.*)
on GEN timeline (retime map B, same route as work/u6-arrows/build_u6_arrows.py).
Run from PROJ: python3 work/u6-arrow-extras/build_extras.py
"""
import json, math, os, sys
import numpy as np
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import sparse_keys as S, timing, arrow_layer as AL  # noqa
def load(p): return json.load(open(os.path.join(ROOT, p)))
ev = load('unit6-build/dump/v5g.json'); K = ev['keys']; ki = {n: i for i, n in enumerate(K)}
mw = np.fromfile(os.path.join(ROOT, 'unit6-build/dump/v5g.mw.f32'), np.float32).reshape(-1, len(K), 3, 4).astype(float)
col = np.fromfile(os.path.join(ROOT, 'unit6-build/dump/v5g.col.f32'), np.float32).reshape(-1, len(K), 4).astype(float)
pres = np.fromfile(os.path.join(ROOT, 'unit6-build/dump/v5g.pres.u8'), np.uint8).reshape(-1, len(K))
retime = load('work/u6-gen-inputs/retime.json'); mb = retime['map_B']
EDITS = [(i['insert_after'], i['frames']) for i in mb['inserts']] + [(c['remove'][0] - 1, -c['frames']) for c in mb['cuts']]
W = timing.remap_fn(EDITS); assert W(2346) == 2323
removed = set()
for c in mb['cuts']: removed.update(range(c['remove'][0], c['remove'][1] + 1))
GEN2SRC = np.zeros(2324, int)
for f in range(1, 2347):
    if f not in removed: GEN2SRC[W(f)] = f
for g in range(1, 2324):
    if GEN2SRC[g] == 0: GEN2SRC[g] = GEN2SRC[g - 1]
GV = GEN2SRC[1:2324] - 1

def refit(ys, tol=2e-4):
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
    assert np.abs(np.interp(np.arange(len(ys)), keep, ys[keep]) - ys).max() <= tol
    keys = [S.key(float(k + 1), round(float(ys[k]), 9), 'LINEAR') for k in keep]
    S.validate_keys(keys); return keys, None

def factor_keys(ys, tol):
    """RDP factor keys [[frame, value]] over GEN 1..len(ys), error <= tol proven."""
    ys = np.asarray(ys, float); keep = [0, len(ys) - 1]; stack = [(0, len(ys) - 1)]
    while stack:
        a, b = stack.pop()
        if b - a < 2: continue
        t = np.arange(a, b + 1); chord = ys[a] + (ys[b] - ys[a]) * (t - a) / (b - a)
        dev = np.abs(ys[a:b + 1] - chord); k = int(dev.argmax())
        if dev[k] > tol:
            keep.append(a + k); stack += [(a, a + k), (a + k, b)]
    keep = sorted(set(keep))
    assert np.abs(np.interp(np.arange(len(ys)), keep, ys[keep]) - ys).max() <= tol
    return [[int(k + 1), round(float(ys[k]), 6)] for k in keep]

spec_dir = os.path.join(ROOT, 'unit6-build/spec')
arrows = load('unit6-build/spec/arrows.json'); items = arrows['tip_arrows']['items']
plan = AL.plan_layer(spec_dir); tips = {p['id']: p for p in plan['arrows']}
channels, static, report = [], [], []

# ---- mean below floors at f1: raise shaft_d so head base >= 11px and shaft >= 1.6px
cam = load('unit6-build/spec/camera.json'); cpos = cam['rig']['start']
fpx = 1280 * cam['data']['lens'] / cam['data']['sensor']
mean = next(i for i in items if i['id'] == 'mean')
tip1 = [S.eval_fcurve(mean['tip_keys'][c], 1) for c in 'xyz']
depth = math.dist(cpos, tip1)
shaft_px = mean['shaft_d'] * fpx / depth; head_px = 6.8 * mean['shaft_d'] * fpx / depth
factor = max(11.0 / head_px, 1.6 / shaft_px)
report.append('mean f1 depth %.4f shaft_px %.3f head_base_px %.3f raise x%.4f' % (depth, shaft_px, head_px, factor))
if factor > 1.0:
    mean['shaft_d'] = round(mean['shaft_d'] * factor, 9)
report.append('mean shaft_d now %.9f shaft_px %.3f head_base_px %.3f' % (
    mean['shaft_d'], mean['shaft_d'] * fpx / depth, 6.8 * mean['shaft_d'] * fpx / depth))

# ---- mean edge (dark outline, MF6 fade exit ending GEN 1353)
edge_alpha_end = W(1356); assert edge_alpha_end == 1353, edge_alpha_end
mean['edge'] = dict(shaft_d=round(mean['shaft_d'] * 1.5, 9),
                    head_len=round(8.5 * mean['shaft_d'] * 1.05, 9),
                    head_base_d=round(6.8 * mean['shaft_d'] * 1.35, 9),
                    material='Glass • object emission',
                    names={'shaft': 'Mean • shaft edge', 'head': 'Mean • tip edge'},
                    drawn_runs=[[1, edge_alpha_end]])
edge_col = np.median(col[GV[:1353], ki['Mean • shaft edge']], axis=0)
for owner in ('Mean • shaft edge', 'Mean • tip edge'):
    for idx in range(3):
        static.append(dict(action=owner + ' | GEN', owner_kind='OBJECT', owner=owner, data=None,
                           path='color', index=idx, extend='CONSTANT', keys=None,
                           value=round(float(edge_col[idx]), 9),
                           source='v5g eval median U6-ARROW-EXTRAS', fix='MF6 mean edge'))
    fade = [S.key(1.0, 1.0, 'LINEAR'), S.key(float(edge_alpha_end - 12), 1.0, 'LINEAR'),
            S.key(float(edge_alpha_end), 0.0, 'LINEAR'), S.key(2323.0, 0.0, 'LINEAR')]
    S.validate_keys(fade)
    channels.append(dict(action=owner + ' | GEN', owner_kind='OBJECT', owner=owner, data=None,
                         path='color', index=3, extend='CONSTANT', keys=fade,
                         source='MF6 fade exit U6-ARROW-EXTRAS', fix='MF6 mean edge fade GEN 1353'))
report.append('mean edge shaft_d %.9f head_len %.9f head_base_d %.9f fade %d-%d colour %s' % (
    mean['edge']['shaft_d'], mean['edge']['head_len'], mean['edge']['head_base_d'],
    edge_alpha_end - 12, edge_alpha_end, np.round(edge_col, 4).tolist()))

# ---- fleet pin/nucleus + colour; shaft floor all; house-mean shrink
for e in items:
    e['screen_floor_px'] = 1.6
    if e['id'] in [p['id'] for p in plan['arrows'][:13]]:
        aid = e['id']; p = tips[aid]
        vals = {}
        for role, nm in (('pin', 'Pin | ' + aid), ('nucleus', 'Nucleus | ' + aid)):
            offs, scales = [], np.linalg.norm(mw[GV, ki[nm], :, 0], axis=1)
            alpha = col[GV, ki[nm], 3]
            for g in range(1, 1001):
                tip = np.array(AL.tip_at(p, g)); hub = np.array(AL.hub_at(p, g)[1])
                d = (tip - hub) / np.linalg.norm(tip - hub)
                offs.append(float((mw[GV[g - 1], ki[nm], :, 3] - tip) @ d))
            vals[role] = (float(np.median(offs)), float(np.median(scales[:500])), scales, alpha)
            c = col[GV, ki[nm]].copy()
            vis = (pres[GV, ki[nm]] > 0) & (c[:, 3] > 0.01)
            for idx in range(4):
                ys = c[:, idx].copy()
                if vis.any():
                    ii = np.flatnonzero(vis); ar = np.arange(len(ys))
                    near = ii[np.clip(np.searchsorted(ii, ar), 0, len(ii) - 1)]
                    prev = ii[np.clip(np.searchsorted(ii, ar) - 1, 0, len(ii) - 1)]
                    pick = np.where(np.abs(prev - ar) <= np.abs(near - ar), prev, near)
                    ys[~vis] = ys[pick[~vis]]
                keys, val = refit(ys)
                row = dict(action=nm + ' | GEN', owner_kind='OBJECT', owner=nm, data=None,
                           path='color', index=idx, extend='CONSTANT',
                           source='v5g eval (refit) U6-ARROW-EXTRAS', fix='pin/nucleus colour/fade')
                if keys is None: row.update(keys=None, value=val); static.append(row)
                else: row['keys'] = keys; channels.append(row)
        pin_off, pin_r, pin_scales, _a = vals['pin']
        nuc_off, nuc_r, _s, _a2 = vals['nucleus']
        drawn_end = e['drawn_runs'][-1][1]
        fac = pin_scales / pin_r
        fac[drawn_end:] = fac[drawn_end - 1]
        sk = factor_keys(fac, 0.02)
        if sk[-1][0] < drawn_end: sk.append([drawn_end, sk[-1][1]])
        e['pin'] = dict(offset=round(pin_off, 9), radius=round(pin_r, 9),
                        nucleus_offset=round(nuc_off, 9), nucleus_radius=round(nuc_r, 9),
                        material='Glass • object emission', scale_keys=sk)
        report.append('%s pin off %.6f r %.6f nuc off %.6f r %.6f scale_keys %d' %
                      (aid, pin_off, pin_r, nuc_off, nuc_r, len(sk)))

hm = next(i for i in items if i['id'] == 'house mean')
hz = np.linalg.norm(mw[GV, ki['House mean • head'], :, 2], axis=1)
base = float(np.median(hz[1891:2100])); fac = np.clip(hz / base, 0.01, 1.0)
fac[:2100] = 1.0; fac[2250:] = fac[2249]
sk = [k for k in factor_keys(fac, 0.01) if k[0] >= 2000]
if sk[0][1] != 1.0: sk.insert(0, [2000, 1.0])
sk = [k for k in sk if k[0] <= 2250]
if sk[-1][0] < 2250: sk.append([2250, round(float(fac[2249]), 6)])
hm['exit_shrink'] = {'keys': sk}
report.append('house mean shrink base %.6f keys %s' % (base, sk))

# ---- base caps census (declared, not built: alpha ~0 + kit head base cap ring)
caps = [n for n in K if n.startswith('Arrow base |')]
amax = {n: float(col[:, ki[n], 3].max()) for n in caps}
report.append('arrow base caps %d alpha_max overall %.4f never>0.01 %d' % (
    len(caps), max(amax.values()), sum(1 for v in amax.values() if v <= 0.01)))

arrows['_status'] += ('; U6-ARROW-EXTRAS Dec 26 2026: fleet pin/nucleus 13+13, mean edge MF6 fade '
                      'GEN 1341-1353, house-mean exit_shrink, screen_floor_px 1.6 all 28 (MF12 driver), '
                      'mean shaft_d raised to head/shaft floors at f1; arrow base caps declared intended '
                      '(v5g alpha~0, kit head cap ring)')
arrows['rules']['extras'] = ('pin/nucleus target balls beyond tip (dump offset/radius/scale factor, colour in anim); '
                             'mean edge dark outline fading out GEN 1353 (MF6); house-mean shrink exit factor keys; '
                             'shaft screen floor 1.6px driver max(1,...) MF12')
json.dump(arrows, open(os.path.join(spec_dir, 'arrows.json'), 'w'), indent=1, ensure_ascii=False)
anim = load('unit6-build/spec/anim.json')
owners = {r['owner'] for r in channels + static}
anim['channels'] = [c for c in anim['channels'] if c.get('owner') not in owners] + channels
anim['static'] = [c for c in anim.get('static', []) if c.get('owner') not in owners] + static
json.dump(anim, open(os.path.join(spec_dir, 'anim.json'), 'w'), indent=1, ensure_ascii=False)

# intended differences: base caps + mean raise (idempotent by object+reason tag)
intended = load('unit6-build/spec/intended-differences.json')
tag = 'U6-ARROW-EXTRAS'
intended['entries'] = [x for x in intended['entries'] if tag not in x.get('reason', '')]
for n in sorted(caps):
    intended['entries'].append(dict(object=n, channel='presence', span_gen=[1, 2323],
        kind='removed_v6/must_not_draw_gen',
        reason='%s arrow base cap not built: v5g alpha max %.4f (invisible), kit head mesh carries its own flat base-cap ring' % (tag, amax[n])))
intended['entries'].append(dict(object='Mean • shaft', channel='geometry', span_gen=[1, 2100], kind='intended',
    reason='%s mean shaft_d raised x%.4f so f1 shaft/head-base meet 1.6px/11px floors (was %.3fpx/%.3fpx); MF12 screen floor driver on all 28 shafts' % (tag, factor, shaft_px, head_px)))
intended['entries'].append(dict(object='Mean • shaft edge', channel='presence', span_gen=[1341, 1353], kind='intended',
    reason='%s MF6 mean edge fade exit GEN 1341-1353 instead of v5g full-alpha pop at GEN 1354' % tag))
intended['must_fix']['MF6'] = 'applied: light sweep glow_runs; mean edge fade exit GEN 1341-1353 (U6-ARROW-EXTRAS)'
intended['must_fix']['MF11'] = 'applied: 28 kit tip arrows + fleet pin/nucleus 13+13 + house-mean shrink exit (U6-ARROW-EXTRAS); arrow base caps declared (alpha~0)'
intended['must_fix']['MF12'] = 'applied: shaft screen_floor_px 1.6 driver on all 28 tip shafts (U6-ARROW-EXTRAS); props line width owner U6-PROPS-LIB-2'
json.dump(intended, open(os.path.join(spec_dir, 'intended-differences.json'), 'w'), indent=1, ensure_ascii=False)
# TODO row done
todo_path = os.path.join(spec_dir, 'TODO-FILL.tsv')
rows = [r for r in open(todo_path).read().splitlines() if 'U6-ARROW-EXTRAS' not in r]
open(todo_path, 'w').write('\n'.join(rows) + '\n')
print('\n'.join(report))
print('items', len(items), 'pin', sum(1 for i in items if 'pin' in i),
      'floor', sum(1 for i in items if i.get('screen_floor_px') == 1.6),
      'colour channels', len(channels), 'static', len(static), 'intended entries', len(intended['entries']))
