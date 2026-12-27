"""Read-only probe: look exposure shape of arrow-only materials in u3_props.
Never saves. Prints JSON lines."""
import bpy, json

NAMES = ['Map | canoe | head honey W4b', 'Map | hovercraft | head honey W4b',
         'Map | galleon | line | glow W3', 'Map | speedboat | line | sheen head']
for name in NAMES:
    hits = [m for m in bpy.data.materials if m.name == name]
    rec = dict(material=name, hits=len(hits))
    if len(hits) == 1:
        m = hits[0]
        rec['fake_user'] = bool(m.use_fake_user)
        rec['users'] = m.users
        for node in ('Body', 'Bounce'):
            n = m.node_tree.nodes.get(node)
            if n is None:
                rec[node] = 'missing'
                continue
            s = n.inputs[0]
            info = dict(socket=s.name, linked=s.is_linked,
                        default=[round(float(x), 6) for x in s.default_value])
            if s.is_linked:
                src = s.links[0].from_node
                info['from'] = [src.name, src.bl_idname]
                if src.bl_idname == 'ShaderNodeCombineColor':
                    comps = []
                    for i in range(3):
                        cs = src.inputs[i]
                        c = dict(linked=cs.is_linked,
                                 default=round(float(cs.default_value), 6))
                        if cs.is_linked:
                            ad = cs.links[0].from_node
                            c['from'] = [ad.name, ad.bl_idname]
                            if ad.bl_idname == 'ShaderNodeMath':
                                c['rest'] = round(float(ad.inputs[1].default_value), 6)
                                a = ad.inputs[0]
                                if a.is_linked:
                                    at = a.links[0].from_node
                                    c['attr'] = [at.attribute_name, at.attribute_type]
                        comps.append(c)
                    info['components'] = comps
            rec[node] = info
    print('PROBE ' + json.dumps(rec))
print('PROBE DONE (no save)')
