"""Place shared library assets in a generated unit scene (used by kit/build_unit.py).

Method (RD-SET-U1 decision, Dec 25 2026; sources in unit1-build/ASSET-METHOD.md):
  * Static environment  -> link the set collection, no override (Blender manual, Link & Append).
  * Rigid movers        -> the asset collection is linked and INSTANCED by a local empty
                           (Collection instance); the builder keys the empty sparsely.
                           No override needed: the empty is local data.
  * Assets with internal motion (dictionary) -> own asset file with a control empty whose
                           custom properties drive the parts inside the asset; the shot links it
                           and makes ONE override hierarchy at the asset root
                           (ID.override_hierarchy_create), then keys only the control props.
                           (Blender Studio shot builder: props/characters linked with an override;
                           manual: animate overrides with a new action.)
  * Animated material values -> Attribute node, type View Layer, reading a named view-layer
                           property (Blender Studio "Rigging Shaders"); the library keeps the rest
                           value as default so every other unit renders unchanged.
Nothing here appends library data or edits a library file.
Blender-API parts are compile-checked only until kit selftest runs in an admitted session.
"""
import os

try:
    import bpy
except ImportError:  # plain-Python spec checks import this module too
    bpy = None


def link_collection(lib_path, coll_name):
    """Link (never append) one collection from a library file; return the linked collection."""
    lib_path = os.path.abspath(os.path.expanduser(lib_path))
    existing = [c for c in bpy.data.collections
                if c.name == coll_name and c.library and os.path.abspath(bpy.path.abspath(c.library.filepath)) == lib_path]
    if existing:
        return existing[0]
    with bpy.data.libraries.load(lib_path, link=True) as (src, dst):
        if coll_name not in src.collections:
            raise KeyError('%s not in %s' % (coll_name, lib_path))
        dst.collections = [coll_name]
    coll = dst.collections[0]
    assert coll.library is not None, 'collection was appended, not linked'
    return coll


def link_static_set(scene, lib_path, coll_name='Workshop set'):
    """Static environment: link the collection straight into the scene. No override."""
    coll = link_collection(lib_path, coll_name)
    if coll.name not in scene.collection.children:
        scene.collection.children.link(coll)
    return coll


def reparent_props_to_linked_set(scene, keep_names, set_lib, set_collection):
    """Extraction: props parented to local set copies are re-parented to
    the LINKED set objects (same world matrix, asserted), so the prop
    library holds no set copy and no parentless prop. The set stays
    linked in the library's scene so the parent references are kept
    (same library, deduplicated when the shot links the set). Unit 1
    session1_extract precedent; U2 extraction omitted it and GEN died
    at verify composition 09:45 Dec 25 2026 (B001/B007 parentless,
    err ~3.5). A collection only loaded with libraries.load(link=True)
    is in no view layer: depsgraph never evaluates it and matrix_world
    reads identity, so link it into the scene and compare EVALUATED
    matrices. Returns [[prop, parent, parent_diff, world_diff], ...]."""
    set_coll = link_static_set(scene, set_lib, set_collection)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()

    def ev(o):
        return o.evaluated_get(dg).matrix_world.copy()

    def md(a, b):
        return max(abs(x - y) for ra, rb in zip(a, b) for x, y in zip(ra, rb))

    linked = {o.name: o for o in set_coll.all_objects}
    keep = set(keep_names)
    reparented, before = [], {}
    for n in sorted(keep):
        ob = bpy.data.objects[n]
        if ob.library is not None:
            continue
        p = ob.parent
        if p is not None and p.name not in keep:
            lp = linked.get(p.name)
            assert lp is not None, ('prop parent not in the linked set',
                                    n, p.name)
            d = md(ev(p), ev(lp))
            assert d < 1e-5, ('linked set parent moved', p.name, d)
            before[n] = ev(ob)
            mpi = ob.matrix_parent_inverse.copy()
            ob.parent = lp
            ob.matrix_parent_inverse = mpi
            reparented.append([n, p.name, d])
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    for r in reparented:
        dw = md(before[r[0]], ev(bpy.data.objects[r[0]]))
        assert dw < 1e-5, ('prop moved when re-parented', r[0], dw)
        r.append(dw)
    return reparented


def repoint_fonts_to_kit(fonts, kit_fonts_dir):
    """Extraction: every non-builtin font filepath becomes the ABSOLUTE
    kit/fonts path of its basename, asserted to exist there. Absolute
    on purpose: a '//...' path is relative to the file OPEN during
    extraction (FIX1), so save_as_mainfile remapped '//../../kit/...'
    to a missing unit2-ravi-v1 path and Oswald did not resolve in GEN
    (09:45 Dec 25 2026). Save's relative remap turns the absolute kit
    path into the correct relative path from the library being
    written. A font with no kit/fonts file fails by name, never ships
    dangling. Returns [[font, basename], ...]."""
    out = []
    for font in fonts:
        if font.filepath == '<builtin>':
            continue
        base = os.path.basename(font.filepath)
        target = os.path.join(kit_fonts_dir, base)
        assert base and os.path.isfile(target), \
            ('font not in kit/fonts', font.name, font.filepath, target)
        font.filepath = target
        out.append([font.name, base])
    return out


def instance_rigid(scene, lib_path, coll_name, empty_name, parent_coll=None, matrix=None):
    """Rigid mover: a local empty instancing the linked collection. Animate the empty only."""
    coll = link_collection(lib_path, coll_name)
    emp = bpy.data.objects.get(empty_name) or bpy.data.objects.new(empty_name, None)
    emp.instance_type = 'COLLECTION'
    emp.instance_collection = coll
    target = parent_coll or scene.collection
    if emp.name not in target.objects:
        target.objects.link(emp)
    if matrix is not None:
        emp.matrix_world = matrix
    return emp


def override_rigged(scene, view_layer, lib_path, coll_name):
    """Asset with internal motion: one override hierarchy at the asset root (system overrides,
    not fully editable); returns the override collection. Key only its control properties."""
    coll = link_collection(lib_path, coll_name)
    ov = coll.override_hierarchy_create(scene, view_layer, do_fully_editable=False)
    assert ov is not None and ov.override_library is not None, 'override hierarchy not created'
    return ov


def controls(ov_coll, control_name):
    """Return the control empty of an overridden rigged asset (its props are library-overridable)."""
    for ob in ov_coll.all_objects:
        if ob.name.split('.')[0] == control_name:
            return ob
    raise KeyError(control_name)


def key_presence(ob, keys):
    """Render presence of one editable carrier in the shot, the documented way: CONSTANT keys on
    Object.hide_render (Blender 4.3 manual, Object Properties > Visibility: Show in Renders is animatable).
    THE one presence-keying path: kit/build_unit.L4b_hide (every carrier: instancer empty, ink-dash stroke,
    dictionary leaf override) and unit1-build/check_dictionary.py call this; kit/exits.py and kit/labels.py call it
    through add_presence (merge per event). Do not re-implement it.
    ob is local data (instancer/stroke) or a member override of a linked asset, made editable first
    (manual, Library Overrides: system overrides become editable when animated by the user;
    API ID.override_library.is_system_override); a linked original is refused. No visibility driver, by
    design (REV-U1-SCALEHIDE: absence is keyed hide_render, never hide_viewport, never scale ~0).
    keys = [(frame, 0|1), ...] transition keys; returns the F-curve. The stored base hide_render is left
    untouched: the CONSTANT-extrapolated curve decides every frame."""
    assert keys, ('no presence keys', ob.name)
    import sparse_keys as _sk  # lazy: plain-Python spec checks import this module without numpy path setup
    _sk.validate_key_xs([f for f, _v in keys], 'key_presence %s' % ob.name)
    assert ob.library is None, ('hide_render carrier not editable (linked original)', ob.name)
    if ob.override_library is not None and ob.override_library.is_system_override:
        ob.override_library.is_system_override = False
    ad = ob.animation_data or ob.animation_data_create()
    if ad.action is None:
        ad.action = bpy.data.actions.new(ob.name + ' Action')
    fc = ad.action.fcurves.find('hide_render', index=0) or ad.action.fcurves.new('hide_render', index=0)
    kp = fc.keyframe_points
    kp.clear(); kp.add(len(keys))
    for p, (f, v) in zip(kp, keys):
        p.co = (float(f), float(v)); p.interpolation = 'CONSTANT'
        p.handle_left_type = 'FREE'; p.handle_right_type = 'FREE'
        p.handle_left = p.co; p.handle_right = p.co
    fc.extrapolation = 'CONSTANT'
    fc.update()
    for p in kp:  # update() must not move stored handles (same guard as build_unit.write_keys)
        p.handle_left = p.co; p.handle_right = p.co
        p.handle_left_type = 'FREE'; p.handle_right_type = 'FREE'
    return fc


def add_presence(ob, keys):
    """Merge transition keys [(frame, 0|1), ...] (1 = hidden) into ob's existing hide_render curve and rewrite it
    through key_presence (CONSTANT keys, CONSTANT extrapolation). For kit helpers that key one event at a time
    (entrance, exit, leader fade): later calls add to, never wipe, earlier events. New keys win on equal frames.
    Callers pass a visible key at the start of their event so a first call never hides earlier frames through
    CONSTANT back-extrapolation. (KIT-PRESENCE-UNIFY, Dec 25 2026: exits.py/labels.py used to keyframe_insert
    hide_render themselves, with BEZIER-default interpolation; this is now the only way they key presence.)"""
    assert keys, ('no presence keys', ob.name)
    for f, v in keys:
        assert v in (0, 1, True, False), ('presence value must be 0 (shown) or 1 (hidden)', ob.name, f, v)
    merged = {}
    ad = ob.animation_data
    fc = ad.action.fcurves.find('hide_render', index=0) if ad is not None and ad.action is not None else None
    if fc is not None:
        for kp in fc.keyframe_points:
            merged[float(kp.co[0])] = int(round(kp.co[1]))
    for f, v in keys:
        merged[float(f)] = int(bool(v))
    return key_presence(ob, sorted(merged.items()))


def expose_param(view_layer, prop, rest_value):
    """Create the named view-layer property an Attribute node (type View Layer) reads."""
    if prop not in view_layer.keys():
        view_layer[prop] = rest_value
    return 'view_layers["%s"]["%s"]' % (view_layer.name, prop)


def key_param(scene, view_layer, prop, frame, value, interpolation='BEZIER'):
    """Sparse key on a view-layer property; the F-curve lives on the Scene ID."""
    path = expose_param(view_layer, prop, value)
    view_layer[prop] = value
    scene.keyframe_insert(data_path=path, frame=frame)
    fc = scene.animation_data.action.fcurves.find(path)
    for kp in fc.keyframe_points:
        if abs(kp.co.x - frame) < 1e-6:
            kp.interpolation = interpolation
    return fc


# ---- text facing (KIT-TEXT-FACING, Dec 26 2026) ----
# Hadi's world-space rule (section_zero_standards): text cards may turn to
# face the camera, rotation only; position and size stay world-placed.
# A unit declares it in spec/<unit>-facing.json (the shape
# unit6-build/spec-pending/u6-facing.json already carries, U6-SPEC-FONT-ROT):
# layer 'facing', the canonical method sentence, and the label FONT names.
# The builder adds ONE Damped Track constraint (Blender 4.3 manual,
# Constraints > Tracking > Damped Track: rotates the object so its track
# axis points at the target; TRACK_Z is the text normal) on each declared
# object's editable override, target = the shot camera. No declaration =
# no constraint and no other change (Units 1-5). Drum-engraved FONT is
# never declared here: its rotation is keyed in anim, and facing_plan
# refuses a declared object that also carries rotation channels, or that
# the declaration's own census calls engraved.
FACING_METHOD = ('Damped Track constraint on the label override, target = shot camera, '
                 'track_axis TRACK_Z, rotation only (position/scale stay world-placed '
                 'from layout+anim); rest rotation in layout.json is first-drawn v5g facing')
FACING_CONSTRAINT = 'SZ facing | Damped Track'
_FACING_KEYS = {'_status', 'layer', 'job', 'why', 'method', 'owner', 'scope_gen',
                'threshold_deg', 'classification', 'facing', 'census'}
_FACING_TEXT_KEYS = ('_status', 'job', 'why', 'owner', 'classification')


def facing_layer_name(spec_dir):
    """The unit's own facing layer in spec dir ('u6-facing', ...): exactly one
    *-facing.json, or None when the unit declares none. Two or more is a spec
    error, never a silent pick (hide_layer_name precedent)."""
    names = sorted(f[:-5] for f in os.listdir(spec_dir) if f.endswith('-facing.json'))
    assert len(names) <= 1, ('more than one facing layer in %s' % spec_dir, names)
    return names[0] if names else None


def facing_plan(decl, layout_objects, anim):
    """Validated facing declaration -> [object names], or AssertionError
    naming every problem. Pure (no bpy): build_unit L6e_facing and
    preflight _probe_L6e judge the same plan, so a declaration preflight
    accepts is the one the builder builds. Refuses by name: wrong layer or
    method, unknown key, missing/duplicate/padded/non-string name, a name
    layout does not hold, a non-FONT object, a census that calls a declared
    object engraved (or omits it, or labels one the list omits), and a
    declared object whose rotation anim also keys (constraint + keys would
    double-drive it; engraved text is keyed, never constrained). An empty
    list is accepted only with a census holding no labels (a chunk scope
    that dropped every label); empty with no census is empty evidence."""
    problems = []
    if not isinstance(decl, dict):
        raise AssertionError(('facing declaration is not an object', decl))
    for k in sorted(set(decl) - _FACING_KEYS):
        problems.append('facing declaration: unknown key %r (nothing builds it)' % (k,))
    if decl.get('layer') != 'facing':
        problems.append("facing declaration: layer %r is not 'facing'" % (decl.get('layer'),))
    if decl.get('method') != FACING_METHOD:
        problems.append('facing declaration: wrong method %r (only %r is built)'
                        % (decl.get('method'), FACING_METHOD))
    for k in _FACING_TEXT_KEYS:
        if k in decl and not isinstance(decl[k], str):
            problems.append('facing declaration: %s is not a string: %r' % (k, decl[k]))
    if 'scope_gen' in decl:
        sg = decl['scope_gen']
        if not (isinstance(sg, list) and len(sg) == 2
                and all(isinstance(x, int) and not isinstance(x, bool) for x in sg)
                and 1 <= sg[0] <= sg[1]):
            problems.append('facing declaration: scope_gen is not [first, last] frames: %r' % (sg,))
    if 'threshold_deg' in decl:
        td = decl['threshold_deg']
        if not (isinstance(td, (int, float)) and not isinstance(td, bool)
                and td == td and abs(td) != float('inf') and td >= 0):
            problems.append('facing declaration: threshold_deg is not a finite number >= 0: %r' % (td,))
    census = decl.get('census')
    census_kinds = {}
    if census is not None:
        if not isinstance(census, dict):
            problems.append('facing declaration: census is not an object: %r' % (census,))
            census = {}
        for name, row in census.items():
            kind = row.get('kind') if isinstance(row, dict) else None
            if kind not in ('label', 'engraved'):
                problems.append('facing census: %r kind %r is not label|engraved' % (name, kind))
            else:
                census_kinds[name] = kind
    names = decl.get('facing')
    if not isinstance(names, list):
        problems.append('facing declaration: facing is not a list of names: %r' % (names,))
        names = []
    seen = set()
    for name in names:
        if not isinstance(name, str) or not name or name != name.strip():
            problems.append('facing declaration: name is not a clean string: %r' % (name,))
            continue
        if name in seen:
            problems.append('facing declaration: duplicate object %r' % (name,))
        seen.add(name)
    if not names and not (isinstance(census, dict)
                          and not [n for n, k in census_kinds.items() if k == 'label']):
        problems.append('facing declaration: facing list is empty and the census '
                        'holds no label evidence either (nothing would be built)')
    layout = layout_objects if isinstance(layout_objects, dict) else {}
    for name in sorted(seen):
        row = layout.get(name)
        if not isinstance(row, dict):
            problems.append('facing object %r missing from layout.objects' % (name,))
        elif row.get('type') != 'FONT':
            problems.append('facing object %r is %r, not FONT text' % (name, row.get('type')))
        if census is not None and census_kinds.get(name) != 'label':
            problems.append('facing object %r is census kind %r, not label '
                            '(engraved text is keyed in anim, never constrained)'
                            % (name, census_kinds.get(name)))
    for name in sorted(n for n, k in census_kinds.items() if k == 'label' and n not in seen):
        problems.append('facing census label %r is not in the facing list '
                        '(declared-but-missing: it would be built unfaced)' % (name,))
    channels = []
    if isinstance(anim, dict):
        for key in ('channels', 'static'):
            if isinstance(anim.get(key), list):
                channels += [c for c in anim[key] if isinstance(c, dict)]
    for ch in channels:
        if ch.get('owner') in seen and isinstance(ch.get('path'), str) \
                and ch['path'].startswith('rotation'):
            problems.append('facing object %r also has anim rotation channel %r '
                            '(constraint + keys double-drive rotation)'
                            % (ch['owner'], ch['path']))
    assert not problems, ('facing declaration refused', problems)
    return list(names)


def apply_facing(ob, cam):
    """Add the one facing constraint to an editable FONT override: Damped
    Track, TRACK_Z (text normal) to the shot camera, rotation only -- the
    object's location/scale keys are untouched. A linked original, a
    non-FONT object, or an object already carrying a Damped Track (or a
    constraint with the facing name) refuses by name, never stacks."""
    assert ob.type == 'FONT', ('facing object is not FONT text', ob.name, ob.type)
    assert ob.library is None, ('facing object not editable (linked original)', ob.name)
    for c in ob.constraints:
        assert c.type != 'DAMPED_TRACK' and c.name != FACING_CONSTRAINT, \
            ('facing object already carries a facing/Damped Track constraint', ob.name, c.name)
    if ob.override_library is not None and ob.override_library.is_system_override:
        ob.override_library.is_system_override = False
    con = ob.constraints.new('DAMPED_TRACK')
    con.name = FACING_CONSTRAINT
    con.target = cam
    con.track_axis = 'TRACK_Z'
    assert con.type == 'DAMPED_TRACK' and con.track_axis == 'TRACK_Z' \
        and con.target is cam, ('facing constraint did not take', ob.name)
    return con


def facing_problems(names, objects, cam_name, all_objects=()):
    """Built-scene facing census, pure over object/constraint attributes:
    every declared object carries exactly the one facing constraint
    (Damped Track, TRACK_Z, target = shot camera, canonical name), and no
    undeclared object carries a constraint with the facing name (the
    engraved-text guard). objects = {declared name: built object}."""
    problems = []
    for name in names:
        ob = objects.get(name)
        if ob is None:
            problems.append('facing object %r missing from the built scene' % (name,))
            continue
        hits = [c for c in ob.constraints if c.name == FACING_CONSTRAINT]
        if len(hits) != 1:
            problems.append('facing object %r carries %d facing constraints, not 1'
                            % (name, len(hits)))
            continue
        con = hits[0]
        if con.type != 'DAMPED_TRACK':
            problems.append('facing object %r constraint type %r is not DAMPED_TRACK'
                            % (name, con.type))
        if con.track_axis != 'TRACK_Z':
            problems.append('facing object %r track_axis %r is not TRACK_Z'
                            % (name, con.track_axis))
        target = getattr(con.target, 'name', None)
        if target != cam_name:
            problems.append('facing object %r target %r is not the shot camera %r'
                            % (name, target, cam_name))
    declared = set(names)
    for ob in all_objects:
        if ob.name in declared:
            continue
        if any(c.name == FACING_CONSTRAINT for c in ob.constraints):
            problems.append('undeclared object %r carries the facing constraint '
                            '(engraved text must not face the camera)' % (ob.name,))
    return problems


# ---- plain-Python spec check (no Blender) ----
def check_spec(spec, set_map):
    """Every Unit 1 set object is assigned exactly once: static link, rigid, rigged or unit-local."""
    seen = {}
    for g in ('rigid_movers', 'rigged_assets', 'unit_local'):
        for k, v in spec[g].items():
            for n in v['members']:
                seen.setdefault(n, []).append(g + ':' + k)
    dup = {n: g for n, g in seen.items() if len(g) > 1}
    classes = set_map['classes']
    unassigned_movers = [n for n, c in classes.items() if c in ('OVERRIDE', 'LOCAL') and n not in seen]
    static = [n for n, c in classes.items() if n not in seen and c != 'UNIT_CAMERA']
    bad_static = [n for n in static if classes[n] not in ('LINK', 'LINK_FOLLOWS_PARENT', 'MISMATCH')]
    return dict(ok=not dup and not unassigned_movers and not bad_static,
                duplicates=dup, unassigned_movers=unassigned_movers, bad_static=bad_static,
                n_static=len(static), n_assigned=len(seen),
                static_mismatch=[n for n in static if classes[n] == 'MISMATCH'])


if __name__ == '__main__':
    import json, sys
    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.dirname(here)
    spec = json.load(open(os.path.join(root, 'unit1-build', 'workshop-assets-spec.json')))
    sm = json.load(open(os.path.join(root, 'unit1-fix2', 'proof', 'set-map.json')))
    r = check_spec(spec, sm)
    print(json.dumps(r, indent=1))
    print('ASSET SPEC', 'PASS' if r['ok'] else 'FAIL')
    sys.exit(0 if r['ok'] else 1)
