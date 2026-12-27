import bpy
for F in (1235,1247):
    bpy.context.scene.frame_set(F)
    print('FRAME',F)
    for o in sorted(bpy.data.objects,key=lambda o:o.name):
        if o.type in ('MESH','FONT','CURVE') and o.color[3]>0.01 and min(o.matrix_world.to_scale())>1e-4 and not o.hide_render:
            print(' V',o.name,'|',tuple(round(x,3) for x in o.color))
