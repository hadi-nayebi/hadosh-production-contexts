import bpy, mathutils, json, math
ob = bpy.data.objects.new('t', None); bpy.context.scene.collection.objects.link(ob)
res = {}
for mode in ('XYZ','ZYX','YXZ'):
    ob.rotation_mode = mode
    ob.location = (0.3,-0.2,0.1); ob.delta_location=(0.05,0.02,-0.01)
    ob.rotation_euler = (0.4,-0.7,1.1); ob.delta_rotation_euler=(0.2,0.5,-0.3)
    ob.scale=(1.2,0.8,1.5); ob.delta_scale=(1.1,0.9,1.3)
    bpy.context.view_layer.update()
    B = ob.matrix_basis
    R = mathutils.Euler(ob.rotation_euler, mode).to_matrix(); dR = mathutils.Euler(ob.delta_rotation_euler, mode).to_matrix()
    S = mathutils.Matrix.Diagonal([a*b for a,b in zip(ob.scale, ob.delta_scale)])
    T = mathutils.Vector([a+b for a,b in zip(ob.location, ob.delta_location)])
    def m4(r): 
        M=(r@S).to_4x4(); M.translation=T; return M
    err = lambda M: max(abs(B[i][j]-M[i][j]) for i in range(4) for j in range(4))
    res[mode] = dict(dR_R=err(m4(dR@R)), R_dR=err(m4(R@dR)))
print('ORDER', json.dumps(res))
