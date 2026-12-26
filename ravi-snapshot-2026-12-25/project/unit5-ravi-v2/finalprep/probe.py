import bpy,json,re
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
sc=bpy.context.scene; P='/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v2/'
res={}
for name in ('Memory 01 • the tray','Memory 02 • speed'):
    o=bpy.data.objects.get(name); res[name]=dict(exists=bool(o))
    if o:
        res[name]['materials']=[m.name if m else None for m in o.data.materials] if hasattr(o.data,'materials') else []
        fcs=[]
        if o.animation_data and o.animation_data.action:
            for fc in o.animation_data.action.fcurves:
                fcs.append(dict(path=fc.data_path,idx=fc.array_index,keys=[[round(k.co.x,2),round(k.co.y,4)] for k in fc.keyframe_points if k.co.x<400]))
        res[name]['fcurves']=fcs
        res[name]['alpha']={f:round(o.color[3] if False else [fc for fc in o.animation_data.action.fcurves if fc.data_path=='color' and fc.array_index==3][0].evaluate(f),4) for f in (1,8,9,20,30,60,100,150,200,250,280,295,303,310,330,342,360)} if o.animation_data and o.animation_data.action else {}
for imname in ('B033-exposure.png','B040-exposure.png'):
    im=bpy.data.images.get(imname)
    res['image '+imname]=dict(exists=bool(im),size=list(im.size) if im else None,packed=bool(im.packed_file) if im else None,filepath=im.filepath if im else None,users=im.users if im else None)
boats='canoe kayak longship coracle runabout speedboat galleon yacht hovercraft houseboat carrack trireme cutter'.split()
live=[o for o in bpy.data.objects if re.match(r'(Head|Shaft|Pin|Nucleus|Arrow base \| Head) \| (\w+)$',o.name) and o.name.split(' | ')[-1] in boats]
res['live_count']=len(live); res['live_names']=[o.name for o in live]
def alpha_fc(o):
    if o.animation_data and o.animation_data.action:
        x=[fc for fc in o.animation_data.action.fcurves if fc.data_path=='color' and fc.array_index==3]
        return x[0] if x else None
res['live_alpha_max']={}
for f in (1,8,9,20,30,60,100,124,150,197,200,250,280,295,303,310,330,342,360,400,537,538,640,706):
    vals=[]
    for o in live:
        fc=alpha_fc(o); vals.append(fc.evaluate(f) if fc else o.color[3])
    res['live_alpha_max'][f]=dict(max=round(max(vals),4),nonzero=sum(1 for v in vals if v>0.02))
# visible objects sample frames
for f in (9,30,150,250,303,330):
    sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); vis=[]
    for o in sc.objects:
        if o.type not in ('MESH','FONT','CURVE'): continue
        eo=o.evaluated_get(dg)
        if eo.hide_render or eo.color[3]<0.02: continue
        if eo.matrix_world.to_scale().length<1e-6: continue
        pts=[w2c(sc,sc.camera,eo.matrix_world@Vector(c)) for c in eo.bound_box]
        if all(p.z<0 for p in pts): continue
        xs=[p.x*1280 for p in pts]; ys=[(1-p.y)*720 for p in pts]
        if max(xs)<0 or min(xs)>1280 or max(ys)<0 or min(ys)>720: continue
        vis.append([o.name,round(eo.color[3],3),[round(min(xs)),round(min(ys)),round(max(xs)),round(max(ys))]])
    res[f'visible_{f}']=vis
# underlines + print accents colour structure
for pat in ('Print example ','Print accent'):
    for o in bpy.data.objects:
        if o.name.startswith(pat):
            d=dict(color=[round(x,4) for x in o.color],materials=[m.name if m else None for m in o.data.materials] if hasattr(o.data,'materials') else [],parent=o.parent.name if o.parent else None)
            if o.animation_data and o.animation_data.action:
                d['fcurves']=[dict(path=fc.data_path,idx=fc.array_index,n=len(fc.keyframe_points),keys=[[round(k.co.x,2),round(k.co.y,4)] for k in fc.keyframe_points[:8]]) for fc in o.animation_data.action.fcurves]
            # custom props
            d['props']={k:str(o[k]) for k in o.keys()}
            res[o.name]=d
# origin glow candidates
res['hearth']=[o.name for o in bpy.data.objects if 'hearth' in o.name.lower() or 'origin' in o.name.lower()]
json.dump(res,open(P+'finalprep/probe.json','w'),indent=1)
print('PROBE live',len(live),'alpha150',res['live_alpha_max'][150],'photo alpha',res['Memory 01 • the tray'].get('alpha'))
print('PROBE visible150',len(res['visible_150']),[v[0] for v in res['visible_150']][:80])
