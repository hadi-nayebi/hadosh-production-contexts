# Find every curve whose value at f1962 breaks from its neighbours (spike), plus the keys around it.
import bpy, json
out = []
for act in bpy.data.actions:
    for fc in act.fcurves:
        v = [fc.evaluate(f) for f in range(1958, 1967)]   # 1958..1966
        a, b, c = v[3], v[4], v[5]                          # 1961, 1962, 1963
        scale = max(abs(a), abs(c), 1e-6)
        spike = abs(b - (a + c) / 2)
        smooth = max(abs(v[i + 1] - v[i]) for i in (0, 1, 5, 6, 7))
        if spike > 1e-4 and spike > 3 * max(smooth, 1e-6):
            ks = [(round(k.co.x, 3), round(k.co.y, 6), k.interpolation) for k in fc.keyframe_points if 1955 <= k.co.x <= 1970]
            out.append(dict(action=act.name, path=fc.data_path, idx=fc.array_index, vals=[round(x, 6) for x in v], keys=ks))
users = {}
for o in bpy.data.objects:
    ad = o.animation_data
    if ad and ad.action: users.setdefault(ad.action.name, []).append(o.name)
for r in out: r['objects'] = users.get(r['action'], [])
paths = {}
for r in out: paths[r['path']] = paths.get(r['path'], 0) + 1
json.dump(dict(n=len(out), paths=paths, rows=out), open('/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v2/flicker/f1962/probe-after.json', 'w'), indent=1)
print('SPIKES', len(out), paths)
