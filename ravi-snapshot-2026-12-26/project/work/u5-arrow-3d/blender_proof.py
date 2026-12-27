"""U5-ARROW-3D Blender proof: build ONE moving-hub tip arrow (canoe) in real Blender from the live
Unit 5 spec plan, evaluate at frames on both hubs and at the switch, judge tail/tip/head from
Blender-evaluated matrices. Run: flock render-slot/blender.lock blender -b --factory-startup
--python work/u5-arrow-3d/blender_proof.py"""
import json, math, os, sys
import bpy
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import arrow_layer as AL

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, 3380
plan = AL.plan_layer(os.path.join(ROOT, 'unit5-build', 'spec'))
p = [x for x in plan['arrows'] if x['id'] == 'canoe'][0]
sub = dict(plan, arrows=[p])
mat = bpy.data.materials.new(p['material']['shaft'][0])
coll = bpy.data.collections.new(AL.COLL_NAME)
sc.collection.children.link(coll)
hubs = AL.build_hubs(bpy, plan, coll)
made = AL.build_arrows(bpy, sub, coll)['canoe']

bad = []
for f in (100, 300, 929, 930, 1500, 1814, 1815, 2500, 3115, 3116, 3380):
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    root = made['root'].evaluated_get(dg).matrix_world
    head = made['head'].evaluated_get(dg)
    verts = [tuple(head.matrix_world @ v.co) for v in head.data.vertices]
    apex = verts[AL.SEGMENTS]
    hn, hub, _q, length, tip = AL._tip_state(p, f)
    tail_err = math.dist(tuple(root.translation), hub)
    tip_err = math.dist(apex, tip)
    drawn = any(a <= f <= b for a, b in p['drawn_runs'])
    hide = made['shaft'].evaluated_get(dg).hide_render
    print('f%d hub %s tail_err %.3g tip_err %.3g length %.4f drawn %s hide_render %s'
          % (f, hn, tail_err, tip_err, length, drawn, hide))
    if tail_err > 1e-4:
        bad.append('f%d tail off %s by %.3g' % (f, hn, tail_err))
    if tip_err > 1e-4:
        bad.append('f%d built tip off declared tip by %.3g' % (f, tip_err))
    if hide == drawn:
        bad.append('f%d hide_render %s but drawn %s' % (f, hide, drawn))
# rest geometry vs plan (verify path)
sc.frame_set(p['rest_frame'])
dg = bpy.context.evaluated_depsgraph_get()
def grab(role):
    ob = made[role].evaluated_get(dg)
    return [tuple(ob.matrix_world @ v.co) for v in ob.data.vertices]
bad += AL.geometry_problems(p, grab('shaft'), grab('head'), frame=p['rest_frame'])
print('BLENDER PROOF', 'PASS' if not bad else 'FAIL %s' % bad)
sys.exit(1 if bad else 0)
