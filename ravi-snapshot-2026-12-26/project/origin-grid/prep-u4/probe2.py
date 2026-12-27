import bpy, json
sc=bpy.context.scene
res={}
for o in bpy.data.objects:
    if o.name.startswith("B037 | Parallel"):
        vs=[v.co for v in o.data.vertices]
        b=[(round(min(v[i] for v in vs),4),round(max(v[i] for v in vs),4)) for i in range(3)]
        fc=o.animation_data.action.fcurves
        keys={f.data_path+str(f.array_index):[(round(k.co[0],1),round(k.co[1],4)) for k in f.keyframe_points][:8] for f in fc}
        res[o.name]={"bounds":b,"keys":keys}
o=bpy.data.objects["B037 | Suspended XY"]
res["susp_keys"]={f.data_path+str(f.array_index):[(round(k.co[0],1),round(k.co[1],4)) for k in f.keyframe_points] for f in o.animation_data.action.fcurves}
m=bpy.data.materials["Speed grid | Grid.007"]
fc=m.node_tree.animation_data.action.fcurves
res["mat7"]={str(f.array_index):[(round(k.co[0],1),round(k.co[1],4)) for k in f.keyframe_points] for f in fc}
res["glow_strength"]=m.node_tree.nodes["Glow"].inputs[1].default_value
# who else is grid-like near origin: main axes
res["axes"]=[ (x.name, x.parent.name if x.parent else None) for x in bpy.data.objects if ("axis" in x.name.lower() or "B036" in x.name) ][:40]
res["cycles"]={"samples":sc.cycles.samples,"denoise":sc.cycles.use_denoising,"transp_max":sc.cycles.transparent_max_bounces,"filmtr":sc.render.film_transparent}
json.dump(res,open("/home/hatch/workspace/projects/section-zero-blender/origin-grid/prep-u4/probe2.json","w"),indent=1)
