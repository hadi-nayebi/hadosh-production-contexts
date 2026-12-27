"""Supplement review (read-only). Usage:
blender -b SCENE.blend -t 1 --python sample_scene.py -- MODE OUT
MODE curves : sample every F-curve at every integer frame -> OUT.npz + OUT.json (keys/owners)
MODE texts  : project every text object's bbox every frame -> OUT.json
MODE leaders: leader objects geometry/alpha over frames -> OUT.json
Never saves the .blend.
"""
import bpy, sys, json, numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
mode, out = argv[0], argv[1]
sc = bpy.context.scene
f0, f1 = sc.frame_start, sc.frame_end

def owners():
    m = {}
    colls = [bpy.data.objects, bpy.data.materials, bpy.data.node_groups, bpy.data.shape_keys,
             bpy.data.worlds, bpy.data.scenes, bpy.data.cameras, bpy.data.lights, bpy.data.meshes,
             bpy.data.curves]
    for c in colls:
        for idb in c:
            ad = getattr(idb, 'animation_data', None)
            if ad and ad.action:
                m.setdefault(ad.action.name, []).append(type(idb).__name__ + ':' + idb.name)
            nt = getattr(idb, 'node_tree', None)
            if nt is not None and nt.animation_data and nt.animation_data.action:
                m.setdefault(nt.animation_data.action.name, []).append('NodeTree-of:' + type(idb).__name__ + ':' + idb.name)
    return m

if mode == 'curves':
    frames = np.arange(f0, f1 + 1)
    keys, arrs = [], []
    for act in bpy.data.actions:
        for fc in act.fcurves:
            keys.append([act.name, fc.data_path, fc.array_index])
            arrs.append([fc.evaluate(float(f)) for f in frames])
    np.savez_compressed(out + '.npz', v=np.array(arrs, dtype=np.float64), frames=frames)
    json.dump({'keys': keys, 'owners': owners(), 'range': [f0, f1]}, open(out + '.json', 'w'))
    print('CURVES', len(keys), f0, f1)

elif mode == 'texts':
    W, H = sc.render.resolution_x, sc.render.resolution_y
    texts = [o for o in sc.objects if o.type == 'FONT' or o.name.startswith(('roman /', 'script /'))]
    res = {o.name: [] for o in texts}
    dg = bpy.context.evaluated_depsgraph_get()
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        cam = sc.camera
        for o in texts:
            oe = o.evaluated_get(dg)
            vis = o.visible_get() and not o.hide_render and oe.color[3] > 0.05 and max(oe.matrix_world.to_scale()) > 1e-6
            mw = oe.matrix_world
            pts = [world_to_camera_view(sc, cam, mw @ Vector(c)) for c in oe.bound_box]
            if not vis or (cam.data.type == 'PERSP' and any(p.z <= 0 for p in pts)):
                continue
            xs = [p.x * W for p in pts]; ys = [(1 - p.y) * H for p in pts]
            area = (max(xs) - min(xs)) * (max(ys) - min(ys))
            if area < 4:
                continue
            res[o.name].append([f, round(float(oe.color[3]),3), round(min(xs), 1), round(min(ys), 1), round(max(xs), 1), round(max(ys), 1), round(area, 1)])
    json.dump({'W': W, 'H': H, 'range': [f0, f1], 'texts': res}, open(out, 'w'))
    print('TEXTS', len(texts))

elif mode == 'leaders':
    W, H = sc.render.resolution_x, sc.render.resolution_y
    names = [o.name for o in sc.objects if 'leader' in o.name.lower() or o.name == 'Long label']
    rng = list(range(48, 95)) + list(range(1905, 1930))
    dg = bpy.context.evaluated_depsgraph_get()
    res = {n: [] for n in names}
    for f in rng:
        sc.frame_set(f)
        cam = sc.camera
        for n in names:
            o = sc.objects[n].evaluated_get(dg)
            mw = o.matrix_world
            bb = [mw @ Vector(c) for c in o.bound_box]
            pts = [world_to_camera_view(sc, cam, p) for p in bb]
            xs = [p.x * W for p in pts]; ys = [(1 - p.y) * H for p in pts]
            diag = ((max(xs) - min(xs)) ** 2 + (max(ys) - min(ys)) ** 2) ** 0.5
            alpha = None
            for ms in o.material_slots:
                mat = ms.material
                if mat and mat.node_tree:
                    for nd in mat.node_tree.nodes:
                        for inp in nd.inputs:
                            if inp.name.lower() in ('alpha',) and hasattr(inp, 'default_value'):
                                try: alpha = float(inp.default_value)
                                except Exception: pass
            res[n].append({'f': f, 'scale': [round(v, 5) for v in o.scale], 'screen_diag_px': round(diag, 1),
                           'alpha': alpha, 'visible': o.visible_get()})
    json.dump(res, open(out, 'w'), indent=0)
    print('LEADERS', names)
