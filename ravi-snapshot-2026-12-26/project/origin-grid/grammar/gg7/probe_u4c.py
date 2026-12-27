import bpy, json, re
s=bpy.context.scene; out={}
grid=[o for o in s.objects if re.search(r'B037 \| Parallel to |Principal measure',o.name)]
out['grid_objects']=[o.name for o in grid]
out['fade_actors']=[o.name for o in s.objects if o.type=='MESH' and 'fade' in o.data.attributes]
out['dissolves']={o.name:list(o['dissolves']) for o in s.objects if o.get('dissolves')}
def keys(ad):
    r={}
    if ad and ad.action:
        for c in ad.action.fcurves:
            r[f"{c.data_path}[{c.array_index}]"]=[[round(p.co[0],1),round(p.co[1],4)] for p in c.keyframe_points]
    return r
out['grid_obj_keys']={o.name:keys(o.animation_data) for o in grid[:3]+grid[-2:]}
mats={}
for o in grid:
    for slot in o.material_slots:
        m=slot.material
        if m and m.name not in mats:
            nodes={}
            if m.use_nodes:
                for n in m.node_tree.nodes:
                    nodes[n.name]=[(list(i.default_value)[:4] if hasattr(i.default_value,'__len__') else i.default_value) if hasattr(i,'default_value') else None for i in n.inputs]
            mats[m.name]={'nodes':nodes,'keys':keys(m.node_tree.animation_data if m.use_nodes else None)}
out['grid_materials']=mats
for name in ('B040','B037 | Suspended XY'):
    o=bpy.data.objects.get(name)
    if o: out[name]={'keys':keys(o.animation_data),'props':{k:str(o[k]) for k in o.keys()}}
print('PROBEJSON',json.dumps(out))
