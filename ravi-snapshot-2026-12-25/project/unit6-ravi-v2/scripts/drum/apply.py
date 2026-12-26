import bpy, json, time, sys
t0=time.time()
K={'Drum 2 engraved 00 age':16.1/13.99,'Drum 3 engraved 00 speed':16.1/11.98,'Drum 1 engraved 07 price':16.1/12.24,
   'Drum 2 engraved 10 capacity':16.1/12.16,'Drum 3 engraved 13 time aboard':16.1/13.13}
log={}
for n,k in K.items():
    o=bpy.data.objects[n]
    if o.get('drumfix_applied'): raise SystemExit('already applied')
    if o.data.users>1: o.data=o.data.copy()
    before=o.data.size; o.data.size=before*k; o['drumfix_applied']=1
    log[n]=dict(size_before=before,size_after=o.data.size,k=round(k,4))
log['edit_s']=round(time.time()-t0,2)
json.dump(log,open('/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v2/logs/c_drumwords.json','w'),indent=1)
bpy.ops.wm.save_mainfile()
print('APPLIED',json.dumps(log))
