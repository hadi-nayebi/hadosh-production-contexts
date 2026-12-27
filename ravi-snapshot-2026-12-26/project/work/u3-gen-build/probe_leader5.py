import bpy
sc=bpy.context.scene
for f in (1,100,203,400):
    sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get()
    for n in ['B022 | Pin galleon.002','Tag | GALLEON','Caption | galleon']:
        o=bpy.data.objects[n]; e=o.evaluated_get(dg)
        print('PROBE f',f,n,'eval scale',tuple(round(x,6) for x in e.scale),'mw col norms',
              tuple(round(e.matrix_world.col[i].xyz.length,6) for i in range(3)))
