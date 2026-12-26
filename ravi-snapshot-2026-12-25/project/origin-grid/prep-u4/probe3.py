import bpy, json
o=bpy.data.objects["B037 | Parallel to history"]
r={}
r["scale"]=[(round(k.co[0],1),round(k.co[1],4)) for k in o.animation_data.action.fcurves[0].keyframe_points]
m=bpy.data.materials["Speed grid | Grid.007"]
r["col"]=[(round(k.co[0],1),round(k.co[1],4)) for k in m.node_tree.animation_data.action.fcurves[0].keyframe_points]
for n in ["B037 | Suspended XY","B037 | The speed reference","B037 | Fulcrum"]:
    ob=bpy.data.objects[n]
    r[n]={f.data_path+str(f.array_index):[(round(k.co[0],1),round(k.co[1],3)) for k in f.keyframe_points][-6:] for f in (ob.animation_data.action.fcurves if ob.animation_data and ob.animation_data.action else [])}
    r[n+" props"]={"lesson":ob.get("lesson"),"hide_render":ob.hide_render}
r["line props"]={"lesson":o.get("lesson"),"vis_shadow":o.visible_shadow,"dissolves":o.get("dissolves"),"color":list(o.color)}
# visibility sampling of grid line on screen
sc=bpy.context.scene
vis=[]
for f in range(1,1963,6):
    sc.frame_set(f)
    s=o.matrix_world.to_scale().length
    vis.append((f,round(s,4)))
r["vis"]=[v for v in vis if v[1]>1e-3]
r["nverts"]=len(o.data.vertices); r["v0"]=[tuple(round(c,4) for c in v.co) for v in o.data.vertices[:6]]
r["attrs"]=[a.name for a in o.data.attributes]
json.dump(r,open("/home/hatch/workspace/projects/section-zero-blender/origin-grid/prep-u4/probe3.json","w"))
