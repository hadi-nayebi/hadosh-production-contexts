import bpy, json
sc=bpy.context.scene
out={"engine":sc.render.engine,"res":[sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage],"frames":[sc.frame_start,sc.frame_end],"samples":getattr(sc.cycles,'samples',None)}
objs=[o for o in bpy.data.objects if o.name.startswith("B037")]
out["n"]=len(objs)
rows=[]
for o in objs[:400]:
    r={"name":o.name,"type":o.type,"data":o.data.name if o.data else None,"loc":[round(v,4) for v in o.location],"scale":[round(v,4) for v in o.scale],"rot":[round(v,4) for v in o.rotation_euler],"parent":o.parent.name if o.parent else None,"mats":[m.name for m in getattr(o.data,'materials',[]) if m] if o.data else [],"mods":[(m.type,m.name) for m in o.modifiers]}
    if o.type=='MESH': r["verts"]=len(o.data.vertices); 
    if o.type=='CURVE': r["curve"]={"bevel":o.data.bevel_depth,"splines":len(o.data.splines),"pts":[len(s.points)+len(s.bezier_points) for s in o.data.splines][:3],"taper":o.data.taper_object.name if o.data.taper_object else None,"bevel_obj":o.data.bevel_object.name if o.data.bevel_object else None, "bevel_mode":getattr(o.data,'bevel_mode',None)}
    ad=o.animation_data
    if ad and ad.action: r["fc"]=sorted(set(f.data_path for f in ad.action.fcurves))
    rows.append(r)
out["objs"]=rows
mats={}
for o in objs:
    for m in (getattr(o.data,'materials',[]) if o.data else []):
        if m and m.name not in mats:
            nodes=[(n.type,n.name,n.label) for n in m.node_tree.nodes] if m.use_nodes else []
            links=[(l.from_node.name,l.from_socket.name,l.to_node.name,l.to_socket.name) for l in m.node_tree.links] if m.use_nodes else []
            ad=m.node_tree.animation_data if m.use_nodes else None
            mats[m.name]={"nodes":nodes,"links":links,"blend":getattr(m,'blend_method',None),"anim":sorted(set(f.data_path for f in ad.action.fcurves)) if ad and ad.action else []}
out["mats"]=mats
json.dump(out,open("/home/hatch/workspace/projects/section-zero-blender/origin-grid/prep-u4/probe.json","w"),indent=1)
