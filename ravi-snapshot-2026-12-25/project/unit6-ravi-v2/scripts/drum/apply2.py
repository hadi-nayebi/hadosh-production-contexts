import bpy, json
K={'Drum 1 engraved 07 price':16.05/15.81,'Drum 3 engraved 13 time aboard':16.05/15.76}
p='/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v2/logs/c_drumwords.json'; log=json.load(open(p))
for n,k in K.items():
    o=bpy.data.objects[n]; assert o.get('drumfix_applied')==1
    o.data.size*=k; o['drumfix_applied']=2
    log[n]['k2']=round(k,4); log[n]['size_after']=o.data.size; log[n]['k']=round(o.data.size/log[n]['size_before'],4)
json.dump(log,open(p,'w'),indent=1)
bpy.ops.wm.save_mainfile(); print('APPLIED2',json.dumps(log))
