"""R2 dump all fcurves + capture checks. blender -b X.blend -t 1 -P dump.py -- OUT.json"""
import bpy, sys, json, hashlib
out = sys.argv[sys.argv.index('--')+1]
def owners():
    for o in bpy.data.objects: yield 'object', o.name, o
    for m in bpy.data.materials:
        yield 'material', m.name, m
        if m.node_tree: yield 'material_nodes', m.name, m.node_tree
    for w in bpy.data.worlds:
        yield 'world', w.name, w
        if w.node_tree: yield 'world_nodes', w.name, w.node_tree
    for s in bpy.data.scenes:
        yield 'scene', s.name, s
        if s.node_tree: yield 'compositor', s.name, s.node_tree
    for c in bpy.data.cameras: yield 'camera_data', c.name, c
    for l in bpy.data.lights: yield 'light_data', l.name, l
    for k in bpy.data.shape_keys: yield 'shape_keys', k.name, k
    for g in bpy.data.node_groups: yield 'node_group', g.name, g
curves = {}
for kind, name, idb in owners():
    ad = getattr(idb, 'animation_data', None)
    if not ad or not ad.action: continue
    for fc in ad.action.fcurves:
        key = f"{kind}|{name}|{fc.data_path}|{fc.array_index}"
        curves[key] = [[k.co[0], k.co[1], k.handle_left[0], k.handle_left[1],
                        k.handle_right[0], k.handle_right[1], k.interpolation]
                       for k in fc.keyframe_points]
mat = bpy.data.materials['B040 | Photograph']
img = mat.node_tree.nodes['Exposure'].image
data = img.packed_file.data if img.packed_file else b''
photo = {'B040','Flash','Shutter blade','Shutter blade.001','B040 | Photograph'}
diff, kb = [], []
for kind, name, idb in owners():
    if kind == 'object' and name in photo: continue
    ad = getattr(idb, 'animation_data', None)
    if not ad or not ad.action: continue
    for fc in ad.action.fcurves:
        if abs(fc.evaluate(700) - fc.evaluate(714)) > 1e-6:
            diff.append([kind, name, fc.data_path, fc.array_index,
                         fc.evaluate(700), fc.evaluate(714)])
        for k in fc.keyframe_points:
            if 700 < k.co[0] <= 714:
                kb.append([kind, name, fc.data_path, k.co[0]])
samples = {}
for n in sorted(photo):
    for fc in bpy.data.objects[n].animation_data.action.fcurves:
        samples[f"{n}|{fc.data_path}|{fc.array_index}"] = [fc.evaluate(f) for f in range(680, 811)]
res = dict(curves=curves, samples=samples, sample_range=[680, 810],
           capture_frame=mat['capture_frame'], capture_sha256=mat['capture_sha256'],
           packed_sha256=hashlib.sha256(data).hexdigest(), packed_len=len(data),
           image_size=list(img.size), image_name=img.name,
           diff700_714=diff, keys_between_700_714=kb)
json.dump(res, open(out, 'w'))
print('R2_DUMP', out, len(curves), 'curves; diff700-714', len(diff),
      'keys_between', len(kb), 'capture', res['capture_frame'])
