import bpy, json, sys
out=sys.argv[-1]
F0,F1=bpy.context.scene.frame_start,bpy.context.scene.frame_end
res={}
for o in bpy.data.objects:
    ad=o.animation_data
    fa=fs=None; fsc=[]
    if ad and ad.action:
        for fc in ad.action.fcurves:
            if fc.data_path=='color' and fc.array_index==3: fa=fc
            if fc.data_path=='scale': fsc.append(fc)
    vis=[]
    for f in range(F0,F1+1):
        a=fa.evaluate(f) if fa else o.color[3]
        s=min([fc.evaluate(f) for fc in fsc]+[abs(x) for i,x in enumerate(o.scale) if i not in [fc.array_index for fc in fsc]]) if True else 1
        vis.append(1 if (a>0.002 and s>1e-6 and not o.hide_render) else 0)
    # runs
    runs=[];i=0
    while i<len(vis):
        if vis[i]:
            j=i
            while j<len(vis) and vis[j]: j+=1
            runs.append([F0+i,F0+j-1]); i=j
        else: i+=1
    res[o.name]=runs
json.dump({'range':[F0,F1],'runs':res},open(out,'w'))
print('done',len(res),F0,F1)
