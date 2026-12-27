import bpy
sc=bpy.context.scene
for f in (1,203,400):
    sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get()
    for n in ['Tether.A | Leader | galleon','B022 | Pin galleon.002']:
        o=bpy.data.objects[n]; e=o.evaluated_get(dg)
        print('PROBE f',f,n,'loc',tuple(round(x,4) for x in o.location),'mw_t',tuple(round(e.matrix_world[i][3],4) for i in range(3)),
              'parent mw_t',tuple(round(e.parent.matrix_world[i][3],4) for i in range(3)) if e.parent else None,
              'anim',bool(o.animation_data and o.animation_data.action),
              'constraints',[c.type for c in o.constraints],'drivers',len(o.animation_data.drivers) if o.animation_data else 0)
