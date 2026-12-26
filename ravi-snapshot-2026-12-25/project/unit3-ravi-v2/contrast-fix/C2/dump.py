"""Dump every action's F-curve keys + every material's node input defaults + object slot materials, to JSON."""
import bpy, json, sys
out = sys.argv[sys.argv.index('--')+1]; D = {"actions": {}, "materials": {}, "slots": {}}
for a in bpy.data.actions:
    D["actions"][a.name] = {f"{fc.data_path}[{fc.array_index}]": [[round(k.co[0],4), round(k.co[1],6), k.interpolation, round(k.handle_left[1],6), round(k.handle_right[1],6)] for k in fc.keyframe_points] for fc in a.fcurves}
for m in bpy.data.materials:
    d = {}
    if m.node_tree:
        for n in m.node_tree.nodes:
            for i, s in enumerate(n.inputs):
                if hasattr(s, 'default_value'):
                    v = s.default_value
                    try: v = [round(x, 6) for x in v]
                    except TypeError: v = round(v, 6) if isinstance(v, float) else v
                    d[f"{n.name}.{i}"] = v
    D["materials"][m.name] = d
for o in bpy.data.objects: D["slots"][o.name] = [s.material.name if s.material else None for s in o.material_slots]
json.dump(D, open(out, 'w')); print("DUMPED", len(D["actions"]), len(D["materials"]))
