"""bpy apply: world-fixed arrow sizes for the baked Units 5/6 arrows (A05 Unit 5, B13 Unit 6).
Maths and rules: arrow_world_core.py (docstring). One aspect: arrow SIZE. Direction (A04/B6),
positions, colours, keys of every other object are untouched.

Run (one slot session, after A04 on Unit 5 / B6 on Unit 6):
  A_SAVE=<new>.blend blender -b <in>.blend -t 2 --python arrow_world_baked.py -- --unit u5|u6
Saves only if every assert passes; refuses to overwrite the input or a delivered file."""
import bpy, sys, os, numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/kit'))
sys.path.insert(0, os.path.expanduser(
    '~/workspace/projects/section-zero-blender/arrows-and-gaps/work/generators/unit-05'))
import bpy_tracks as T
import arrow_world_core as C
import arrows as KIT            # baked_groups only (naming); no sizing code is used
from arrow_hook import family, EXTRA

PROTECT = ('deliver', 'Ravi-v4b', 'Ravi-v5b', 'Ravi-v6.blend', 'AB-base149')


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    unit = argv[argv.index('--unit') + 1] if '--unit' in argv else 'u5'
    job = {'u5': 'A05', 'u6': 'B13'}[unit]
    out = os.environ.get('A_SAVE')
    src = bpy.data.filepath
    assert out, 'set A_SAVE=<new>.blend'
    assert os.path.abspath(out) != os.path.abspath(src), 'refusing to overwrite the input'
    assert not any(p in os.path.basename(out) for p in PROTECT) and '/deliver/' not in out, 'protected name'
    assert not bpy.context.scene.get('arrow_world'), 'already applied'
    tm = T.Timer(job)
    fr = T.frames()
    cpos, cq, F = T.cam_track(fr)
    cam = (cpos, cq, F)
    groups = KIT.baked_groups([o.name for o in bpy.data.objects])
    # U6-finish (Dec 24, 2026): baked_groups also matches the kit's base caps 'Arrow base | <head>' (name ends
    # ' • head'). They are children of their head (kit arrows.py add cap), so they follow the head's new world
    # size through the parent; they are not arrows. Skip exactly those, and prove each one is parented to its head.
    caps = [k for k in groups if k.startswith('Arrow base | ')]
    for k in caps:
        co = bpy.data.objects[groups[k][0]]
        assert co.parent is not None and co.parent.name == k[len('Arrow base | '):] + ' • head' and not groups[k][1], \
            f'{k}: base cap not parented to its head'
        del groups[k]
    assert groups, 'no baked arrows found'
    # read
    data = {}
    for k, (hn, shn) in groups.items():
        heads = [hn] + [n for n in EXTRA.get(k, ([], []))[0] if n in bpy.data.objects]
        shafts = shn + [n for n in EXTRA.get(k, ([], []))[1] if n in bpy.data.objects]
        S = {n: T.read_all(T.ob(n), fr) for n in shafts}
        on = [S[n]['scale'][:, 0] > 1e-7 for n in shn] or [np.zeros(len(fr), bool)]
        for hname in heads:
            H = T.read_all(T.ob(hname), fr)
            d, apex, r, ln = C.head_geom(H['location'], H['rotation_quaternion'], H['scale'])
            root = apex - d * (2 * ln)[:, None]          # fallback: no visible shaft (never caps)
            for n, m in zip(reversed(shn), reversed(on)):  # first visible shaft wins (kit origin_of)
                root[m] = S[n]['location'][m]
            own = [S[n] for n in (shn if hname == hn else EXTRA[k][1]) if n in S]
            sol = C.solve_arrow(H, own, root, cam)
            if sol is None:
                continue
            data[hname] = dict(k=k, H=H, sol=sol, shafts=[n for n in (shn if hname == hn else EXTRA[k][1]) if n in S],
                               S=S, fam=family(k))
    # constant world overlap factor per head, per family (geometry; pad = 1 phone px at main distance)
    kf = {h: 1.0 for h in data}
    unresolved = []
    names = sorted(data)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if data[a]['fam'] != data[b]['fam'] or data[a]['k'] == data[b]['k']:
                continue
            sa, sb = data[a]['sol'], data[b]['sol']
            pad = 3.3 * min(sa['D'], sb['D']) / F
            k, bad = C.pair_factor(sa, sb, pad)
            kf[a] = min(kf[a], k); kf[b] = min(kf[b], k)
            if bad: unresolved.append([a, b, bad])
    # write
    rep = dict(unit=unit, src=src, out=out, arrows={}, unresolved_overlaps=unresolved, caps_follow_parent=caps)
    changed = np.zeros(len(fr), bool)
    done_shafts = set()
    for h, D in data.items():
        o = T.ob(h); sol = D['sol']; k = kf[h]
        loc, sc = C.apply_head(D['H'], sol, k)
        changed |= sol['vis'] & ((np.abs(loc - D['H']['location']).max(1) > 1e-7) |
                                 (np.abs(sc - D['H']['scale']).max(1) > 1e-7))
        T.write(o, 'location', fr, loc); T.write(o, 'scale', fr, sc)
        o['arrow_world'] = 'R %.6g Lh %.6g k %.3f D %.4g' % (sol['R'], sol['Lh'], k, sol['D'])
        for n in D['shafts']:
            if sol['Rs'] is None or n in done_shafts:
                continue
            S = D['S'][n]; ns = C.apply_shaft(S, sol['Rs'])
            if n == D['shafts'][0] and h == groups[D['k']][0]:
                # straight shaft collinear with the head: its end meets the NEW head base (A04 overlap 2%),
                # so a shorter world head never leaves a gap and a longer one never pokes through.
                sd = C.unit(C.qrot(C.unit(S['rotation_quaternion']), [0, 0, 1]))
                col = sol['vis'] & (ns[:, 0] > 1e-7) & (np.sum(sd * sol['dir'], 1) > np.cos(np.radians(0.5)))
                neck = loc - 0.0  # head loc = base of the cone
                want = np.sum((neck - S['location']) * sd, 1) + 0.02 * sc[:, 2]
                ns[col, 2] = np.maximum(want[col], 1e-6)
                D['shaft_len_set'] = col
            changed |= (S['color'][:, 3] > 1e-3) & (np.abs(ns - S['scale']).max(1) > 1e-7)
            T.write(T.ob(n), 'scale', fr, ns); done_shafts.add(n)
            T.ob(n)['arrow_world'] = 'Rs %.6g' % sol['Rs']
        rep['arrows'][h] = dict(R=sol['R'], Lh=sol['Lh'], Rs=sol['Rs'], k=k, D=sol['D'],
                                ratio=sol['ratio'], ratio_from=sol['ratio_from'],
                                visible=C.spans(sol['vis'], fr), flags=C.flags(sol, k, cam, fr))
    # asserts on the written keys, every frame
    for h, D in data.items():
        sol = D['sol']; k = kf[h]; vis = sol['vis']
        H2 = T.read_all(T.ob(h), fr)
        d2, apex2, r2, ln2 = C.head_geom(H2['location'], H2['rotation_quaternion'], H2['scale'])
        assert np.abs(apex2 - sol['apex'])[vis].max() <= 1e-6, f'{h}: tip moved'
        assert np.array_equal(H2['rotation_quaternion'], D['H']['rotation_quaternion']), f'{h}: rotation changed'
        assert np.array_equal(H2['color'], D['H']['color']), f'{h}: colour changed'
        hid = ~vis
        assert np.array_equal(H2['location'][hid], D['H']['location'][hid]) and \
            np.array_equal(H2['scale'][hid], D['H']['scale'][hid]), f'{h}: hidden frames changed'
        rt, lt = C.head_size(sol, k)
        assert np.abs(r2 - rt)[vis].max() <= 1e-7 and np.abs(ln2 - lt)[vis].max() <= 1e-7, f'{h}: size off rule'
        unc = vis & (lt >= sol['Lh'] * k - 1e-12)          # not capped by its own arrow length
        if unc.any():
            assert np.ptp(r2[unc]) <= 1e-7 and np.ptp(ln2[unc]) <= 1e-7, f'{h}: size not constant'
        for n in D['shafts']:
            S2 = T.read_all(T.ob(n), fr); S = D['S'][n]
            assert np.array_equal(S2['location'], S['location']), f'{n}: shaft moved'
            assert np.array_equal(S2['rotation_quaternion'], S['rotation_quaternion']), f'{n}: shaft turned'
            col = D.get('shaft_len_set') if n == D['shafts'][0] else None
            keep = np.ones(len(fr), bool) if col is None else ~col
            assert np.abs(S2['scale'][keep, 2] - S['scale'][keep, 2]).max(initial=0) <= 1e-9, f'{n}: shaft length changed'
            if col is not None and col.any():
                sd = C.unit(C.qrot(C.unit(S2['rotation_quaternion']), [0, 0, 1]))
                end = S2['location'] + sd * S2['scale'][:, 2:3]
                gapv = np.sum((end - H2['location']) * sd, 1) - 0.02 * H2['scale'][:, 2]
                # keys are stored as float32: at |coord| ~3.8 (U5/U6 shared coords) one value step is ~2.4e-7 u,
                # and the gap combines four stored values, so the noise floor scales with the coordinate size.
                tolg = max(1e-7, 8 * np.spacing(np.float32(np.abs(S2['location']).max())).item())
                gmax = float(np.abs(gapv[col]).max())
                rep.setdefault('shaft_gap_max', {})[n] = [gmax, tolg]
                assert gmax <= tolg, f'{n}: shaft end off the head base by {gmax:.3g} (float32 floor {tolg:.3g})'
            if sol['Rs'] is not None:
                on = S['scale'][:, 0] > 1e-7
                if on.any():
                    assert np.ptp(S2['scale'][on, 0]) <= 1e-9, f'{n}: shaft radius not constant'
    rep['changed_frames'] = C.spans(changed, fr)
    rep['flag_summary'] = {h: {kk: v for kk, v in a['flags'].items() if kk in ('under_14px', 'under_11px_base', 'shaft_under_1p6', 'over_30px_base') and v}
                           for h, a in rep['arrows'].items()}
    rep['flag_summary'] = {h: v for h, v in rep['flag_summary'].items() if v}
    rep['PASS'] = True
    bpy.context.scene['arrow_world'] = f'{job} world-fixed arrow sizes'
    bpy.ops.wm.save_as_mainfile(filepath=out, copy=True, compress=False)
    tm.report(rep)


if __name__ == '__main__':
    main()
