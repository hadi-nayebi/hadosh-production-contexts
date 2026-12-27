import bpy,re,json
s=bpy.context.scene;O=bpy.data.objects
def keys(idb):
    ad=idb.animation_data;out={}
    if ad and ad.action:
        for c in ad.action.fcurves:
            pts=[(round(p.co[0],1),round(p.co[1],4)) for p in c.keyframe_points]
            out[f"{c.data_path}[{c.array_index}]"]=pts if len(pts)<=12 else pts[:4]+[('...',len(pts))]+pts[-4:]
    return out
def chain(o):
    r=[]
    while o.parent: o=o.parent; r.append(o.name)
    return r
res={}
for o in O:
    ch=chain(o)
    if re.search(r'B037|B045|B046|Register|Bracket|Indicator|Grid|Card|card|\?|SPEED|FOURTH',o.name) or any(re.search(r'B045|B046|Register',c) for c in ch):
        res[o.name]={'type':o.type,'parent':o.parent.name if o.parent else None,'keys':keys(o),'hide_render':o.hide_render}
mats={}
for m in bpy.data.materials:
    if m.node_tree and m.node_tree.animation_data and m.node_tree.animation_data.action and re.search('grid|Grid|axis|Axis',m.name):
        mats[m.name]=keys(m.node_tree)
cam=s.camera
res['__camera']={'name':cam.name,'keys':keys(cam),'parent':cam.parent.name if cam.parent else None}
json.dump({'obj':res,'mats':mats},open('insp4b.json','w'),indent=0)
print("DONE",len(res),len(mats))
