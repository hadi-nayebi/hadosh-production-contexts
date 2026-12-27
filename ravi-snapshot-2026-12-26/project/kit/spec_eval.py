"""Evaluate a unit spec (unit*/spec/*.json, kit/build_unit.py layers) in plain Python, no Blender.
Used by the round-trip proof (spec reproduces the reference scene every frame) and by kit/build_unit.py's
post-build asserts. F-curve maths: kit/sparse_keys.eval_fcurve (mirrors Blender fcurve.cc).
Track To / Damped Track maths: Blender 4.3 manual, Constraints > Tracking (track -Z; Track To up Y, world Z as up reference)."""
import json, math, os
import numpy as np
import sparse_keys as S


def ch_value(ch, f):
    return S.eval_fcurve(ch['keys'], f, ch.get('extend', 'CONSTANT'))


def euler_xyz(r):
    cx, sx = math.cos(r[0]), math.sin(r[0]); cy, sy = math.cos(r[1]), math.sin(r[1]); cz, sz = math.cos(r[2]), math.sin(r[2])
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]); Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Rz @ Ry @ Rx


def quat_mat(q):
    """Rotation matrix from a Blender quaternion (w, x, y, z); refuses non-finite/zero by name."""
    q = [float(x) for x in q]
    if len(q) != 4 or not all(math.isfinite(x) for x in q):
        raise ValueError('rotation_quaternion malformed: %r' % (q,))
    n = math.sqrt(sum(x * x for x in q))
    if n <= 1e-12:
        raise ValueError('rotation_quaternion zero norm: %r' % (q,))
    w, x, y, z = [v / n for v in q]
    return np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def trs(loc, rot, sca):
    M = np.eye(4); M[:3, :3] = euler_xyz(rot) @ np.diag(sca); M[:3, 3] = loc
    return M


def track_to(pos, aim):
    """Camera world matrix for Track To (-Z toward aim, +Y up, world Z reference)."""
    z = np.asarray(pos, float) - np.asarray(aim, float); z /= np.linalg.norm(z)
    x = np.cross([0, 0, 1.0], z); x /= np.linalg.norm(x); y = np.cross(z, x)
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, y, z, pos
    return M


def damped_track(pos, aim):
    """Camera world matrix for Damped Track (-Z toward aim, minimal rotation from rest identity).
    Blender 4.3 manual, Constraints > Tracking > Damped Track. No up reference, so no roll
    singularity when the camera ends looking straight down (Unit 2 f59; Track To's world-Z up
    reference amplifies a 1e-5 aim-x offset into 0.003 rad of roll there, measured U2-CAM-RIG)."""
    d = np.asarray(aim, float) - np.asarray(pos, float); d /= np.linalg.norm(d)
    axis = np.cross([0, 0, -1.0], d); sn = np.linalg.norm(axis); cs = float(np.dot([0, 0, -1.0], d))
    if sn < 1e-12:
        R = np.eye(3)
    else:
        axis = axis / sn
        K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
        R = np.eye(3) + sn * K + (1 - cs) * (K @ K)
    M = np.eye(4); M[:3, :3] = R; M[:3, 3] = pos
    return M


_RAIL_TABLES = {}


def _rail_table(rail, first, last, resolution):
    """Arc-length table of a Bezier rail (list of {co, hl, hr}), sampled the way Blender's curve
    path is: each segment evaluated at resolution_u steps, cumulative chord lengths, Follow Path
    fixed-position offset factor interpolates linearly between path points (Blender 4.3 manual,
    Constraints > Relationship > Follow Path; Curves > Properties > Shape > Resolution).
    Rail endpoints are authoritative in rig start/end (look/target): first/last co are replaced
    by them here and in kit/rigs.camera_dolly_rig, so the declaration cannot drift from the rail."""
    key = (json.dumps(rail, sort_keys=True), tuple(first), tuple(last), resolution)
    if key in _RAIL_TABLES:
        return _RAIL_TABLES[key]
    pts = [dict(p) for p in rail]
    pts[0] = dict(pts[0], co=list(first)); pts[-1] = dict(pts[-1], co=list(last))
    samples = []
    for i in range(len(pts) - 1):
        p0, p1 = np.asarray(pts[i]['co'], float), np.asarray(pts[i]['hr'], float)
        p2, p3 = np.asarray(pts[i + 1]['hl'], float), np.asarray(pts[i + 1]['co'], float)
        for j in range(resolution):
            u = j / resolution; mt = 1 - u
            samples.append(mt**3 * p0 + 3 * mt * mt * u * p1 + 3 * mt * u * u * p2 + u**3 * p3)
    samples.append(np.asarray(pts[-1]['co'], float))
    samples = np.array(samples)
    cum = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(samples, axis=0), axis=1))])
    _RAIL_TABLES[key] = (samples, cum / cum[-1])
    return _RAIL_TABLES[key]


def rail_point(rail, frac, first, last, resolution=64):
    samples, fr = _rail_table(rail, first, last, resolution)
    frac = min(max(float(frac), 0.0), 1.0)
    i = int(np.searchsorted(fr, frac, side='right')) - 1
    i = min(max(i, 0), len(samples) - 2)
    span = fr[i + 1] - fr[i]
    u = 0.0 if span <= 0 else (frac - fr[i]) / span
    return samples[i] + u * (samples[i + 1] - samples[i])


def camera_rig_matrix(cam_spec, f):
    """Rig camera world matrix at frame f. Straight rails (Unit 1): start->end / look->target
    lerp by the dolly value, Track To. Curved rails (Unit 2, rig camera_rail/aim_rail): Bezier
    dolly-track curves, Follow Path offset factor = dolly value (camera) and the aim driver
    remap of it (rig aim_remap_keys, kit/rigs stroke-follower precedent); constraint is
    rig['constraint'] ('TRACK_TO' default, or 'DAMPED_TRACK')."""
    r = cam_spec['rig']
    d = S.eval_fcurve(r['dolly_keys'], f, 'CONSTANT')
    res = r.get('rail_resolution', 64)
    if r.get('camera_rail'):
        pos = rail_point(r['camera_rail'], d, r['start'], r['end'], res)
    else:
        pos = np.asarray(r['start'], float) + d * (np.asarray(r['end'], float) - np.asarray(r['start'], float))
    if r.get('aim_rail'):
        af = S.eval_fcurve(r['aim_remap_keys'], d, 'CONSTANT') if r.get('aim_remap_keys') else d
        aim = rail_point(r['aim_rail'], af, r['look'], r['target'], res)
    else:
        aim = np.asarray(r['look'], float) + d * (np.asarray(r['target'], float) - np.asarray(r['look'], float))
    if r.get('constraint') == 'DAMPED_TRACK':
        return damped_track(pos, aim)
    return track_to(pos, aim)


def project(cam_mw, p, lens=35.0, sensor=36.0, W=1280, H=720):
    rel = np.linalg.inv(cam_mw) @ np.append(p, 1.0)
    if -rel[2] <= 0.1:
        return None
    fpx = lens / sensor * max(W, H)
    return np.array([W / 2 + fpx * rel[0] / -rel[2], H / 2 - fpx * rel[1] / -rel[2]])


def object_basis(layout_obj, chans, static, f):
    """loc/rot/scale of one object at frame f: layout rest values, static channel values, animated channels.

    A declared label_rescale (U2-LABEL-SIZES: extraction rescales a FONT
    label's cap height to the style-B size in the library, layout scale
    stays the reference value) multiplies the rest scale -- only when no
    scale channel/static keys it, because keyed scale is written absolute
    by the builder and overrides the library rest scale. GEN 10:12 Dec 25
    2026: composition expected the pre-rescale scale while the built
    labels carried the rescaled library scale (6 Ink labels err
    0.045-0.082 at f2061/f2748, where their parents sit at full scale).
    check_expect.placement_problems gates the declaration against the
    library census ratio, so expectation and built placement agree by
    construction, never by a relaxed tolerance."""
    dl = layout_obj.get('delta') or {}
    v = dict(location=list(layout_obj['loc']),
             rotation_euler=list(layout_obj['rot_euler']) if 'rot_euler' in layout_obj else [0.0, 0.0, 0.0],
             rotation_quaternion=(list(layout_obj['rot_quaternion'])
                                  if 'rot_quaternion' in layout_obj else
                                  [1.0, 0.0, 0.0, 0.0] if any(
                                      c['path'] == 'rotation_quaternion'
                                      for c in list(chans) + list(static)) else None),
             scale=list(layout_obj['scale']),
             delta_location=list(dl.get('loc', (0.0, 0.0, 0.0))),
             delta_rotation_euler=list(dl.get('rot', (0.0, 0.0, 0.0))),
             delta_scale=list(dl.get('scale', (1.0, 1.0, 1.0))))
    for s in static:
        if s['path'] in v:
            v[s['path']][s['index']] = s['value']
    for c in chans:
        if c['path'] in v:
            v[c['path']][c['index']] = ch_value(c, f)
    factor = layout_obj.get('label_rescale')
    if factor is not None and not any(
            c['path'] == 'scale' for c in list(chans) + list(static)):
        v['scale'] = [s * factor for s in v['scale']]
    return basis_with_delta(v, layout_obj.get('rot_mode', 'XYZ'))


def basis_with_delta(v, rot_mode='XYZ'):
    """matrix_basis the way Blender composes it, delta transforms included (KIT-SPEC-EVAL-DELTA, Dec 25 2026:
    spec_eval ignored layout 'delta' on 16 Unit 3 objects, so 86 objects (each own or a parent's delta) read
    up to 0.0325 'off' in the C1 composition verify while the built scene matched the v6 dump exactly).
    Blender: Object.matrix_basis = "location, rotation and scale (including deltas), before constraints and
    parenting" (https://docs.blender.org/api/latest/bpy.types.Object.html); blenkernel object.cc
    BKE_object_to_mat4: translation = loc + dloc; BKE_object_rot_to_mat3: mat = dmat * rmat (delta rotation
    pre-multiplied, both Euler in the object's rotation order); BKE_object_scale_to_mat3: scale * dscale; then
    mat3 = rot * scale. A delta rotation on a non-XYZ rotation mode refuses by name rather than being composed
    in the wrong order (this module evaluates XYZ Euler only)."""
    drot = v['delta_rotation_euler']
    if rot_mode != 'XYZ' and any(abs(x) > 0.0 for x in drot):
        raise ValueError('delta rotation %r on rot_mode %r: spec_eval composes XYZ Euler only' % (drot, rot_mode))
    # identity deltas skip the arithmetic so no-delta objects (all of Units 1-2) give bit-identical matrices
    # (x + 0.0 turns -0.0 into 0.0); the maths is the same either way
    loc = [a + b for a, b in zip(v['location'], v['delta_location'])] if any(v['delta_location']) else v['location']
    sca = [a * b for a, b in zip(v['scale'], v['delta_scale'])]
    R = quat_mat(v['rotation_quaternion']) if v.get('rotation_quaternion') is not None \
        else euler_xyz(v['rotation_euler'])
    if any(drot):
        R = euler_xyz(drot) @ R
    M = np.eye(4); M[:3, :3] = R @ np.diag(sca); M[:3, 3] = loc
    return M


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


# ------------------------------------------------------------------ spec layers (U2-SPEC-2, REV-U2-SPEC item 2)
def hide_layer_name(d):
    """The unit's own hide-render layer in spec dir d ('u1-hide-render', 'u2-hide-render', ...):
    exactly one *-hide-render.json, or None when the unit has none. Two or more is a spec error
    (the builder must never guess which presence layer is real)."""
    names = sorted(f[:-5] for f in os.listdir(d) if f.endswith('-hide-render.json'))
    assert len(names) <= 1, ('more than one hide-render layer in %s' % d, names)
    return names[0] if names else None


def static_hide_carriers(hide, layout_objects):
    """Hide-spec objects whose layout group is static_set: presence-keyed
    members of the linked set (U4 CRT shell, hidden f1950-1962 while the
    camera is inside the CRT). The builder overrides the static collection
    hierarchy when this is non-empty so L4b can key them; check_expect's
    editable model and the dryrun census derive the same list from here."""
    if not isinstance(hide, dict) or not isinstance(layout_objects, dict):
        return []
    objs = hide.get('objects')
    if not isinstance(objs, dict):
        return []
    return sorted(n for n in objs
                  if isinstance(layout_objects.get(n), dict)
                  and layout_objects[n].get('group') == 'static_set')


def placeholder_problems(d):
    """Finite list of placeholder sources in spec dir d (REV-U2-SPEC item 2): a builder_rule in
    JSON that no code reads refuses nothing, so the builder checks these in code. Sources, exactly:
    (1) a fades-placeholder.json file; (2) 'fades-placeholder' in INDEX.json order; (3) fades.json
    whose status says PLACEHOLDER; (4) an intended-differences entry whose id says PLACEHOLDER.
    An authored fades.json (status 'authored ...') and a spec with no fades layer both pass."""
    p = []
    if os.path.exists(os.path.join(d, 'fades-placeholder.json')):
        p.append('spec/fades-placeholder.json exists (fade events not authored)')
    idx = os.path.join(d, 'INDEX.json')
    if os.path.exists(idx) and 'fades-placeholder' in json.load(open(idx)).get('order', []):
        p.append('INDEX.json order lists fades-placeholder')
    fades = os.path.join(d, 'fades.json')
    if os.path.exists(fades) and 'PLACEHOLDER' in str(json.load(open(fades)).get('status', '')).upper():
        p.append('spec/fades.json status is PLACEHOLDER')
    intended = os.path.join(d, 'intended-differences.json')
    if os.path.exists(intended):
        for diff in json.load(open(intended)).get('differences', []):
            if 'PLACEHOLDER' in str(diff.get('id', '')).upper():
                p.append('intended-differences still carries %s' % diff['id'])
    return p


def refuse_placeholder(d):
    """Refuse to build a final GEN from a spec whose fades are still a placeholder."""
    p = placeholder_problems(d)
    assert not p, ('refusing to build: placeholder spec layer in %s' % d, p)
    return True


def fades_applied_problems(fades, report, material_results=None):
    """A fades layer present but not applied must fail the build (U2-DISSOLVE flag, REV-U2-SPEC
    item 2): report is kit/fades.apply_spec's return, material_results maps each distinct member
    material to ensure_fade_material's result ('added'/'present' pass; 'no-surface' and a linked
    library material without the fade mix node -- 'linked-unprepared', prepared in the asset
    session, never per shot -- fail). No fades layer (Unit 1) passes only with no report."""
    if fades is None:
        return [] if not report else ['fades applied but spec has no fades layer']
    groups = fades.get('groups', [])
    if not report and groups:
        return ['fades layer present (%d group(s)) but not applied' % len(groups)]
    # U4-SPEC-MERGE Dec 26 2026: a fades layer with zero groups (Unit 4: no GEN fade) applies to an empty
    # report; refusing it was a false stop. Still needs material_results (apply ran) below.
    p = []
    if [r.get('id') for r in report] != [g.get('id') for g in groups]:
        p.append('applied fade groups %s != spec groups %s'
                 % ([r.get('id') for r in report], [g.get('id') for g in groups]))
    if material_results is None:
        p.append('fade member materials not ensured (ensure_fade_material not run)')
    else:
        for mat, res in sorted(material_results.items()):
            if res not in ('added', 'present'):
                p.append('fade material %r: %s' % (mat, res))
    return p


def merge_hidden_runs(hidden_runs, keys, frame_end):
    """Hidden runs after asset_place.add_presence merges transition keys [(frame, 0|1)] into the
    hide_render curve L4b_hide keyed from hidden_runs (new keys win on equal frames). Pure mirror
    of that merge, so verify_hide's plan matches the curve kit/fades.key_fade leaves behind."""
    trans = {}
    if hidden_runs is not None:      # L4b keyed a curve (key at f1 always); None = no curve yet,
        prev = None                  # so CONSTANT back-extrapolation from the first merged key
        for f in range(1, frame_end + 1):
            v = 1 if in_runs(hidden_runs, f) else 0
            if v != prev:
                trans[f] = v
                prev = v
    for f, v in keys:
        if 1 <= int(f) <= frame_end:
            trans[int(f)] = int(bool(v))
    out, start = [], None
    cur = trans[min(trans)] if hidden_runs is None and trans else 0
    for f in range(1, frame_end + 1):
        cur = trans.get(f, cur)
        if cur and start is None:
            start = f
        if not cur and start is not None:
            out.append([start, f - 1])
            start = None
    if start is not None:
        out.append([start, frame_end])
    return out


# ------------------------------------------------------------------ U1-HIDE-RENDER (REV-U1-SCALEHIDE)
def in_runs(runs, f):
    return any(a <= f <= b for a, b in runs)


def _complement_runs(runs, frame_end):
    """Visible runs -> hidden runs within [1, frame_end]; runs must be sorted, disjoint, in range."""
    out, nxt = [], 1
    for a, b in runs:
        assert 1 <= a <= b <= frame_end and a >= nxt, ('bad visible runs', runs, frame_end)
        if a > nxt:
            out.append([nxt, a - 1])
        nxt = b + 1
    if nxt <= frame_end:
        out.append([nxt, frame_end])
    return out


def hide_plan(hide, assets, sets, dash, dict_members=(), frame_end=1356):
    """Map the unit's own *-hide-render.json onto the objects that carry render visibility in the BUILT shot.
    Absent = Object > Visibility > Show in Renders off (Object.hide_render, CONSTANT keys), never hide_viewport.
    Two layer schemas, one plan: Unit 1 objects carry hidden_runs + root + channels (keys proven against
    runs every frame); Unit 2 objects carry visible runs + group, plus always_visible / always_hidden lists
    (hidden runs = complement within [1, frame_end]; always_hidden keyed hidden every frame; always_visible
    gets no channel, so a library base hide_render True would fail the built listing check).
    Returns dict(keyed={carrier: runs}, driven={leaf: runs}, dropped=[...]) where
      keyed  : local / overridden objects, instancer empties of linked instances (a render-hidden instancer renders
               none of its instances) and the ink-dash strokes that replace the 12 dash objects (card runs);
      driven : always empty since U1-DICT-LIB: dictionary leaves are keyed carriers (their own override, made editable,
               CONSTANT hide_render keys, the documented method for render presence). The 00:40 session failure was our
               own driver curve returning 0 (visible) at control 0, proven by the PROBE in proof/dict-session.log;
               not a Blender driver bug. Kept for callers.
    Raises AssertionError when members of one carrier disagree on their runs (the spec must be consistent)."""
    objs = hide['objects']
    inst = {v['root']: v['instancer']
            for v in assets.get('desk_words', {}).get('words', {}).values()}
    for v in sets.get('groups', {}).get('rigid_movers', {}).values():
        inst[v['members'][0]] = 'Instance | ' + v['members'][0]
    dict_members = set(dict_members)
    keyed, driven, dropped = {}, {}, []
    replaced = set(dash['replaces'])

    def put(tab, carrier, runs, why):
        runs = [list(r) for r in runs]
        if carrier in tab:
            assert tab[carrier] == runs, ('members of one carrier disagree', carrier, why, tab[carrier], runs)
        tab[carrier] = runs

    if 'always_visible' in hide or (objs and all('runs' in v for v in objs.values())):
        # Unit 2 schema: visible runs per object; carrier = the object itself (local/override),
        # or its instancer empty when it is a rigid-mover root. No desk_words/procedural assumed.
        always_v, always_h = list(hide.get('always_visible', [])), list(hide.get('always_hidden', []))
        assert not (set(objs) & set(always_v)) and not (set(objs) & set(always_h)) \
            and not (set(always_v) & set(always_h)), 'hide layer lists overlap'
        for n, v in sorted(objs.items()):
            put(keyed, inst.get(n, n), _complement_runs(v['runs'], frame_end), n)
        for n in always_h:
            put(keyed, inst.get(n, n), [[1, frame_end]], n)
        for n in always_v:                      # visible every frame: no channel, unless a shared
            carrier = inst.get(n, n)            # carrier is already keyed hidden for another member
            assert carrier not in keyed, ('always_visible shares a keyed carrier', n, carrier)
        return dict(keyed=keyed, driven=driven, dropped=[])

    dash_runs = {}
    for n, v in sorted(objs.items()):
        runs, root = v['hidden_runs'], v['root']
        # the keys must say exactly the runs (CONSTANT steps), checked every frame 1..frame_end
        ch = [c for c in v['channels'] if c['path'] == 'hide_render']
        assert len(ch) == 1 and all(k['ipo'] == 'CONSTANT' for k in ch[0]['keys']), n
        kk = [dict(co=k['co'], hl=k['co'], hr=k['co'], ipo='CONSTANT') for k in ch[0]['keys']]
        for f in range(1, frame_end + 1):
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
