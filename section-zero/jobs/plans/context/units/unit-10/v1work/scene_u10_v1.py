"""Unit 10 storyboard v1 - real 3D panels rendered in Blender (Cycles CPU) from seeded data (gen_tree_u10.py).
Run: blender -b --disable-autoexec --python scene_u10_v1.py -- <shots.json> <outdir> [panel,panel,...]
Helpers (emissive tube shafts + cone heads, film fog glow, dark void) copied from units/unit-05/v4work/scene_u05_v4.py.
Hadi 2026-12-13 03:47: proper 3D geometry, no 2D fans, no planes/shaded areas, bending near local origins by equation."""
import bpy, sys, json, math, os
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
argv = sys.argv[sys.argv.index('--') + 1:]
SHOTS = json.load(open(argv[0])); OUT = argv[1]
ONLY = set(argv[2].split(',')) if len(argv) > 2 and argv[2] else None
D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(argv[0])), 'data_u10_v1.json')))
os.makedirs(OUT, exist_ok=True)
def hexrgb(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return [((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c] + [1]
MATS = {}
def emis(col, strength=3.0, alpha=1.0):
    key = (tuple(col), strength, alpha)
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new('m%d' % len(MATS)); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = col; e.inputs[1].default_value = strength
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    if alpha < 1:
        t = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = alpha
        nt.links.new(t.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
        m.blend_method = 'BLEND'
    else: nt.links.new(e.outputs[0], o.inputs[0])
    MATS[key] = m; return m
def tube(points, radius, mat):
    cu = bpy.data.curves.new('c', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = radius; cu.bevel_resolution = 4; cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); sp.points.add(len(points) - 1)
    for p, q in zip(sp.points, points): p.co = (q[0], q[1], q[2], 1)
    ob = bpy.data.objects.new('t', cu); bpy.context.collection.objects.link(ob); ob.data.materials.append(mat); return ob
def cone(base, tip, radius, mat):
    base, tip = Vector(base), Vector(tip); d = tip - base; L = d.length
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=radius, radius2=0, depth=L, location=(base + tip) / 2)
    ob = bpy.context.object; ob.rotation_mode = 'QUATERNION'; ob.rotation_quaternion = d.to_track_quat('Z', 'Y'); ob.data.materials.append(mat); return ob
def sphere(c, r, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=c, segments=32, ring_count=16); bpy.context.object.data.materials.append(mat); return bpy.context.object
def arrow(points, col, r=0.03, strength=1.0, head=None, alpha=1.0):
    m = emis(col, strength, alpha); pts = [Vector(p) for p in points]
    hl, hr = head or (r * 8, r * 3.0); end = pts[-1]; dirv = (pts[-1] - pts[-2]).normalized()
    cut = len(pts) - 1
    while cut > 0 and (end - pts[cut - 1]).length < hl: cut -= 1
    shaft = pts[:cut] + [end - dirv * hl * 0.9]
    if len(shaft) >= 2: tube(shaft, r, m)
    cone(end - dirv * hl, end, hr, m)
def halo(c, r, col, k):
    # soft 3D glow ball: emission-only VOLUME (brighter where the ray passes through more of the ball), no surface, no flat disc
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=c, segments=32, ring_count=16); ob = bpy.context.object
    m = bpy.data.materials.new('halo'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = col; e.inputs[1].default_value = k / r
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs['Volume'])
    ob.data.materials.append(m); return ob
def cube(c, s, col, strength):
    bpy.ops.mesh.primitive_cube_add(size=s, location=c); ob = bpy.context.object
    mod = ob.modifiers.new('b', 'BEVEL'); mod.width = s * 0.12; mod.segments = 4
    m = bpy.data.materials.new('cube'); m.use_nodes = True; b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = col; b.inputs['Roughness'].default_value = 0.35
    b.inputs['Emission Color'].default_value = col; b.inputs['Emission Strength'].default_value = strength * 0.25
    ob.data.materials.append(m); ob.rotation_euler = (math.radians(18), math.radians(-12), math.radians(32)); return ob
def setup(shot):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for c in list(bpy.data.curves): bpy.data.curves.remove(c)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.cycles.samples = shot.get('samples', 20); sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes.get('Background'); bg.inputs[0].default_value = (0.0035, 0.0045, 0.006, 1); bg.inputs[1].default_value = 1
    sc.use_nodes = True; nt = sc.node_tree; nt.nodes.clear()
    rl = nt.nodes.new('CompositorNodeRLayers'); g = nt.nodes.new('CompositorNodeGlare')
    g.glare_type = 'FOG_GLOW'; g.quality = 'HIGH'; g.threshold = shot.get('glow_thr', 0.5); g.size = shot.get('glow_size', 8); g.mix = 0.0
    comp = nt.nodes.new('CompositorNodeComposite'); nt.links.new(rl.outputs[0], g.inputs[0]); nt.links.new(g.outputs[0], comp.inputs[0])
    cam = bpy.data.cameras.new('cam'); cam.lens = shot.get('lens', 35); co = bpy.data.objects.new('cam', cam)
    bpy.context.collection.objects.link(co); sc.camera = co
    co.location = shot['eye']; f = (Vector(shot['target']) - Vector(shot['eye'])).normalized()
    u = Vector(shot.get('up', (0, 0, 1)))
    if abs(f.dot(u.normalized())) > 0.95: u = Vector((0, 1, 0))
    x = f.cross(u).normalized(); y = x.cross(f).normalized()
    co.rotation_mode = 'QUATERNION'; co.rotation_quaternion = Matrix((x, y, -f)).transposed().to_quaternion()
    cam.clip_start = 0.01; cam.clip_end = 1000
    return sc, co
def hermite(P0, m0, P1, m1, n=40):
    out = []
    for k in range(n + 1):
        t = k / n; h00 = 2*t**3 - 3*t**2 + 1; h10 = t**3 - 2*t**2 + t; h01 = -2*t**3 + 3*t**2; h11 = t**3 - t**2
        out.append(P0 * h00 + m0 * h10 + P1 * h01 + m1 * h11)
    return out
NODES = D['nodes']; N = Vector(D['N'])
def P(n): return Vector(NODES[n]['p'])
def chain(n):
    c = []
    while n: c.append(n); n = NODES[n]['parent']
    return c  # node -> ... -> G
def leafcurve(l):
    node = l['node']; par = NODES[node]['parent']; a = (P(node) - P(par)).normalized(); d = Vector(l['d']); R = l['R']
    return hermite(P(node), a * D['k0'] * R, P(node) + d * R, d * D['k1'] * R)
def build(shot):
    sc, cam = setup(shot); proj = {}
    def pj(name, v): proj[name] = list(world_to_camera_view(sc, cam, Vector(v)))
    kind = shot['kind']
    if kind == 'concept13':
        O = Vector((0, 0, 0)); sc13 = shot.get('L', 1.0)
        for c in D['concept13']:
            isb = c['name'] == 'boatness'; tip = O + Vector(c['d']) * c['L'] * sc13
            st = shot.get('hi_strength', 4.0) if isb else shot.get('strength', 1.2)
            col = hexrgb('#fff1c2') if isb and shot.get('boat_gold', True) else hexrgb(c['col'])
            arrow([O, tip], col, r=(0.05 if isb else 0.028) * sc13, strength=st, alpha=1.0 if isb else shot.get('alpha', 1.0))
            pj(c['name'], tip)
        sphere(O, 0.06 * sc13, emis(hexrgb('#fff3c4'), 12)); pj('origin', O)
    if kind == 'add':
        O = Vector((0, 0, 0)); b = Vector(shot['boat']); n = N * shot.get('ness_len', 0.5)
        arrow([O, b], hexrgb('#ffc46b'), r=0.035, strength=2.5); pj('boat', b)
        arrow([b, b + n], hexrgb('#7fe6e0'), r=0.03, strength=3.5); pj('ness', b + n * 0.6)
        arrow([O, b + n], hexrgb('#fff1c2'), r=0.045, strength=4.5); pj('boatness', b + n)
        sphere(O, 0.06, emis(hexrgb('#fff3c4'), 12)); pj('origin', O)
        for c in D['concept13']:
            if c['name'] == 'boatness': continue
            arrow([O, Vector(c['d']) * c['L']], hexrgb(c['col']), r=0.02, strength=0.35, alpha=0.5)
    if kind == 'tokens':
        for nm, c, col in (('boat', (-0.75, 0, 0), '#ffc46b'), ('ness', (0.75, 0, 0), '#7fe6e0')):
            cube(c, 0.9, hexrgb(col), shot.get('cube_strength', 0.9)); pj(nm, (c[0], c[1], c[2] - 0.75))
        bpy.ops.object.light_add(type='AREA', location=(-1.5, -3.0, 3.0)); L1 = bpy.context.object; L1.data.energy = 900; L1.data.size = 3
        L1.rotation_euler = (math.radians(50), 0, math.radians(-25))
        bpy.ops.object.light_add(type='AREA', location=(2.5, -1.0, -1.0)); L2 = bpy.context.object; L2.data.energy = 150; L2.data.size = 2
        L2.rotation_euler = (math.radians(100), 0, math.radians(60))
        # plus sign built from two short tubes
        m = emis(hexrgb('#fff3c4'), 3); tube([(-0.12, 0, 0), (0.12, 0, 0)], 0.025, m); tube([(0, 0, -0.12), (0, 0, 0.12)], 0.025, m)
        for c in D['concept13']:
            arrow([Vector((0, 3, 0)), Vector((0, 3, 0)) + Vector(c['d']) * c['L'] * 1.2], hexrgb(c['col']), r=0.02, strength=0.25, alpha=0.45)
    if kind == 'tree':
        show = set(shot.get('show', NODES.keys())); hi = set(shot.get('hi', [])); dim = shot.get('dim', 0.6); dal = shot.get('dim_alpha', 0.7)
        hipath = set(chain('inventions')) if shot.get('boatpath') else set()
        HI = hexrgb(shot.get('hi_col', '#fff1c2'))
        # stems (node <- parent), radius by number of leaves underneath
        def nleaves(n): return sum(1 for l in D['leaves'] if n in chain(l['node']))
        for n, v in NODES.items():
            if not v['parent'] or n not in show: continue
            on = n in hipath
            arrowless = [P(v['parent']), P(n)]
            r = 0.02 + 0.006 * math.sqrt(nleaves(n)) * shot.get('stem_scale', 1.0)
            tube(arrowless, r * (1.3 if on else 1.0), emis(HI if on else hexrgb(v['col']), shot.get('hi_strength', 4.0) if on else dim * 1.3, 1.0 if on else dal))
        cnt = 0
        for l in D['leaves']:
            if l['node'] not in show or l['name'] in shot.get('hide', []): continue
            on = l['name'] in hi or (shot.get('boatpath') and l['name'] == 'boat')
            pts = leafcurve(l)
            arrow(pts, HI if on else hexrgb(l['col']), r=0.03 if on else shot.get('r', 0.022), strength=shot.get('hi_strength', 4.0) if on else dim,
                  alpha=1.0 if on else dal); cnt += 1
            pj(l['name'], pts[-1])
        proj['_leaves_drawn'] = cnt
        for n in shot.get('phantoms', []):
            sphere(P(n), shot.get('ph_r', 0.09), emis(hexrgb('#fff3c4'), 10)); pj('node_' + n, P(n))
        for n in shot.get('halos', []):
            halo(P(n), shot.get('halo_r', 0.8), hexrgb(NODES[n].get('col', '#fff3c4')), shot.get('halo_k', 0.07)); pj('node_' + n, P(n))
        sphere(P('G'), shot.get('g_r', 0.12), emis(hexrgb('#fffbe8'), shot.get('g_strength', 14))); pj('node_G', P('G'))
        for f in shot.get('ghosts', []):
            for n in ('ideas', 'inventions', 'nature', 'people', 'places', 'actions', 'time', 'feelings'):
                par = NODES[n]['parent']; q = P(par).lerp(P(n), f)
                sphere(q, 0.07, emis(hexrgb('#fff3c4'), 6, 0.8))
        for nm in shot.get('ness', []):
            l = next(x for x in D['leaves'] if x['name'] == nm); tip = Vector(l['tip']); L = shot.get('ness_len', 0.45)
            arrow([tip, tip + N * L], hexrgb('#5fe0d6'), r=shot.get('ness_r', 0.022), strength=shot.get('ness_strength', 2.2)); pj('ness_' + nm, tip + N * L)
        for n, L in shot.get('ness_nodes', []):
            b = P(n); arrow([b, b + N * L], hexrgb('#8ff5ec'), r=shot.get('ness_r', 0.022) * 1.6, strength=2.6); pj('nessnode_' + n, b + N * L)
        if shot.get('ness_center'):
            nc = shot['ness_center']; base = P('G') + Vector(nc.get('offset', (0, 0, 0)))
            for k, (dx, dy, L) in enumerate(nc['arrows']):
                b = base + Vector((dx, dy, 0)); arrow([b, b + N * L], hexrgb('#5fe0d6'), r=nc.get('r', 0.06), strength=nc.get('strength', 2.0), head=(nc.get('hl', 0.5), nc.get('hr', 0.16)))
                pj('ness_c%d' % k, b + N * L)
        if shot.get('straight'):
            b = next(x for x in D['leaves'] if x['name'] == 'boat'); tip = Vector(b['tip'])
            m = emis(hexrgb('#ffffff'), 2.0, 0.55); n = 40
            for k in range(0, n, 2): tube([P('G').lerp(tip, k / n), P('G').lerp(tip, (k + 1) / n)], 0.012, m)
            pj('straight_mid', P('G').lerp(tip, 0.55))
    sc.render.filepath = os.path.join(OUT, 'p%02d.png' % shot['panel'])
    bpy.ops.render.render(write_still=True)
    json.dump(proj, open(os.path.join(OUT, 'p%02d.proj.json' % shot['panel']), 'w'))
for shot in SHOTS:
    if ONLY and str(shot['panel']) not in ONLY: continue
    build(shot); print('RENDERED', shot['panel'], flush=True)
