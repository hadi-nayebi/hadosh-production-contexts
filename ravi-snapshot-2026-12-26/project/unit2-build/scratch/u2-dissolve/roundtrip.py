"""U2-SPEC round-trip proof: the layered Unit 2 spec reproduces FIX1 on every frame 1-2748,
except the differences listed in spec/intended-differences.json. Pure Python, no Blender.
Writes unit2-build/proof/roundtrip.json; exit 1 on FAIL.

Checks
 A. every spec anim/look/static channel vs its FIX1 F-curve, every frame (P1 compared shifted)
 B. composition: layout + anim world matrices vs evaluated dump mw, every frame, kept objects
 C. presence runs vs evaluated pres + world scale (run-encoding proof; P1 shifted)
 D. dead colour alpha static values vs evaluated col alpha, every frame
 E. known-bads: a perturbed channel and a perturbed layout loc must FAIL A and B
Tolerances: identity channels 1e-6 (float32 floor); decimated (U2-SPARSE-BAKED) 1e-5;
composition 5e-5 u (decimation 1e-5 through parent chains; ~0.01 px), P1 subtree excluded
on frames 1-100 (retime window). Vectorized F-curve evaluator proven against
kit/sparse_keys.eval_fcurve on sampled channels/frames before use.
"""
import json, os, sys
import numpy as np

ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import sparse_keys as S  # noqa: E402
P = lambda *a: os.path.join(ROOT, *a)
F0, F1 = 1, 2748
FR = np.arange(F0, F1 + 1, dtype=np.float64)
P1 = ['B009 | Traced baseline', 'Line | Datum', 'Line | Datum.001',
      'Registration | 2', 'Registration | 4', 'Registration | 8']


def eval_keys(keys, frames=FR):
    """Vectorized Blender F-curve evaluation, CONSTANT extrapolation (all Unit 2 curves)."""
    if not keys:
        return np.zeros(len(frames))
    co = np.array([k['co'] for k in keys], float)
    hl = np.array([k['hl'] for k in keys], float)
    hr = np.array([k['hr'] for k in keys], float)
    ipo = [k['ipo'] for k in keys]
    out = np.empty(len(frames))
    idx = np.clip(np.searchsorted(co[:, 0], frames, side='right') - 1, 0, len(keys) - 1)
    out[:] = co[idx, 1]
    seg = (frames > co[0, 0]) & (frames < co[-1, 0]) & (idx < len(keys) - 1)
    if seg.any():
        i, f = idx[seg], frames[seg]
        x0, y0, x3, y3 = co[i, 0], co[i, 1], co[i + 1, 0], co[i + 1, 1]
        lin = np.array([ipo[j] == 'LINEAR' for j in i])
        con = np.array([ipo[j] == 'CONSTANT' for j in i])
        vals = y0.copy()
        if lin.any():
            vals[lin] = y0[lin] + (y3[lin] - y0[lin]) * (f[lin] - x0[lin]) / (x3[lin] - x0[lin])
        bez = ~(lin | con)
        if bez.any():
            j, fb = i[bez], f[bez]
            cx = np.stack([co[j, 0], hr[j, 0], hl[j + 1, 0], co[j + 1, 0]], 1)
            cy = np.stack([co[j, 1], hr[j, 1], hl[j + 1, 1], co[j + 1, 1]], 1)
            t = (fb - cx[:, 0]) / np.maximum(cx[:, 3] - cx[:, 0], 1e-12)
            for _ in range(12):  # Newton on cubic x(t); handles are x-monotone in this data
                mt = 1 - t
                x = mt**3 * cx[:, 0] + 3 * mt**2 * t * cx[:, 1] + 3 * mt * t**2 * cx[:, 2] + t**3 * cx[:, 3]
                dx = (3 * mt**2 * (cx[:, 1] - cx[:, 0]) + 6 * mt * t * (cx[:, 2] - cx[:, 1])
                      + 3 * t**2 * (cx[:, 3] - cx[:, 2]))
                t = np.clip(t - (x - fb) / np.where(np.abs(dx) < 1e-12, 1e-12, dx), 0, 1)
            mt = 1 - t
            vals[bez] = mt**3 * cy[:, 0] + 3 * mt**2 * t * cy[:, 1] + 3 * mt * t**2 * cy[:, 2] + t**3 * cy[:, 3]
        out[seg] = vals
    return out


def main():
    L = lambda n: json.load(open(P('unit2-build/spec', n + '.json')))
    anim, look, layout, hide = L('anim'), L('look'), L('layout'), L('u2-hide-render')
    keys = json.load(open(P('unit2-build/dump/keys-FIX1.json')))
    fix1 = {(a, fc['path'], fc['index']): fc for a, fcs in keys['actions'].items() for fc in fcs}
    fails, rows = [], []

    # evaluator proof vs kit sparse_keys (reference implementation)
    rng = np.random.default_rng(7)
    sample = [c for c in anim['channels'] if c['keys']][::37]
    worst_ev = 0.0
    for c in sample:
        mine = eval_keys(c['keys'])
        for f in rng.integers(F0, F1 + 1, 25):
            worst_ev = max(worst_ev, abs(mine[f - 1] - S.eval_fcurve(c['keys'], int(f), 'CONSTANT')))
    assert worst_ev < 1e-6, worst_ev  # float32 key-value floor, same as identity channel tol

    def check_channel(c, spec_vals):
        fc = fix1[(c['action'], c['path'], c['index'])]
        ref = eval_keys([dict(co=k['co'], hl=k['hl'], hr=k['hr'], ipo=k['ipo']) for k in fc['keys']])
        if c.get('fix') == 'PACING-P1':  # spec is FIX1 shifted -24 f
            ref = np.concatenate([ref[24:], np.full(24, ref[-1])])
        d = np.abs(spec_vals - ref)
        tol = 1e-5 if c.get('fix') == 'U2-SPARSE-BAKED' else 1e-6
        ok = d.max() <= tol
        rows.append(dict(owner=c['owner'], path=c['path'], index=c['index'], fix=c.get('fix'),
                         max_diff=float(d.max()), worst_frame=int(d.argmax()) + 1, tol=tol, ok=bool(ok)))
        if not ok:
            fails.append(rows[-1])
        return spec_vals

    chan_vals = {}
    for c in anim['channels'] + look['params']:
        chan_vals[id(c)] = check_channel(c, eval_keys(c['keys']))
    for c in anim['static']:
        check_channel(c, np.full(F1, c['value']))

    # known-bad A: perturbed channel must fail
    bad = dict(anim['channels'][0])
    d = np.abs((eval_keys(bad['keys']) + 0.01)
               - eval_keys([dict(co=k['co'], hl=k['hl'], hr=k['hr'], ipo=k['ipo'])
                            for k in fix1[(bad['action'], bad['path'], bad['index'])]['keys']]))
    assert d.max() > 1e-5, 'known-bad channel not caught'

    # ---- B composition every frame
    names = list(layout['objects'])
    nidx = {n: i for i, n in enumerate(names)}
    loc = np.tile(np.array([layout['objects'][n]['loc'] for n in names], float), (F1, 1, 1))
    rot = np.tile(np.array([layout['objects'][n]['rot_euler'] for n in names], float), (F1, 1, 1))
    sca = np.tile(np.array([layout['objects'][n]['scale'] for n in names], float), (F1, 1, 1))
    arr = dict(location=loc, rotation_euler=rot, scale=sca)
    for c in anim['channels']:
        if c['owner_kind'] == 'OBJECT' and c['path'] in arr and c['owner'] in nidx:
            arr[c['path']][:, nidx[c['owner']], c['index']] = chan_vals[id(c)]
    for c in anim['static']:
        if c['owner_kind'] == 'OBJECT' and c['path'] in arr and c['owner'] in nidx:
            arr[c['path']][:, nidx[c['owner']], c['index']] = c['value']

    def compose(loc, rot, sca):
        cx, sx = np.cos(rot[..., 0]), np.sin(rot[..., 0])
        cy, sy = np.cos(rot[..., 1]), np.sin(rot[..., 1])
        cz, sz = np.cos(rot[..., 2]), np.sin(rot[..., 2])
        R = np.zeros(rot.shape[:2] + (3, 3))
        R[..., 0, 0] = cz * cy
        R[..., 0, 1] = cz * sy * sx - sz * cx
        R[..., 0, 2] = cz * sy * cx + sz * sx
        R[..., 1, 0] = sz * cy
        R[..., 1, 1] = sz * sy * sx + cz * cx
        R[..., 1, 2] = sz * sy * cx - cz * sx
        R[..., 2, 0] = -sy
        R[..., 2, 1] = cy * sx
        R[..., 2, 2] = cy * cx
        W = np.zeros(rot.shape[:2] + (4, 4))
        W[..., :3, :3] = R * sca[:, :, None, :]
        W[..., :3, 3] = loc
        W[..., 3, 3] = 1
        order, seen = [], set()

        def visit(n):
            if n in seen:
                return
            seen.add(n)
            par = layout['objects'][n]['parent']
            if par in nidx:
                visit(par)
            order.append(n)
        for n in names:
            visit(n)
        world = {}
        for n in order:
            o = layout['objects'][n]
            basis = W[:, nidx[n]]
            mpi = np.array(o['mpi'], float)
            pm = world[o['parent']] if o['parent'] in nidx else np.eye(4)
            world[n] = pm @ mpi @ basis if o['parent'] in nidx else mpi @ basis
        return world
    world = compose(loc, rot, sca)
    ev = json.load(open(P('unit2-build/dump/fix1.json')))
    kidx = {n: i for i, n in enumerate(ev['keys'])}
    mw = np.memmap(P('unit2-build/dump/fix1.mw.f32'), dtype=np.float32, mode='r').reshape(F1, -1, 12)
    p1_sub = set(P1)
    changed = True
    while changed:
        changed = False
        for n in names:
            if layout['objects'][n]['parent'] in p1_sub and n not in p1_sub:
                p1_sub.add(n)
                changed = True
    comp_worst, comp_where = 0.0, None
    for n in names:
        ref = np.asarray(mw[:, kidx[n], :], dtype=np.float64).reshape(F1, 3, 4)
        mine = world[n][:, :3, :]
        d = np.abs(mine - ref).max(axis=(1, 2))
        if n in p1_sub:
            d[:100] = 0  # P1 retime window (intended)
        j = int(d.argmax())
        if d[j] > comp_worst:
            comp_worst, comp_where = float(d[j]), [n, j + 1]
    comp_ok = comp_worst <= 5e-5
    if not comp_ok:
        fails.append(dict(check='composition', max_diff=comp_worst, where=comp_where))
    # known-bad B: perturbed layout loc must fail composition
    loc2 = loc.copy()
    loc2[:, nidx[names[10]], 0] += 0.01
    w2 = compose(loc2, rot, sca)[names[10]]
    ref = np.asarray(mw[:, kidx[names[10]], :], dtype=np.float64).reshape(F1, 3, 4)
    assert np.abs(w2[:, :3, :] - ref).max() > 5e-5, 'known-bad layout not caught'

    # ---- C presence + D dead colour alpha
    pres = np.memmap(P('unit2-build/dump/fix1.pres.u8'), dtype=np.uint8, mode='r').reshape(F1, -1)
    col = np.memmap(P('unit2-build/dump/fix1.col.f32'), dtype=np.float32, mode='r').reshape(F1, -1, 4)
    pres_bad, alpha_worst = [], 0.0
    for n in names:
        i = kidx[n]
        p = np.asarray(pres[:, i]) == 1
        m = np.asarray(mw[:, i, :], dtype=np.float64).reshape(F1, 3, 4)
        vis = p & (np.linalg.norm(m[:, :, :3], axis=1).max(axis=1) > 1e-3)
        if n in P1:
            vis = np.concatenate([vis[24:], np.zeros(24, bool)])
        spec = np.zeros(F1, bool)
        if n in hide['always_visible']:
            spec[:] = True
        elif n in hide['objects']:
            for a, b in hide['objects'][n]['runs']:
                spec[a - 1:b] = True
        if not (spec == vis).all():
            pres_bad.append([n, int(np.count_nonzero(spec != vis))])
    if pres_bad:
        fails.append(dict(check='presence', bad=pres_bad[:10]))
    for c in anim['static']:
        if c['fix'] == 'U2-DEAD-COLOUR':
            alpha_worst = max(alpha_worst,
                              float(np.abs(np.asarray(col[:, kidx[c['owner']], 3]) - c['value']).max()))
    if alpha_worst > 1e-6:
        fails.append(dict(check='dead-colour-alpha', max_diff=alpha_worst))

    report = dict(job='U2-SPEC', frames=[F0, F1], evaluator_vs_sparse_keys=worst_ev,
                  channels_checked=len(rows), channel_fails=[r for r in rows if not r['ok']],
                  worst_channel=max(rows, key=lambda r: r['max_diff'] / r['tol']),
                  composition=dict(objects=len(names), max_diff=comp_worst, where=comp_where,
                                   tol=5e-5, p1_subtree=sorted(p1_sub), ok=bool(comp_ok)),
                  presence_bad=pres_bad, dead_colour_alpha_max_diff=alpha_worst,
                  known_bads='perturbed channel + perturbed layout loc both caught',
                  verdict='PASS' if not fails else 'FAIL', fails=fails)
    json.dump(report, open(P('unit2-build/proof/roundtrip.json'), 'w'), indent=1)
    print('ROUNDTRIP', report['verdict'], 'channels', len(rows),
          'worst ratio %.3g' % (report['worst_channel']['max_diff'] / report['worst_channel']['tol']),
          'composition %.3g at %s' % (comp_worst, comp_where),
          'presence bad', len(pres_bad), 'alpha %.3g' % alpha_worst)
    sys.exit(0 if not fails else 1)


if __name__ == '__main__':
    main()
