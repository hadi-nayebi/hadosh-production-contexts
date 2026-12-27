"""List every image in u5_props.blend with the materials/objects that use it (read-only, never saves)."""
import bpy, json, sys
out = []
for im in bpy.data.images:
    mats = []
    for m in bpy.data.materials:
        if m.node_tree and any(n.type == 'TEX_IMAGE' and n.image == im for n in m.node_tree.nodes):
            obs = sorted(o.name for o in bpy.data.objects if any(s.material == m for s in o.material_slots))
            mats.append({'material': m.name, 'objects': obs})
    out.append({'image': im.name, 'filepath': im.filepath, 'size': list(im.size), 'packed': bool(im.packed_file), 'users': mats})
print('PROPS-IMAGES ' + json.dumps(out))
