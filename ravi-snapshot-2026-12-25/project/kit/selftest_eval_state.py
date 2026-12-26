"""Factory-scene test for kit/eval_state.py (RENDER-STATE-EVAL). Run:
blender -b --factory-startup --python kit/selftest_eval_state.py
Builds a tiny scene; no unit scene opened, nothing saved, nothing rendered."""
import bpy, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eval_state as E

sc = bpy.context.scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
sc.frame_start, sc.frame_end = 1, 20
fails = []

def chk(name, cond):
    print(('PASS ' if cond else 'FAIL ') + name)
    if not cond:
        fails.append(name)

# 1) constraint-placed object: card follows a keyed target via Copy Location (card itself has NO keys)
tgt = bpy.data.objects.new('Target', None); sc.collection.objects.link(tgt)
tgt.location = (0, 0, 0); tgt.keyframe_insert('location', frame=1)
tgt.location = (2, 0, 0); tgt.keyframe_insert('location', frame=10)
tgt.location = (2, 0, 0); tgt.keyframe_insert('location', frame=20)
me = bpy.data.meshes.new('m'); me.from_pydata([(0, 0, 0), (1, 0, 0), (0, 1, 0)], [], [(0, 1, 2)])
card = bpy.data.objects.new('Card', me); sc.collection.objects.link(card)
c = card.constraints.new('COPY_LOCATION'); c.target = tgt
# 2) driver-scaled object (no keys): scale.x driven by frame
drv = bpy.data.objects.new('Driven', me.copy()); sc.collection.objects.link(drv)
d = drv.driver_add('scale', 0).driver; d.type = 'SCRIPTED'; d.expression = '1 + frame*0.1'
# 3) parented shaft: child of a keyed Hub, child has no keys
hub = bpy.data.objects.new('Hub', None); sc.collection.objects.link(hub)
hub.rotation_euler = (0, 0, 0); hub.keyframe_insert('rotation_euler', frame=1)
hub.rotation_euler = (0, 0, 1.0); hub.keyframe_insert('rotation_euler', frame=20)
shaft = bpy.data.objects.new('Shaft | a', me.copy()); sc.collection.objects.link(shaft)
shaft.parent = hub; shaft.location = (1, 0, 0)
cam_d = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('Camera', cam_d); sc.collection.objects.link(cam); sc.camera = cam

def iso_sig(scene, f, only):
    """Signature with all other objects hidden from the check: compare changes caused by one object."""
    return E.frame_signature(scene, f)

# old route signature (what render.py/film.py used): fcurve.evaluate on the ACTIONS ASSIGNED to the scene's
# animated IDs only. Driver F-curves were never read, and orphan actions left in bpy.data.actions by
# animation_data_clear() were never read either (RSE-SELFTEST, Dec 25 2026: the first control iterated
# bpy.data.actions, so the orphaned Hub/Target actions changed between f6 and f9 and the control failed).
def old_state(f):
    vals = []
    for o in sorted(sc.objects, key=lambda o: o.name):
        ad = o.animation_data
        if ad and ad.action:
            vals += [(o.name, c.data_path, c.array_index, round(c.evaluate(f), 6)) for c in ad.action.fcurves]
    return tuple(vals)

# Frames 12 vs 15: Target holds (keys 10 & 20 same) -> old fcurve-only target part equal, but Hub rotates
# so use a scene variant per case. Case A: constraint - make target move via a SECOND constraint-free path:
# Simplest proof per case: compute signatures before/after changing ONLY the non-keyed mechanism.
s1 = E.frame_signature(sc, 5); s1b = E.frame_signature(sc, 5)
chk('deterministic: same frame -> same signature', s1 == s1b)

# Case 1 constraint: freeze everything else, move target via constraint influence (no fcurve change)
sig_a = E.frame_signature(sc, 15)
c.influence = 0.5
sig_b = E.frame_signature(sc, 15)
c.influence = 1.0
chk('constraint change (no fcurve change) -> signature changes', sig_a != sig_b)
R = E.EvalReader(sc); R.set(5)
chk('EvalReader reads constraint-placed card at target (f5)', abs(R.matrix(card).translation.x - R.matrix(tgt).translation.x) < 1e-6)

# Case 2 driver: frames 3 and 4 differ only by the driver (other anim also moves, so isolate by muting keys)
for a in bpy.data.actions:
    for fc in a.fcurves:
        fc.mute = True
s3, s4 = E.frame_signature(sc, 3), E.frame_signature(sc, 4)
chk('driver-only change: evaluated signature differs f3 vs f4', s3 != s4)
R.set(4)
chk('EvalReader reads driver scale 1.4 at f4', abs(R.ev(drv).scale.x - 1.4) < 1e-6)
for a in bpy.data.actions:
    for fc in a.fcurves:
        fc.mute = False

# Case 3 parented shaft: remove driver so only hub rotation varies; shaft has no keys of its own
drv.driver_remove('scale', 0)
tgt.animation_data_clear()
R.set(1); m1 = R.matrix(shaft)
R.set(20); m20 = R.matrix(shaft)
chk('EvalReader: parented shaft world position follows Hub rotation', (m1.translation - m20.translation).length > 0.4)
s_1, s_20 = E.frame_signature(sc, 1), E.frame_signature(sc, 20)
chk('parent motion -> signature differs', s_1 != s_20)

# Control: the OLD route key misses a constraint-only move. Target unkeyed; move it by changing a
# driver on the target -> card (constraint) moves, no fcurve anywhere changes.
hub.animation_data_clear()
hold = bpy.data.objects.new('Holder', None); sc.collection.objects.link(hold)
hold.keyframe_insert('location', frame=1); hold.keyframe_insert('location', frame=20)
dd = tgt.driver_add('location', 1).driver; dd.type = 'SCRIPTED'; dd.expression = 'frame*0.05'
old_a, old_b = old_state(6), old_state(9)
new_a, new_b = E.frame_signature(sc, 6), E.frame_signature(sc, 9)
chk('CONTROL: old fcurve-only key says f6 == f9 (would reuse a stale frame)', old_a == old_b and len(old_a) == 3)
chk('new evaluated key says f6 != f9 (card moved via driver+constraint)', new_a != new_b)
R.set(9)
chk('card evaluated y = 0.45 at f9', abs(R.matrix(card).translation.y - 0.45) < 1e-6)

# Hold detection still works: no motion at all -> equal signatures (reuse preserved)
tgt.driver_remove('location', 1)
chk('static scene: f6 == f9 (holds still reused)', E.frame_signature(sc, 6) == E.frame_signature(sc, 9))

# Custom property (grid_alpha style) keyed on an instance empty
inst = bpy.data.objects.new('GridInst', None); sc.collection.objects.link(inst)
inst['grid_alpha'] = 0.0; inst.keyframe_insert('["grid_alpha"]', frame=1)
inst['grid_alpha'] = 1.0; inst.keyframe_insert('["grid_alpha"]', frame=10)
chk('custom prop grid_alpha change -> signature differs', E.frame_signature(sc, 2) != E.frame_signature(sc, 8))

# Geometry Nodes object (FA-J32-style): geometry changes with time, no keys anywhere on it
gn_o = bpy.data.objects.new('Dash', me.copy()); sc.collection.objects.link(gn_o)
inst.animation_data_clear()
md = gn_o.modifiers.new('GN', 'NODES')
ng = bpy.data.node_groups.new('t', 'GeometryNodeTree')
ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
gi = ng.nodes.new('NodeGroupInput'); go = ng.nodes.new('NodeGroupOutput')
st = ng.nodes.new('GeometryNodeInputSceneTime'); cx = ng.nodes.new('ShaderNodeCombineXYZ')
sp = ng.nodes.new('GeometryNodeSetPosition')
ng.links.new(gi.outputs[0], sp.inputs['Geometry']); ng.links.new(st.outputs['Frame'], cx.inputs['X'])
ng.links.new(cx.outputs[0], sp.inputs['Offset']); ng.links.new(sp.outputs[0], go.inputs[0])
md.node_group = ng
chk('Geometry Nodes time-driven geometry -> signature differs', E.frame_signature(sc, 3) != E.frame_signature(sc, 7))
bpy.data.objects.remove(gn_o)
chk('after removing GN object, static again: f3 == f7', E.frame_signature(sc, 3) == E.frame_signature(sc, 7))

# Attribute-only GN change (EVAL-STATE-ATTRS): vertices never move, only a stored
# FLOAT_COLOR attribute changes -> signature must differ (known-bad pre-fix: equal).
at_o = bpy.data.objects.new('AttrOnly', me.copy()); sc.collection.objects.link(at_o)
md2 = at_o.modifiers.new('GN', 'NODES')
ng2 = bpy.data.node_groups.new('t2', 'GeometryNodeTree')
ng2.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
ng2.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
gi2 = ng2.nodes.new('NodeGroupInput'); go2 = ng2.nodes.new('NodeGroupOutput')
store = ng2.nodes.new('GeometryNodeStoreNamedAttribute')
store.data_type = 'FLOAT_COLOR'; store.domain = 'POINT'
store.inputs['Name'].default_value = 'Col'
store.inputs['Value'].default_value = (1.0, 0.0, 0.0, 1.0)
ng2.links.new(gi2.outputs[0], store.inputs['Geometry'])
ng2.links.new(store.outputs[0], go2.inputs[0])
md2.node_group = ng2
sig_red = E.frame_signature(sc, 5)
store.inputs['Value'].default_value = (0.0, 1.0, 0.0, 1.0)
chk('GN attribute-only colour change -> signature differs', sig_red != E.frame_signature(sc, 5))
bpy.data.objects.remove(at_o)

# Scene / view-layer custom properties (RSE-SCENE-PROPS): Attribute(View Layer) values.
vl = sc.view_layers[0]
vl['crt_glow'] = 0.5
sig_vl = E.frame_signature(sc, 5)
vl['crt_glow'] = 0.6
chk('view-layer custom prop change -> signature differs', sig_vl != E.frame_signature(sc, 5))
sc['crt_glow'] = 0.5
sig_sc = E.frame_signature(sc, 5)
sc['crt_glow'] = 0.6
chk('scene custom prop change -> signature differs', sig_sc != E.frame_signature(sc, 5))

# Instance identity beyond name+matrix: same instancer empty, same matrix, different
# instanced geometry/material -> signature must differ.
def inst_coll(coll_name, obj_name, mat_name):
    coll = bpy.data.collections.new(coll_name)
    o = bpy.data.objects.new(obj_name, me.copy())
    o.data.materials.append(bpy.data.materials.new(mat_name))
    coll.objects.link(o)
    return coll
inst_empty = bpy.data.objects.new('Instancer', None); sc.collection.objects.link(inst_empty)
inst_empty.instance_type = 'COLLECTION'
inst_empty.instance_collection = inst_coll('CollA', 'InstA', 'MatA')
sig_ia = E.frame_signature(sc, 5)
inst_empty.instance_collection = inst_coll('CollB', 'InstB', 'MatB')
chk('instance geometry/material identity change -> signature differs',
    sig_ia != E.frame_signature(sc, 5))

print('RESULT', 'PASS' if not fails else 'FAIL ' + ', '.join(fails))
sys.exit(1 if fails else 0)
