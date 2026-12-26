import bpy
s = bpy.context.scene
for n, f in [('Follow houseboat', 1100), ('Use 0', 1310), ('ID houseboat', 300), ('Voyage', 1310)]:
    o = bpy.data.objects[n]; ad = o.animation_data
    print('PEEK2', n, 'action', ad.action.name if ad and ad.action else None,
          'nla', [(st.name, st.action.name if st.action else None, st.blend_type, st.influence) for tr in (ad.nla_tracks if ad else []) for st in tr.strips],
          'drivers', len(ad.drivers) if ad else 0, 'size', o.data.size, 'users', o.data.users)
    s.frame_set(f); bpy.context.view_layer.update()
    fc = {x.array_index: x for x in ad.action.fcurves if x.data_path == 'scale'}
    print('PEEK2', n, f, 'fc', [round(fc[i].evaluate(f), 6) for i in range(3)], 'objscale', [round(v, 6) for v in o.scale],
          'mwscale', [round(v, 6) for v in o.matrix_world.to_scale()])
