# Unit 4 v2 SPEED colour fixes (17:24 pre-render review): enamel #085353 -> reserved violet
# #5B2A86; item-12 speed glow orange #E07B2A -> bright violet tint #9663D6.
# blender -b IN.blend -P u4_speed_colour.py -- inspect|apply OUT.blend
import bpy, sys, json, hashlib
A = sys.argv[sys.argv.index('--') + 1:]
mode, out = A[0], A[1]
VIOLET, TINT, OLD_ENAMEL, OLD_GLOW = '#5B2A86', '#9663D6', '#085353', '#E07B2A'
def lin(h):
    a = [int(h.strip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [v / 12.92 if v < 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in a]
def key_signature():
    rows = []
    for act in bpy.data.actions:
        for c in act.fcurves:
            rows.append([act.name, c.data_path, c.array_index,
                         [round(k.co.x, 3) for k in c.keyframe_points]])
    rows.sort()
    return hashlib.sha256(json.dumps(rows).encode()).hexdigest(), len(rows), \
        sum(len(r[3]) for r in rows)
def mat_info(mat):
    info = {'mat': mat.name, 'diffuse': [round(v, 4) for v in mat.diffuse_color], 'nodes': {}, 'keys': []}
    if mat.node_tree:
        for n in mat.node_tree.nodes:
            if n.name in ('Body', 'Bounce', 'Glow') and 'Color' in n.inputs:
                info['nodes'][n.name] = [round(v, 4) for v in n.inputs['Color'].default_value]
        ad = mat.node_tree.animation_data
        if ad and ad.action:
            for c in ad.action.fcurves:
                if 'default_value' in c.data_path:
                    info['keys'].append([c.data_path, c.array_index,
                                         [[round(k.co.x, 1), round(k.co.y, 4)] for k in c.keyframe_points]])
    return info
enamel_obj = bpy.data.objects['SPEED | enamel']
enamel = enamel_obj.material_slots[0].material
enamel_users = [o.name for o in bpy.data.objects
                if any(s.material == enamel for s in o.material_slots)]
spindle = bpy.data.objects['Spindle | inlay'].material_slots[0].material
sig0 = key_signature()
report = {'mode': mode, 'frames': [bpy.context.scene.frame_start, bpy.context.scene.frame_end],
          'objects': len(bpy.data.objects), 'key_signature_before': sig0,
          'enamel_users': enamel_users,
          'enamel_before': mat_info(enamel), 'spindle_before': mat_info(spindle),
          'violet_lin': [round(v, 4) for v in lin(VIOLET)],
          'old_enamel_lin': [round(v, 4) for v in lin(OLD_ENAMEL)]}
if mode == 'apply':
    # 1) SPEED enamel -> reserved violet (same setcol as u4_labels.py).
    #    Copy the material first if anything else shares it, so only SPEED changes.
    if enamel_users != ['SPEED | enamel']:
        enamel = enamel.copy()
        enamel_obj.material_slots[0].material = enamel
        report['enamel_material_copied'] = True
    enamel.name = 'Inlay | #5B2A86'
    c = lin(VIOLET) + [1.0]; enamel.diffuse_color = c
    for n in enamel.node_tree.nodes:
        if n.name in ('Body', 'Bounce', 'Glow') and 'Color' in n.inputs:
            n.inputs['Color'].default_value = c
    # recolour any keyed enamel colour values that sit on the old teal (keep alpha/dim ratios:
    # scale each channel by violet/old where old channel is non-trivial, else set violet channel)
    old, new = lin(OLD_ENAMEL), lin(VIOLET)
    ratio = [new[i] / old[i] if old[i] > 1e-4 else None for i in range(3)]
    ad = enamel.node_tree.animation_data
    changed = 0
    if ad and ad.action:
        for cu in ad.action.fcurves:
            if 'default_value' in cu.data_path and cu.array_index < 3:
                i = cu.array_index
                for k in cu.keyframe_points:
                    if abs(k.co.y) > 1e-4:  # leave true-zero (hidden) keys alone
                        k.co.y = k.co.y * ratio[i] if ratio[i] else new[i]
                        k.handle_left.y = k.handle_left.y * ratio[i] if ratio[i] else new[i]
                        k.handle_right.y = k.handle_right.y * ratio[i] if ratio[i] else new[i]
                        changed += 1
    report['enamel_key_values_recoloured'] = changed
    # 2) speed glow keys: old value = base + 2.2*lin(orange)*profile_k (u4_anim.py).
    #    Recover base from a zero-profile key (peak-5) and k per key, rewrite with the tint.
    glow = spindle.node_tree.nodes['Glow'].inputs[0]
    curves = {}
    ad2 = spindle.node_tree.animation_data
    for cu in ad2.action.fcurves:
        if cu.data_path == 'nodes["Glow"].inputs[0].default_value' and cu.array_index < 3:
            curves[cu.array_index] = cu
    peak = 1139  # final frames (1133 v1 + 6 pause)
    base = []
    for i in range(3):
        ks = {round(k.co.x): k.co.y for k in curves[i].keyframe_points}
        base.append(ks[peak - 5])
    add_old = [2.2 * v for v in lin(OLD_GLOW)]
    add_new = [2.2 * v for v in lin(TINT)]
    touched = []
    for i in range(3):
        for k in curves[i].keyframe_points:
            f = round(k.co.x)
            if peak - 5 <= f <= peak + 9:
                prof = (k.co.y - base[i]) / add_old[i] if add_old[i] > 1e-6 else 0.0
                k.co.y = base[i] + add_new[i] * prof
                touched.append([f, i, round(prof, 3)])
    report['glow_base'] = [round(v, 4) for v in base]
    report['glow_keys_rewritten'] = touched
    report['glow_peak_rgb_new'] = [round(base[i] + add_new[i], 4) for i in range(3)]
    bpy.ops.wm.save_as_mainfile(filepath=out, copy=False, compress=False)
sig1 = key_signature()
report['key_signature_after'] = sig1
report['key_times_identical'] = (sig0 == sig1)
report['enamel_after'] = mat_info(enamel)
report['spindle_after'] = mat_info(spindle)
print('SPEEDCOLOUR', json.dumps(report))
