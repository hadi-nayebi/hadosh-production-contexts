"""Unit 6 v5 (row 53008 + 53609/53649/53689/53729, Hadi 2026-12-14 14:26).
Every panel view:local: concept/axis arrows STRAIGHT, starting AT the local origin
(no bend, no offset); faded grey XY ground grid (z=0, emission falloff^2, no sharp
edge); palette from palette_v5.json (concept r=0.03, axis 0.4r, grid 0.12r);
ghosted local-origin marker (translucent warm core, U5 P114/P141 look);
wire-diagram boats (never ceramic inside the computer); slot device A (glass
reel machine, placeholder for Hadi's A-H pick) on the right third.
Run via tools/render_slot.sh: blender -b --disable-autoexec --factory-startup
  -P blender_u06_v5.py -- <spec.json> <out.png> <tips.json>
spec: {arrows:[{name,dir,len,col,w,alpha,from}], extra:[{from,to,col,w,dashed,head,double}],
       boxes, cylinders, spheres, wire:[{lines:[[[x,y,z],[x,y,z]],...],col,w}],
       grid:{radius,step}, marker:bool, halo_r, cam:{loc,look,lens}, samples}
Writes tips px + _origin + _device_bbox/_arrow_bbox when spec names them."""
import bpy, sys, json, math
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]
spec = json.load(open(argv[0])); OUT, TIPS = argv[1], argv[2]
W, H = spec.get('res', [1280, 720])
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = spec.get('engine', 'CYCLES')
if sc.render.engine == 'CYCLES':
    sc.cycles.device = 'CPU'; sc.cycles.samples = spec.get('samples', 4); sc.cycles.max_bounces = 2; sc.cycles.use_denoising = False
try: sc.cycles.use_denoising = True
except Exception: pass
sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.resolution_percentage = 100
sc.view_settings.view_transform = 'Standard'
world = bpy.data.worlds.new('void'); sc.world = world; world.use_nodes = True
bg = world.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.006, 0.009, 0.014, 1)

def srgb2lin(c):
    c = c / 255; return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def mat(col, strength, name, lit=True, alpha=1.0, rough=0.32):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    lc = (*[srgb2lin(c) for c in col], 1)
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    if not lit:
        e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = lc
        e.inputs[1].default_value = strength; nt.links.new(e.outputs[0], o.inputs[0]); return m
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value = lc
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = 0.15
    b.inputs['Coat Weight'].default_value = 0.35
    b.inputs['Emission Color'].default_value = lc
    b.inputs['Emission Strength'].default_value = strength
    b.inputs['Alpha'].default_value = alpha
    if alpha < 1:
        try: m.surface_render_method = 'BLENDED'
        except Exception: pass
    nt.links.new(b.outputs[0], o.inputs[0]); return m

def tube(p0, p1, w, material, name, bev=5):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = w; cu.bevel_resolution = bev; cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); sp.points.add(1)
    sp.points[0].co = (*p0, 1); sp.points[1].co = (*p1, 1)
    ob = bpy.data.objects.new(name, cu); ob.data.materials.append(material)
    sc.collection.objects.link(ob); return ob

def cone(tip, d, r, h, material, name):
    d = Vector(d).normalized(); base = Vector(tip) - d * h
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=r, radius2=0, depth=h,
                                    location=base + d * h / 2)
    ob = bpy.context.active_object; ob.name = name; ob.rotation_mode = 'QUATERNION'
    ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
    ob.data.materials.append(material)
    try: bpy.ops.object.shade_smooth()
    except Exception: pass
    return ob

tips = {}
# faded XY ground grid (53649): segments, emission ~ falloff^2, monotonic, no edge
g = spec.get('grid')
if g:
    R, step = g.get('radius', 3.2), g.get('step', 0.4)
    gc = g.get('col', [107, 112, 127]); gw = g.get('w', 0.0035)
    n = int(R / step)
    for i in range(-n, n + 1):
        for horiz in (0, 1):
            for s in range(-n, n):
                a, b, c = s * step, (s + 1) * step, i * step
                gcx, gcy, gcz = g.get('centre', [0, 0, 0])
                p0 = (gcx + a, gcy + c, gcz) if horiz else (gcx + c, gcy + a, gcz)
                p1 = (gcx + b, gcy + c, gcz) if horiz else (gcx + c, gcy + b, gcz)
                dist = ((Vector(p0) + Vector(p1)) / 2 - Vector(g.get('centre', [0, 0, 0]))).length
                f = max(0.0, 1 - dist / R)
                if f <= 0.02: continue
                tube(p0, p1, gw, mat(gc, 0.55 * f * f, 'grid', lit=False), 'grid', bev=1)

for i, a in enumerate(spec['arrows']):  # STRAIGHT from origin (53609)
    material = mat(a['col'], 0.33 * a.get('alpha', 1.0), f"m{i}")
    O = Vector(a.get('from', [0, 0, 0])); d = Vector(a['dir']).normalized()
    T = O + d * a['len']; head = a.get('head', 0.19)
    tube(tuple(O), tuple(T - d * head), a.get('w', 0.03), material, f"a{i}")
    cone(T, d, a.get('w', 0.03) * 3.0, head, material, f"h{i}")
    tips[a['name']] = list(T)

for j, x in enumerate(spec.get('extra', [])):
    material = mat(x['col'], 0.4, f"x{j}")
    A, B = Vector(x['from']), Vector(x['to']); d = (B - A).normalized(); hd = x.get('head', 0)
    if x.get('dashed'):
        L = (B - A).length; seg, gap, t = 0.09, 0.07, 0.0
        while t < L - hd:
            tube(tuple(A + d * t), tuple(A + d * min(t + seg, L - hd)), x.get('w', 0.008), material, f"x{j}")
            t += seg + gap
    else:
        tube(tuple(A), tuple(B - d * hd), x.get('w', 0.012), material, f"x{j}")
    if hd: cone(B, d, x.get('w', 0.012) * 2.6, hd, material, f"xh{j}")
    if x.get('double') and hd: cone(A, -d, x.get('w', 0.012) * 2.6, hd, material, f"xh2{j}")
    tips[x.get('name', f'extra{j}')] = list(B)

for j, wset in enumerate(spec.get('wire', [])):  # wire-diagram boats (C8)
    material = mat(wset.get('col', [150, 220, 235]), 0.5, f"wire{j}")
    for p0, p1 in wset['lines']:
        tube(tuple(p0), tuple(p1), wset.get('w', 0.008), material, f"wire{j}", bev=2)
    tips[wset.get('name', f'wire{j}')] = wset.get('label_at', wset['lines'][0][0])

for j, b in enumerate(spec.get('boxes', [])):
    bpy.ops.mesh.primitive_cube_add(location=b['loc']); ob = bpy.context.active_object
    ob.name = f"box{j}"; ob.dimensions = b['size']
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bev = ob.modifiers.new('bev', 'BEVEL'); bev.width = b.get('bevel', 0.05); bev.segments = 4
    ob.data.materials.append(mat(b['col'], b.get('glow', 0.08), f"boxm{j}", alpha=b.get('alpha', 1.0)))
    tips[b.get('name', f'box{j}')] = list(b['loc'])

for j, c in enumerate(spec.get('cylinders', [])):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=c['r'], depth=c['len'],
                                        location=c['loc'], rotation=(0, math.radians(90), 0))
    ob = bpy.context.active_object; ob.name = f"cyl{j}"
    ob.data.materials.append(mat(c['col'], c.get('glow', 0.06), f"cylm{j}",
                                 alpha=c.get('alpha', 1.0), rough=0.08))
    try: bpy.ops.object.shade_smooth()
    except Exception: pass
    tips[c.get('name', f'cyl{j}')] = list(c['loc'])

for j, sp in enumerate(spec.get('spheres', [])):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=sp['r'], location=sp['loc'])
    ob = bpy.context.active_object; ob.name = f"sph{j}"
    ob.data.materials.append(mat(sp['col'], sp.get('glow', 0.3), f"sphm{j}"))
    tips[sp.get('name', f'sph{j}')] = list(sp['loc'])

if spec.get('marker', True):  # ghosted local-origin marker (C2): translucent warm core + soft shell
    at = tuple(spec.get('marker_at', [0, 0, 0]))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.075, location=at)
    h = bpy.context.active_object
    h.data.materials.append(mat((255, 226, 150), 1.6, 'marker-core', lit=False))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.13, location=at)
    s = bpy.context.active_object
    s.data.materials.append(mat((255, 214, 140), 0.35, 'marker-shell', alpha=0.18))

cam = bpy.data.cameras.new('cam'); cam.lens = spec['cam'].get('lens', 42)
co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
co.location = spec['cam']['loc']; co.rotation_mode = 'QUATERNION'
co.rotation_quaternion = (Vector(spec['cam']['look']) - Vector(spec['cam']['loc'])).to_track_quat('-Z', 'Y')
cl = Vector(spec['cam']['loc']); lk = Vector(spec['cam']['look'])
fw = (lk - cl).normalized(); rt = fw.cross(Vector((0, 0, 1))).normalized(); up = rt.cross(fw)
def light(name, pos, energy, size, col):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.size = size; ld.color = col
    lo = bpy.data.objects.new(name, ld); sc.collection.objects.link(lo); lo.location = pos
    lo.rotation_mode = 'QUATERNION'; lo.rotation_quaternion = (lk - pos).to_track_quat('-Z', 'Y')
D = (lk - cl).length
light('key', cl + (-rt * 0.7 + up * 0.9) * D * 0.8 + fw * D * 0.2, 900 * (D / 7) ** 2, 3.0, (1.0, 0.95, 0.86))
light('rim', lk + fw * D * 0.9 + up * D * 0.5 + rt * D * 0.3, 700 * (D / 7) ** 2, 3.5, (0.75, 0.85, 1.0))
light('fill', cl + (rt * 0.9 - up * 0.3) * D * 0.7, 160 * (D / 7) ** 2, 4.0, (0.9, 0.9, 1.0))
bpy.context.view_layer.update()
sc.use_nodes = True; nt = sc.node_tree; nt.nodes.clear()
rl = nt.nodes.new('CompositorNodeRLayers'); gl = nt.nodes.new('CompositorNodeGlare')
gl.glare_type = 'FOG_GLOW'; gl.quality = 'MEDIUM'; gl.size = 7; gl.threshold = 0.9; gl.mix = 0.0
cp = nt.nodes.new('CompositorNodeComposite')
nt.links.new(rl.outputs['Image'], gl.inputs['Image']); nt.links.new(gl.outputs['Image'], cp.inputs['Image'])
sc.render.filepath = OUT; sc.render.image_settings.file_format = 'PNG'
bpy.ops.render.render(write_still=True)
from bpy_extras.object_utils import world_to_camera_view
px = {k: [round(world_to_camera_view(sc, co, Vector(v)).x * W, 1),
          round((1 - world_to_camera_view(sc, co, Vector(v)).y) * H, 1)] for k, v in tips.items()}
v = world_to_camera_view(sc, co, Vector(spec.get('marker_at', [0, 0, 0])))
px['_origin'] = [round(v.x * W, 1), round((1 - v.y) * H, 1)]
json.dump(px, open(TIPS, 'w'), indent=0)
print('RENDERED', OUT)
