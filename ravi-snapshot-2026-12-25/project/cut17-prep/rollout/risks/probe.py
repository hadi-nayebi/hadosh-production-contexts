import bpy,json,os
r=[]
for c in (bpy.data.libraries,bpy.data.images,bpy.data.sounds,bpy.data.fonts,bpy.data.movieclips,bpy.data.texts,bpy.data.cache_files,bpy.data.volumes):
  for d in c:
    fp=getattr(d,'filepath','') or ''
    if not fp or fp=='<builtin>' or (getattr(d,'packed_file',None) is not None): continue
    a=os.path.abspath(bpy.path.abspath(fp,library=getattr(d,'library',None)))
    r.append([type(d).__name__,d.name,fp,a,os.path.exists(a)])
sc=[]
for x in bpy.data.scenes:
  rt=x.get('retime'); 
  if rt is not None and not isinstance(rt,str):
    try: rt=json.dumps(rt.to_dict())
    except Exception: rt=str(rt)
  sc.append([x.name,x.frame_start,x.frame_end,len(x.timeline_markers),rt,sorted([(m.frame,m.name) for m in x.timeline_markers]),x.render.fps,x.render.resolution_x,x.render.resolution_y])
print('DEPS'+json.dumps(dict(file=bpy.data.filepath,objects=len(bpy.data.objects),scenes=sc,deps=r)))
