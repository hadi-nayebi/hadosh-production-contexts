"""U1-DICT-LIB: build kit/assets/dictionary.blend from Unit 1 FIX1 (run only in a Ravi-admitted session).

  blender -b unit1-final/Atelier-Ravi-FIX1.blend --factory-startup -t 1 --python-exit-code 1 \
          -P unit1-build/build_dictionary.py

Method (cited; same split as unit1-build/ASSET-METHOD.md):
  * Blender Studio shot builder (studio.blender.org/tools/addons/expo-manager/asset) and Sprite Fright
    production files (studio.blender.org/blog/exploring-production-files/): a prop with internal motion is its
    own library file under lib/, linked into shots with ONE library override at the asset root; the shot keys
    only the asset's control properties. Blender Studio "Rigging Shaders": overrides duplicate the overridden
    hierarchy, so keep it to one root and expose values as overridable properties.
  * Blender 4.3 manual, Animation > Drivers (driver F-curve maps the driver value to the property value) and
    Shape Keys (driven shape keys): every moving channel of the book is a driver reading one control property;
    the driver F-curve is the channel's own authored curve re-expressed on a 0..1 input (kit/rig_control.py,
    proof unit1-build/proof/dict-control-proof.json: max 4.9e-7 every frame 1-1356).
  * Blender 4.3 manual, Object Properties > Visibility (hide_render, animatable): a turning leaf that is absent
    is NOT rendered rather than shrunk to 1e-4 (REV-U1-SCALEHIDE, spec/u1-hide-render.json builder_mapping
    'dictionary_leaves'): the library rests with the leaves hidden (Unit 1 end) and holds NO visibility
    driver; the shot keys hide_render CONSTANT on the leaf overrides from u1-hide-render.json, asserted equal to
    the leaf_n spans (see the hide_render block below for the measured reason). Leaf scale keys stay for the visible grow/shrink.
  * Blender manual, Library Overrides: the asset collection must hold everything the hierarchy needs; the
    control props are marked library-overridable (property_overridable_library_set).
Rest pose = Unit 1 end frame 1356 (= workshop set rest = Unit 2 start): every control property rests at 1.0.
Channels whose authored keys never change value (U1-CLEAN-CHANNELS) get no driver; they keep the fixed value.

FIX1 is opened read-only in memory; the library is written with save_as_mainfile(copy=True) to a NEW path.
FIX1 on disk is never written. All asserts run BEFORE the save; any failure aborts with exit code 1 and no file.
Ground truth = FIX1's own evaluated state captured in this session before anything is changed, and it must also
match the evaluated dumps unit1-build/proof/dump-fix1-dict.json (15 in-motion frames) and
unit1-fix2/proof/dump-fix1.json (frames 1, 300, 700, 1016, 1100, 1356) within 1e-5.
"""
import bpy, os, sys, json, math, struct, hashlib

ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import rig_control as rc  # noqa: E402

OUT = os.path.join(ROOT, 'kit/assets/dictionary.blend')
PROOF = os.path.join(ROOT, 'unit1-build/proof/dictionary-lib-proof.json')
TOL = 1e-5
COLL = 'Dictionary'                 # sets.json rigged_assets.dictionary has no 'collection' -> builder default
CTRL = 'DICT | controls'

J = lambda p: json.load(open(os.path.join(ROOT, p)))
RIG = J('unit1-build/spec/dictionary_rig.json')
SETS = J('unit1-build/spec/sets.json')
HIDE = J('unit1-build/spec/u1-hide-render.json')
DD = J('unit1-build/proof/dump-fix1-dict.json')
D6 = J('unit1-fix2/proof/dump-fix1.json')
SETD = J('unit1-build/proof/dump-set-after.json')
MEMBERS = SETS['groups']['rigged_assets']['dictionary']['members']
ROOT_OB = 'Dictionary | lift or move this root'
assert RIG['control_object'] == CTRL and len(MEMBERS) == 39 and MEMBERS[0] == ROOT_OB

src = bpy.data.filepath
assert src.endswith('unit1-final/Atelier-Ravi-FIX1.blend'), src
assert os.path.abspath(OUT) != os.path.abspath(src)
sc = bpy.context.scene

LEAF = {'leaf_1': 'B002 | turning leaf 1', 'leaf_2': 'B002 | turning leaf 2', 'leaf_3': 'B002 | turning leaf 3'}
SPAN = {p: tuple(v['span']) for p, v in RIG['rig'].items()}
DUMP_FR = sorted(set(DD['frames']) | set(D6['frames']))
EDGE = sorted({int(x) + d for s, e in SPAN.values() for x in (s, e) for d in (-1, 0, 1)})
FRAMES = sorted(set(DUMP_FR) | set(EDGE))
FAILS = []


def fail(msg):
    FAILS.append(msg)
    print('FAIL', msg, flush=True)


def f32(x):
    return struct.unpack('f', struct.pack('f', float(x)))[0]


def ctrl_value(prop, f):
    """Shot control curve: two LINEAR keys (s,0) (e,1), constant extrapolation (build_unit L1_sets)."""
    s, e = SPAN[prop]
    return min(1.0, max(0.0, (f - s) / (e - s)))


def sk_owner(name):
    ob = bpy.data.objects[name]
    return ob.data.shape_keys if ob.type == 'MESH' and ob.data.shape_keys else None


def capture(objs):
    """Evaluated state at the current frame: world matrices, shape-key values, vertices (shape-keyed meshes),
    geometry hash computed exactly as unit1-fix2/set_dump.py does, render visibility."""
    dg = bpy.context.evaluated_depsgraph_get()
    st = {}
    for ob in objs:
        oe = ob.evaluated_get(dg)
        d = dict(mw=[list(r) for r in oe.matrix_world], hide=bool(oe.hide_render))
        key = sk_owner(ob.name)
        if key:
            d['sk'] = {k.name: k.value for k in key.evaluated_get(dg).key_blocks}
        if ob.type in ('MESH', 'CURVE', 'FONT', 'SURFACE'):
            me = oe.to_mesh()
            if me is not None:
                h = hashlib.sha1()
                for v in me.vertices:
                    h.update(('%.5f,%.5f,%.5f;' % tuple(v.co)).encode())
                for p in me.polygons:
                    h.update((','.join(map(str, p.vertices)) + '|%d;' % p.material_index).encode())
                d['geo'] = [len(me.vertices), len(me.polygons), h.hexdigest()[:16]]
                if key:
                    d['co'] = [tuple(v.co) for v in me.vertices]
                oe.to_mesh_clear()
        st[ob.name] = d
    return st


def mdiff(a, b):
    return max(abs(a[i][j] - b[i][j]) for i in range(4) for j in range(4))


# ---------------- 1. ground truth: FIX1 itself, evaluated, before any change ----------------
objs = [bpy.data.objects[n] for n in MEMBERS]
TRUTH = {}
for f in FRAMES:
    sc.frame_set(f)
    TRUTH[f] = capture(objs)

worst_dump = 0.0
geo_dump_mismatch = []
for f in DUMP_FR:
    dump = DD if str(f) in DD['per_frame'] else D6
    for n in MEMBERS:
        ref = dump['per_frame'][str(f)]['objects'][n]
        e = mdiff(TRUTH[f][n]['mw'], ref['mw'])
        worst_dump = max(worst_dump, e)
        if e > TOL:
            fail('truth vs dump mw %s f%d %.3g' % (n, f, e))
        if ref.get('geo') and TRUTH[f][n].get('geo') != ref['geo']:
            geo_dump_mismatch.append((n, f))
print('TRUTH vs dumps: frames', len(DUMP_FR), 'worst mw', worst_dump, 'geo hash mismatches', len(geo_dump_mismatch))
if geo_dump_mismatch:
    fail('in-memory FIX1 geometry differs from its dump: %s' % geo_dump_mismatch[:5])

# ---------------- 2. strip FIX1 to the 39 dictionary objects, rest pose f1356 ----------------
sc.frame_set(1356)
keep = set(objs)
for ob in list(bpy.data.objects):
    if ob not in keep:
        bpy.data.objects.remove(ob, do_unlink=True)
if sc.sequence_editor:
    sc.sequence_editor_clear()
for other in [s for s in bpy.data.scenes if s != sc]:
    bpy.data.scenes.remove(other)
sc.world = None
for c in list(bpy.data.collections):
    bpy.data.collections.remove(c)
coll = bpy.data.collections.new(COLL)
sc.collection.children.link(coll)
for ob in objs:
    for uc in list(ob.users_collection):
        uc.objects.unlink(ob)
    coll.objects.link(ob)

# control empty: child of the root at the root's place, so moving the root carries the rig
root = bpy.data.objects[ROOT_OB]
ctrl = rc.add_control(coll, CTRL, list(RIG['rig']))
ctrl.empty_display_type = 'SINGLE_ARROW'
ctrl.empty_display_size = 0.1
ctrl.parent = root
ctrl.matrix_parent_inverse.identity()
for p in RIG['rig']:
    ctrl[p] = 1.0                                       # rest = Unit 1 end = set rest
    ctrl.id_properties_ui(p).update(default=1.0)
    assert ctrl.is_property_overridable_library('["%s"]' % p), p

# drivers: only channels that move (dead channels keep their constant value, U1-CLEAN-CHANNELS)
moving, dead = {}, []
for p, v in RIG['rig'].items():
    keep_ch = []
    for ch in v['channels']:
        ys = [k[1] for k in ch['keys']] + [k[4] for k in ch['keys']] + [k[6] for k in ch['keys']]
        if max(ys) - min(ys) <= 1e-6:
            dead.append((ch['owner'][1], ch['path'], ch['index'], ys[0]))
        else:
            keep_ch.append(ch)
    moving[p] = dict(v, channels=keep_ch)
# every member animation goes: the motion now lives on the control
for ob in objs:
    for idb in (ob, sk_owner(ob.name)):
        if idb is not None and idb.animation_data:
            idb.animation_data_clear()
for name, path, idx, val in dead:      # pin the fixed value explicitly (rest frame already holds it)
    idb = bpy.data.objects[name] if path in ('location', 'rotation_euler', 'scale') else sk_owner(name)
    if path in ('location', 'rotation_euler', 'scale'):
        getattr(idb, path)[idx] = val
    else:
        idb.path_resolve(path.rsplit('.', 1)[0]).value = val
rc.apply_drivers(ctrl, moving)

# hide_render on the three turning leaves (U1-DICT-LIB redo after the 00:40 session):
# the 00:40 session drove hide_render from leaf_n through a driver F-curve. The record-only PROBE in
# unit1-build/proof/dict-session.log settled the cause (verified by review 00:56): the driver was valid and Blender
# evaluated and applied it correctly; OUR driver curve returned 0 (= visible) at control 0, where the spec wants
# the leaf hidden (frames 1/210: p=0, curve=0, driver_valid True, eval False; f240 leaf 1: p=1, curve=1, eval True).
# It was not a Blender driver bug (the earlier T73593/T78071 explanation was inference and is withdrawn).
# Keyed CONSTANT hide_render stays the method because it is the documented one for render presence, not a workaround.
# The library therefore holds NO visibility driver. Rest = Unit 1 end = absent leaves: hide_render True, static.
# The shot animates presence the documented way: CONSTANT keys on hide_render (Blender 4.3 manual, Object
# Properties > Visibility, animatable; REV-U1-SCALEHIDE), on the leaf overrides made editable, with key frames
# taken from u1-hide-render.json, which is asserted here to equal the control spans (control stays the source).
for p, name in LEAF.items():
    ob = bpy.data.objects[name]
    runs = HIDE['objects'][name]['hidden_runs']
    s, e = SPAN[p]
    assert runs == [[1, int(s)], [int(e), 1356]], (name, runs, s, e)
    ob.hide_render = True

# ---------------- 3. verify: key the control the way the shot will, every sampled frame ----------------
for p in RIG['rig']:
    s, e = SPAN[p]
    ctrl[p] = 0.0; ctrl.keyframe_insert('["%s"]' % p, frame=s)
    ctrl[p] = 1.0; ctrl.keyframe_insert('["%s"]' % p, frame=e)
for fc in ctrl.animation_data.action.fcurves:
    for kp in fc.keyframe_points:
        kp.interpolation = 'LINEAR'
    fc.extrapolation = 'CONSTANT'
# the shot's presence keys, temporarily, so this session proves Blender evaluates them every frame
HIDE_ACTS = []
for p, name in LEAF.items():
    ob = bpy.data.objects[name]
    ad = ob.animation_data or ob.animation_data_create()
    act = bpy.data.actions.new('TEST hide ' + name)
    ad.action = act
    fc = act.fcurves.new('hide_render', index=0)
    keys = HIDE['objects'][name]['channels'][0]['keys']
    fc.keyframe_points.add(len(keys))
    for kp, k in zip(fc.keyframe_points, keys):
        kp.co = tuple(k['co']); kp.interpolation = 'CONSTANT'
    fc.extrapolation = 'CONSTANT'
    fc.update()
    HIDE_ACTS.append((ob, act))
worst = dict(mw=0.0, sk=0.0, co=0.0, dump_mw=0.0)
hide_errs, geo_vs_dump = [], []
for f in FRAMES:
    sc.frame_set(f)
    got = capture(objs)
    for n in MEMBERS:
        t, g = TRUTH[f][n], got[n]
        e = mdiff(t['mw'], g['mw']); worst['mw'] = max(worst['mw'], e)
        if e > TOL:
            fail('mw %s f%d %.3g' % (n, f, e))
        for k, val in t.get('sk', {}).items():
            e = abs(val - g['sk'][k]); worst['sk'] = max(worst['sk'], e)
            if e > TOL:
                fail('shape %s/%s f%d %.3g' % (n, k, f, e))
        if 'co' in t:
            if len(t['co']) != len(g['co']):
                fail('vert count %s f%d' % (n, f))
            else:
                e = max(max(abs(a - b) for a, b in zip(u, w)) for u, w in zip(t['co'], g['co']))
                worst['co'] = max(worst['co'], e)
                if e > TOL:
                    fail('verts %s f%d %.3g' % (n, f, e))
        if f in DUMP_FR:
            dump = DD if str(f) in DD['per_frame'] else D6
            ref = dump['per_frame'][str(f)]['objects'][n]
            e = mdiff(g['mw'], ref['mw']); worst['dump_mw'] = max(worst['dump_mw'], e)
            if e > TOL:
                fail('vs dump mw %s f%d %.3g' % (n, f, e))
            if ref.get('geo') and g.get('geo') != ref['geo']:
                geo_vs_dump.append((n, f))     # 1e-5 rounding-boundary flips are judged by the vertex check
        want_hidden = False
        for p, ln in LEAF.items():
            if ln == n:
                s, e2 = SPAN[p]
                want_hidden = f <= s or f >= e2
        if g['hide'] != want_hidden:
            hide_errs.append((n, f, g['hide'], want_hidden))
if hide_errs:   # every failing (leaf, frame) listed, grouped per leaf
    by = {}
    for n, f, got_h, want_h in hide_errs:
        by.setdefault(n, []).append((f, got_h, want_h))
    for n, rows in by.items():
        fail('hide_render %s %d frames: %s' % (n, len(rows), rows))
print('VERIFY frames', len(FRAMES), 'worst', worst, 'geo-hash flips vs dump', len(geo_vs_dump))
print('VERIFY keyed hide_render (shot method) bad', len(hide_errs), flush=True)

# record-only probe: the 00:40 driver construction on the same leaves, so the cause is measured, not guessed.
for ob, act in HIDE_ACTS:
    ob.animation_data.action = None
    bpy.data.actions.remove(act)
PROBE = []
pfc = {}
for p, name in LEAF.items():
    ob = bpy.data.objects[name]
    fc = ob.driver_add('hide_render')
    fc.driver.type = 'AVERAGE'
    v = fc.driver.variables.new(); v.name = 'p'; v.type = 'SINGLE_PROP'
    v.targets[0].id_type = 'OBJECT'; v.targets[0].id = ctrl; v.targets[0].data_path = '["%s"]' % p
    for m in list(fc.modifiers):
        fc.modifiers.remove(m)
    fc.keyframe_points.clear(); fc.keyframe_points.add(3)
    for kp, (x, y) in zip(fc.keyframe_points, [(0.0, 1.0), (1e-3, 0.0), (1.0, 1.0)]):
        kp.co = (x, y); kp.interpolation = 'CONSTANT'
    fc.extrapolation = 'CONSTANT'
    fc.update()
    pfc[name] = (p, fc)
for f in (1, 210, 215, 240, 300, 1356):
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    row = dict(frame=f)
    for name, (p, fc) in pfc.items():
        ob = bpy.data.objects[name]
        pv = ctrl.evaluated_get(dg)[p]
        row[name] = dict(p=round(pv, 6), curve=fc.evaluate(pv), driver_valid=fc.driver.is_valid,
                         eval=bool(ob.evaluated_get(dg).hide_render), orig=bool(ob.hide_render))
    bpy.context.view_layer.update()
    for name in pfc:
        row[name]['eval_after_view_layer_update'] = bool(bpy.data.objects[name].evaluated_get(dg).hide_render)
    PROBE.append(row)
    print('PROBE driver', json.dumps(row), flush=True)
for name, (p, fc) in pfc.items():
    bpy.data.objects[name].animation_data.drivers.remove(fc)
    bpy.data.objects[name].hide_render = True

# ---------------- 4. remove the test keys; the library rests at f1356 with no animation ----------------
ctrl.animation_data_clear()
for p in RIG['rig']:
    ctrl[p] = 1.0
ctrl.update_tag()
sc.frame_set(1356)
bpy.context.view_layer.update()
rest = capture(objs)
rest_worst_fix1 = max(mdiff(rest[n]['mw'], TRUTH[1356][n]['mw']) for n in MEMBERS)
rest_worst_set = max(mdiff(rest[n]['mw'], SETD['per_frame']['1']['objects'][n]['mw']) for n in MEMBERS)
for n in MEMBERS:
    for k, val in TRUTH[1356][n].get('sk', {}).items():
        if abs(val - rest[n]['sk'][k]) > TOL:
            fail('rest shape %s/%s' % (n, k))
if rest_worst_fix1 > TOL:
    fail('rest vs FIX1 f1356 %.3g' % rest_worst_fix1)
if rest_worst_set > TOL:
    fail('rest vs workshop set rest %.3g' % rest_worst_set)
for p, n in LEAF.items():
    if not rest[n]['hide']:
        fail('rest: %s must be render-hidden' % n)

# ---------------- 5. structure asserts ----------------
bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True)
n_drv = sum(len(idb.animation_data.drivers) for ob in objs for idb in (ob, sk_owner(ob.name))
            if idb is not None and idb.animation_data)
n_moving = sum(len(v['channels']) for v in moving.values())
if n_drv != n_moving:     # no visibility drivers in the library (presence = CONSTANT keys in the shot)
    fail('driver count %d != %d' % (n_drv, n_moving))
if [a.name for a in bpy.data.actions]:
    fail('actions left %s' % [a.name for a in bpy.data.actions])
if len(bpy.data.objects) != 40 or set(coll.all_objects) != keep | {ctrl}:
    fail('object set %d' % len(bpy.data.objects))
if bpy.data.libraries:
    fail('library file must not link others: %s' % [l.filepath for l in bpy.data.libraries])
for ob in objs:
    if ob.parent is None and ob is not root:
        fail('unparented member %s' % ob.name)
fonts = {f.name: f.filepath for f in bpy.data.fonts}

proof = dict(job='U1-DICT-LIB', src=os.path.relpath(src, ROOT), out=os.path.relpath(OUT, ROOT), frames=FRAMES,
             truth_vs_dump_worst_mw=worst_dump, verify_worst=worst, geo_hash_flips_vs_dump=geo_vs_dump,
             rest_vs_fix1_1356=rest_worst_fix1, rest_vs_set=rest_worst_set, drivers=n_drv,
             moving_channels=n_moving, dead_channels=dead, hide_drivers=[], hide_keyed_in_shot=list(LEAF.values()), hide_driver_probe=PROBE, fonts=fonts,
             objects=len(bpy.data.objects), materials=sorted(m.name for m in bpy.data.materials),
             fails=FAILS, result='PASS' if not FAILS else 'FAIL')
json.dump(proof, open(PROOF, 'w'), indent=1)
if FAILS:
    raise RuntimeError('DICT LIB FAIL %d checks, not saved: %s' % (len(FAILS), FAILS[:3]))
coll.asset_mark()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True, relative_remap=True, copy=True)
assert os.path.abspath(bpy.data.filepath) == os.path.abspath(src)   # copy=True: FIX1 stays the open file, unwritten
print('DICT LIB OK', OUT, 'objects', len(bpy.data.objects), 'drivers', n_drv, 'worst', worst, flush=True)
