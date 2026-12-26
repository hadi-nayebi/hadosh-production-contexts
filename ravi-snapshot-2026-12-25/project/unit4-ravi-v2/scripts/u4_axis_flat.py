# Unit 4 v2: make SIZE/EARLIER/RECENT pill enamels flat in the fast tray renderer, matching SPEED.
# A node named 'Glow' makes a material unshaded there: colour = Glow.Color * Glow.Strength.
# blender -b IN.blend -P u4_axis_flat.py -- inspect|apply OUT.blend
import bpy, sys, json, hashlib

A = sys.argv[sys.argv.index('--') + 1:]
mode, out = A[0], A[1]
TARGETS = {'SIZE | enamel': '#00595B', 'EARLIER | enamel': '#132B39', 'RECENT | enamel': '#132B39'}

def lin(h):
    a = [int(h.strip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [v / 12.92 if v < 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in a]

def key_signature():
    rows = sorted([a.name, c.data_path, c.array_index,
                   [round(k.co.x, 3) for k in c.keyframe_points]]
                  for a in bpy.data.actions for c in a.fcurves)
    return [hashlib.sha256(json.dumps(rows).encode()).hexdigest(), len(rows),
            sum(len(r[3]) for r in rows)]

def packed_hashes():
    return {im.name: hashlib.sha256(im.packed_file.data).hexdigest()
            for im in bpy.data.images if im.packed_file}

def mat_info(mat):
    info = {'mat': mat.name, 'diffuse': [round(v, 4) for v in mat.diffuse_color], 'nodes': {}}
    if mat.node_tree:
        for n in mat.node_tree.nodes:
            if n.name in ('Body', 'Bounce', 'Glow') and 'Color' in n.inputs:
                info['nodes'][n.name] = [round(v, 4) for v in n.inputs['Color'].default_value]
                if n.name == 'Glow':
                    info['nodes']['GlowStrength'] = n.inputs['Strength'].default_value
    return info

sig0 = key_signature()
imgs0 = packed_hashes()
report = {'mode': mode, 'frames': [bpy.context.scene.frame_start, bpy.context.scene.frame_end],
          'objects': len(bpy.data.objects), 'key_signature_before': sig0,
          'packed_before': imgs0, 'targets': {}}
mats = {}
for obj_name, hexcol in TARGETS.items():
    obj = bpy.data.objects[obj_name]
    mat = obj.material_slots[0].material
    users = [o.name for o in bpy.data.objects
             if any(s.material == mat for s in o.material_slots)]
    mats.setdefault(mat.name, (mat, hexcol, []))[2].append(obj_name)
    report['targets'][obj_name] = {'target': hexcol, 'users': users, 'before': mat_info(mat)}

if mode == 'apply':
    # The built enamel materials are shared with axis lines/notches/ink. Copy each one for the
    # pill objects only, so adding Glow cannot flatten anything else in the scene.
    for mat, hexcol, obj_names in mats.values():
        users = [o.name for o in bpy.data.objects
                 if any(s.material == mat for s in o.material_slots)]
        copied = False
        if not set(users) <= set(TARGETS):
            mat = mat.copy()
            mat.name = f'Inlay | {hexcol} flat'
            copied = True
            for obj_name in obj_names:
                obj = bpy.data.objects[obj_name]
                assert obj.data.users == 1, (obj_name, obj.data.name, obj.data.users)
                obj.material_slots[0].material = mat
        nt = mat.node_tree
        g = nt.nodes.get('Glow') or nt.nodes.new('ShaderNodeEmission')
        g.name = 'Glow'
        g.label = 'Glow (flat for fast renderer)'
        g.inputs[0].default_value = lin(hexcol) + [1.0]
        g.inputs[1].default_value = 1.0
        for obj_name in obj_names:
            report['targets'][obj_name]['material_copied_for_pill_only'] = copied
            report['targets'][obj_name]['shared_users_before'] = users
    bpy.ops.wm.save_as_mainfile(filepath=out, copy=False, compress=False)
    for obj_name in TARGETS:
        mat = bpy.data.objects[obj_name].material_slots[0].material
        report['targets'][obj_name]['after'] = mat_info(mat)
        report['targets'][obj_name]['users_after'] = [
            o.name for o in bpy.data.objects
            if any(s.material == mat for s in o.material_slots)]

sig1 = key_signature()
report['key_signature_after'] = sig1
report['key_times_identical'] = (sig0 == sig1)
report['packed_after'] = packed_hashes()
report['packed_identical'] = (imgs0 == report['packed_after'])
print('AXISFLAT', json.dumps(report))
