import bpy
sc=bpy.context.scene
for n in ['Axis word speed','Axis word size','Axis word history']:
    o=bpy.data.objects[n]
    print(n,'font',o.data.font.name if o.data.font else None,'size',o.data.size,'align',o.data.align_x,o.data.align_y,'space',o.data.space_character,'offset',o.data.offset_x,o.data.offset_y,'extrude',o.data.extrude,'res',o.data.resolution_u,'shear',o.data.shear)
    for fc in o.animation_data.action.fcurves:
        if fc.data_path=='color': print(' color',fc.array_index,[(round(k.co.x),round(k.co.y,3)) for k in fc.keyframe_points])
print('fonts',[f.name for f in bpy.data.fonts])
for n in ['Tag | speedboat \u2022 porcelain','Tag | houseboat \u2022 porcelain']:
    o=bpy.data.objects[n]; xs=[v.co.x for v in o.data.vertices]; ys=[v.co.y for v in o.data.vertices]; zs=[v.co.z for v in o.data.vertices]
    print(n,'mesh x',round(min(xs),2),round(max(xs),2),'y',round(min(ys),2),round(max(ys),2),'z',round(min(zs),2),round(max(zs),2),'scale key vals',sorted(set(round(k.co.y,6) for fc in o.animation_data.action.fcurves if fc.data_path=='scale' for k in fc.keyframe_points)))
for n in ['Tag | speedboat \u2022 lettering','Tag | houseboat \u2022 lettering']:
    o=bpy.data.objects[n]; print(n,'scale key vals',sorted(set(round(k.co.y,6) for fc in o.animation_data.action.fcurves if fc.data_path=='scale' for k in fc.keyframe_points)),'color key vals',[(fc.array_index,sorted(set(round(k.co.y,3) for k in fc.keyframe_points))) for fc in o.animation_data.action.fcurves if fc.data_path=='color'])
