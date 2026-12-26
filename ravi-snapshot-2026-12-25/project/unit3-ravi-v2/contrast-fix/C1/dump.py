import bpy,json,sys,hashlib
out=sys.argv[sys.argv.index('--')+1]
d={}
def fcs(owner,tag):
    ad=getattr(owner,'animation_data',None)
    if ad and ad.action:
        for fc in ad.action.fcurves:
            d[f"{tag}|{ad.action.name}|{fc.data_path}[{fc.array_index}]"]=[(round(k.co[0],4),round(k.co[1],6),k.interpolation) for k in fc.keyframe_points]
for o in bpy.data.objects:
    fcs(o,'OB:'+o.name); d['SLOTS:'+o.name]=[s.material.name if s.material else None for s in o.material_slots]
for m in bpy.data.materials:
    if m.node_tree:
        fcs(m.node_tree,'MT:'+m.name)
        for n in m.node_tree.nodes:
            for i in n.inputs:
                if hasattr(i,'default_value'):
                    v=i.default_value
                    try: v=[round(x,6) for x in v]
                    except TypeError: v=round(v,6) if isinstance(v,float) else v
                    d[f"MN:{m.name}|{n.name}|{i.identifier}"]=v
for k in ['shape_keys','cameras','lights','worlds']:
    for x in getattr(bpy.data,k): fcs(x,k+':'+x.name)
for s in bpy.data.scenes: fcs(s,'SC:'+s.name)
json.dump(d,open(out,'w'))
