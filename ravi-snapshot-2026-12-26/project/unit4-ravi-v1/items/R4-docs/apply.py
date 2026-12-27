"""R4 C1 shrink: 13f key-to-key (F3->16) -> kit 14 (F3->17).
kit/exits.exit_shrink: full at start, zero at start+frames (frames=14), so
key-to-key diff must be 14, as C1 grow (start->start+14) and C3 exits are.
Moves only the F16 scale end key to F17 on the 10 tray Word tags +
'Leader | carrack'. Parking key F21 (scale 1e-5 + location jump) untouched,
still invisible. Idempotent. blender -b Picture-04-R4.blend -t 1 -P apply.py
"""
import bpy, json

TRAY = ['canoe','coracle','runabout','kayak','carrack','longship',
        'galleon','hovercraft','yacht','trireme']
TARGETS = ['Word | ' + n for n in TRAY] + ['Leader | carrack']
HIDDEN = 1e-5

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

def snapshot():
    snap = {}
    for kind, name, idb in owners():
        ad = getattr(idb, 'animation_data', None)
        if not ad or not ad.action: continue
        for fc in ad.action.fcurves:
            snap[(kind, name, fc.data_path, fc.array_index)] = tuple(
                (round(k.co.x, 4), round(k.co.y, 8),
                 round(k.handle_left.x, 4), round(k.handle_left.y, 8),
                 round(k.handle_right.x, 4), round(k.handle_right.y, 8),
                 k.interpolation) for k in fc.keyframe_points)
    return snap

before = snapshot()
print('curves total', len(before))

# inspect early keys on targets (hide keys could truncate the shrink)
for name in TARGETS:
    o = bpy.data.objects[name]
    for fc in o.animation_data.action.fcurves:
        early = [(round(k.co.x,2), round(k.co.y,6)) for k in fc.keyframe_points if k.co.x <= 30]
        if early: print('EARLY', name, fc.data_path, fc.array_index, early)

changed = []
for name in TARGETS:
    o = bpy.data.objects[name]
    for fc in o.animation_data.action.fcurves:
        if fc.data_path != 'scale': continue
        keys = {round(k.co.x, 3): k for k in fc.keyframe_points}
        assert 3.0 in keys and abs(keys[3.0].co.y - 1.0) < 1e-6, (name, fc.array_index)
        if 17.0 in keys and 16.0 not in keys:
            assert abs(keys[17.0].co.y - HIDDEN) < 1e-9
            continue  # already applied
        assert 16.0 in keys and 17.0 not in keys, (name, fc.array_index, sorted(keys)[:6])
        k = keys[16.0]
        assert abs(k.co.y - HIDDEN) < 1e-9, (name, k.co.y)
        if name.startswith('Word'):
            assert 21.0 in keys and abs(keys[21.0].co.y - HIDDEN) < 1e-9, (name, 'parking')
        k.co.x = 17.0
        k.handle_left.x += 1.0
        k.handle_right.x += 1.0
        fc.update()
        changed.append((name, fc.array_index))

after = snapshot()
diff = [key for key in before if before[key] != after.get(key)]
assert set(after) == set(before), 'curve set changed'
allowed = {('object', n, 'scale', ax) for n in TARGETS for ax in range(3)}
assert set(diff) <= allowed, ('diff outside targets', [d for d in diff if d not in allowed])
print('changed scale curves', len(changed), 'diff curves', len(diff))

# proof: sampled shrink monotonic, lands hidden at 17, still hidden at 21,
# location still F3..F20 (parking jump at 21 while scale hidden)
for name in TARGETS:
    o = bpy.data.objects[name]
    sc = [fc for fc in o.animation_data.action.fcurves if fc.data_path == 'scale'][0]
    vals = [sc.evaluate(f) for f in range(3, 22)]
    assert all(vals[i] >= vals[i+1] - 1e-9 for i in range(len(vals)-1)), (name, vals)
    assert abs(vals[0] - 1.0) < 1e-6 and abs(sc.evaluate(17) - HIDDEN) < 1e-9
    assert abs(sc.evaluate(21) - HIDDEN) < 1e-9 and max(vals) <= 1.0 + 1e-9
    for fc in o.animation_data.action.fcurves:
        if fc.data_path == 'location':
            lv = [fc.evaluate(f) for f in range(3, 21)]
            assert max(lv) - min(lv) < 1e-9, (name, fc.array_index, 'location drift')
    if name == TARGETS[0]:
        print('sample', name, [round(v, 5) for v in vals])

if changed:
    bpy.ops.wm.save_mainfile()
    print('saved', bpy.data.filepath)
else:
    print('idempotent: 0 changed, not saved')
json.dump(dict(changed_curves=len(changed), diff_curves=len(diff),
               targets=TARGETS), open('/tmp/r4-apply.json', 'w'), indent=1)
