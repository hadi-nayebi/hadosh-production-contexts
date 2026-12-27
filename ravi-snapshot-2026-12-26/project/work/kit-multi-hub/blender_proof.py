"""KIT-MULTI-HUB real-Blender proof (needs Ravi's admission to the Blender slot; ~1 session, no render).
Run (from PROJ, once admitted):
  flock render-slot/blender.lock ~/workspace/tools/blender-4.3.2/blender -b --factory-startup --python work/kit-multi-hub/blender_proof.py > work/kit-multi-hub/after/blender_proof.log 2>&1
Builds two named hubs (Unit 5 shape: 'Hub | local', 'Hub | distant' = O - 1.023*d4) and two computer-env grid windows
(local z_axis false, distant z_axis true -- the computer Z ruler path the dry-run fake cannot run) through
arrow_layer.build_hubs/build_grids with the linked kit grid asset, then judges Blender's evaluated matrices with
arrow_layer.verify_grids and checks the Z objects exist only on the Z-on window. Prints BLENDER PROOF PASS/FAIL."""
import os, sys
import bpy
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import arrow_layer as AL  # noqa: E402

O = (0.0, 0.0, 0.0)
d4 = (-0.57735, -0.57735, 0.57735)
FAR = tuple(O[i] - 1.023 * d4[i] for i in range(3))
sets = {'hubs': {'Hub | local': list(O), 'Hub | distant': list(FAR)}, 'z_story_frame': 393, 'grids': [
    dict(name='U5 local 1', hub='Hub | local', size=1.0, appear=217, leave=929, pulses=[], env='computer', z_axis=False,
         z_axis_reason='speed axis grows at 393 inside this window: the scene axis asset draws Z', reason='proof'),
    dict(name='U5 distant 1', hub='Hub | distant', size=1.0, appear=930, leave=1814, pulses=[], env='computer',
         z_axis=True, z_axis_reason='Z introduced at 393, before this window opens', reason='proof')]}
hubs = AL.plan_hubs(sets)
plan = dict(hubs=hubs, grids=AL.plan_grids(sets, hubs), arrows=[], leaders=[])
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, 1900
cam = bpy.data.objects.new('Camera', bpy.data.cameras.new('Camera'))
sc.collection.objects.link(cam); cam.location = (3, -3, 2); sc.camera = cam
coll = bpy.data.collections.new('U5 | arrows'); sc.collection.children.link(coll)
hub_objs = AL.build_hubs(bpy, plan, coll)
made = AL.build_grids(bpy, plan, hub_objs, cam)
bad = []
for fr in (600, 1400):
    sc.frame_set(fr)
    dg = bpy.context.evaluated_depsgraph_get()
    hw = {n: AL._m4(o.evaluated_get(dg).matrix_world) for n, o in hub_objs.items()}
    gw, lk = {}, {}
    for g in plan['grids']:
        ob = made[g['name']]['grid']
        md = [m for m in ob.modifiers if m.type == 'NODES']
        lk[g['name']] = bool(md and md[0].node_group is not None and md[0].node_group.library is not None)
        gw[g['name']] = AL._m4(ob.evaluated_get(dg).matrix_world)
    bad += ['f%d %s' % (fr, b) for b in AL.verify_grids(plan, hw, gw, lk)]
if made['U5 local 1'].get('z'):
    bad.append('local window (z_axis false) built Z objects %s' % [o.name for o in made['U5 local 1']['z']])
zd = made['U5 distant 1'].get('z') or []
if not zd or any(o.parent is not hub_objs['Hub | distant'] for o in zd):
    bad.append('distant window (z_axis true): Z rulers missing or not on Hub | distant %s' % [o.name for o in zd])
print('hubs', {n: tuple(round(c, 6) for c in o.matrix_world.translation) for n, o in hub_objs.items()})
print('grids', {n: m['grid'].name for n, m in made.items()}, 'distant Z', [o.name for o in zd])
print('BLENDER PROOF %s %s' % ('PASS' if not bad else 'FAIL', bad[:8]))
