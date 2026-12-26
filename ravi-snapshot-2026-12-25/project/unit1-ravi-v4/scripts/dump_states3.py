"""Dump a per-frame 'visual state' key for every frame of the scene.
Same idea as the project's render.py (which renders each distinct keyed state once), plus one rule:
the four flying labels are invisible (scale <= 0.001) before launch, so their position is ignored then."""
import bpy, os, json, hashlib
sc = bpy.context.scene
OUT = os.environ['OUT']
FLY = ['B001 | Words', 'B001 | Numbers', 'B002 | English', 'B003 | First numbers']
fly_actions = {bpy.data.objects[n].animation_data.action.name: n for n in FLY}
curves = []
for act in sorted(bpy.data.actions, key=lambda a: a.name):
    for c in sorted(act.fcurves, key=lambda c: (c.data_path, c.array_index)):
        curves.append((act.name, c))
scale_c = {n: [c for c in bpy.data.objects[n].animation_data.action.fcurves if c.data_path == 'scale'][0] for n in FLY}
res = {}
for f in range(sc.frame_start, sc.frame_end + 1):
    hidden = {n for n in FLY if scale_c[n].evaluate(f) <= 1e-3}
    vals = []
    for an, c in curves:
        if an in fly_actions and fly_actions[an] in hidden and c.data_path == 'location':
            vals.append('hidden'); continue
        vals.append(round(c.evaluate(f), 3))
    res[f] = hashlib.sha1(json.dumps(vals).encode()).hexdigest()
json.dump(dict(curves=len(curves), states=res), open(OUT, 'w'))
print('DUMPED', len(res), 'frames', len(set(res.values())), 'unique', len(curves), 'curves')
