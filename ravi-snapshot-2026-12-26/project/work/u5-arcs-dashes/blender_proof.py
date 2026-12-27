"""U5-ARCS-DASHES Blender proof: build the bend layer in a factory scene (real bpy,
evaluated depsgraph) and judge geometry frame to frame while drawn.
Run: flock render-slot/blender.lock blender -b --factory-startup -t 2 --python work/u5-arcs-dashes/blender_proof.py
"""
import math, os, sys
import bpy
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import arrow_layer as AL

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_percentage = 1280, 100
mat = bpy.data.materials.new('Glass • object emission')
cam_data = bpy.data.cameras.new('Camera')
cam = bpy.data.objects.new('Camera', cam_data)
sc.collection.objects.link(cam)
cam.location = (3.79, 0.5, 1.03)
cam.rotation_euler = (1.5707963, 0, 0)   # look +Y at O/FAR
sc.camera = cam
plan = AL.plan_layer(os.path.join(ROOT, 'unit5-build', 'spec'))
coll = bpy.data.collections.new('bend proof')
sc.collection.children.link(coll)
hubs = AL.build_hubs(bpy, plan, coll)
made = AL.build_arrows(bpy, plan, coll)
bend = AL.build_bend(bpy, plan, coll)
dashes = AL.build_dashes(bpy, plan, cam, coll)
axis = AL.build_axis_dashes(bpy, plan, cam, coll)
print('built arrows', len(made), 'bend', sorted(bend), 'dashes', len(dashes), 'axis', len(axis))
hub_pts = plan['hubs']; FAR, O = hub_pts['Hub | distant'], hub_pts['Hub | local']

def evaluated(name, frame):
    sc.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    ob = bpy.data.objects[name].evaluated_get(dg)
    mw = ob.matrix_world
    verts = [tuple(mw @ v.co) for v in ob.data.vertices]
    return ob, verts

def near(verts, pt):
    return min(math.dist(v, pt) for v in verts)

bad = []
for frame in (1816, 1840, 1900, 2155):
    for p in plan['bend']['arcs']:
        ob, verts = evaluated(p['names']['line'], frame)
        if ob.hide_render:
            bad.append('%s hidden at %d' % (p['id'], frame))
        if not verts:
            bad.append('%s no evaluated verts at %d' % (p['id'], frame)); continue
        d_tail = near(verts, FAR)
        d_tip = near(verts, AL.tip_at(p['tip'], frame))
        if d_tail > 0.01 or d_tip > 0.01:
            bad.append('%s arc ends off at %d: tail %.4f tip %.4f' % (p['id'], frame, d_tail, d_tip))
    print('frame', frame, 'arcs evaluated ok so far, bad', len(bad))
for frame, want_hidden in ((1813, True), (1814, False), (2155, False), (2156, True)):
    ob, _v = evaluated('Arc | canoe', frame)
    print('arc canoe hide_render at', frame, ob.hide_render)
    if ob.hide_render != want_hidden:
        bad.append('arc canoe hide at %d = %s want %s' % (frame, ob.hide_render, want_hidden))
for frame in (1715, 1800, 1900, 1942):
    ob, verts = evaluated('Dash | canoe', frame)
    print('dash canoe frame', frame, 'verts', len(verts), 'alpha', round(ob.color[3], 3))
    if frame > 1715 and not verts:
        bad.append('dash canoe no verts at %d' % frame)
for frame in (1613, 1633, 1654):
    ob, verts = evaluated('Glow run | canoe', frame)
    print('glow canoe frame', frame, 'verts', len(verts), 'alpha', round(ob.color[3], 3))
    if not verts:
        bad.append('glow canoe no verts at %d' % frame)
for frame in (2446, 2500, 3200, 3380):
    for name in ('Mean • shaft', 'Mean • head'):
        ob, verts = evaluated(name, frame)
        print(name, 'frame', frame, 'verts', len(verts), 'alpha', round(ob.color[3], 3),
              'hide', ob.hide_render)
        if not verts or ob.hide_render:
            bad.append('%s not drawn at %d' % (name, frame))
ob, verts = evaluated('Common run', 1900)
print('common run 1900 verts', len(verts), 'near FAR %.4f near O %.4f' % (near(verts, FAR), near(verts, O)))
if near(verts, FAR) > 0.01 or near(verts, O) > 0.01:
    bad.append('common run ends off at 1900')
for frame in (3219, 3300, 3380):
    ob, verts = evaluated('Axis dash | landed-size-plus', frame)
    print('landed size+ frame', frame, 'verts', len(verts), 'alpha', round(ob.color[3], 3))
    if frame > 3219 and not verts:
        bad.append('landed axis no verts at %d' % frame)
print('BLENDER PROOF', 'PASS' if not bad else 'FAIL %s' % bad[:10])
sys.exit(1 if bad else 0)
