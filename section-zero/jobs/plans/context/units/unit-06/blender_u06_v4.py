"""Unit 6 v4 (2026-12-13, row 8534) — adapted from unit-07/blender_u07_v3.py; local-bend arrows (bend near local origin, seeded), slot dials = real cylinders, frame/chips = bevelled boxes — same geometry as v2, arrows now LIT SHADED tubes + shaded cone heads (L-522: emission-only reads flat;
v2d fresh check risk 2): Principled BSDF in the arrow colour + a weaker emission of the same colour (keeps the film glow), lit by a warm key
area light upper-left-front, a cool rim light behind, a faint fill; smooth-shaded tubes (bevel_resolution 6) and 32-segment smooth cones.
v2 doc follows. Unit 7 v2 — real 3D arrows (Hadi 2026-12-13 03:47 on Unit 5: no 2D fans; arrows are real 3D geometry from seeded data, never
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
LIT = spec.get('lit', True)
def emis(col, strength, name, lit=None):
    lit = LIT if lit is None else lit
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); lc = (*[srgb2lin(c) for c in col], 1)
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    if not lit:
        e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = lc; e.inputs[1].default_value = strength * 0.55; nt.links.new(e.outputs[0], o.inputs[0]); return m
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value = lc; b.inputs['Roughness'].default_value = 0.32
    b.inputs['Metallic'].default_value = 0.15; b.inputs['Coat Weight'].default_value = 0.35
    b.inputs['Emission Color'].default_value = lc; b.inputs['Emission Strength'].default_value = strength * 0.15   # glow kept, but shading dominates
    nt.links.new(b.outputs[0], o.inputs[0]); return m
def srgb2lin(c):
    c = c / 255; return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
def curve(pts, w, mat, name):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = w; cu.bevel_resolution = 6; cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts): p.co = (q[0], q[1], q[2], 1)
    ob = bpy.data.objects.new(name, cu); ob.data.materials.append(mat); sc.collection.objects.link(ob)
    try: cu.splines[0].use_smooth = True
    except Exception: pass
    return ob
def cone(tip, d, r, h, mat, name):
    d = Vector(d).normalized(); base = Vector(tip) - d * h
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=r, radius2=0, depth=h, location=base + d * h / 2)
    ob = bpy.context.active_object; ob.name = name; ob.rotation_mode = 'QUATERNION'; ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
    ob.data.materials.append(mat)
    try: bpy.ops.object.shade_smooth()
    except Exception: pass
    return ob
def bez(p0, p1, p2, p3, n=24):
    return [p0 * (1 - t) ** 3 + p1 * 3 * t * (1 - t) ** 2 + p2 * 3 * t * t * (1 - t) + p3 * t ** 3 for t in [i / n for i in range(n + 1)]]
F = Vector(spec.get('bundle', [1, 0, 0])).normalized(); L = Vector((0, 0, 0)); FAR = spec.get('far', 16.0); BEND = spec.get('bend', 0.9)
tips = {}
for i, a in enumerate(spec['arrows']):
    col = a['col']; mat = emis(col, 2.2 * a.get('alpha', 1.0), f"m{i}")
    O = Vector(a.get('from', [0,0,0])); d = Vector(a['dir']).normalized(); T = O + d * a['len']; off = Vector((0, *a.get('far_off', [0, 0]))) * 0.02
    start = O - F * FAR + off * FAR
    if a.get('local_bend'):  # bend NEAR the local origin: initial tangent rotated by seeded angle, straightens to d (03:47 rule)
        import random as _r; rng=_r.Random(a.get('seed',i)); ax=Vector((rng.uniform(-1,1),rng.uniform(-1,1),rng.uniform(-1,1))).normalized()
        d0=d.copy(); d0.rotate(__import__('mathutils').Quaternion(ax, a.get('bend_rad',0.38)*(1 if i%2 else -1)))
        pts=bez(O, O+d0*a['len']*0.28, O+d*a['len']*0.55, T-d*a.get('head',0.16), 22)
        curve(pts, a.get('w',0.03), mat, f"a{i}"); cone(T, d, a.get('w',0.03)*2.6, a.get('head',0.16), mat, f"h{i}")
        tips[a['name']]=list(T); continue
    if spec.get('straight') or a.get('straight'):
        curve([O + d * 0.02, T - d * a.get('head', 0.16)], a.get('w', 0.018), mat, f"a{i}"); cone(T, d, a.get('w', 0.018) * 2.6, a.get('head', 0.16), mat, f"h{i}")
        tips[a['name']] = list(T); continue
    # straight bundle into the local origin, then the bend happens AT the origin: tangent F at L, ends along d_i (cubic Bezier)
    curvepts = [start] + bez(O, O + F * a['len'] * BEND * 0.3, O + d * a['len'] * 0.25, O + d * a['len'] * 0.6, 22) + [T - d * a.get('head', 0.16)]
    curve(curvepts, a.get('w', 0.018), mat, f"a{i}")
    cone(T, d, a.get('w', 0.018) * 2.6, a.get('head', 0.16), mat, f"h{i}")
    tips[a['name']] = list(T)
for j, x in enumerate(spec.get('extra', [])):
    mat = emis(x['col'], 2.0, f"x{j}"); A, B = Vector(x['from']), Vector(x['to']); d = (B - A).normalized(); hd = x.get('head', 0.12)
    curve([A + (d * hd if x.get('double') else Vector()), B - d * hd], x.get('w', 0.012), mat, f"x{j}")
    cone(B, d, x.get('w', 0.012) * 2.6, hd, mat, f"xh{j}")
    if x.get('double'): cone(A, -d, x.get('w', 0.012) * 2.6, hd, mat, f"xh2{j}")
    tips[x.get('name', f'extra{j}')] = list(B)

for j,b in enumerate(spec.get('boxes',[])):  # bevelled 3D boxes (slot frame, chips): real geometry, lit
    bpy.ops.mesh.primitive_cube_add(location=b['loc']); ob=bpy.context.active_object; ob.name=f"box{j}"; ob.dimensions=b['size']
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bev=ob.modifiers.new('bev','BEVEL'); bev.width=b.get('bevel',0.05); bev.segments=4
    ob.data.materials.append(emis(b['col'], b.get('glow',0.25), f"boxm{j}"))
    tips[b.get('name',f'box{j}')]=list(b['loc'])
for j,c in enumerate(spec.get('cylinders',[])):  # slot dials: real cylinders, axis X, smooth shaded
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=c['r'], depth=c['len'], location=c['loc'], rotation=(0, math.radians(90), 0))
    ob=bpy.context.active_object; ob.name=f"cyl{j}"; ob.data.materials.append(emis(c['col'], c.get('glow',0.2), f"cylm{j}"))
    try: bpy.ops.object.shade_smooth()
    except Exception: pass
    tips[c.get('name',f'cyl{j}')]=list(c['loc'])
for j,sp in enumerate(spec.get('spheres',[])):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=sp['r'], location=sp['loc']); ob=bpy.context.active_object; ob.name=f"sph{j}"
    ob.data.materials.append(emis(sp['col'], sp.get('glow',0.6), f"sphm{j}")); tips[sp.get('name',f'sph{j}')]=list(sp['loc'])

# origin halo
bpy.ops.mesh.primitive_uv_sphere_add(radius=spec.get('halo_r', 0.09), location=tuple(spec.get('halo_at',[0,0,0]))); h = bpy.context.active_object
h.data.materials.append(emis((255, 226, 150), 9.0, 'halo', lit=False))
cam = bpy.data.cameras.new('cam'); cam.lens = spec['cam'].get('lens', 40); co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
co.location = spec['cam']['loc']; co.rotation_mode = 'QUATERNION'
co.rotation_quaternion = (Vector(spec['cam']['look']) - Vector(spec['cam']['loc'])).to_track_quat('-Z', 'Y')
if LIT:   # key / rim / fill, placed relative to the camera so every panel is lit the same way
    cl = Vector(spec['cam']['loc']); lk = Vector(spec['cam']['look']); fw = (lk - cl).normalized(); rt = fw.cross(Vector((0, 0, 1))).normalized(); up = rt.cross(fw)
    def light(name, pos, energy, size, col):
        ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.size = size; ld.color = col
        lo = bpy.data.objects.new(name, ld); sc.collection.objects.link(lo); lo.location = pos; lo.rotation_mode = 'QUATERNION'; lo.rotation_quaternion = (lk - pos).to_track_quat('-Z', 'Y')
    D = (lk - cl).length
    light('key', cl + (-rt * 0.7 + up * 0.9) * D * 0.8 + fw * D * 0.2, 900 * (D / 7) ** 2, 3.0, (1.0, 0.95, 0.86))
    light('rim', lk + fw * D * 0.9 + up * D * 0.5 + rt * D * 0.3, 700 * (D / 7) ** 2, 3.5, (0.75, 0.85, 1.0))
    light('fill', cl + (rt * 0.9 - up * 0.3) * D * 0.7, 160 * (D / 7) ** 2, 4.0, (0.9, 0.9, 1.0))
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
