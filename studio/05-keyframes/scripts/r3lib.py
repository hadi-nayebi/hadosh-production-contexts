"""Round 3 render kit for the key frames (05-keyframes): the layout world drawn in the style bible's look.

What it does (why: review-keyframes-v1 and the client's 10/100 on detail; the bible's kit, 04-style/bible):
- setup(): a Cycles scene in the bible's render rule ('paint': painted light evaluated in the shader, emission output,
  16 spp, no denoiser) with the act's sky (acts.py) and, for cast shadows, the act's key as a sun lamp seen through a
  Toon BSDF (the bible's 'toon' variant: the same shadow its bake stores, computed live because a key frame is one
  picture; baking the 40 km world per frame would cost more than the frame).
- pmat_attr(): the bible's painted colour model (blib.painted 'paint' branch, copied here because its albedo has to
  come from the layout meshes' per-face 'Alb' attribute): dabs and grain in world space, brushed normals, the act's
  key ramp, shade colour, sky fill, contact occlusion (AO node), rim, haze; unlit faces (lit windows, glows) emit their
  colour, hazed.
- convert(): every layout mesh without a material gets pmat_attr (or a flat emission of its colour attribute when it
  has no albedo: words, threads).
- deck(): the bible's one cloud (cloud2: heads by rule, SDF union, mesh, mat_cloud2) laid over the layout's deck
  footprint as rows of cells, built per camera in distance bands with frustum culling.
- person(): bpeople2 figures (faces, hands, expressions) with an optional world-space hand target.
Run nothing here directly; r3run.py drives it.
"""
import sys, os, math, time, json
import numpy as np
import bpy
HERE = os.path.dirname(os.path.abspath(__file__))
STUDIO = '/home/claude/q4/wt/studio'
sys.path.insert(0, STUDIO + '/04-style/bible/scripts')
sys.path.insert(0, HERE)
import blib, cloud2, acts  # noqa: E402
import bpeople3 as bp2  # noqa: E402  (R3-P3: the 05-keyframes copy with her fixed bob)
import bgeo3  # noqa: E402
from blib import BP  # noqa: E402
from sflib import new_material  # noqa: E402
import geo as G  # noqa: E402

ACT_T = (39.3, 84.0, 120.2)
STATE = dict(look=None, res=(960, 540), mats={}, lamp=None, shadows=True)


def act_for(t):
    return 1 if t < ACT_T[0] else 2 if t < ACT_T[1] else 3 if t < ACT_T[2] else 4


def setup(act, res=(960, 540), spp=16, shadows=True, haze_D=900.0, haze_max=0.85, key_dir=None):
    os.environ['ACT'] = str(act)
    sc = blib.new_scene('kf3', 'cycles', res[0], res[1])
    blib.set_engine(sc, 'paint', spp=spp)
    cy = sc.cycles
    cy.max_bounces = 0          # direct light only: the Toon key and its shadow ray; everything else is emission
    cy.diffuse_bounces = 0
    cy.transparent_max_bounces = 16
    look = acts.look(dict(haze_D=haze_D, haze_max=haze_max))
    look['ao_samples'] = 4
    if key_dir is not None:
        look['key_dir'] = tuple(key_dir)      # R3-L1: the film's key cheat (keyframes.md R3)
    STATE.update(look=look, res=res, mats={}, shadows=shadows)
    acts.sky()
    if shadows:
        STATE['lamp'] = blib.key_lamp(look, strength=math.pi, angle_deg=10.0)
    return sc, look


# ------------------------------------------------------------------ the painted material on layout meshes
def _painted_core(b, col, bf, look, toon_ok=True, toon_mul=None):
    """the bible's painted colour model (blib.painted, 'paint' branch) on an albedo socket; returns (emission colour,
    toon colour or None, haze factor)"""
    bump = b.node('ShaderNodeBump')
    b._set(bump.inputs['Strength'], look['brush_n'])
    b._set(bump.inputs['Distance'], 0.02)
    b._set(bump.inputs['Height'], bf)
    N = bump.outputs['Normal']
    geo = b.geo()
    Lk = b.vmath('NORMALIZE', b.vec(look['key_dir']))
    lam = b.dot(N, Lk)
    half = b.add(0.5, b.mul(0.5, lam))
    t0, t1 = look['term']
    k = b.smooth(t0, t1, b.add(half, b.mul(look['brush_t'], b.sub(bf, 0.5))))
    up = b.clamp01(b.add(0.5, b.mul(0.5, b.sep(N)[2])))
    shade = b.cmul(col, b.rgb(look['shadow']))
    shade = b.cadd(shade, b.cscale(b.cmul(col, b.rgb(look['fill'])), b.mul(look['fill_k'], up)))
    lit = b.cscale(b.cmul(col, b.rgb(look['key'])), look['key_k'])
    shadows = STATE['shadows'] and toon_ok
    c_sh = shade if shadows else b.mix(k, shade, lit)
    ao = b.node('ShaderNodeAmbientOcclusion')
    ao.samples = look.get('ao_samples', 4)
    b._set(ao.inputs['Distance'], look['occl_dist'])
    b.nt.links.new(N, ao.inputs['Normal'])
    occ = b.mul(b.sub(1.0, ao.outputs['AO']), look['occl_k'])
    c_sh = b.mix(occ, c_sh, b.cmul(c_sh, b.rgb(look['occl'])))
    I = geo.outputs['Incoming']
    facing = b.math('ABSOLUTE', b.dot(geo.outputs['Normal'], I))
    back = b.clamp01(b.mul(b.dot(I, Lk), -1.0))
    rim = b.mul(b.smooth(0.55, 0.95, b.sub(1.0, facing)), back)
    c_sh = b.cadd(c_sh, b.cscale(b.rgb(look['rim']), b.mul(rim, look['rim_k'])))
    d = b.camdist()
    hf = b.mul(b.sub(1.0, b.math('EXPONENT', b.math('DIVIDE', b.mul(d, -1.0), look['haze_D']))), look['haze_max'])
    c_sh = b.mix(hf, c_sh, b.rgb(look['haze']))
    toon = None
    if shadows:
        kd = np.array(blib.L(look['key'])[:3]) * look['key_k'] - np.array(blib.L(look['shadow'])[:3])
        lt = b.cmul(col, b.rgb_lin(tuple(np.clip(kd, 0, None))))
        lt = b.mix(occ, lt, b.cmul(lt, b.rgb(look['occl'])))
        lt = b.cscale(lt, b.sub(1.0, hf))
        if toon_mul is not None:
            lt = b.cscale(lt, toon_mul)
        tb = b.node('ShaderNodeBsdfToon', component='DIFFUSE')
        b._set(tb.inputs['Color'], lt)
        b._set(tb.inputs['Size'], 0.62)
        b._set(tb.inputs['Smooth'], 0.12)
        b.nt.links.new(N, tb.inputs['Normal'])
        toon = tb
    return c_sh, toon, hf


def _out(b, c, toon, alpha=None):
    em = b.node('ShaderNodeEmission')
    b._set(em.inputs['Color'], c)
    sh = em.outputs[0]
    if toon is not None:
        ad = b.node('ShaderNodeAddShader')
        b.nt.links.new(sh, ad.inputs[0]); b.nt.links.new(toon.outputs[0], ad.inputs[1])
        sh = ad.outputs[0]
    o = b.node('ShaderNodeOutputMaterial', target='ALL')
    b.nt.links.new(sh, o.inputs['Surface'])


def pmat_attr(name='layout_paint', look=None, bscale=0.7, dab=0.07, grain=0.03):
    look = look or STATE['look']
    key = (name, bscale, dab)
    if key in STATE['mats']:
        return STATE['mats'][key]
    m, b = new_material(name)
    co = b.geo().outputs['Position']
    alb = b.attr('Alb', 'GEOMETRY').outputs['Color']
    litf = b.attr('Lit', 'GEOMETRY').outputs['Fac']
    bf = blib.brush_field(b, co, scale=bscale)
    col = blib.vary(b, alb, bf, dab)
    col = blib.vary(b, col, blib.grain_field(b, co, 35.0), grain)
    c_sh, toon, hf = _painted_core(b, col, bf, look, toon_mul=litf)
    emis = b.mix(hf, alb, b.rgb(look['haze']))
    c = b.mix(litf, emis, c_sh)
    _out(b, c, toon)
    STATE['mats'][key] = m
    return m


def mat_colattr(name='layout_emit', attr='Col'):
    if name in STATE['mats']:
        return STATE['mats'][name]
    m, b = new_material(name)
    c = b.attr(attr, 'GEOMETRY').outputs['Color']
    b.out_emission(c)
    STATE['mats'][name] = m
    return m


def convert(skip=()):
    """give every layout mesh without a material the painted material (or a flat emission of its colour attribute)"""
    n = 0
    for ob in bpy.data.objects:
        if ob.type != 'MESH' or ob.name in skip or ob.hide_render:
            continue
        me = ob.data
        if len(me.materials):
            continue
        if 'Alb' in me.color_attributes and not ob.get('flat'):
            me.materials.append(pmat_attr())
        elif 'Col' in me.color_attributes:
            me.materials.append(mat_colattr())
        n += 1
    return n


def paint(name, kind, p, look=None, emit_add=None):
    """a bible material (blib.painted) in the current look, cached"""
    look = look or STATE['look']
    key = ('bp', name)
    if key not in STATE['mats']:
        mode = 'toon' if STATE['shadows'] else 'paint'
        STATE['mats'][key] = blib.painted(name, kind, p, mode, look, emit_add=emit_add)
    return STATE['mats'][key]


# ------------------------------------------------------------------ the deck: the bible's cloud over the layout footprint
CELL_W = tuple(w * 1.6 for w in cloud2.CELL_W)     # 945-1310 m: a bank of cells reaches the layout's 1,100 m top
ROW_PITCH = 640.0 * 1.6


def deck_cells(angle_deg=28.0):
    """rows of overlapping cells over the deck's footprint (G13), the rows at 28 deg as in the bible's deck; every width and
    layout from cloud2's designed sequences; cells kept where their centre lies a third of a cell inside the footprint
    and outside the three breaks (G15)"""
    ca, sa = math.cos(math.radians(angle_deg)), math.sin(math.radians(angle_deg))
    x0, x1, y0, y1 = -3600.0, G.FACE_X, -3400.0, G.DECK_NORTH
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    us = [x * ca + y * sa for (x, y) in corners]; vs = [-x * sa + y * ca for (x, y) in corners]
    u0, u1, v0, v1 = min(us), max(us), min(vs), max(vs)
    cells = []
    r = 0
    v = v0
    while v < v1:
        u = u0 - (0.5 * CELL_W[r % len(CELL_W)] if r % 2 else 0.0)
        k = r * 2
        while u < u1:
            Wc = CELL_W[k % len(CELL_W)]
            lay = cloud2.LAYOUTS[(k + r) % len(cloud2.LAYOUTS)]
            uc, vc = u + Wc / 2, v + (0.06 if k % 2 else -0.05) * ROW_PITCH
            x, y = uc * ca - vc * sa, uc * sa + vc * ca
            # G.deck_margin covers the land sides and breaks only; the east face (x = FACE_X) is its own test, so the
            # bank's sea-side heads end at the face (they reached 1 km over the sea before this check, R3 fix)
            if G.deck_margin(x, y) > Wc * 0.30 and G.break_margin(x, y) > Wc * 0.15 and G.FACE_X - x > Wc * 0.42:
                cells.append((x, y, Wc, lay, angle_deg))
            u += Wc * 0.90
            k += 1
        v += ROW_PITCH
        r += 1
    return cells


def _in_view(p, rad, cam):
    """sphere (p, rad) inside the camera's frustum (with a margin)"""
    mw = cam.matrix_world
    inv = mw.inverted()
    from mathutils import Vector
    q = inv @ Vector(p)
    z = -q.z
    if z < -rad:
        return False
    cd = cam.data
    sc = bpy.context.scene
    ar = sc.render.resolution_x / sc.render.resolution_y
    hw = cd.sensor_width / (2 * cd.lens)
    hh = hw / ar
    zz = max(z, 1e-3)
    m = rad * 1.25
    return abs(q.x) <= hw * zz + m and abs(q.y) <= hh * zz + m


def deck(cam, bands=None, pools=(), cells=None, name='deck', keep=None, px_rad=None, mat_c=None, glow=0.0):
    """the token deck seen from cam: one mesh per distance band, heads kept where they are a few pixels across"""
    cells = cells if cells is not None else deck_cells()
    look = STATE['look']
    px_rad = px_rad or 0.0028 * 1920.0 / STATE['res'][0]
    bands = bands or ((0.0, 1600.0, 4.0), (1600.0, 4200.0, 9.0), (4200.0, 11000.0, 20.0), (11000.0, 26000.0, 45.0), (26000.0, 70000.0, 110.0))
    cp = np.array(cam.matrix_world.translation)
    mat = cloud2.mat_cloud2(name, look, c=mat_c, glow=glow)
    sel = []
    for c in cells:
        x, y, Wc = c[0], c[1], c[2]
        ctr = (x, y, G.BASE + 0.35 * Wc)
        if keep is not None and not keep(c):
            continue
        if _in_view(ctr, 0.75 * Wc, cam):
            sel.append(c)
    obs, stats = [], []
    for bi, (d0, d1, vox) in enumerate(bands):
        H = cloud2.deck_heads(sel, G.BASE, cp, (d0, d1), px_rad=px_rad, rmin_abs=2.6 * vox)
        if not H:
            continue
        rmin = min(h[3] for h in H)
        vx = max(vox, rmin / 3.2)
        pl = [p for p in pools if d0 <= math.hypot(p[0] - cp[0], p[1] - cp[1]) < d1]
        t0 = time.time()
        ob = cloud2.cloud_mesh('%s_b%d' % (name, bi), H, G.BASE, voxel=vx, pools=pl)
        ob.data.materials.append(mat)
        obs.append(ob)
        stats.append(dict(band=(d0, d1), cells=len(sel), heads=len(H), voxel=round(vx, 1), verts=len(ob.data.vertices),
                          holes=int(ob['boundary_edges']), s=round(time.time() - t0, 1)))
        print('DECK', stats[-1], flush=True)
    return obs, stats


def hero(name='hero_cloud', glow=0.0, mat_c=None):
    """Revision 8.4: the one hero cloud (hero3.py, baked once) with the act's cloud material"""
    import hero3, json
    ob = hero3.load(name)
    # R3-C2: at city scale nearly all of the base seen from the sea or the street lies near its edge, where the
    # bible's 'base_thin' (light let through thin edges) made the whole underside a band LIGHTER than the side's foot:
    # a slab under the cloud. For the hero the base is no lighter than the foot shade (base_b), the thin-edge lift is
    # a small step over the core (base -> base_b), and the bellies toward the afterglow keep half their warmth.
    # The glow pools at about half strength (from below at 20 deg they drew long orange smears) and the painted cleft
    # at 0.02 (from under the base the third-generation heads are 30-50 px and their clefts drew rings, 'eyes').
    c = dict(cloud2.CLOUD2); c.update(acts.CLOUD_ACT.get(int(os.environ.get('ACT', '1')), {}))
    over = dict(base_opaque=1, pool_k=0.38, cleft_k=0.02, base_b=_mixhex(c['base'], c['base_b'], 0.5), base_thin=_mixhex(c['base'], c['base_b'], 0.8),
                belly=_mixhex(c['base'], c['belly'], 0.45))
    over.update(mat_c or {})
    os.environ['CLOUD_C'] = json.dumps(over)
    try:
        ob.data.materials.append(cloud2.mat_cloud2(name, STATE['look'], glow=glow))
    finally:
        del os.environ['CLOUD_C']
    return ob


def _mixhex(a, b, t):
    pa = [int(a[i:i + 2], 16) for i in (1, 3, 5)]; pb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return '#%02X%02X%02X' % tuple(int(round(x + (y - x) * t)) for x, y in zip(pa, pb))


def cloud_far(name, cx, cy, base, W, layout='bank', angle=0.0):
    """a distant cumulus of the hero's design (one generation of heads: from tens of km the finer ones are sub-pixel)"""
    ms0 = cloud2.cell_masses(0.0, 0.0, base, W, layout)
    ca, sa = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    ms = [(cx + x * ca - y * sa, cy + x * sa + y * ca, z, r) for (x, y, z, r) in ms0]
    H = cloud2.grow(ms, base, gens=cloud2.GENS[:1])
    ob = cloud2.cloud_mesh(name, H, base, voxel=W / 70.0)
    ob.data.materials.append(cloud2.mat_cloud2(name, STATE['look']))
    return ob


def plume(name, stacks, top, drift=(-0.80, -0.60), length=55.0):
    """R3-W2: the station's steam: a short soft wisp at each stack's mouth (heads of the cloud design), paler and greyer
    than the token cloud. A long plume was tried twice (a row of balls, then a white tube): from the sea it always
    crossed the hero cloud in frame and read as a second stream into it, so the steam stays a wisp at the stack top"""
    import json
    ms = []
    for (sx, sy) in stacks:
        n = 7
        for k in range(n):
            t = k / (n - 1.0)
            x = sx + drift[0] * length * t ** 1.2
            y = sy + drift[1] * length * t ** 1.2
            z = top + 26.0 * t ** 0.7 + 2.0
            ms.append((x, y, z, 4.5 + 9.0 * t ** 0.8))
    H = cloud2.grow(ms, top - 60.0, gens=cloud2.GENS[:1], up_bias=0.5)
    ob = cloud2.cloud_mesh(name, H, top - 60.0, voxel=1.6, squash=1.0, lobe_sag=0.0, height=140.0)
    os.environ['CLOUD_C'] = json.dumps(dict(top='#F2ECEC', lit='#E4DADB', mid='#C6BEC6', shade='#A8A0AE', base='#8E8698',
                                             base_b='#9A92A2', base_thin='#A69EAE', rim='#FFF4EC', edge=0.45, pool_k=0.0))
    try:
        ob.data.materials.append(cloud2.mat_cloud2(name, STATE['look']))
    finally:
        del os.environ['CLOUD_C']
    return ob


def cloud_at(name, cx, cy, base, W, layout='bank', glow=0.0, pools=(), angle=0.0, mat_c=None):
    """one cumulus cell (the bible's design) at (cx, cy) with its base at 'base'"""
    ms0 = cloud2.cell_masses(0.0, 0.0, base, W, layout)
    ca, sa = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    ms = [(cx + x * ca - y * sa, cy + x * sa + y * ca, z, r) for (x, y, z, r) in ms0]
    H = cloud2.grow(ms, base)
    rmin = min(h[3] for h in H)
    ob = cloud2.cloud_mesh(name, H, base, voxel=max(rmin / 3.2, W / 260.0), pools=pools)
    ob.data.materials.append(cloud2.mat_cloud2(name, STATE['look'], c=mat_c, glow=glow))
    return ob


# ------------------------------------------------------------------ people
def person(key, pose, expr, origin, yaw_deg, look=None, tag=None, hand=None, side=1, **pose_over):
    """a bible figure. hand: a world-space target for one hand (side 1 = the figure's right hand, index 1 in POSES)"""
    look = look or STATE['look']
    P = dict(bp2.POSES[pose]) if isinstance(pose, str) else dict(pose)
    P.update(pose_over)
    if hand is not None:
        spec = bp2.CAST[key]
        hu = spec['H'] / spec['heads']
        a = math.radians(yaw_deg)
        d = np.array(hand, float) - np.array(origin, float)
        # world -> figure frame (the figure's frame is rotated by yaw about z)
        lx = d[0] * math.cos(a) + d[1] * math.sin(a)
        ly = -d[0] * math.sin(a) + d[1] * math.cos(a)
        hs = list(P['hands'])
        hs[side] = (lx / hu, ly / hu, d[2] / hu)
        P['hands'] = tuple(hs)
    mode = 'toon' if STATE['shadows'] else 'paint'
    return bp2.person(key, P, expr, origin=tuple(origin), yaw_deg=yaw_deg, mode=mode, look=look, tag=tag or key)


def timed(label, t0):
    print('TIME %s %.1f s' % (label, time.time() - t0), flush=True)
