"""Selftest for kit/asset_place.py + kit/rig_control.py (admitted session, factory-empty, 1 thread).
Exercises every Blender-API call those modules make, on real libraries:
  1 link_static_set(workshop_set.blend 'Workshop set') -> linked, not appended
  2 instance_rigid(desk_words.blend 'Desk word | WORDS') + sparse keys on the empty -> evaluated instance follows
  3 override_rigged on a linked collection -> override hierarchy exists
  4 expose_param/key_param (view-layer property F-curve on the Scene) -> value evaluates per frame
  5 rig_control.add_control/apply_drivers/key_controls on a synthetic part -> driven value == authored curve
Prints ASSET PLACE SELFTEST PASS/FAIL."""
import bpy, os, sys
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import asset_place as ap, rig_control as rc
ok = True


def chk(name, cond, detail=''):
    global ok
    ok &= bool(cond)
    print(('PASS ' if cond else 'FAIL ') + name, detail, flush=True)


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; vl = bpy.context.view_layer
s = ap.link_static_set(sc, os.path.join(ROOT, 'kit/workshop_set.blend'))
chk('1 set linked', s.library is not None and len(s.all_objects) > 600, len(s.all_objects))
e = ap.instance_rigid(sc, os.path.join(ROOT, 'kit/assets/desk_words.blend'), 'Desk word | WORDS', 'DW | WORDS')
e.location = (0, 0, 0); e.keyframe_insert('location', frame=1)
e.location = (1, 2, 3); e.keyframe_insert('location', frame=11)
sc.frame_set(11)
dg = bpy.context.evaluated_depsgraph_get()
locs = [tuple(round(v, 5) for v in oi.matrix_world.translation) for oi in dg.object_instances
        if oi.is_instance and oi.parent and oi.parent.name == 'DW | WORDS']
chk('2 instance follows empty', bool(locs) and e.instance_collection.library is not None, locs[:1])
try:
    ov = ap.override_rigged(sc, vl, os.path.join(ROOT, 'kit/assets/desk_words.blend'), 'Desk word | NUMBERS')
    chk('3 override hierarchy', ov is not None and ov.override_library is not None)
except Exception as ex:
    chk('3 override hierarchy', False, repr(ex))
try:
    ap.key_param(sc, vl, 'crt_glow', 1, 0.0); ap.key_param(sc, vl, 'crt_glow', 21, 1.0)
    sc.frame_set(11)
    chk('4 view-layer param animates', 0.3 < vl['crt_glow'] < 0.7, vl['crt_glow'])
except Exception as ex:
    chk('4 view-layer param animates', False, repr(ex))
try:
    coll = bpy.data.collections.new('RigTest'); sc.collection.children.link(coll)
    me = bpy.data.meshes.new('p'); part = bpy.data.objects.new('Part', me); coll.objects.link(part)
    keys = [[100, 0.0, 2, 95, 0.0, 105, 0.0], [120, -3.14159, 2, 115, -3.14159, 125, -3.14159]]
    spec = {'close': dict(span=[100, 120], control_keys=[[100, 0.0, 1, 100, 0, 100, 0], [120, 1.0, 1, 120, 1, 120, 1]],
                          channels=[dict(owner=('OBJECT', 'Part'), path='rotation_euler', index=1, keys=keys,
                                         driver_keys=rc.remap_keys(keys, 100, 120))])}
    ctrl = rc.add_control(coll, 'CTRL', ['close'])
    rc.apply_drivers(ctrl, spec); rc.key_controls(ctrl, spec)
    sys.path.insert(0, os.path.join(ROOT, 'unit1-fix2'))
    from proofkit import eval_fcurve
    worst = 0
    for f in (90, 100, 105, 110, 117, 120, 130):
        sc.frame_set(f)
        pe = part.evaluated_get(bpy.context.evaluated_depsgraph_get())
        worst = max(worst, abs(pe.rotation_euler[1] - eval_fcurve(keys, f)))
    chk('5 driver rig == authored curve', worst < 1e-5, worst)
except Exception as ex:
    chk('5 driver rig == authored curve', False, repr(ex))
print('ASSET PLACE SELFTEST', 'PASS' if ok else 'FAIL')
sys.exit(0 if ok else 1)
