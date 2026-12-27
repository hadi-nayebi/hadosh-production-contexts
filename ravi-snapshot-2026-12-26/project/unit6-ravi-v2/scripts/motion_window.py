# analyse motion around a window: per object, per channel group, max per-frame change
import bpy, sys, json
a = sys.argv[sys.argv.index('--') + 1:]
out, f0, f1 = a[0], int(a[1]), int(a[2])
res = {}
for o in bpy.data.objects:
    ad = o.animation_data
    if not ad or not ad.action: continue
    groups = {}
    for fc in ad.action.fcurves:
        vals = [fc.evaluate(f) for f in range(f0, f1 + 1)]
        d = [abs(vals[i + 1] - vals[i]) for i in range(len(vals) - 1)]
        g = groups.setdefault(fc.data_path, [0.0] * len(d))
        for i, x in enumerate(d): g[i] = max(g[i], x)
    for p, d in groups.items():
        if max(d) > 1e-7:
            res.setdefault(o.name, {})[p] = [round(x, 7) for x in d]
json.dump({'f0': f0, 'f1': f1, 'res': res}, open(out, 'w'))
print('OK', len(res))
