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
              lit_frac=0.45, win_fade=(1200.0, 2200.0), win_gain=1.0, night=0.0, dark_k=0.87, roof_var=0.62, roof_family=0.0,
              wall_k=1.0):
    """the city's facades and roofs (face attributes: col, rcol, bid, kind, bh, fh, pw, ww, grp, shop).

    Revision v2 (review-style-v1 SF1 2): a quiet stage, never a sea of windows.
    - each building has its own window rhythm (pitch pw, half width ww) and its windows come in groups of grp with a
      solid pier between groups; the ground floor is a darker shop band with wide shop windows;
    - dark windows are one small step below the facade (dark_k 0.87: about 1.15:1), so a facade never reads as a grid;
    - a string course at every floor line catches the sky light (relief that reads from far), with a soft shade line
      under it; faces that look down (cornice and balcony undersides) are shaded;
    - the roof edge has no bright line (the chamfer takes the roof colour softly)."""
    m, b = L.new_material(name)
    geo = b.geo()
    N = geo.outputs['Normal']
    P = geo.outputs['Position']
    nx, ny, nz = b.sep(N)
    px, py, pz = b.sep(P)
    col = b.attr('col').outputs['Color']
    rcol = b.attr('rcol').outputs['Color']
    bid = b.attr('bid').outputs['Fac']
    bh = b.attr('bh').outputs['Fac']
    fh = b.attr('fh').outputs['Fac']
    pw = b.attr('pw').outputs['Fac']
    ww = b.attr('ww').outputs['Fac']
    grp = b.attr('grp').outputs['Fac']
    shop = b.attr('shop').outputs['Fac']
    zb = b.attr('zb').outputs['Fac']             # the piece's own base height (setbacks, attics: their windows start there)
    roof = b.smooth(0.6, 0.85, nz)
    rv = b.add(1.0-roof_var*0.62, b.mul(roof_var, b.white(b.comb(bid, 5.0, 2.0))))          # roofs vary: slate, tar, tile, gravel
    if roof_family:          # v3 (SF4): roofs in families by district (a slow field), never a checkerboard
        rv = b.add(rv, b.mul(roof_family, b.sub(b.noise(b.comb(b.mul(px, 1.0), b.mul(py, 1.0), 0.0), 1.0/700.0, detail=1.0), 0.5)))
    alb = b.mix(roof, col, b.cscale(rcol, rv))
    alb = b.cscale(alb, b.add(0.90, b.mul(0.18, b.white(b.comb(bid, 3.0, 1.0)))))
    ax = b.math('GREATER_THAN', b.math('ABSOLUTE', nx), b.math('ABSOLUTE', ny))
    u = b.add(b.mul(ax, py), b.mul(b.sub(1.0, ax), px))
    fu = b.math('FRACT', b.math('DIVIDE', u, pw))
    fv = b.math('FRACT', b.math('DIVIDE', pz, fh))
    floor_i = b.math('FLOOR', b.math('DIVIDE', pz, fh))
    col_i = b.math('FLOOR', b.math('DIVIDE', u, pw))
    pier = b.math('LESS_THAN', b.math('FLOORED_MODULO', col_i, grp), 0.5)        # one solid pier per group
    inu = b.sub(1.0, b.smooth(b.sub(ww, 0.035), ww, b.math('ABSOLUTE', b.sub(fu, 0.5))))
    inv = b.mul(b.smooth(0.28, 0.33, fv), b.sub(1.0, b.smooth(0.82, 0.87, fv)))
    above_ground = b.math('GREATER_THAN', pz, b.add(fh, 0.0))
    below_top = b.math('LESS_THAN', pz, b.sub(bh, 1.2))
    above_base = b.math('GREATER_THAN', pz, b.add(zb, 0.2))
    wall = b.sub(1.0, roof)
    wmask = b.mul(b.mul(b.mul(inu, inv), b.mul(above_ground, below_top)), b.mul(wall, b.mul(b.sub(1.0, pier), above_base)))
    # the ground floor: a shop band (darker), wide shop windows on shop buildings
    gnd = b.mul(b.math('LESS_THAN', pz, fh), wall)
    sinu = b.sub(1.0, b.smooth(0.36, 0.40, b.math('ABSOLUTE', b.sub(fu, 0.5))))
    sinv = b.mul(b.smooth(0.14, 0.18, fv), b.sub(1.0, b.smooth(0.78, 0.82, fv)))
    smask = b.mul(b.mul(gnd, shop), b.mul(sinu, sinv))
    # lit in clusters (building, floor pair, column group)
    cl = b.white(b.comb(bid, b.math('FLOOR', b.mul(floor_i, 0.5)), b.math('FLOOR', b.math('DIVIDE', col_i, grp))))
    fine = b.white(b.comb(bid, floor_i, col_i), w=7.0)
    lit = b.mul(b.math('LESS_THAN', cl, lit_frac), b.math('LESS_THAN', fine, 0.82))
    slit = b.math('LESS_THAN', b.white(b.comb(bid, col_i, 9.0)), 0.5)
    wl = b.mix(b.mul(fine, 0.6), PAL['win_lit'], PAL['win_warm'])
    dark = b.mix(0.10, b.cscale(alb, dark_k), PAL['win_dark'])
    wcol = b.mix(lit, dark, wl)
    scol = b.mix(slit, b.cscale(alb, 0.80), PAL['win_warm'])
    dist = b.camdist()
    near = b.sub(1.0, b.smooth(win_fade[0], win_fade[1], dist))
    avgw = b.mix(lit_frac*0.82*0.6, b.cscale(alb, dark_k), PAL['win_lit'])
    favg = b.mix(0.18, alb, avgw)
    fw = b.mix(b.mul(wmask, win_gain), alb, wcol)
    fw = b.mix(smask, fw, scol)
    alb2 = b.mix(near, favg, fw)
    alb2 = b.mix(roof, alb2, alb)
    # light: sky dome (more on roofs, less on faces that look down), honey from above, afterglow on west faces,
    # street-level shade, the shop band a step darker, string courses catching the sky at each floor line
    sky_t = b.add(sky, b.mul(roof_sky, b.math('MAXIMUM', nz, 0.0)))
    sky_t = b.mul(sky_t, b.add(1.0, b.mul(0.55, b.math('MINIMUM', nz, 0.0))))
    hf = b.smooth(0.0, b.math('MAXIMUM', bh, 1.0), pz)
    occl = b.add(0.70, b.mul(0.30, hf))
    course = b.mul(b.mul(b.sub(1.0, b.smooth(0.0, 0.06, fv)), above_ground), b.mul(wall, near))
    under_c = b.mul(b.mul(b.smooth(0.93, 1.0, fv), above_ground), b.mul(wall, near))
    rel = b.add(1.0, b.sub(b.mul(0.09, course), b.mul(0.05, under_c)))
    rel = b.mul(rel, b.sub(1.0, b.mul(0.16, gnd)))
    light = b.mul(b.mul(sky_t, occl), rel)
    c = b.cscale(alb2, light)
    if wall_k != 1.0:        # v3 (SF4): walls a step darker than roofs from the air, so facades read under the roofs
        c = b.cscale(c, b.add(wall_k, b.mul(1.0-wall_k, roof)))
    c = b.cadd(c, b.cscale(b.cmul(alb, PAL['cloud_glow']), b.mul(honey_from_above, b.math('MAXIMUM', nz, 0.0))))
    c = b.cadd(c, b.cscale(b.cmul(alb, PAL['afterglow']), b.mul(0.22, b.math('MAXIMUM', b.mul(nx, -1.0), 0.0))))
    c = b.mix(b.mul(b.mul(wmask, lit), near), c, b.cscale(wcol, 0.62))
    c = b.mix(b.mul(b.mul(smask, slit), near), c, b.cscale(scol, 0.62))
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


FH = dict(old=2.9, mid=3.2, new=3.3, town=3.0, bay=3.0, village=2.8)
PW = dict(old=2.6, mid=3.2, new=3.6, town=3.0, bay=3.0, village=2.8)


def bparams(b):
    """one building's facade rhythm (deterministic by its grid index): floor height, window pitch 1.0-1.45 x its kind's,
    half window width, group size (3-5 windows then a solid pier), shop band on the ground floor"""
    k = (b.i*7919+b.j*104729) % 9973
    fh = FH.get(b.kind, 3.0)
    pw = PW.get(b.kind, 3.0)*(1.0+0.45*L.hsh(k, 1, 401))
    ww = 0.15+0.08*L.hsh(k, 2, 402)
    grp = 3.0+math.floor(3.0*L.hsh(k, 3, 403))
    shop = 1.0 if (b.kind in ('mid', 'new', 'old') and L.hsh(k, 4, 404) < 0.6) else 0.0
    return float(k), fh, pw, ww, grp, shop


def _prism(x0, x1, y0, y1, z0, rh):
    """a gable roof over a footprint: the ridge along the longer side; 6 verts, 2 slope quads, 2 gable triangles"""
    if (x1-x0) >= (y1-y0):
        ym = (y0+y1)/2
        V = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, ym, z0+rh), (x1, ym, z0+rh)]
        Q = [(0, 1, 5, 4), (2, 3, 4, 5)]
        T = [(3, 0, 4), (1, 2, 5)]
    else:
        xm = (x0+x1)/2
        V = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (xm, y0, z0+rh), (xm, y1, z0+rh)]
        Q = [(3, 0, 4, 5), (1, 2, 5, 4)]
        T = [(0, 1, 4), (2, 3, 5)]
    return V, Q, T


LANDMARKS = [  # (x, y, w, d, h, kind, spire): a few taller buildings so the skyline has a silhouette (asset stage and
    # layout place these clear of every camera path; positions are the style frames' proposal)
    (-930.0, -260.0, 12.0, 12.0, 30.0, 'old', 16.0),     # the old town's church tower and spire
    (240.0, 610.0, 22.0, 22.0, 44.0, 'mid', 0.0),        # a mid-city tower
    (1080.0, -520.0, 26.0, 20.0, 52.0, 'new', 0.0),      # two new-town towers
    (1230.0, 760.0, 22.0, 22.0, 46.0, 'new', 0.0),
]


def landmark_buildings():
    out = []
    for n, (x, y, w, d, h, kind, sp) in enumerate(LANDMARKS):
        col = {'old': PAL['brick'], 'mid': PAL['plaster0'], 'new': PAL['stone']}[kind]
        roof = {'old': PAL['brick_roof'], 'mid': PAL['plaster_roof'], 'new': PAL['stone_roof']}[kind]
        out.append(Wd.Building(x-w/2, x+w/2, y-d/2, y+d/2, h, kind, col, roof, 9000+n, 0))
    return out


def with_landmarks(buildings):
    """the world's buildings with the landmark towers standing in for the blocks they overlap"""
    lm = landmark_buildings()
    keep = [b for b in buildings if not any(b.x1 > m.x0-6 and b.x0 < m.x1+6 and b.y1 > m.y0-6 and b.y0 < m.y1+6 for m in lm)]
    return keep+lm


def city_mesh(name, buildings, mat, chamfer=1.2, cam=None, detail_d=900.0, roof_d=4000.0):
    """the city as soft blocks (chamfered corners and roof edge), with, revision v2 (review-style-v1 SF1 2-3):
    - roof forms by kind within roof_d of the camera: pitched gable roofs and chimneys on the old town (brick), attic
      storeys set back on half the mid city, set-back top floors and plant rooms on the new town, so the skyline has
      a silhouette, never rows of equal slabs; the landmark towers (with_landmarks) and the old town's spire;
    - within detail_d: a projecting cornice under every flat roof and, on new-town blocks, stacked balconies on some
      window columns (their tops catch the sky, their undersides are shaded), so a near facade has relief."""
    V, Q, T = [], [], []
    fq, ft = [], []                    # per-face attribute rows (quads, tris)

    def row(b, bh, zb=0.0, kind=None):
        k, fh, pw, ww, grp, shop = bparams(b)
        return (lin(b.col)[:3], lin(b.roof)[:3], k, bh, fh, pw, ww, grp, shop if zb == 0.0 else 0.0, zb)

    def add_block(x0, x1, y0, y1, h, c, z0, r):
        v, walls, cham, roof = soft_block(x0, x1, y0, y1, h, c=c, z0=z0)
        base = len(V)
        V.extend(v)
        for f in walls+cham:
            Q.append([base+i for i in f]); fq.append(r)
        # the roof octagon as a fan of triangles (one face list for all)
        rf = roof[0]
        for i in range(1, 7):
            T.append([base+rf[0], base+rf[i], base+rf[i+1]]); ft.append(r)

    for b in buildings:
        r = row(b, b.h)
        add_block(b.x0, b.x1, b.y0, b.y1, b.h, chamfer, 0.0, r)
        if cam is None:
            continue
        d = float(np.hypot((b.x0+b.x1)/2-cam.pos[0], (b.y0+b.y1)/2-cam.pos[1]))
        k = (b.i*7919+b.j*104729) % 9973
        w, dd = b.x1-b.x0, b.y1-b.y0
        if b.i >= 9000:                                        # landmarks
            sp = [m for m in LANDMARKS if abs(m[0]-(b.x0+b.x1)/2) < 1 and abs(m[1]-(b.y0+b.y1)/2) < 1]
            if sp and sp[0][6] > 0:                            # a spire: a slim pyramid
                cx, cy, hh = (b.x0+b.x1)/2, (b.y0+b.y1)/2, sp[0][6]
                base = len(V); s2 = 0.42*min(w, dd)
                V.extend([(cx-s2, cy-s2, b.h), (cx+s2, cy-s2, b.h), (cx+s2, cy+s2, b.h), (cx-s2, cy+s2, b.h), (cx, cy, b.h+hh)])
                for (a_, b_) in ((0, 1), (1, 2), (2, 3), (3, 0)):
                    T.append([base+a_, base+b_, base+4]); ft.append(row(b, 0.0))
            continue
        if d > roof_d:
            continue
        if b.kind in ('old', 'village', 'town', 'bay'):
            rh = min(max(0.38*min(w, dd), 3.0), 6.0) if b.kind == 'old' else min(max(0.3*min(w, dd), 2.0), 4.0)
            v, q, t = _prism(b.x0+0.3, b.x1-0.3, b.y0+0.3, b.y1-0.3, b.h-0.05, rh)
            base = len(V); V.extend(v)
            rr = row(b, 0.0)
            for f in q:
                Q.append([base+i for i in f]); fq.append(rr)
            for f in t:
                T.append([base+i for i in f]); ft.append(rr)
            if b.kind == 'old':                               # chimneys on the ridge line's ends
                for c_ in range(1+int(2*L.hsh(k, 5, 405))):
                    fx = b.x0+w*(0.2+0.6*L.hsh(k, c_, 406)); fy = b.y0+dd*(0.2+0.6*L.hsh(k, c_, 407))
                    add_block(fx-0.7, fx+0.7, fy-0.5, fy+0.5, b.h+rh+1.2, 0.15, b.h, row(b, 0.0))
        elif b.kind == 'mid':
            u = L.hsh(k, 6, 408)
            if u < 0.5 and w > 20 and dd > 20:                # an attic storey set back 2.5 m
                add_block(b.x0+2.5, b.x1-2.5, b.y0+2.5, b.y1-2.5, b.h+3.0, 0.8, b.h, row(b, b.h+3.0, zb=b.h))
            elif u < 0.8:                                     # a stair and lift hut
                fx = b.x0+w*(0.3+0.4*L.hsh(k, 7, 409)); fy = b.y0+dd*(0.3+0.4*L.hsh(k, 8, 410))
                add_block(fx-3, fx+3, fy-2.5, fy+2.5, b.h+3.2, 0.4, b.h, row(b, 0.0))
        elif b.kind == 'new':
            u = L.hsh(k, 9, 411)
            if u < 0.55 and w > 24 and dd > 20:               # a set-back top floor
                add_block(b.x0+3.0, b.x1-3.0, b.y0+3.0, b.y1-3.0, b.h+3.3, 0.8, b.h, row(b, b.h+3.3, zb=b.h))
            fx = b.x0+w*(0.25+0.5*L.hsh(k, 10, 412)); fy = b.y0+dd*(0.25+0.5*L.hsh(k, 11, 413))
            add_block(fx-4, fx+4, fy-3, fy+3, b.h+(3.3 if u < 0.55 else 0)+2.6, 0.4, b.h, row(b, 0.0))
        if d > detail_d or b.kind not in ('mid', 'new', 'old'):
            continue
        # the cornice: a thin projecting band under the roof edge (0.3 m out, 0.35 m deep)
        add_block(b.x0-0.3, b.x1+0.3, b.y0-0.3, b.y1+0.3, b.h-0.7, 0.12, b.h-1.05, row(b, 0.0))
        if b.kind == 'new':                                   # stacked balconies on some window columns
            _, fh, pw, ww, grp, shop = bparams(b)
            nfl = int((b.h-1.5)/fh)
            for face in ('e', 'w', 'n', 's'):
                if face in ('e', 'w'):
                    lo, hi = b.y0, b.y1
                else:
                    lo, hi = b.x0, b.x1
                for ci in range(int(math.floor(lo/pw))+1, int(math.floor(hi/pw))-1):
                    if ci % int(grp) == 0 or L.hsh(k, ci, 414) > 0.28:
                        continue
                    uc = (ci+0.5)*pw; bw = 0.82*pw
                    for fl in range(1, nfl):
                        z0 = fl*fh-0.05
                        if face == 'e':
                            add_block(b.x1, b.x1+1.2, uc-bw/2, uc+bw/2, z0+1.0, 0.12, z0, row(b, 0.0))
                        elif face == 'w':
                            add_block(b.x0-1.2, b.x0, uc-bw/2, uc+bw/2, z0+1.0, 0.12, z0, row(b, 0.0))
                        elif face == 'n':
                            add_block(uc-bw/2, uc+bw/2, b.y1, b.y1+1.2, z0+1.0, 0.12, z0, row(b, 0.0))
                        else:
                            add_block(uc-bw/2, uc+bw/2, b.y0-1.2, b.y0, z0+1.0, 0.12, z0, row(b, 0.0))
    Qa = np.array(Q, np.int32); Ta = np.array(T, np.int32)
    names = ('col', 'rcol', 'bid', 'bh', 'fh', 'pw', 'ww', 'grp', 'shop', 'zb')
    attrs = {}
    for i, k in enumerate(names):
        a = np.array([r[i] for r in fq]+[r[i] for r in ft], np.float32)
        attrs[k] = ('FACE', a)
    return L.mesh_obj(name, np.array(V, np.float32), [Qa, Ta], attrs=attrs, mat=mat)


def visible_buildings(cam, maxd=9000.0, margin_px=200.0, pool=None):
    out = []
    for b in (Wd.CITY if pool is None else pool):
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


# ------------------------------------------------------------------ the underside, v2 (Revision 8.3: mauve-grey cloud, honey in the seams)
UNDER2 = dict(core='#3E3239', core_lit='#584852', belly='#7A5A3C', seam='#86591A', seam_deep='#6A4818', glow='#8A5A14',
              far='#6E5560', gap='#4F4350', edge=PAL['under_edge'])


def mat_underside2(name='deck_underside', toward_light=(-1.0, 0.0, -0.5), wrap=0.35, haze_D=14000.0, edge_amt=0.85,
                   flat=(4000.0, 12000.0), col=None):
    """the underside as a lit cloud base, revision 8.3 (the production lead's decision: the brown read as mud or sand).
    - the cloud itself is a dark mauve-grey (core #4A3B42, luminance 0.05): each hanging pouch is darkest at its core
      (its lowest point, facing the city) and lifts toward its rim;
    - the side of each pouch that faces the afterglow (west and below) is its lit belly, a warm honey-amber
      (#7A5838, 0.11); honey stays in the seams between pouches (#82550F, the light from within leaking through the
      thin cloud) and in the glow pockets where words enter;
    - in the far, foreshortened region (4-12 km) the pouch contrast eases into a smooth gradient (no stripes), and
      the base hazes toward #6E5560; the rose-amber under-lighting from the afterglow only under 2.5 deg (attr 'edge').
    Luminance behind any must-read text stays at 0.13 or less (ring 95th percentile), with nothing shaped round it."""
    C = dict(UNDER2, **(col or {}))
    m, b = L.new_material(name)
    q = b.attr('q').outputs['Fac']              # pouch interior fraction (1 core, 0 seam)
    seam = b.attr('seam').outputs['Fac']        # seam weight (thin cloud between pouches)
    hv = b.attr('hv').outputs['Fac']            # each pouch's own hash (tone variety)
    pocket = b.attr('pocket').outputs['Fac']
    edge = b.attr('edge').outputs['Fac']
    fade = b.attr('fade').outputs['Fac']
    gap = b.attr('gap').outputs['Fac']
    geo = b.geo()
    N = geo.outputs['Normal']
    tl = b.vec(tuple(np.array(toward_light)/np.linalg.norm(toward_light)))
    flat_dot = float(np.dot(np.array(toward_light)/np.linalg.norm(toward_light), (0.0, 0.0, -1.0)))
    lit = b.smooth(-0.18, 0.30, b.sub(b.dot(N, tl), flat_dot))           # by the slope's turn toward the light
    d = b.camdist()
    near = b.sub(1.0, b.mul(0.7, b.smooth(flat[0], flat[1], d)))      # pouch contrast eases out far off
    px, py, pz = b.sep(geo.outputs['Position'])
    nz_ = b.noise(b.comb(b.mul(px, 1.0/700.0), b.mul(py, 1.0/700.0), 0.0), 1.0, detail=3.0, rough=0.55)
    # the cloud: core -> lit core by the light and the pouch's own tone; darkest at the pouch core
    tone = b.clamp01(b.add(b.mul(0.55, lit), b.add(b.mul(0.25, hv), b.mul(0.35, b.sub(nz_, 0.5)))))
    c = b.mix(tone, C['core'], C['core_lit'])
    c = b.cscale(c, b.sub(1.0, b.mul(0.14, b.mul(q, near))))
    # the lit belly: the side facing the afterglow, warm honey-amber
    bel = b.mul(b.mul(b.math('POWER', lit, 2.2), b.sub(1.0, b.mul(0.5, q))), near)
    c = b.mix(b.mul(bel, 0.85), c, C['belly'])
    # honey in the seams (thin cloud: the light from within leaks through)
    sw = b.mul(seam, b.add(0.35, b.mul(0.65, near)))
    hs = b.mix(b.clamp01(b.mul(seam, 1.4)), C['seam_deep'], C['seam'])
    c = b.mix(b.mul(sw, 0.9), c, hs)
    c = b.mix(b.mul(b.mul(b.mul(seam, seam), 0.18), near), c, C['glow'])
    c = b.mix(b.mul(pocket, 0.6), c, PAL['pocket'])
    c = b.mix(b.mul(gap, 0.5), c, C['gap'])
    c = L.hazed(b, c, haze=C['far'], D=haze_D, mx=0.85)
    c = b.mix(b.mul(edge, edge_amt), c, C['edge'])
    b.out_emission(c, alpha=fade)
    return m


def underside2(name, cam, mat, r0=1200.0, r1=42000.0, half_fov=38.0, na=420, growth=1.0032, base=600.0, gaps=None,
               pockets=(), far_fade=9000.0, anchor=None, pouch_cell=320.0, thick_cell=340.0):
    """the underside heightfield, revision 8.3: hanging pouches 200-300 m across (cell 320 m, hanging 35-80 m), on soft
    billows (1.1 km), with small lobes (100 m, 5-12 m) on them; attributes q (pouch interior), seam (thin cloud between
    pouches), hv (each pouch's tone). Built once per shot from `anchor` (a fixed point, default the camera): the mesh is
    static in the world, so a moving camera sees fixed geometry (no swimming)."""
    import shapely
    ax, ay = (cam.pos[0], cam.pos[1]) if anchor is None else anchor
    X, Y = L.polar_xy(ax, ay, r0, r1, math.pi-math.radians(half_fov), math.pi+math.radians(half_fov), na, growth)
    d = np.hypot(X-ax, Y-ay)
    amp = 1.0/(1.0+(d/far_fade)**2)
    cluster = 0.5+0.5*L.lowfreq(X, Y)
    billow, qb, _ = L.worley_lobes_q(X, Y, 1100.0, rad=(0.6, 0.85), depth=(30.0, 70.0), seed=3, shape=0.9)
    pouch, qp, hp = L.worley_lobes_q(X, Y, pouch_cell, rad=(0.7, 0.95), depth=(25.0, 55.0), seed=0, shape=0.9, p=3.0)
    hang = 0.5*billow*(0.6+0.4*cluster)+pouch*(0.55+0.45*cluster)
    seam = np.clip(1.0-qp/0.38, 0.0, 1.0)**1.3*(0.6+0.4*(1.0-cluster))
    th = L.cloud_thickness(X, Y, cell=thick_cell)
    thw = L.cloud_thickness(X+40.0, Y, cell=thick_cell)
    belly = np.clip((th-thw)*4.0, 0.0, 1.0)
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
                           'gap': ('POINT', gp.ravel()), 'q': ('POINT', qp.ravel()), 'seam': ('POINT', seam.ravel()),
                           'hv': ('POINT', hp.ravel()), 'th': ('POINT', th.ravel()), 'belly': ('POINT', belly.ravel())},
                    mat=mat, smooth=True)
    return ob


def mat_water2(name='stage_water', near_col='#2C3044', refl_near='#3A3040', refl_band='#E9C3A2', refl_hot='#F1D2B0',
               band_el=(0.0, 1.3), haze='#6F6274', haze_D=9000.0, haze_max=0.45, cam_z=38.0):
    """calm dusk water, revision v2 (review-style-v1 SF1 4): darker and cooler than the street, and it carries the
    afterglow slit's reflection, the one cue that says 'water'. No ray tracing: a flat mirror's reflected ray has the
    view ray's elevation flipped, so the slit (0-1.3 deg above eye level, under the deck's far base) is reflected where
    the view ray dips 0-1.3 deg, i.e. on the far water, as a warm streak running up the river into the valley,
    brightest toward due west and broken into flecks by ripples stretched across the line of sight. Near water reflects
    the shaded underside (dark mauve)."""
    m, b = L.new_material(name)
    geo = b.geo()
    I = geo.outputs['Incoming']                 # points from the surface toward the camera
    ix, iy, iz = b.sep(I)
    el = b.mul(b.math('ARCSINE', b.math('MINIMUM', b.math('MAXIMUM', iz, -1.0), 1.0)), 57.29578)   # degrees the eye looks down
    px, py, pz = b.sep(geo.outputs['Position'])
    rip = b.noise(b.comb(b.mul(px, 0.08), b.mul(py, 0.9), 0.0), 1.0, detail=3.0, rough=0.6)
    rip2 = b.noise(b.comb(b.mul(px, 0.012), b.mul(py, 0.15), 3.0), 1.0, detail=2.0)
    jit = b.mul(b.sub(b.add(rip, b.mul(0.6, rip2)), 0.8), 0.9)          # ripples tilt the mirror (degrees)
    e2 = b.add(el, jit)
    band = b.mul(b.smooth(band_el[0]-0.25, band_el[0]+0.15, e2), b.sub(1.0, b.smooth(band_el[1]-0.2, band_el[1]+0.6, e2)))
    az = b.math('ARCTAN2', iy, b.mul(ix, 1.0))                            # 0 when looking due west (I points east)
    hot = b.math('EXPONENT', b.mul(b.math('POWER', b.math('DIVIDE', az, 0.10), 2.0), -1.0))
    fleck = b.smooth(0.42, 0.62, rip)
    s_ = b.mul(band, b.add(0.35, b.mul(0.65, fleck)))
    c = b.mix(b.smooth(0.5, 3.0, el), refl_near, near_col)
    c = b.mix(b.clamp01(b.mul(s_, b.add(0.55, b.mul(0.45, hot)))), c, b.mix(hot, refl_band, refl_hot))
    c = L.hazed(b, c, haze=haze, D=haze_D, mx=haze_max)
    b.out_emission(c)
    return m


def quay_lines(name, mat, x0=1585.0, x1=-2600.0, z=0.45, w=0.7):
    """the quay edge on both banks: a soft lit line (a pale stone kerb catching the sky), so the river can never read as a
    carriageway"""
    xs = np.arange(x0, x1, -3.0)
    V, F = [], []
    for side in (-1, 1):
        k0 = len(V)
        for x in xs:
            yb = Wd.river_y(x)+side*(Wd.river_w(x)/2)
            V += [(x, yb, z), (x, yb+side*w, z)]
        n = len(xs)
        for k in range(n-1):
            a = k0+2*k
            F.append((a, a+2, a+3, a+1) if side > 0 else (a, a+1, a+3, a+2))
    return L.mesh_obj(name, np.array(V), np.array(F, np.int32), mat=mat)


def _thick(b, v2, cell, warp=0.55, seed=0.0):
    """the cloud's thickness at a world point (shader): soft cells (Voronoi smooth F1, about `cell` m) domain-warped by a
    slow noise so no two cells match, broken by an fbm so their edges are fuzzy, never ruled. 1 thick core, 0 thin."""
    vs = b.vmath('SCALE', v2, scale=1.0/cell)
    wn = b.node('ShaderNodeTexNoise', noise_dimensions='3D')
    b._set(wn.inputs['Vector'], b.vmath('ADD', vs, b.vec((seed, 2.0*seed, 0.0))))
    b._set(wn.inputs['Scale'], 0.45); b._set(wn.inputs['Detail'], 2.0)
    wv = b.vmath('SUBTRACT', wn.outputs['Color'], b.vec((0.5, 0.5, 0.5)))
    vw = b.vmath('ADD', vs, b.vmath('SCALE', wv, scale=2.0*warp))
    vo = b.node('ShaderNodeTexVoronoi', voronoi_dimensions='2D', feature='SMOOTH_F1')
    b._set(vo.inputs['Vector'], vw); b._set(vo.inputs['Scale'], 1.0); b._set(vo.inputs['Smoothness'], 0.7)
    b._set(vo.inputs['Randomness'], 0.9)
    core = b.sub(1.0, b.smooth(0.38, 0.80, vo.outputs['Distance']))
    fb = b.noise(b.vmath('SCALE', vw, scale=3.1), 1.0, detail=3.5, rough=0.6)
    return b.clamp01(b.add(b.mul(0.85, core), b.mul(0.55, b.sub(fb, 0.5))))


def mat_underside3(name='deck_underside', haze_D=14000.0, edge_amt=0.85, cell=340.0, flat=(5000.0, 14000.0), col=None,
                   west=40.0):
    """the underside as a lit cloud base, revision 8.3 (the production lead's decision: the brown read as mud or sand).
    The pattern is the cloud's thickness, in the shader (_thick): soft cells about 300 m across, warped and fuzzed,
    clumped into 1 km masses.
    - thick cloud (the cells' cores) is a dark mauve-grey (#3E3239, luminance 0.04): cloud, not brown;
    - thin cloud between cells is where the honey light from within leaks through: honey seams (#86591A, 0.12);
    - each cell's west edge, the side the afterglow lights from below, is its lit belly, a warm honey-amber (#7A5A3C),
      found by comparing the thickness with its neighbour 40 m to the west;
    - far off (5-14 km, where perspective compresses the cells) the contrast eases to a smooth gradient, hazing to
      #6E5560; the rose-amber under-lighting from the afterglow only under 2.5 deg (attr 'edge').
    The brightest values (seams 0.12, bellies 0.11) keep the ring behind any must-read text at 0.13 or less, with
    nothing shaped round any text."""
    C = dict(UNDER2, **(col or {}))
    m, b = L.new_material(name)
    pocket = b.attr('pocket').outputs['Fac']
    edge = b.attr('edge').outputs['Fac']
    fade = b.attr('fade').outputs['Fac']
    gap = b.attr('gap').outputs['Fac']
    geo = b.geo()
    th = b.attr('th').outputs['Fac']             # the cloud's thickness (sflib.cloud_thickness, per vertex)
    bel = b.attr('belly').outputs['Fac']         # thinner to the west: a cell's lit west edge
    d = b.camdist()
    near = b.sub(1.0, b.mul(0.75, b.smooth(flat[0], flat[1], d)))
    th = b.add(b.mul(th, near), b.mul(0.55, b.sub(1.0, near)))
    belly = b.mul(bel, near)
    thin = b.sub(1.0, th)
    c = b.mix(b.smooth(0.15, 0.85, th), C['core_lit'], C['core'])
    c = b.mix(b.mul(b.smooth(0.45, 0.85, thin), 0.92), c, b.mix(b.smooth(0.7, 1.0, thin), C['seam_deep'], C['seam']))
    c = b.mix(b.mul(belly, 0.8), c, C['belly'])
    c = b.mix(b.mul(pocket, 0.6), c, PAL['pocket'])
    c = b.mix(b.mul(gap, 0.5), c, C['gap'])
    c = L.hazed(b, c, haze=C['far'], D=haze_D, mx=0.85)
    c = b.mix(b.mul(edge, edge_amt), c, C['edge'])
    b.out_emission(c, alpha=fade)
    return m


def street_trees(name, mat, cam, maxd=2600.0, spacing=13.0, kinds=('mid', 'new')):
    """street trees along the city's streets (the 80 m grid's lanes) within maxd of the camera, and tree clumps on the
    meadows: soft crowns that break the block grid seen from the air (so the city reads as streets and roofs, never a
    waffle or a circuit board); deterministic"""
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
    proto = np.array([v.co[:] for v in bm.verts]); pf = np.array([[v.index for v in f.verts] for f in bm.faces])
    bm.free()
    pts = []
    for x in np.arange(-300.0, 1700.0, 80.0):
        for side in (-6.5, 6.5):
            for y in np.arange(-1520.0, 1520.0, spacing):
                pts.append((x+side, y+3.0*L.hsh(int(x), int(y), 91)))
    for y in np.arange(-1520.0, 1520.0, 80.0):
        for side in (-6.5, 6.5):
            for x in np.arange(-300.0, 1700.0, spacing):
                pts.append((x+3.0*L.hsh(int(x), int(y), 92), y+side))
    mx0, mx1 = Wd.BREAK_X; my0, my1 = Wd.BREAK_Y
    park = []
    for k in range(2600):                                       # clumps and lines of trees on the meadows (a park)
        cx = mx0+(mx1-mx0)*L.hsh(k, 1, 93); cy = my0+(my1-my0)*L.hsh(k, 2, 94)
        if L.fbm(np.array(cx), np.array(cy), 140.0, 2, 0.5, 95.0) > 0.55:
            park.append((cx, cy))
    V, F = [], []
    n = 0
    for (x, y) in pts:
        if abs(y-Wd.river_y(x)) < Wd.river_w(x)/2+3 or x > Wd.shore_x(y)-20:
            continue
        if np.hypot(x-cam.pos[0], y-cam.pos[1]) > maxd+cam.pos[2]:
            continue
        if L.hsh(int(x*3), int(y*3), 96) < 0.22:
            continue
        r = 3.2+1.8*L.hsh(int(x), int(y), 97)
        V.append(proto*np.array([r, r, 0.8*r])+np.array([x, y, 4.0+r*0.7])); F.append(pf+n*len(proto)); n += 1
    for (x, y) in park:
        if abs(y-Wd.river_y(x)) < Wd.river_w(x)/2+3:
            continue
        r = 6.0+5.0*L.hsh(int(x), int(y), 98)
        V.append(proto*np.array([r, r, 0.8*r])+np.array([x, y, 4.0+r*0.7])); F.append(pf+n*len(proto)); n += 1
    return L.mesh_obj(name, np.concatenate(V), np.concatenate(F).astype(np.int32), mat=mat, smooth=True)
