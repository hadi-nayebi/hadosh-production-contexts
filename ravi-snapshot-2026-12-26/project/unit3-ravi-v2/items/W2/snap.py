import bpy, json, sys, hashlib
out=sys.argv[sys.argv.index('--')+1]
d={'fc':{},'mesh':{},'assign':{},'mats':sorted(m.name for m in bpy.data.materials)}
for coll in (bpy.data.objects,bpy.data.materials,bpy.data.meshes,bpy.data.curves,bpy.data.node_groups,bpy.data.cameras,bpy.data.lights,bpy.data.worlds,bpy.data.scenes):
  for idb in coll:
    for owner,tag in ((idb,''),(getattr(idb,'node_tree',None),'nt')):
      ad=getattr(owner,'animation_data',None) if owner else None
      if ad and ad.action:
        for fc in ad.action.fcurves:
          d['fc'][f"{idb.name}|{tag}|{fc.data_path}|{fc.array_index}"]=[(round(k.co[0],4),round(k.co[1],6),k.interpolation) for k in fc.keyframe_points]
for me in bpy.data.meshes:
  h=hashlib.md5(); 
  for v in me.vertices: h.update(str(tuple(round(c,5) for c in v.co)).encode())
  d['mesh'][me.name]=(len(me.vertices),len(me.polygons),h.hexdigest())
for o in bpy.data.objects:
  d['assign'][o.name]=[s.material.name if s.material else None for s in o.material_slots]
json.dump(d,open(out,'w'))
