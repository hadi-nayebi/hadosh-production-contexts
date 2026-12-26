import bpy, json, sys, hashlib
out=sys.argv[sys.argv.index('--')+1]
data={}
for act in bpy.data.actions:
    curves={}
    for c in act.fcurves:
        key=f"{c.data_path}[{c.array_index}]"
        curves[key]=sorted(round(k.co.x,3) for k in c.keyframe_points)
    data[act.name]=curves
sc=bpy.context.scene
json.dump(dict(frame_start=sc.frame_start,frame_end=sc.frame_end,objects=len(bpy.data.objects),
               retime=sc.get('retime'),actions=data),open(out,'w'))
print('DUMPED',out,sc.frame_end,len(bpy.data.objects),len(data))
