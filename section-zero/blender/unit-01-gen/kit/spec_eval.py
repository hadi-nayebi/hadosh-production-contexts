"""Evaluate a unit spec (unit*/spec/*.json, kit/build_unit.py layers) in plain Python, no Blender.
Used by the round-trip proof (spec reproduces the reference scene every frame) and by kit/build_unit.py's
post-build asserts. F-curve maths: kit/sparse_keys.eval_fcurve (mirrors Blender fcurve.cc).
Track To maths: Blender 4.3 manual, Constraints > Tracking > Track To (track -Z, up Y, world Z as up reference)."""
import math
import numpy as np
import sparse_keys as S


def ch_value(ch, f):
    return S.eval_fcurve(ch['keys'], f, ch.get('extend', 'CONSTANT'))


def euler_xyz(r):
    cx, sx = math.cos(r[0]), math.sin(r[0]); cy, sy = math.cos(r[1]), math.sin(r[1]); cz, sz = math.cos(r[2]), math.sin(r[2])
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]); Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Rz @ Ry @ Rx


def trs(loc, rot, sca):
    M = np.eye(4); M[:3, :3] = euler_xyz(rot) @ np.diag(sca); M[:3, 3] = loc
    return M


def track_to(pos, aim):
    """Camera world matrix for Track To (-Z toward aim, +Y up, world Z reference)."""
    z = np.asarray(pos, float) - np.asarray(aim, float); z /= np.linalg.norm(z)
    x = np.cross([0, 0, 1.0], z); x /= np.linalg.norm(x); y = np.cross(z, x)
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, y, z, pos
    return M


def camera_rig_matrix(cam_spec, f):
    r = cam_spec['rig']
    d = S.eval_fcurve(r['dolly_keys'], f, 'CONSTANT')
    lerp = lambda a, b: np.asarray(a, float) + d * (np.asarray(b, float) - np.asarray(a, float))
    return track_to(lerp(r['start'], r['end']), lerp(r['look'], r['target']))


def project(cam_mw, p, lens=35.0, sensor=36.0, W=1280, H=720):
    rel = np.linalg.inv(cam_mw) @ np.append(p, 1.0)
    if -rel[2] <= 0.1:
        return None
    fpx = lens / sensor * max(W, H)
    return np.array([W / 2 + fpx * rel[0] / -rel[2], H / 2 - fpx * rel[1] / -rel[2]])


def object_basis(layout_obj, chans, static, f):
    """loc/rot/scale of one object at frame f: layout rest values, static channel values, animated channels."""
    v = dict(location=list(layout_obj['loc']), rotation_euler=list(layout_obj['rot_euler']), scale=list(layout_obj['scale']))
    for s in static:
        if s['path'] in v:
            v[s['path']][s['index']] = s['value']
    for c in chans:
        if c['path'] in v:
            v[c['path']][c['index']] = ch_value(c, f)
    return trs(v['location'], v['rotation_euler'], v['scale'])


def world_matrices(layout, anim, f, names=None):
    by = {}; st = {}
    for c in anim['channels']:
        if c['owner_kind'] == 'OBJECT':
            by.setdefault(c['owner'], []).append(c)
    for s in anim['static']:
        if s['owner_kind'] == 'OBJECT':
            st.setdefault(s['owner'], []).append(s)
    memo = {}

    def mw(n):
        if n in memo:
            return memo[n]
        o = layout['objects'][n]
        pm = (mw(o['parent']) if o['parent'] else np.eye(4)) @ np.array(o['mpi'])
        memo[n] = pm @ object_basis(o, by.get(n, []), st.get(n, []), f)
        return memo[n]
    return {n: mw(n) for n in (names or layout['objects'])}


def rig_subtree(layout):
    """Objects whose world transform a shot rig (constraint/driver) decides: rig-flagged objects and their
    descendants. Their layout/anim entries are NOT a composition recipe: the rig replaces those channels
    (anim 'replaced_by') and may re-parent the root (Follow Path owner location is an offset from the path
    point, Blender 4.3 manual, Constraints > Relationship > Follow Path), so layout+anim composed naively
    is a hybrid that exists in neither the reference nor the built scene (U1-GEN-BUILD, Dec 25 2026: the
    five pencil meshes, children of the rig-flagged 'Cedar pencil', read 2.6698 off at every proof frame
    while the built pencil matched the reference to 2e-7)."""
    objs = layout['objects']; out = set()
    for n, o in objs.items():
        p = n
        while p:
            if objs[p].get('rig'):
                out.add(n); break
            p = objs[p]['parent']
    return out


def composition_expected(layout, anim, f, names=None):
    """Expected world matrices for the builder's composition assert. Ordinary objects: layout + anim.
    Rig-subtree objects: the REFERENCE composition the rig is built to reproduce, i.e. layout with the
    reference parent/loc/rot (the fix1_* fields extract_spec keeps on a re-rigged root) restored, composed
    with the same anim channels (the rig-replaced channels are kept in anim.json as that reference).
    Proof frames must sit outside any span where the rig intentionally differs from the reference
    (Unit 1: drawing f531-623, tip on the ink); the rig's own asserts cover that span in detail
    (build_unit.verify_pencil, every frame f500-1120)."""
    W = world_matrices(layout, anim, f, names)
    sub = [n for n in W if n in rig_subtree(layout)]
    if sub:
        import copy
        ref = copy.deepcopy(layout)
        for o in ref['objects'].values():
            if 'fix1_parent' in o:
                o.update(parent=o['fix1_parent'], mpi=o['fix1_mpi'], loc=o['fix1_loc'],
                         rot_euler=o['fix1_rot_euler'])
        W.update(world_matrices(ref, anim, f, sub))
    return W


# ------------------------------------------------------------------ U1-HIDE-RENDER (REV-U1-SCALEHIDE)
def in_runs(runs, f):
    return any(a <= f <= b for a, b in runs)


def hide_plan(hide, assets, sets, dash, dict_members=()):
    """Map spec/u1-hide-render.json onto the objects that carry render visibility in the BUILT shot.
    Absent = Object > Visibility > Show in Renders off (Object.hide_render, CONSTANT keys), never hide_viewport.
    Returns dict(keyed={carrier: runs}, driven={leaf: runs}, dropped=[...]) where
      keyed  : local / overridden objects, instancer empties of linked instances (a render-hidden instancer renders
               none of its instances) and the ink-dash strokes that replace the 12 dash objects (card runs);
      driven : always empty since U1-DICT-LIB: dictionary leaves are keyed carriers (their own override, made editable,
               CONSTANT hide_render keys, the documented method for render presence). The 00:40 session failure was our
               own driver curve returning 0 (visible) at control 0, proven by the PROBE in proof/dict-session.log;
               not a Blender driver bug. Kept for callers.
    Raises AssertionError when members of one carrier disagree on their runs (the spec must be consistent)."""
    objs = hide['objects']
    inst = {v['root']: v['instancer'] for v in assets['desk_words']['words'].values()}
    for v in sets['groups']['rigid_movers'].values():
        inst[v['members'][0]] = 'Instance | ' + v['members'][0]
    dict_members = set(dict_members)
    keyed, driven, dropped = {}, {}, []
    replaced = set(dash['replaces'])

    def put(tab, carrier, runs, why):
        runs = [list(r) for r in runs]
        if carrier in tab:
            assert tab[carrier] == runs, ('members of one carrier disagree', carrier, why, tab[carrier], runs)
        tab[carrier] = runs

    dash_runs = {}
    for n, v in sorted(objs.items()):
        runs, root = v['hidden_runs'], v['root']
        # the keys must say exactly the runs (CONSTANT steps), checked every frame 1..1356
        ch = [c for c in v['channels'] if c['path'] == 'hide_render']
        assert len(ch) == 1 and all(k['ipo'] == 'CONSTANT' for k in ch[0]['keys']), n
        kk = [dict(co=k['co'], hl=k['co'], hr=k['co'], ipo='CONSTANT') for k in ch[0]['keys']]
        for f in range(1, 1357):
            assert (S.eval_fcurve(kk, f, 'CONSTANT') >= 0.5) == in_runs(runs, f), ('keys != runs', n, f)
        if n in replaced:                       # the 12 dash objects -> their runs go to the ink-dash strokes
            dropped.append(n); put(dash_runs, 'dash', runs, n)
        elif n in dict_members:                 # dictionary leaf: its own override carries the keys
            put(keyed, n, runs, n)
        elif root in inst:                      # linked instance: one channel on the instancer empty
            put(keyed, inst[root], runs, n)
        else:                                   # local / overridden object: its own channel
            put(keyed, n, runs, n)
    assert sorted(dropped) == sorted(replaced), ('dash objects missing from the hide spec', set(replaced) - set(dropped))
    for st in dash['strokes']:
        keyed[st['name']] = dash_runs['dash']
    return dict(keyed=keyed, driven=driven, dropped=sorted(dropped))
