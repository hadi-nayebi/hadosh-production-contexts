"""Quadrillion stage 3: the stage pieces shared by the style frames (city, terrain, river, sea, the deck's underside),
built from the one world (studio/scripts/boards/world.py) so every frame stands in the same place as the boards.

Look rules (style-guide.md):
- buildings are soft-edged blocks: chamfered vertical corners and a chamfered roof edge (about 1.2 m, never a sharp
  box), so at every distance the skyline reads as buildings with soft edges, not a sea of windows;
- windows are a procedural pattern in the shader, lit in clusters at 45 %, warm grey-gold, dimmer than any character,
  and they dissolve into the facade's average tone beyond 1.2-2 km (no individual windows far off);
- the stage is pre-lit (emission only): sky dome from above, honey from the deck above, afterglow from the west, a
  height falloff for the street-level shade, then the distance haze. The asset stage bakes this or keeps it analytic.
"""
import math
import numpy as np
import bpy
import sflib as L
from sflib import PAL, NB, lin

import world as Wd

KIND = dict(old=0, mid=1, new=2, town=1, bay=1, village=1)


# ------------------------------------------------------------------ materials
def mat_stage(name='stage_city', haze=PAL['haze'], haze_D=6000.0, haze_max=0.85, honey_from_above=0.22, sky=0.42, roof_sky=0.30,
              lit_frac=0.45, win_fade=(1200.0, 2200.0), win_gain=1.0, night=0.0):
    """the city's facades and roofs (vertex/face attributes: col, rcol, bid, kind, bh)"""
    m, b = L.new_material(name)
    geo = b.geo()
    N = geo.outputs['Normal']
    P = geo.outputs['Position']
    nx, ny, nz = b.sep(N)
    px, py, pz = b.sep(P)
    col = b.attr('col').outputs['Color']
    rcol = b.attr('rcol').outputs['Color']
    bid = b.attr('bid').outputs['Fac']
    kind = b.attr('kind').outputs['Fac']
    bh = b.attr('bh').outputs['Fac']
    roof = b.smooth(0.55, 0.8, nz)                                   # roof and roof chamfer
    rv = b.add(0.72, b.mul(0.42, b.white(b.comb(bid, 5.0, 2.0))))                  # roofs vary more (slate, tar, tile)
    alb = b.mix(roof, col, b.cscale(rcol, rv))
    alb = b.cscale(alb, b.add(0.90, b.mul(0.18, b.white(b.comb(bid, 3.0, 1.0)))))   # each building its own tone
    # facade coordinates: u along the wall, v up
    ax = b.math('GREATER_THAN', b.math('ABSOLUTE', nx), b.math('ABSOLUTE', ny))
    u = b.add(b.mul(ax, py), b.mul(b.sub(1.0, ax), px))
    # per kind: floor height and window pitch (old 2.9/2.4, mid 3.2/3.0, new 3.3/3.2)
    k1 = b.math('GREATER_THAN', kind, 0.5)
    k2 = b.math('GREATER_THAN', kind, 1.5)
    fh = b.add(2.9, b.add(b.mul(k1, 0.3), b.mul(k2, 0.1)))
    pw = b.add(2.4, b.add(b.mul(k1, 0.6), b.mul(k2, 0.2)))
    fu = b.math('FRACT', b.math('DIVIDE', u, pw))
    fv = b.math('FRACT', b.math('DIVIDE', pz, fh))
    floor_i = b.math('FLOOR', b.math('DIVIDE', pz, fh))
    col_i = b.math('FLOOR', b.math('DIVIDE', u, pw))
    ww = b.add(0.19, b.mul(k2, 0.03))                                # half window width (fraction of pitch)
    inu = b.sub(1.0, b.smooth(b.sub(ww, 0.035), ww, b.math('ABSOLUTE', b.sub(fu, 0.5))))
    inv = b.mul(b.smooth(0.28, 0.33, fv), b.sub(1.0, b.smooth(0.82, 0.87, fv)))
    above_ground = b.math('GREATER_THAN', floor_i, 0.5)
    below_top = b.math('LESS_THAN', pz, b.sub(bh, 1.2))
    wmask = b.mul(b.mul(b.mul(inu, inv), b.mul(above_ground, below_top)), b.sub(1.0, roof))
    # lit in clusters: a window is lit when its cluster's hash (building, floor pair, column triple) is under lit_frac,
    # with a second finer hash so clusters are ragged, never solid rectangles
    cl = b.white(b.comb(bid, b.math('FLOOR', b.mul(floor_i, 0.5)), b.math('FLOOR', b.mul(col_i, 0.34))))
    fine = b.white(b.comb(bid, floor_i, col_i), w=7.0)
    lit = b.mul(b.math('LESS_THAN', cl, lit_frac), b.math('LESS_THAN', fine, 0.82))
    wl = b.mix(b.mul(fine, 0.6), PAL['win_lit'], PAL['win_warm'])
    dark = b.mix(0.35, b.cscale(alb, 0.74), PAL['win_dark'])
    wcol = b.mix(lit, dark, wl)
    # far away the windows dissolve into the facade's average tone
    dist = b.camdist()
    near = b.sub(1.0, b.smooth(win_fade[0], win_fade[1], dist))
    avgw = b.mix(lit_frac*0.82*0.6, PAL['win_dark'], PAL['win_lit'])
    favg = b.mix(0.22*(1.0-0.0), alb, avgw)
    fw = b.mix(b.mul(wmask, win_gain), alb, wcol)
    alb2 = b.mix(near, favg, fw)
    alb2 = b.mix(roof, alb2, alb)
    # light: sky dome (more on roofs), honey from the deck above, afterglow on west faces, street-level shade
    sky_t = b.add(sky, b.mul(roof_sky, b.math('MAXIMUM', nz, 0.0)))
    hf = b.smooth(0.0, b.math('MAXIMUM', bh, 1.0), pz)
    occl = b.add(0.70, b.mul(0.30, hf))
    cor = b.mul(b.smooth(b.sub(bh, 1.5), b.sub(bh, 1.1), pz), b.sub(1.0, b.smooth(b.sub(bh, 0.75), b.sub(bh, 0.55), pz)))
    light = b.mul(b.mul(sky_t, occl), b.add(1.0, b.mul(0.12, b.mul(cor, b.sub(1.0, roof)))))   # a cornice line catching the light
    c = b.cscale(alb2, light)
    c = b.cadd(c, b.cscale(b.cmul(alb, PAL['cloud_glow']), b.mul(honey_from_above, b.math('MAXIMUM', nz, 0.0))))
    c = b.cadd(c, b.cscale(b.cmul(alb, PAL['afterglow']), b.mul(0.22, b.math('MAXIMUM', b.mul(nx, -1.0), 0.0))))
    # lit windows keep their own light (not shaded by the sky term)
    c = b.mix(b.mul(b.mul(wmask, lit), near), c, b.cscale(wcol, 0.62+0.0*win_gain))
    c = L.hazed(b, c, haze=haze, D=haze_D, mx=haze_max)
    b.out_emission(c)
    return m


def mat_ground(name='stage_ground', haze=PAL['haze'], haze_D=7000.0, haze_max=0.9, light=0.85, fields=0.0, far_haze=None):
    """the ground: vertex colour (street, land, meadow, hills, sea), a slow noise, and outside the city a patchwork of
    fields (Voronoi cells 150-450 m, muted sage, ochre and brown, +-8 %) so open land reads as land from the air"""
    m, b = L.new_material(name)
    g = b.attr('gcol').outputs['Color']
    geo = b.geo()
    nz = b.sep(geo.outputs['Normal'])[2]
    n = b.noise(geo.outputs['Position'], 0.004, detail=3.0)
    c = b.cscale(g, b.mul(b.mul(light, b.add(0.75, b.mul(0.25, nz))), b.add(0.93, b.mul(0.14, n))))
    if fields > 0:
        px, py, pz = b.sep(geo.outputs['Position'])
        vn = b.node('ShaderNodeTexVoronoi', voronoi_dimensions='2D', feature='F1')
        b._set(vn.inputs['Vector'], b.comb(px, py, 0.0)); b._set(vn.inputs['Scale'], 1.0/300.0)
        cc_ = vn.outputs['Color']
        tint = b.mix(b.sep(cc_)[0], '#8E9A7C', '#A8956E')
        tint = b.mix(b.sep(cc_)[1], tint, '#8A7462')
        out = b.attr('outer').outputs['Fac']
        c = b.mix(b.mul(out, fields), c, b.cmul(c, b.cscale(tint, 1.35)))
    c = L.hazed(b, c, haze=haze, D=haze_D, mx=haze_max)
    if far_haze:                                   # (colour, start m, distance m): the far land dissolves into the horizon
        c = L.hazed(b, c, haze=far_haze[0], D=far_haze[2], mx=0.95, start=far_haze[1])
    b.out_emission(c)
    return m


def mat_water(name='stage_water', near_col='#3F4560', refl_near='#4A4048', refl_far=PAL['afterglow'], far=(2500.0, 12000.0),
              haze=PAL['haze'], haze_D=9000.0, haze_max=0.6):
    """calm dusk water, no ray-traced reflection: what it reflects is set by view distance (near: the shaded air under
    the deck, far: the afterglow band), weighted by the grazing angle (Schlick), broken by ripples stretched across
    the line of sight (so it reads as water, never as a road)"""
    m, b = L.new_material(name)
    geo = b.geo()
    fac = b.math('ABSOLUTE', b.dot(geo.outputs['Normal'], geo.outputs['Incoming']))
    sch = b.add(0.08, b.mul(0.92, b.math('POWER', b.sub(1.0, fac), 4.0)))
    d = b.camdist()
    refl = b.mix(b.smooth(far[0], far[1], d), refl_near, refl_far)
    px, py, pz = b.sep(geo.outputs['Position'])
    rip = b.noise(b.comb(b.mul(px, 0.35), b.mul(py, 0.02), 0.0), 1.0, detail=3.0, rough=0.6)
    rip2 = b.noise(b.comb(b.mul(px, 0.05), b.mul(py, 0.004), 3.0), 1.0, detail=2.0)
    sch = b.mul(sch, b.add(0.55, b.add(b.mul(0.6, rip), b.mul(0.35, rip2))))
    c = b.mix(b.clamp01(sch), near_col, refl)
    c = L.hazed(b, c, haze=haze, D=haze_D, mx=haze_max)
    b.out_emission(c)
    return m


def mat_trees(name='stage_trees', col='#4E5A48', haze=PAL['haze'], haze_D=6000.0, haze_max=0.85):
    m, b = L.new_material(name)
    geo = b.geo()
    nx, ny, nz = b.sep(geo.outputs['Normal'])
    lt = b.add(0.55, b.add(b.mul(0.35, b.math('MAXIMUM', nz, 0.0)), b.mul(0.15, b.math('MAXIMUM', b.mul(nx, -1.0), 0.0))))
    n = b.noise(geo.outputs['Position'], 0.6, detail=2.0)
    c = b.cscale(b.mix(n, col, L.mix_hex(col, '#6B7558', 0.6)), lt)
    c = b.cadd(c, b.cscale(PAL['cloud_glow'], b.mul(0.04, b.math('MAXIMUM', nz, 0.0))))
    c = L.hazed(b, c, haze=haze, D=haze_D, mx=haze_max)
    b.out_emission(c)
    return m


def river_trees(name, mat, x0=1590.0, x1=-2600.0, spacing=10.5):
    """trees line the river (shot plan 2.1): one row on each bank, crowns 3-4.5 m, deterministic spacing and size"""
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    proto = np.array([v.co[:] for v in bm.verts]); pf = np.array([[v.index for v in f.verts] for f in bm.faces])
    bm.free()
    V, F = [], []
    k = 0
    for side in (-1, 1):
        x = x0
        j = 0
        while x > x1:
            yc, w = Wd.river_y(x), Wd.river_w(x)
            y = yc+side*(w/2+5.0+1.5*L.hsh(j, side, 31))
            r = 3.0+1.5*L.hsh(j, side, 32)
            zc = 4.0+r*0.9+1.2*L.hsh(j, side, 33)
            sc = np.array([r, r, r*0.85])
            V.append(proto*sc+np.array([x, y, zc])); F.append(pf+k*len(proto)); k += 1
            # trunk-less: a second smaller lobe for an irregular crown
            r2 = r*0.6
            V.append(proto*np.array([r2, r2, r2*0.85])+np.array([x+0.9*r*(L.hsh(j, side, 34)-0.5), y+side*0.5*r, zc+0.5*r]))
            F.append(pf+k*len(proto)); k += 1
            x -= spacing*(0.8+0.4*L.hsh(j, side, 35)); j += 1
    return L.mesh_obj(name, np.concatenate(V), np.concatenate(F).astype(np.int32), mat=mat, smooth=True)


# ------------------------------------------------------------------ city
def soft_block(x0, x1, y0, y1, h, c=1.2, z0=0.0):
    """a block with chamfered vertical corners and a chamfered roof edge: 24 verts. Returns verts, wall quads,
    roof-chamfer quads, roof octagon"""
    w, d = x1-x0, y1-y0
    c = min(c, 0.2*w, 0.2*d, 0.25*h)
    fp = [(x0+c, y0), (x1-c, y0), (x1, y0+c), (x1, y1-c), (x1-c, y1), (x0+c, y1), (x0, y1-c), (x0, y0+c)]
    cx, cy = (x0+x1)/2, (y0+y1)/2
    V = [(x, y, z0) for (x, y) in fp]+[(x, y, h-c) for (x, y) in fp]
    ins = []
    for (x, y) in fp:
        dx, dy = cx-x, cy-y
        n = math.hypot(dx, dy)
        k = c*1.0/max(n, 1e-6)
        ins.append((x+dx*k*0.9, y+dy*k*0.9, h))
    V += ins
    walls = [(i, (i+1) % 8, 8+(i+1) % 8, 8+i) for i in range(8)]
    cham = [(8+i, 8+(i+1) % 8, 16+(i+1) % 8, 16+i) for i in range(8)]
    roof = [tuple(16+i for i in range(8))]
    return V, walls, cham, roof


def city_mesh(name, buildings, mat, chamfer=1.2):
    V, Q, O = [], [], []
    fa = dict(col=[], rcol=[], bid=[], kind=[], bh=[])
    oa = dict(col=[], rcol=[], bid=[], kind=[], bh=[])
    for b in buildings:
        v, walls, cham, roof = soft_block(b.x0, b.x1, b.y0, b.y1, b.h, c=chamfer)
        base = len(V)
        V += v
        for f in walls+cham:
            Q.append([base+i for i in f])
        for f in roof:
            O.append([base+i for i in f])
        col = lin(b.col)[:3]; rc = lin(b.roof)[:3]
        bid = float((b.i*7919+b.j*104729) % 9973)
        for (store, n) in ((fa, len(walls)+len(cham)), (oa, 1)):
            store['col'] += [col]*n; store['rcol'] += [rc]*n; store['bid'] += [bid]*n
            store['kind'] += [KIND.get(b.kind, 1)]*n; store['bh'] += [b.h]*n
    Q = np.array(Q, np.int32); O = np.array(O, np.int32)
    attrs = {}
    for k in fa:
        arr = np.concatenate([np.array(fa[k], np.float32), np.array(oa[k], np.float32)])
        attrs[k] = ('FACE', arr)
    return L.mesh_obj(name, np.array(V, np.float32), [Q, O], attrs=attrs, mat=mat)


def visible_buildings(cam, maxd=9000.0, margin_px=200.0):
    out = []
    for b in Wd.CITY:
        c = b.c
        cc = cam.to_cam(np.array([c[0], c[1], b.h]))
        d = float(np.hypot(c[0]-cam.pos[0], c[1]-cam.pos[1]))
        if d > maxd or cc[2] < 1.0:
            # allow buildings partly in front of the lens
            if cc[2] < -60 or d > maxd:
                continue
        if cc[2] > 1.0:
            x = cc[0]/cc[2]*cam.fpx
            if abs(x) > L.W/2+margin_px+(b.x1-b.x0)*cam.fpx/cc[2]:
                continue
        out.append(b)
    return out


# ------------------------------------------------------------------ terrain
def hills(X, Y):
    """the western hills (world.draw_hills): a near ridge at x -3.6 km (crest 165 m) and a far ridge at -6.5 km (150 m),
    as soft ridges with low rolling land beyond, cut by the river's valley (the river comes from the hills in the west,
    shot plan 2.1): the valley is where the afterglow slit shows under the deck's far edge"""
    r1 = 165.0*(0.75+0.25*np.sin(Y/1300.0+1.3))*np.exp(-((X-(-3600.0+300*np.sin(Y/900.0)))/650.0)**2)
    r2 = 150.0*(0.75+0.25*np.sin(Y/1700.0+0.4))*np.exp(-((X-(-6500.0+400*np.sin(Y/1200.0+1.0)))/900.0)**2)
    roll = 35.0*(1.0/(1.0+np.exp((X+5000.0)/800.0)))*(0.6+0.4*np.sin(X/2300.0+Y/3100.0))
    z = np.maximum(np.maximum(r1, r2), roll)
    ry = np.vectorize(Wd.river_y)(X) if X.size < 2e6 else -60.0
    wv = 500.0+0.12*np.maximum(-X, 0.0)
    valley = 1.0-0.85*np.exp(-((Y-ry)/wv)**2)
    return z*valley


def ground_colour(X, Y, Z, land=None):
    land = land or PAL['street']
    C = np.empty(X.shape+(3,), np.float32)
    C[:] = lin(land)[:3]
    out = (X < -1300.0) | (np.abs(Y) > 1600.0)
    C[out] = lin(PAL['land'])[:3]
    meadow = (X > Wd.BREAK_X[0]) & (X < Wd.BREAK_X[1]) & (Y > Wd.BREAK_Y[0]) & (Y < Wd.BREAK_Y[1])
    C[meadow] = lin(PAL['meadow'])[:3]
    hk = np.clip(Z/120.0, 0, 1)[..., None]
    C = C*(1-hk)+np.array(lin('#4D4552')[:3], np.float32)*hk
    shore = np.vectorize(Wd.shore_x)(Y)
    sea = X > shore
    C[sea] = lin(PAL['sea'])[:3]
    return C


def terrain(name, cam, mat, r0=20.0, r1=45000.0, half_fov=40.0, na=320, growth=1.012, z_fn=hills, colour=ground_colour,
            az_c=math.pi):
    X, Y = L.polar_xy(cam.pos[0], cam.pos[1], r0, r1, az_c-math.radians(half_fov), az_c+math.radians(half_fov), na, growth)
    Z = z_fn(X, Y)
    shore = np.vectorize(Wd.shore_x)(Y)
    Z = np.where(X > shore, -1.0, Z)
    C = colour(X, Y, Z)
    rn = np.sqrt(((X-230.0)/1600.0)**2+(Y/1650.0)**2)
    outer = np.clip((rn-0.95)/0.35, 0, 1)*(X < np.vectorize(Wd.shore_x)(Y))
    nr = X.shape[0]
    F = L.grid_faces(nr, na)
    ob = L.mesh_obj(name, np.stack([X, Y, Z], -1).reshape(-1, 3), F[:, ::-1].copy(),
                    attrs={'gcol': ('POINT', C.reshape(-1, 3)), 'outer': ('POINT', outer.ravel())}, mat=mat, smooth=True)
    return ob


def river(name, mat, x0=1850.0, x1=-16000.0, n=700, z=0.3):
    xs = np.linspace(x0, x1, n)
    yc = np.array([Wd.river_y(x) for x in xs]); w = np.array([Wd.river_w(x) for x in xs])
    V = np.concatenate([np.stack([xs, yc-w/2, np.full(n, z)], 1), np.stack([xs, yc+w/2, np.full(n, z)], 1)])
    F = np.array([[i, i+1, n+i+1, n+i] for i in range(n-1)], np.int32)
    # wind so the faces look up
    return L.mesh_obj(name, V, F[:, ::-1].copy(), mat=mat)


# ------------------------------------------------------------------ the deck's underside (seen from below)
def deck_west_edge(y):
    """the deck's west edge 25 km inland (timeline._deck_region's lobed line)"""
    return -25000.0+3500*np.sin(y/7300.0)+1800*np.sin(y/2900.0+1.0)


def mat_underside(name='deck_underside', light=(-0.3, 0.0, -1.0), haze_D=14000.0, rim=0.12, belly=0.10, wrap=0.3,
                  core=PAL['under_crease'], seam=PAL['under_seam'], glow=PAL['under_glow'], edge_amt=0.85):
    """the underside as a lit cloud base (style-guide.md, 'The underside'):
    - cells, not dunes: a two-scale cell pattern (450 m and 130 m Voronoi, distance to edge) gives thick cell cores in
      deep umber-honey and thin seams where the honey light from within leaks through, the way a stratocumulus base
      looks from below; perspective stretches the cells into soft horizontal bands toward the horizon;
    - pouches: the geometry's hanging lobes, lit gently from below (the city and the glow), add the parallax;
    - the base's luminance stays at about 0.07-0.13 overhead and behind any text (#82550F family, the mist cap);
    - toward the far edge the base is lit from below by the afterglow beyond it, warming to rose-amber in the last
      12-14 km (the classic sunset under-lighting; it sits under 2.5 deg of elevation, below every must-read text);
    - the hill gaps a cooler, flatter shade; glow pockets where words enter."""
    m, b = L.new_material(name)
    pocket = b.attr('pocket').outputs['Fac']
    edge = b.attr('edge').outputs['Fac']
    fade = b.attr('fade').outputs['Fac']
    gap = b.attr('gap').outputs['Fac']
    cl = b.attr('cluster').outputs['Fac']
    geo = b.geo()
    px, py, pz = b.sep(geo.outputs['Position'])
    v2 = b.comb(px, py, 0.0)
    def vor(scale, feat):
        n = b.node('ShaderNodeTexVoronoi', voronoi_dimensions='2D', feature=feat)
        b._set(n.inputs['Vector'], v2)
        b._set(n.inputs['Scale'], 1.0/scale)
        b._set(n.inputs['Randomness'], 0.85)
        return n.outputs['Distance']
    seam1 = b.sub(1.0, b.smooth(0.0, 0.42, vor(520.0, 'DISTANCE_TO_EDGE')))
    seam2 = b.sub(1.0, b.smooth(0.0, 0.45, vor(150.0, 'DISTANCE_TO_EDGE')))
    nz_ = b.noise(b.mul(v2, 1.0/260.0), 1.0, detail=2.0, rough=0.5)
    thin = b.clamp01(b.add(b.add(b.mul(0.50, seam1), b.mul(0.16, seam2)), b.add(b.mul(0.25, b.sub(1.0, cl)), b.mul(0.35, b.sub(nz_, 0.5)))))
    d = b.camdist()
    fd = b.smooth(7000.0, 16000.0, d)                              # far off the cells merge (no shimmer)
    thin = b.add(b.mul(thin, b.sub(1.0, fd)), b.mul(0.35, fd))
    cg = b.group('SF_Cloud', Shadow='#000000', Lit='#FFFFFF', Rim='#000000', Glow='#000000', Light=light, Wrap=wrap,
                 RimAmount=0.0, GlowAmount=0.0, GlowMask=0.0, EdgeSoft=0.0001)
    sh = cg.outputs['Lit']
    c = b.mix(thin, core, seam)
    c = b.cscale(c, b.add(0.78, b.mul(0.32, sh)))
    c = b.mix(b.mul(b.mul(thin, thin), 0.22), c, glow)
    c = b.mix(b.mul(pocket, 0.6), c, PAL['pocket'])
    c = b.mix(b.mul(gap, 0.45), c, '#5E4652')
    c = L.hazed(b, c, haze=PAL['under_far'], D=haze_D, mx=0.85)
    c = b.mix(b.mul(edge, edge_amt), c, PAL['under_edge'])
    b.out_emission(c, alpha=fade)
    return m


def mix_l(a, b_, t):
    return L.mix_hex(a, b_, t)


def underside(name, cam, mat, r0=1200.0, r1=42000.0, half_fov=38.0, na=420, growth=1.0032, base=600.0, gaps=None,
              pockets=(), far_fade=16000.0):
    """the underside heightfield: lobes 70-150 m (15-40 m hanging) clustered into billows by a 300-900 m field, small
    lobes 25-40 m on them, smooth-joined; amplitude fades far off (where the haze carries it). The hill gaps are not
    holes from below (seen at 4-6 deg up, the far wall of a gap is shaded cloud): they are soft thin patches ('gap'
    attribute, lobes flattened, a cooler shade), so nothing bright opens near the hero line."""
    import shapely
    X, Y = L.polar_xy(cam.pos[0], cam.pos[1], r0, r1, math.pi-math.radians(half_fov), math.pi+math.radians(half_fov), na, growth)
    d = np.hypot(X-cam.pos[0], Y-cam.pos[1])
    amp = 1.0/(1.0+(d/far_fade)**2)
    cluster = 0.5+0.5*L.lowfreq(X, Y)
    import os
    gm = os.environ.get('SF_GEOM', 'C')
    if gm == 'A':
        billow = L.worley_lobes(X, Y, 420.0, rad=(0.6, 0.85), depth=(35.0, 75.0), seed=3, shape=0.7)
        big = L.worley_lobes(X, Y, 110.0, rad=(0.6, 0.85), depth=(8.0, 20.0), seed=0, shape=0.7)
        hang = billow*(0.55+0.45*cluster)+big*(0.5+0.5*cluster)
    elif gm == 'B':                 # pouches: 110 m lobes, rounder, smooth seams, no billow layer
        hang = L.worley_lobes(X, Y, 110.0, rad=(0.65, 0.9), depth=(15.0, 40.0), seed=0, shape=0.45, p=6.0)*(0.6+0.4*cluster)
    else:                           # C: pouches on soft billows
        billow = L.worley_lobes(X, Y, 420.0, rad=(0.6, 0.85), depth=(20.0, 45.0), seed=3, shape=0.9)
        big = L.worley_lobes(X, Y, 110.0, rad=(0.65, 0.9), depth=(12.0, 32.0), seed=0, shape=0.45, p=6.0)
        hang = billow*(0.5+0.5*cluster)+big*(0.55+0.45*cluster)
    gp = np.zeros_like(X)
    if gaps is not None:
        inside = shapely.contains_xy(gaps, X, Y)
        if inside.any():
            dist = shapely.distance(gaps.boundary, shapely.points(X[inside], Y[inside]))
            gp[inside] = np.clip(dist/350.0, 0.0, 1.0)
        gp = gp*gp*(3-2*gp)
        hang = hang*(1.0-0.75*gp)
    Z = base-hang*amp
    xe = deck_west_edge(Y)
    edge = np.clip(1.0-(X-xe)/13000.0, 0.0, 1.0)**2.2
    fade = np.clip((X-xe)/1200.0, 0.0, 1.0)
    pk = np.zeros_like(X)
    for (px, py, pr, ps) in pockets:
        pk += ps*np.exp(-((X-px)**2+(Y-py)**2)/(pr*pr))
    nr = X.shape[0]
    F = L.grid_faces(nr, na)
    Xf, Yf = X.ravel(), Y.ravel()
    keep = (Xf[F].max(1) > deck_west_edge(Yf[F].mean(1))-50.0)
    ob = L.mesh_obj(name, np.stack([X, Y, Z], -1).reshape(-1, 3), F[keep],
                    attrs={'pocket': ('POINT', pk.ravel()), 'edge': ('POINT', edge.ravel()), 'fade': ('POINT', fade.ravel()),
                           'gap': ('POINT', gp.ravel()), 'cluster': ('POINT', cluster.ravel())},
                    mat=mat, smooth=True)
    return ob


def gap_walls(name, gaps, mat, base=600.0, top=1400.0, n=6):
    """the walls of the deck's gaps seen from below: each gap's outline extruded from the base to the top, cloud-shaded
    (they face inward, away from the afterglow, so they read as shaded cloud, never a bright hole)"""
    V, F = [], []
    for g in getattr(gaps, 'geoms', [gaps]):
        pts = list(g.exterior.coords)[:-1]
        m = len(pts)
        rows = []
        for k in range(n):
            u = k/(n-1)
            z = base+(top-base)*u
            sh = 1.0+0.25*math.sin(math.pi*u)          # the walls bulge a little: billowed, never a cylinder
            cx, cy = g.centroid.x, g.centroid.y
            rows.append(len(V))
            for (x, y) in pts:
                V.append((cx+(x-cx)*(1.0+0.15*u)*sh/1.0, cy+(y-cy)*(1.0+0.15*u)*sh/1.0, z))
        for k in range(n-1):
            for i in range(m):
                a, b_ = rows[k]+i, rows[k]+(i+1) % m
                F.append((a, b_, rows[k+1]+(i+1) % m, rows[k+1]+i))
    return L.mesh_obj(name, np.array(V), np.array(F, np.int32), mat=mat, smooth=True)


def promenade(name, mat_kerb, mat_lamp, x0=1585.0, x1=-1400.0, step=26.0, side=1):
    """the riverside promenade: a pale kerb strip along the bank and street lamps (warm, small, dimmer than any
    character) every 26 m, so the street reads as a street (ambient life: a few lamps)"""
    xs = np.arange(x0, x1, -4.0)
    V, F = [], []
    for k, x in enumerate(xs):
        yb = Wd.river_y(x)+side*(Wd.river_w(x)/2+1.0)
        V += [(x, yb, 0.35), (x, yb+side*1.6, 0.35)]
    n = len(xs)
    for k in range(n-1):
        a = 2*k
        F.append((a, a+2, a+3, a+1) if side > 0 else (a, a+1, a+3, a+2))
    kerb = L.mesh_obj(name+'_kerb', np.array(V), np.array(F, np.int32), mat=mat_kerb)
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.32)
    pv = np.array([v.co[:] for v in bm.verts]); pf = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
    LV, LF = [], []
    if step > 1e6:
        return kerb, None
    for k, x in enumerate(np.arange(x0-8.0, x1, -step)):
        yb = Wd.river_y(x)+side*(Wd.river_w(x)/2+14.0)
        LV.append(pv+np.array([x, yb, 5.2])); LF.append(pf+k*len(pv))
    lamps = L.mesh_obj(name+'_lamps', np.concatenate(LV), np.concatenate(LF).astype(np.int32), mat=mat_lamp, smooth=True)
    return kerb, lamps


def street_lamp_points(cam, maxd=6000.0, step=40.0):
    """warm street lamps along the city's streets (the 80 m block grid's lanes), one every 40 m, skipping the river, the
    meadows and the sea; deterministic. Returns world points at lamp height (6 m)."""
    out = []
    xs = np.arange(-1240.0, 1700.0, 80.0)
    ys = np.arange(-1520.0, 1520.0, 80.0)
    for i, x in enumerate(xs):
        for y in np.arange(-1520.0, 1520.0, step):
            out.append((x+0.5, y+step*0.5*L.hsh(i, int(y), 61)))
    for j, y in enumerate(ys):
        for x in np.arange(-1240.0, 1700.0, step):
            out.append((x+step*0.5*L.hsh(int(x), j, 62), y+0.5))
    pts = []
    for (x, y) in out:
        if abs(y-Wd.river_y(x)) < Wd.river_w(x)/2+4 or (Wd.BREAK_X[0] < x < Wd.BREAK_X[1] and Wd.BREAK_Y[0] < y < Wd.BREAK_Y[1]):
            continue
        if x > Wd.shore_x(y)-10:
            continue
        P = np.array([x, y, 6.0])
        c = cam.to_cam(P)
        if c[2] < 20 or np.linalg.norm(c) > maxd or abs(c[0]/c[2]*cam.fpx) > 1000 or abs(c[1]/c[2]*cam.fpx) > 600:
            continue
        pts.append(P)
    return np.array(pts)



def suburbs(seed=0):
    """the city's edge thins out into suburbs (never a straight-edged slab): low buildings on a 60 m grid in a band
    0-1.6 km outside the city's blocks, their chance falling with distance and broken by a slow field; deterministic.
    Returns world.Building objects (the asset stage moves this into city.blend)."""
    B = []
    for i, x in enumerate(np.arange(-3200.0, 1800.0, 60.0)):
        for j, y in enumerate(np.arange(-3400.0, 3400.0, 60.0)):
            inside = (-1240 <= x <= 1700) and (-1520 <= y <= 1520)
            if inside:
                continue
            dx = max(-1240-x, x-1700, 0.0); dy = max(-1520-y, y-1520, 0.0)
            dd = math.hypot(dx, dy)
            if dd > 1600:
                continue
            p = (1.0-dd/1600.0)**1.6*(0.55+0.45*float(L.lowfreq(np.array(x), np.array(y), 0.6, 3.3)))
            if L.hsh(i, j, 71+seed) > 0.85*p:
                continue
            if x > Wd.shore_x(y)-40 or abs(y-Wd.river_y(x)) < Wd.river_w(x)/2+25:
                continue
            w = 14.0+16.0*L.hsh(i, j, 72); d = 12.0+14.0*L.hsh(i, j, 73)
            ox = (60-w)*L.hsh(i, j, 74); oy = (60-d)*L.hsh(i, j, 75)
            col = L.mix_hex((PAL['plaster0'], PAL['plaster1'], PAL['plaster2'], PAL['brick'])[int(L.hsh(i, j, 76)*4) % 4], '#3A3430', 0.45)
            B.append(Wd.Building(x+ox, x+ox+w, y+oy, y+oy+d, 6.0+7.0*L.hsh(i, j, 77), 'town', col, '#4A433E', 5000+i, j))
    return B
