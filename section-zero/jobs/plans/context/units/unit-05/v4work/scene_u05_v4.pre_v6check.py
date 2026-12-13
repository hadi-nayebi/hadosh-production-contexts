"""Unit 5 storyboard v4 — real 3D panels rendered in Blender (Cycles CPU) from seeded data.
Run: blender -b --disable-autoexec --python scene_u05_v4.py -- <shots.json> <outdir> [panel,panel,...]

Hadi review 2026-12-13 03:47 EST: no 2D fans, no flat planes/shaded areas, arrows are proper 3D geometry
(tube shafts + cone heads, emissive, film glow), local-space bending defined by equations near the local origin,
style = film P10-P12 (dark void, glowing coloured arrows, soft halo at origin).

DATA (data_u05_v4.json, documented there): 13 boat words, (size, history) read from the B033 photograph
(J0065-snapshot-6322.webp, origin px (603,343)), speed = seeded/assigned values; colours = film b052 palette.
World axes: size -> +X, history -> +Y, speed -> +Z (tray plane = XY, speed stands up out of it).

BEND EQUATION (P17, local origin O_l, shared axis a, unit direction d_i, length R):
  stem  s in [-L,0]:  p_i(s) = O_l + s*a + delta_i * (1 + s/L)^0 ... (stems parallel, lateral offset delta_i = eps*perp(d_i))
  bend  t in [0,1]:   cubic Hermite  p_i(t) = h00(t) P0 + h10(t) m0 a + h01(t) P1 + h11(t) m1 d_i
          P0 = O_l + delta_i, P1 = O_l + R d_i, m0 = k0 R (k0=0.35), m1 = k1 R (k1=0.9)
          h00=2t^3-3t^2+1, h10=t^3-2t^2+t, h01=-2t^3+3t^2, h11=t^3-t^2
  -> tangent a at the local origin (continuous with the shared stem), tangent d_i at the tip; with k0 small the
     curvature is concentrated right after the local origin, so arrows run together and split only near it.
STRAIGHT (P13-P16, P21-P25): far origin F = T0 - D*a; arrow i = straight segment F -> T0 + R*d_i (real geometry;
  the head-on film view P10-P12 is the same set seen down the axis).
"""
import bpy, sys, json, math, os
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

argv = sys.argv[sys.argv.index('--') + 1:]
SHOTS = json.load(open(argv[0])); OUT = argv[1]
ONLY = set(argv[2].split(',')) if len(argv) > 2 and argv[2] else None
DATA = json.load(open(os.path.join(os.path.dirname(argv[0]), 'data_u05_v4.json')))
os.makedirs(OUT, exist_ok=True)

def hexrgb(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return [((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c] + [1]

MATS = {}
def emis(col, strength=3.0, alpha=1.0):
    key = (tuple(col), strength, alpha)
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new('m%d' % len(MATS)); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = col; e.inputs[1].default_value = strength
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    if alpha < 1:
        t = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
        mx.inputs[0].default_value = alpha
        nt.links.new(t.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    else:
        nt.links.new(e.outputs[0], o.inputs[0])
    MATS[key] = m; return m

def tube(points, radius, mat):
    cu = bpy.data.curves.new('c', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = radius; cu.bevel_resolution = 4
    cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); sp.points.add(len(points) - 1)
    for p, q in zip(sp.points, points): p.co = (q[0], q[1], q[2], 1)
    ob = bpy.data.objects.new('t', cu); bpy.context.collection.objects.link(ob); ob.data.materials.append(mat); return ob

def cone(base, tip, radius, mat):
    base, tip = Vector(base), Vector(tip); d = tip - base; L = d.length
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=radius, radius2=0, depth=L, location=(base + tip) / 2)
    ob = bpy.context.object; ob.rotation_mode = 'QUATERNION'; ob.rotation_quaternion = d.to_track_quat('Z', 'Y')
    ob.data.materials.append(mat); return ob

def sphere(c, r, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=c, segments=24, ring_count=12)
    bpy.context.object.data.materials.append(mat); return bpy.context.object

def arrow(points, col, r=0.014, strength=1.0, head=None, alpha=1.0):
    """points: polyline (3D). head: (length, radius) of the cone at the last point."""
    m = emis(col, strength, alpha)
    pts = [Vector(p) for p in points]
    hl, hr = head or (r * 9, r * 3.2)
    end = pts[-1]; dirv = (pts[-1] - pts[-2]).normalized()
    # trim shaft so the cone sits on it
    acc = 0; cut = len(pts) - 1
    while cut > 0 and (end - pts[cut - 1]).length < hl: cut -= 1
    shaft = pts[:cut] + [end - dirv * hl * 0.9]
    if len(shaft) >= 2: tube(shaft, r, m)
    cone(end - dirv * hl, end, hr, m)

def plane_img(path, center, w, h, rot, strength=1.0, alpha=1.0):
    bpy.ops.mesh.primitive_plane_add(size=1, location=center)
    ob = bpy.context.object; ob.scale = (w, h, 1); ob.rotation_euler = rot
    m = bpy.data.materials.new('img'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(path)
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value = strength
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(tx.outputs[0], e.inputs[0])
    if alpha < 1:
        t = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = alpha
        nt.links.new(t.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    else: nt.links.new(e.outputs[0], o.inputs[0])
    ob.data.materials.append(m); return ob

def setup(shot):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for c in list(bpy.data.curves): bpy.data.curves.remove(c)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.cycles.samples = shot.get('samples', 48); sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720; sc.render.film_transparent = False
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes.get('Background'); bg.inputs[0].default_value = (0.0035, 0.0045, 0.006, 1); bg.inputs[1].default_value = 1
    # compositor: soft film glow
    sc.use_nodes = True; nt = sc.node_tree; nt.nodes.clear()
    rl = nt.nodes.new('CompositorNodeRLayers'); g = nt.nodes.new('CompositorNodeGlare')
    g.glare_type = 'FOG_GLOW'; g.quality = 'HIGH'; g.threshold = shot.get('glow_thr', 0.5); g.size = shot.get('glow_size', 8); g.mix = shot.get('glow_mix', 0.0)
    comp = nt.nodes.new('CompositorNodeComposite')
    nt.links.new(rl.outputs[0], g.inputs[0]); nt.links.new(g.outputs[0], comp.inputs[0])
    # camera
    cam = bpy.data.cameras.new('cam'); cam.lens = shot.get('lens', 50); co = bpy.data.objects.new('cam', cam)
    bpy.context.collection.objects.link(co); sc.camera = co
    co.location = shot['eye']; f = (Vector(shot['target']) - Vector(shot['eye'])).normalized()
    u = Vector(shot.get('up', (0, 0, 1)))
    if abs(f.dot(u.normalized())) > 0.9: u = Vector((0, 1, 0))
    x = f.cross(u).normalized(); y = x.cross(f).normalized()
    M = Matrix((x, y, -f)).transposed()
    co.rotation_mode = 'QUATERNION'; co.rotation_quaternion = M.to_quaternion()
    if shot.get('roll'): co.rotation_quaternion = co.rotation_quaternion @ Matrix.Rotation(math.radians(shot['roll']), 4, 'Z').to_quaternion()
    cam.clip_end = 1000
    return sc, co

W = DATA['words']
def vec(wd, speed_on=True, zscale=1.0):
    s = DATA['scale']
    return Vector((wd['size'] * s, wd['history'] * s, (wd['speed'] * s * zscale) if speed_on else 0))

def hermite(P0, m0, P1, m1, n=40):
    out = []
    for k in range(n + 1):
        t = k / n; h00 = 2*t**3 - 3*t**2 + 1; h10 = t**3 - 2*t**2 + t; h01 = -2*t**3 + 3*t**2; h11 = t**3 - t**2
        out.append(P0 * h00 + m0 * h10 + P1 * h01 + m1 * h11)
    return out

def build(shot):
    sc, cam = setup(shot); kind = shot['kind']; proj = {}
    O = Vector(shot.get('origin', (0, 0, 0)))
    if shot.get('photo'):
        ph = shot['photo']; plane_img(ph['path'], ph['center'], ph['w'], ph['h'], ph.get('rot', (0, 0, 0)), ph.get('strength', 1.0), ph.get('alpha', 1.0))
    if shot.get('axes'):
        for ax in shot['axes']:
            a = Vector(ax['from']); b = Vector(ax['to'])
            arrow([a, b], hexrgb(ax.get('col', '#f4f1e6')), r=ax.get('r', 0.012), strength=ax.get('strength', 2.2), head=ax.get('head'))
            proj['axis-' + ax['name']] = list(world_to_camera_view(sc, cam, b + (b - a).normalized() * 0.15))[:2]
    if kind in ('fan', 'speed'):   # local arrows from one origin O (flat or with speed)
        zs = shot.get('zscale', 1.0); flat = kind == 'fan'
        for wd in W:
            v = vec(wd, not flat, zs); tip = O + v
            st = shot.get('dim', {}).get(wd['name'], shot.get('strength', 1.0))
            arrow([O, tip], hexrgb(wd['col']), r=shot.get('r', 0.014), strength=st)
            proj[wd['name']] = list(world_to_camera_view(sc, cam, tip))[:2]
            if shot.get('ghost') and not flat and abs(v.z) > 0.05:   # faint flat position = where it was before speed
                g = O + vec(wd, False); arrow([O, g], hexrgb(wd['col']), r=0.008, strength=0.5, alpha=0.6)
                # faint vertical link from the flat tip to the lifted tip
                n = 14
                for k in range(n):
                    if k % 2: continue
                    p0 = g.lerp(tip, k / n); p1 = g.lerp(tip, (k + 1) / n); tube([p0, p1], 0.004, emis(hexrgb(wd['col']), 0.8))
        sphere(O, shot.get('core', 0.05), emis(hexrgb('#fff3c4'), 12))
    if kind == 'straight':   # far origin F, arrows straight to tips around T0 (local ball seen from far)
        a = Vector(shot['axis']).normalized(); T0 = Vector(shot.get('T0', (0, 0, 0))); D = shot['D']; R = shot['R']
        F = T0 - a * D
        for wd in W:
            d = vec(wd).normalized(); tip = T0 + d * R * vec(wd).length / DATA['scale']
            st = shot.get('dim', {}).get(wd['name'], shot.get('strength', 1.0))
            arrow([F, tip], hexrgb(wd['col']), r=shot.get('r', 0.014), strength=st, head=shot.get('head'))
            proj[wd['name']] = list(world_to_camera_view(sc, cam, tip))[:2]
        if shot.get('average'):
            avg = sum((vec(w).normalized() * vec(w).length / DATA['scale'] for w in W), Vector()) / len(W)
            tip = T0 + avg * R
            av = shot['average']
            arrow([F, tip], hexrgb(av.get('col', '#fff6dc')), r=av.get('r', 0.05), strength=av.get('strength', 6), head=av.get('head'))
            proj['average'] = list(world_to_camera_view(sc, cam, tip))[:2]
        sphere(F, shot.get('core', 0.12), emis(hexrgb('#fff3c4'), 14))
        proj['far_origin'] = list(world_to_camera_view(sc, cam, F))[:2]
    if kind == 'bend':
        a = Vector(shot['axis']).normalized(); L = shot['L']; R = shot['R']; eps = shot.get('eps', 0.025)
        k0, k1 = shot.get('k0', 0.35), shot.get('k1', 0.9)
        for wd in W:
            d = vec(wd).normalized(); perp = (d - a * d.dot(a)); perp = perp.normalized() if perp.length > 1e-6 else Vector((0, 0, 0))
            delta = perp * eps
            stem = [O - a * L + delta, O + delta]
            bend = hermite(O + delta, a * k0 * R, O + d * R, d * k1 * R)
            arrow(stem + bend[1:], hexrgb(wd['col']), r=shot.get('r', 0.014), strength=shot.get('strength', 1.0))
            proj[wd['name']] = list(world_to_camera_view(sc, cam, O + d * R))[:2]
        sphere(O, shot.get('core', 0.05), emis(hexrgb('#fff3c4'), 12))
        proj['local_origin'] = list(world_to_camera_view(sc, cam, O))[:2]
    sc.render.filepath = os.path.join(OUT, 'p%02d.png' % shot['panel'])
    bpy.ops.render.render(write_still=True)
    json.dump(proj, open(os.path.join(OUT, 'p%02d.proj.json' % shot['panel']), 'w'))

for shot in SHOTS:
    if ONLY and str(shot['panel']) not in ONLY: continue
    build(shot); print('RENDERED', shot['panel'], flush=True)
