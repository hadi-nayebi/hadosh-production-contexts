# key-time signature + evaluated alpha of live arrow parts, written to OUT json
import bpy,json,os,hashlib
out={}
for a in bpy.data.actions:
    for fc in a.fcurves:
        out[f"{a.name}|{fc.data_path}[{fc.array_index}]"]=[[round(k.co.x,3),round(k.co.y,6)] for k in fc.keyframe_points]
json.dump(out,open(os.environ['OUT'],'w'))
print('SIG actions',len(bpy.data.actions),'curves',len(out),'objects',len(bpy.data.objects),'frames',bpy.context.scene.frame_start,bpy.context.scene.frame_end)
