import bpy
sc=bpy.context.scene
for f in (500,800):
    sc.frame_set(f); bpy.context.view_layer.update()
    for n in ['Axis word speed','Axis word size','Axis word history','Tag | speedboat \u2022 lettering','Tag | speedboat \u2022 porcelain']:
        o=bpy.data.objects[n]; m=o.matrix_world
        print(f,n,'loc',[round(v,5) for v in m.translation],'cols',[[round(m[i][j],3) for i in range(3)] for j in range(3)],'scale',[round(v,6) for v in o.scale],'rotmode',o.rotation_mode)
