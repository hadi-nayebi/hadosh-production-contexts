import bpy
s=bpy.context.scene
for n in ('Length | longship','Length | cutter','Third slot | 3','Third slot | 4'):
    o=bpy.data.objects[n]; fc=[f for f in o.animation_data.action.fcurves if f.data_path=='scale' and f.array_index==1][0]
    print(n,[(k.co[0],round(k.co[1],3),k.interpolation) for k in fc.keyframe_points][:14])
