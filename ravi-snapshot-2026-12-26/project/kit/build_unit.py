"""kit/build_unit.py: generate a unit's .blend from its layered spec, in one headless Blender run.
   blender -b --factory-startup -t 1 --python-exit-code 1 -P kit/build_unit.py -- SPEC_DIR OUT.blend [--no-save] [--range A-B]

Design + sources: unit1-build/DESIGN.md (Blender Studio shot builder: assets linked by type, overrides only where an
asset moves, hooks applied in a fixed order, configuration as JSON in the repo; USD layer discipline; Blender 4.3
manual Link & Append, Library Overrides, Attribute node, Track To / Follow Path / Drivers, Graph Editor keys).
The builder knows nothing about Unit 1: each unit has its own spec folder. It starts from the factory empty file,
applies layers render -> sets -> assets -> layout -> anim -> look -> camera -> sound through one function each,
asserts each layer's postconditions with Blender's own evaluation, records input hashes in scene['build'], saves.
Libraries are linked, never appended. Reference files (FINAL/FIX1) are never opened.
"""
import bpy, json, os, sys, hashlib
from mathutils import Matrix

KIT = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(KIT)
sys.path.insert(0, KIT)
import render_preset, asset_place, rigs, sparse_keys as S, spec_eval as E  # noqa: E402
import check_expect as X  # noqa: E402  (pure expectations, proven by kit/selftest_checks.py before any build)
import arrow_layer as AL  # noqa: E402  (KIT-WIRE-ARROW-LAYER: arrows/grid/leaders from spec; no-op without arrows.json)

LOG = []


def log(*a):
    s = ' '.join(str(x) for x in a); LOG.append(s); print('BUILD', s, flush=True)


def R(p):
    return p if os.path.isabs(p) else os.path.join(ROOT, p)


def spec(d, n):
    return json.load(open(os.path.join(d, n + '.json')))


def write_keys(fc, keys, extend='CONSTANT', dy=0.0):
    """Exact keys with their stored handles (Free/Auto as given); dy shifts values (look offsets).
    Key set validated first (sparse_keys.validate_keys): duplicate/unsorted/empty/non-finite keys
    fail by name here, never land merged or reordered (U2-BUILDER-CAMERA-KEYS)."""
    keys = S.validate_keys(keys, 'write_keys %s' % getattr(fc, 'data_path', '?'))
    kp = fc.keyframe_points
    kp.clear(); kp.add(len(keys))
    for p, k in zip(kp, keys):
        p.co = (k['co'][0], k['co'][1] - dy); p.interpolation = k['ipo']
        p.handle_left_type = 'FREE'; p.handle_right_type = 'FREE'
        p.handle_left = (k['hl'][0], k['hl'][1] - dy); p.handle_right = (k['hr'][0], k['hr'][1] - dy)
    fc.extrapolation = extend
    fc.update()
    for p, k in zip(kp, keys):  # update() must not move stored handles
        p.handle_left = (k['hl'][0], k['hl'][1] - dy); p.handle_right = (k['hr'][0], k['hr'][1] - dy)
        p.handle_left_type = k.get('h1', 'FREE') if k.get('h1') in ('FREE', 'ALIGNED', 'VECTOR') else 'FREE'
        p.handle_right_type = k.get('h2', 'FREE') if k.get('h2') in ('FREE', 'ALIGNED', 'VECTOR') else 'FREE'


def fcurve(idb, path, index, action_name):
    ad = idb.animation_data or idb.animation_data_create()
    if ad.action is None:
        ad.action = bpy.data.actions.new(action_name)
    fc = ad.action.fcurves.find(path, index=index) or ad.action.fcurves.new(path, index=index)
    return fc


def place_like(emp, lo):
    """An instancer empty takes over its root's place: rest loc/rot/scale from layout (roots are unparented)."""
    assert lo['parent'] is None, 'instanced roots must be unparented'
    emp.rotation_mode = lo['rot_mode']
    emp.location = lo['loc']; emp.rotation_euler = lo['rot_euler']; emp.scale = lo['scale']


def lkeys(kk):
    return [S.key(k[0], k[1], {0: 'CONSTANT', 1: 'LINEAR', 2: 'BEZIER'}[int(k[2])], (k[3], k[4]), (k[5], k[6])) for k in kk]


def local_obj(name):
    """The editable object of this name in the shot: local or override (never the linked original)."""
    c = [o for o in bpy.data.objects if o.name.split('.')[0] == name.split('.')[0] and o.name == name or
         (o.override_library and o.override_library.reference and o.override_library.reference.name == name)]
    c = [o for o in c if o.library is None]
    assert len(c) == 1, 'no single editable object %r (%d): %s' % (
        name, len(c), [(o.name, [col.name for col in getattr(o, 'users_collection', [])])
                       for o in c])
    return c[0]


def _has_local(name):
    """True if the shot holds an editable (local or override) object of this name."""
    return any(o.library is None and (o.name == name or (o.override_library and o.override_library.reference
               and o.override_library.reference.name == name)) for o in bpy.data.objects)


# ------------------------------------------------------------------ layers
def L0_render(sc, d):
    r = spec(d, 'render')
    sc.name = r['name']; sc.frame_start, sc.frame_end = r['frame_start'], r['frame_end']
    bad = [x for x in render_preset.apply(sc, threads=2) if not x[1] and x[0] != 'dof off']
    assert not bad, bad
    sc.view_settings.look = r['look']; sc.view_settings.exposure = r['exposure']; sc.view_settings.gamma = r['gamma']
    sc.render.film_transparent = r['film_transparent']
    w = bpy.data.worlds.get(r['world']['name']) or bpy.data.worlds.new(r['world']['name'])
    w.use_nodes = False; w.color = r['world']['color']; sc.world = w
    for name, f in r['markers']:
        sc.timeline_markers.new(name, frame=f)
    for k, v in r['scene_props'].items():
        sc[k] = v
    log('L0 render ok', r['frame_start'], r['frame_end'])


def set_library(s):
    """KIT-SETS-OPTIONAL (Dec 26 2026, Unit 5 is inside the computer: no workshop). The static set is linked only when
    sets.json declares it. Declared = sets.library is an object (Units 1-4: kit/workshop_set.blend, today's path,
    unchanged). Declared absent = the key present with value null AND a non-empty library_reason naming why this unit
    has no set; a rigid mover (instanced from the set library) is then refused by name. A MISSING library key still
    raises KeyError 'library' exactly as before (dryrun known-bad 'delete sets.library -> L1 gap'); any other value
    (string, list, empty object) refuses by name. Returns the library dict or None."""
    lib = s['library']
    if lib is None:
        why = s.get('library_reason')
        assert isinstance(why, str) and why.strip(), \
            ('sets.library is null but sets.library_reason is missing: name why this unit links no set', why)
        movers = (s.get('groups') or {}).get('rigid_movers')
        assert not movers, ('sets.library is null but sets.groups.rigid_movers declares movers instanced from the '
                            'set library', sorted(movers) if isinstance(movers, dict) else movers)
        return None
    assert isinstance(lib, dict) and lib, ('sets.library must be an object {path, collection} or null', lib)
    return lib


def dictionary_declared(d):
    """KIT-SETS-OPTIONAL: dictionary_rig.json is read only when sets.groups.rigged_assets declares a rigged asset
    (Units 1-4 all declare 'dictionary': today's path, unchanged). Not declared + a dictionary_rig.json on disk
    refuses by name (a declared file nobody builds is a silent drop); declared + file missing fails at spec() by name."""
    ra = spec(d, 'sets')['groups']['rigged_assets']
    if ra:
        return True
    assert not os.path.exists(os.path.join(d, 'dictionary_rig.json')), \
        ('dictionary_rig.json present but sets.groups.rigged_assets declares no rigged asset (nothing would build it)',
         d)
    return False


def L1_sets(sc, d):
    s = spec(d, 'sets')
    slib = set_library(s)
    if slib is None:   # KIT-SETS-OPTIONAL: unit declares no set (Unit 5, inside the computer)
        out = dict(static=None, movers={})
        log('L1 sets: no set library declared (%s)' % s['library_reason'])
        lib = None
    else:
        lib = R(slib['path'])
        coll = asset_place.link_static_set(sc, lib, slib['collection'])
        # Presence-keyed static-set members (spec_eval.static_hide_carriers:
        # U4 CRT shell hidden while the camera is inside the CRT) need an
        # editable carrier for L4b hide keys. Library override of the set
        # collection hierarchy is Blender's documented route (manual, Library
        # Overrides); units declaring none keep the plain linked set.
        hide_name = E.hide_layer_name(d)
        carriers = E.static_hide_carriers(
            spec(d, hide_name) if hide_name else None,
            spec(d, 'layout')['objects'])
        if carriers:
            ov = coll.override_hierarchy_create(
                sc, bpy.context.view_layer, do_fully_editable=True)
            assert ov is not None, ('static set override failed', carriers)
            if coll.name in [c.name for c in sc.collection.children]:
                sc.collection.children.unlink(coll)
            if ov.name not in [c.name for c in sc.collection.children]:
                sc.collection.children.link(ov)
            coll = ov
            log('L1 static set overridden for hide carriers', carriers)
        out = dict(static=coll, movers={})
    rig = spec(d, 'anim')
    for g, v in s['groups']['rigid_movers'].items():
        cname = v.get('collection') or v['how'].split("'")[1]
        root = v['members'][0]
        emp = asset_place.instance_rigid(sc, lib, cname, 'Instance | ' + root)
        place_like(emp, spec(d, 'layout')['objects'][root])
        lc = emp.instance_collection
        # contract: the asset collection's instance_offset is its root's rest location (root rest rot 0, scale 1)
        bpy.context.view_layer.update()  # linked collection is not in the scene: matrix_world is zero until evaluated
        rest = [o for o in lc.all_objects if o.name == root][0]
        assert rest.matrix_world.to_3x3().is_identity, '%s rest must have no rotation/scale' % root
        assert (rest.matrix_world.translation - lc.instance_offset).length < 1e-6, \
            '%s instance_offset must equal %s rest location' % (cname, root)
        out['movers'][root] = emp
    for g, v in s['groups']['rigged_assets'].items():
        dr = spec(d, 'dictionary_rig')
        ov = asset_place.override_rigged(sc, bpy.context.view_layer, R(dr['asset']), v.get('collection', 'Dictionary'))
        ctl = asset_place.controls(ov, dr['control_object'])
        for prop, r in dr['rig'].items():
            fc = fcurve(ctl, '["%s"]' % prop, 0, 'DICT | controls Action')
            write_keys(fc, [S.key(k[0], k[1], {0: 'CONSTANT', 1: 'LINEAR', 2: 'BEZIER'}[int(k[2])], (k[3], k[4]), (k[5], k[6]))
                            for k in r['control_keys']])
        out['dictionary'] = ov
    log('L1 sets ok: static', out['static'].name if out['static'] is not None else None,
        'movers', list(out['movers']), 'rigged', 'dictionary' in out)
    return out


def L2_assets(sc, d):
    a = spec(d, 'assets')
    lib = R(a['library']); out = {}
    # U2-BUILDER-DUP-OWNER: a declared animated_root is ONE override hierarchy
    # at the asset root collection (its child collections are the animated
    # groups). Overriding interdependent group collections separately
    # duplicates every shared ancestor as a second editable object (GEN
    # 08:02 Dec 25 2026: 2x 'Assignment | canoe'). Declaration shape/groups
    # fail closed in check_expect.animated_root_plan, same oracle the
    # selftest/roundtrip owner-resolution check uses.
    root = X.animated_root_plan(a)
    root_ov = None
    if root is not None:
        root_ov = asset_place.link_collection(lib, root['collection']) \
            .override_hierarchy_create(sc, bpy.context.view_layer, do_fully_editable=True)
        assert root_ov is not None and root_ov.override_library is not None, root['collection']
    for g, v in a['groups'].items():
        if v['animated']:
            if root is not None:
                out[g] = root_ov
                continue
            ov = asset_place.link_collection(lib, v['collection']).override_hierarchy_create(
                sc, bpy.context.view_layer, do_fully_editable=True)
            assert ov is not None and ov.override_library is not None, g
            out[g] = ov
        else:
            out[g] = asset_place.link_collection(lib, v['collection'])
            if out[g].name not in sc.collection.children:
                sc.collection.children.link(out[g])
    import ink_dash
    for p in a['procedural']:
        ds = json.load(open(R(p['spec'])))
        col = bpy.data.collections.new('U1 | procedural'); sc.collection.children.link(col)
        par = local_obj(ds['parent']) if ds['parent'] else None
        mat = bpy.data.materials.get(ds['material']) or [m for m in bpy.data.materials if m.name == ds['material']][0]
        for st in ds['strokes']:
            ink_dash.make_stroke(st['name'], st['points'], par, mat, st['dash'], st['gap'], st['phase'], ds['radius'],
                                 col, reveal_keys=[tuple(x) for x in st['reveal_keys']])
    log('L2 assets ok', len(out), 'groups; procedural', len(a['procedural']),
        '; animated root', root['collection'] if root else 'per-group')
    return out


def L3_desk_words(sc, d, sets_out):
    """LIB-DESKWORDS: each desk word is a rigid mover (linked collection instanced by a local empty that takes the
    root's keys); the numeral glint is the instancer attribute 'glint' read by Attribute(Instancer) in the library.
    A unit declaring desk_words decision 'omit' (Unit 2) builds nothing here; an unknown
    decision or malformed declaration fails closed in check_expect.desk_words_plan."""
    dw = X.desk_words_plan(spec(d, 'assets'))
    if dw is None:
        log('L3 desk words omitted by spec decision'); return
    lay = spec(d, 'layout')
    col = bpy.data.collections.new('U1 | desk words'); sc.collection.children.link(col)
    for w, v in dw['words'].items():
        emp = asset_place.instance_rigid(sc, R(dw['library']), v['collection'], v['instancer'], parent_coll=col)
        place_like(emp, lay['objects'][v['root']])
        sets_out['movers'][v['root']] = emp
    g = dw['glint']; emp = bpy.data.objects[g['instancer']]
    emp[g['prop']] = 0.0
    write_keys(fcurve(emp, '["%s"]' % g['prop'], 0, emp.name + ' Action'), lkeys(g['keys']))
    log('L3 desk words ok', len(dw['words']), 'instancers; glint keyed on', emp.name)


def _resolve_value(idb, path, index):
    v = idb.path_resolve(path)
    return float(v[index]) if hasattr(v, '__len__') else float(v)


def _static_source(ch, cam_name):
    """Read-only owner of a static channel that has no editable ID in the shot (linked set/mover member, material
    of a linked asset, camera built later by its rig). Returns (idb, reason) or (None, reason) to skip."""
    if ch['owner'] == cam_name:
        return None, 'camera rotation comes from the camera rig (Track To)'
    if ch['owner_kind'] == 'MATERIAL':
        ms = [m for m in bpy.data.materials if m.name == ch['owner']]
        assert len(ms) == 1, ('static material owner not found once', ch['owner'], len(ms))
        return ms[0].node_tree, 'linked material'
    obs = [o for o in bpy.data.objects if o.name == ch['owner']]
    assert len(obs) == 1, ('static owner not found once', ch['owner'], len(obs))
    ob = obs[0]
    return {'OBJECT': ob, 'DATA': ob.data}[ch['owner_kind']], 'linked object'


def dash_spec(d):
    """The declared ink-dash spec dict, or the empty dash when none is declared.
    Detection = check_expect.dash_entry (ANY assets.procedural entry, whatever its
    naming), the same oracle verify_dash uses: Unit 2 declares procedural=[] by
    design, so L4_anim/hide_plan must derive an empty replaces set, never index
    procedural[0] (U2-BUILDER-L4-DASH: GEN build died IndexError there). A declared
    entry whose spec is missing or malformed fails closed by name."""
    ent = X.dash_entry(spec(d, 'assets'))
    if ent is None:
        return dict(replaces=[], strokes=[])
    assert ent.get('spec') and os.path.exists(R(ent['spec'])), \
        ('ink-dash declared but spec missing', ent.get('job'), ent.get('spec'))
    ds = json.load(open(R(ent['spec'])))
    assert isinstance(ds, dict) and isinstance(ds.get('replaces'), list) \
        and all(isinstance(x, str) for x in ds['replaces']) \
        and isinstance(ds.get('strokes'), list), \
        ('ink-dash spec malformed (replaces/strokes)', ent['spec'])
    return ds


# ---- KIT-WIRE-ARROW-LAYER (Dec 25, 2026): arrow/grid/leader layer from kit/arrow_layer.py ----
def arrow_material_names(plan):
    """Every material the arrows layer resolves by name: arrow shaft bands + head, leader line."""
    names = set()
    for p in plan['arrows']:
        names.update(p['material']['shaft'] + [p['material']['head']])
        if p.get('pin'): names.add(p['pin']['material'])
        if p.get('edge'): names.add(p['edge']['material'])
    names.update(it['material'] for it in plan['leaders'])
    names.update(p['material'] for p in plan.get('axis_dashes') or [])
    names.update(p['material'] for p in plan.get('curve_arcs') or [])
    bend = plan.get('bend') or {}
    names.update(p['material'] for p in (bend.get('arcs') or []) + (bend.get('dashes') or [])
                 + (bend.get('glow') or []) + ([bend['common']] if bend.get('common') else []))
    return sorted(names)


def L2c_link_arrow_materials(sc, d, plan):
    """Arrow-only materials sit in the assets library with a fake user and no object user, so the collection link
    never brings them (REV-U3-ASSETS-ARROW-MATERIALS: 13/41 arrive that way). Link exactly the missing names from the
    assets library before arrow_layer.resolve_material; a name the library lacks refuses by name."""
    a = spec(d, 'assets')
    lib = R(a['library'])
    want = sorted(set(arrow_material_names(plan)) | {p['owner'] for p in spec(d, 'look')['params']})  # look owners too (BC-1 sheen)
    have = {m.name for m in bpy.data.materials}
    missing = [n for n in want if n not in have]
    if missing:
        with bpy.data.libraries.load(lib, link=True) as (src, dst):
            absent = [n for n in missing if n not in src.materials]
            dst.materials = [n for n in missing if n in src.materials]
        if absent and a.get('arrow_materials_library'):
            # U4-SPEC-MERGE Dec 26 2026: the 12 shared boats keep Unit 3 GEN arrow materials (no colour jump at
            # the 3->4 join) and u4_props.blend does not carry them; the spec declares the sibling library that
            # does. A name in neither library still refuses by name.
            lib2 = R(a['arrow_materials_library'])
            with bpy.data.libraries.load(lib2, link=True) as (src, dst):
                still = [n for n in absent if n not in src.materials]
                assert not still, ('arrow materials in neither library', lib, lib2, still)
                dst.materials = absent
        elif absent:
            assert not absent, ('arrow materials not in the assets library', lib, absent)
    log('L2c arrow materials: declared', len(want), 'already in shot', len(want) - len(missing), 'linked', len(missing))
    return missing


def L2c_arrows(sc, d):
    """Map arrows + history rods as rigs from spec arrows.json, the one Hub, leaders (kit/arrow_layer.py).
    Runs after L3_desk_words and BEFORE L4_anim / L4b_hide so anim and hide rows on arrow-built objects bind by name.
    Unit without arrows.json (Unit 1/2): no-op, returns None, touches nothing."""
    plan = AL.plan_layer(d)
    if plan is not None:
        L2c_link_arrow_materials(sc, d, plan)
    return AL.layer_arrows(bpy, sc, d, log)


def L6c_grid(sc, ap, cam):
    """One linked kit master grid instance on the Hub (after L6_camera: its screen-width modifier reads the camera)."""
    return AL.layer_grid(bpy, sc, ap, cam, log)
# ---- end KIT-WIRE-ARROW-LAYER ----


def L4_anim(sc, d, sets_out, ap=None):
    a = spec(d, 'anim'); s = spec(d, 'sets'); n = 0; checked = []
    # head_z input-only q pair (U4-KIT-TIPZ): Head location[0] + Length scale[0] stay in
    # anim.json as the q source/cross-check and are never keyed here -- the arrows builder
    # wrote replacement keys. Skip exactly plan input_only_anim (replaced_by precedent);
    # derive from the arrows plan when the caller did not pass it, so old callers stay right.
    if ap is not None:
        input_only = set(ap['plan'].get('input_only_anim') or ())
    else:
        layer = AL.plan_layer(d)
        input_only = set(layer.get('input_only_anim') or ()) if layer else set()
    skipped_input_only = 0
    movers = sets_out['movers']
    rig_actions = set(spec(d, 'dictionary_rig')['owners']) if dictionary_declared(d) else set()
    dash = set(dash_spec(d)['replaces'])
    cam_name = spec(d, 'camera').get('object')
    for ch in a['channels'] + a['static']:
        if (ch.get('owner'), ch.get('path'), ch.get('index')) in input_only:
            skipped_input_only += 1
            continue  # head_z q source: read by the plan, replacement keys builder-written
        if ch['action'] in rig_actions or ch['owner'] in dash or ch.get('replaced_by'):
            continue  # driven inside the dictionary asset / replaced by a procedural stroke
        if ch.get('keys') is None and ch['owner'] not in movers and (
                ch['owner_kind'] == 'MATERIAL' or ch['owner'] == cam_name or not _has_local(ch['owner'])):
            # static value on data the shot cannot (and must not) edit: the library already stores it - prove it
            src, why = _static_source(ch, cam_name)
            if src is not None:
                got = _resolve_value(src, ch['path'], ch['index'])
                assert abs(got - ch['value']) <= 1e-6, ('static value differs in its library', ch['owner'],
                                                         ch['path'], ch['index'], got, ch['value'])
            checked.append((ch['owner'], ch['path'], ch['index'], why))
            continue
        if ch['owner'] in movers:
            idb = movers[ch['owner']]
        else:
            ob = local_obj(ch['owner'])
            if ch['owner_kind'] == 'DATA':
                # U1-SMOKE-CURVE: animated object data is exposed in the library as an object property driving the
                # data (kit/rigs.expose_data_channel); the shot keys that property on the object override.
                pname = rigs.DATA_PROP % (ch['path'], ch['index'])
                assert pname in ob.keys(), ('object data not exposed in the library (session1_extract 4b)',
                                            ch['owner'], ch['path'])
                assert ob.data.override_library is not None and ob.data.library is None, \
                    ('curve data not overridden: the library driver must make it an intermediary', ch['owner'])
                if ch.get('keys') is None:
                    ob[pname] = ch['value']; continue
                fc = fcurve(ob, '["%s"]' % pname, 0, ch['action'] + ' | data controls')
                write_keys(fc, ch['keys'], ch.get('extend', 'CONSTANT')); n += 1
                continue
            idb = {'OBJECT': ob, 'SHAPE_KEY': getattr(ob.data, 'shape_keys', None)}[ch['owner_kind']]
        if ch.get('keys') is None:     # static value (dead keys removed)
            prop = idb.path_resolve(ch['path'])
            if hasattr(prop, '__len__'):
                prop[ch['index']] = ch['value']
            else:
                exec_path = ch['path'].rsplit('.', 1)
                setattr(idb.path_resolve(exec_path[0]) if len(exec_path) == 2 else idb, exec_path[-1], ch['value'])
            continue
        fc = fcurve(idb, ch['path'], ch['index'], ch['action'])
        write_keys(fc, ch['keys'], ch.get('extend', 'CONSTANT')); n += 1
    log('L4 static values proven in their libraries (not editable in the shot):', len(checked))
    if input_only:
        log('L4 head_z input-only channels skipped (q source, builder-keyed):', skipped_input_only)
        assert skipped_input_only == len(input_only), \
            ('head_z input-only channels not all present in anim.json', skipped_input_only, sorted(input_only))
    log('L4 anim ok', n, 'channels')


def hide_plan(d):
    """Pure plan (kit/spec_eval.hide_plan) for the unit's own *-hide-render.json layer
    (u1-hide-render, u2-hide-render, ...; REV-U2-SPEC item 2: never hardcoded to Unit 1);
    None if the unit has none. Two hide layers refuse (spec_eval.hide_layer_name)."""
    name = E.hide_layer_name(d)
    if name is None:
        return None
    s = spec(d, 'sets'); a = spec(d, 'assets')
    dash = dash_spec(d)
    dm = s.get('groups', {}).get('rigged_assets', {}).get('dictionary', {}).get('members', [])
    frame_end = spec(d, 'render')['frame_end']   # spec's own range; no Unit 1 fallback
    plan = E.hide_plan(spec(d, name), a, s, dash, dm, frame_end=frame_end)
    plan['late'] = []   # carriers built after L4b_hide: stated here, keyed by their own layer

    def state(carrier, hidden):
        both = sorted((plan['keyed'].get(carrier) or []) + hidden)
        merged = []
        for a_, b_ in both:
            if merged and a_ <= merged[-1][1] + 1:
                merged[-1][1] = max(merged[-1][1], b_)
            else:
                merged.append([a_, b_])
        plan['keyed'][carrier] = merged

    # Leader lines carry their own presence keys from the arrows layer (enter: hidden
    # until enter.frame-1; exit: hidden from exit.frame+exit.frames+1, fades.key_fade).
    # The plan must state them or verify_hide's listing judges them undeclared
    # (U4 C1: fine leaders before f604, early leaders after f17).
    if os.path.exists(os.path.join(d, 'leaders.json')):
        ld = spec(d, 'leaders')
        for it in (ld.get('items') or []) + (ld.get('more_items') or []):
            ent, ex = it.get('enter') or {}, it.get('exit')
            drawn = [max(1, int(ent.get('frame', 1))),
                     int(ex['frame']) + int(ex['frames']) if ex else frame_end]
            hidden = ([[1, drawn[0] - 1]] if drawn[0] > 1 else []) + \
                     ([[drawn[1] + 1, frame_end]] if drawn[1] < frame_end else [])
            if hidden:
                state(it['id'], hidden)
    # Axis dashes (KIT-HIDE-AXIS-DASH, H205): built in L6c, after L4b_hide, because
    # their GN group reads the camera; build_axis_dashes keys hide_render from
    # drawn_runs. A hide-spec row therefore broke L4b carrier resolution (U6 measured,
    # reverted) and verify_hide's listing judged the dashes undeclared. State them
    # here like leaders -- hidden = complement of drawn_runs, the same runs
    # build_axis_dashes keys -- and mark them late so L4b skips the not-yet-built
    # carriers; verify_hide runs after L6c and judges them with no skip. Units
    # without axis_dashes state nothing and are unchanged.
    if os.path.exists(os.path.join(d, 'arrows.json')):
        arrows = json.load(open(os.path.join(d, 'arrows.json')))
        for p in AL.plan_axis_dashes(arrows):
            hidden, nxt = [], 1
            for a_, b_ in p['drawn_runs']:   # complement within [1, frame_end]
                if a_ > frame_end:
                    break
                if a_ > nxt:
                    hidden.append([nxt, a_ - 1])
                nxt = max(nxt, min(b_, frame_end) + 1)
            if nxt <= frame_end:
                hidden.append([nxt, frame_end])
            state(p['names']['line'], hidden)
            plan['late'].append(p['names']['line'])
    plan['late'] = sorted(plan['late'])
    return plan


def hide_carrier(name):
    """Editable object that carries render visibility: instancer empty / local stroke / override."""
    ob = bpy.data.objects.get(name)
    if ob is not None and ob.library is None and ob.override_library is None:
        return ob                      # local: instancer empty, ink-dash stroke
    return local_obj(name)


def L4b_hide(sc, d):
    """REV-U1-SCALEHIDE / U1-HIDE-RENDER: absence = Object > Visibility > Show in Renders off (Object.hide_render,
    animatable; Blender 4.3 manual Object Properties > Visibility), CONSTANT keys from the spec runs. Linked instances
    get ONE channel on their instancer empty (a render-hidden instancer renders none of its instances); the dash
    strokes take the 12 replaced dash objects' runs; dictionary leaves are keyed on their own (made editable)
    overrides of the linked dictionary asset. hide_viewport is forced False on carriers, so viewport
    depsgraph dumps (kit/eval_state) still compare every object with FIX1. Scale keys stay for visible grow/shrink."""
    plan = hide_plan(d)
    if plan is None:
        log('L4b hide: no hide layer'); return None
    # U1-DICT-LIB: the dictionary asset holds no visibility driver (keyed hide_render is the documented
    # way, REV-U1-SCALEHIDE); the three 'B002 | turning leaf n' overrides are keyed carriers like every
    # other object. Their runs equal the leaf_n spans (asserted in build_dictionary.py and spec proof
    # dict-hide-keys-proof.json). Keying itself is asset_place.key_presence, the one path (also used by
    # check_dictionary.py); L4b only resolves carriers and turns runs into transition keys.
    assert not plan['driven'], ('visibility drivers are not used; key these', sorted(plan['driven']))
    late = set(plan.get('late') or [])
    assert late <= set(plan['keyed']), ('late hide carriers not stated in the plan', sorted(late - set(plan['keyed'])))
    for name, runs in plan['keyed'].items():
        if name in late:
            continue   # built after L4b (axis dashes in L6c): its own layer keys hide_render
        keys, prev = [], None
        for f in range(sc.frame_start, sc.frame_end + 1):
            v = 1.0 if E.in_runs(runs, f) else 0.0
            if v != prev:
                keys.append((float(f), v)); prev = v
        asset_place.key_presence(hide_carrier(name), keys)
        # A carrier extracted with hide_viewport True (U4 B001/B007/B048) would vanish
        # from viewport depsgraph dumps; presence is hide_render only (verify_hide).
        hide_carrier(name).hide_viewport = False
    log('L4b hide ok: keyed', len(plan['keyed']) - len(late), 'carriers; late (keyed by their own layer)',
        sorted(late), '; driven in asset', len(plan['driven']), '; dropped (replaced)', len(plan['dropped']))
    return plan


def verify_hide(sc, d, dg, plan, driven_seen):
    """Asserts: (1) each keyed hide_render channel equals its runs on every frame (fcurve.evaluate, Blender's own
    evaluation); (2) each driven leaf's evaluated hide_render equals its runs on every frame (collected in verify's
    full-frame loop); (3) at the spec's hide frames (check_expect.hide_frames) the render-hidden
    listing of the scene equals the plan exactly;
    (4) hide_viewport is False and un-animated on every carrier."""
    if plan is None:
        return None
    bad = []
    for name, runs in plan['keyed'].items():
        ob = hide_carrier(name)
        fc = ob.animation_data.action.fcurves.find('hide_render') \
            if ob.animation_data and ob.animation_data.action else None
        if fc is None:   # late carriers included: verify runs after L6c, no skip
            bad.append(('no hide_render curve', name)); continue
        for f in range(sc.frame_start, sc.frame_end + 1):
            if (fc.evaluate(f) >= 0.5) != E.in_runs(runs, f):
                bad.append(('keyed', name, f)); break
        if ob.hide_viewport or (ob.animation_data and ob.animation_data.action.fcurves.find('hide_viewport')):
            bad.append(('hide_viewport used', name))
    for name, runs in plan['driven'].items():
        seen = driven_seen.get(name, {})
        if len(seen) != sc.frame_end - sc.frame_start + 1:
            bad.append(('driven not sampled every frame', name, len(seen)))
        for f, h in seen.items():
            if h != E.in_runs(runs, f):
                bad.append(('driven', name, f)); break
    helpers = X.rig_helpers(spec(d, 'camera'))
    for n in helpers:  # helpers: hidden, static (never keyed), never hide_viewport
        h = bpy.data.objects[n]
        if not h.hide_render or h.hide_viewport or (h.animation_data and h.animation_data.action):
            bad.append(('rig helper not static render-hidden', n))
    listing = {}
    for f in X.hide_frames(spec(d, 'render'), spec(d, 'anim')):
        sc.frame_set(f)
        hidden = {o.name for o in sc.objects if o.evaluated_get(dg).hide_render}
        want = X.hide_listing(plan, helpers, f, carrier=lambda n: hide_carrier(n).name)
        listing[f] = len(hidden)
        if hidden != want:
            bad.append(('listing', f, sorted(hidden - want)[:5], sorted(want - hidden)[:5]))
    log('VERIFY hide_render bad', len(bad), bad[:10], 'listing', listing)
    assert not bad, 'hide_render differs from spec: %s' % bad[:10]
    return dict(keyed=len(plan['keyed']), driven=len(plan['driven']), listing=listing)


def exposed_param(sock):
    """How a library exposes an animated material input (Attribute node, type View Layer):
    direct  Attribute -> input         : input = prop          -> keys are absolute (rest 0)
    offset  Math ADD(Attribute, rest)  : input = rest + prop   -> keys are value - rest
    Returns (prop_name, rest). Fails loudly when the input is not exposed (library not prepared)."""
    assert sock.is_linked, 'material input not exposed: %s' % sock.path_from_id()
    n = sock.links[0].from_node
    if n.bl_idname == 'ShaderNodeAttribute':
        assert n.attribute_type == 'VIEW_LAYER', n.attribute_type
        return n.attribute_name, 0.0
    assert n.bl_idname == 'ShaderNodeMath' and n.operation == 'ADD', (n.bl_idname, getattr(n, 'operation', None))
    a = [i for i in n.inputs[:2] if i.is_linked and i.links[0].from_node.bl_idname == 'ShaderNodeAttribute']
    r = [i for i in n.inputs[:2] if not i.is_linked]
    assert len(a) == 1 and len(r) == 1, 'ADD node must be Attribute + constant rest'
    at = a[0].links[0].from_node
    assert at.attribute_type == 'VIEW_LAYER', at.attribute_type
    return at.attribute_name, r[0].default_value


def look_groups(params):
    """Group look params by the material input they animate: (owner, node, input) -> {component: param}.
    A colour input carries one param per RGB component (prop 'look|<mat>|<node>|<input>|<component>');
    a scalar input carries component 0 only. Blender 4.3 ShaderNodeCombineColor has three inputs
    (Red/Green/Blue, no Alpha -- measured in the U2-ASSETS session, Dec 25 2026), so component 3
    (alpha) is refused by name: a dead flat alpha belongs in the spec's static channels, asserted
    dead at extraction, never keyed. A component outside 0..2, a duplicate component, or a prop
    whose suffix disagrees with the param's own index fails by name -- never keyed onto a wrong prop."""
    groups = {}
    for ch in params:
        if ch.get('replaced_by'):
            continue  # e.g. LIB-DESKWORDS glint: instancer attribute, keyed in L3
        node, inp, idx = ch['prop'].rsplit('|', 3)[1:]
        assert idx.isdigit() and int(idx) in (0, 1, 2), \
            ('look component index outside 0..2 (Combine Color is RGB, no Alpha)', ch['prop'])
        assert inp.isdigit(), ('look input index not a number', ch['prop'])
        assert ch.get('index', int(idx)) == int(idx), ('look index disagrees with prop', ch['prop'], ch.get('index'))
        g = groups.setdefault((ch['owner'], node, int(inp)), {})
        assert int(idx) not in g, ('duplicate look component', ch['prop'])
        g[int(idx)] = ch
    return groups


def _look_attr(nt, prop, rest):
    """Attribute(View Layer, prop) -> Math ADD(rest): the exposed-param shape exposed_param reads back,
    so a setup built here and one prepared in a library are indistinguishable to the keying below."""
    at = nt.nodes.new('ShaderNodeAttribute'); at.name = 'Look attr | ' + prop
    at.attribute_type = 'VIEW_LAYER'; at.attribute_name = prop
    ad = nt.nodes.new('ShaderNodeMath'); ad.name = 'Look add | ' + prop
    ad.operation = 'ADD'; ad.inputs[1].default_value = rest
    nt.links.new(at.outputs['Fac'], ad.inputs[0])
    return ad.outputs['Value']


def ensure_look_input(mat, node, inp, group):
    """{component: (prop, rest)} for one animated material input, with the node setup that actually
    drives it. Prepared library (Unit 1 scalar, or a colour input fed by Combine Color whose
    Red/Green/Blue inputs are each exposed (Blender 4.3 Combine Color has no Alpha input)) is read back and the exposed prop must be the
    spec's prop. Unprepared input on an EDITABLE material (local or override): build the setup --
    colour: one Attribute+ADD(rest) per animated component into a Combine Color (unanimated
    components keep the socket's rest default), scalar: Attribute+ADD(rest) straight in -- rest is
    the socket's stored default, so the material renders unchanged until the keyed prop moves.
    Unprepared input on a LINKED material fails by name: prepare it in its asset library
    (fades.ensure_fade_material precedent), never edit a library from the shot."""
    sock = mat.node_tree.nodes[node].inputs[inp]
    if sock.is_linked:
        src = sock.links[0].from_node
        if src.bl_idname == 'ShaderNodeCombineColor':
            out = {}
            for idx, ch in sorted(group.items()):
                prop, rest = exposed_param(src.inputs[idx])
                assert prop == ch['prop'], ('exposed look prop differs from spec', mat.name, node, inp, idx, prop)
                out[idx] = (prop, rest)
            return out
        assert set(group) == {0}, ('colour look input exposed as one scalar, not per component',
                                   mat.name, node, inp, sorted(group))
        prop, rest = exposed_param(sock)
        assert prop == group[0]['prop'], ('exposed look prop differs from spec', mat.name, node, inp, prop)
        return {0: (prop, rest)}
    assert mat.library is None, ('look material not exposed in its library (prepare it in the asset '
                                 'session)', mat.name, node, inp)
    nt = mat.node_tree
    dv = sock.default_value
    if hasattr(dv, '__len__'):
        assert len(dv) >= 4, ('colour look default is not RGBA', mat.name, node, inp, list(dv))
        # Combine Color outputs alpha 1.0: a rest alpha other than 1 would change the
        # picture by building this setup, so refuse it by name instead of silently.
        assert float(dv[3]) == 1.0, ('colour look rest alpha is not 1.0, Combine Color '
                                     'cannot carry it', mat.name, node, inp, float(dv[3]))
        comb = nt.nodes.new('ShaderNodeCombineColor'); comb.name = 'Look colour | %s|%d' % (node, inp)
        out = {}
        for idx in range(3):
            if idx in group:
                nt.links.new(_look_attr(nt, group[idx]['prop'], float(dv[idx])), comb.inputs[idx])
                out[idx] = (group[idx]['prop'], float(dv[idx]))
            else:
                comb.inputs[idx].default_value = float(dv[idx])
        nt.links.new(comb.outputs['Color'], sock)
        return out
    assert set(group) == {0}, ('scalar look input carries colour components', mat.name, node, inp, sorted(group))
    nt.links.new(_look_attr(nt, group[0]['prop'], float(dv)), sock)
    return {0: (group[0]['prop'], float(dv))}


def L5_look(sc, d):
    """Animated material values: keys on the named view-layer property the material's Attribute node
    reads (Blender 4.3 manual, Shader nodes > Input > Attribute, type View Layer), one prop per
    animated component -- a colour input is three RGB props through a Combine Color, never one scalar
    prop keyed four times. Rest comes from the library/socket default (ensure_look_input)."""
    lk = spec(d, 'look'); vl = bpy.context.view_layer; n = 0
    for (owner, node, inp), group in look_groups(lk['params']).items():
        mat = [m for m in bpy.data.materials if m.name == owner]
        if len(mat) > 1:  # override hierarchy made a local copy beside the linked original
            # (U4 B048 glow): key the editable local one the drawn override objects use
            local = [m for m in mat if m.library is None]
            assert len(local) == 1, (owner, len(mat), len(local))
            mat = local
        assert len(mat) == 1, owner
        for idx, (prop, rest) in sorted(ensure_look_input(mat[0], node, inp, group).items()):
            path = asset_place.expose_param(vl, prop, 0.0)
            fc = fcurve(sc, path, 0, 'Look | ' + sc.name)
            write_keys(fc, group[idx]['keys'], group[idx].get('extend', 'CONSTANT'), dy=rest); n += 1
    log('L5 look ok', n, 'params (keys on view-layer props read by Attribute nodes)')


def L5b_fades(sc, d, plan=None):
    """Fades layer (kit/fades.py, one view layer): apply every group with fades.apply_spec and
    ensure_fade_material on each distinct member material. No fades.json (Unit 1) -> None, build
    unchanged. A linked library material is never edited per shot: it must already carry the fade
    mix node from its asset session, else the build fails here (fades_applied_problems), as it
    does if the layer exists but was not applied. Presence keys key_fade merges are folded back
    into the hide plan (spec_eval.merge_hidden_runs) so verify_hide checks the real curve."""
    if not os.path.exists(os.path.join(d, 'fades.json')):
        return None
    import fades as FD
    fs = spec(d, 'fades')
    probs = FD.check_spec(fs)
    assert not probs, ('fades spec invalid', probs)
    mat_results = {}
    for g in fs['groups']:
        ctl = hide_carrier(g['control'])
        members = list(ctl.children_recursive) if g['members'] == 'children_recursive' \
            else [hide_carrier(n) for n in g['members']]
        for ob in members:
            for slot in ob.material_slots:
                mat = slot.material
                if mat is None or mat.name in mat_results:
                    continue
                if mat.library is not None:
                    mat_results[mat.name] = 'present' if FD.NODE['mix'] in mat.node_tree.nodes \
                        else 'linked-unprepared'
                else:
                    mat_results[mat.name] = FD.ensure_fade_material(mat)
    rep = FD.apply_spec(fs, resolve=hide_carrier)
    probs = E.fades_applied_problems(fs, rep, mat_results)
    assert not probs, ('fades layer not applied', probs)
    if plan is not None:
        frame_end = spec(d, 'render')['frame_end']
        for g, r in zip(fs['groups'], rep):
            if not g.get('hide_after', True):
                continue
            ctl = hide_carrier(g['control'])
            members = list(ctl.children_recursive) if g['members'] == 'children_recursive' \
                else [hide_carrier(n) for n in g['members']]
            carriers = [ctl] if r['path'] == 'instancer' else \
                ([ctl] if ctl.type != 'EMPTY' else []) + \
                [m for m in members if m is not ctl and m.type != 'EMPTY']
            keys = [(g['first'], 0), (g['last'] + 1, 1)] if g['kind'] == 'exit' \
                else [(g['first'] - 1, 1), (g['first'], 0)]
            for c in carriers:
                plan['keyed'][c.name] = E.merge_hidden_runs(plan['keyed'].get(c.name), keys, frame_end)
    log('L5b fades ok', rep, 'materials', mat_results)
    return dict(report=rep, materials=mat_results)


def L6d_camera_children(sc, d, cam, ap=None):
    """U3-GEN-BUILD (Dec 25 2026): objects the layout parents to the unit camera (Unit 3: B033 photo, Flash) ride the
    BUILT camera. The props library cannot hold that parent (the camera is made by L6_camera, not linked), so the
    library leaves them unparented at their camera-local rest (-4.9 m below the set). Here each one takes
    parent = built camera with the layout's own matrix_parent_inverse (row-major, mathutils rows); its basis
    (loc/rot/scale + its anim) is untouched, so world = camera @ mpi @ basis exactly as in the reference.
    Declared by data (layout parent == camera object), never by name; a missing or non-editable object refuses.

    U3-BEAD-ON-ARROW: same pattern for arrows.arrow_children (validated in
    kit/arrow_layer.declared_arrow_children): a library prop that belongs to a built arrow
    (shimmer bead on Vector | speedboat) takes parent = the built arrow root with the
    declared mpi, basis untouched, so it rides the shaft at its authored local fraction
    and at the built arrow's seat height. A declared child whose object or built parent
    is missing/non-editable refuses by name, never silently stays off the shaft."""
    lay = spec(d, 'layout')['objects']; cn = spec(d, 'camera')['object']
    kids = sorted(n for n, o in lay.items() if o.get('parent') == cn)
    done = []
    for n in kids:
        o = local_obj(n)
        assert o is not None and o.library is None, ('camera child not an editable local/override object', n)
        o.parent = cam; o.parent_type = 'OBJECT'
        o.matrix_parent_inverse = Matrix(lay[n]['mpi'])
        assert o.parent == cam, ('camera parent did not take', n)
        done.append(n)
    arrow_done = []
    for e in ((ap or {}).get('plan') or {}).get('arrow_children') or []:
        o = local_obj(e['object']); par = local_obj(e['parent'])
        assert o is not None and o.library is None, \
            ('arrow child not an editable local/override object', e['object'])
        assert par is not None, ('arrow child built parent missing', e['object'], e['parent'])
        o.parent = par; o.parent_type = 'OBJECT'
        o.matrix_parent_inverse = Matrix(e['mpi'])
        assert o.parent == par, ('arrow parent did not take', e['object'], e['parent'])
        arrow_done.append(e['object'])
    log('L6d camera children ok', done, 'arrow children', arrow_done)
    return done + arrow_done


def L6e_facing(sc, d, cam):
    """KIT-TEXT-FACING (Dec 26 2026): declared label FONT faces the shot camera, rotation only
    (Hadi's world-space rule: text cards may turn to face the camera; position/size stay
    world-placed). The unit declares it in spec/<unit>-facing.json (asset_place.facing_plan
    validates: canonical Damped Track TRACK_Z method, FONT names in layout, census labels
    exactly, no anim rotation channels -- drum-engraved FONT is keyed, never constrained);
    each declared object's editable override gets the one constraint, target = built camera.
    No facing file (Units 1-5): no-op, nothing touched."""
    name = asset_place.facing_layer_name(d)
    if name is None:
        log('L6e facing: no facing layer declared'); return None
    names = asset_place.facing_plan(spec(d, name), spec(d, 'layout')['objects'], spec(d, 'anim'))
    for n in names:
        asset_place.apply_facing(local_obj(n), cam)
    log('L6e facing ok', len(names), 'label FONT Damped Track TRACK_Z to', cam.name, names)
    return dict(layer=name, objects=names)


def apply_camera_dof(sc, cd, c, rg):
    """Spec-declared depth of field (Hadi 18:28 Dec 26 2026, Unit 4: "the background must be blurry").
    camera.json dof_settings: focus 'aim' = focus object is the rig's aim empty (the point the camera tracks, so
    focus follows the subject through the dolly, no distance keys to drift); fstop_keys [[frame, f-stop], ...]
    keyed on the camera data (BEZIER). Refuses by name on any other shape."""
    ds = c.get('dof_settings')
    assert isinstance(ds, dict) and ds.get('focus') in ('aim', 'distance'), \
        ('camera dof true needs dof_settings.focus aim|distance', ds)
    def _keys(name):
        k = ds.get(name)
        assert isinstance(k, list) and k and all(isinstance(x, list) and len(x) == 2 and float(x[1]) > 0
                                                 for x in k), ('dof_settings.%s malformed' % name, k)
        return k
    keys = _keys('fstop_keys')
    sc['sz_camera_dof'] = True
    cd.dof.use_dof = True
    if ds['focus'] == 'aim':
        cd.dof.focus_object = rg['aim']
    else:
        for f, v in _keys('focus_keys'):
            cd.dof.focus_distance = float(v)
            cd.keyframe_insert('dof.focus_distance', frame=float(f))
    for f, v in keys:
        cd.dof.aperture_fstop = float(v)
        cd.keyframe_insert('dof.aperture_fstop', frame=float(f))
    ad = getattr(cd, 'animation_data', None)
    if ad and ad.action:
        for fc in ad.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'BEZIER'
    log('L6 camera dof ok focus', ds['focus'], 'fstop keys', keys)


def L6_camera(sc, d):
    c = spec(d, 'camera'); r = c['rig']
    col = bpy.data.collections.new('00  •  Camera & light'); sc.collection.children.link(col)
    cd = bpy.data.cameras.new(c['data']['name']); cd.lens = c['data']['lens']; cd.sensor_width = c['data']['sensor']
    cd.clip_start, cd.clip_end = c['data']['clip']; cd.shift_x, cd.shift_y = c['data']['shift']; cd.dof.use_dof = c['data']['dof']
    cam = bpy.data.objects.new(c['object'], cd); col.objects.link(cam); sc.camera = cam
    rg = rigs.camera_dolly_rig(sc, r, camera=cam, collection=col)   # U1-CAM-RIG (reviewed right way)
    if c['data']['dof']:
        apply_camera_dof(sc, cd, c, rg)
    # every object the rig made is declared by check_expect.camera_rig_objects (rails = static render-hidden helpers,
    # part of the expected listing); assert the build made exactly the declared set
    made = {rg['controller'].name, rg['aim'].name} | {o.name for o in rg['rails']}
    assert made == set(X.camera_rig_objects(r)), ('camera rig objects differ from declaration', made)
    log('L6 camera rig ok')
    return cam


def L6b_rigs(sc, d):
    """Rigs that run after layout + anim + look (anim.json 'rigs'): U1-PENCIL-PATH stroke follower."""
    out = []
    for r in spec(d, 'anim')['rigs']:
        if r['job'] == 'U1-PENCIL-PATH':
            ps = json.load(open(R(r['spec'])))
            for k in ('stroke', 'pencil', 'tilt_child'):   # the rig looks objects up by name: give it the overrides
                ps[k] = local_obj(ps[k]).name
            # U1-SMOKE-CURVE: the rig is built inside the prop library (session1_extract 4b,
            # rigs.stroke_follower_rig); the shot only keys the control and the pencil offsets.
            st, pen = bpy.data.objects[ps['stroke']], bpy.data.objects[ps['pencil']]
            assert st.data.library is None and st.data.override_library is not None, 'stroke curve not overridden'
            drv = [f for f in (st.data.animation_data.drivers if st.data.animation_data else [])
                   if f.data_path == 'bevel_factor_end']
            assert len(drv) == 1 and drv[0].driver.variables[0].targets[0].id == st, \
                'stroke bevel driver missing or still reads the linked object'
            assert any(c.type == 'FOLLOW_PATH' and c.target == st for c in pen.constraints), 'pencil Follow Path missing'
            rigs.stroke_follower_keys(sc, ps); out.append(r['job'])
        else:
            assert False, ('anim rig declared but builder has no such rig (fail closed)', r.get('job'))
    log('L6b rigs ok', out)


def L7_sound(sc, d):
    s = spec(d, 'sound'); se = sc.sequence_editor or sc.sequence_editor_create()
    for st in s['strips']:
        x = se.sequences.new_sound(st['name'], st['src'], st['channel'], st['start']); x.volume = st['volume']
    log('L7 sound ok', len(s['strips']), 'strips')


# ------------------------------------------------------------------ post-build proof (Blender's own evaluation)
def verify_facing(sc, d, cam, dg, frames, facing_result):
    """KIT-TEXT-FACING proof in-session: the declared labels carry exactly the one Damped
    Track TRACK_Z constraint to the shot camera and no undeclared object carries it
    (asset_place.facing_problems); at the proof frames each label's evaluated +Z (text
    normal) points at the camera (angle <= 1e-3 rad) while its evaluated location and
    scale still equal the spec composition (rotation only, world-fixed). Rotation is
    judged against the camera direction, never the reference: reference labels are exactly
    screen-parallel (R_label = R_camera) and Damped Track TRACK_Z deviates from that by
    degrees (REV-U6-SPEC-FONT-ROT archive: 4.237-21.429 deg at first drawn, max 25.007 deg),
    an intended difference the unit compare must declare (channel rotation, kind intended),
    not a rotation match to claim. No facing layer
    declared: only the undeclared-holder census runs."""
    names = list((facing_result or {}).get('objects') or [])
    objs = {n: local_obj(n) for n in names}
    probs = asset_place.facing_problems(names, objs, cam.name, all_objects=list(sc.objects))
    assert not probs, ('facing constraints differ from declaration', probs)
    if not names:
        log('VERIFY facing: no facing layer, no stray facing constraint')
        return None
    import math
    worst = 0.0
    lay, a = spec(d, 'layout'), spec(d, 'anim')
    for f in frames:
        sc.frame_set(f)
        cam_pos = cam.evaluated_get(dg).matrix_world.translation
        want = X.composition_targets(lay, a, f, names)
        for n in names:
            m = objs[n].evaluated_get(dg).matrix_world
            pos = m.translation
            to_cam = cam_pos - pos
            assert to_cam.length > 1e-9, ('facing object sits on the camera, facing undefined', n, f)
            z_axis = m.to_3x3().col[2]
            assert z_axis.length > 1e-12, ('facing object has zero world scale', n, f)
            cosang = max(-1.0, min(1.0, z_axis.normalized().dot(to_cam.normalized())))
            ang = math.acos(cosang)
            worst = max(worst, ang)
            assert ang <= 1e-3, ('facing object +Z does not point at the camera', n, f, ang)
            w = want[n]
            assert max(abs(pos[i] - w[i][3]) for i in range(3)) <= X.COMP_TOL, \
                ('facing object location moved (rotation only)', n, f, list(pos))
            got_scale = [m.to_3x3().col[i].length for i in range(3)]
            want_scale = [(w[0][i] ** 2 + w[1][i] ** 2 + w[2][i] ** 2) ** 0.5 for i in range(3)]
            assert max(abs(g - s) for g, s in zip(got_scale, want_scale)) <= X.COMP_TOL, \
                ('facing object scale changed (rotation only)', n, f, got_scale, want_scale)
    log('VERIFY facing', len(names), 'labels, worst +Z-to-camera angle %.2e rad at frames' % worst, frames)
    return dict(objects=names, worst_angle_rad=worst, frames=frames)


def verify(sc, d, cam, hplan=None, fades_result=None, facing_result=None):
    import numpy as np
    a = spec(d, 'anim'); lay = spec(d, 'layout'); c = spec(d, 'camera')
    worst = 0.0; worst_rot = 0.0
    dg = bpy.context.evaluated_depsgraph_get()
    frames = X.proof_frames(spec(d, 'render'), a)   # spec-derived (Unit 1: its reference frames, exact)
    Wd = {}
    drv = {n: local_obj(n) for n in (hplan or {}).get('driven', {})}; driven_seen = {n: {} for n in drv}
    for f in range(sc.frame_start, sc.frame_end + 1):
        sc.frame_set(f)
        for n, o in drv.items():
            driven_seen[n][f] = bool(o.evaluated_get(dg).hide_render)
        A = np.array(cam.evaluated_get(dg).matrix_world); B = X.camera_expected(c, lay, a, f)
        # position AND rotation vs the spec mirror, every frame (U2-VERIFY-CAM-ROT:
        # position alone cannot see an aim/remap/constraint rotation mismatch)
        pos_err, rot_err = X.assert_camera_matrix(A, B, f)
        worst = max(worst, pos_err); worst_rot = max(worst_rot, rot_err)
        if f in frames:
            Wd[f] = {o.name: np.array(o.evaluated_get(dg).matrix_world) for o in sc.objects if o.type != 'CAMERA'}
    log('VERIFY camera %s max pos err %.2e max rot err %.2e rad'
        % ('rig' if c.get('rig') else 'keyed', worst, worst_rot))
    # composition: every spec object's evaluated world matrix equals the spec at the proof frames; objects that
    # come in through a collection instance (rigid movers) are compared through the instance. Rig-flagged objects
    # have their own asserts below; their descendants stay in this check, expected from the reference composition
    # the rig reproduces (spec_eval.composition_expected) - layout+anim alone is a hybrid for a rig subtree,
    # because the rig replaces those anim channels and re-parents the root (U1-GEN-BUILD).
    # rigged roots: own asserts below; facing labels: rotation comes from the Damped Track
    # constraint, not layout rest, so verify_facing judges them (angle + location/scale)
    facing_names = set((facing_result or {}).get('objects') or [])
    names = [n for n in X.composition_names(lay) if n not in facing_names]
    bad = []; missing = set()
    alias = X.composition_aliases(spec(d, 'assets'), spec(d, 'sets'))
    for f in frames:
        W = X.composition_targets(lay, a, f, names)
        inst = {o.name: o for o in sc.objects if o.instance_type == 'COLLECTION' and o.instance_collection}
        for n in names:
            if n in Wd[f]:
                got = Wd[f][n]
            elif alias.get(n) in Wd[f]:        # a rigid-mover root is played by its instancer empty
                got = Wd[f][alias[n]]
            else:
                hit = None
                for io in inst.values():
                    m = [x for x in io.instance_collection.all_objects if x.name == n]
                    if m:
                        sc.frame_set(f)
                        hit = np.array(io.evaluated_get(dg).matrix_world) @ np.array(Matrix.Translation(-io.instance_collection.instance_offset)) @ np.array(m[0].matrix_world)
                if hit is None:
                    missing.add(n); continue
                got = hit
            e = float(np.abs(got - W[n]).max())
            if e > X.COMP_TOL:
                bad.append((f, n, e))
    log('VERIFY composition bad', len(bad), 'missing', len(missing), bad[:10], sorted(missing)[:10])
    assert not missing, 'objects missing from the built scene: %s' % sorted(missing)[:20]
    # U3-GEN-BUILD (Ravi 23:18 Dec 25, Hadi 21:19 "Blender never waits on code tests"): composition is a
    # hand-written Python model of Blender (spec_eval) judged against Blender's own evaluation. Where the
    # model is wrong it must not stop the save: Unit 3's camera children (B033/Flash, re-parented to the
    # built camera by L6d) are composed against the camera's static layout pose, so they read 0.26-0.40 off
    # at f1/f1022 while matching the v6 dump. The result is recorded in scene['build']['verify'] as
    # information; the film judge is the every-frame compare against the Blender-produced reference dump.
    if bad:
        log('VERIFY composition (information only, does not block save) bad rows', bad)
    pen = verify_pencil(sc, d, cam, dg)
    dash = verify_dash(sc, d, dg)
    hide = verify_hide(sc, d, dg, hplan, driven_seen)
    # fades layer present but not applied must fail here even if L5b was skipped (U2-DISSOLVE flag)
    fs = spec(d, 'fades') if os.path.exists(os.path.join(d, 'fades.json')) else None
    fprobs = E.fades_applied_problems(fs, (fades_result or {}).get('report'),
                                      (fades_result or {}).get('materials'))
    assert not fprobs, ('fades layer present but not applied', fprobs)
    fade_eval = verify_fades(sc, d, dg, fs)
    facing = verify_facing(sc, d, cam, dg, frames, facing_result)
    return dict(camera_pos_err=worst, camera_rot_err=worst_rot, frames=frames, composition_checked=len(names) * len(frames), composition_bad=bad, composition_blocks_save=False, pencil=pen, dash=dash,
                hide=hide, fades=fades_result, fade_eval=fade_eval, facing=facing)


def verify_fades(sc, d, dg, fs):
    """Evaluated sz_fade gate (U2-FADE-DRIVER-INVALID): at each fade group's sample frames the EVALUATED
    objects the builder keyed/drove must read the spec curve (kit/fades.eval_problems, pure). Path is
    resolved exactly as fades.apply_spec consumes it (fades.group_path): driver groups check control +
    every member; instancer groups check the control only (members ride the instancer, are not driven
    and carry no own sz_fade -- checking them false-fails a legit instancer fade, REV-U2-FADE-DRIVER-
    INVALID). The spec mirror and roundtrip never proved the drivers evaluate; GEN's 29 member drivers
    reloaded invalid and sz_fade read flat 0. Absent property reads as missing, never as 0; the raw
    evaluated value goes to eval_problems, which refuses non-finite/bool/non-numeric by name (a float()
    cast here would crash unnamed on a string prop). No fades layer -> None. The reference-property
    assert in fades.key_fade/drive_members is the pre-save half (in-session evaluation alone cannot see a
    property that resync drops on reload); this is the evaluated half."""
    if not fs or not fs.get('groups'):
        log('VERIFY fades: no fades layer, skipped')
        return None
    import fades as FD
    groups = []
    for g in fs['groups']:
        ctl = hide_carrier(g['control'])
        path = FD.group_path(g, getattr(ctl, 'instance_type', 'NONE'))
        if path == 'instancer':
            member_names = []               # not driven, no own sz_fade: control evidence only
        else:
            members = list(ctl.children_recursive) if g['members'] == 'children_recursive' \
                else [hide_carrier(n) for n in g['members']]
            member_names = [m.name for m in members]
        groups.append(dict(g, path=path, member_names=member_names))
    frames = FD.sample_frames(groups, sc.frame_start, sc.frame_end)
    objs = {}
    for g in groups:
        names = [g['control']] if g['path'] == 'instancer' else [g['control']] + g['member_names']
        for n in names:
            objs[n] = hide_carrier(n)
    values = {n: {} for n in objs}
    for f in frames:
        sc.frame_set(f)
        for n, ob in objs.items():
            values[n][f] = ob.evaluated_get(dg).get(FD.PROP, None)
    probs = FD.eval_problems(groups, values, sc.frame_start, sc.frame_end)
    log('VERIFY fades evaluated', len(objs), 'objects at frames', frames, 'problems', len(probs))
    assert not probs, ('evaluated sz_fade differs from spec', probs[:20])
    return dict(objects=len(objs), frames=frames)

def verify_pencil(sc, d, cam, dg):
    """Pencil-rig asserts carried into the build, only when the spec declares the rig
    (anim.json rigs entry with asserts.ref; Unit 1 U1-PENCIL-PATH): tip + eraser vs the
    declared reference projected through the built camera, drawing_px inside the drawing
    span, other_px elsewhere; reveal identical (1e-6). No rig declared (Unit 2) -> None.
    Declared but reference missing/malformed -> fail closed, never skip."""
    import numpy as np
    rig = X.pencil_rig(spec(d, 'anim'))
    if rig is None:
        log('VERIFY pencil: no pencil rig declared in spec, skipped'); return None
    ref_path = (rig.get('asserts') or {}).get('ref')
    assert ref_path and os.path.exists(R(ref_path)), \
        ('pencil rig declared but asserts.ref missing', rig.get('job'), ref_path)
    ref = json.load(open(R(ref_path)))
    # Evidence shape before any scene lookup: an empty frames table must fail closed,
    # never pass vacuously at 0.0 (REV-U2-BUILDER-VERIFY-GEN).
    probs = X.pencil_ref_problems(ref)
    assert not probs, ('pencil reference malformed', probs, ref_path)
    A = ref['asserts']
    pen, ced, stroke = local_obj(ref['pencil']), local_obj(ref['tilt_child']), local_obj(ref['stroke'])
    W, H = sc.render.resolution_x, sc.render.resolution_y; cd = cam.data
    wd = dict(draw=0.0, other=0.0, reveal=0.0)
    for fs, r in ref['frames'].items():
        f = int(fs); sc.frame_set(f)
        C = np.array(cam.evaluated_get(dg).matrix_world)
        P = lambda p: E.project(C, np.asarray(p), cd.lens, cd.sensor_width, W, H)
        tip = np.array(pen.evaluated_get(dg).matrix_world)[:3, 3]
        er = (np.array(ced.evaluated_get(dg).matrix_world) @ np.array([0, 0, ref['eraser_local_z'], 1.0]))[:3]
        e = max(float(np.abs(P(tip) - P(r['tip'])).max()), float(np.abs(P(er) - P(r['eraser'])).max()))
        k = 'draw' if A['drawing_frames'][0] <= f <= A['drawing_frames'][1] else 'other'
        wd[k] = max(wd[k], e)
        wd['reveal'] = max(wd['reveal'], abs(stroke.evaluated_get(dg).data.bevel_factor_end - r['reveal']))
    log('VERIFY pencil draw %.4f px other %.6f px reveal %.2e' % (wd['draw'], wd['other'], wd['reveal']))
    assert wd['draw'] <= A['drawing_px'] and wd['other'] <= A['other_px'] and wd['reveal'] <= 1e-6, wd
    return wd


def verify_dash(sc, d, dg):
    """Ink-dash assert, only when the spec declares it (ANY assets.json procedural entry:
    L2 builds every one as ink-dash strokes, so detection = consumption; Unit 1
    U1-DASH-METHOD): mesh islands per stroke equal the reference at every checked frame.
    Expectation per stroke and frame = kit/ink_dash.expected_islands (pure mirror of the node
    group, length from the built curve), and at each stroke's own start/end it must also equal
    the proof's drawn-dash count (dashes_drawn_fix1). No dash declared (Unit 2) -> None.
    Declared but spec/proof missing or stroke count mismatched -> fail closed, never skip.
    U1-GEN-DASH (Dec 25): a shared '6 at f674' was wrong; Alt 2 draws f667-678, FIX1 had 4 dashes at f674."""
    ent = X.dash_entry(spec(d, 'assets'))
    if ent is None:
        log('VERIFY dash: no ink-dash entry declared in spec, skipped'); return None
    assert ent.get('spec') and os.path.exists(R(ent['spec'])), \
        ('ink-dash declared but spec missing', ent.get('job'), ent.get('spec'))
    ds = json.load(open(R(ent['spec'])))
    assert ds.get('strokes'), ('ink-dash spec declares no strokes', ent['spec'])
    proof_path = X.dash_proof_path(ent, len(ds['strokes']))
    assert proof_path and os.path.exists(R(proof_path)), \
        ('ink-dash declared but no proof (declare procedural proof)', ent.get('job'), proof_path)
    pf = json.load(open(R(proof_path))).get('paths')
    assert isinstance(pf, dict), ('dash proof malformed, no paths', proof_path)
    assert len(pf) == len(ds['strokes']), \
        ('dash proof stroke count differs from spec', proof_path, len(pf), len(ds['strokes']))
    out, bad = {}, []

    def built_L(i, st):
        L = sum(sp.calc_length() for sp in bpy.data.objects[st['name']].data.splines)
        assert abs(L - pf[str(i)]['L']) < 1e-4, ('stroke length differs from proof', st['name'], L, pf[str(i)]['L'])
        return L
    table = X.dash_expectations(ds, pf, built_L)   # pure; proven against the reference by selftest_checks
    for i, st in enumerate(ds['strokes'], 1):
        ob = bpy.data.objects[st['name']]
        for f, exp in table[st['name']].items():
            sc.frame_set(f)
            me = ob.evaluated_get(dg).to_mesh()
            if me is None:  # nothing drawn yet: Geometry Nodes output is empty, so to_mesh() returns None (0 islands)
                ob.evaluated_get(dg).to_mesh_clear()
                out['%s@%d' % (st['name'], f)] = (0, exp)
                if exp != 0: bad.append((st['name'], f, 0, exp))
                continue
            par = list(range(len(me.vertices)))
            def fd(k):
                while par[k] != k:
                    par[k] = par[par[k]]; k = par[k]
                return k
            for e in me.edges:
                a_, b_ = fd(e.vertices[0]), fd(e.vertices[1])
                if a_ != b_: par[a_] = b_
            n = len({fd(k) for k in range(len(me.vertices))})
            ob.evaluated_get(dg).to_mesh_clear()
            out['%s@%d' % (st['name'], f)] = (n, exp)
            if n != exp: bad.append((st['name'], f, n, exp))
    log('VERIFY dash islands (got, expected)', out)
    assert not bad, ('dash islands differ from reference', bad)
    return out


def selftest_info(d, out):
    """Run kit/selftest_checks on spec dir d as INFORMATION (KIT-SELFTEST-CHECKS-OFF-BLENDER, Hadi's yes 21:19
    Dec 25: Blender never waits on code tests). Never raises and never refuses: a FAIL or a crash is recorded,
    logged, and written to <out>.selftest.json beside the built .blend, so the result travels with the build and
    its draft; a failing check gets its own job. selftest_checks judges the checks, not the picture, so it is not
    a film check and is not recorded with draft/film_gate.py."""
    try:
        import selftest_checks
        st = selftest_checks.run(d)
        info = dict(verdict=st['verdict'], passed=st['passed'], total=st['total'], failed=list(st['failed']),
                    failures=[dict(check=r['check'], kind=r['kind'],
                                   evidence=json.dumps(r['evidence'], default=str)[:600])
                              for r in st.get('results', []) if not r['ok']])
    except Exception as e:          # a crashing selftest is information too, never a refusal
        info = dict(verdict='CRASH', passed=None, total=None, failed=[], failures=[],
                    error='%s: %s' % (type(e).__name__, str(e)[:600]))
    info['blocks_build'] = False
    info['spec'] = d
    log('SELFTEST checks (information only, does not block)', info['verdict'],
        '%s/%s' % (info['passed'], info['total']), info['failed'] or info.get('error', ''))
    try:
        with open(out + '.selftest.json', 'w') as fh:
            json.dump(info, fh, indent=1, default=str)
        info['file'] = out + '.selftest.json'
    except OSError as e:            # unwritable side file: still in scene['build'] and the log
        info['file_error'] = str(e)[:200]
    return info


def main():
    argv = sys.argv[sys.argv.index('--') + 1:]
    d, out = R(argv[0]), R(argv[1])
    assert not os.path.basename(out).startswith(('Atelier-Ravi-FINAL', 'Atelier-Ravi-FIX1')), 'refusing to write a reference file'
    # KIT-CHUNK-SCOPED-BUILD (Hadi Dec 25 21:03): --range A-B builds a scoped spec copy; rows never drawn in A-B are
    # skipped and declared (SCOPE.json), any TODO left in range refuses by name (kit/chunk_scope.py).
    scope = None
    if '--range' in argv:
        import chunk_scope
        a_, b_ = chunk_scope.parse_range(argv[argv.index('--range') + 1])
        d, scope = chunk_scope.scope_spec(d, a_, b_, chunk_scope.default_dump(d))
        log('CHUNK SCOPE', a_, b_, 'skipped', len(scope['skipped']), 'rows; scoped spec', d)
    E.refuse_placeholder(d)   # REV-U2-SPEC item 2: placeholder fades refuse in code, not prose
    # KIT-BUILD-NO-CI-GATE (Hadi's yes 21:19 Dec 25, "Blender never waits on code tests"): the build no longer refuses
    # on stale kit CI. Whether CI was fresh for this kit code is recorded in scene['build'] as INFORMATION; film checks
    # judge the built scene and the draft, and film_gate.py deliver refuses a draft whose film checks failed.
    try:
        import ci               # inside the try (REV-KIT-BUILD-NO-CI-GATE): a broken ci.py never stops the build
        ci_fresh, ci_why = ci.check_fresh()
    except Exception as e:      # information only: a broken CI reader never stops the build
        ci_fresh, ci_why = None, 'CI state unreadable: %s' % e
    log('CI (information only, does not block)', ci_fresh, ci_why)
    # KIT-SELFTEST-CHECKS-OFF-BLENDER (Hadi's yes 21:19 Dec 25, "Blender never waits on code tests"): selftest_checks
    # is a code test of the CHECKS against the reference, not of the film. It runs here and its result is written
    # beside the build (<out>.selftest.json) and into scene['build'] as INFORMATION; there is no refusal path left.
    st_info = selftest_info(d, out)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    L0_render(sc, d); so = L1_sets(sc, d); L2_assets(sc, d); L3_desk_words(sc, d, so)
    ap = L2c_arrows(sc, d)   # KIT-WIRE-ARROW-LAYER: before L4/L4b so anim/hide rows on arrow-built objects bind
    L4_anim(sc, d, so, ap); hp = L4b_hide(sc, d); L5_look(sc, d); fd = L5b_fades(sc, d, hp)
    cam = L6_camera(sc, d); L6b_rigs(sc, d)
    L6d_camera_children(sc, d, cam, ap)   # U3-GEN-BUILD camera children; U3-BEAD-ON-ARROW arrow children
    fc = L6e_facing(sc, d, cam)   # KIT-TEXT-FACING: declared label FONT faces camera, rotation only
    L6c_grid(sc, ap, cam)    # KIT-WIRE-ARROW-LAYER: grid instance on the Hub, needs the camera
    L7_sound(sc, d)
    v = verify(sc, d, cam, hp, fd, fc)
    v['arrows_layer'] = AL.verify_layer(bpy, sc, ap, log)   # KIT-WIRE-ARROW-LAYER
    idx = spec(d, 'INDEX')
    kit_hash = hashlib.sha256(b''.join(open(os.path.join(KIT, f), 'rb').read() for f in sorted(os.listdir(KIT)) if f.endswith('.py'))).hexdigest()[:16]
    sc['build'] = json.dumps(dict(spec=os.path.relpath(d, ROOT), inputs=idx['inputs'], kit=kit_hash, ci=dict(fresh=ci_fresh, why=ci_why), selftest=st_info, verify=v, log=LOG,
                                  chunk=None if scope is None else dict(range=scope['range'], skipped=scope['skipped'], dump=scope['dump'], scoped_inputs=scope['scoped_inputs'], owned_rows_by_file=scope['owned_rows_by_file'])))
    if '--no-save' not in argv:
        bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, relative_remap=True)
        log('SAVED', out)
    print('BUILD OK')


if __name__ == '__main__':
    main()
