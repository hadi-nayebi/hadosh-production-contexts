# evaluate every fcurve of every action, frames 1..N, in two blends; list differences
import bpy, sys, json
a = sys.argv[sys.argv.index('--') + 1:]; out = a[0]; N = int(a[1])
res = {}
for act in bpy.data.actions:
    for fc in act.fcurves:
        res['%s|%s|%d' % (act.name, fc.data_path, fc.array_index)] = [round(fc.evaluate(f), 6) for f in range(1, N + 1)]
json.dump(res, open(out, 'w'))
