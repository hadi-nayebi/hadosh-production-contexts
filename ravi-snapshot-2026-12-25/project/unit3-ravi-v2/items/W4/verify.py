"""W4 code-only verify. Run on v1 (mode=before) and on W4 blend (mode=after): dumps every fcurve, slots,
and per-frame evaluated Bounce/Body colours of the arrowhead materials (2880..2970). Compare with compare.py."""
import bpy, json, sys
out = sys.argv[sys.argv.index('--')+1]
d = {}
for a in bpy.data.actions:
    for fc in a.fcurves:
        d[a.name+'|'+fc.data_path+'|'+str(fc.array_index)] = [(round(k.co[0],4), round(k.co[1],6), k.interpolation,
            round(k.handle_left[1],6), round(k.handle_right[1],6)) for k in fc.keyframe_points]
users = {}
for a in bpy.data.actions: users[a.name] = a.users
slots = {o.name: [sl.material.name if sl.material else None for sl in o.material_slots] for o in bpy.data.objects}
ev = {}
s = bpy.context.scene
names = {o: bpy.data.objects[o].material_slots[0].material.name for o in ['Arrowhead.005','Arrowhead.011','Shaft | canoe','Shaft | hovercraft','Porcelain pin.074','Porcelain pin.086']}
for f in range(2880, 2971):
    s.frame_set(f)
    for o, mn in names.items():
        nt = bpy.data.materials[mn].node_tree
        ev.setdefault(o, {})[f] = {'bounce': list(nt.nodes['Bounce'].inputs[0].default_value), 'strength': nt.nodes['Bounce'].inputs[1].default_value,
                                   'body': list(nt.nodes['Body'].inputs[0].default_value)}
json.dump({'fc': d, 'slots': slots, 'ev': ev, 'mats': names, 'n_mats': len(bpy.data.materials), 'n_actions': len(bpy.data.actions)}, open(out, 'w'))
