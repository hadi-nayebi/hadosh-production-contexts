"""Unit 12 storyboard v4 P16 (row 34606, from v3 chunk A) (row 30512: P13 amber vault door arcs to rim, P2 uncross, P4 underline gap, P11/P12 row inside window, P17 threads in frame; from v2). Was v2 (lit arrows L-522, gold blanks, P13/P17 thread redesign; PROMPTS.md v2). Was: Unit 12 storyboard v1 - real 3D panels in Blender (Cycles CPU) from seeded specs (gen_shots_u12.py). Helpers copied from unit-13/v1work/scene_u13_v1.py (<- unit-11 <- unit-10 <- unit-05 v4)."""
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
def emis(col, strength=3.0, alpha=1.0, lit=False):
    # v2 (L-522): lit=True = Principled surface (highlight + shadow side) with small emission glow; lit=False = pure emission
    key = (tuple(col), round(strength, 3), round(alpha, 3), lit)
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new('m%d' % len(MATS)); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    if lit:
        e = nt.nodes.new('ShaderNodeBsdfPrincipled'); e.inputs['Base Color'].default_value = col; e.inputs['Roughness'].default_value = 0.28
        e.inputs['Emission Color'].default_value = col; e.inputs['Emission Strength'].default_value = 0.22 * strength
        e.inputs['Coat Weight'].default_value = 0.6; e.inputs['Coat Roughness'].default_value = 0.08
    else:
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
    m = emis(col, strength, alpha, lit=True); pts = [Vector(p) for p in points]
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
    for ld in list(bpy.data.lights): bpy.data.lights.remove(ld)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.cycles.samples = shot.get('samples', 96); sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'; sc.cycles.max_bounces = 2; sc.cycles.use_adaptive_sampling = True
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
    def sun(name, d, e, ang=4.0):   # L-522 camera-relative key + rim + fill so tubes read round
        ld = bpy.data.lights.new(name, 'SUN'); ld.energy = e; ld.angle = math.radians(ang)
        ob = bpy.data.objects.new(name, ld); bpy.context.collection.objects.link(ob)
        ob.rotation_mode = 'QUATERNION'; ob.rotation_quaternion = (-d.normalized()).to_track_quat('-Z', 'Y')
    k = shot.get('light', 1.0)
    sun('key', (-x * 0.7 + y * 0.8 + f * 0.6), 3.2 * k); sun('rim', (x * 0.5 + y * 0.3 - f * 1.0), 2.4 * k, 2.0); sun('fill', (x * 0.8 - y * 0.4 + f * 0.5), 0.6 * k, 20.0)
    bpy.context.view_layer.update()   # camera matrix must be current before the first projection (w0 bug)
    return sc, co
GOLD = '#fff1c2'; REALGOLD = '#ffb627'; AMBER = '#ffc46b'; TEAL = '#5fe0d6'; LILAC = '#c9a8ff'; WHITE = '#f4f7ff'
PAL = ['#9dc0ff', '#ffc46b', '#8fe39a', '#c9a8ff', '#7fe6e0', '#ffa78a', '#ffd27a']

# ---- Unit 12 v1 build (appended after helpers copied from unit-13/v1work/scene_u13_v1.py lines 6-75) ----
# Hadi 2026-12-13 03:47: proper 3D geometry (emissive tube shafts + cone heads), no 2D fans, no planes/shaded areas.
# Threads = tube arcs whose thickness = amount lent (never labelled). Cards/boxes = wireframes of tubes (no plane).
WEIGHT = {'The': .12, 'the': .12, 'river': 1.0, 'rose': .45, 'over': .3, 'its': .22, 'bank.': .9, 'bank': .9,
          'She': .35, 'paid': .55, 'cash': 1.0, 'into': .25, 'flooded': .75, 'and': .15}
def wdir(w):
    """same word -> same short 3D arrow everywhere (bank identical in both sentences, B099.2)"""
    r = random.Random(sum(ord(c) * (i + 3) for i, c in enumerate(w.lower().strip('.,'))))
    ang = math.radians(r.uniform(-60, 60)); return ang, r.uniform(0.85, 1.1), r.uniform(-0.8, 0.8)
def build(shot):
    sc, cam = setup(shot); proj = {}
    def pj(name, v): proj[name] = list(world_to_camera_view(sc, cam, Vector(v)))
    eye = Vector(shot['eye']); f = (Vector(shot['target']) - eye).normalized(); upv = Vector(shot.get('up', (0, 0, 1)))
    xa = f.cross(upv).normalized(); ya = xa.cross(f).normalized(); th = math.tan(math.atan(18 / shot.get('lens', 35)))
    def S(uu, vv, depth=12.0, dz=0.0):
        return eye + f * (depth + dz) + xa * ((uu - 0.5) * 2 * depth * th) + ya * ((vv - 0.5) * 2 * depth * th * 9 / 16)
    def V2(du, dv, dd=0.0, depth=12.0):
        return xa * (du * 2 * depth * th) + ya * (dv * 2 * depth * th * 9 / 16) + f * dd
    def wvec(w, k=1.0, depth=12.0, turn=0.0):
        ang, L, dd = wdir(w); ang += turn; L *= 0.10 * k
        return V2(L * math.sin(ang) * 0.6, -L * math.cos(ang), dd, depth)
    # ---------------- sentence row ----------------
    def sentence(sp, key='w'):
        words = sp['words']; v = sp['v']; k = sp.get('k', 1.0); dep = sp.get('depth', 12.0); dzz = sp.get('dz', 0.0); dim = sp.get('dim', 1.0)
        bright = set(sp.get('bright', [])); dimw = set(sp.get('dimw', [])); col_over = sp.get('col', {})
        bases = []
        for i, (w, uu) in enumerate(words):
            pj('%s%d' % (key, i), S(uu, v, dep, dzz))
            if w == '____':
                st = 3.0 if sp.get('blank_pulse') else 2.2   # v2: real gold, low enough not to clip to cream
                tube([S(uu - 0.03 * k, v - 0.03 * k, dep, dzz), S(uu + 0.03 * k, v - 0.03 * k, dep, dzz)], 0.024 * k, emis(hexrgb(REALGOLD), st))
                pj(key + '_blank', S(uu, v - 0.03 * k, dep, dzz)); bases.append((S(uu, v - 0.05 * k, dep, dzz), S(uu, v - 0.05 * k, dep, dzz))); continue
            b = S(uu, v - 0.05 * k, dep, dzz); vec = wvec(w, k, dep, sp.get('turn', {}).get(str(i), 0.0))
            col = col_over.get(str(i)) or (LILAC if w.startswith('bank') else PAL[i % len(PAL)])
            st = 2.2 * dim
            if i in bright: st = 5.0
            if i in dimw: st = 0.7
            if sp.get('glow_all'): st = 4.2
            if sp.get('arrows', True): arrow([b, b + vec], hexrgb(col), r=0.03 * k, strength=st)
            bases.append((b, b + vec)); pj('%s_tip%d' % (key, i), b + vec)
        if sp.get('underline'):
            us = [uu for w, uu in words if w != '____']
            tube([S(us[0] - 0.03, v - 0.215 * k, dep, dzz), S(us[-1] + 0.03, v - 0.215 * k, dep, dzz)], 0.03 * k, emis(hexrgb(GOLD), 5.0, 0.9))  # v3: clear gap below arrow tips
            pj(key + '_glow', S((us[0] + us[-1]) / 2, v - 0.215 * k, dep))
        def thread(j, i, al=0.85, colh=GOLD, mult=1.0, lift=0.0):
            a, b = bases[j][1], bases[i][1]; wgt = WEIGHT.get(words[i][0], 0.3) if sp.get('weighted', True) else 0.5
            mid = (a + b) / 2 + V2(0, -0.035 - 0.012 * abs(j - i) - lift, 0, dep)
            tube(bez(a, mid, b), (0.004 + 0.02 * wgt) * k * mult, emis(hexrgb(colh), (1.0 + 3.0 * wgt) * dim, al))
        th_ = sp.get('threads')
        real = [i for i, (w, _) in enumerate(words) if w != '____']
        if th_ == 'from_bank':
            j = [i for i in real if words[i][0].startswith('bank')][0]
            for i in real:
                if i < j: thread(j, i, colh=sp.get('thread_col', GOLD))
        elif th_ == 'last_all':
            j = real[-1]
            for i in real[:-1]: thread(j, i)
        elif th_ == 'all_all':
            for j in real:
                for i in real:
                    if i < j: thread(j, i, al=0.6, mult=0.8, lift=0.02 * (j % 3))
        elif th_ == 'flicker':
            rng = random.Random(9)
            for j in real:
                for i in real:
                    if i < j:
                        for q in range(2):
                            a, b = bases[j][1], bases[i][1]; mid = (a + b) / 2 + V2(rng.uniform(-0.01, 0.01), -0.03 - 0.012 * abs(j - i) - rng.uniform(0, 0.03), 0, dep)
                            tube(bez(a, mid, b), rng.uniform(0.003, 0.016) * k, emis(hexrgb(GOLD), rng.uniform(0.6, 2.6), rng.uniform(0.25, 0.6)))
        elif th_ == 'unsure' and sp.get('vault'):
            # v3 P13 (fwd2053): one oversized AMBER vault door (real 3D disc+rim+spokes+hub, pediment columns)
            # behind/right of bank; one amber arc per earlier word, thickness = amount lent (WEIGHT),
            # each arc terminates at its own point on the door rim (spread 140-220 deg) so arcs uncrowd near bank.
            # No blue high arcs, no gold. Disc axis along camera forward f.
            AMB = '#c77414'; amb = emis(hexrgb(AMB), 0.55, 1.0, lit=True); amb_dim = emis(hexrgb('#8a4d12'), 0.30, 1.0, lit=True)
            vc = S(0.855, 0.60, dep, 1.2); R = 0.92
            bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=R, depth=0.22, location=vc)
            disc = bpy.context.object; disc.rotation_mode = 'QUATERNION'; disc.rotation_quaternion = f.to_track_quat('Z', 'Y'); disc.data.materials.append(amb_dim)
            bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=0.09, major_segments=48, minor_segments=12, location=vc - f * 0.12)
            rim = bpy.context.object; rim.rotation_mode = 'QUATERNION'; rim.rotation_quaternion = f.to_track_quat('Z', 'Y'); rim.data.materials.append(amb)
            sphere(vc - f * 0.22, 0.20, amb)
            for q in range(6):
                a_ = math.radians(q * 60 + 15)
                tube([vc - f * 0.20, vc - f * 0.20 + xa * (R * 0.92 * math.cos(a_)) + ya * (R * 0.92 * math.sin(a_))], 0.045, amb)
            for dx in (-1.12, 1.12):  # pediment columns + beam, behind disc plane, inside frame
                tube([vc + xa * dx + ya * -1.18 + f * 0.25, vc + xa * dx + ya * 1.05 + f * 0.25], 0.08, amb_dim)
            tube([vc + xa * -1.28 + ya * 1.16 + f * 0.25, vc + xa * 1.28 + ya * 1.16 + f * 0.25], 0.09, amb_dim)
            pj('vault', vc)
            jb = real[-1]
            for q_, i in enumerate(real[:-1]):
                wgt = WEIGHT.get(words[i][0], 0.3)
                a_ = math.radians(220 - 20 * q_)  # rim points spread up the left side; reversed so arcs nest, never cross
                rim_pt = vc - f * 0.20 + xa * (R * math.cos(a_)) + ya * (R * math.sin(a_))
                b = bases[i][1]
                mid = (rim_pt + b) / 2 + V2(0, -(0.045 + 0.028 * (jb - i)), 0, dep)
                tube(bez(rim_pt, mid, b, 48), (0.006 + 0.026 * wgt) * k, emis(hexrgb(AMB), 0.7 + 1.3 * wgt, 0.95))
                pj('vault_rim%d' % i, rim_pt)
            for i in real:
                b0, tip = bases[i]; vec2 = Matrix.Rotation(0.45 if i % 2 else -0.45, 3, f) @ (tip - b0)
                arrow([b0, b0 + vec2], hexrgb(PAL[i % len(PAL)]), r=0.02 * k, strength=0.7, alpha=0.28)
        elif th_ == 'unsure':
            # v2b (fresh check Batch B OFF): only bank's threads back to each earlier word, so every pair is traceable:
            # gold (#ffb627) low arc below the row + blue high arc above the row, each pair at its own arc depth, short spaced dashes
            jb = real[-1]
            for i in real[:-1]:
                a, b = bases[jb][1], bases[i][1]; dist = jb - i
                for sgn, rad, st, al, col in ((-1, 0.012, 2.2, 0.95, REALGOLD), (1, 0.006, 1.6, 0.8, '#9dc0ff')):
                    if sgn < 0: mid = (a + b) / 2 + V2(0, -(0.03 + 0.045 * dist), 0, dep)
                    else: mid = (bases[jb][0] + bases[i][0]) / 2 + V2(0, 0.10 + 0.035 * dist, 0, dep)
                    a2, b2 = (a, b) if sgn < 0 else (bases[jb][0] + V2(0, 0.012, 0, dep), bases[i][0] + V2(0, 0.012, 0, dep))
                    pts = bez(a2, mid, b2, 60)
                    for q in range(0, 60, 4): tube(pts[q:q + 3], rad * k, emis(hexrgb(col), st, al))
            for i in real:
                b0, tip = bases[i]; vec2 = Matrix.Rotation(0.45 if i % 2 else -0.45, 3, f) @ (tip - b0)
                arrow([b0, b0 + vec2], hexrgb(PAL[i % len(PAL)]), r=0.02 * k, strength=0.9, alpha=0.4)
        elif th_ == 'to_blank':
            j = [i for i, (w, _) in enumerate(words) if w == '____'][0]; tgt = bases[j][0]
            n_ = len(real)
            for q_, i in enumerate(real):
                # v2: each thread ends at its own point under the blank in a visible gold cone head
                a = bases[i][1]; wgt = WEIGHT.get(words[i][0].strip(','), 0.3)
                # v2: ends on a half-ring below the blank, each cone pointing at the blank's centre (separate heads, all leaning in)
                ang = math.radians(205 + 130 * q_ / max(n_ - 1, 1)); c0 = tgt + V2(0, -0.004, 0, dep)
                end = c0 + V2(0.042 * math.cos(ang), 0.042 * math.sin(ang) * 16 / 9, 0, dep)  # v3: ring inside frame
                mid = (a + end) / 2 + V2(0, -(0.035 + 0.009 * q_), 0, dep)  # v3: sag below row, never exits right/bottom
                arrow(bez(a, mid, end, 40), hexrgb(REALGOLD), r=(0.006 + 0.022 * wgt) * k, strength=1.5 + 3 * wgt, head=(0.24, 0.085))
        if sp.get('fam_to'):
            fam_col = sp['fam_to']; j = [i for i in real if words[i][0].startswith('bank')][0]; b, tip = bases[j]
            pj(key + '_bank', tip)
        return bases
    def fam(cu, cv, col, name, seed, n=5, st=3.2, depth=12.0, base=None):
        rng = random.Random(seed); base = base or V2(0.07, 0.03, 0.5, depth)
        for i in range(n):
            o = S(cu + rng.uniform(-0.03, 0.03), cv + rng.uniform(-0.05, 0.05), depth, rng.uniform(-1, 1))
            arrow([o, o + base + V2(rng.uniform(-0.008, 0.008), rng.uniform(-0.008, 0.008), rng.uniform(-0.1, 0.1), depth)], hexrgb(col), r=0.026, strength=st)
        pj('fam_' + name, S(cu + 0.05, cv + 0.10, depth)); return S(cu, cv, depth)
    def star3d(c, n, seed, L=1.2, st=1.0, al=0.8, cols=PAL, r=0.012):
        rng = random.Random(seed)
        for i in range(n):
            d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized(); l = L * rng.uniform(0.6, 1.1)
            arrow([c, c + d * l], hexrgb(rng.choice(cols)), r=r, strength=st * rng.uniform(0.6, 1.2), alpha=al)
    def card(c, w, h, col, st, lines=4, seed=5, tilt=0.0):
        xa2 = (xa * math.cos(tilt) + f * math.sin(tilt)).normalized(); m = emis(hexrgb(col), st); rng = random.Random(seed)
        cs = [c + xa2 * dx * w + ya * dy * h for dx, dy in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5), (-.5, -.5))]
        tube(cs, 0.012, m)
        for li in range(lines):
            yy = -0.05 - li * (0.40 / max(lines, 1)); L = rng.uniform(0.55, 0.9)
            tube([c + xa2 * (-0.40 * w) + ya * yy * h, c + xa2 * ((-0.40 + 0.80 * L) * w) + ya * yy * h], 0.006, emis(hexrgb(col), st * 0.5, 0.7))
        return cs
    def chain(o, n, seed, sc_=1.0, depth=12.0, al=0.8, last_gold=False, stg=(0.6, 2.0), gst=3.0):
        rng = random.Random(seed); cur = o; pts = []
        for i in range(n):
            vec = V2(rng.uniform(0.010, 0.022) * sc_, rng.uniform(-0.010, 0.010) * sc_, rng.uniform(-0.2, 0.2), depth)
            g = last_gold and i == n - 1
            arrow([cur, cur + vec], hexrgb(REALGOLD if g else rng.choice(PAL)), r=0.009 * sc_ * (1.5 if g else 1), strength=(gst if g else rng.uniform(*stg)), alpha=1.0 if g else al)
            pts.append(cur + vec); cur = cur + vec
        return pts
    # ---------------- shot kinds ----------------
    K = shot['kind']
    if K == 'p1_bank':
        star3d(S(0.22, 0.52, 12.0), 46, 12, L=1.6, st=0.9, al=0.7)
        fw = fam(0.70, 0.74, TEAL, 'river', 3, st=1.4); fm = fam(0.70, 0.30, AMBER, 'money', 4, st=1.4)
        o = S(0.66, 0.50, 12.0); tip = o + V2(0.10, 0.0, 0.5)
        arrow([o, tip], hexrgb(LILAC), r=0.032, strength=5.0); pj('bank', tip)
    for key in ('s1', 's2'):
        if key in shot: sentence(shot[key], key)
    if K == 'p3_sums':
        for key, v0, ghost in (('s1', 0.80, True), ('s2', 0.40, False)):
            ws = [w for w, _ in shot[key]['words']]; cur = S(0.64, v0 + 0.02, 12.0); start = cur
            for i, w in enumerate(ws):
                ang, L, dd = wdir(w); L *= 0.10 * 0.55   # same arrow per word, turned 90 deg so the chain runs left->right (identity kept)
                vec = V2(L * math.cos(ang) * 0.9, L * math.sin(ang) * 0.9, dd * 0.6); col = LILAC if w.startswith('bank') else PAL[i % len(PAL)]
                isb = w.startswith('bank')
                arrow([cur, cur + vec], hexrgb(col), r=0.036 if isb else 0.022, strength=6.0 if isb else 1.8); cur = cur + vec
                if w.startswith('bank'): pj(key + '_sumbank', cur - vec * 0.5)
            off = V2(0, -0.075, 0)   # total drawn as its own parallel arrow below the chain, never on top of the pieces
            arrow([start + off, cur + off], hexrgb('#ffcf4a'), r=0.026, strength=4.0); pj(key + '_total', cur + off)
            if ghost:
                for tw in (-0.10, 0.10):
                    d = cur - start; rot = Matrix.Rotation(tw, 3, f); arrow([start + off, start + off + rot @ d], hexrgb('#ffcf4a'), r=0.016, strength=1.4, alpha=0.4)
    if K == 'p6_borrow':
        for key, col, tu, tv, seed, name in (('s1', TEAL, 0.86, 0.88, 3, 'water'), ('s2', AMBER, 0.86, 0.48, 4, 'money')):
            fam(tu, tv, col, name, seed, n=4, st=1.6)
    if K == 'p9_stack':
        ws = shot['stack_words']
        for li, (dz, dimv, vv, uo, bcol) in enumerate(((14.0, 0.45, 0.86, 0.10, LILAC), (7.0, 0.7, 0.66, 0.05, '#93c4e6'), (0.0, 1.0, 0.40, 0.0, TEAL))):
            sp = dict(words=[[w, uu + uo] for w, uu in ws], v=vv, depth=12.0, dz=dz, dim=dimv, threads='from_bank', k=1.0, col={'5': bcol},
                      turn={'5': -0.25 * li})   # passes recede in depth (perspective); bank lilac -> lilac-teal -> teal
            sentence(sp, 'L%d' % li)
        fam(0.86, 0.30, TEAL, 'water', 3, n=4, st=2.2)
    if K == 'p10_paper':
        c = S(0.36, 0.52, 12.0); card(c, 6.2, 3.6, '#f4ead2', 2.6, lines=5, seed=17); pj('paper_title', c + ya * 0.95)
        pj('attention', S(0.36, 0.86, 12.0))
        c2 = S(0.80, 0.30, 12.0); card(c2, 3.4, 1.5, '#9dc0ff', 2.2, lines=1, seed=3); pj('link', c2 + ya * 0.12)
        tube(bez(c + xa * 3.1 + ya * -0.6, (c + c2) / 2 + ya * -1.4, c2 - xa * 1.7), 0.012, emis(hexrgb('#9dc0ff'), 1.6, 0.7))
    if K == 'p11_window':
        u0, u1, v0, v1, dep = 0.16, 0.84, 0.10, 0.90, 14.0
        cs = [S(u0, v0, dep), S(u1, v0, dep), S(u1, v1, dep), S(u0, v1, dep)]; back = [p + f * 3.0 for p in cs]; m = emis(hexrgb('#9dc0ff'), 2.2)
        for a in range(4):
            tube([cs[a], cs[(a + 1) % 4]], 0.02, m); tube([back[a], back[(a + 1) % 4]], 0.016, emis(hexrgb('#9dc0ff'), 1.2, 0.7)); tube([cs[a], back[a]], 0.016, emis(hexrgb('#9dc0ff'), 1.2, 0.7))
        pj('window_top', S((u0 + u1) / 2, v1, dep))
        heads = []
        for li in range(7):
            vv = 0.82 - li * 0.085; pts = chain(S(0.20, vv, dep, 1.0), 9, 100 + li, 1.0, dep, 0.75, stg=(0.5, 1.4)); heads.append(pts)
        sp = dict(words=shot['river'], v=0.33,  # v3: labels+arrows fully inside window
                    depth=dep - 0.5, k=0.75, glow_all=True, threads='from_bank' if shot.get('reach') else None)
        bases = sentence(sp, 'r')
        if shot.get('reach'):
            tip = bases[-1][1]
            for li, pts in enumerate(heads):
                for q in (1, 4, 7):
                    a = pts[q]; mid = (a + tip) / 2 + V2(0.02, 0.0, -1.0, dep)
                    tube(bez(tip, mid, a), 0.005 + 0.002 * (q % 3), emis(hexrgb(GOLD), 1.6, 0.6))
    if K == 'p14_lang':
        o = S(0.42, 0.50, 12.0); rng = random.Random(86)
        fams = [('#5fe0d6', (1, 0.2, 0.4)), ('#c9a8ff', (-0.6, 0.5, 0.8)), ('#ffa78a', (0.2, -0.9, 0.6)), ('#8fe39a', (-0.4, -0.3, -0.9)), ('#ffd27a', (0.7, 0.6, -0.5))]
        for col, dv in fams:
            d0 = Vector(dv).normalized()
            for q in range(6):
                d = (d0 + Vector((rng.gauss(0, .18), rng.gauss(0, .18), rng.gauss(0, .18)))).normalized()
                arrow([o, o + d * rng.uniform(2.0, 3.0)], hexrgb(col), r=0.018, strength=2.4)
        sphere(o, 0.08, emis(hexrgb(GOLD), 6)); pj('lang_o', o)
    if K == 'p16_streams':
        # v4 row 34606: 8 small chains dimmed left; ONE enlarged chain centre/bottom-right
        # (river sentence completed: final word town. gold, labelled large in assembly)
        for li in range(8):
            vv = 0.90 - li * 0.10; u0 = 0.04 + (li % 3) * 0.05
            chain(S(u0, vv, 13.0, (li % 4) * 0.8), 10 + (li % 4), 200 + li, 1.0, 13.0, 0.42, last_gold=True, stg=(0.22, 0.7), gst=1.15)
        words16 = ['The', 'river', 'rose', 'over', 'its', 'bank,', 'and', 'flooded', 'the', 'town.']
        us = [0.330, 0.386, 0.442, 0.498, 0.554, 0.610, 0.666, 0.722, 0.778, 0.845]
        vs = [0.335, 0.360, 0.333, 0.358, 0.338, 0.363, 0.343, 0.368, 0.348, 0.378]
        pts = [S(u, v, 12.0, (i % 3 - 1) * 0.45) for i, (u, v) in enumerate(zip(us, vs))]
        for i in range(len(words16) - 1):
            g = i == len(words16) - 2
            arrow([pts[i], pts[i + 1]], hexrgb(REALGOLD if g else PAL[i % len(PAL)]),
                  r=0.034 if g else 0.021, strength=3.6 if g else 1.55, head=(0.42, 0.13) if g else (0.26, 0.075))
            pj('big%d' % i, pts[i])
        pj('big9', pts[9]); pj('big9_label', S(0.845, 0.155, 12.0))
    sc.render.filepath = os.path.join(OUT, 'p%02d.png' % shot['panel'])
    bpy.ops.render.render(write_still=True)
    json.dump(proj, open(os.path.join(OUT, 'p%02d.proj.json' % shot['panel']), 'w'))
for shot in SHOTS:
    if ONLY and str(shot['panel']) not in ONLY: continue
    build(shot); print('RENDERED', shot['panel'], flush=True)
