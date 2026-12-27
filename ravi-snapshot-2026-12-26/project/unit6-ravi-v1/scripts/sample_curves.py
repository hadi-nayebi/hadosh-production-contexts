"""Sample every fcurve of every object/material/action at every frame 1..2340 -> npz-ish json. usage: blender -b X.blend -P sample_curves.py -- out.json"""
import bpy, sys, json
out = sys.argv[sys.argv.index('--') + 1]
R = {}
for a in bpy.data.actions:
    users = [o.name for o in bpy.data.objects if o.animation_data and o.animation_data.action == a]
    for m in bpy.data.materials:
        if m.animation_data and m.animation_data.action == a: users.append('MAT:' + m.name)
        if m.node_tree and m.node_tree.animation_data and m.node_tree.animation_data.action == a: users.append('NT:' + m.name)
    key = '|'.join(sorted(users)) or ('ACT:' + a.name)
    for fc in a.fcurves:
        R[key + '::' + fc.data_path + '[' + str(fc.array_index) + ']'] = [round(fc.evaluate(f), 5) for f in range(1, 2341)]
json.dump(R, open(out, 'w'))
print('curves', len(R))
