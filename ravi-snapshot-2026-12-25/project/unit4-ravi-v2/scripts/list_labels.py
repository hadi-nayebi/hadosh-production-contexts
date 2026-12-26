# List label/arrow objects with parent, keyed paths, world matrix, mesh dims at frame F.
# blender -b SCENE -P list_labels.py -- OUT.json F
import bpy, sys, json
A = sys.argv[sys.argv.index('--') + 1:]; out = A[0]; F = int(A[1])
sc = bpy.context.scene; sc.frame_set(F); bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
KEYS = ('Word |', 'Glaze |', 'Rim |', 'Ink |', 'Tag |', 'eadout', 'SMALLER', 'smaller', 'Head', 'head',
        'Cone', 'cone', 'enamel', 'Arrow', 'arrow', 'Shaft', '[', 'Coordinates', 'B035', 'Readout', 'Pill', 'pill')
res = {}
for o in bpy.data.objects:
    if not any(k in o.name for k in KEYS): continue
    ad = o.animation_data
    oe = o.evaluated_get(dg)
    d = dict(type=o.type, parent=o.parent.name if o.parent else None, data=o.data.name if o.data else None,
             keyed=sorted({c.data_path for c in ad.action.fcurves}) if ad and ad.action else [],
             mw=[list(r) for r in oe.matrix_world], loc=list(o.location), scale=list(o.scale),
             rot=list(o.rotation_euler), dscale=list(o.delta_scale), dloc=list(o.delta_location),
             hide=bool(oe.hide_render), body=getattr(o.data, 'body', None))
    if o.type == 'MESH' and len(o.data.vertices) < 5000:
        xs = [v.co.x for v in o.data.vertices]; ys = [v.co.y for v in o.data.vertices]
        if xs: d['mesh_wh'] = [max(xs) - min(xs), max(ys) - min(ys)]
    res[o.name] = d
cam = sc.camera
res['__camera__'] = dict(name=cam.name, mw=[list(r) for r in cam.evaluated_get(dg).matrix_world],
                         lens=cam.data.lens, keyed=sorted({c.data_path for c in cam.animation_data.action.fcurves})
                         if cam.animation_data and cam.animation_data.action else [])
mats = {}
for m in bpy.data.materials:
    if m.name.startswith('Map |') and m.node_tree:
        d = {}
        for nn in ('Body', 'Bounce', 'Glow'):
            n = m.node_tree.nodes.get(nn)
            if n and 'Color' in n.inputs: d[nn] = list(n.inputs['Color'].default_value)
        mats[m.name] = d
res['__materials__'] = mats
json.dump(res, open(out, 'w'), indent=1)
print('N', len(res))
