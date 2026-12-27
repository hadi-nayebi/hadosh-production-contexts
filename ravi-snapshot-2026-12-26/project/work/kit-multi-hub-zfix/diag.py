"""KIT-MULTI-HUB-ZFIX diagnosis: same two-hub build as work/kit-multi-hub/blender_proof.py,
printing each Z object's parent chain, evaluated matrix_world translation, and evaluated
geometry world bbox, so the cause is measured in Blender, not inferred."""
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
sc.frame_set(1400)
dg = bpy.context.evaluated_depsgraph_get()
for name, rec in made.items():
    g = rec['grid']
    print('GRID', name, 'parent', g.parent.name if g.parent else None,
          'world', tuple(round(c, 6) for c in g.evaluated_get(dg).matrix_world.translation))
    for o in rec.get('z') or []:
        chain = []
        q = o
        while q is not None:
            chain.append(q.name); q = q.parent
        ev = o.evaluated_get(dg)
        bbox = None; dash = None
        me = ev.to_mesh() if ev.type == 'MESH' else None
        if me and len(me.vertices):
            ws = [ev.matrix_world @ v.co for v in me.vertices]
            bbox = tuple((round(min(w[i] for w in ws), 6), round(max(w[i] for w in ws), 6)) for i in range(3))
            zs = sorted(round(w.z, 6) for w in ws)
            clusters, start, prev = [], zs[0], zs[0]
            for z in zs[1:]:
                if z - prev > 0.01:
                    clusters.append((start, prev)); start = z
                prev = z
            clusters.append((start, prev))
            dash = (len(zs), clusters)
        if me:
            ev.to_mesh_clear()
        print('ZOBJ', o.name, 'chain', ' < '.join(chain),
              'world', tuple(round(c, 6) for c in ev.matrix_world.translation), 'bbox', bbox)
        if dash:
            print('ZDASH', o.name, 'verts', dash[0], 'clusters', dash[1])
# old state in the same session: rulers at world identity, no parent (pre-fix place()).
# With world-position screen math this must give the same dash clusters as the parented state.
for rec in made.values():
    for o in rec.get('z') or []:
        if o.type == 'MESH':
            o.parent = None; o.matrix_parent_inverse.identity(); o.location = (0, 0, 0)
sc.frame_set(1400)
dg = bpy.context.evaluated_depsgraph_get()
for rec in made.values():
    for o in rec.get('z') or []:
        if o.type != 'MESH':
            continue
        ev = o.evaluated_get(dg); me = ev.to_mesh()
        ws = [ev.matrix_world @ v.co for v in me.vertices]
        bbox = tuple((round(min(w[i] for w in ws), 6), round(max(w[i] for w in ws), 6)) for i in range(3))
        zs = sorted(round(w.z, 6) for w in ws)
        clusters, start, prev = [], zs[0], zs[0]
        for z in zs[1:]:
            if z - prev > 0.01:
                clusters.append((start, prev)); start = z
            prev = z
        clusters.append((start, prev))
        ev.to_mesh_clear()
        print('ZIDENTITY', o.name, 'bbox', bbox, 'verts', len(zs), 'clusters', clusters)
print('DIAG DONE')
