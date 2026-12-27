import bpy,json,sys
out={}
def ids():
    for c in (bpy.data.objects,bpy.data.materials,bpy.data.worlds,bpy.data.scenes,bpy.data.lights,bpy.data.cameras,bpy.data.shape_keys,bpy.data.node_groups):
        for i in c:
            yield type(i).__name__+':'+i.name,i
            nt=getattr(i,'node_tree',None)
            if nt: yield 'NT:'+i.name,nt
for key,i in ids():
    ad=getattr(i,'animation_data',None)
    if ad and ad.action:
        for fc in ad.action.fcurves:
            out[f'{key}|{fc.data_path}|{fc.array_index}']=[[round(v,5) for v in (*k.co,*k.handle_left,*k.handle_right)]+[k.interpolation] for k in fc.keyframe_points]
json.dump(out,open(sys.argv[-1],'w'))
