"""Dump HISTORY/SIZE/SPEED/lift keys (no arg) or ALL fcurves to JSON (arg=path). Read-only."""
import bpy, sys, json

def act(kind, name):
    idb = bpy.data.objects[name] if kind == 'o' else bpy.data.materials[name].node_tree
    return idb.animation_data.action

if '--' in sys.argv:
    out = sys.argv[sys.argv.index('--') + 1]
    data = {}
    owners = [('object', o.name, o) for o in bpy.data.objects]
    owners += [('material_nodes', m.name, m.node_tree) for m in bpy.data.materials if m.node_tree]
    owners += [('material', m.name, m) for m in bpy.data.materials]
    for kind, name, idb in owners:
        ad = getattr(idb, 'animation_data', None)
        if not ad or not ad.action:
            continue
        for fc in ad.action.fcurves:
            key = f"{kind}|{name}|{fc.data_path}[{fc.array_index}]"
            assert key not in data, key
            data[key] = [[round(k.co.x, 4), round(k.co.y, 6),
                          round(k.handle_left.x, 4), round(k.handle_left.y, 6),
                          round(k.handle_right.x, 4), round(k.handle_right.y, 6)]
                         for k in fc.keyframe_points]
    json.dump(data, open(out, 'w'), sort_keys=True)
    print('DUMPED', len(data), 'curves to', out)
else:
    for kind, name in [('o', 'B045 | HISTORY'), ('o', 'B045 | history'),
                       ('m', 'Speed grid | history'), ('o', 'B045 | SIZE'),
                       ('o', 'B045 | size'), ('m', 'Speed grid | size'),
                       ('o', 'B045 | SPEED'), ('o', 'B045 | speed'),
                       ('m', 'Speed grid | speed'), ('o', 'B044 | Home')]:
        for fc in act(kind, name).fcurves:
            ks = [(round(k.co.x, 3), round(k.co.y, 5)) for k in fc.keyframe_points]
            print(name, fc.data_path, fc.array_index, ks)
