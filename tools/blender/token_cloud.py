"""Round 19: the token cloud's body, a real volumetric cumulus rendered in Blender (Cycles), with alpha.

Why (plan/CHOREOGRAPHY-r19.md, sections 2 and 4; Hadi, Dec 21: "make the source of tokens ... a literal cloud on the sky"):
the month's tokens are a cloud over the east district. Motes alone read as a dotted swarm, and a drawn cloud read as cut-out
bubbles (round 19 test), so the body is a real volume: a cumulus built from overlapping puffs (a base row, a middle row, a crown,
by a fixed rule), its density broken up by fractal noise from a fixed seed, lit by the film's low warm west sun and glowing
softly from inside in the token colour (the tokens are light). The motes (tokens) are drawn by the engine in it and through it.

Run:  python3.13 token_cloud.py OUT.png [amber|cream] [W H SPP]
"""
import sys, math, bpy
OUT = sys.argv[1]; KIND = sys.argv[2] if len(sys.argv) > 2 else 'amber'
W = int(sys.argv[3]) if len(sys.argv) > 3 else 1024; H = int(sys.argv[4]) if len(sys.argv) > 4 else 512
SPP = int(sys.argv[5]) if len(sys.argv) > 5 else 64
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
S = bpy.context.scene
# puffs (x, z, radius) in a 10-unit-wide cloud seen from the front (-y), flat base at z = 0
P = [(-3.6, 1.0, 1.3), (-2.2, 1.3, 1.7), (-0.5, 1.5, 2.0), (1.3, 1.4, 1.8), (2.9, 1.1, 1.4), (4.1, 0.8, 1.0),
     (-1.6, 2.9, 1.5), (0.2, 3.3, 1.8), (1.8, 2.8, 1.4), (-0.3, 4.6, 1.2), (0.9, 4.4, 1.0)]
# the volume lives in a box around the cloud; the cloud's shape is in the density: for every puff, 1 - distance/radius, the
# largest of them, with the sample point first pushed about by noise (so the outline billows instead of following spheres), then
# fractal noise inside; everything below the base is cut, softly
bpy.ops.mesh.primitive_cube_add(size=1); co = bpy.context.object; co.scale = (11, 6, 7); co.location = (0.2, 0, 2.6)
m = bpy.data.materials.new('vol'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); NN = nt.nodes.new; LL = nt.links.new
out = NN('ShaderNodeOutputMaterial'); pv = NN('ShaderNodeVolumePrincipled')
tc = NN('ShaderNodeTexCoord')
warp = NN('ShaderNodeTexNoise'); warp.noise_dimensions = '3D'; warp.inputs['Scale'].default_value = 1.1; warp.inputs['Detail'].default_value = 6
LL(tc.outputs['Generated'], warp.inputs['Vector'])
# Generated coords run 0..1 over the box; turn them into cloud units (x -5.3..5.7, y -3..3, z -0.9..6.1)
sep = NN('ShaderNodeSeparateXYZ'); LL(tc.outputs['Generated'], sep.inputs[0])
def M(op, a, b, clamp=False):
    n = NN('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
    for k, v in ((0, a), (1, b)):
        if isinstance(v, (int, float)): n.inputs[k].default_value = v
        else: LL(v, n.inputs[k])
    return n.outputs[0]
wsep = NN('ShaderNodeSeparateColor'); LL(warp.outputs['Color'], wsep.inputs[0])
X = M('ADD', M('MULTIPLY', sep.outputs[0], 11.0), M('MULTIPLY', M('SUBTRACT', wsep.outputs[0], 0.5), 2.4)); X = M('SUBTRACT', X, 5.3)
Y = M('ADD', M('MULTIPLY', sep.outputs[1], 6.0), M('MULTIPLY', M('SUBTRACT', wsep.outputs[1], 0.5), 2.4)); Y = M('SUBTRACT', Y, 3.0)
Z = M('ADD', M('MULTIPLY', sep.outputs[2], 7.0), M('MULTIPLY', M('SUBTRACT', wsep.outputs[2], 0.5), 1.8)); Z = M('SUBTRACT', Z, 0.9)
best = None
for x, z, r in P:
    dx, dy, dz = M('SUBTRACT', X, x), Y, M('SUBTRACT', Z, z)
    d2 = M('ADD', M('ADD', M('MULTIPLY', dx, dx), M('MULTIPLY', dy, M('MULTIPLY', dy, 1.6))), M('MULTIPLY', dz, dz))
    f = M('SUBTRACT', 1.0, M('DIVIDE', M('SQRT', d2, 0), r*1.1))
    best = f if best is None else M('MAXIMUM', best, f)
base = M('MULTIPLY', M('SUBTRACT', Z, 0.1), 3.0, clamp=True)            # 0 below the base, 1 a third of a unit above it
nz = NN('ShaderNodeTexNoise'); nz.noise_dimensions = '3D'; nz.inputs['Scale'].default_value = 2.2; nz.inputs['Detail'].default_value = 8; nz.inputs['Roughness'].default_value = 0.6
LL(tc.outputs['Generated'], nz.inputs['Vector'])
dens = M('MULTIPLY', M('MULTIPLY', M('ADD', best, M('MULTIPLY', M('SUBTRACT', nz.outputs['Fac'], 0.5), 1.0)), base), 5.0, clamp=False)
dens = M('MAXIMUM', dens, 0.0)
LL(dens, pv.inputs['Density'])
if KIND == 'cream':
    pv.inputs['Color'].default_value = (0.95, 0.92, 0.86, 1); emc = (1.0, 0.95, 0.85, 1); ems = 0.05
else:
    pv.inputs['Color'].default_value = (1.0, 0.86, 0.66, 1); emc = (1.0, 0.58, 0.18, 1); ems = 0.2
pv.inputs['Emission Color'].default_value = emc
LL(M('MULTIPLY', dens, ems), pv.inputs['Emission Strength'])
pv.inputs['Anisotropy'].default_value = 0.35
LL(pv.outputs['Volume'], out.inputs['Volume'])
co.data.materials.append(m)
# light: the film's low warm sun from the west and a little above; a cool sky fill from above
sd = bpy.data.lights.new('sun', 'SUN'); sd.energy = 4.5; sd.color = (1.0, 0.80, 0.62); so = bpy.data.objects.new('sun', sd); S.collection.objects.link(so)
so.rotation_euler = (math.radians(70), 0, math.radians(-75))
wd = bpy.data.worlds.new('w'); S.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (0.20, 0.17, 0.26, 1); bg.inputs['Strength'].default_value = 0.35
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = 12.4; c = bpy.data.objects.new('c', cam); S.collection.objects.link(c); S.camera = c
c.location = (0.2, -30, 2.75); c.rotation_euler = (math.radians(90), 0, 0)
S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = SPP; S.cycles.use_denoising = True
S.cycles.volume_bounces = 2; S.cycles.max_bounces = 4
S.render.film_transparent = True; S.render.resolution_x = W; S.render.resolution_y = H
S.view_settings.view_transform = 'Standard'
S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGBA'; S.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print('wrote', OUT)
