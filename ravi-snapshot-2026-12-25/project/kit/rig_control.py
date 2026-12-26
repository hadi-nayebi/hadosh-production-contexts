"""One-control rig for an asset with internal motion (used by kit/build_unit.py).

Method (cited):
  * Blender 4.3 manual, Animation > Drivers > Drivers Panel / Driver F-Curve: a driver's
    F-curve maps the driver value (input) to the property value (output); keyframes on
    the driver F-curve shape that mapping.  Shape keys are driven the same way
    (manual: Shape Keys > "driven shape keys").
  * Blender Studio shot builder (studio.blender.org/tools/addons/expo-manager/asset):
    props with internal motion are linked with ONE library override at the asset root;
    the shot keys only the asset's control properties.
So: the asset file holds a control empty with custom props (e.g. leaf_1, close); each moving
part channel has a driver reading one prop, and the driver F-curve carries that part's
authored curve, re-expressed on a 0..1 input.  The shot keys each prop with two LINEAR
keys (0 at span start, 1 at span end).  Because the time map is affine, the composed result
is the authored curve exactly (Bezier handles map affinely with the keys).

Pure-Python part (build_spec / eval_channel) runs with no Blender; apply_* needs bpy and is
compile-checked until the admitted selftest session.
"""
import math

try:
    import bpy
except ImportError:
    bpy = None

IPO = {'CONSTANT': 0, 'LINEAR': 1, 'BEZIER': 2}


def f32(x):
    import struct
    return struct.unpack('f', struct.pack('f', float(x)))[0]


def keys_from_dump(fc_keys):
    """keys-FIX1.json key dicts -> [[x,y,ipo,hlx,hly,hrx,hry]] (proofkit format)."""
    return [[k['co'][0], k['co'][1], IPO[k['ipo']], k['hl'][0], k['hl'][1], k['hr'][0], k['hr'][1]]
            for k in fc_keys]


def remap_keys(keys, s, e):
    """Express a time F-curve on the 0..1 control input: x' = (x - s) / (e - s), float32-stored."""
    L = float(e - s)
    m = lambda x: f32((x - s) / L)
    return [[m(k[0]), k[1], k[2], m(k[3]), k[4], m(k[5]), k[6]] for k in keys]


def build_spec(controls, actions, owner_of_action):
    """controls: {prop: {'channels': [(action, path, index)], 'span': None|(s,e)}}.
    Returns the rig spec: per prop the control keys and per channel the driver F-curve keys."""
    spec = {}
    for prop, c in controls.items():
        chans = []
        xs = []
        for act, path, idx in c['channels']:
            fc = next(f for f in actions[act] if f['path'] == path and f['index'] == idx)
            k = keys_from_dump(fc['keys'])
            xs += [k[0][0], k[-1][0]]
            chans.append(dict(action=act, owner=owner_of_action[act], path=path, index=idx, keys=k))
        s, e = c.get('span') or (min(xs), max(xs))
        for ch in chans:
            ch['driver_keys'] = remap_keys(ch['keys'], s, e)
        spec[prop] = dict(span=[s, e],
                          control_keys=[[s, 0.0, 1, s, 0.0, s, 0.0], [e, 1.0, 1, e, 1.0, e, 1.0]],
                          channels=chans)
    return spec


# ---------------- Blender side (compile-checked until the admitted session) ----------------
def add_control(asset_coll, name, props):
    """Control empty inside the asset collection; props are library-overridable."""
    ob = bpy.data.objects.get(name) or bpy.data.objects.new(name, None)
    if ob.name not in asset_coll.objects:
        asset_coll.objects.link(ob)
    for p in props:
        ob[p] = 0.0
        ob.id_properties_ui(p).update(min=0.0, max=1.0, soft_min=0.0, soft_max=1.0)
        ob.property_overridable_library_set('["%s"]' % p, True)
    return ob


def _id_for(owner):
    """owner = ('OBJECT', name) or ('SHAPEKEY', mesh object name)."""
    kind, name = owner
    ob = bpy.data.objects[name]
    return ob if kind == 'OBJECT' else ob.data.shape_keys


def apply_drivers(ctrl, rig_spec):
    """Inside the ASSET file: one driver per channel reading ctrl[prop]; driver F-curve = driver_keys.
    Removes the part's own action (the motion now lives on the control). Driver keys live on a
    0..1 input, so their x gaps are validated like every builder key set (Blender merges keys
    within 0.01 on insert/update; a channel whose remapped keys are that close fails by name
    here, in the asset build, instead of silently merging -- U2-BUILDER-CAMERA-KEYS-3)."""
    import sparse_keys as _sk  # lazy, as in asset_place.key_presence
    for prop, p in rig_spec.items():
        for ch in p['channels']:
            _sk.validate_key_xs([k[0] for k in ch['driver_keys']],
                                'rig_control driver_keys %s %s' % (prop, ch.get('path')))
    for prop, p in rig_spec.items():
        for ch in p['channels']:
            idb = _id_for(ch['owner'])
            if idb.animation_data and idb.animation_data.action:
                idb.animation_data.action = None
            fc = idb.driver_add(ch['path'], ch['index']) if ch['path'] in ('location', 'rotation_euler', 'scale') \
                else idb.driver_add(ch['path'])
            drv = fc.driver
            drv.type = 'AVERAGE'
            while drv.variables:
                drv.variables.remove(drv.variables[0])
            v = drv.variables.new()
            v.name = 'p'
            v.type = 'SINGLE_PROP'
            v.targets[0].id_type = 'OBJECT'
            v.targets[0].id = ctrl
            v.targets[0].data_path = '["%s"]' % prop
            for m in list(fc.modifiers):
                fc.modifiers.remove(m)
            fc.keyframe_points.clear()
            fc.keyframe_points.add(len(ch['driver_keys']))
            for kp, k in zip(fc.keyframe_points, ch['driver_keys']):
                kp.co = (k[0], k[1])
                kp.interpolation = {0: 'CONSTANT', 1: 'LINEAR', 2: 'BEZIER'}[k[2]]
                kp.handle_left_type = 'FREE'
                kp.handle_right_type = 'FREE'
                kp.handle_left = (k[3], k[4])
                kp.handle_right = (k[5], k[6])
            fc.extrapolation = 'CONSTANT'


def key_controls(ctrl_override, rig_spec):
    """In the SHOT: two LINEAR keys per control prop on the overridden control empty."""
    for prop, p in rig_spec.items():
        for k in p['control_keys']:
            ctrl_override[prop] = k[1]
            ctrl_override.keyframe_insert('["%s"]' % prop, frame=k[0])
        fc = ctrl_override.animation_data.action.fcurves.find('["%s"]' % prop)
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
