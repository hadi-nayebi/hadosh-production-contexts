import bpy, json
for name in ('Map | speedboat | line | sheen head',):
    hits=[m for m in bpy.data.materials if m.name==name]
    out=dict(material=name,hits=len(hits))
    if hits:
        m=hits[0]; out['fake_user']=bool(m.use_fake_user)
        for node in ('Body','Bounce'):
            sock=m.node_tree.nodes[node].inputs[0]
            src=sock.links[0].from_node if sock.is_linked else None
            comps=[]
            if src and src.bl_idname=='ShaderNodeCombineColor':
                for i in range(3):
                    s=src.inputs[i]; ad=s.links[0].from_node if s.is_linked else None
                    at=ad.inputs[0].links[0].from_node if ad and ad.inputs[0].is_linked else None
                    comps.append(dict(rest=ad.inputs[1].default_value if ad else None,
                                      attr=at.attribute_name if at else None,
                                      attr_type=at.attribute_type if at else None))
            out[node]=dict(linked=sock.is_linked, default=list(sock.default_value),
                           from_node=[src.name,src.bl_idname] if src else None, components=comps)
    print('PROBE',json.dumps(out))
print('PROBE DONE (no save)')
