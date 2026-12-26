"""GG7 Unit 4 v4c: steady grid contrast + clean exit. Run on v4 blend, saves v4c copy.
Usage: blender -b Picture-04-Ravi-v4.blend -t 2 -P apply_u4c.py -- OUT.blend G.json
G.json: {frame: gain} compensation multipliers for grid material colour f170-202.
Changes (only these):
 1. Speed grid | Grid* materials: remove f497/540 dim keys (full colour held; exit is alpha);
    insert compensation keys colour(f)=old_colour(f)*g(f).
 2. Principal axes / History axis materials: dim keys 492->504, 542->545 (full through
    "without touching size or history", ends f504; resting colour after 545 unchanged).
 3. 36 grid lines: width-scale keys 543/1788/1801 set to 1.0 (no 0.48 ghost width).
 4. 38 grid objects: 'dissolves' prop + color alpha keys 504:1 -> 545:0 (one smooth fade to zero).
"""
import bpy, sys, json, re
out, gpath = sys.argv[sys.argv.index('--')+1:][:2]
G = {int(k): float(v) for k, v in json.load(open(gpath)).items()}
s = bpy.context.scene
grid = [o for o in s.objects if re.search(r'B037 \| Parallel to |Principal measure', o.name)]
assert len(grid) == 38, len(grid)

def curves(ad, path):
    return [c for c in ad.action.fcurves if c.data_path == path] if ad and ad.action else []

def set_keys(c, keys):
    while len(c.keyframe_points): c.keyframe_points.remove(c.keyframe_points[0])
    for f, v in keys:
        kp = c.keyframe_points.insert(f, v); kp.interpolation = 'BEZIER'; kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
    c.update()

# 1. grid materials compensation + hold
mats = []
for o in grid:
    for slot in o.material_slots:
        m = slot.material
        if m and m.name.startswith('Speed grid | Grid') and m not in mats: mats.append(m)
assert len(mats) == 18, len(mats)
for m in mats:
    ad = m.node_tree.animation_data
    for idx in range(3):
        path = f'nodes["Glow"].inputs[0].default_value'
        cs = [c for c in curves(ad, path) if c.array_index == idx]
        assert len(cs) == 1, (m.name, idx)
        c = cs[0]
        old = [(p.co[0], p.co[1]) for p in c.keyframe_points]
        keys = [(f, v) for f, v in old if f < 497]           # drop 497/540 dim
        for f in sorted(G):
            keys.append((float(f), c.evaluate(f) * G[f]))    # compensation, from old curve
        keys.append((504.0, c.evaluate(497)))                # full colour through phrase end
        keys.append((545.0, c.evaluate(497)))
        set_keys(c, sorted(keys))
# 2. principal/history axis materials: retime dim 492->504, 542->545
for name in ('Speed grid | Principal axes', 'Speed grid | History axis'):
    m = bpy.data.materials[name]; ad = m.node_tree.animation_data
    for c in curves(ad, 'nodes["Glow"].inputs[0].default_value'):
        if c.array_index > 2: continue
        keys = []
        for p in c.keyframe_points:
            f, v = p.co[0], p.co[1]
            if f == 492: f = 504
            elif f == 542: f = 545
            keys.append((f, v))
        set_keys(c, keys)
# 3+4. objects
for o in grid:
    if 'Parallel' in o.name:
        axis = 2 if 'to size' in o.name else 0
        for c in curves(o.animation_data, 'scale'):
            if c.array_index != axis: continue
            for p in c.keyframe_points:
                if p.co[0] in (543.0, 1788.0, 1801.0): p.co[1] = 1.0
            c.update()
    o['dissolves'] = [504, 545, 0]
    o.color = (1, 1, 1, 1); o.keyframe_insert('color', index=3, frame=504)
    o.color = (1, 1, 1, 0); o.keyframe_insert('color', index=3, frame=545)
    o.color = (1, 1, 1, 1)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, copy=False)
print('U4C OK', out, 'mats', len(mats), 'grid', len(grid), 'G', G)
