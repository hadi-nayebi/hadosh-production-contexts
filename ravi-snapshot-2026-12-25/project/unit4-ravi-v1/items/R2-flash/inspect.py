"""R2 inspect (read-only): photo keys, what follows exit, non-photo keys/values
around capture. blender -b X.blend -t 1 --python-exit-code 1 -P inspect.py"""
import bpy, json
photo = {'B040','Flash','Shutter blade','Shutter blade.001','B040 | Photograph'}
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

res = {}
for n in sorted(photo):
    res[n] = {}
    for fc in bpy.data.objects[n].animation_data.action.fcurves:
        res[n][f"{fc.data_path}|{fc.array_index}"] = [[k.co[0], round(k.co[1],6)] for k in fc.keyframe_points]
print('PHOTO_KEYS', json.dumps(res))
mat = bpy.data.materials['B040 | Photograph']
print('CAPTURE', mat['capture_frame'], mat.get('capture_sha256'))

# all non-photo keys in windows of interest
for lo, hi in [(680,760),(760,900)]:
    hits = {}
    for kind, name, idb in owners():
        if kind=='object' and name in photo: continue
        ad = getattr(idb,'animation_data',None)
        if not ad or not ad.action: continue
        for fc in ad.action.fcurves:
            for k in fc.keyframe_points:
                if lo <= k.co[0] <= hi:
                    hits.setdefault(f"{kind}|{name}", set()).add(k.co[0])
    print(f'NONPHOTO_KEYS {lo}-{hi}', json.dumps({k: sorted(v) for k,v in sorted(hits.items())}))

# earliest non-photo key >= 781 and >=796, and latest <= 795
after = []
for kind, name, idb in owners():
    if kind=='object' and name in photo: continue
    ad = getattr(idb,'animation_data',None)
    if not ad or not ad.action: continue
    for fc in ad.action.fcurves:
        for k in fc.keyframe_points:
            if k.co[0] >= 760: after.append((k.co[0], kind, name, fc.data_path))
after.sort()
print('NONPHOTO_KEYS_FROM_760_FIRST40', json.dumps(after[:40]))

# non-photo channel values 700 vs 714, keys in (700,714]
diff, kb = [], []
for kind, name, idb in owners():
    if kind=='object' and name in photo: continue
    ad = getattr(idb,'animation_data',None)
    if not ad or not ad.action: continue
    for fc in ad.action.fcurves:
        if abs(fc.evaluate(700)-fc.evaluate(714)) > 1e-6:
            diff.append([kind,name,fc.data_path,fc.array_index,fc.evaluate(700),fc.evaluate(714)])
        for k in fc.keyframe_points:
            if 700 < k.co[0] <= 714: kb.append([kind,name,fc.data_path,k.co[0]])
print('DIFF_700_714', len(diff), json.dumps(diff[:20]))
print('KEYS_700_714', len(kb), json.dumps(kb[:20]))
# also 707 vs 714 (current capture vs new)
diff2 = 0
for kind, name, idb in owners():
    if kind=='object' and name in photo: continue
    ad = getattr(idb,'animation_data',None)
    if not ad or not ad.action: continue
    for fc in ad.action.fcurves:
        if abs(fc.evaluate(707)-fc.evaluate(714)) > 1e-6: diff2 += 1
print('DIFF_707_714_COUNT', diff2)
print('SCENE_FRAMES', bpy.context.scene.frame_start, bpy.context.scene.frame_end)
