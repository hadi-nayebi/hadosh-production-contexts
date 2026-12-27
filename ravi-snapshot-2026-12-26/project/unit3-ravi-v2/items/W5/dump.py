import bpy,sys
lo,hi=2940,3070
out=[]
def scan(idb,label):
    ad=getattr(idb,'animation_data',None)
    if not ad or not ad.action: return
    for fc in ad.action.fcurves:
        ks=[k.co for k in fc.keyframe_points if lo<=k.co[0]<=hi]
        if ks: out.append((label,ad.action.name,fc.data_path,fc.array_index,[(round(k[0],2),round(k[1],3)) for k in ks]))
for o in bpy.data.objects: scan(o,'OB:'+o.name)
for m in bpy.data.materials:
    scan(m,'MA:'+m.name)
    if m.node_tree: scan(m.node_tree,'NT:'+m.name)
for w in bpy.data.worlds:
    scan(w,'WO:'+w.name)
    if w.node_tree: scan(w.node_tree,'WNT:'+w.name)
for s in bpy.data.scenes:
    scan(s,'SC:'+s.name)
    if s.node_tree: scan(s.node_tree,'CNT:'+s.name)
for l in bpy.data.lights: scan(l,'LI:'+l.name)
for c in bpy.data.cameras: scan(c,'CA:'+c.name)
for k in bpy.data.shape_keys: scan(k,'SK:'+k.name)
for r in out: print('K',r)
print('frames',bpy.context.scene.frame_start,bpy.context.scene.frame_end)
