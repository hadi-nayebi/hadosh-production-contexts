"""B12 (Unit 6): the house vector's travel/growth (build.py copy_and_homes, travel t 54.82-60.94; homes
from 57.7) used a dolly-compensated scale (progress = reach*ratio, scale = ratio*lerp(WIDE/NEAR, factor, reach),
ratio = dolly(reach)/WIDE). New: one homothety about a fixed world point, s = factor**reach (constant growth
rate in world time, no camera term); same start (s=1) and end (s=factor) frames. Applied to the baked keys
of every part riding the vector: House mean shaft/head, House 00-11 shafts/heads, Travel pin, Home pins,
House mean point (+cores), Travellers. Widths/head lengths unchanged (arrow sizing is A05/B6's call).
Run FIRST (before B8/B7 and before J65 fix_home_pins, which reads pin locations)."""
import re, time, numpy as np
import b_u6_bpy as g, b_u6_core as K
def parts_of(prefix):
    return [o.name for o in g.bpy.data.objects if o.name.startswith(prefix + ' • ') and not o.name.startswith('House mean point')]
def axis(q): return K.qrot(q, np.broadcast_to([0., 0, 1], q.shape[:-1] + (3,)))
def apply(sc):
    t0 = time.time(); fr = g.frames(); n = len(fr)
    so, sh = g.track('House mean • shaft', fr)
    heads = [p for p in parts_of('House mean') if p != 'House mean • shaft']; assert heads, 'no House mean head parts'
    tr = {p: g.track(p, fr) for p in heads}
    # end = farthest part endpoint along the vector (tip=0 -> head cap == end)
    cand = []
    for p, (o, t) in tr.items():
        z0, z1 = g.zrange(o); cand.append(t['location'] + axis(t['rotation_quaternion']) * (t['scale'][:, 2:3] * z1))
    zs0, zs1 = g.zrange(so); assert abs(zs0) <= 1e-6 * max(1, zs1), ('shaft mesh origin not at its start', zs0)
    d = axis(sh['rotation_quaternion']); start = sh['location']
    cand = np.stack(cand); along = np.einsum('kij,ij->ki', cand - start, d); end = cand[np.argmax(along, 0), np.arange(n)]
    sol = K.b12_solve(start, end, sh['vis']); i0, i1 = sol['i0'], sol['i1']; W = np.arange(i0, i1 + 1)
    if 'House mean point' in g.bpy.data.objects:
        _, hp = g.track('House mean point', fr); vv = hp['vis'][W]
        if vv.any():
            e = np.linalg.norm(hp['location'][W][vv] - end[W][vv], axis=1).max()
            assert e <= 1e-4 * max(1., sol['d0']), ('head end != House mean point', e)
    mp = lambda P: K.b12_map(sol, P)
    def ray(prefix, tip):            # tip: (len(W),3) old tip per window frame
        out = {}
        for p in parts_of(prefix):
            o, t = g.track(p, fr); vis = t['vis'][W]; L = t['location'].copy(); S = t['scale'].copy()
            tipn = mp(tip); dl = tipn - tip
            if p.endswith('• shaft'):
                z0, z1 = g.zrange(o); assert abs(z0) <= 1e-6 * max(1, z1), (p, 'shaft origin')
                a = axis(t['rotation_quaternion'][W]); e_old = L[W] + a * (S[W, 2:3] * z1)
                if prefix != 'House mean':
                    off = np.linalg.norm(L[W][vis] - sol['start_old'][vis], axis=1)
                    assert not len(off) or off.max() <= 1e-5 * max(1, sol['d0']), (p, 'shaft not on the tail')
                ln = mp(L[W]); en = e_old + dl
                assert not vis.any() or K.ang(en[vis] - ln[vis], a[vis]).max() <= 0.01, (p, 'direction changed')
                L[W[vis]] = ln[vis]; S[W[vis], 2] = (np.linalg.norm(en - ln, axis=1) / z1)[vis]
            else:
                L[W[vis]] = (L[W] + dl)[vis]
            g.bt.write(o, 'location', fr, L); g.bt.write(o, 'scale', fr, S); out[p] = int(vis.sum())
        return out
    rep = dict(window=[int(fr[i0]), int(fr[i1])], factor=sol['factor'], model_err=sol['model_err'], dir_err=sol['dir_err'],
               X=list(sol['X']), k_range=[float(sol['k'].min()), float(sol['k'].max())],
               tail_shift_max=float(np.linalg.norm(sol['start_new'] - sol['start_old'], axis=1).max()))
    # point positions first read (old), used as tips
    pins = {}
    for i in range(12):
        nm = 'Home pin %02d' % i
        if nm in g.bpy.data.objects: pins[i] = g.track(nm, fr)
    rep['rays'] = ray('House mean', end[W])
    for i, (o, t) in pins.items():
        vr = g.track('House %02d • shaft' % i, fr)[1]['vis'][W] if ('House %02d • shaft' % i) in g.bpy.data.objects else None
        if vr is not None: assert not (vr & ~t['vis'][W]).any(), ('ray visible while its pin is hidden', i)
        rep['rays'].update(ray('House %02d' % i, t['location'][W]))
    def point(nm):
        if nm not in g.bpy.data.objects: return None
        o, t = g.track(nm, fr); vis = t['vis'][W]; dl = mp(t['location'][W]) - t['location'][W]
        for obj, tt in ((o, t), g.track(nm + ' • core', fr)):
            L = tt['location'].copy(); L[W[vis]] += dl[vis]; g.bt.write(obj, 'location', fr, L)
        return int(vis.sum())
    rep['points'] = {nm: point(nm) for nm in ['Travel pin', 'House mean point'] + ['Home pin %02d' % i for i in range(12)]}
    trav = {}
    for j in range(3):
        nm = 'Traveller %d' % j
        if nm not in g.bpy.data.objects: continue
        o, t = g.track(nm, fr); vis = t['vis'][W]; L = t['location'].copy(); S = t['scale'].copy()
        L[W[vis]] = mp(L[W])[vis]; S[W[vis]] *= sol['k'][vis, None]
        g.bt.write(o, 'location', fr, L); g.bt.write(o, 'scale', fr, S); trav[nm] = int(vis.sum())
    rep['travellers'] = trav
    # post-check: re-read the tail and verify the new law exactly
    _, sh2 = g.track('House mean • shaft', fr)
    e = np.linalg.norm(sh2['location'][W] - sol['start_new'], axis=1).max(); assert e <= 1e-5, ('tail not on new law', e)
    out_of = np.flatnonzero(np.any(sh2['location'] != sh['location'], 1)); assert ((out_of >= i0) & (out_of <= i1)).all(), 'frames outside window changed'
    rep['tail_err_after'] = float(e)
    return g.report('B12', t0, dict(status='PASS', **rep))
