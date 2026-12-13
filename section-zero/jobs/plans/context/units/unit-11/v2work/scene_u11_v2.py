"""Unit 11 storyboard v1 - real 3D panels rendered in Blender (Cycles CPU) from seeded data (gen_data_u11.py).
Run: blender -b --disable-autoexec --python scene_u11_v1.py -- <shots.json> <outdir> [panel,...]
Helpers (emissive tube shafts + cone heads, fog glow, dark void, Hermite local-origin bends) copied from units/unit-10/v1work/scene_u10_v1.py.
Layout (Hadi 03:59): token-space map on the left of frame; words with their own arrows on the right, summed head to tail.
Hadi 03:47: proper 3D geometry, no 2D fans, no planes/shaded areas."""
import bpy, sys, json, math, os, random
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
argv = sys.argv[sys.argv.index('--') + 1:]
SHOTS = json.load(open(argv[0])); OUT = argv[1]
ONLY = set(argv[2].split(',')) if len(argv) > 2 and argv[2] else None
D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(argv[0])), 'data_u11_v2.json')))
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
def cube(c, s, col, strength):
    bpy.ops.mesh.primitive_cube_add(size=s, location=c); ob = bpy.context.object
    mod = ob.modifiers.new('b', 'BEVEL'); mod.width = s * 0.12; mod.segments = 4
    ob.data.materials.append(emis(col, strength)); return ob
def setup(shot):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for c in list(bpy.data.curves): bpy.data.curves.remove(c)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.cycles.samples = shot.get('samples', 20); sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0; sc.cycles.use_adaptive_sampling = True  # emission-only scene: no bounces, no OIDN (machine is CPU-starved)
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
    return c
def leafcurve(l):
    node = l['node']; par = NODES[node]['parent']; a = (P(node) - P(par)).normalized(); d = Vector(l['d']); R = l['R']
    if l['name'] == 'house': d = Vector((d.x, d.y * 0.30, d.z)).normalized()  # v2: was (0.51,0.82,0.25) mostly away from camera = dot in P5 (fresh_check_v3)
    return hermite(P(node), a * D['k0'] * R, P(node) + d * R, d * D['k1'] * R)
GOLD = '#ffaa1e'  # v2: saturated gold (v1 #fff1c2 at strength 2.6+ blew out to white; fresh_check_v3)
def build(shot):
    sc, cam = setup(shot); proj = {}
    def pj(name, v): proj[name] = list(world_to_camera_view(sc, cam, Vector(v)))
    # camera basis for right-side (screen-anchored) objects
    eye = Vector(shot['eye']); f = (Vector(shot['target']) - eye).normalized(); u = Vector((0, 0, 1))
    xa = f.cross(u).normalized(); ya = xa.cross(f).normalized(); th = math.tan(math.atan(18 / shot.get('lens', 35)))
    def S(uu, vv, depth=12.0, dz=0.0):
        return eye + f * (depth + dz) + xa * ((uu - 0.5) * 2 * depth * th) + ya * ((vv - 0.5) * 2 * depth * th * 9 / 16)
    def V2(du, dv, dd=0.0, depth=12.0):  # screen-space displacement as a 3D vector
        return xa * (du * 2 * depth * th) + ya * (dv * 2 * depth * th * 9 / 16) + f * dd
    # ---------------- map (left) ----------------
    mp = shot.get('map', {})
    if mp is not None:
        hi = set(mp.get('hi', [])); hifam = set(mp.get('hifam', [])); dim = mp.get('dim', 0.7); dal = mp.get('dim_alpha', 0.85)
        HI = hexrgb(mp.get('hi_col', GOLD))
        def nleaves(n): return sum(1 for l in D['leaves'] if n in chain(l['node']))
        for n, v in NODES.items():
            if not v['parent']: continue
            on = n in hifam
            r = 0.02 + 0.006 * math.sqrt(nleaves(n))
            tube([P(v['parent']), P(n)], r * (1.25 if on else 1.0), emis(hexrgb(v['col']), 2.6 if on else dim * 1.3, 1.0 if on else dal))
        for l in D['leaves']:
            on = l['name'] in hi; fam = l['node'] in hifam
            pts = leafcurve(l)
            arrow(pts, HI if on else hexrgb(l['col']), r=0.034 if on else 0.022,
                  strength=mp.get('hi_strength', 2.6) if on else (dim * 2.2 if fam else dim), alpha=1.0 if (on or fam) else dal)
            pj('leaf_' + l['name'], pts[-1])
        for n in NODES:
            if n == 'G': continue
            on = n in hifam
            sphere(P(n), 0.13 if on else 0.09, emis(hexrgb('#fff3c4'), 12 if on else 6)); pj('node_' + n, P(n))
            # no halo disc (Hadi 03:47: no shaded areas)
        sphere(P('G'), 0.12, emis(hexrgb('#fffbe8'), 14)); pj('node_G', P('G'))
    # ---------------- right side ----------------
    for it in shot.get('right', []):
        k = it['kind']; dep = it.get('depth', 12.0)
        if k == 'chain':
            o = S(it['u'], it['v'], dep); cur = o; sc_ = it.get('scale', 0.11); words = it['words']
            rng = random.Random(it.get('seed', 7))
            for i, w in enumerate(words):
                raw = D['phrase'].get(w) or [rng.gauss(0, 1) for _ in range(3)]
                du = sc_ * (0.55 + 0.35 * abs(raw[0])); dv = sc_ * 0.55 * raw[1] * it.get('vamp', 1.0); dd = 0.6 * raw[2]
                vec = V2(du, dv, dd, dep)
                sw = i in it.get('swap', [])
                col = it.get('swap_col', '#ff8a5c') if sw else it.get('cols', ['#9dc0ff', '#ffc46b', '#8fe39a', '#c9a8ff', '#7fe6e0', '#ffa78a', '#ffd27a'])[i % len(it.get('cols', [0]*7))]
                arrow([cur, cur + vec], hexrgb(col), r=it.get('r', 0.035), strength=it.get('strength', 2.0) * (2.6 if sw else 1.0), alpha=it.get('alpha', 1.0))
                pj('%s_w%d' % (it.get('id', 'c'), i), cur + vec * 0.5)
                cur = cur + vec
            if it.get('total', True):
                arrow([o, cur], hexrgb(it.get('total_col', GOLD)), r=it.get('r', 0.035) * 1.35, strength=min(it.get('total_strength', 1.5), 1.9), alpha=it.get('alpha', 1.0))
                pj('%s_total' % it.get('id', 'c'), cur); pj('%s_start' % it.get('id', 'c'), o)
            if it.get('ghost'):
                g = Vector(it['ghost']); arrow([o, o + V2(g[0], g[1], 0, dep)], hexrgb(GOLD), r=0.03, strength=1.2, alpha=0.35)
            if it.get('link'):
                l = next(x for x in D['leaves'] if x['name'] == it['link']); tip = Vector(l['tip'])
                m = emis(hexrgb(GOLD), 1.6, 0.85); n = 30
                for j in range(0, n, 2): tube([cur.lerp(tip, j / n), cur.lerp(tip, (j + 1) / n)], 0.018, m)
        if k == 'add':
            o = S(it['u'], it['v'], dep); a = V2(0.16, 0.02, 0, dep); b = V2(0.05, 0.12, 0.4, dep)
            arrow([o, o + a], hexrgb('#ffc46b'), r=0.04, strength=2.6); pj('add_boat', o + a * 0.5)
            arrow([o + a, o + a + b], hexrgb('#5fe0d6'), r=0.035, strength=3.2); pj('add_ness', o + a + b * 0.5)
            arrow([o, o + a + b], hexrgb(GOLD), r=0.05, strength=1.9); pj('add_boatness', o + a + b)
            sphere(o, 0.06, emis(hexrgb('#fff3c4'), 12))
        if k == 'swarm':
            rng = random.Random(it.get('seed', 11))
            for j in range(it.get('n', 120)):
                o = S(rng.uniform(*it['urange']), rng.uniform(*it['vrange']), dep, rng.uniform(-it.get('dspread', 3), it.get('dspread', 3))); cur = o
                for i in range(rng.randint(2, 4)):
                    vec = V2(rng.uniform(0.01, 0.035), rng.uniform(-0.02, 0.02), rng.uniform(-0.3, 0.3), dep)
                    arrow([cur, cur + vec], hexrgb(rng.choice(['#9dc0ff', '#ffc46b', '#8fe39a', '#c9a8ff', '#7fe6e0'])), r=0.012, strength=rng.uniform(0.8, 2.4), alpha=0.85)
                    cur = cur + vec
                arrow([o, cur], hexrgb(GOLD), r=0.016, strength=rng.uniform(1.2, 2.0))
        if k == 'nest':  # paragraphs -> chapters -> book: totals of totals, thicker each level
            o = S(it['u'], it['v'], dep); rng = random.Random(it.get('seed', 5)); cur = o
            for c in range(it.get('chapters', 3)):
                co = cur
                for p in range(3):
                    po = cur
                    for s in range(3):
                        vec = V2(rng.uniform(0.006, 0.011), [0.022, -0.026, 0.018][c % 3] + [0.03, -0.035, 0.03][p] + rng.uniform(-0.01, 0.01), rng.uniform(-0.2, 0.2), dep)
                        arrow([cur, cur + vec], hexrgb('#4d8dff'), r=0.014, strength=1.8, alpha=0.95); cur = cur + vec
                    arrow([po, cur], hexrgb('#2fd35f'), r=0.03, strength=1.7); pj('nest_p%d_%d' % (c, p), po.lerp(cur, 0.5))
                arrow([co, cur], hexrgb('#ff8c1a'), r=0.038, strength=1.7); pj('nest_ch%d' % c, cur)
            arrow([o, cur], hexrgb('#ffaa1e'), r=0.06, strength=1.9); pj('nest_book', cur); pj('nest_start', o)
        if k == 'window':  # wireframe box from tubes (no plane)
            u0, v0, u1, v1 = it['box']; d0, d1 = it.get('d', (-1.2, 1.2)); m = emis(hexrgb(it.get('col', '#9dc0ff')), it.get('strength', 1.8), 0.9)
            C = [S(uu, vv, dep, dd) for dd in (d0, d1) for vv in (v0, v1) for uu in (u0, u1)]
            for a, b in [(0,1),(2,3),(0,2),(1,3),(4,5),(6,7),(4,6),(5,7),(0,4),(1,5),(2,6),(3,7)]: tube([C[a], C[b]], 0.02, m)
            pj('window_top', S((u0 + u1) / 2, v1, dep))
        if k == 'split':
            o = S(it['u'], it['v'], dep); a = V2(0.09, 0.0, 0, dep)
            arrow([o, o + a], hexrgb('#c9a8ff'), r=0.04, strength=3.0); pj('split_word', o + a * 0.5)
            for j, (du, dv, al) in enumerate(it['dirs']):
                arrow([o + a, o + a + V2(du, dv, 0.5 * (j - 0.5), dep)], hexrgb(GOLD), r=0.04 if al > 0.6 else 0.022, strength=2.0 if al > 0.6 else 0.45, alpha=al)
                pj('split_%d' % j, o + a + V2(du, dv, 0, dep))
    sc.render.filepath = os.path.join(OUT, 'p%02d.png' % shot['panel'])
    bpy.ops.render.render(write_still=True)
    json.dump(proj, open(os.path.join(OUT, 'p%02d.proj.json' % shot['panel']), 'w'))
for shot in SHOTS:
    if ONLY and str(shot['panel']) not in ONLY: continue
    build(shot); print('RENDERED', shot['panel'], flush=True)
