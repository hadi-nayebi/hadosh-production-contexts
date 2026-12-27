"""U6-LIGHT-SWEEP MF6: 28 Light on * segment objects (12 drawn + 2 never-drawn per
family) -> two kit glow_runs (arrows.glow_runs, kit/arrow_layer plan_bend/build_bend):
one travelling sweep per arrow with fades, no pops. Hadi call, build recommended
(work/u6-gen-inputs/README.md MF6); flag in README, timing/path/colour kept from v5g.

Derivation (all from accepted v5g dump + retime map B, GEN basis):
- short step family travels mean tip -> step tip  => glow id 'step original'
- long direction family travels hub -> house-mean tip => glow id 'house mean'
- centre track = alpha-weighted centroid of the drawn segments that GEN frame,
  sparse-refit (kit.sparse_keys.fit_keys, tol 1e-4), never per-frame baked
- length = full-formation centre span + median segment z-scale (pulse envelope)
- color_keys rgb = measured constant family rgb; alpha = measured peak segment
  alpha that frame (formation/dissolution ramps are the fade), endpoints forced
  to 0 so the tube fades in/out instead of popping at segment alpha
- drawn_runs = measured GEN span of the family
Run from PROJ: python3 work/u6-light-sweep/derive.py [--apply]
--apply merges glow_runs into unit6-build/spec/arrows.json, updates intended
differences (MF6 + 28 entries), layout excluded reason, drops the TODO row.
"""
import json, os, sys
import numpy as np
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import sparse_keys as S, timing, arrow_layer as AL  # noqa

def load(p): return json.load(open(os.path.join(ROOT, p)))
inv = load('unit6-build/dump/dump-v5g.json'); ev = load('unit6-build/dump/v5g.json')
objs = {o['name']: o for o in inv['objects']}
names = sorted([n for n in objs if n.startswith('Light on ')],
               key=lambda n: (n.split()[2], int(n.split()[-1])))
assert len(names) == 28, len(names)
K = ev['keys']; ki = {n: i for i, n in enumerate(K)}; F = 2346
mw = np.fromfile(os.path.join(ROOT, 'unit6-build/dump/v5g.mw.f32'), np.float32).reshape(F, len(K), 3, 4).astype(float)
col = np.fromfile(os.path.join(ROOT, 'unit6-build/dump/v5g.col.f32'), np.float32).reshape(F, len(K), 4).astype(float)
pres = np.fromfile(os.path.join(ROOT, 'unit6-build/dump/v5g.pres.u8'), np.uint8).reshape(F, len(K))
mb = load('work/u6-gen-inputs/retime.json')['map_B']
EDITS = [(i['insert_after'], i['frames']) for i in mb['inserts']] + [(c['remove'][0] - 1, -c['frames']) for c in mb['cuts']]
W = timing.remap_fn(EDITS); assert W(F) == 2323
removed = set()
for c in mb['cuts']: removed.update(range(c['remove'][0], c['remove'][1] + 1))
GEN2SRC = np.zeros(2324, int)
for f in range(1, F + 1):
    if f not in removed: GEN2SRC[W(f)] = f
for g in range(1, 2324):
    if GEN2SRC[g] == 0: GEN2SRC[g] = GEN2SRC[g - 1]

def greedy_breaks(xs, ys, tol):
    def fits(a, b):
        if b - a <= 2: return True
        p = np.polyfit(xs[a:b + 1] - xs[a], ys[a:b + 1], 2)
        return np.abs(np.polyval(p, xs[a:b + 1] - xs[a]) - ys[a:b + 1]).max() <= tol
    br = [0]; i = 0; n = len(xs)
    while i < n - 1:
        j = i + 1
        while j < n - 1 and fits(i, min(n - 1, i + 2 * (j - i))): j = min(n - 1, i + 2 * (j - i))
        lo, hi = j, min(n - 1, i + 2 * (j - i))
        while lo < hi:
            m = (lo + hi + 1) // 2
            if fits(i, m): lo = m
            else: hi = m - 1
        i = max(lo, i + 1); br.append(i)
    return [float(xs[k]) for k in br]

def alpha_keys(frames, peak, rgb):
    """RDP-style keys on the peak-alpha curve (tol 0.005), endpoints forced 0."""
    keep = {0, len(frames) - 1}
    stack = [(0, len(frames) - 1)]
    while stack:
        a, b = stack.pop()
        if b - a < 2: continue
        t = (frames[a:b + 1] - frames[a]) / (frames[b] - frames[a])
        err = np.abs(peak[a:b + 1] - (peak[a] + t * (peak[b] - peak[a])))
        k = int(np.argmax(err))
        if err[k] > 0.005:
            keep.add(a + k); stack += [(a, a + k), (a + k, b)]
    out = []
    for i in sorted(keep):
        a = 0.0 if i in (0, len(frames) - 1) else float(peak[i])
        out.append([int(frames[i]), [round(float(rgb[0]), 6), round(float(rgb[1]), 6),
                                     round(float(rgb[2]), 6), round(a, 6)]])
    return out

FAM = {'short': 'step original', 'long': 'house mean'}
items, report = [], {}
for fam, gid in FAM.items():
    ns = [n for n in names if n.split()[2] == fam]
    drawn = [n for n in ns if ((pres[:, ki[n]] > 0) & (col[:, ki[n], 3] > 0.01)).any()]
    never = [n for n in ns if n not in drawn]
    per = {}
    for g in range(1, 2324):
        src = GEN2SRC[g] - 1; on = []
        for n in drawn:
            i = ki[n]
            if pres[src, i] > 0 and col[src, i, 3] > 0.01:
                on.append((n, mw[src, i, :, 3], col[src, i].copy(),
                           float(np.sqrt((mw[src, i, :, :3] ** 2).sum(axis=1))[2])))
        if on: per[g] = on
    frames = np.array(sorted(per), float)
    assert np.all(np.diff(frames) == 1), (fam, 'family span not contiguous')
    cent = np.array([np.average([o[1] for o in per[int(g)]],
                                 weights=[o[2][3] for o in per[int(g)]], axis=0) for g in frames])
    peak = np.array([max(o[2][3] for o in per[int(g)]) for g in frames])
    rgb = per[int(frames[len(frames) // 2])][0][2][:3]
    for g in frames:
        for o in per[int(g)]:
            assert np.abs(o[2][:3] - rgb).max() < 1e-6, (fam, 'rgb not constant')
    full = [g for g in frames if len(per[int(g)]) == len(drawn)]
    span = max(float(np.linalg.norm(per[int(g)][-1][1] - per[int(g)][0][1])) for g in full)
    # centre span at full formation: extremes of segment centres that frame
    span = max(max(float(np.linalg.norm(a[1] - b[1])) for a in per[int(g)] for b in per[int(g)])
               for g in full)
    seg_z = float(np.median([o[3] for g in full for o in per[int(g)]]))
    length = span + seg_z
    # clamp centre along start->tip axis so the fixed-length tube never sticks
    # out behind the start point / past the tip while forming/dissolving
    ar = load('unit6-build/spec/arrows.json'); sets = load('unit6-build/spec/sets.json')
    tip = np.array(AL.tip_at([q for q in AL.plan_tip_arrows(ar, sets['hubs'])
                              if q['id'] == gid][0], int(frames[len(frames) // 2])))
    start = np.array(sets['hubs']['Hub | local']) if fam == 'long' else np.array(
        AL.tip_at([q for q in AL.plan_tip_arrows(ar, sets['hubs']) if q['id'] == 'mean'][0],
                  int(frames[len(frames) // 2])))
    axis = tip - start; path = float(np.linalg.norm(axis)); axis = axis / path
    s_along = (cent - start) @ axis
    perp = float(np.abs((cent - start) - np.outer(s_along, axis)).max())
    clamped = np.clip(s_along, length / 2, path - length / 2)
    n_clamped = int((np.abs(clamped - s_along) > 1e-9).sum())
    cent = cent + np.outer(clamped - s_along, axis)
    center_keys, errs = {}, {}
    for c, ax in enumerate('xyz'):
        keys, _ = S.fit_keys(list(frames), list(cent[:, c]),
                             breaks=greedy_breaks(frames, cent[:, c], 5e-5), tol=5.0001e-5)
        err, _wf = S.max_error(keys, list(frames), list(cent[:, c]))
        center_keys[ax] = keys; errs[ax] = err
    # rate-limit the peak curve (max 0.15/frame, fwd+bwd) so the single tube
    # fades instead of inheriting the segments' pop-in alpha steps (0.28/frame)
    sm = peak.copy(); sm[0] = 0.0; sm[-1] = 0.0
    for i in range(1, len(sm)): sm[i] = min(sm[i], sm[i - 1] + 0.15)
    for i in range(len(sm) - 2, -1, -1): sm[i] = min(sm[i], sm[i + 1] + 0.15)
    ak = alpha_keys(frames, sm, rgb)
    item = dict(id=gid, from_hub='Hub | local', length=round(length, 9),
                material='Glass • object emission', center_keys=center_keys,
                color_keys=ak, drawn_runs=[[int(frames[0]), int(frames[-1])]])
    items.append(item)
    report[fam] = dict(glow_id=gid, objects=len(ns), drawn=len(drawn), never_drawn=never,
                       gen_span=[int(frames[0]), int(frames[-1])],
                       v5g_span=[int(GEN2SRC[int(frames[0])]), int(GEN2SRC[int(frames[-1])])],
                       peak_alpha=round(float(peak.max()), 6),
                       rgb=[round(float(x), 6) for x in rgb],
                       centre_span_full=round(span, 9), seg_z_median=round(seg_z, 9), path_len=round(path, 9), perp_dev_max=round(perp, 9), clamped_frames=n_clamped,
                       length=round(length, 9),
                       center_keys={ax: len(center_keys[ax]) for ax in 'xyz'},
                       center_max_err={ax: float(errs[ax]) for ax in 'xyz'},
                       color_keys=len(ak),
                       alpha_first=float(ak[0][1][3]), alpha_last=float(ak[-1][1][3]),
                       alpha_max_step=round(float(np.abs(np.diff(
                           [k[1][3] for k in ak])).max()), 6))
    print(fam, json.dumps(report[fam]))

if '--apply' in sys.argv:
    spec = os.path.join(ROOT, 'unit6-build/spec')
    ar = load('unit6-build/spec/arrows.json')
    assert 'glow_runs' not in ar, 'glow_runs already present; refusing to overwrite'
    ar['glow_runs'] = dict(items=items)
    ar['_status'] += ('; U6-LIGHT-SWEEP MF6: glow_runs step original GEN 1843-1871 + '
                      'house mean GEN 1873-1894 (one travelling sweep with fades per arrow, '
                      'replacing 28 Light on * segment pops; derivation work/u6-light-sweep/)')
    json.dump(ar, open(os.path.join(spec, 'arrows.json'), 'w'), indent=1)
    idf = load('unit6-build/spec/intended-differences.json')
    idf['must_fix']['MF6'] = ('applied: light sweep rebuilt as two kit glow_runs with fades '
                              '(step original GEN 1843-1871, house mean GEN 1873-1894; '
                              'U6-LIGHT-SWEEP, Hadi call build recommended, flag); mean edge '
                              'fade owner U6-ARROW-EXTRAS; Outside hull gone with MF4 leaders')
    idf['entries'] = [e for e in idf['entries'] if not e['object'].startswith('Light on ')]
    for fam, gid in FAM.items():
        r = report[fam]
        for n in [x for x in names if x.split()[2] == fam]:
            idf['entries'].append(dict(
                object=n, channel='presence+color.alpha', span_gen=r['gen_span'],
                kind='intended',
                reason='MF6 segment pop in/out replaced by one travelling glow sweep with '
                       'fades (Glow run | %s); timing/path/peak alpha from v5g segments' % gid))
    json.dump(idf, open(os.path.join(spec, 'intended-differences.json'), 'w'), indent=1)
    lay = load('unit6-build/spec/layout.json')
    lay['excluded']['reasons']['light_sweep'] = (
        'MF6 built as kit glow_runs in arrows.json (U6-LIGHT-SWEEP): step original + '
        'house mean travelling sweeps with fades; 28 segment objects not library props')
    json.dump(lay, open(os.path.join(spec, 'layout.json'), 'w'), indent=1)
    todo = open(os.path.join(spec, 'TODO-FILL.tsv')).read().splitlines()
    todo = [t for t in todo if 'light_sweep' not in t]
    open(os.path.join(spec, 'TODO-FILL.tsv'), 'w').write('\n'.join(todo) + '\n')
    print('applied: arrows.glow_runs 2 items, intended MF6 + 28 entries, TODO row dropped')
json.dump(report, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'report.json'), 'w'), indent=1)
