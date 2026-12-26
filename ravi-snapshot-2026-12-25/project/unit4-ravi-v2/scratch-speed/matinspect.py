import bpy
for on in ['SPEED | enamel','SIZE | enamel','EARLIER | enamel','RECENT | enamel','Ink | SPEED','Glaze | houseboat','Rim | houseboat','Ink | smaller']:
    o=bpy.data.objects.get(on)
    if not o: print(on,'MISSING'); continue
    m=o.material_slots[0].material
    nodes={n.name:(n.bl_idname,[round(v,3) for v in n.inputs[0].default_value[:3]] if len(n.inputs) and hasattr(n.inputs[0],'default_value') and hasattr(n.inputs[0].default_value,'__len__') else None, round(n.inputs[1].default_value,3) if len(n.inputs)>1 and isinstance(getattr(n.inputs[1],'default_value',None),float) else None) for n in m.node_tree.nodes} if m.use_nodes else {}
    print('MAT',on,'|',m.name,'|',{k:v for k,v in nodes.items() if k in ('Glow','Body','Bounce')}, 'props',{k:m[k] for k in m.keys()} , 'objprops',{k:o[k] for k in o.keys() if k in ('flat','bloom')})
