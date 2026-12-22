"""The soft city (round 14): the film's city, built and lit in Blender, rendered from the film's own camera.

Why (plan/STYLE.md): the code-drawn box city read as dated CG in four reviews running (r10-r13) and Hadi scored
the cuts that used it under 20. Section Zero, the film this one leads into, is an illustrated, sunlit, tactile
place: wood, plaster, paper, glazed ceramic, plants, golden light, lifted shadows. This script keeps the film's
city plan (the same lots, heights and avenue as units/world.json, so the stream and the captions still sit
where they did) and gives it that taste:
- real buildings by era (the film's own era rule: west is the past, east the present): brick with tall sash
  windows, plaster blocks with square windows, stone and glass towers with set-backs; cornices, roof houses,
  shopfronts at street level;
- trees along the avenue (Section Zero's plants and sage), the one soft, round shape a city has;
- a low warm sun from the west (where the past is), rooms lit in the shaded faces, haze in the air's colour.
Every difference between two buildings comes from a fixed hash of the lot (the engine's own hash and seed),
inside ranges chosen here with a reason, so nothing is a free random choice.

Run:  python3.13 soft_city.py BOXES.json WORLD.json OUT_DIR T0 T1 FPS [W H SPP]
      renders one PNG per frame for T0 <= t < T1 (film seconds) from the film's camera (camsim = engine/world.js).
      Env (look-development only; the shipped values are the defaults): SC_SUN, SC_AMB, SC_EXP, SC_DENS.
"""
import sys, json, math, os
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'author'))
import camsim

BOXES, WORLD, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
T0, T1, FPS = float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6])
W = int(sys.argv[7]) if len(sys.argv) > 7 else 1280
H = int(sys.argv[8]) if len(sys.argv) > 8 else 720
SPP = int(sys.argv[9]) if len(sys.argv) > 9 else 24
env = lambda k, d: float(os.environ.get(k, d))
world = json.load(open(WORLD)); B = json.load(open(BOXES))
ROOM = os.environ.get('SC_ROOM') == '1'   # round 15: the 2017 room is built inside its building (tools/blender/room2017.py)
SKIP = (lambda x, z: abs(x + 300.0) < 1 and abs(z + 45.0) < 1) if ROOM else (lambda x, z: False)   # the 2017 building's box: the room is its inside

def b3(p):  # three.js (x, y up, z) -> Blender (x, y, z up)
    return Vector((p[0], -p[2], p[1]))

def hsh(a, b, c):  # the engine's integer hash (engine/world.js hash), so the same lot always gets the same answer
    h = (int(a) * 374761393 + int(b) * 668265263 + int(c) * 2147483647) & 0xffffffff
    h = (h ^ (h >> 13)) * 1274126177 & 0xffffffff
    h ^= h >> 16
    return h / 4294967296.0

for o in list(bpy.data.objects): bpy.data.objects.remove(o)
S = bpy.context.scene

# ---------------- eras: palette from Section Zero (honey, cream, warm wood, sage), windows from real building types ----------------
# window = (bay m, window width / bay, window height / floor, floor m); two variants per era, picked by the lot's hash
ERA = [
    dict(name='brick', upto=-400, walls=[(0.46, 0.22, 0.14), (0.55, 0.29, 0.18), (0.42, 0.24, 0.17)], roof=(0.24, 0.16, 0.13),
         win=[(2.6, 0.40, 0.60, 3.7), (2.9, 0.44, 0.56, 3.5)], why='the old town: brick, tall narrow sash windows, high ceilings'),
    dict(name='plaster', upto=1000, walls=[(0.84, 0.72, 0.55), (0.76, 0.63, 0.47), (0.66, 0.68, 0.58), (0.82, 0.66, 0.50), (0.88, 0.80, 0.66)], roof=(0.36, 0.31, 0.28),
         win=[(3.0, 0.52, 0.50, 3.3), (3.6, 0.58, 0.46, 3.3)], why='the middle city: rendered blocks in cream, ochre and sage, square windows'),
    dict(name='stone', upto=1e9, walls=[(0.78, 0.74, 0.67), (0.70, 0.68, 0.64), (0.84, 0.78, 0.68)], roof=(0.40, 0.38, 0.37),
         win=[(1.8, 0.84, 0.62, 3.6), (3.2, 0.72, 0.50, 3.6)], why='the new city: pale stone and long glass, towers with set-backs'),
]
def era(x):
    for k, e in enumerate(ERA):
        if x < e['upto']: return k

# ---------------- geometry ----------------
bms = {}
def bm_for(k):
    if k not in bms:
        bm = bmesh.new(); bms[k] = (bm, bm.loops.layers.uv.new('m'), bm.faces.layers.int.new('bix'), bm.faces.layers.int.new('kind'))
    return bms[k]

def add_box(k, i, cx, cy, w, d, z0, z1, kind):
    """a box from z0 to z1, walls uv-mapped in metres (u along the wall, v = height above the street); kind 1 = no windows"""
    bm, uvl, bix, kl = bm_for(k)
    x0, x1, y0, y1 = cx - w/2, cx + w/2, cy - d/2, cy + d/2
    v = [bm.verts.new(p) for p in ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))]
    off = hsh(round(cx), round(cy), 15) * 1.3   # where the window grid starts along each wall
    for (a, b, c, e), L_ in (((0, 1, 5, 4), w), ((1, 2, 6, 5), d), ((2, 3, 7, 6), w), ((3, 0, 4, 7), d)):
        f = bm.faces.new((v[a], v[b], v[c], v[e]))
        for lo, (uu, vv) in zip(f.loops, ((0, z0), (L_, z0), (L_, z1), (0, z1))): lo[uvl].uv = (uu + off, vv)
        f.material_index = 0; f[bix] = i; f[kl] = kind
    top = bm.faces.new((v[4], v[5], v[6], v[7])); top.material_index = 1; top[bix] = i; top[kl] = 1
    for lo in top.loops: lo[uvl].uv = (0, -1)

# a building per lot: the same footprint and height as the engine's box, with the shape of its era
X0, X1 = -2400, 2600
for i, (x, z, w, d, h) in enumerate(B):
    if SKIP(x, z):   # round 15: the 2017 building is built around its study (the room fills x -312..-288, z -20.5..-36, y 0..12)
        k = era(x); cy = -z; yb = cy + d/2
        yf = 20.5; cf, df = (yf + yb)/2, yb - yf   # the engine's street face (facade17) stands at z -20.5, 9.5 m in front of the lot's box
        add_box(k, i, -313.5, cf, 3.0, df, 0, h, 0); add_box(k, i, -286.5, cf, 3.0, df, 0, h, 0)          # the side walls, out to the street face
        add_box(k, i, -300.0, cf, 24.0, df, 12.0, h, 1)                                                    # above the study's ceiling
        add_box(k, i, -300.0, (43.5 + yb)/2, 24.0, yb - 43.5, 0, 12.0, 1)                                  # behind the old-town view outside its back window (room2017 'r_outside' at z -42)
        add_box(k, i, x, cy, w + 1.0, d + 1.0, h - 0.8, h + 0.25, 1)                                       # the cornice, as every block
        continue
    k = era(x); cx, cy = x, -z
    if h > 60:   # towers: the engine draws their lit windows on the full box, so the walls stay where its box is; a cornice and a crown above the roof
        add_box(k, i, cx, cy, w, d, 0, h, 0)
        add_box(k, i, cx, cy, w + 1.0, d + 1.0, h - 0.8, h + 0.25, 1)
        add_box(k, i, cx, cy, w * 0.45, d * 0.45, h + 0.3, h + 5, 1)
    else:
        add_box(k, i, cx, cy, w, d, 0, h, 0)
        add_box(k, i, cx, cy, w + 1.0, d + 1.0, h - 0.8, h + 0.25, 1)        # cornice (its top is the roof; no two faces share a plane)
        if hsh(round(x), round(z), 14) < 0.55:                               # a stair or water-tank house on about half the roofs
            add_box(k, i, cx + w * 0.18, cy - d * 0.15, w * 0.22, d * 0.22, h + 0.3, h + 2.8, 1)

hx = np.array([[hsh(round(b[0]), round(b[1]), s) for s in (11, 12, 13, 16)] for b in B])   # per lot
HERO = world['city'].get('hero') or []; PLAIN = np.zeros(len(B), dtype=int)   # boxes.json ends with the hand-placed buildings, in order
COLD = np.array([1 if any(dd.get('cold') and dd['x'][0] <= b[0] <= dd['x'][1] and dd['z'][0] <= b[1] <= dd['z'][1] for dd in (world['city'].get('districts') or [])) else 0 for b in B])
for j, hb in enumerate(HERO): PLAIN[len(B) - len(HERO) + j] = 2 if hb.get('plain') == 2 else (1 if hb.get('plain') else 0)
for k, (bm, uvl, bix, kl) in bms.items():
    me = bpy.data.meshes.new('city%d' % k); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new('city%d' % k, me); S.collection.objects.link(ob)
    n = len(me.polygons); bi = np.zeros(n, dtype=np.int32); me.attributes['bix'].data.foreach_get('value', bi)
    e = ERA[k]
    walls = np.array(e['walls']); wi = (hx[bi, 0] * len(walls)).astype(int) % len(walls)
    shade = 0.92 + 0.16 * hx[bi, 1]                                         # +-8% value between neighbours
    tint = np.c_[walls[wi] * shade[:, None], np.ones(n)]
    wins = np.array(e['win']); vi = (hx[bi, 3] * len(wins)).astype(int) % len(wins)
    win = wins[vi].copy()
    if k == 2:
        tall = np.array([B[j][4] > 60 for j in bi]); win[tall] = wins[0]; win[~tall] = wins[1]   # towers are glass; low new blocks have ribbon windows
    ta = me.color_attributes.new('tint', 'FLOAT_COLOR', 'FACE'); ta.data.foreach_set('color', tint.ravel())
    wa = me.attributes.new('win', 'FLOAT_COLOR', 'FACE'); wa.data.foreach_set('color', win.ravel())
    ba = me.attributes.new('bid', 'FLOAT', 'FACE'); ba.data.foreach_set('value', hx[bi, 2])
    bh = me.attributes.new('bh', 'FLOAT', 'FACE'); bh.data.foreach_set('value', np.array([B[j][4] for j in bi], dtype=float))
    pl = me.attributes.new('plain', 'FLOAT', 'FACE'); pl.data.foreach_set('value', PLAIN[bi].astype(float))
    ca = me.attributes.new('cold', 'FLOAT', 'FACE'); ca.data.foreach_set('value', COLD[bi].astype(float))

# ---------------- materials ----------------
def lin(hx):   # '#rrggbb' (sRGB) -> linear rgb, as three.js reads JSON colours
    c = [int(hx[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)
FOGC = lin(world['fog']['color'])
PARAMS = {}   # per-frame story values (lit fraction, the electric wave, the honey zone, gains), set each frame from the JSON tracks
HAZE_NODES = []   # the density input of every haze, set per frame from the JSON fog track (the same haze the engine puts on its own lights)

def N(nt, t, **kw):
    n = nt.nodes.new(t)
    for a, v in kw.items(): setattr(n, a, v)
    return n
def L(nt, a, b): nt.links.new(a, b)
def math_(nt, op, a, b=None, clamp=False):
    m = N(nt, 'ShaderNodeMath', operation=op, use_clamp=clamp)
    for j, x in enumerate((a, b)):
        if x is None: continue
        if isinstance(x, (int, float)): m.inputs[j].default_value = x
        else: L(nt, x, m.inputs[j])
    return m.outputs[0]

def haze(nt, shader_out):
    """the engine's fog, so the rendered city and the engine's lit windows and motes fade into the same air"""
    cam = N(nt, 'ShaderNodeCameraData')
    dm = N(nt, 'ShaderNodeMath', operation='MULTIPLY'); L(nt, cam.outputs['View Z Depth'], dm.inputs[0]); dm.inputs[1].default_value = 0.0004; HAZE_NODES.append(dm)
    f = math_(nt, 'SUBTRACT', 1.0, math_(nt, 'EXPONENT', math_(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', dm.outputs[0], dm.outputs[0]), -1.0)))
    em = N(nt, 'ShaderNodeEmission'); em.inputs['Color'].default_value = (*FOGC, 1); em.inputs['Strength'].default_value = 1.0
    mx = N(nt, 'ShaderNodeMixShader'); L(nt, f, mx.inputs[0]); L(nt, shader_out, mx.inputs[1]); L(nt, em.outputs[0], mx.inputs[2])
    return mx.outputs[0]

def band(nt, x, lo, hi, soft=0.04):
    """1 inside [lo, hi] (fractions of a cell) with soft edges; lo and hi may be sockets"""
    out = []
    for edge, sgn in ((lo, -1), (hi, 1)):
        r = N(nt, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); L(nt, x, r.inputs[0])
        for j, s in ((1, sgn * soft), (2, -sgn * soft)):
            if isinstance(edge, float): r.inputs[j].default_value = edge + s
            else: L(nt, math_(nt, 'ADD', edge, s), r.inputs[j])
        out.append(r.outputs[0])
    return math_(nt, 'MULTIPLY', out[0], out[1])

def wall_mats(k):
    """walls with glass where the engine's own window grid puts windows (engine/world.js CITY_F: 3.0 m bays, 3.4 m floors, window
    shape by era, none on the ground floor or the top 2 m, none on a plain face); the engine adds the lit rooms on top, animated by the
    JSON, so here every window is unlit glass that reflects a little sky"""
    e = ERA[k]
    m = bpy.data.materials.new('wall%d' % k); nt = m.node_tree; nt.nodes.clear()
    out = N(nt, 'ShaderNodeOutputMaterial'); bs = N(nt, 'ShaderNodeBsdfPrincipled')
    uv = N(nt, 'ShaderNodeUVMap', uv_map='m')
    geo = N(nt, 'ShaderNodeNewGeometry'); ps = N(nt, 'ShaderNodeSeparateXYZ'); L(nt, geo.outputs['Position'], ps.inputs[0])
    ns = N(nt, 'ShaderNodeSeparateXYZ'); L(nt, geo.outputs['Normal'], ns.inputs[0])
    tint = N(nt, 'ShaderNodeAttribute', attribute_name='tint', attribute_type='GEOMETRY')
    kind = N(nt, 'ShaderNodeAttribute', attribute_name='kind', attribute_type='GEOMETRY')
    bh = N(nt, 'ShaderNodeAttribute', attribute_name='bh', attribute_type='GEOMETRY')
    pl = N(nt, 'ShaderNodeAttribute', attribute_name='plain', attribute_type='GEOMETRY')
    X, Y, Z = ps.outputs[0], ps.outputs[1], ps.outputs[2]
    xface = math_(nt, 'GREATER_THAN', math_(nt, 'ABSOLUTE', ns.outputs[0]), 0.5)
    u = math_(nt, 'ADD', math_(nt, 'MULTIPLY', xface, math_(nt, 'MULTIPLY', Y, -1.0)), math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', 1.0, xface), X))   # three.js: x faces run along z (= -y here)
    gu = math_(nt, 'DIVIDE', u, 3.0); gv = math_(nt, 'DIVIDE', Z, 3.4)
    fu, fv, fl = math_(nt, 'FRACT', gu), math_(nt, 'FRACT', gv), math_(nt, 'FLOOR', gv)
    era = N(nt, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); era.inputs[1].default_value = -1600; era.inputs[2].default_value = 1600; L(nt, X, era.inputs[0]); era = era.outputs[0]
    lerp = lambda a, b: math_(nt, 'ADD', a, math_(nt, 'MULTIPLY', era, b - a))
    wx, wy0, wy1 = lerp(0.32, 0.07), lerp(0.22, 0.14), lerp(0.82, 0.90)
    inU = band(nt, fu, wx, math_(nt, 'SUBTRACT', 1.0, wx), 0.03); inV = band(nt, fv, wy0, wy1, 0.03)
    mask = math_(nt, 'MULTIPLY', math_(nt, 'GREATER_THAN', fl, 0.5), math_(nt, 'LESS_THAN', Z, math_(nt, 'SUBTRACT', bh.outputs['Fac'], 2.0)))
    # plain 1: the street face (three.js +z, here -y) has no windows; plain 2: no face has
    zface = math_(nt, 'LESS_THAN', ns.outputs[1], -0.5)
    plainf = math_(nt, 'MAXIMUM', math_(nt, 'GREATER_THAN', pl.outputs['Fac'], 1.5), math_(nt, 'MULTIPLY', math_(nt, 'GREATER_THAN', pl.outputs['Fac'], 0.5), zface))
    mull = math_(nt, 'SUBTRACT', 1.0, math_(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', era, 0.7), math_(nt, 'LESS_THAN', math_(nt, 'ABSOLUTE', math_(nt, 'SUBTRACT', fu, 0.5)), 0.03)))
    glass = math_(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', inU, inV), mask), mull),
                  math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', 1.0, kind.outputs['Fac']), math_(nt, 'SUBTRACT', 1.0, plainf)))
    # the wall: its tint, a soft two-scale mottle (plaster, weather), brick courses in the old town; a darker plinth; a sill band per floor
    nz = N(nt, 'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.18; nz.inputs['Detail'].default_value = 4; L(nt, uv.outputs[0], nz.inputs['Vector'])
    mot = N(nt, 'ShaderNodeMapRange'); mot.inputs[1].default_value = 0.3; mot.inputs[2].default_value = 0.7; mot.inputs[3].default_value = 0.86; mot.inputs[4].default_value = 1.08; L(nt, nz.outputs['Fac'], mot.inputs[0])
    plinth = math_(nt, 'ADD', math_(nt, 'MULTIPLY', math_(nt, 'LESS_THAN', Z, 3.4), 0.72), math_(nt, 'GREATER_THAN', Z, 3.4))
    sill = math_(nt, 'SUBTRACT', 1.0, math_(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', band(nt, fv, 0.06, 0.12, 0.015), mask), 0.16))
    g = math_(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', mot.outputs[0], plinth), sill)
    wall = N(nt, 'ShaderNodeMixRGB', blend_type='MULTIPLY'); wall.inputs[0].default_value = 1; L(nt, tint.outputs['Color'], wall.inputs[1]); L(nt, g, wall.inputs[2])
    col = wall.outputs[0]
    if e['name'] == 'brick':
        br = N(nt, 'ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 1.0; br.inputs['Mortar Size'].default_value = 0.012
        br.inputs['Brick Width'].default_value = 0.23; br.inputs['Row Height'].default_value = 0.075
        br.inputs['Color1'].default_value = (1, 1, 1, 1); br.inputs['Color2'].default_value = (0.84, 0.82, 0.80, 1); br.inputs['Mortar'].default_value = (1.3, 1.25, 1.15, 1)
        L(nt, uv.outputs[0], br.inputs['Vector'])
        wb = N(nt, 'ShaderNodeMixRGB', blend_type='MULTIPLY'); wb.inputs[0].default_value = 1; L(nt, col, wb.inputs[1]); L(nt, br.outputs['Color'], wb.inputs[2]); col = wb.outputs[0]
    # round 15 (r14 review B3): an unlit window is the wall's own colour in shade with a little evening sky in the pane, not near-black
    sh = N(nt, 'ShaderNodeMixRGB', blend_type='MULTIPLY'); sh.inputs[0].default_value = 1; L(nt, col, sh.inputs[1]); sh.inputs[2].default_value = (0.42, 0.40, 0.44, 1)
    dk2 = N(nt, 'ShaderNodeMixRGB', blend_type='MIX'); dk2.inputs[0].default_value = 0.22; L(nt, sh.outputs[0], dk2.inputs[1]); dk2.inputs[2].default_value = (0.30, 0.26, 0.36, 1)
    gl = N(nt, 'ShaderNodeMixRGB'); L(nt, dk2.outputs[0], gl.inputs[2]); L(nt, glass, gl.inputs[0]); L(nt, col, gl.inputs[1])
    L(nt, gl.outputs[0], bs.inputs['Base Color'])
    rough = N(nt, 'ShaderNodeMapRange'); rough.inputs[3].default_value = 0.88; rough.inputs[4].default_value = 0.12; L(nt, glass, rough.inputs[0]); L(nt, rough.outputs[0], bs.inputs['Roughness'])
    # lit rooms: the engine's own rules (CITY_F), driven each frame by the same JSON tracks: a lit fraction, the electric wave that
    # spreads from the street (cold while electricity is the subject), the old district's own cold light, the honey zone of 'hands' and 'minds'
    def par(name):
        v = N(nt, 'ShaderNodeValue'); PARAMS.setdefault(name, []).append(v.outputs[0]); return v.outputs[0]
    cold = N(nt, 'ShaderNodeAttribute', attribute_name='cold', attribute_type='GEOMETRY').outputs['Fac']; warmd = math_(nt, 'SUBTRACT', 1.0, cold)
    dist = lambda cx, cy: math_(nt, 'POWER', math_(nt, 'ADD', math_(nt, 'POWER', math_(nt, 'SUBTRACT', X, cx), 2.0), math_(nt, 'POWER', math_(nt, 'SUBTRACT', Y, cy), 2.0)), 0.5)
    wr = par('waveR'); wsm = N(nt, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); L(nt, dist(par('waveX'), par('waveY')), wsm.inputs[0]); L(nt, wr, wsm.inputs[1]); L(nt, math_(nt, 'ADD', wr, 60.0), wsm.inputs[2])
    inWave = math_(nt, 'MULTIPLY', math_(nt, 'SUBTRACT', 1.0, wsm.outputs[0]), math_(nt, 'GREATER_THAN', wr, -0.5))
    lt = math_(nt, 'ADD', par('lit'), math_(nt, 'MULTIPLY', inWave, math_(nt, 'SUBTRACT', par('waveLit'), PARAMS['lit'][-1])))
    lt = math_(nt, 'ADD', math_(nt, 'MULTIPLY', cold, math_(nt, 'MAXIMUM', lt, par('coldLit'))), math_(nt, 'MULTIPLY', warmd, lt))
    tr = par('tzR'); tsm = N(nt, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); L(nt, dist(par('tzX'), par('tzY')), tsm.inputs[0]); L(nt, tr, tsm.inputs[1]); L(nt, math_(nt, 'ADD', tr, par('tzF')), tsm.inputs[2])
    tz = math_(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', par('tzGain'), math_(nt, 'SUBTRACT', 1.0, tsm.outputs[0])), warmd)
    lt = math_(nt, 'ADD', lt, math_(nt, 'MULTIPLY', tz, math_(nt, 'SUBTRACT', math_(nt, 'MAXIMUM', lt, 0.6), lt)))
    bidn = N(nt, 'ShaderNodeAttribute', attribute_name='bid', attribute_type='GEOMETRY').outputs['Fac']
    cellv = N(nt, 'ShaderNodeCombineXYZ'); L(nt, math_(nt, 'ADD', math_(nt, 'FLOOR', gu), math_(nt, 'MULTIPLY', xface, 100.0)), cellv.inputs[0]); L(nt, fl, cellv.inputs[1]); L(nt, math_(nt, 'MULTIPLY', bidn, 997.0), cellv.inputs[2])
    n1 = N(nt, 'ShaderNodeTexWhiteNoise', noise_dimensions='3D'); L(nt, cellv.outputs[0], n1.inputs['Vector'])
    n2 = N(nt, 'ShaderNodeTexWhiteNoise', noise_dimensions='4D'); L(nt, cellv.outputs[0], n2.inputs['Vector']); n2.inputs['W'].default_value = 7.0
    # round 15 (r14 review B3: a random per-window checker of black and gold read as dated CG): rooms are lit in clusters, as people
    # live and work (a block of 3 bays by 2 floors is either in use or not), and fewer of them (world.city.windows.litScale scales the
    # JSON's lit fraction, so every story change of the lit fraction still plays, in proportion). Within a lit block 70% of rooms are on.
    LK = float(world['city']['windows'].get('litScale', 1.0))
    cellc = N(nt, 'ShaderNodeCombineXYZ'); L(nt, math_(nt, 'ADD', math_(nt, 'FLOOR', math_(nt, 'DIVIDE', gu, 3.0)), math_(nt, 'MULTIPLY', xface, 100.0)), cellc.inputs[0]); L(nt, math_(nt, 'FLOOR', math_(nt, 'DIVIDE', fl, 2.0)), cellc.inputs[1]); L(nt, math_(nt, 'MULTIPLY', bidn, 991.0), cellc.inputs[2])
    nc = N(nt, 'ShaderNodeTexWhiteNoise', noise_dimensions='3D'); L(nt, cellc.outputs[0], nc.inputs['Vector'])
    ltc = math_(nt, 'MINIMUM', math_(nt, 'MULTIPLY', lt, LK/0.7), 1.0)
    lit = math_(nt, 'MULTIPLY', math_(nt, 'LESS_THAN', nc.outputs['Value'], ltc), math_(nt, 'LESS_THAN', n1.outputs['Value'], 0.7)); warm = n2.outputs['Value']
    WC, WB, TC = lin(world['city']['windows']['color']), lin(world['city']['windows']['cold']), lin(world['city']['tint']['color'])
    wc = N(nt, 'ShaderNodeMixRGB'); wc.inputs[1].default_value = (*WC, 1); wc.inputs[2].default_value = (WC[0], WC[1] * 0.86, WC[2] * 0.7, 1); L(nt, warm, wc.inputs[0])
    c1 = N(nt, 'ShaderNodeMixRGB'); c1.inputs[2].default_value = (*WB, 1); L(nt, math_(nt, 'MAXIMUM', cold, math_(nt, 'MULTIPLY', par('waveCold'), math_(nt, 'MULTIPLY', inWave, warmd))), c1.inputs[0]); L(nt, wc.outputs[0], c1.inputs[1])
    c2 = N(nt, 'ShaderNodeMixRGB'); c2.inputs[2].default_value = (*TC, 1); L(nt, tz, c2.inputs[0]); L(nt, c1.outputs[0], c2.inputs[1])
    gain = math_(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', par('winGain'), math_(nt, 'ADD', warmd, math_(nt, 'MULTIPLY', cold, par('coldGain')))), math_(nt, 'ADD', 1.0, math_(nt, 'MULTIPLY', tz, 2.5)))
    room = N(nt, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); room.inputs[1].default_value = 0.78; room.inputs[2].default_value = 0.36; room.inputs[3].default_value = 0.8; room.inputs[4].default_value = 1.0; L(nt, fv, room.inputs[0])
    es = math_(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', glass, lit), math_(nt, 'ADD', 0.55, math_(nt, 'MULTIPLY', warm, 0.45))), math_(nt, 'MULTIPLY', room.outputs[0], gain))
    L(nt, c2.outputs[0], bs.inputs['Emission Color']); L(nt, math_(nt, 'MULTIPLY', es, env('SC_WIN', 1.0)), bs.inputs['Emission Strength'])
    L(nt, haze(nt, bs.outputs[0]), out.inputs[0])
    r = bpy.data.materials.new('roof%d' % k); rn = r.node_tree; rn.nodes.clear()
    ro = N(rn, 'ShaderNodeOutputMaterial'); rb = N(rn, 'ShaderNodeBsdfPrincipled'); rb.inputs['Roughness'].default_value = 0.95
    rz = N(rn, 'ShaderNodeTexNoise'); rz.inputs['Scale'].default_value = 0.06
    rm = N(rn, 'ShaderNodeMapRange'); rm.inputs[3].default_value = 0.8; rm.inputs[4].default_value = 1.2; L(rn, rz.outputs['Fac'], rm.inputs[0])
    rt = N(rn, 'ShaderNodeAttribute', attribute_name='tint', attribute_type='GEOMETRY')
    rc = N(rn, 'ShaderNodeMixRGB', blend_type='MIX'); rc.inputs[0].default_value = 0.35; rc.inputs[1].default_value = (*e['roof'], 1); L(rn, rt.outputs['Color'], rc.inputs[2])
    rc2 = N(rn, 'ShaderNodeMixRGB', blend_type='MULTIPLY'); rc2.inputs[0].default_value = 1; L(rn, rc.outputs[0], rc2.inputs[1]); L(rn, rm.outputs[0], rc2.inputs[2])
    L(rn, rc2.outputs[0], rb.inputs['Base Color']); L(rn, haze(rn, rb.outputs[0]), ro.inputs[0])
    return m, r

for k in bms:
    ob = bpy.data.objects['city%d' % k]; m, r = wall_mats(k); ob.data.materials.append(m); ob.data.materials.append(r)

def simple(name, color, rough=0.6, emis=None, strength=0.0):
    m = bpy.data.materials.new(name); nt = m.node_tree; nt.nodes.clear(); o = N(nt, 'ShaderNodeOutputMaterial')
    if emis:
        e = N(nt, 'ShaderNodeEmission'); e.inputs['Color'].default_value = (*emis, 1); e.inputs['Strength'].default_value = strength; L(nt, e.outputs[0], o.inputs[0]); return m, nt, None
    b = N(nt, 'ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough
    L(nt, haze(nt, b.outputs[0]), o.inputs[0]); return m, nt, b

def link_mesh(name, bb, mat, smooth=False):
    me = bpy.data.meshes.new(name); bb.to_mesh(me); bb.free(); ob = bpy.data.objects.new(name, me); ob.data.materials.append(mat); S.collection.objects.link(ob)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    return ob

# ground: warm slate streets with a soft mottle
bpy.ops.mesh.primitive_plane_add(size=1); gnd = bpy.context.object; gnd.scale = (60000, 60000, 1)   # far past the haze line, so no edge of the land shows
gm, gt, gb = simple('ground', (0.13, 0.12, 0.12), 0.6)
gnz = N(gt, 'ShaderNodeTexNoise'); gnz.inputs['Scale'].default_value = 0.05
gmr = N(gt, 'ShaderNodeMapRange'); gmr.inputs[3].default_value = 0.11; gmr.inputs[4].default_value = 0.16; L(gt, gnz.outputs['Fac'], gmr.inputs[0])
gcol = N(gt, 'ShaderNodeCombineColor'); L(gt, gmr.outputs[0], gcol.inputs[0]); L(gt, math_(gt, 'MULTIPLY', gmr.outputs[0], 0.94), gcol.inputs[1]); L(gt, math_(gt, 'MULTIPLY', gmr.outputs[0], 0.92), gcol.inputs[2])
L(gt, gcol.outputs[0], gb.inputs['Base Color']); gnd.data.materials.append(gm)

av = world['city']['avenue']; AVZ, AVW = av['z'], av['width']
pv = bmesh.new()
for sgn in (-1, 1):   # pavements: 5 m strips at each kerb, 15 cm high
    bmesh.ops.create_cube(pv, size=1, matrix=Matrix.Translation(((X0 + X1) / 2, -(AVZ + sgn * (AVW / 2 - 2.5)), 0.075)) @ Matrix.Diagonal((X1 - X0, 5, 0.15, 1)))
link_mesh('pave', pv, simple('pave', (0.42, 0.38, 0.34), 0.8)[0])

# the street lights and their pools are the engine's (JSON city.lights, animated with the story), so none are modelled here

# trees along the avenue: one every 11 m on each pavement, between the lamps; three overlapping crowns each
tb, kb = bmesh.new(), bmesh.new()
for x in range(X0 + 14, X1, 11):
    for sgn in (-1, 1):
        if sgn < 0 and (630 <= x <= 870 or -345 <= x <= -255): continue   # no trees in front of the shopfronts of act 2 or the 2017 window: the camera passes there
        y = -(AVZ + sgn * (AVW / 2 - 3.2)); s = 0.85 + 0.3 * hsh(x, sgn + 2, 21)          # one planting: within 15% of each other
        bmesh.ops.create_cone(kb, cap_ends=True, segments=6, radius1=0.22 * s, radius2=0.15 * s, depth=4.2 * s, matrix=Matrix.Translation((x, y, 2.1 * s)))
        for dx, dy, dz, r in ((0, 0, 6.2, 2.8), (1.3, 0.6, 5.4, 2.1), (-1.2, -0.5, 5.6, 2.2)):
            bmesh.ops.create_icosphere(tb, subdivisions=2, radius=r * s, matrix=Matrix.Translation((x + dx * s, y + dy * s, dz * s)) @ Matrix.Diagonal((1, 1, 0.82, 1)))
tm, tnt, tbs = simple('leaf', (0.30, 0.36, 0.18), 0.75)
tn = N(tnt, 'ShaderNodeTexNoise'); tn.inputs['Scale'].default_value = 1.4; tn.inputs['Detail'].default_value = 3
tr = N(tnt, 'ShaderNodeValToRGB'); tr.color_ramp.elements[0].color = (0.20, 0.26, 0.12, 1); tr.color_ramp.elements[1].color = (0.46, 0.50, 0.26, 1)
L(tnt, tn.outputs['Fac'], tr.inputs[0]); L(tnt, tr.outputs[0], tbs.inputs['Base Color'])
link_mesh('crowns', tb, tm, smooth=True); link_mesh('trunks', kb, simple('bark', (0.16, 0.11, 0.08), 0.9)[0])

if ROOM:
    import room2017
    room2017.build(S, b3, N, L, math_, haze, simple, link_mesh)

# ---------------- round 19: the electric grid (world.grid, written by tools/author/round19_layer.py) ----------------
# the power station's hall, a high-voltage line on four lattice pylons, the street poles along the avenue's north curb, the wires between
# them and the service drops into the buildings: the same points the current (population 'electron') runs along, so it always runs on a
# wire that is there. Steel and wood in the city's own darks; the wires a little thicker than life (0.12 m) so they read at 640 px.
G = world.get('grid')
if G:
    steel = bpy.data.materials.new('steel'); steel.diffuse_color = (0.16, 0.16, 0.18, 1); steel.use_nodes = True
    steel.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.16, 0.16, 0.18, 1); steel.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.6
    wood = bpy.data.materials.new('wood'); wood.use_nodes = True; wood.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.20, 0.14, 0.10, 1)
    def rod(a, b, r, mat):   # a cylinder from a to b (three.js coords)
        A, Bv = b3(a), b3(b); d = Bv - A; L = d.length
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=r, depth=L, location=(A + Bv)/2)
        o = bpy.context.object; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.data.materials.append(mat); return o
    def wire(pts, r=0.12):
        cu = bpy.data.curves.new('w', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 1
        sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
        for k, q in enumerate(pts): v = b3(q); sp.points[k].co = (v.x, v.y, v.z, 1)
        o = bpy.data.objects.new('w', cu); o.data.materials.append(steel); S.collection.objects.link(o); return o
    def sagp(a, b, d, n=8): return [[a[0] + (b[0]-a[0])*k/n, a[1] + (b[1]-a[1])*k/n - d*4*(k/n)*(1-k/n), a[2] + (b[2]-a[2])*k/n] for k in range(n + 1)]
    HL = G['plant']['hall']
    # round 19 second review B8 (1:10-1:22: the plant read as four lit tower blocks, with no plant body and no pylons): the turbine hall is
    # brick, lighter than the city's darks so it reads as a long low body at the foot of the stacks; the pylons are drawn at the size of the
    # big lattice towers of a 400 kV line (55 m, a 12 m base, two cross-arms), with members thick enough to survive the 640 px paint
    brick = bpy.data.materials.new('brick'); brick.use_nodes = True
    brick.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.36, 0.20, 0.15, 1); brick.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.8
    bpy.ops.mesh.primitive_cube_add(size=1, location=b3([HL['x'], HL['h']/2, HL['z']])); hall = bpy.context.object; hall.scale = (HL['w'], HL['d'], HL['h']); hall.data.materials.append(brick)
    PH = G['pylonHeight']; tops = []; BW = G.get('pylonBase', 4.0); LR = G.get('pylonMember', 0.35)
    galv = bpy.data.materials.new('galv'); galv.use_nodes = True   # galvanised steel, pale against the dark roofs, so the towers read as towers
    galv.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.55, 0.55, 0.60, 1); galv.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.5
    for q in G['pylons']:
        x, z = q[0], q[2]
        for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            rod([x + sx*BW, 0, z + sz*BW], [x + sx*1.2, PH, z + sz*1.2], LR, galv)
        for hh in [PH*f for f in (0.2, 0.4, 0.6, 0.8)]:   # braces
            w = BW - (BW - 1.2)*hh/PH
            for (ax, az), (bx, bz) in (((-w, -w), (w, -w)), ((w, -w), (w, w)), ((w, w), (-w, w)), ((-w, w), (-w, -w))):
                rod([x + ax, hh, z + az], [x + bx, hh, z + bz], LR*0.6, galv)
        for arm_h, arm_w in ((PH - 4, 9.0), (PH - 14, 7.0)):   # the cross-arms (across the line's direction is close to x here)
            rod([x - arm_w, arm_h, z], [x + arm_w, arm_h, z], LR*0.8, galv)
        tops.append([x, PH - 2.0, z])
    sub = G['substation']; prev = [sub[0], 14.0, sub[2]]
    for t in tops:
        for off in (-6.0, 0.0, 6.0):
            wire(sagp([prev[0] + off, prev[1], prev[2]], [t[0] + off, t[1], t[2]], 0 if prev[1] == 14.0 else 3.0))
        prev = t
    POH = G['poleHeight']; pts = []
    for q in G['poles']:
        rod([q[0], 0, q[2]], [q[0], POH + 0.4, q[2]], 0.18, wood); rod([q[0] - 0.9, POH, q[2]], [q[0] + 0.9, POH, q[2]], 0.08, wood)
        pts.append([q[0], POH, q[2]])
    wire(sagp(prev, pts[0], 2.0))
    for a, b in zip(pts, pts[1:]): wire(sagp(a, b, 0.5, 12), 0.06)   # round 19: 12 segments a span (6 showed kinks from close by)
    for d in G['drops']: wire(d['points'], 0.04)

# ---------------- sky and light: the engine's own sky (engine/world.js SKY_F, JSON sky), so the cut between engine and render is invisible ----------------
sky = world['sky']; gd = sky['glowDir']; GD = b3(gd).normalized()
wd = bpy.data.worlds.new('sky'); S.world = wd; wt = wd.node_tree; wt.nodes.clear()
wo = N(wt, 'ShaderNodeOutputWorld'); tc = N(wt, 'ShaderNodeTexCoord')
nrm = N(wt, 'ShaderNodeVectorMath', operation='NORMALIZE'); L(wt, tc.outputs['Generated'], nrm.inputs[0])
sz = N(wt, 'ShaderNodeSeparateXYZ'); L(wt, nrm.outputs[0], sz.inputs[0]); yv = sz.outputs[2]
yc = math_(wt, 'POWER', math_(wt, 'MAXIMUM', math_(wt, 'MINIMUM', yv, 1.0), 0.0), 0.55)
base = N(wt, 'ShaderNodeMixRGB'); base.inputs[1].default_value = (*lin(sky['horizon']), 1); base.inputs[2].default_value = (*lin(sky['top']), 1); L(wt, yc, base.inputs[0])
dt = N(wt, 'ShaderNodeVectorMath', operation='DOT_PRODUCT'); dt.inputs[1].default_value = tuple(GD); L(wt, nrm.outputs[0], dt.inputs[0])
sm = N(wt, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); sm.inputs[1].default_value = 0.35; sm.inputs[2].default_value = -0.02; L(wt, yv, sm.inputs[0])
gk = math_(wt, 'MULTIPLY', math_(wt, 'POWER', math_(wt, 'MAXIMUM', dt.outputs['Value'], 0.0), 6.0), sm.outputs[0])
glow = N(wt, 'ShaderNodeMixRGB', blend_type='ADD'); glow.inputs[2].default_value = (*lin(sky['glow']), 1); L(wt, gk, glow.inputs[0]); L(wt, base.outputs[0], glow.inputs[1])
hz = N(wt, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); hz.inputs[1].default_value = 0.06; hz.inputs[2].default_value = -0.01; L(wt, yv, hz.inputs[0])
skyc = N(wt, 'ShaderNodeMixRGB'); skyc.inputs[2].default_value = (*FOGC, 1); L(wt, hz.outputs[0], skyc.inputs[0]); L(wt, glow.outputs[0], skyc.inputs[1])
bg = N(wt, 'ShaderNodeBackground'); L(wt, skyc.outputs[0], bg.inputs['Color'])
# the light the sky throws on the city: the same colours, lifted (SOFT.md: nothing in shadow is black)
amb = N(wt, 'ShaderNodeBackground'); amb.inputs['Strength'].default_value = env('SC_AMB', 2.2); L(wt, skyc.outputs[0], amb.inputs['Color'])
lp = N(wt, 'ShaderNodeLightPath'); mxw = N(wt, 'ShaderNodeMixShader'); L(wt, lp.outputs['Is Camera Ray'], mxw.inputs[0]); L(wt, amb.outputs[0], mxw.inputs[1]); L(wt, bg.outputs[0], mxw.inputs[2]); L(wt, mxw.outputs[0], wo.inputs[0])
# the afterglow: the sun is just down in the west (sky.glowDir); a low, wide, warm light still rakes the faces that look west
sd = b3([gd[0], 0.05, gd[2]]).normalized()
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = env('SC_SUN', 1.1); sun.color = tuple(min(1.0, v / max(lin(sky['glow']))) for v in lin(sky['glow'])); sun.angle = math.radians(8.0)
so = bpy.data.objects.new('sun', sun); S.collection.objects.link(so); so.rotation_euler = (-sd).to_track_quat('-Z', 'Y').to_euler()

def sampleV(keys, t):   # a JSON vector track (a list of numbers per key)
    k = sorted([[camsim.resolve(x[0]), x[1], x[2] if len(x) > 2 else 'inoutquint'] for x in keys], key=lambda z: z[0])
    if t <= k[0][0]: return k[0][1]
    for a, b in zip(k, k[1:]):
        if t <= b[0]:
            e = camsim.EASE.get(b[2], camsim.EASE['inoutquint'])((t - a[0]) / max(1e-9, b[0] - a[0])); return [x + (y - x) * e for x, y in zip(a[1], b[1])]
    return k[-1][1]

def sample1(keys, t):   # a JSON scalar track at film time t, exactly as the engine samples it (camsim's eases, default inoutquint)
    k = sorted([[camsim.resolve(x[0]), x[1], x[2] if len(x) > 2 else 'inoutquint'] for x in keys], key=lambda z: z[0])
    if t <= k[0][0]: return k[0][1]
    for a, b in zip(k, k[1:]):
        if t <= b[0]:
            u = (t - a[0]) / max(1e-9, b[0] - a[0]); return a[1] + (b[1] - a[1]) * camsim.EASE.get(b[2], camsim.EASE['inoutquint'])(u)
    return k[-1][1]

# ---------------- camera: the film's own (engine/world.js), sampled by camsim ----------------
cam = bpy.data.cameras.new('cam'); cam.sensor_fit = 'VERTICAL'
fov = world['camera']['fov']; cam.angle_y = math.radians(float(fov if not isinstance(fov, list) else 40))
cam.clip_start = 0.5; cam.clip_end = 20000; co = bpy.data.objects.new('cam', cam); S.collection.objects.link(co); S.camera = co
P, T, _ = camsim.camera(world)

S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = SPP; S.cycles.use_denoising = True; S.cycles.use_adaptive_sampling = True
S.cycles.max_bounces = 3; S.cycles.diffuse_bounces = 1; S.cycles.glossy_bounces = 1; S.cycles.transmission_bounces = 0; S.cycles.volume_bounces = 0
S.render.resolution_x = W; S.render.resolution_y = H; S.render.resolution_percentage = 100
S.view_settings.view_transform = 'Standard'; S.view_settings.look = 'None'; S.view_settings.exposure = env('SC_EXP', 0.0)
# round 19 (Hadi, Dec 21: "show the edges of the buildings so that the buildings look like buildings ... right now it just looks a sea
# of windows"): a soft light line on every building's silhouette, roofline and corner, found where the surface normal turns (an edge
# pass on the render's normals, so window panes, which share their wall's normal, draw none) and where depth jumps (a roof against the
# street behind it). The line is a light warm stone tone, not black (soft, not the sharpest contrast), and fades with distance as the
# haze does: full up to SC_EDGE_NEAR, gone by SC_EDGE_FAR, so the near blocks read as buildings and the far city stays air.
# (Freestyle was tried first: its far strokes left dark specks along the skyline.)  SC_EDGE sets the strength (0 = off).
EDGE = env('SC_EDGE', 0.32)
if EDGE > 0:   # Blender 5 compositor: a node group set as the scene's compositing group
    vl = S.view_layers[0]; vl.use_pass_normal = True; vl.use_pass_z = True
    ng = bpy.data.node_groups.new('edges', 'CompositorNodeTree'); S.compositing_node_group = ng
    ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    N = ng.nodes.new; Lk = ng.links.new
    rl = N('CompositorNodeRLayers'); rl.scene = S; out = N('NodeGroupOutput')
    def math(op, a, b=None, clamp=False):
        m = N('ShaderNodeMath'); m.operation = op; m.use_clamp = clamp
        (Lk(a, m.inputs[0]) if not isinstance(a, (int, float)) else setattr(m.inputs[0], 'default_value', a))
        if b is not None: (Lk(b, m.inputs[1]) if not isinstance(b, (int, float)) else setattr(m.inputs[1], 'default_value', b))
        return m.outputs[0]
    def rng(v, a, b, c, d):
        m = N('ShaderNodeMapRange'); m.clamp = True; Lk(v, m.inputs['Value'])
        m.inputs['From Min'].default_value = a; m.inputs['From Max'].default_value = b; m.inputs['To Min'].default_value = c; m.inputs['To Max'].default_value = d
        return m.outputs['Result']
    def sobel(img):
        f = N('CompositorNodeFilter'); f.inputs['Type'].default_value = 'Sobel'; Lk(img, f.inputs['Image'])
        g = N('CompositorNodeRGBToBW'); Lk(f.outputs['Image'], g.inputs['Image']); return g.outputs['Val']
    en = sobel(rl.outputs['Normal'])
    ez = math('MULTIPLY', sobel(math('LOGARITHM', rl.outputs['Depth'], 2.718281828)), env('SC_EDGE_Z', 1.5))
    e = rng(math('MAXIMUM', en, ez), env('SC_EDGE_LO', 0.25), env('SC_EDGE_HI', 2.0), 0.0, 1.0)
    fade = rng(rl.outputs['Depth'], env('SC_EDGE_NEAR', 150.0), env('SC_EDGE_FAR', 1100.0), 1.0, 0.0)
    fac = math('MULTIPLY', math('MULTIPLY', e, fade), EDGE, clamp=True)
    mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MIX'
    Lk(fac, mx.inputs[0]); Lk(rl.outputs['Image'], mx.inputs[6])
    mx.inputs[7].default_value = (env('SC_EDGE_R', 0.93), env('SC_EDGE_G', 0.84), env('SC_EDGE_B', 0.70), 1)
    Lk(mx.outputs[2], out.inputs[0])
S.render.image_settings.file_format = 'PNG'; S.render.use_persistent_data = True   # the city is built once; only the camera moves between frames
os.makedirs(OUT, exist_ok=True)
n = 0; t = T0
while t < T1 - 1e-6:
    p, q = b3(P(t)), b3(T(t)); co.location = p; co.rotation_euler = (q - p).to_track_quat('-Z', 'Y').to_euler()
    fd = sample1(world['fog']['density'], t) if isinstance(world['fog']['density'], list) else world['fog']['density']
    for hn in HAZE_NODES: hn.inputs[1].default_value = fd
    wi = world['city']['windows']; wv = wi.get('wave') or {}; tn = world['city'].get('tint') or {}
    sv = lambda tr, d: (sample1(tr, t) if isinstance(tr, list) else (tr if tr is not None else d))
    zone = sampleV(tn['zone'], t) if tn.get('zone') else [0, 0, 0, 0]
    vals = dict(lit=sv(wi.get('lit'), 0.3), waveX=wv.get('center', [0, 0])[0], waveY=-wv.get('center', [0, 0])[1], waveR=sv(wv.get('radius'), -1), waveLit=sv(wv.get('lit'), 0.6),
                winGain=sv(wi.get('gain'), 1), coldGain=sv(wi.get('coldGain'), 1), coldLit=sv(wi.get('coldLit'), 0), waveCold=sv(wi.get('waveCold'), 0),
                tzGain=sv(tn.get('gain'), 0), tzX=zone[0], tzY=-zone[1], tzR=zone[2], tzF=max(zone[3], 1e-3))
    for k_, socks in PARAMS.items():
        for so_ in socks: so_.default_value = vals[k_]
    fn = os.path.join(OUT, 'f%05d.png' % round(t * FPS))
    if not os.path.exists(fn):
        S.render.filepath = fn; bpy.ops.render.render(write_still=True)
    n += 1; t = T0 + n / FPS
print('done', n)
