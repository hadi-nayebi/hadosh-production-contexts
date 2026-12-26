import bpy
PHOTO={'B033','Flash','Shutter blade','Shutter blade.001','B033 | Photograph'}
def ids():
    for c in (bpy.data.objects,bpy.data.materials,bpy.data.worlds,bpy.data.scenes,bpy.data.lights,bpy.data.cameras,bpy.data.shape_keys,bpy.data.node_groups,bpy.data.meshes,bpy.data.curves):
        for i in c:
            yield i
            nt=getattr(i,'node_tree',None)
            if nt: yield nt
moving=[]
for i in ids():
    ad=getattr(i,'animation_data',None)
    if not ad: continue
    if ad.drivers: moving.append(('DRIVERS',i.name,len(ad.drivers)))
    if not ad.action: continue
    if getattr(i,'name','') in PHOTO and isinstance(i,bpy.types.Object): continue
    for fc in ad.action.fcurves:
        vals=[fc.evaluate(f) for f in range(2944,3001)]
        if max(vals)-min(vals)>1e-6:
            moving.append((i.name,fc.data_path,fc.array_index,[f for f in range(2945,3001) if abs(fc.evaluate(f)-fc.evaluate(f-1))>1e-6][:5]))
for m in moving: print('MOV',m)
print('NMOV',len(moving))
ob=bpy.data.objects
for n in PHOTO: print('LESSON',n,ob[n].get('lesson'),ob[n].get('photo_surface'))
mat=bpy.data.materials.get('B033 | Photograph'); print('CAP',mat.get('capture_frame'),mat.get('capture_sha256'))
