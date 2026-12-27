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
import os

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
    if not isinstance(v, (int, float)) or isinstance(v, bool):
        return False
    try:
        return math.isfinite(v)
    except OverflowError:      # huge int (10**400): not finite, never a crash
        return False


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
    colls = [v.get('collection') for v in (assets.get('groups') or {}).values()
             if isinstance(v, dict)]
    root = assets.get('animated_root')
    if isinstance(root, dict) and root.get('collection'):
        colls.append(root['collection'])
    return dict(objects=_assets_members(assets), materials=mats,
                collections=colls)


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


# ------------------------------------------------------------------ library placement + fonts
# Declared bounds for the one scale exception placement_problems allows:
# extraction rescales a FONT label's cap height to the style-B size
# (16/20 px; unit2 extract_u2_props LABEL_TARGETS, factor = target /
# measured cap px). Live ratios census/layout: Unit 2 0.640-0.797
# (12 labels), Unit 1 ~1.0 (no differing FONT). A correction beyond
# 2x either way is not a label-size correction -- the label was more
# than twice the standard size, or under half -- it is a wrong scale
# or wrong object, so the exception refuses it by name
# (REV-U2-BUILDER-STATIC-PLACE: zero/negative/x100 passed unbounded).
FONT_LABEL_RESCALE_BOUNDS = (0.5, 2.0)


def _source_role(group, assets):
    """Library role a layout object's group is built from, or None for
    builder-created objects (unit_camera, replaced:* dash strokes)."""
    if group in (assets.get('groups') or {}):
        return 'assets'
    if group == 'static_set' or str(group).startswith('rigid_movers:'):
        return 'sets'
    if group == 'rigged_assets:dictionary':
        return 'dictionary'
    if str(group).startswith('desk_words:'):
        return 'desk_words'
    if group == 'unit_camera' or str(group).startswith('replaced:'):
        return None
    return 'unknown'


def _resolve_library_path(filepath, library_path):
    """Absolute path a stored Blender filepath points at: '//' is
    relative to the .blend holding it, anything else is taken as-is."""
    if not isinstance(filepath, str) or not filepath:
        return None
    if filepath.startswith('//'):
        return os.path.normpath(os.path.join(
            os.path.dirname(os.path.abspath(library_path)), filepath[2:]))
    return os.path.normpath(os.path.expanduser(filepath))


def placement_problems(assets, layout, anim, censuses, library_paths,
                       camera_object=None):
    """(problems, counts): every sourced layout object's composition
    placement is derivable from its library census (kit/blend_census
    object_parents), in plain Python before admission.

    Why (U2-BUILDER-STATIC-PLACE, GEN 09:45 Dec 25 2026): verify
    composition failed B001 | LLM / B007 | Google / B007 | Amber spill
    err ~3.5-3.8 at every proof frame -- the only assets members
    parented to static-set objects. Extraction deleted the set copies
    without re-parenting onto the linked set (Unit 1
    session1_extract precedent), so the library held them parentless
    with their small local loc and the shot placed them at the origin.
    Name census passed them; parent census cannot.

    Finite scope: every layout object whose group sources it from a
    linked library (assets groups, static_set, rigid_movers ->
    sets, dictionary, desk_words; unit_camera/replaced:* are
    builder-created). For each: exactly one census entry in its
    library, census parent == layout parent, and a parent sourced
    from another library must be linked from THAT library's file
    (parent_library resolves to it), a same-library parent must be
    local. Basis loc/rot/parentinv == layout (tol 1e-3, measured
    worst 5.4e-4 Unit 1 layout rounding, 0 Unit 2) for assets/sets;
    census parentinv is the raw DNA float[4][4] (column-major memory,
    m[col][row]) while layout mpi is row-major like mathutils Matrix
    rows (spec_eval composes it with numpy @), so the census value is
    transposed before comparing -- never store layout column-major to
    quiet this check (KIT-CHECK-EXPECT-MPI-TRANSPOSE: the 4 re-parented
    Unit 3 objects agree to 0 transposed, 0.002-1.749 untransposed,
    and spec_eval world matches the v6 evaluated dump)
    objects; dictionary/desk-words/rigid-mover basis is rig/instance
    rest, not the composition recipe, so only their parent is
    claimed. Scale == layout x declared label_rescale (default 1)
    where no scale channel/static keys it, agreement within
    COMP_TOL -- the composition verify tolerance this gate protects,
    not the 1e-3 loc/rot rounding tol (REV-U2-BUILDER-LABEL-PLACE:
    census 0.8009 vs declared 0.8 passed at 1e-3 and GEN verify
    would fail at 2e-5; live unkeyed diffs measure 0 Unit 2,
    <=6.9e-7 Unit 1). A FONT label extraction
    rescales to the style-B size (U2-LABEL-SIZES) declares that exact
    factor in layout (label_rescale, within FONT_LABEL_RESCALE_BOUNDS,
    census and layout scale both positive); spec_eval.object_basis
    applies the same declaration, so the composition expectation is
    derivable from census placement + declared rescale. GEN 10:12
    Dec 25 2026: the ratio exception alone let 12 rescaled labels
    pass here while composition expected the pre-rescale scale (6 Ink
    labels err 0.045-0.082 at f2061/f2748, parents at full scale;
    earlier proof frames hid it under shrunk parents). An undeclared
    census ratio, a declared factor the census does not carry, a
    declaration on a non-FONT / scale-keyed / non-assets-sets object,
    and zero/negative/huge factors are problems by name, never the
    exception. Missing/malformed census, paths or entries are
    problems, never a pass. The one parent exception, declared by
    merge (unit3-build/merge_spec_u3.reparent_from_census): a library
    object the library un-parents from the shot camera (census parent
    None, no parent_library) whose layout parent is that camera --
    named by the caller from spec/camera.json (camera_object) and
    required to be the layout's unit_camera object, never any parent
    a caller names -- because GEN re-parents it to the built camera
    (Unit 3: B033/Flash, 2 of 1443 judged). Census None with any
    other layout parent, a census parent set to a different object,
    and a malformed/non-camera camera_object all fail by name; the
    object's basis is still judged against the census."""
    probs, counts = [], {}
    objs = (layout or {}).get('objects')
    if not isinstance(objs, dict) or not objs:
        return ['placement: layout.objects missing/empty (empty evidence)'], counts
    if not isinstance(censuses, dict) or not isinstance(library_paths, dict):
        return ['placement: censuses/library_paths missing (empty evidence)'], counts
    keyed = {}
    for c in (anim or {}).get('channels') or []:
        if isinstance(c, dict) and c.get('owner_kind') == 'OBJECT':
            keyed.setdefault(c.get('owner'), set()).add(c.get('path'))
    for c in (anim or {}).get('static') or []:
        if isinstance(c, dict) and c.get('owner_kind') == 'OBJECT':
            keyed.setdefault(c.get('owner'), set()).add(c.get('path'))
    entries = {}
    for role, census in censuses.items():
        if census is None:
            continue
        rows = census.get('object_parents') if isinstance(census, dict) else None
        if not isinstance(rows, list):
            probs.append('placement: %s census has no object_parents '
                         '(empty evidence)' % role)
            rows = []
        by_name = {}
        for r in rows:
            if not isinstance(r, dict) or not isinstance(r.get('name'), str):
                probs.append('placement: %s census entry malformed: %r'
                             % (role, r))
                continue
            by_name.setdefault(r['name'], []).append(r)
        entries[role] = by_name
    cam_entry = objs.get(camera_object) \
        if isinstance(camera_object, str) else None
    cam_ok = isinstance(camera_object, str) and bool(camera_object) \
        and isinstance(cam_entry, dict) \
        and cam_entry.get('group') == 'unit_camera'
    if camera_object is not None and not cam_ok:
        probs.append('placement: camera_object %r is not the shot '
                     'camera (layout group unit_camera); no '
                     'camera-parent exception applied' % (camera_object,))
    real_paths = {role: os.path.realpath(p)
                  for role, p in library_paths.items()
                  if isinstance(p, str) and p}
    for n, o in objs.items():
        if not isinstance(o, dict):
            probs.append('placement %r layout entry is not an object' % n)
            continue
        role = _source_role(o.get('group'), assets or {})
        if role is None:
            if 'label_rescale' in o:
                probs.append('placement %r label_rescale %r declared on a '
                             'builder-created object (group %r), no census '
                             'placement to derive it from'
                             % (n, o.get('label_rescale'), o.get('group')))
            continue
        counts['placement'] = counts.get('placement', 0) + 1
        if role == 'unknown':
            probs.append('placement %r group %r has no census coverage'
                         % (n, o.get('group')))
            continue
        if role not in entries:
            probs.append('placement %r: no %s census (empty evidence)'
                         % (n, role))
            continue
        hits = entries[role].get(n) or []
        if len(hits) != 1:
            probs.append('placement %r resolves to %d census entries in '
                         '%s library' % (n, len(hits), role))
            continue
        e = hits[0]
        cam_exc = cam_ok and e.get('parent') is None \
            and o.get('parent') == camera_object \
            and not e.get('parent_library')
        if e.get('parent') != o.get('parent') and not cam_exc:
            probs.append('placement %r census parent %r != layout parent '
                         '%r (%s library)' % (n, e.get('parent'),
                                              o.get('parent'), role))
            continue
        if cam_exc:
            counts['camera_parent_exception'] = \
                counts.get('camera_parent_exception', 0) + 1
        parent = o.get('parent')
        if parent and not cam_exc:
            parent_entry = objs.get(parent) \
                if isinstance(parent, str) else None
            prole = _source_role(
                parent_entry.get('group')
                if isinstance(parent_entry, dict) else None,
                assets or {})
            plib = e.get('parent_library')
            if prole == role:
                if plib:
                    probs.append('placement %r parent %r linked from %r, '
                                 'not local to %s library'
                                 % (n, parent, plib, role))
            elif prole in real_paths:
                got = _resolve_library_path(plib, library_paths.get(role) or '')
                if not plib or os.path.realpath(got or '') != real_paths[prole]:
                    probs.append('placement %r parent %r must link from %s '
                                 'library %r, census says %r'
                                 % (n, parent, prole,
                                    library_paths.get(prole), plib))
            else:
                probs.append('placement %r parent %r group %r has no '
                             'library coverage' % (n, parent,
                                                   parent_entry.get('group')
                                                   if isinstance(
                                                       parent_entry, dict)
                                                   else None))
        if role not in ('assets', 'sets'):
            if 'label_rescale' in o:
                probs.append('placement %r label_rescale %r declared on a '
                             '%s object; only assets/sets basis is claimed '
                             'against the census'
                             % (n, o.get('label_rescale'), role))
            continue
        for field, key, path in (('loc', 'loc', 'location'),
                                 ('rot', 'rot_euler', 'rotation_euler')):
            if path in keyed.get(n, ()):
                continue
            v, want = e.get(field), o.get(key)
            if not (isinstance(v, list) and len(v) == 3
                    and isinstance(want, list) and len(want) == 3
                    and all(_finite_number(x) for x in v + want)):
                probs.append('placement %r census %s malformed: %r'
                             % (n, field, v))
            elif max(abs(a - b) for a, b in zip(v, want)) > 1e-3:
                probs.append('placement %r census %s %r != layout %r'
                             % (n, field, v, want))
        mpi, want_mpi = e.get('parentinv'), o.get('mpi')
        flat = [x for row in want_mpi for x in row] \
            if isinstance(want_mpi, list) and len(want_mpi) == 4 \
            and all(isinstance(r, list) and len(r) == 4 for r in want_mpi) \
            else None
        if not (isinstance(mpi, list) and len(mpi) == 16 and flat
                and all(_finite_number(x) for x in mpi + flat)):
            probs.append('placement %r census parentinv malformed' % n)
        elif max(abs(mpi[c * 4 + r] - want_mpi[r][c])
                 for r in range(4) for c in range(4)) > 1e-3:
            # census parentinv[c*4+r] is m[col][row] (column-major DNA);
            # layout mpi[r][c] is row-major. Comparing the two flats
            # untransposed failed the 4 correct re-parented Unit 3
            # objects and passed a column-major-stored layout.
            probs.append('placement %r census parentinv != layout mpi' % n)
        declared = o.get('label_rescale')
        if 'label_rescale' in o:
            lo, hi = FONT_LABEL_RESCALE_BOUNDS
            if not _finite_number(declared) or not lo <= declared <= hi:
                probs.append('placement %r label_rescale %r malformed or '
                             'outside declared bounds %r'
                             % (n, declared, FONT_LABEL_RESCALE_BOUNDS))
                declared = None
            elif o.get('type') != 'FONT':
                probs.append('placement %r label_rescale %r declared on a '
                             'non-FONT object (type %r)'
                             % (n, declared, o.get('type')))
                declared = None
            elif 'scale' in keyed.get(n, ()):
                probs.append('placement %r label_rescale %r declared but '
                             'scale is keyed/static (builder writes keyed '
                             'scale absolute, library rest scale never '
                             'reaches the shot)' % (n, declared))
                declared = None
            else:
                counts['label_rescale'] = counts.get('label_rescale', 0) + 1
        if 'scale' not in keyed.get(n, ()):
            v, want = e.get('size'), o.get('scale')
            if not (isinstance(v, list) and len(v) == 3
                    and isinstance(want, list) and len(want) == 3
                    and all(_finite_number(x) for x in v + want)):
                probs.append('placement %r census size malformed: %r'
                             % (n, v))
            else:
                factor = declared if declared is not None else 1.0
                expect = [b * factor for b in want]
                if max(abs(a - b) for a, b in zip(v, expect)) > COMP_TOL:
                    ratios = [a / b for a, b in zip(v, want) if b]
                    probs.append(
                        'placement %r census size %r != layout scale %r x '
                        'declared label_rescale %r within COMP_TOL %r '
                        '(census ratio %r; an extraction label rescale '
                        'must be declared in layout or composition '
                        'expects the pre-rescale scale)'
                        % (n, v, want, declared, COMP_TOL, ratios))
                elif declared is not None and not (
                        all(a > 0 for a in v) and all(b > 0 for b in want)):
                    probs.append('placement %r label_rescale %r with '
                                 'non-positive census/layout scale %r/%r'
                                 % (n, declared, v, want))
    if not counts.get('placement'):
        probs.append('placement: no sourced layout objects (empty evidence)')
    return probs, counts


def font_problems(censuses, library_paths, fontless=()):
    """(problems, counts): every VFont in every linked library resolves
    to an existing file ('<builtin>' excepted; packed data does not
    excuse a dangling filepath -- Blender still tries to pack/save
    through it). GEN 09:45 Dec 25 2026: Oswald did not resolve,
    extraction had set font filepaths relative to the open FIX1 file
    so save remapped them to a missing unit2-ravi-v1 path. Evidence
    is per library, never aggregate (REV-U2-BUILDER-STATIC-PLACE: a
    None census and an empty fonts list for one library passed while
    other libraries supplied fonts): every declared library (a role
    in censuses or library_paths) must have a census, a path and a
    non-empty fonts list, each missing piece a problem naming that
    library. The one exception is a library explicitly declared
    fontless (fontless=roles): its fonts list may be empty; a
    missing census or path is still a problem. No live library is
    fontless (every linked .blend carries at least Bfont Regular)."""
    probs, counts = [], {}
    if not isinstance(censuses, dict) or not censuses \
            or not isinstance(library_paths, dict) or not library_paths:
        return ['fonts: censuses/library_paths missing (empty evidence)'], counts
    declared_fontless = fontless
    try:
        fontless = set(fontless or ())
    except TypeError:
        fontless = None
    if fontless is None or isinstance(declared_fontless, (str, bytes)) \
            or not all(isinstance(r, str) for r in fontless):
        return ['fonts: fontless declaration malformed: %r'
                % (declared_fontless,)], counts
    for role in sorted(set(censuses) | set(library_paths), key=repr):
        if role not in censuses:
            probs.append('fonts: %s library declared in library_paths '
                         'has no census (empty evidence)' % role)
            continue
        census = censuses[role]
        if census is None:
            probs.append('fonts: %s census missing/None '
                         '(empty evidence)' % role)
            continue
        path = library_paths.get(role)
        if not isinstance(path, str) or not path:
            probs.append('fonts: no library path for %s census' % role)
            continue
        fonts = census.get('fonts') if isinstance(census, dict) else None
        if not isinstance(fonts, list):
            probs.append('fonts: %s census has no fonts list '
                         '(empty evidence)' % role)
            continue
        if not fonts:
            if role in fontless:
                counts['fontless'] = counts.get('fontless', 0) + 1
            else:
                probs.append('fonts: %s census fonts list is empty and '
                             'the library is not declared fontless '
                             '(empty evidence)' % role)
            continue
        for f in fonts:
            counts['fonts'] = counts.get('fonts', 0) + 1
            if not isinstance(f, dict) or not isinstance(f.get('name'), str) \
                    or not isinstance(f.get('filepath'), str):
                probs.append('fonts: %s census font entry malformed: %r'
                             % (role, f))
                continue
            if f['filepath'] == '<builtin>':
                continue
            got = _resolve_library_path(f['filepath'], path)
            if not got or not os.path.isfile(got):
                probs.append('fonts: %s library font %r filepath %r does '
                             'not resolve to an existing file (%r)'
                             % (role, f['name'], f['filepath'], got))
    if not counts.get('fonts') and not counts.get('fontless'):
        probs.append('fonts: no fonts in any census (empty evidence)')
    return probs, counts



# ------------------------------------------------------------------ builder name resolution
def builder_resolution(layers, censuses):
    """(problems, counts): every name kit/build_unit.py resolves, gated in
    plain Python against the real library censuses (kit/blend_census)
    BEFORE a Blender session is admitted.

    Why: GEN admissions died one name class at a time -- duplicate
    editable owner (08:02), static material owner x0 (08:33), hide
    carrier x0 (08:48, 'B006 | next step': a Unit 1 leftover classified
    static_set but in no library the builder links; its always-visible
    siblings 'B001 | LLM' / 'B007 | Google' would have failed composition
    verify later). Each gate covered only the class that had just died.
    This gate enumerates the builder's resolution call sites as a finite
    class list; a name in a class with no census coverage, a missing
    census for a declared library, or an empty class for a declared
    feature is a problem, never a pass. Declared-but-missing is the
    same hole one level up (REV-U2-BUILDER-HIDE-CARRIER, Dec 25 2026):
    removing sets.library.collection, dictionary_rig.control_object,
    camera.object, dash parent/material or a rigid mover's collection
    silently dropped that class (the builder then KeyErrors in
    Blender), a non-dict look param was dropped, and look owner None
    crashed sorted(). Every name build_unit dereferences is therefore
    required by name here: declared feature + missing/malformed name
    = a named problem, never fewer counted names, never a crash.

    Finite classes (build_unit layer -> names):
      sets_collection   L1 link_static_set collection in sets census
      rigid_movers      L1 mover collection + root in sets census
                        (instancer empty is created)
      dictionary        L1 rigged collection, control object and members
                        in dictionary census
      assets_groups     L2 group collections + animated_root collection
                        and every member in assets census
      desk_words        L3 word collections in desk-words census, roots
                        in layout, glint instancer among the created
                        instancers (omit decision = no class)
      dash              L2 procedural parent (editable), material
                        (exactly once across censuses), replaces in
                        layout (strokes are created)
      anim_owners       L4 channel/static owners not skipped (rig
                        actions, dash replaces, replaced_by): mover
                        roots and camera by declaration, MATERIAL
                        exactly once across censuses, keyed owners
                        editable exactly once, static owners editable
                        or linked exactly once (_static_source)
      look_owners       L5 material owners exactly once across censuses
      hide_carriers     L4b keyed + driven carriers editable exactly once
      fade_names        L5b control + members editable exactly once
                        (children_recursive = layout descendants)
      pencil_names      L6b/verify pencil, tilt_child, stroke editable
      camera_names      L6 camera + rig objects are created (declared)
      arrow_built       L2c arrow/leader rig objects are created by the arrow
                        layer (layers['arrow_built'], from arrow_layer.arrow_names
                        + leader_rig.leader_object_names): anim owners and hide
                        carriers naming them resolve editable exactly once
      composition_names verify: every layout object is built -- its
                        group maps to a census (assets groups, static_set
                        -> sets, dictionary -> dictionary, rigid_movers
                        -> sets, desk_words -> desk-words), replaced:*
                        is played by dash strokes, unit_camera created;
                        any other group has no census coverage
      layout_parents    every layout parent is itself a layout object
      sound_srcs        L7 strip srcs in the caller's existing-files set

    Editable model: animated assets hierarchies (declared animated_root
    once, else per group; members + layout ancestors, as
    owner_resolution_problems), dictionary members (override), created
    instancers / dash strokes / camera rig objects. Static assets
    groups are linked only; the static set is linked only unless the
    hide spec presence-keys a member, when L1 overrides its hierarchy
    and that member is editable exactly once (U4 CRT shell).

    layers: assets, sets, layout, anim, look, camera, hide_plan (the
    spec_eval.hide_plan result or None), fades, dictionary_rig, dash,
    pencil_ref, sound, sound_files (set of srcs known to exist),
    arrow_built (names the arrow layer creates, or absent/empty).
    censuses: {'assets','sets','dictionary','desk_words'} -> census
    dict or None."""
    probs, counts = [], {}

    def layer_dict(name):
        v = (layers or {}).get(name)
        if v is None:
            return {}
        if not isinstance(v, dict):
            probs.append('builder resolution: %s layer is not an object: %r'
                         % (name, v))
            return {}
        return v

    assets = layer_dict('assets')
    sets = layer_dict('sets')
    layout = layer_dict('layout')
    anim = layer_dict('anim')
    look = layer_dict('look')
    cam = layer_dict('camera')
    objs = layout.get('objects')
    if not isinstance(objs, dict):
        if objs is not None:
            probs.append('composition_names: layout.objects is not an '
                         'object: %r' % (objs,))
        objs = {}
    objs = dict(objs)
    for n, o in list(objs.items()):
        if not isinstance(o, dict):
            probs.append('composition_names %r layout entry is not an '
                         'object: %r' % (n, o))
            objs[n] = {}

    def census(role):
        c = (censuses or {}).get(role)
        if not isinstance(c, dict) or not c.get('objects'):
            probs.append('builder resolution: no %s census (empty evidence)' % role)
            return dict(objects=[], materials=[], collections=[])
        return c

    def once(cls, name, names, where):
        counts[cls] = counts.get(cls, 0) + 1
        n = list(names).count(name)
        if n != 1:
            probs.append('%s %r resolves to %d in %s' % (cls, name, n, where))
        return n == 1

    def req_name(cls, where, value):
        """A name build_unit dereferences, required by name: missing or
        not a non-empty string is a named problem (counted, so the class
        cannot silently shrink), never a dropped class or a crash."""
        if not isinstance(value, str) or not value.strip():
            counts[cls] = counts.get(cls, 0) + 1
            probs.append('%s: %s missing or not a non-empty string: %r'
                         % (cls, where, value))
            return None
        return value

    def members_of(cls, where, v):
        m = v.get('members') if isinstance(v, dict) else None
        if not isinstance(m, list):
            probs.append('%s: %s members missing or not a list: %r'
                         % (cls, where, m))
            return []
        return m

    # KIT-SETS-OPTIONAL-2: declared-absent set (library null +
    # library_reason, no rigid movers -- build_unit.set_library's shape)
    # links no set library, so no sets census is evidence it owes.
    _sg = sets.get('groups') if isinstance(sets.get('groups'), dict) else {}
    no_set = (sets.get('library', 'missing') is None
              and isinstance(sets.get('library_reason'), str)
              and bool(sets['library_reason'].strip())
              and not _sg.get('rigid_movers'))
    ca = census('assets')
    cs = (dict(objects=[], materials=[], collections=[])
          if sets.get('library', 'missing') is None else census('sets'))
    groups = assets.get('groups')
    if not isinstance(groups, dict):
        probs.append('assets_groups: assets.groups missing or not an '
                     'object: %r' % (groups,))
        groups = {}
    set_groups = sets.get('groups')
    if not isinstance(set_groups, dict):
        probs.append('sets_collection: sets.groups missing or not an '
                     'object: %r' % (set_groups,))
        set_groups = {}
    # build_unit L1 dereferences both containers unconditionally
    rigid_movers = set_groups.get('rigid_movers')
    if not isinstance(rigid_movers, dict):
        probs.append('rigid_movers: sets.groups.rigid_movers missing or '
                     'not an object: %r' % (rigid_movers,))
        rigid_movers = {}
    rigged_assets = set_groups.get('rigged_assets')
    if not isinstance(rigged_assets, dict):
        probs.append('dictionary: sets.groups.rigged_assets missing or '
                     'not an object: %r' % (rigged_assets,))
        rigged_assets = {}
    movers = {}          # layout root -> created instancer name
    for g, v in rigid_movers.items():
        m = v.get('members') if isinstance(v, dict) else None
        if isinstance(m, list) and m and isinstance(m[0], str) and m[0]:
            movers[m[0]] = 'Instance | ' + m[0]
    dw = None
    try:
        dw = desk_words_plan(assets)
    except Exception as e:
        probs.append('desk_words declaration: %s' % (e,))
    if dw:
        for v in dw['words'].values():
            movers[v['root']] = v['instancer']
    dash = layers.get('dash')
    created = set(movers.values())
    if isinstance(dash, dict):
        strokes = dash.get('strokes')
        if isinstance(strokes, list):
            for st in strokes:
                if isinstance(st, dict) and isinstance(st.get('name'), str) \
                        and st['name']:
                    created.add(st['name'])
                else:
                    probs.append('dash: stroke missing a name (keys %r)'
                                 % (sorted(st) if isinstance(st, dict)
                                    else type(st).__name__,))
    cam_object = cam.get('object')
    if isinstance(cam_object, str) and cam_object.strip():
        created.add(cam_object)
    else:
        cam_object = None
    cam_rig = cam.get('rig')
    if isinstance(cam_rig, dict) and cam_rig:
        try:
            created |= set(camera_rig_objects(cam_rig))
        except Exception as e:
            probs.append('camera_names: camera.rig malformed: %s' % (e,))
    # L2c arrow layer: rig/leader objects it creates (editable, exactly once --
    # a name also created elsewhere counts twice in `editable` below and fails)
    arrow_built = layers.get('arrow_built')
    if arrow_built is not None:
        if not isinstance(arrow_built, (list, tuple, set)) or \
                not all(isinstance(n, str) and n.strip() for n in arrow_built):
            probs.append('arrow_built: not a list of object names: %r'
                         % (arrow_built,))
        else:
            if len(set(arrow_built)) != len(arrow_built):
                probs.append('arrow_built: duplicate built names %s'
                             % sorted({n for n in arrow_built
                                       if list(arrow_built).count(n) > 1})[:8])
            counts['arrow_built'] = len(set(arrow_built))
            clash = sorted(set(arrow_built) & created)
            if clash:
                probs.append('arrow_built: name(s) also created elsewhere %s '
                             '(the shot would hold two objects of one name)'
                             % clash[:8])
            created |= set(arrow_built)

    # editable copies per name (override model, see docstring)
    editable = {}
    try:
        root = animated_root_plan(assets)
    except Exception as e:
        root = None
        probs.append('animated_root declaration: %s' % (e,))

    def group_members(g):
        v = groups.get(g)
        m = v.get('members') if isinstance(v, dict) else None
        return set(m) if isinstance(m, list) else set()

    if root is not None:
        hierarchies = [set().union(*[group_members(g)
                                      for g in root['groups']])] \
            if root['groups'] else [set()]
    else:
        try:
            hierarchies = [group_members(g) for g in animated_groups(assets)]
        except Exception as e:
            probs.append('assets_groups: animated groups malformed: %s' % (e,))
            hierarchies = []
    for members in hierarchies:
        pulled = set(members)
        for m in members:
            seen, x = {m}, m
            while (objs.get(x) or {}).get('parent'):
                x = objs[x]['parent']
                if x in seen:
                    break
                seen.add(x)
                pulled.add(x)
        for n in pulled:
            editable[n] = editable.get(n, 0) + 1
    dict_members = []
    for g, v in rigged_assets.items():
        dict_members += members_of('dictionary',
                                   'rigged_assets %r' % g, v)
    for n in dict_members:
        editable[n] = editable.get(n, 0) + 1
    for n in created:
        editable[n] = editable.get(n, 0) + 1

    def editable_once(cls, name):
        counts[cls] = counts.get(cls, 0) + 1
        n = editable.get(name, 0)
        if n != 1:
            probs.append('%s %r resolves to %d editable objects'
                         % (cls, name, n))

    all_objects = list(ca['objects']) + list(cs['objects'])
    all_materials = list(ca['materials']) + list(cs['materials'])
    cd = ck = None
    if dict_members or rigged_assets or layers.get('dictionary_rig'):
        cd = census('dictionary')
        all_objects += list(cd['objects'])
        all_materials += list(cd['materials'])
    if dw:
        ck = census('desk_words')
        all_objects += list(ck['objects'])
        all_materials += list(ck['materials'])

    # L1 sets: build_unit.set_library links the set only when declared;
    # declared absent (null + library_reason, no rigid movers) resolves
    # no collection. Every other shape is refused by name, as there.
    if 'library' not in sets:
        probs.append('sets_collection: sets.library missing or not an '
                     'object: %r' % (sets.get('library'),))
        lib = {}
    elif sets['library'] is None:
        lib = {}
        if not no_set:
            why = sets.get('library_reason')
            if not (isinstance(why, str) and why.strip()):
                probs.append('sets_collection: sets.library is null but '
                             'sets.library_reason is missing: name why '
                             'this unit links no set: %r' % (why,))
            if rigid_movers:
                probs.append('sets_collection: sets.library is null but '
                             'sets.groups.rigid_movers declares movers '
                             'instanced from the set library: %r'
                             % (sorted(rigid_movers),))
    elif not isinstance(sets['library'], dict):
        probs.append('sets_collection: sets.library must be an object '
                     '{path, collection} or null: %r'
                     % (sets['library'],))
        lib = {}
    else:
        lib = sets['library']
    if not no_set:
        coll = req_name('sets_collection', 'sets.library.collection',
                        lib.get('collection'))
        if coll:
            once('sets_collection', coll, cs.get('collections') or [],
                 'sets census collections')
    for g, v in rigid_movers.items():
        if not isinstance(v, dict):
            probs.append('rigid_movers %r is not an object: %r' % (g, v))
            continue
        # build_unit: v.get('collection') or v['how'].split("'")[1]
        coll = v.get('collection')
        if not coll:
            how = v.get('how')
            parts = how.split("'") if isinstance(how, str) else []
            coll = parts[1] if len(parts) > 1 else None
        coll = req_name('rigid_movers',
                        'rigid_movers %r collection (collection or quoted '
                        'in how)' % g, coll)
        if coll:
            once('rigid_movers', coll, cs.get('collections') or [],
                 'sets census collections')
        members = members_of('rigid_movers', 'rigid_movers %r' % g, v)
        if not members:
            probs.append('rigid_movers %r has no members (builder keys '
                         'members[0])' % g)
        for n in members:
            once('rigid_movers', n, cs['objects'], 'sets census objects')
    if cd is not None:
        for g, v in rigged_assets.items():
            if not isinstance(v, dict):
                probs.append('dictionary rigged_assets %r is not an '
                             'object: %r' % (g, v))
                continue
            # build_unit: v.get('collection', 'Dictionary') -- the default
            # is the builder's own, but a declared value must be a name
            coll = req_name('dictionary',
                            'rigged_assets %r collection' % g,
                            v.get('collection', 'Dictionary'))
            if coll:
                once('dictionary', coll, cd.get('collections') or [],
                     'dictionary census collections')
        dr = layers.get('dictionary_rig')
        if not isinstance(dr, dict) or not dr:
            probs.append('dictionary: dictionary_rig missing or not an '
                         'object: %r' % (dr,))
            dr = {}
        ctl = req_name('dictionary', 'dictionary_rig.control_object',
                       dr.get('control_object'))
        if ctl:
            once('dictionary', ctl, cd['objects'],
                 'dictionary census objects')
        for n in dict_members:
            once('dictionary', n, cd['objects'], 'dictionary census objects')
    # L2 assets
    if root is not None:
        once('assets_groups', root['collection'],
             ca.get('collections') or [], 'assets census collections')
    for g, v in groups.items():
        if not isinstance(v, dict):
            probs.append('assets_groups %r is not an object: %r' % (g, v))
            continue
        coll = req_name('assets_groups', 'assets group %r collection' % g,
                        v.get('collection'))
        if coll:
            once('assets_groups', coll, ca.get('collections') or [],
                 'assets census collections')
        for n in members_of('assets_groups', 'assets group %r' % g, v):
            once('assets_groups', n, ca['objects'], 'assets census objects')
    # L3 desk words
    if dw:
        for w, v in dw['words'].items():
            once('desk_words', v['collection'], ck.get('collections') or [],
                 'desk-words census collections')
            counts['desk_words'] = counts.get('desk_words', 0) + 1
            if v['root'] not in objs:
                probs.append('desk_words root %r not in layout' % v['root'])
        counts['desk_words'] = counts.get('desk_words', 0) + 1
        if (dw.get('glint') or {}).get('instancer') not in created:
            probs.append('desk_words glint instancer %r not created'
                         % (dw.get('glint') or {}).get('instancer'))
    # L2 dash (declared dash: build_unit dereferences parent + material)
    dash_replaces = []
    if dash:
        if not isinstance(dash, dict):
            probs.append('dash: declaration is not an object: %r' % (dash,))
        else:
            parent = req_name('dash', 'dash.parent', dash.get('parent'))
            if parent:
                editable_once('dash', parent)
            mat = req_name('dash', 'dash.material', dash.get('material'))
            if mat:
                once('dash', mat, all_materials,
                     'library censuses materials')
            if isinstance(dash.get('replaces'), list):
                dash_replaces = dash['replaces']
            else:
                probs.append('dash: dash.replaces missing or not a list: %r'
                             % (dash.get('replaces'),))
            for n in dash_replaces:
                counts['dash'] = counts.get('dash', 0) + 1
                if n not in objs:
                    probs.append('dash replaces %r not in layout' % n)
    # L4 anim/static owners
    dr_owners = (layers.get('dictionary_rig') or {}).get('owners') \
        if isinstance(layers.get('dictionary_rig'), dict) else None
    rig_actions = set(dr_owners) if isinstance(dr_owners, (dict, list)) \
        else set()
    replaced = set(dash_replaces)
    channels = []
    for key in ('channels', 'static'):
        v = anim.get(key)
        if not isinstance(v, list):
            probs.append('anim_owners: anim.%s missing or not a list: %r'
                         % (key, v))
        else:
            channels += v
    seen = set()
    for ch in channels:
        if not isinstance(ch, dict):
            probs.append('anim_owners: channel is not an object: %r' % (ch,))
            continue
        if ch.get('action') in rig_actions or ch.get('owner') in replaced \
                or ch.get('replaced_by'):
            continue
        owner, kind = ch.get('owner'), ch.get('owner_kind')
        if not isinstance(owner, str) or not owner.strip() \
                or not isinstance(kind, str):
            counts['anim_owners'] = counts.get('anim_owners', 0) + 1
            probs.append('anim_owners: owner/owner_kind missing or not '
                         'strings: %r / %r' % (owner, kind))
            continue
        if (kind, owner, ch.get('keys') is None) in seen:
            continue
        seen.add((kind, owner, ch.get('keys') is None))
        if owner in movers or owner == cam_object:
            counts['anim_owners'] = counts.get('anim_owners', 0) + 1
        elif kind == 'MATERIAL':
            once('anim_owners', owner, all_materials,
                 'library censuses materials')
        elif kind in ('OBJECT', 'DATA', 'SHAPE_KEY'):
            if ch.get('keys') is not None:
                editable_once('anim_owners', owner)
            elif editable.get(owner, 0) == 1:
                counts['anim_owners'] = counts.get('anim_owners', 0) + 1
            else:
                once('anim_owners', owner, all_objects,
                     'library censuses objects (static source)')
        else:
            probs.append('anim_owners: unknown owner_kind %r for %r'
                         % (kind, owner))
    # L5 look owners (build_unit look_groups dereferences every param;
    # a non-dict param or a non-string owner is a named problem, never
    # dropped and never a sorted() crash)
    params = look.get('params')
    if not isinstance(params, list):
        probs.append('look_owners: look.params missing or not a list: %r'
                     % (params,))
        params = []
    look_owners = set()
    for i, c in enumerate(params):
        if not isinstance(c, dict):
            counts['look_owners'] = counts.get('look_owners', 0) + 1
            probs.append('look_owners: look param %d is not an object: %r'
                         % (i, c))
            continue
        owner = req_name('look_owners', 'look param %d owner' % i,
                         c.get('owner'))
        if owner and not c.get('replaced_by'):
            look_owners.add(owner)
    for owner in sorted(look_owners):
        once('look_owners', owner, all_materials, 'library censuses materials')
    # L4b hide carriers
    plan = layers.get('hide_plan')
    if plan is not None:
        if not isinstance(plan, dict):
            probs.append('hide_carriers: hide plan is not an object: %r'
                         % (plan,))
            plan = {}
        keyed = plan.get('keyed') if isinstance(plan.get('keyed'), dict) \
            else {}
        driven = plan.get('driven') \
            if isinstance(plan.get('driven'), dict) else {}
        if plan and (not isinstance(plan.get('keyed'), dict)
                     or not isinstance(plan.get('driven'), dict)):
            probs.append('hide_carriers: hide plan keyed/driven missing '
                         'or not objects')
        if not keyed and not driven:
            probs.append('hide_carriers: hide plan has no carriers '
                         '(empty evidence)')
        # Late carriers (build_unit.hide_plan 'late': axis dashes built in L6c,
        # after L4b) are keyed by their own layer, never resolved against a
        # library census at L4b; verify_hide judges them after L6c. A malformed
        # late list refuses by name, never silently exempts a carrier.
        late = plan.get('late', [])
        if not isinstance(late, (list, tuple)) or \
                not all(isinstance(n, str) and n.strip() for n in late) or \
                len(set(late)) != len(late) or not set(late) <= set(keyed):
            probs.append('hide_carriers: hide plan late is not a list of '
                         'distinct keyed carrier names: %r' % (late,))
            late = []
        counts['hide_late'] = len(late)
        # Presence-keyed static-set members are editable exactly once: L1
        # overrides the static collection hierarchy when the hide spec
        # declares them (spec_eval.static_hide_carriers, U4 CRT shell).
        for n in keyed:
            if isinstance(objs.get(n), dict) and objs[n].get('group') == 'static_set':
                editable[n] = editable.get(n, 0) + 1
        for n in list(keyed) + list(driven):
            if n not in late:
                editable_once('hide_carriers', n)
    # L5b fades
    fades = layers.get('fades')
    if fades and not isinstance(fades, dict):
        probs.append('fade_names: fades declaration is not an object: %r'
                     % (fades,))
        fades = None
    if fades:
        children = {}
        for n, o in objs.items():
            if o.get('parent'):
                children.setdefault(o['parent'], []).append(n)

        def descendants(n):
            out, stack = [], list(children.get(n) or [])
            while stack:
                x = stack.pop()
                out.append(x)
                stack += children.get(x) or []
            return out
        fade_groups = fades.get('groups')
        if not isinstance(fade_groups, list) or not fade_groups:
            probs.append('fade_names: fades.groups missing, not a list or '
                         'empty: %r' % (fade_groups,))
            fade_groups = []
        for g in fade_groups:
            if not isinstance(g, dict):
                probs.append('fade_names: fade group is not an object: %r'
                             % (g,))
                continue
            editable_once('fade_names', g.get('control'))
            members = descendants(g.get('control')) \
                if g.get('members') == 'children_recursive' \
                else list(g['members']) \
                if isinstance(g.get('members'), list) else []
            if not members:
                probs.append('fade_names: group %r has no members'
                             % g.get('id'))
            for n in members:
                editable_once('fade_names', n)
    # L6b/verify pencil
    pr = layers.get('pencil_ref')
    if pr:
        if not isinstance(pr, dict):
            probs.append('pencil_names: pencil reference is not an '
                         'object: %r' % (pr,))
        else:
            for k in ('pencil', 'tilt_child', 'stroke'):
                editable_once('pencil_names', pr.get(k))
    # L6 camera (created; counted so the class cannot silently vanish;
    # build_unit dereferences camera.object and camera.rig always)
    if not cam:
        probs.append('camera_names: camera layer missing or empty')
    else:
        if req_name('camera_names', 'camera.object', cam.get('object')):
            counts['camera_names'] = counts.get('camera_names', 0) + 1
        if not isinstance(cam_rig, dict) or not cam_rig:
            counts['camera_names'] = counts.get('camera_names', 0) + 1
            probs.append('camera_names: camera.rig missing or not an '
                         'object: %r' % (cam_rig,))
        else:
            try:
                counts['camera_names'] = counts.get('camera_names', 0) \
                    + len(camera_rig_objects(cam_rig))
            except Exception as e:
                probs.append('camera_names: camera.rig malformed: %s' % (e,))
    # verify composition: every layout object is built somewhere
    for n, o in objs.items():
        g = o.get('group')
        counts['composition_names'] = counts.get('composition_names', 0) + 1
        if g in groups:
            where = ca['objects']
        elif g == 'static_set' or str(g).startswith('rigid_movers:'):
            where = cs['objects']
        elif g == 'rigged_assets:dictionary':
            where = (cd or {}).get('objects') or []
        elif str(g).startswith('desk_words:'):
            where = (ck or {}).get('objects') or []
        elif str(g).startswith('replaced:') or g == 'unit_camera':
            continue
        else:
            probs.append('composition_names %r group %r has no census '
                         'coverage' % (n, g))
            continue
        if list(where).count(n) != 1:
            probs.append('composition_names %r resolves to %d in its '
                         'library census (group %s)'
                         % (n, list(where).count(n), g))
    # layout parents
    for n, o in objs.items():
        if o.get('parent'):
            counts['layout_parents'] = counts.get('layout_parents', 0) + 1
            if o['parent'] not in objs:
                probs.append('layout_parents %r parent %r not in layout'
                             % (n, o['parent']))
    # L7 sound srcs (build_unit dereferences sound.strips always)
    sound = layers.get('sound')
    strips = []
    if sound is not None:
        if not isinstance(sound, dict) \
                or not isinstance(sound.get('strips'), list):
            probs.append('sound_srcs: sound.strips missing or not a list: '
                         '%r' % (sound.get('strips')
                                 if isinstance(sound, dict) else sound,))
        else:
            strips = sound['strips']
    if strips:
        files = layers.get('sound_files')
        if files is None:
            probs.append('sound_srcs: strips declared but no existing-files '
                         'evidence (empty evidence)')
        else:
            for st in strips:
                counts['sound_srcs'] = counts.get('sound_srcs', 0) + 1
                if not isinstance(st, dict):
                    probs.append('sound_srcs: strip is not an object: %r'
                                 % (st,))
                elif st.get('src') not in files:
                    probs.append('sound_srcs %r src %r does not exist'
                                 % (st.get('name'), st.get('src')))
    if not objs:
        probs.append('builder resolution: no layout objects (empty evidence)')
    return probs, counts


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
