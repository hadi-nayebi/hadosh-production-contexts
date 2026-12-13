"""Unit 7 v2 — real 3D arrows (Hadi 2026-12-13 03:47 on Unit 5: no 2D fans; arrows are real 3D geometry from seeded data, never
flattened; local spaces bend near the local origin into 3D directions defined by equations; no flat planes / shaded areas; film style:
dark void, glowing coloured arrows, soft origin halo).
Run: blender -b --disable-autoexec --factory-startup -P blender_u07_v2.py -- <spec.json> <out.png> <tips.json>
spec: {"arrows":[{"name","dir":[x,y,z],"len","col":[r,g,b],"w","alpha"(0-1 emission scale),"far_off":[dy,dz]}],
       "extra":[{"from":[...],"to":[...],"col","w"}], "cam":{"loc":[...],"look":[...],"lens"}}
Geometry: every home arrow is ONE curve: a long straight shaft from the shared far origin (off frame, left/back), entering the local
origin L=(0,0,0) along the bundle direction F, then bending (cubic Bezier, tangent-continuous) into its own 3D direction d_i and running
straight to its tip L + d_i*len. Cone head at the tip. Emission shader + compositor fog-glow bloom. Writes the 2D pixel position of
every tip and of L to tips.json (for props / labels composited later)."""
import bpy, sys, json, math
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]
spec = json.load(open(argv[0])); OUT, TIPS = argv[1], argv[2]
W, H = 1280, 720
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = spec.get('samples', 32)
try: sc.cycles.use_denoising = True
except Exception: pass
sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.resolution_percentage = 100
sc.render.film_transparent = False
sc.view_settings.view_transform = 'Standard'
world = bpy.data.worlds.new('void'); sc.world = world; world.use_nodes = True
bg = world.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.006, 0.009, 0.014, 1); bg.inputs[1].default_value = 1.0
def srgb2lin(c):
    c = c / 255; return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
def emis(col, strength, name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*[srgb2lin(c) for c in col], 1); e.inputs[1].default_value = strength * 0.55
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0]); return m
def srgb2lin(c):
    c = c / 255; return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
def curve(pts, w, mat, name):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = w; cu.bevel_resolution = 4; cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts): p.co = (q[0], q[1], q[2], 1)
    ob = bpy.data.objects.new(name, cu); ob.data.materials.append(mat); sc.collection.objects.link(ob); return ob
def cone(tip, d, r, h, mat, name):
    d = Vector(d).normalized(); base = Vector(tip) - d * h
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=r, radius2=0, depth=h, location=base + d * h / 2)
    ob = bpy.context.active_object; ob.name = name; ob.rotation_mode = 'QUATERNION'; ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
    ob.data.materials.append(mat); return ob
def bez(p0, p1, p2, p3, n=24):
    return [p0 * (1 - t) ** 3 + p1 * 3 * t * (1 - t) ** 2 + p2 * 3 * t * t * (1 - t) + p3 * t ** 3 for t in [i / n for i in range(n + 1)]]
F = Vector(spec.get('bundle', [1, 0, 0])).normalized(); L = Vector((0, 0, 0)); FAR = spec.get('far', 16.0); BEND = spec.get('bend', 0.9)
tips = {}
for i, a in enumerate(spec['arrows']):
    col = a['col']; mat = emis(col, 2.2 * a.get('alpha', 1.0), f"m{i}")
    d = Vector(a['dir']).normalized(); T = L + d * a['len']; off = Vector((0, *a.get('far_off', [0, 0]))) * 0.02
    start = L - F * FAR + off * FAR
    if spec.get('straight') or a.get('straight'):
        curve([L + d * 0.02, T - d * a.get('head', 0.16)], a.get('w', 0.018), mat, f"a{i}"); cone(T, d, a.get('w', 0.018) * 2.6, a.get('head', 0.16), mat, f"h{i}")
        tips[a['name']] = list(T); continue
    # straight bundle into the local origin, then the bend happens AT the origin: tangent F at L, ends along d_i (cubic Bezier)
    curvepts = [start] + bez(L, L + F * a['len'] * BEND * 0.3, L + d * a['len'] * 0.25, L + d * a['len'] * 0.6, 22) + [T - d * a.get('head', 0.16)]
    curve(curvepts, a.get('w', 0.018), mat, f"a{i}")
    cone(T, d, a.get('w', 0.018) * 2.6, a.get('head', 0.16), mat, f"h{i}")
    tips[a['name']] = list(T)
for j, x in enumerate(spec.get('extra', [])):
    mat = emis(x['col'], 2.0, f"x{j}"); A, B = Vector(x['from']), Vector(x['to']); d = (B - A).normalized(); hd = x.get('head', 0.12)
    curve([A + (d * hd if x.get('double') else Vector()), B - d * hd], x.get('w', 0.012), mat, f"x{j}")
    cone(B, d, x.get('w', 0.012) * 2.6, hd, mat, f"xh{j}")
    if x.get('double'): cone(A, -d, x.get('w', 0.012) * 2.6, hd, mat, f"xh2{j}")
    tips[x.get('name', f'extra{j}')] = list(B)
# origin halo
bpy.ops.mesh.primitive_uv_sphere_add(radius=spec.get('halo_r', 0.09), location=(0, 0, 0)); h = bpy.context.active_object
h.data.materials.append(emis((255, 226, 150), 9.0, 'halo'))
cam = bpy.data.cameras.new('cam'); cam.lens = spec['cam'].get('lens', 40); co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
co.location = spec['cam']['loc']; co.rotation_mode = 'QUATERNION'
co.rotation_quaternion = (Vector(spec['cam']['look']) - Vector(spec['cam']['loc'])).to_track_quat('-Z', 'Y')
bpy.context.view_layer.update()
# bloom = compositor fog glow (film look)
sc.use_nodes = True; nt = sc.node_tree; nt.nodes.clear()
rl = nt.nodes.new('CompositorNodeRLayers'); gl = nt.nodes.new('CompositorNodeGlare'); gl.glare_type = 'FOG_GLOW'; gl.quality = 'HIGH'; gl.size = 7; gl.threshold = 0.9; gl.mix = 0.0
cp = nt.nodes.new('CompositorNodeComposite'); nt.links.new(rl.outputs['Image'], gl.inputs['Image']); nt.links.new(gl.outputs['Image'], cp.inputs['Image'])
sc.render.filepath = OUT; sc.render.image_settings.file_format = 'PNG'
bpy.ops.render.render(write_still=True)
from bpy_extras.object_utils import world_to_camera_view
px = {k: [round(world_to_camera_view(sc, co, Vector(v)).x * W, 1), round((1 - world_to_camera_view(sc, co, Vector(v)).y) * H, 1)] for k, v in tips.items()}
v = world_to_camera_view(sc, co, L); px['_origin'] = [round(v.x * W, 1), round((1 - v.y) * H, 1)]
json.dump(px, open(TIPS, 'w'), indent=0)
print('RENDERED', OUT, list(co.location), sc.render.filepath)
