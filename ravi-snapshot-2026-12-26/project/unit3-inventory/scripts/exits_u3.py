"""List every visible-object exit (effective world scale falls to ~0 and stays off >=15 f) and entry in a scene. Read-only.
blender -b SCENE -t 1 -P exits_u3.py -- OUT.json"""
import bpy, sys, json
out = sys.argv[sys.argv.index('--') + 1]
s = bpy.context.scene
F0, F1 = s.frame_start, s.frame_end
anim = set()
for o in s.objects:
    p = o
    while p:
        if p.animation_data and p.animation_data.action: anim.add(o); break
        p = p.parent
# only top-most animated scale owners matter: track objects whose own scale is keyed
keyed = [o for o in s.objects if o.animation_data and o.animation_data.action and any(fc.data_path == 'scale' for fc in o.animation_data.action.fcurves)]
vals = {o.name: [] for o in keyed}
for f in range(F0, F1 + 1):
    s.frame_set(f)
    for o in keyed:
        vals[o.name].append(o.matrix_world.to_scale().x)
res = []
for n, v in vals.items():
    m = max(abs(x) for x in v)
    if m < 1e-6: continue
    on = [abs(x) > 0.02 * m for x in v]
    for i in range(1, len(v)):
        if on[i - 1] and not on[i]:
            j = i - 1
            while j > 0 and abs(v[j - 1]) > abs(v[j]) + 1e-7: j -= 1
            res.append(dict(obj=n, kind='exit', start=F0 + j, end=F0 + i, frames=i - j, peak=round(m, 4)))
        if not on[i - 1] and on[i]:
            k = i
            while k + 1 < len(v) and abs(v[k + 1]) > abs(v[k]) + 1e-7: k += 1
            res.append(dict(obj=n, kind='entry', start=F0 + i - 1, end=F0 + k, frames=k - i + 1,
                            overshoot=round(max(abs(x) for x in v[i:min(len(v), k + 12)]) / max(abs(v[k]), 1e-9), 3)))
json.dump(res, open(out, 'w'), indent=1)
print('EXITS', sum(r['kind'] == 'exit' for r in res), 'ENTRIES', sum(r['kind'] == 'entry' for r in res))
