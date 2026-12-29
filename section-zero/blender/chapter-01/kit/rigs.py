"""Rigs the unit builder calls (U1-CAM-RIG, U1-PENCIL-PATH; Dec 25 2026). Blender 4.3 only; no bpy at import time.

Both rigs replace per-frame / per-point baked keys with ONE animated value that drives everything else, the way
a professional rig is built: the animator keys one control, constraints and drivers do the rest.

  camera_dolly_rig(scene, rig, collection=None)
      Camera on a rail (Follow Path, Fixed Position), aim empty on its own rail, camera tracks the aim.
      Both Offset Factors driven by one eased controller property (AVERAGE driver: no Python expression, so no
      auto-run needed). rig = unit1-build/spec/camera.json["rig"] (start/end/look/target/track/up/controller/
      prop/dolly_keys).  Proof: unit1-fix2/verify_cam_rig.py (0.0062 px, every frame 1–1357).
      Curved variant (U2-CAM-RIG): rig camera_rail/aim_rail are Bezier dolly-track curves ({co, hl, hr}
      points, endpoints authoritative in start/end and look/target, curve resolution_u = rig
      rail_resolution); the aim Offset Factor driver carries remap keys (rig aim_remap_keys, the
      stroke-follower pattern) because the two rails' arc lengths advance at different rates. The
      controller property is keyed in PERCENT (0..100, DOLLY_SCALE): spec dolly/aim keys stay in
      0..1 (spec_eval mirror), the builder scales them, because Blender merges F-curve keys
      within 0.01 (insert replace + fcurve.update() deduplicate) and Unit 2's aim remap tail
      gaps are 0.0078/0.0020/0.00069 in 0..1 -- 0.78/0.20/0.069 in percent, all landing. The
      camera rail driver carries the identity remap (0,0)-(100,1) on the same domain; rig
      constraint 'DAMPED_TRACK' replaces Track To when the move ends looking straight down (Track To's
      world-Z up reference has a roll singularity at the pole, measured 0.003 rad from a 1e-5 aim-x
      offset at Unit 2 f58; Damped Track is minimal rotation, no up reference). Proof:
      unit2-build/check_cam_rig.py (worst px vs FIX1 evaluated dump, every frame).

  stroke_follower(scene, spec)
      A drawing tool whose tip rides the stroke it draws. One property ["draw"] on the stroke object (2 keys)
      drives the stroke reveal (bevel_factor_end) and the tool's Follow Path Offset Factor (through a remap
      driver curve: Follow Path measures arc length, bevel mapping RESOLUTION measures point index), plus the
      heading (delta rotation Z, Generator modifier) and tilt (child delta rotation Y, Built-in Function SIN).
      spec = unit1-fix2/spec/u1-pencil-path.json.  Proof: unit1-fix2/verify_pencil_path.py.

Method sources (Blender 4.3 manual): Constraints > Relationship > Follow Path ("Fixed Position", "Offset Factor",
"Curve Radius"; the owner's location acts as an offset from the path point, which is why the follower is
un-parented and keeps only its offset); Constraints > Tracking > Track To and Damped Track; Animation > Drivers > Drivers Panel
(Single Property variable, Averaged Value type) and Drivers > Workflow & Examples (driver F-curve keyframes remap
the driver value; F-curve modifiers on driver curves); Graph Editor > F-Curve Modifiers (Generator, Built-in
Function); Object > Transform > Delta Transforms (offset on top of the main transform); Curves > Properties >
Geometry > Bevel "Start & End Mapping" (Resolution / Segments / Spline). Practice: camera dolly track + look-at
target (Blender Studio camera rigs, 'Dolly Camera Rig' in Add Camera Rigs add-on); 'object follows a curve while
the curve is revealed by bevel factor' is the standard write-on setup.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sparse_keys as sk


# ------------------------------------------------------------------ helpers
def _prop_driver(fc, owner, prop, var='v'):
    for m in list(fc.modifiers):
        fc.modifiers.remove(m)
    fc.keyframe_points.clear() if len(fc.keyframe_points) else None
    d = fc.driver; d.type = 'AVERAGE'
    for v in list(d.variables):
        d.variables.remove(v)
    v = d.variables.new(); v.name = var; v.type = 'SINGLE_PROP'
    v.targets[0].id_type = 'OBJECT'; v.targets[0].id = owner; v.targets[0].data_path = '["%s"]' % prop
    return fc


def _keys_on(fc, keys):
    """Write exact sparse keys (kit dict format) onto an F-curve (action or driver curve)."""
    fc.keyframe_points.clear() if len(fc.keyframe_points) else None
    sk.write_fcurve(fc, keys, -1e9, 1e9)


# Camera controller domain: percent. Spec keys are 0..1; Blender merges keys within 0.01, so a
# 0..1 driver remap with a close tail cannot land (U2-BUILDER-CAMERA-KEYS-3, GEN 09:34 EST
# Dec 25 2026). Scaling x (remap) / y (dolly) by 100 is an affine re-expression: the composed
# curve is identical, every gap grows x100. Pure functions, proven in kit/selftest_sparse_keys.py.
DOLLY_SCALE = 100.0


def scale_remap_keys(keys, scale=DOLLY_SCALE):
    """Driver remap keys on a scaled input domain: co/hl/hr x * scale, y untouched."""
    return [dict(k, co=[k['co'][0] * scale, k['co'][1]],
                 hl=[k['hl'][0] * scale, k['hl'][1]], hr=[k['hr'][0] * scale, k['hr'][1]])
            for k in keys]


def scale_dolly_keys(keys, scale=DOLLY_SCALE):
    """Controller keys keying the scaled property: co/hl/hr y * scale, frame x untouched."""
    return [dict(k, co=[k['co'][0], k['co'][1] * scale],
                 hl=[k['hl'][0], k['hl'][1] * scale], hr=[k['hr'][0], k['hr'][1] * scale])
            for k in keys]


def identity_remap_keys(scale=DOLLY_SCALE):
    """Scaled-domain identity driver remap: offset factor = controller percent / scale."""
    return [sk.key(0.0, 0.0, 'LINEAR'), sk.key(scale, 1.0, 'LINEAR')]


def _fcurve(id_, path, index=0, group=None):
    if id_.animation_data is None:
        id_.animation_data_create()
    if id_.animation_data.action is None:
        id_.animation_data.action = bpy_data().actions.new(id_.name + 'Action')
    act = id_.animation_data.action
    fc = act.fcurves.find(path, index=index)
    return fc or act.fcurves.new(path, index=index, action_group=group or '')


def _drop_fcurve(id_, path, index=0):
    ad = id_.animation_data
    if ad and ad.action:
        fc = ad.action.fcurves.find(path, index=index)
        if fc:
            ad.action.fcurves.remove(fc)


def bpy_data():
    import bpy
    return bpy.data


def _prop(ob, name, value, lo=None, hi=None, desc=''):
    ob[name] = float(value)
    ui = ob.id_properties_ui(name)
    kw = {'description': desc}
    if lo is not None: kw['min'] = lo
    if hi is not None: kw['max'] = hi
    ui.update(**kw)


# ------------------------------------------------------------------ camera
def camera_dolly_rig(scene, rig, camera=None, collection=None):
    import bpy
    cam = camera or scene.camera
    coll = collection or scene.collection
    import check_expect
    decl = check_expect.camera_rig_objects(rig)   # CHECK-SELFTEST-REF: names declared once, asserted in the build
    by = {v['kind']: k for k, v in decl.items() if v['kind'] != 'rail'}
    rails = [k for k, v in decl.items() if v['kind'] == 'rail']
    ctrl = bpy.data.objects.new(by['controller'], None); coll.objects.link(ctrl)
    prop = rig.get('prop', 'dolly')
    domain = rig.get('controller_domain', 'percent')
    if domain not in {'normalized', 'percent'}:
        raise ValueError('Unknown dolly controller domain ' + str(domain))
    scale = 1.0 if domain == 'normalized' else DOLLY_SCALE
    _prop(ctrl, prop, 0.0, 0.0, scale,
          'Camera move along both rails (0 = start, %g = end)' % scale)

    def rail(name, a, b, curve=None):
        cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.use_path = True
        if curve:
            # Bezier dolly track (U2-CAM-RIG); endpoints authoritative in a/b, as in spec_eval.rail_point
            cu.resolution_u = int(rig.get('rail_resolution', 64))
            sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(curve) - 1)
            for i, (bp, pt) in enumerate(zip(sp.bezier_points, curve)):
                bp.handle_left_type = 'FREE'; bp.handle_right_type = 'FREE'
                bp.co = a if i == 0 else b if i == len(curve) - 1 else pt['co']
                bp.handle_left = pt['hl']; bp.handle_right = pt['hr']
        else:
            sp = cu.splines.new('POLY'); sp.points.add(1)
            sp.points[0].co = (*a, 1.0); sp.points[1].co = (*b, 1.0)
        ob = bpy.data.objects.new(name, cu); coll.objects.link(ob); ob.hide_render = decl[name]['hide_render']
        return ob
    rail_cam = rail(rails[0], rig['start'], rig['end'], rig.get('camera_rail'))   # ' | camera rail'
    rail_aim = rail(rails[1], rig['look'], rig['target'], rig.get('aim_rail'))   # ' | aim rail'
    aim = bpy.data.objects.new(by['aim'], None); coll.objects.link(aim)

    def follow(ob, path, remap=None):
        c = ob.constraints.new('FOLLOW_PATH'); c.target = path
        c.use_fixed_location = True; c.use_curve_follow = False; c.offset_factor = 0.0
        fc = _prop_driver(c.driver_add('offset_factor'), ctrl, prop, prop)
        if remap:  # driver F-curve remaps dolly -> this rail's arc-length fraction (stroke-follower pattern)
            _keys_on(fc, remap); fc.extrapolation = 'CONSTANT'
        return c
    if cam.animation_data:
        cam.animation_data_clear()
    cam.parent = None
    cam.location = (0, 0, 0); cam.rotation_euler = (0, 0, 0); aim.location = (0, 0, 0)
    remap = rig.get('aim_remap_keys')
    # An identity remap can change the last bit. Preserve the original direct driver
    # on normalized rails and use the percentage domain for densely spaced remaps.
    identity = None if scale == 1.0 else identity_remap_keys(scale)
    follow(aim, rail_aim, scale_remap_keys(remap, scale) if remap else identity)
    follow(cam, rail_cam, identity)
    if rig.get('constraint') == 'DAMPED_TRACK':
        tt = cam.constraints.new('DAMPED_TRACK'); tt.target = aim
        tt.track_axis = rig.get('track', 'TRACK_NEGATIVE_Z')
    else:
        tt = cam.constraints.new('TRACK_TO'); tt.target = aim
        tt.track_axis = rig.get('track', 'TRACK_NEGATIVE_Z'); tt.up_axis = rig.get('up', 'UP_Y'); tt.use_target_z = False
    fc = _fcurve(ctrl, '["%s"]' % prop)
    _keys_on(fc, scale_dolly_keys(rig['dolly_keys'], scale)); fc.extrapolation = 'CONSTANT'
    return {'controller': ctrl, 'aim': aim, 'rails': (rail_cam, rail_aim)}


# ------------------------------------------------------------------ stroke follower (pencil writes the stroke)
def stroke_follower(scene, spec):
    """Rig + shot keys in one file (FIX1 patch fallback). The unit builder splits them: the rig lives in the prop
    library (stroke_follower_rig, run by the library extract) and the shot keys only the control
    (stroke_follower_keys) - Blender Studio practice: the rig is part of the asset, the shot animates its controls."""
    out = stroke_follower_rig(scene, spec)
    stroke_follower_keys(scene, spec)
    return out


def stroke_follower_rig(scene, spec, rest_draw=1.0):
    """Asset side: constraints, drivers and static pose only - no action, so overrides can take a local action.
    The curve's bevel driver reads the stroke OBJECT, so in an override hierarchy the curve sits between two
    overridden IDs and Blender overrides it automatically and remaps the driver target (lib_override.cc:
    'We tag all intermediary data-blocks in-between two overridden ones (e.g. if a shape-key has a driver using an
    armature object's bone, we need to override the shape-key/obdata...)'). Without that driver the curve is a leaf,
    is NOT overridden, and nothing keyed or driven on it survives in the shot (U1-SMOKE-CURVE S1, Dec 25 2026)."""
    import bpy
    from math import isclose
    stroke = bpy.data.objects[spec['stroke']]; pen = bpy.data.objects[spec['pencil']]
    tilt = bpy.data.objects[spec['tilt_child']]
    cu = stroke.data
    assert cu.splines[0].type == 'POLY', 'remap keys were computed for a POLY stroke'
    assert cu.bevel_factor_mapping_end == spec['bevel']['mapping_end']
    cu.use_path = True                          # anim path data for Follow Path (does not change the bevel mesh)

    # 1. one value: ["draw"] on the stroke object (keyed by the shot)
    dr = spec['draw']['prop']
    _prop(stroke, dr, rest_draw, 0.0, 1.0, 'Stroke drawn so far (0 = none, 1 = whole stroke); drives ink and pencil')

    # 2. ink: bevel_factor_end <- draw (the stored F-curve is replaced by the driver)
    _drop_fcurve(cu, spec['bevel']['remove_fcurve'])
    _prop_driver(cu.driver_add('bevel_factor_end'), stroke, dr, dr)

    # 3. pencil: un-parent (Follow Path adds the owner's transform as an offset), follow the stroke curve
    if pen.parent is not None:
        pen.parent = None
    from mathutils import Matrix
    pen.matrix_parent_inverse = Matrix.Identity(4)
    for c in [c for c in pen.constraints if c.type == 'FOLLOW_PATH']:
        pen.constraints.remove(c)
    fp = pen.constraints.new('FOLLOW_PATH'); fp.name = 'Follow the stroke'
    fp.target = stroke
    fp.use_fixed_location = spec['follow']['use_fixed_location']
    fp.use_curve_radius = spec['follow']['use_curve_radius']
    fp.use_curve_follow = spec['follow']['use_curve_follow']
    fp.offset_factor = 0.0
    fcd = _prop_driver(fp.driver_add('offset_factor'), stroke, dr, dr)
    _keys_on(fcd, spec['follow']['remap_keys']); fcd.extrapolation = 'CONSTANT'

    # 4. pencil static pose (its animated offsets are shot keys)
    for path, idxs in (('location', range(3)), ('rotation_euler', range(3)), ('scale', range(3))):
        for i in idxs:
            _drop_fcurve(pen, path, i)
    st = spec['pencil_static']
    pen.location = st['location']
    for i, v in enumerate(st['rotation_euler']):
        if v is not None:
            pen.rotation_euler[i] = v

    # 5. heading and tilt from the same value (no Python expressions: F-curve modifiers on driver curves)
    def gen(owner_name, d):
        ob = bpy.data.objects[owner_name]
        fc = _prop_driver(ob.driver_add(d['path'], d['index']), stroke, dr, dr)
        m = fc.modifiers.new(d['modifier'])
        m.use_additive = False
        if d['modifier'] == 'GENERATOR':
            m.mode = 'POLYNOMIAL'; m.poly_order = len(d['coefficients']) - 1
            for k, c in enumerate(d['coefficients']):
                m.coefficients[k] = c
        else:
            m.function_type = d['function_type']; m.amplitude = d['amplitude']
            m.phase_multiplier = d['phase_multiplier']; m.phase_offset = d['phase_offset']; m.value_offset = d['value_offset']
        return fc
    gen(spec['heading']['owner'], spec['heading'])
    gen(spec['tilt']['owner'], spec['tilt'])
    assert isclose(tilt.rotation_euler[1], 1.5707963, abs_tol=1e-5)
    return {'stroke': stroke, 'pencil': pen}


def stroke_follower_keys(scene, spec):
    """Shot side: keys on the control ["draw"] and the pencil's approach/exit offsets (local actions; on library
    overrides a new local Action is the supported way to animate - Blender 4.3 manual, Library Overrides >
    Animation & Overrides)."""
    import bpy
    stroke = bpy.data.objects[spec['stroke']]; pen = bpy.data.objects[spec['pencil']]
    dr = spec['draw']['prop']
    assert dr in stroke.keys(), 'stroke has no ["%s"]: the rig must come from the library (stroke_follower_rig)' % dr
    fc = _fcurve(stroke, '["%s"]' % dr); _keys_on(fc, spec['draw']['keys']); fc.extrapolation = 'CONSTANT'
    for ch in spec['pencil_channels']:
        fc = _fcurve(pen, ch['path'], ch['index'], 'Object Transforms'); _keys_on(fc, ch['keys'])
        fc.extrapolation = 'CONSTANT'
    return {'stroke': stroke, 'pencil': pen}


# ------------------------------------------------------------------ object data exposed as object controls
DATA_PROP = 'data|%s|%d'


def expose_data_channel(ob, path, index=0):
    """Asset side: an animated OBJECT-DATA property (e.g. a curve's bevel_factor_start) becomes a custom property on
    its object (rest = current value) driving the data property 1:1 (Averaged Value driver, no Python expression).
    The shot keys the object property. Why: in a library override hierarchy obdata that nothing depends on is not
    overridden (only Collections/Objects are boundary IDs), so keys written on linked curve data are lost; with the
    driver the curve sits between two overridden IDs and is overridden automatically with its driver remapped
    (Blender lib_override.cc intermediary tagging; manual Library Overrides > Override Hierarchies, Drivers).
    Same pattern as the dictionary controls and material Attribute(View Layer) exposure. Returns the prop name."""
    data = ob.data
    holder, attr = (data.path_resolve(path.rsplit('.', 1)[0]), path.rsplit('.', 1)[1]) if '.' in path else (data, path)
    cur = getattr(holder, attr)
    val = float(cur[index]) if hasattr(cur, '__len__') else float(cur)
    name = DATA_PROP % (path, index)
    _prop(ob, name, val, desc='Exposed %s[%d] of %s (drives the object data; key this, not the data)' % (path, index, data.name))
    ad = data.animation_data
    if ad and ad.action:
        f = ad.action.fcurves.find(path, index=index)
        if f:
            ad.action.fcurves.remove(f)
    fc = data.driver_add(path, index) if hasattr(cur, '__len__') else data.driver_add(path)
    _prop_driver(fc, ob, name, 'v')
    return name
