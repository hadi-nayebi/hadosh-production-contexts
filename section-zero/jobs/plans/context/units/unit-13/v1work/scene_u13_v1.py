"""Unit 13 storyboard v1 - real 3D panels rendered in Blender (Cycles CPU) from seeded specs (gen_shots_u13.py, seed 1313).
Run: blender -b --disable-autoexec --python scene_u13_v1.py -- <shots.json> <outdir> [panel,...]
Helpers (emissive tube shafts + cone heads, fog glow, dark void) copied from units/unit-11/v1work/scene_u11_v1.py.
Hadi 2026-12-13 03:47: proper 3D geometry, no 2D fans, no planes/shaded areas. Sphere = Unit 8 look: points on the shell only
(the inside and the whole paths stay hidden, Unit 8 B079.5). Pages = wireframes of tubes (no plane)."""
import bpy, bmesh, sys, json, math, os, random
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
argv = sys.argv[sys.argv.index('--') + 1:]
SPEC = json.load(open(argv[0])); SHOTS = SPEC['shots']; OUT = argv[1]
ONLY = set(argv[2].split(',')) if len(argv) > 2 and argv[2] else None
os.makedirs(OUT, exist_ok=True)
def hexrgb(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return [((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c] + [1]
MATS = {}
def emis(col, strength=3.0, alpha=1.0):
    key = (tuple(col), round(strength, 3), round(alpha, 3))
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
def sphere(c, r, mat, seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=c, segments=seg, ring_count=seg // 2); bpy.context.object.data.materials.append(mat); return bpy.context.object
def arrow(points, col, r=0.03, strength=1.0, head=None, alpha=1.0):
    m = emis(col, strength, alpha); pts = [Vector(p) for p in points]
    hl, hr = head or (r * 8, r * 3.0); end = pts[-1]; dirv = (pts[-1] - pts[-2]).normalized()
    cut = len(pts) - 1
    while cut > 0 and (end - pts[cut - 1]).length < hl: cut -= 1
    shaft = pts[:cut] + [end - dirv * hl * 0.9]
    if len(shaft) >= 2: tube(shaft, r, m)
    cone(end - dirv * hl, end, hr, m)
def bez(a, c, b, n=28):
    return [a * (1 - t) ** 2 + c * 2 * t * (1 - t) + b * t * t for t in (k / n for k in range(n + 1))]
def setup(shot):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for c in list(bpy.data.curves): bpy.data.curves.remove(c)
    for me in list(bpy.data.meshes): bpy.data.meshes.remove(me)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.cycles.samples = shot.get('samples', 16); sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0; sc.cycles.use_adaptive_sampling = True
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes.get('Background'); bg.inputs[0].default_value = (0.0035, 0.0045, 0.006, 1); bg.inputs[1].default_value = 1
    sc.use_nodes = True; nt = sc.node_tree; nt.nodes.clear()
    rl = nt.nodes.new('CompositorNodeRLayers'); g = nt.nodes.new('CompositorNodeGlare')
    g.glare_type = 'FOG_GLOW'; g.quality = 'HIGH'; g.threshold = shot.get('glow_thr', 0.6); g.size = shot.get('glow_size', 8); g.mix = 0.0
    comp = nt.nodes.new('CompositorNodeComposite'); nt.links.new(rl.outputs[0], g.inputs[0]); nt.links.new(g.outputs[0], comp.inputs[0])
    cam = bpy.data.cameras.new('cam'); cam.lens = shot.get('lens', 35); co = bpy.data.objects.new('cam', cam)
    bpy.context.collection.objects.link(co); sc.camera = co
    co.location = shot['eye']; f = (Vector(shot['target']) - Vector(shot['eye'])).normalized()
    u = Vector(shot.get('up', (0, 0, 1)))
    if abs(f.dot(u.normalized())) > 0.95: u = Vector((0, 1, 0))
    x = f.cross(u).normalized(); y = x.cross(f).normalized()
    co.rotation_mode = 'QUATERNION'; co.rotation_quaternion = Matrix((x, y, -f)).transposed().to_quaternion()
    cam.clip_start = 0.01; cam.clip_end = 1000
    bpy.context.view_layer.update()   # camera matrix must be current before the first projection (w0 bug)
    return sc, co
GOLD = '#fff1c2'; AMBER = '#ffc46b'; TEAL = '#5fe0d6'; LILAC = '#c9a8ff'; WHITE = '#f4f7ff'
PAL = ['#9dc0ff', '#ffc46b', '#8fe39a', '#c9a8ff', '#7fe6e0', '#ffa78a', '#ffd27a']
WEIGHT = {'The': .15, 'the': .15, 'river': 1.0, 'rose': .5, 'over': .35, 'its': .25, 'bank,': .9, 'bank': .9, 'and': .2,
          'flooded': .8, 'town': .7, 'before': .4, 'dawn': .6}
G = Vector(SPEC['guess_dir']).normalized()
T1 = G.cross(Vector((0, 0, 1))).normalized(); T2 = G.cross(T1).normalized()
if T2.z < 0: T2 = -T2   # T2 points 'up the sphere' away from the camera side
def sdir(a, az):
    return (G * math.cos(a) + (T1 * math.cos(math.radians(az)) + T2 * math.sin(math.radians(az))) * math.sin(a)).normalized()
def build(shot):
    if 'surface_cam' in shot:
        s = shot['surface_cam']; Pg = G * 6.0
        shot['eye'] = list(Pg + G * s['up'] - T2 * s['back']); shot['target'] = list(Pg + T2 * s.get('ahead', 0.0)); shot['up'] = list(G)
    sc, cam = setup(shot); proj = {}
    def pj(name, v): proj[name] = list(world_to_camera_view(sc, cam, Vector(v)))
    eye = Vector(shot['eye']); f = (Vector(shot['target']) - eye).normalized(); upv = Vector(shot.get('up', (0, 0, 1)))
    if abs(f.dot(upv.normalized())) > 0.95: upv = Vector((0, 1, 0))
    xa = f.cross(upv).normalized(); ya = xa.cross(f).normalized(); th = math.tan(math.atan(18 / shot.get('lens', 35)))
    def S(uu, vv, depth=12.0, dz=0.0):
        return eye + f * (depth + dz) + xa * ((uu - 0.5) * 2 * depth * th) + ya * ((vv - 0.5) * 2 * depth * th * 9 / 16)
    def V2(du, dv, dd=0.0, depth=12.0):
        return xa * (du * 2 * depth * th) + ya * (dv * 2 * depth * th * 9 / 16) + f * dd
    # ---------------- sphere (Unit 8 look: points on the shell only) ----------------
    sp = shot.get('sphere'); C = Vector((0, 0, 0)); R = 6.0
    if sp:
        C = Vector(sp.get('center', (0, 0, 0))); R = sp.get('r', 6.0); n = sp['n']; rng = random.Random(1313)
        keep = [sdir(0, 0)] + [sdir(a, az) for a, az in SPEC['cands'].values()]
        bms = {c: bmesh.new() for c in PAL}
        ps = 0.035 * R / 6 * (0.75 if sp.get('dense') else 1.0)
        ga = math.pi * (3 - math.sqrt(5))
        for i in range(n):
            z = 1 - 2 * (i + 0.5) / n; rr = math.sqrt(1 - z * z); t = ga * i
            d = Vector((rr * math.cos(t) + rng.gauss(0, 0.012), rr * math.sin(t) + rng.gauss(0, 0.012), z + rng.gauss(0, 0.012))).normalized()
            if not sp.get('dense') and any(d.dot(k) > math.cos(0.06) for k in keep): continue
            if sp.get('clear') and d.dot(G) > math.cos(sp['clear']): continue
            if 'surface_cam' in shot and d.dot((eye - C).normalized()) < 0.15: continue
            col = PAL[(int((d.x + 1) * 3) + int((d.z + 1) * 2)) % len(PAL)]
            bmesh.ops.create_icosphere(bms[col], subdivisions=1 if sp.get('dense') else 2, radius=ps * rng.uniform(0.7, 1.3), matrix=Matrix.Translation(C + d * R))
        for c, bm in bms.items():
            me = bpy.data.meshes.new('pts'); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new('pts', me)
            bpy.context.collection.objects.link(ob); ob.data.materials.append(emis(hexrgb(c), 2.4 * sp.get('dim', 1.0)))
        pj('sphere_c', C); pj('sphere_top', C + Vector((0, 0, R)))
    def SP(d): return C + d * R
    if 'guess_point' in shot:
        g = shot['guess_point']; sphere(SP(G), g['size'], emis(hexrgb(GOLD), g['strength'])); pj('guess', SP(G))
    for a, al in shot.get('rings', []):
        pts = [SP(sdir(a, az)) + sdir(a, az) * 0.01 for az in range(0, 361, 6)]
        tube(pts, 0.007 if al < 1 else 0.014, emis(hexrgb(GOLD), 0.35 if al < 1 else 4.0, al))
    cd = shot.get('cands')
    if cd:
        order = {'fields': 9, 'town': 7, 'village': 5.5, 'u1': 4, 'u2': 3}
        for name, (a, az) in cd['c'].items():
            if cd.get('only') and name not in cd['only']: continue
            p = SP(sdir(a, az)); unnamed = name.startswith('u')
            LV = {'fields': 3.0, 'town': 1.6, 'village': 0.75, 'u1': 0.32, 'u2': 0.26}
            if cd['glow'] == 'even': st, sz = (0.35 if unnamed else 3.0), (0.032 if unnamed else 0.05)
            elif cd['glow'] == 'closeness': st, sz = LV[name], 0.026 + 0.006 * order[name]
            else: st, sz = 3.0, 0.055
            if name == cd.get('pick'): st, sz = max(st, 2.5), sz * 1.25
            if name == 'village' and cd.get('village_dim'): st, sz = 0.45, sz * 0.8
            sphere(p, sz, emis(hexrgb(WHITE if name != cd.get('pick') else GOLD), st)); pj('c_' + name, p)
            if cd['glow'] == 'closeness' and name != cd.get('pick'):
                dd = sdir(a, az); tube([C + (G * (1 - t) + dd * t).normalized() * R * 1.004 for t in (k / 24 for k in range(1, 25))], 0.002 + 0.0011 * order[name], emis(hexrgb(GOLD), LV[name] * 0.6, 0.8))
            if name == cd.get('pick'):
                ring = [p + sdir(a, az) * 0.02 + (T1 * math.cos(math.radians(k)) + T2 * math.sin(math.radians(k))) * 0.22 for k in range(0, 361, 8)]
                tube(ring, 0.016, emis(hexrgb(AMBER), 4.0))
                if cd['glow'] == 'closeness':
                    mid = (SP(G) + p) / 2 + G * 0.35; arrow(bez(SP(G), mid, p - (p - mid).normalized() * 0.1), hexrgb(GOLD), r=0.014, strength=6.0)
    # ---------------- sentence row (screen anchored) ----------------
    def sentence(spec, dep=12.0):
        words = spec['words']; v = spec.get('v', 0.80); small = spec.get('small'); dim = spec.get('dim', 1.0)
        k = 0.55 if small else 1.0; rng = random.Random(1300); bases = []
        for i, (w, uu) in enumerate(words):
            pj(spec.get('key', 'w') + '%d' % i, S(uu, v, dep))
            if w == '____':
                if spec.get('blank'):
                    st = 9.0 if spec.get('blank_pulse') else 3.5
                    tube([S(uu - 0.03, v - 0.03, dep), S(uu + 0.03, v - 0.03, dep)], 0.03 if spec.get('blank_pulse') else 0.018, emis(hexrgb(GOLD), st))
                    pj('blank', S(uu, v - 0.03, dep))
                bases.append(None); continue
            b = S(uu, v - 0.05 * k, dep); bases.append(b)
            if not spec.get('arrows', True): continue
            newest = spec.get('newest'); nn = 1 if newest is True else (newest or 0)
            isnew = nn and i >= len([x for x in words if x[0] != '____']) - nn
            col = LILAC if w.startswith('bank') else PAL[i % len(PAL)]
            if isnew: col = GOLD
            ang = math.radians(rng.uniform(-55, 55)); L = 0.10 * k * rng.uniform(0.8, 1.1)
            vec = V2(L * math.sin(ang) * 0.6, -L * math.cos(ang), rng.uniform(-0.8, 0.8), dep)
            arrow([b, b + vec], hexrgb(col), r=0.03 * k, strength=(2.2 if not isnew else 4.5) * dim)
            bases[-1] = (b, b + vec)
        real = [x for x in bases if x]
        if spec.get('threads') and real:
            idx = [i for i, x in enumerate(bases) if x]
            if spec['threads'] == 'faint_bank':
                pairs = [(i, 1) for i in idx if words[i][0].startswith('bank')]
            else:
                j = idx[-1]; pairs = [(j, i) for i in idx if i < j]
            for j, i in pairs:
                a, b = bases[j][1], bases[i][1]; wgt = WEIGHT.get(words[i][0], 0.3)
                mid = (a + b) / 2 + V2(0, -0.035 - 0.012 * abs(j - i), 0, dep)
                al = 0.35 if spec['threads'] == 'faint_bank' else 0.85
                tube(bez(a, mid, b), (0.004 + 0.02 * wgt) * k, emis(hexrgb(TEAL if spec['threads'] == 'faint_bank' else GOLD), (1.0 + 3.0 * wgt) * dim, al))
        if spec.get('ahead') and real:
            j = [i for i, x in enumerate(bases) if x][-1]; a = bases[j][1]
            end = S(0.975, v - 0.035, dep) if not small else S(0.85, 0.55, dep, 6.0)
            ctl = S(0.80, v - 0.11, dep) if not small else a + (end - a) * 0.35
            arrow(bez(a, ctl, end), hexrgb(GOLD), r=0.03 * k, strength=6.0, head=(0.42 * k, 0.13 * k))
            pj('ahead_tip', end)
        return bases
    if shot.get('sentence'):
        sp_ = dict(shot['sentence']); sp_.setdefault('v', shot.get('v', 0.80))
        if sp_.get('small') and 'u0' in sp_:
            u_first = sp_['words'][0][1]; sp_['words'] = [[w, sp_['u0'] + (uu - u_first) * 0.5] for w, uu in sp_['words']]
        if shot['panel'] == 4: sp_['ahead'] = True
        bases = sentence(sp_)
        if shot.get('seq_points') and sp:
            n = shot['seq_points']; last = None
            for q in range(n):
                d = sdir(0.28 * q, 40 + 50 * q); p = SP(d)
                sphere(p, 0.16 if q == n - 1 else 0.10, emis(hexrgb(GOLD if q == n - 1 else AMBER), 12 if q == n - 1 else 1.0 + 0.6 * q)); last = p
            pj('seq_last', last)
            a = [x for x in bases if x][-1][1]; mid = (a + last) / 2 + Vector((0, 0, 1.5))
            tube(bez(a, mid, last), 0.012, emis(hexrgb(GOLD), 3.0, 0.8))
    # ---------------- bias: bank arrow, ghost pages, pull ----------------
    if shot.get('bank'):
        bk = shot['bank']; b0 = S(bk['u'], bk['v'], 9.0); vec = V2(0.06, 0.05, 0.6, 9.0)
        arrow([b0, b0 + vec], hexrgb(LILAC), r=0.028, strength=4.0); pj('bank', b0 + vec * 0.5); tip = b0 + vec
        pg = shot.get('pages', {}); rng = random.Random(55)
        def page(c, tilt, alpha, st):
            w, h = 0.30, 0.40; xa2 = (xa * math.cos(tilt) + f * math.sin(tilt)).normalized(); m = emis(hexrgb('#d8e4ff'), st, alpha)
            cs = [c + xa2 * dx * w + ya * dy * h for dx, dy in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5), (-.5, -.5))]
            tube(cs, 0.006, m)
            for li in range(4):
                yy = 0.32 - li * 0.17; L = rng.uniform(0.5, 0.85)
                tube([c + xa2 * (-0.38 * w) + ya * yy * h, c + xa2 * ((-0.38 + 0.76 * L) * w) + ya * yy * h], 0.004, m)
        fa = 0.35 if pg.get('faint') else 0.8; fs = 1.2 if pg.get('faint') else 2.2
        for i in range(pg.get('around', 0)):
            ang = 2 * math.pi * i / pg['around']; c = b0 + V2(0.075 * math.cos(ang), 0.10 * math.sin(ang), 1.2 + 0.2 * i, 9.0)
            page(c, rng.uniform(-0.5, 0.5), fa, fs)
        for key in ('town', 'village'):
            nP = pg.get(key, 0)
            if not nP: continue
            a, az = SPEC['cands'][key]; tgt = SP(sdir(a, az)); dirv = (tgt - tip)
            for i in range(nP):
                fr_ = (0.10 + 0.045 * i) if key == 'town' else (0.38 + 0.20 * i)
                c = tip + dirv * fr_ + V2(rng.uniform(-0.015, 0.015), rng.uniform(-0.015, 0.015), 0.3 * i, 9.0)
                page(c, rng.uniform(-0.6, 0.6), fa, fs)
        if shot.get('pull'):
            a, az = SPEC['cands'][shot['pull']['to']]; tgt = SP(sdir(a, az)); mid = (tip + tgt) / 2 + G * 0.6
            pst = shot['pull']['strength']; arrow(bez(tip, mid, tgt - (tgt - mid).normalized() * 0.12), hexrgb(GOLD), r=0.006 if pst < 1.5 else 0.011, strength=pst, alpha=0.7 if pst < 1.5 else 1.0)
    # ---------------- training: guess vs real, one flick ----------------
    if shot.get('train'):
        tr = shot['train']; rp = SP(sdir(tr['guess_off'], 30)); gp = SP(G)
        sphere(gp, 0.06, emis(hexrgb(GOLD), 12)); pj('guess', gp)
        sphere(rp, 0.065, emis(hexrgb(WHITE), 14)); pj('real', rp)
        ring = [rp + (T1 * math.cos(math.radians(k)) + T2 * math.sin(math.radians(k))) * 0.15 for k in range(0, 361, 10)]
        tube(ring, 0.008, emis(hexrgb(WHITE), 4.0))
        mid = (gp + rp) / 2 + G * 0.45; arrow(bez(gp, mid, gp.lerp(rp, 0.62) + G * 0.05), hexrgb(AMBER), r=0.016, strength=6.0)
        sentence(dict(words=[[w, 0.06 + i * 0.045] for i, w in enumerate('The river rose over its bank, and flooded the'.split())], v=0.90, small=True, arrows=True, threads='last_all', dim=1.2), dep=12.0)
    # ---------------- pairs + streams (training at scale) ----------------
    if shot.get('pairs'):
        pr = shot['pairs']; rng = random.Random(pr['seed']); camdir = (eye - C).normalized()
        # one visible arc across the front of the sphere, left -> right, gap strictly wide -> touching
        ax = camdir.cross(Vector((0, 0, 1))).normalized(); upx = ax.cross(camdir).normalized()
        d0 = (camdir * math.cos(0.18) - upx * math.sin(0.18)).normalized()
        for i in range(pr['n']):
            th = -0.62 + 1.24 * i / (pr['n'] - 1)
            d = (d0 * math.cos(th) - ax * math.sin(th)).normalized()
            if world_to_camera_view(sc, cam, SP(d))[0] > world_to_camera_view(sc, cam, SP((d0 * math.cos(-th) - ax * math.sin(-th)).normalized()))[0] and i == 0: ax = -ax; d = (d0 * math.cos(th) - ax * math.sin(th)).normalized()
            off = 0.20 * (1 - i / (pr['n'] - 1)) ** 1.2 + 0.016
            t1 = d.cross(ax).normalized(); d2 = (d * math.cos(off) + t1 * math.sin(off)).normalized()
            sphere(SP(d), 0.075, emis(hexrgb(WHITE), 4)); sphere(SP(d2), 0.075, emis(hexrgb(AMBER), 2.2))
            if off > 0.02: tube([C + (d * (1 - t) + d2 * t).normalized() * R * 1.004 for t in (0.15, 0.5, 0.85)], 0.008, emis(hexrgb(AMBER), 1.2, 0.8))
    def swarm(n, seed, urange, vrange, depth, sc_=1.0, al=0.8, stg=(0.6, 2.0), dz=(-3, 3)):
        rng = random.Random(seed)
        for j in range(n):
            o = S(rng.uniform(*urange), rng.uniform(*vrange), depth, rng.uniform(*dz)); cur = o
            for i in range(rng.randint(3, 6)):
                vec = V2(rng.uniform(0.006, 0.02) * sc_, rng.uniform(-0.012, 0.012) * sc_, rng.uniform(-0.2, 0.2), depth)
                arrow([cur, cur + vec], hexrgb(rng.choice(PAL)), r=0.008 * sc_, strength=rng.uniform(*stg), alpha=al); cur = cur + vec
    if shot.get('streams'):
        st = shot['streams']; swarm(st['n'], st['seed'], (0.02, 0.98), (0.88, 0.975), 10.0, 1.0, 0.85, dz=(-1, 1))
    if shot.get('sea'):
        se = shot['sea']; swarm(se['n'], se['seed'], (0.0, 1.0), (0.05, 0.98), 14.0, 1.0, 0.7, (0.4, 1.4), (-4, 8))
    # ---------------- landing: two bank sentences, each bank joins its family ----------------
    if shot.get('families'):
        def fam(cu, cv, col, name, seed):
            rng = random.Random(seed); base = V2(0.07, 0.03, 0.5)
            for i in range(5):
                o = S(cu + rng.uniform(-0.03, 0.03), cv + rng.uniform(-0.05, 0.05), 12.0, rng.uniform(-1, 1))
                arrow([o, o + base + V2(rng.uniform(-0.008, 0.008), rng.uniform(-0.008, 0.008), rng.uniform(-0.1, 0.1))], hexrgb(col), r=0.028, strength=3.2)
            pj('fam_' + name, S(cu + 0.05, cv + 0.09, 12.0)); return S(cu, cv, 12.0)
        fw = fam(0.80, 0.72, TEAL, 'water', 3); fm = fam(0.80, 0.30, AMBER, 'money', 4)
        for key, tgt, col in (('s_river', fw, TEAL), ('s_cash', fm, AMBER)):
            ws = shot[key]; v = 0.80 if key == 's_river' else 0.40
            sentence(dict(words=ws, v=v, arrows=True, key='r' if key == 's_river' else 'c'))
            bi = [i for i, (w, _) in enumerate(ws) if w.startswith('bank')][0]
            b = S(ws[bi][1], v - 0.075, 12.0); pj('bank_' + key, b)
            mid = (b + tgt) / 2 + V2(0, 0.04)
            arrow(bez(b, mid, tgt - (tgt - mid).normalized() * 0.15), hexrgb(col), r=0.03, strength=5.0)
    sc.render.filepath = os.path.join(OUT, 'p%02d.png' % shot['panel'])
    bpy.ops.render.render(write_still=True)
    json.dump(proj, open(os.path.join(OUT, 'p%02d.proj.json' % shot['panel']), 'w'))
for shot in SHOTS:
    if ONLY and str(shot['panel']) not in ONLY: continue
    build(shot); print('RENDERED', shot['panel'], flush=True)
