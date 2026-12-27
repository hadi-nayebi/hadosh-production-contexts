"""Asset session: expose every animated look input in u4_props.blend the way
kit/build_unit.ensure_look_input expects (Combine Color + Attribute(VIEW_LAYER)
-> ADD(rest) per component). Idempotent; prints what it changed. Run:
blender -b unit4-build/assets/u4_props.blend --python-exit-code 1 -P this -- spec/look.json
"""
import bpy, json, sys, re

look = json.load(open(sys.argv[sys.argv.index('--') + 1]))
groups = {}
for e in look['params']:
    m = re.match(r'nodes\["(.+)"\]\.inputs\[(\d+)\]', e['path'])
    groups.setdefault((e['owner'], m.group(1), int(m.group(2))), {})[e['index']] = e['prop']

def look_attr(nt, prop, rest):
    at = nt.nodes.new('ShaderNodeAttribute'); at.name = 'Look attr | ' + prop
    at.attribute_type = 'VIEW_LAYER'; at.attribute_name = prop
    ad = nt.nodes.new('ShaderNodeMath'); ad.name = 'Look add | ' + prop
    ad.operation = 'ADD'; ad.inputs[1].default_value = rest
    nt.links.new(at.outputs['Fac'], ad.inputs[0])
    return ad.outputs['Value']

changed, present, missing = [], 0, []
for (owner, node, inp), group in sorted(groups.items()):
    mat = bpy.data.materials.get(owner)
    if mat is None:
        missing.append(owner); continue
    nt = mat.node_tree
    sock = nt.nodes[node].inputs[inp]
    if sock.is_linked:
        present += 1; continue
    dv = sock.default_value
    if hasattr(dv, '__len__'):
        assert float(dv[3]) == 1.0, (owner, node, inp, list(dv))
        comb = nt.nodes.new('ShaderNodeCombineColor'); comb.name = 'Look colour | %s|%d' % (node, inp)
        for idx in range(3):
            if idx in group:
                nt.links.new(look_attr(nt, group[idx], float(dv[idx])), comb.inputs[idx])
            else:
                comb.inputs[idx].default_value = float(dv[idx])
        nt.links.new(comb.outputs['Color'], sock)
    else:
        nt.links.new(look_attr(nt, group[0], float(dv)), sock)
    changed.append('%s %s[%d]' % (owner, node, inp))

print('EXPOSE present', present, 'changed', len(changed), 'missing-material', sorted(set(missing)))
for c in changed: print('EXPOSED', c)
if changed:
    bpy.ops.wm.save_mainfile()
    print('SAVED', bpy.data.filepath)
