# Unit 4 v2: make the SPEED pill enamel flat (unshaded) in the fast tray renderer so its fill renders
# as the reserved violet #5B2A86 at every camera angle. The fast renderer (opening/fast) has no
# 'flat' object flag (that is Unit 5's renderer); a node named 'Glow' makes a material unshaded:
# colour = Glow.Color * Glow.Strength, no diffuse/shadow term. Body/Bounce kept for Cycles.
# blender -b IN.blend -P u4_speed_flat.py -- OUT.blend
import bpy, sys, json, hashlib
out = sys.argv[sys.argv.index('--') + 1]
def lin(h):
    a = [int(h.strip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [v / 12.92 if v < 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in a]
def sig():
    rows = sorted([a.name, c.data_path, c.array_index, [round(k.co.x, 3) for k in c.keyframe_points]]
                  for a in bpy.data.actions for c in a.fcurves)
    return hashlib.sha256(json.dumps(rows).encode()).hexdigest()
s0 = sig()
o = bpy.data.objects['SPEED | enamel']; m = o.material_slots[0].material
users = [x.name for x in bpy.data.objects if any(sl.material == m for sl in x.material_slots)]
assert users == ['SPEED | enamel'], users
nt = m.node_tree
g = nt.nodes.get('Glow') or nt.nodes.new('ShaderNodeEmission'); g.name = 'Glow'; g.label = 'Glow (flat for fast renderer)'
g.inputs[0].default_value = lin('#5B2A86') + [1.0]; g.inputs[1].default_value = 1.0
ad = nt.animation_data
keyed = bool(ad and ad.action and any('Glow' in c.data_path for c in ad.action.fcurves))
bpy.ops.wm.save_as_mainfile(filepath=out, copy=False, compress=False)
print('SPEEDFLAT', json.dumps(dict(users=users, glow=[round(v, 4) for v in g.inputs[0].default_value], strength=g.inputs[1].default_value,
      glow_keyed=keyed, key_sig_before=s0, key_sig_after=sig(), identical=(s0 == sig()))))
