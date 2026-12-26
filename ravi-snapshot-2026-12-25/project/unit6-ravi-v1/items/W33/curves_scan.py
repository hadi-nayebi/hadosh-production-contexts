# W33 analysis only: per-frame fcurve changes F1556..F1640 (read-only, never saves)
import bpy, json
out = {}
objs = {}
for ob in bpy.data.objects:
    ad = ob.animation_data
    if not ad or not ad.action: continue
    for fc in ad.action.fcurves:
        key = f"{ob.name}|{fc.data_path}[{fc.array_index}]"
        vals = [fc.evaluate(f) for f in range(1556, 1642)]
        objs[key] = vals
# materials / other datablocks with actions
for coll in (bpy.data.materials, bpy.data.cameras, bpy.data.lights, bpy.data.node_groups, bpy.data.worlds):
    for d in coll:
        ad = getattr(d, 'animation_data', None)
        if ad and ad.action:
            for fc in ad.action.fcurves:
                objs[f"{d.name}|{fc.data_path}[{fc.array_index}]"] = [fc.evaluate(f) for f in range(1556, 1642)]
res = {}
for f in range(1557, 1642):
    i = f - 1556
    ch = []
    for k, v in objs.items():
        d = abs(v[i] - v[i-1])
        if d > 0: ch.append((d, k))
    ch.sort(reverse=True)
    res[f] = {"n": len(ch), "max": ch[0][0] if ch else 0, "top": [f"{k} {d:.3g}" for d, k in ch[:4]]}
for f in res: print("STEP", f-1, "->", f, res[f]["n"], f"{res[f]['max']:.3g}", res[f]["top"])
print("NCURVES", len(objs))
