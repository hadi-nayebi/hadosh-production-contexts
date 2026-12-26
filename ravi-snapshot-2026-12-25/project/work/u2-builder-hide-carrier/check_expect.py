"""Expected values for the unit builder's asserts, as PURE functions (no bpy).

CHECK-SELFTEST-REF (Dec 25 2026, Hadi 01:13 "what are you still doing wrong"): three of four GEN build stops that
night were the CHECK being wrong, not the film (pencil expected side = hybrid composition; dash '6 at f674' shared by
both strokes; camera rails missing from the render-hidden listing). Each was found by one Blender run on the critical
path. Rule now: every expectation the build asserts lives here, build_unit.verify_* calls these same functions in
Blender, and kit/selftest_checks.py proves them in plain Python against the REFERENCE (FIX1 dumps + spec) and against
known-bad mutations BEFORE build_unit is allowed to start.

Method: test the oracle. A check is code; it needs a positive control (the approved reference passes) and negative
controls (each known-bad version fails) before it gates anything (mutation testing; worker_review lesson "validate
every scan by confirming it catches a known bug first").
"""
import math

import spec_eval as E

PROOF_FRAMES = (1, 300, 700, 1016, 1100, 1356)            # Unit 1 composition proof frames (= its reference dump frames,
                                                          # outside the pencil drawing span); see proof_frames()
HIDE_FRAMES = (1, 211, 232, 510, 985, 1113, 1356)         # Unit 1 REV-U1-SCALEHIDE listing frames; see hide_frames()
COMP_TOL = 2e-5                                           # world-matrix tolerance (dumps rounded to 6 decimals)
CAM_POS_TOL = 1e-4                                        # built camera position vs spec mirror, world units
CAM_ROT_TOL = 1e-3                                        # built camera rotation vs spec mirror, radians.
                                                          # REV-U2-CAM-RIG measured mirror-vs-FIX1-dump rotation
                                                          # error max 2.7e-4 rad over every frame; built-vs-mirror
                                                          # is the same rig math (float32 vs float64), so 1e-3
                                                          # (~3.7x that measured max) passes a correct build and
                                                          # still fails an aim/remap/constraint mismatch (the
                                                          # review's target +0.02 known-bad moved the picture
                                                          # 6.13 px, far above this angle at 35 mm).
CAM_ORTHO_TOL = 1e-3                                      # column-normalised rotation part must be
                                                          # orthonormal to this (max |R^T R - I|): float32
                                                          # built matrices sit ~1e-7, a sheared/reflected
                                                          # part is ~1. Same order as CAM_ROT_TOL.
LEGACY_DASH_PROOF = 'unit1-fix2/proof/u1-dash-stroke-proof.json'   # only when stroke count matches (below)


# ------------------------------------------------------------------ declared features (U2-BUILDER-VERIFY-GEN)
# The builder verify path derives what to assert from the spec under build, never from Unit 1
# constants. Finite feature list, each read from the spec itself (same list selftest_checks
# enumerates): pencil rig = an anim.json rigs entry declaring asserts.ref; ink-dash = ANY
# assets.json procedural entry (build_unit L2 builds every one as ink-dash strokes and
# L4_anim/hide_plan read it via build_unit.dash_spec, so detection = consumption, never the entry's naming:
# REV-U2-BUILDER-VERIFY-GEN); camera rig = camera.json rig
# (else the keyed camera in layout+anim); desk words = assets.json desk_words (declared
# words+glint, or decision 'omit' -- see desk_words_plan); render range = render.json
# frame_start/frame_end.
# A feature the spec does not declare gets no assert (Unit 2: no pencil, no dash -> both
# verify_* return None). A feature declared but missing its proof FAILS CLOSED (assert in
# build_unit), it never passes vacuously.
def pencil_rig(anim):
    """The declared pencil rig entry in anim.json, or None. More than one refuses."""
    hits = [r for r in anim.get('rigs') or []
            if 'pencil' in str(r.get('job', '')).lower() or (r.get('asserts') or {}).get('ref')]
    assert len(hits) <= 1, ('more than one pencil rig declared', [r.get('job') for r in hits])
    return hits[0] if hits else None


def _finite_number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def pencil_ref_problems(ref):
    """Shape problems in a declared pencil reference (asserts.ref file), [] when usable.
    Evidence must be non-empty (REV-U2-BUILDER-VERIFY-GEN): frames={} once passed
    verify_pencil vacuously with draw/other/reveal all 0.0. Pure, so the builder fails
    closed on an empty/malformed proof BEFORE any scene lookup."""
    if not isinstance(ref, dict):
        return ['pencil reference is not an object']
    probs = []
    for k in ('pencil', 'tilt_child', 'stroke'):
        if not (isinstance(ref.get(k), str) and ref[k]):
            probs.append('pencil reference %s is not a name' % k)
    if not _finite_number(ref.get('eraser_local_z')):
        probs.append('pencil reference eraser_local_z is not a finite number')
    A = ref.get('asserts')
    if not isinstance(A, dict):
        probs.append('pencil reference asserts is not an object')
        A = {}
    df = A.get('drawing_frames')
    if not (isinstance(df, (list, tuple)) and len(df) == 2
            and all(isinstance(x, int) and not isinstance(x, bool) for x in df)
            and df[0] <= df[1]):
        probs.append('pencil reference asserts.drawing_frames is not a [start, end] pair')
    for k in ('drawing_px', 'other_px'):
        if not (_finite_number(A.get(k)) and A[k] >= 0):
            probs.append('pencil reference asserts.%s is not a finite tolerance' % k)
    frames = ref.get('frames')
    if not (isinstance(frames, dict) and frames):
        probs.append('pencil reference frames is not a non-empty object')
        return probs
    for fs, r in frames.items():
        try:
            int(fs)
        except (TypeError, ValueError):
            probs.append('pencil reference frame key %r is not a frame number' % (fs,))
            continue
        if not isinstance(r, dict):
            probs.append('pencil reference frame %s is not an object' % fs)
            continue
        for k in ('tip', 'eraser'):
            v = r.get(k)
            if not (isinstance(v, (list, tuple)) and len(v) == 3
                    and all(_finite_number(x) for x in v)):
                probs.append('pencil reference frame %s %s is not a 3-number point' % (fs, k))
        if not _finite_number(r.get('reveal')):
            probs.append('pencil reference frame %s reveal is not a finite number' % fs)
    return probs


def dash_entry(assets):
    """The declared ink-dash procedural entry in assets.json, or None. EVERY procedural
    entry is a dash declaration: build_unit L2 builds each one as ink_dash strokes from
    its spec and L4_anim/hide_plan read it via build_unit.dash_spec, whatever kit/spec/job strings it
    carries (a kit typo or renamed spec is built, so it must be verified or fail closed,
    never skipped). More than one refuses; a non-list procedural or non-dict entry is a
    malformed declaration and refuses too."""
    entries = assets.get('procedural') or []
    assert isinstance(entries, list), ('assets.procedural is not a list', type(entries).__name__)
    assert all(isinstance(e, dict) for e in entries), \
        ('assets.procedural entry is not an object', entries)
    assert len(entries) <= 1, ('more than one ink-dash entry declared',
                               [e.get('job') for e in entries])
    return entries[0] if entries else None


def dash_proof_path(entry, n_strokes):
    """Proof file for a declared dash entry: its own 'proof' path when declared, else the
    Unit 1 proof file only when its stroke count is the caller's to match (returns the legacy
    path; build_unit checks the count). None = no proof declared -> fail closed."""
    if entry.get('proof'):
        return entry['proof']
    return LEGACY_DASH_PROOF if n_strokes else None


def desk_words_plan(assets):
    """What build_unit L3_desk_words builds from assets.json desk_words: the declaration
    itself when desk words are declared, None when the unit declares decision 'omit'
    (Unit 2: desk words never shown, proof/desk-words-projection.json -- linking them
    would add picture the reference does not have). Finite decision list: absent =
    declared (Unit 1 words+glint), 'omit' = build nothing; any other decision value
    fails closed. An omit carrying words/glint, or a declaration missing any field L3
    dereferences (library, each word's collection/instancer/root, glint
    instancer/prop/keys), is a malformed declaration and refuses here, in plain Python,
    instead of KeyError inside the Blender session (U2-BUILDER-DESKWORDS-GUARD)."""
    dw = assets.get('desk_words')
    assert isinstance(dw, dict), ('assets.desk_words is not an object', type(dw).__name__)
    decision = dw.get('decision')
    if decision == 'omit':
        assert not dw.get('words'), ('desk_words decision omit but words declared',
                                     sorted(dw['words']))
        assert 'glint' not in dw, 'desk_words decision omit but glint declared'
        return None
    assert decision is None, ('unknown desk_words decision', decision)
    assert isinstance(dw.get('library'), str) and dw['library'], \
        'declared desk_words has no library'
    words = dw.get('words')
    assert isinstance(words, dict) and words, 'declared desk_words has no words'
    for w, v in words.items():
        assert isinstance(v, dict) and all(isinstance(v.get(k), str) and v[k]
                                           for k in ('collection', 'instancer', 'root')), \
            ('desk word missing collection/instancer/root', w)
    g = dw.get('glint')
    assert isinstance(g, dict), 'declared desk_words has no glint'
    assert g.get('instancer') in [v['instancer'] for v in words.values()], \
        ('desk_words glint instancer is not a declared word instancer', g.get('instancer'))
    assert isinstance(g.get('prop'), str) and g['prop'], 'desk_words glint has no prop'
    assert isinstance(g.get('keys'), list) and g['keys'], 'desk_words glint has no keys'
    return dw


def animated_groups(assets):
    """Sorted names of assets groups build_unit L2_assets overrides (animated non-empty)."""
    return sorted(g for g, v in (assets.get('groups') or {}).items()
                  if isinstance(v, dict) and v.get('animated'))


def animated_root_plan(assets):
    """The declared asset-root override (assets.animated_root), or None.

    One library asset whose animated collections are parented into each other
    (Unit 2: Printed surfaces objects parent to Assignment/Card/... in the
    02.xx collections) must be overridden ONCE at its root collection, the
    documented library-override hierarchy (Blender 4.3 manual, Library
    Overrides; dictionary precedent in asset_place.override_rigged).
    Overriding each interdependent collection separately makes Blender create
    a second editable override of every shared ancestor: GEN build 08:02
    Dec 25 2026 died in L4_anim, 2 editable 'Assignment | canoe' (02.01
    override + Printed surfaces override pulling its parent chain), and the
    printed children would have followed the unkeyed duplicate. A declared
    root must name exactly the animated groups, both ways, and a collection
    that is not itself a group collection; anything else fails closed here,
    in plain Python, instead of duplicating objects inside Blender."""
    root = assets.get('animated_root')
    if root is None:
        return None
    assert isinstance(root, dict), ('assets.animated_root is not an object',
                                    type(root).__name__)
    assert isinstance(root.get('collection'), str) and root['collection'], \
        'declared animated_root has no collection'
    groups = root.get('groups')
    assert isinstance(groups, list) and groups and \
        all(isinstance(g, str) and g for g in groups), \
        ('declared animated_root groups is not a non-empty name list', groups)
    assert len(groups) == len(set(groups)), \
        ('declared animated_root groups duplicated', groups)
    want = animated_groups(assets)
    assert set(groups) == set(want), \
        ('animated_root groups != animated groups: missing %s extra %s'
         % (sorted(set(want) - set(groups)), sorted(set(groups) - set(want))))
    colls = [v.get('collection') for v in (assets.get('groups') or {}).values()
             if isinstance(v, dict)]
    assert root['collection'] not in colls, \
        ('animated_root collection is also a group collection', root['collection'])
    return root


def owner_resolution_problems(assets, layout, owners):
    """Problems ([] = pass) in how anim owners resolve to editable objects.

    Model of build_unit L2_assets + Blender override_hierarchy_create: each
    override hierarchy (the declared animated_root once, else each animated
    group separately) creates editable copies of its members AND of every
    layout ancestor of a member (dependencies are overridden with the
    hierarchy; measured 08:02 Dec 25 2026, see animated_root_plan). Every
    owner that is a member of an animated group must resolve to exactly one
    editable copy, or L4_anim local_obj dies (or worse, keys one copy while
    children follow the other). Owners outside the animated groups
    (dictionary, camera, static set) resolve through their own paths and are
    not claimed here. Empty owner evidence is a problem, never a pass."""
    owners = sorted(set(owners or []))
    if not owners:
        return ['owner resolution: no owners given (empty evidence)']
    groups = assets.get('groups') or {}
    try:
        root = animated_root_plan(assets)
    except AssertionError as e:
        return ['animated_root declaration: %s' % (e,)]
    if root is not None:
        hierarchies = [(root['collection'],
                        set().union(*[set(groups[g].get('members') or [])
                                      for g in root['groups']]))]
    else:
        hierarchies = [(g, set(groups[g].get('members') or []))
                       for g in animated_groups(assets)]
    animated_members = set().union(*[set(groups[g].get('members') or [])
                                     for g in animated_groups(assets)]) \
        if animated_groups(assets) else set()
    objs = layout.get('objects') or {}
    probs, copies = [], {}
    for label, members in hierarchies:
        pulled = set(members)
        for m in members:
            seen, x = {m}, m
            while (objs.get(x) or {}).get('parent'):
                x = objs[x]['parent']
                if x in seen:
                    probs.append('layout parent cycle at %r' % x)
                    break
                seen.add(x)
                pulled.add(x)
        for o in pulled:
            copies.setdefault(o, []).append(label)
    for o in owners:
        if o in animated_members and len(copies.get(o, [])) != 1:
            probs.append('owner %r resolves to %d editable objects %s'
                         % (o, len(copies.get(o, [])), copies.get(o, [])))
    return probs


def _assets_members(assets):
    members = []
    for v in (assets.get('groups') or {}).values():
        if isinstance(v, dict):
            members.extend(v.get('members') or [])
    return members


def spec_contract_census(assets, layout):
    """The library census the spec contract requires assets.library to hold:
    every assets-group member object, and every material those members use
    in layout. The extraction session must produce exactly this (its own
    assert); kit/blend_census.census reads what the file actually holds."""
    objs = layout.get('objects') or {}
    mats = []
    for n in _assets_members(assets):
        for m in (objs.get(n) or {}).get('materials') or []:
            if m not in mats:
                mats.append(m)
    return dict(objects=_assets_members(assets), materials=mats)


def channel_owner_census_problems(channels, assets, layout, census):
    """Problems ([] = pass): every channel owner that must come from
    assets.library resolves to exactly one ID in census (kit/blend_census
    on the real file, or spec_contract_census for the contract).

    Scope, finite: OBJECT/DATA/SHAPE_KEY owners that are assets-group
    members, and MATERIAL owners whose layout users are non-empty and all
    assets-group members -- those IDs can only enter the shot by linking
    assets.library, so build_unit L4_anim _static_source / L5_look assert
    exactly one of each in bpy.data (GEN 08:33 Dec 25 2026 died on
    'Size | smaller' x0: extraction had replaced it on its only user
    Ink | smaller with the shared axis material, orphaning it; the
    smaller/larger glow, INVENTORY U2-77/U2-81, is keyed on that material,
    whose rest colour already is the axis colour). Owners resolving
    through other libraries or built by the builder (workshop set,
    dictionary, desk words, camera rig) are not claimed here. Empty
    channels/census, a malformed channel, or an unknown owner_kind is a
    problem, never a pass."""
    if not channels:
        return ['owner census: no channels given (empty evidence)']
    if not isinstance(census, dict) or not census.get('objects') \
            or not census.get('materials'):
        return ['owner census: census missing/empty (empty evidence)']
    members = set(_assets_members(assets))
    if not members:
        return ['owner census: assets declares no group members']
    objs = layout.get('objects') or {}
    users = {}
    for n, o in objs.items():
        for m in (o or {}).get('materials') or []:
            users.setdefault(m, []).append(n)
    probs, seen = [], set()
    for ch in channels:
        if not isinstance(ch, dict):
            probs.append('owner census: channel is not an object: %r' % (ch,))
            continue
        owner, kind = ch.get('owner'), ch.get('owner_kind')
        if not isinstance(owner, str) or not owner:
            probs.append('owner census: channel owner is not a name: %r' % (owner,))
            continue
        if (kind, owner) in seen:
            continue
        seen.add((kind, owner))
        if kind == 'MATERIAL':
            us = users.get(owner) or []
            if not us or not all(u in members for u in us):
                continue
            n = list(census['materials']).count(owner)
            if n != 1:
                probs.append('material owner %r resolves to %d materials in '
                             'assets.library census (users %s)'
                             % (owner, n, us))
        elif kind in ('OBJECT', 'DATA', 'SHAPE_KEY'):
            if owner not in members:
                continue
            n = list(census['objects']).count(owner)
            if n != 1:
                probs.append('%s owner %r resolves to %d objects in '
                             'assets.library census' % (kind, owner, n))
        else:
            probs.append('owner census: unknown owner_kind %r for owner %r'
                         % (kind, owner))
    return probs


def quantile_frames(start, end):
    """Proof/listing frames for a unit with no declared reference frames: range quantiles."""
    return sorted({start + round(q * (end - start)) for q in (0.0, 0.25, 0.5, 0.75, 1.0)})


def proof_frames(render, anim=None):
    """Composition proof frames from the spec: a unit declaring the pencil rig keeps the
    reference-dump frames its proof was approved at (Unit 1, exact, outside the drawing
    span); any other unit proves at its own render-range quantiles."""
    start, end = render['frame_start'], render['frame_end']
    if anim is not None and pencil_rig(anim):
        frames = [f for f in PROOF_FRAMES if start <= f <= end]
        assert frames, ('pencil unit proof frames outside render range', start, end)
        return frames
    return quantile_frames(start, end)


def hide_frames(render, anim=None):
    """Render-visibility listing frames, same derivation as proof_frames (Unit 1 exact)."""
    start, end = render['frame_start'], render['frame_end']
    if anim is not None and pencil_rig(anim):
        frames = [f for f in HIDE_FRAMES if start <= f <= end]
        assert frames, ('pencil unit hide frames outside render range', start, end)
        return frames
    return quantile_frames(start, end)


# ------------------------------------------------------------------ composition
def composition_names(layout):
    """Objects the composition assert compares: everything but the camera, objects in a
    'replaced:*' group (superseded by a procedural build, e.g. Unit 1's dash objects) and the
    rig-flagged roots (those have their own asserts; their descendants stay in)."""
    return [n for n, o in layout['objects'].items() if o['type'] != 'CAMERA'
            and not str(o.get('group', '')).startswith('replaced:') and not o.get('rig')]


def composition_aliases(assets, sets):
    """Spec object -> built object that plays it (desk-word roots and rigid-mover roots are
    instancer empties). Units declaring neither (Unit 2) get no aliases."""
    alias = {v['root']: v['instancer']
             for v in (assets.get('desk_words') or {}).get('words', {}).values()}
    movers = (sets.get('groups') or {}).get('rigid_movers') or {}
    for v in (movers.values() if isinstance(movers, dict) else movers):
        alias[v['members'][0]] = 'Instance | ' + v['members'][0]
    return alias


def composition_targets(layout, anim, f, names):
    """Expected evaluated world matrix per object at frame f (spec_eval.composition_expected)."""
    return E.composition_expected(layout, anim, f, names)


def composition_intended(layout, n, f, declared=None):
    """Reference differences that are intended fixes, from the spec's declared list when given
    (entries {objects: [...], from_frame: f} or {objects: [...], frames: [a, b]}; a parent in
    the list covers its children). Without a declared list, the one legacy case: U1-ARC-SIGN,
    the sign holds full size from f1124 (Hadi's never-disappears rule) instead of shrinking
    away in FIX1 -- only when that sign is in this unit's layout at all (Unit 2: never)."""
    objs = layout['objects']
    if declared is not None:
        for e in declared:
            names = set(e.get('objects') or [])
            if n not in names and objs.get(n, {}).get('parent') not in names:
                continue
            if 'frames' in e:
                return e['frames'][0] <= f <= e['frames'][1]
            return f >= e.get('from_frame', 0)
        return False
    if 'B007 | On the back bench' not in objs:
        return False
    return f >= 1124 and (n == 'B007 | On the back bench' or objs.get(n, {}).get('parent') in (
        'B007 | On the back bench', 'Models | base', 'Models | panel', 'Models | body'))


def rig_drawing_span(pencil_ref):
    """Span where the pencil rig intentionally differs from FIX1 (tip on the ink)."""
    return tuple(pencil_ref['asserts']['drawing_frames'])


# ------------------------------------------------------------------ camera
def camera_rig_objects(rig):
    """Every object kit/rigs.camera_dolly_rig creates, with its base render visibility. rigs.camera_dolly_rig names
    its objects from this function, so the declaration and the build cannot drift apart."""
    ctrl = rig.get('controller', 'Camera rig | controller')
    base = ctrl.split('|')[0].strip()
    return {ctrl: dict(kind='controller', hide_render=False),
            base + ' | camera rail': dict(kind='rail', hide_render=True),
            base + ' | aim rail': dict(kind='rail', hide_render=True),
            base + ' | aim': dict(kind='aim', hide_render=False)}


def rig_helpers(camera_spec):
    """Build-made objects that never render (permanently hide_render, never keyed): part of the
    expected listing. A keyed camera (no rig declared) makes no helpers."""
    if not camera_spec.get('rig'):
        return set()
    return {n for n, o in camera_rig_objects(camera_spec['rig']).items() if o['hide_render']}


def camera_expected(camera_spec, layout, anim, f):
    """Expected camera world matrix at f from the spec's own declaration: the dolly rig matrix
    when a rig is declared, else the keyed camera composed from layout+anim."""
    if camera_spec.get('rig'):
        return E.camera_rig_matrix(camera_spec, f)
    cn = camera_spec['object']
    return E.world_matrices(layout, anim, f, [cn])[cn]


def camera_rotation_err(A, B):
    """Angle (rad) between the rotations of two 4x4 world matrices. Column-normalised
    first (rotation only; scale is not this check's claim). atan2(|skew|/2, (trace-1)/2)
    of the relative rotation, accurate at small angles where acos(trace) is not.
    Both parts must first BE rotations -- column-normalised orthonormal (CAM_ORTHO_TOL)
    with det > 0 -- or the result is inf: the skew/trace angle of a reflected matrix
    (det -1, mirrored camera from a negative-scale parent) is exactly 0.0, so without
    this gate a mirrored camera at the same position passed (REV-U2-VERIFY-CAM-ROT).
    Non-finite or degenerate input -> inf likewise, so the assert fails closed (a
    Track To pole producing a non-finite matrix must never pass)."""
    import numpy as np
    A, B = np.asarray(A, float), np.asarray(B, float)
    if A.shape != (4, 4) or B.shape != (4, 4) or not (np.isfinite(A).all() and np.isfinite(B).all()):
        return math.inf
    def rot(M):
        R = M[:3, :3].copy()
        n = np.linalg.norm(R, axis=0)
        if (n <= 0).any():
            return None
        R = R / n
        if np.abs(R.T @ R - np.eye(3)).max() > CAM_ORTHO_TOL or np.linalg.det(R) <= 0:
            return None
        return R
    Ra, Rb = rot(A), rot(B)
    if Ra is None or Rb is None:
        return math.inf
    R = Ra.T @ Rb
    skew = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]) / 2.0
    return float(math.atan2(np.linalg.norm(skew), (np.trace(R) - 1.0) / 2.0))


def assert_camera_matrix(A, B, frame):
    """GEN verify camera assert, every frame: built matrix A vs spec mirror B.
    Position (CAM_POS_TOL) AND rotation (CAM_ROT_TOL) -- position alone cannot see an
    aim-rail / remap / Damped Track rotation mismatch (REV-U2-CAM-RIG flag).
    Returns (pos_err, rot_err)."""
    import numpy as np
    A, B = np.asarray(A, float), np.asarray(B, float)
    pos = float(np.abs(A[:3, 3] - B[:3, 3]).max()) if A.shape == B.shape == (4, 4) else math.inf
    if not math.isfinite(pos):
        pos = math.inf
    rot = camera_rotation_err(A, B)
    assert pos < CAM_POS_TOL, 'camera position off %.2e at f%d' % (pos, frame)
    assert rot < CAM_ROT_TOL, 'camera rotation off %.2e rad at f%d' % (rot, frame)
    return pos, rot


# ------------------------------------------------------------------ hide_render listing
def hide_listing(plan, helpers, f, carrier=lambda n: n):
    """Names render-hidden at frame f in the built scene: carriers inside their hidden runs + static rig helpers."""
    tab = list(plan['keyed'].items()) + list(plan['driven'].items())
    return {carrier(n) for n, r in tab if E.in_runs(r, f)} | set(helpers)


# ------------------------------------------------------------------ ink-dash strokes
def dash_expectations(ds, proof, L_of=None):
    """{stroke name: {frame: islands}} for verify_dash, from the pure node-group mirror (kit/ink_dash), with each
    stroke's draw-on frames and FIX1 drawn-dash counts at its own start/end as hard consistency asserts.
    L_of(i, st) gives the stroke length (built curve in Blender, proof length in plain Python)."""
    import ink_dash
    out = {}
    for i, st in enumerate(ds['strokes'], 1):
        ref = proof[str(i)]
        L = ref['L'] if L_of is None else L_of(i, st)
        f0, f1 = ref['drawon_frames']
        assert [f0, f1] == [st['reveal_keys'][0][0], st['reveal_keys'][1][0]], ('draw-on frames', st['name'])
        tab = {}
        for f in ink_dash.check_frames(st):
            exp = ink_dash.expected_islands(st, L, f)
            if f <= f0 or f >= f1:  # outside draw-on the reference is FIX1 itself
                fx = ref['dashes_drawn_fix1'][0] if f <= f0 else ref['dashes_drawn_fix1'][-1]
                assert exp == fx, ('mirror disagrees with FIX1', st['name'], f, exp, fx)
            tab[f] = exp
        out[st['name']] = tab
    return out


def dash_reference_islands(proof_path_entry, f):
    """Islands the approved stroke shows at frame f inside draw-on: one tube per started dash of the new even sweep
    (dashes_drawn_new, approved in U1-DASH-METHOD), i.e. ceil(drawn) — equal to FIX1 at both ends."""
    f0, _ = proof_path_entry['drawon_frames']
    x = proof_path_entry['dashes_drawn_new'][f - f0]
    return int(math.ceil(x - 1e-9))


# ------------------------------------------------------------------ every-frame GEN vs FIX1 compare (U1-COMPARE-FAILS)
def dash_first_drawn(ds, proof):
    """{stroke name: first frame its node group outputs geometry} (first frame with >= 1 island, pure mirror).
    Before it the GN output is empty; from it on the depsgraph lists the stroke's evaluated MESH component as an
    instance of the CURVE object (a curve object whose Geometry Nodes output a mesh), so an evaluated dump sees that
    component appear exactly here (Alt 1 f664, Alt 2 f668 in the 01:30 session)."""
    import ink_dash
    out = {}
    for i, st in enumerate(ds['strokes'], 1):
        L = proof[str(i)]['L']
        f0, f1 = st['reveal_keys'][0][0], st['reveal_keys'][1][0]
        out[st['name']] = next((f for f in range(f0, f1 + 1) if ink_dash.expected_islands(st, L, f) > 0), None)
    return out


def pencil_tol_px(pencil_ref, f):
    """Projected tolerance the reviewed U1-PENCIL-PATH method accepts at frame f (pencil-ref asserts, the same
    numbers build_unit.verify_pencil asserts): drawing_px inside the drawing span, other_px elsewhere."""
    A = pencil_ref['asserts']
    return A['drawing_px'] if A['drawing_frames'][0] <= f <= A['drawing_frames'][1] else A['other_px']


def pencil_points(M_tip, M_tilt, eraser_local_z):
    """World points verify_pencil measures on the rigid pencil: the tip (rig root origin) and the eraser end
    (tilt child local z). The pencil is a thin rigid body between them, so every point of it moves by at most the
    larger of the two (rigid motion is affine along the segment)."""
    import numpy as np
    tip = np.asarray(M_tip)[:3, 3]
    er = (np.vstack([np.asarray(M_tilt)[:3], [0, 0, 0, 1]]) @ np.array([0, 0, eraser_local_z, 1.0]))[:3]
    return tip, er
