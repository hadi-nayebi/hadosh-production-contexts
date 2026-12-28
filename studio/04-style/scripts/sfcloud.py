"""Quadrillion stage 3: the cloud treatments seen from above (the deck top, the openings, the puffs of Act 4).

No volumetrics (shot plan 5.0 rule 1). Cloud from above is:
- a heightfield shell of cumulus heads on fixed world grids at three scales (2,000 / 650 / 200 m), summed, so heads
  stand on heads (cauliflower), the small scale fading with distance (no shimmer);
- lit by one low key from the west (the afterglow; elevation 8 deg, so the caps take light) with a wide wrap, and a
  sky term that lifts the caps over the troughs ('hrel' = height above the local trough, 0-1);
- shadows that are cool lavender, never brown (sand's shadows are brown: the cool shadow is what says cloud);
- troughs that glow honey from within, and over lit towns a pale-blue and honey light pattern showing through
  ('eglow', 'tglow'), so it reads as lit cloud over lit towns;
- a silver-peach rim on every head's silhouette where it is backlit by the afterglow (the camera faces west);
- edges (the deck's far edge, the coast, an opening) where the heads sink and thin out ('fade'), never a cut line.
"""
import math
import numpy as np
import bpy
import sflib as L
from sflib import PAL, lin

R_E = 6371000.0


def mat_cloud_top(name='deck_top', light=(-0.99, 0.0, 0.14), shadow='#867494', lit='#F4CFA6', rim='#FFE2B8',
                  trough='#D8954A', elec='#B9C9E4', haze='#C9B3B8', haze_D=22000.0, haze_max=0.8, rim_amt=0.55, wrap=0.55,
                  tglow_amt=0.55, eglow_amt=0.45):
    m, b = L.new_material(name)
    hrel = b.attr('hrel').outputs['Fac']
    eg = b.attr('eglow').outputs['Fac']
    tg = b.attr('tglow').outputs['Fac']
    fade = b.attr('fade').outputs['Fac']
    cg = b.group('SF_Cloud', Shadow=shadow, Lit=lit, Rim=rim, Glow='#000000', Light=light, Wrap=wrap, RimAmount=rim_amt,
                 GlowAmount=0.0, GlowMask=0.0, EdgeSoft=0.0001)
    c = cg.outputs['Color']
    d = cg.outputs['Lit']
    # caps over troughs: the sky term lifts what stands high
    c = b.cscale(c, b.add(0.82, b.mul(0.26, hrel)))
    # troughs glow honey from within (stronger where the cloud is low and in shadow)
    tr = b.mul(b.sub(1.0, b.smooth(0.0, 0.38, hrel)), b.sub(1.0, b.mul(0.7, d)))      # only the creases between heads
    c = b.mix(b.mul(tr, 0.75), c, trough)
    # the light of the towns beneath, through the troughs: pale blue where blocks are lit, honey pooling in it
    c = b.mix(b.mul(b.mul(eg, eglow_amt), tr), c, elec)
    c = b.mix(b.mul(b.mul(tg, tglow_amt), tr), c, PAL['honey'])
    c = L.hazed(b, c, haze=haze, D=haze_D, mx=haze_max)
    import os
    if os.environ.get('SF_DEBUG') == 'lit':
        c = b.mix(d, '#000000', '#FFFFFF')
    if os.environ.get('SF_DEBUG') == 'hrel':
        c = b.mix(hrel, '#000000', '#FFFFFF')
    b.out_emission(c, alpha=fade)
    return m


def heads(X, Y, d, scales=((2000.0, (120.0, 260.0), 0.8), (650.0, (80.0, 170.0), 0.6), (200.0, (22.0, 48.0), 0.55)),
          seed=0, return_small=False):
    """cumulus heads at three world scales, summed (heads on heads); each scale fades out where it would be under about
    2.5 mesh cells across (by distance d)"""
    Z = np.zeros_like(X)
    Zs = np.zeros_like(X)
    for k, (cell, dep, shp) in enumerate(scales):
        hgt = L.worley_lobes(X, Y, cell, rad=(0.55, 0.85), depth=dep, seed=seed+7*k, shape=shp, p=3.0)
        keep = 1.0/(1.0+(d/(cell*14.0))**2)
        Z += hgt*keep
        if k > 0:
            Zs += hgt*keep/dep[1]
    if return_small:
        return Z, Zs/max(len(scales)-1, 1)
    return Z


def deck_top(name, cam, mat, region=None, gaps=None, base_top=1400.0, r0=800.0, r1=30000.0, half_fov=72.0, na=760,
             growth=1.0035, town_pts=(), city_box=None, fade_w=1500.0, rim=True):
    """the deck top as seen from above. region: shapely polygon of the deck (outside it no faces; inside fade_w of
    its edge the heads sink and fade). gaps: openings (holes with soft cloud walls and a ring of small heads leaning in).
    town_pts: (x, y, radius) light sources beneath (the light pattern). city_box: (x0, x1, y0, y1) the city's lit blocks."""
    import shapely
    X, Y = L.polar_xy(cam.pos[0], cam.pos[1], r0, r1, math.pi-math.radians(half_fov), math.pi+math.radians(half_fov), na, growth)
    d = np.hypot(X-cam.pos[0], Y-cam.pos[1])
    H, Hs = heads(X, Y, d, return_small=True)
    hmax = max(H.max(), 1.0)
    fade = np.ones_like(X)
    if region is not None:
        inside = shapely.contains_xy(region, X, Y)
        din = np.zeros_like(X)
        din[inside] = shapely.distance(region.boundary, shapely.points(X[inside], Y[inside]))
        e = np.clip(din/fade_w, 0.0, 1.0)
        e = e*e*(3-2*e)
        fade = np.where(inside, np.clip(0.15+0.85*e+0.0, 0, 1), 0.0)
        H = H*(0.35+0.65*e)
    Z = base_top+H
    hrel = np.clip(Hs/max(np.quantile(Hs, 0.95), 1e-6), 0, 1)     # height among the small heads: creases are low, never a slope
    hole = np.zeros(X.shape, bool)
    if gaps is not None:
        gin = shapely.contains_xy(gaps, X, Y)
        dist = shapely.distance(gaps.boundary, shapely.points(X.ravel(), Y.ravel())).reshape(X.shape)
        # the cloud thins toward an opening: over the last 700 m outside it the top sinks to 160 m above the base, so the
        # wall at the opening is short (the ground stays in view from 20-30 deg down) and falls away in two soft strokes
        # (the long slope, then the short drop inside); inside, the last thin cloud fades out over 170 m and opens
        dout = np.where(gin, 0.0, dist)
        tf = np.clip(dout/900.0, 0, 1)
        tf = tf*tf*(3-2*tf)
        Hn = Z-base_top
        Z = base_top+Hn*(0.8+0.2*tf)-650.0*(1.0-tf)
        din = np.where(gin, dist, 0.0)
        u = np.clip(din/220.0, 0, 1)
        Z = np.where(gin, (base_top-650.0+0.8*Hn)-(150.0+0.8*Hn)*u, Z)
        hole = gin & (din > 220.0)
        if rim:
            # a ring of small heads leaning over the opening (within 260 m of the edge), faint
            ring = np.where(~gin, np.clip(1.0-dout/260.0, 0, 1), 0.0)
            rh = L.worley_lobes(X, Y, 120.0, rad=(0.6, 0.9), depth=(25.0, 60.0), seed=41, shape=0.6)
            Z += ring**1.5*rh
        fade = np.where(gin, fade*(1.0-np.clip((din-90.0)/130.0, 0, 1)), fade)
    # earth curvature (the deck top is 1.4 km up; at 26 km it has dropped 53 m)
    Z = Z-d*d/(2*R_E)
    eg = np.zeros_like(X)
    for (tx, ty, tr) in town_pts:
        eg += np.exp(-((X-tx)**2+(Y-ty)**2)/(tr*tr))
    if city_box is not None:
        x0, x1, y0, y1 = city_box
        sx = 1.0/(1.0+np.exp(-(X-x0)/250.0))*1.0/(1.0+np.exp((X-x1)/250.0))
        sy = 1.0/(1.0+np.exp(-(Y-y0)/250.0))*1.0/(1.0+np.exp((Y-y1)/250.0))
        eg += sx*sy*(0.75+0.25*L.lowfreq(X, Y, 0.6, 1.0))
    eg = np.clip(eg, 0, 1)
    tg = eg*np.clip(0.5+0.5*L.lowfreq(X, Y, 0.35, 2.0), 0, 1)
    nr = X.shape[0]
    F = L.grid_faces(nr, na)
    Xf, Yf = X.ravel(), Y.ravel()
    keep = fade.ravel()[F].max(1) > 0.0
    keep &= ~hole.ravel()[F].all(1)
    ob = L.mesh_obj(name, np.stack([X, Y, Z], -1).reshape(-1, 3), F[keep][:, ::-1].copy(),
                    attrs={'hrel': ('POINT', hrel.ravel()), 'eglow': ('POINT', eg.ravel()), 'tglow': ('POINT', tg.ravel()),
                           'fade': ('POINT', fade.ravel())}, mat=mat, smooth=True)
    return ob


# ------------------------------------------------------------------ puffs (Act 4's layer; the valley's walls)
def puff_proto(name, k, mat, n_lobes=7):
    """one small cumulus (a puff): a wide soft body of overlapping lobes and a cauliflower crown of smaller lobes set
    off-centre, its underside rounded and tucked in (never a flat-bottomed half-dome, a cap on a stem or a bun).
    Unit size: about 1 wide (x), 0.75 deep, 0.45 tall, base near z = 0. Deterministic per k."""
    import bmesh
    bm = bmesh.new()
    el = 0.85+0.4*L.hsh(k, 0, 9)                      # elongation along x
    lobes = [(0.0, 0.0, 0.17, 0.27)]
    for j in range(n_lobes-1):                       # the body ring
        a = 2*math.pi*(j/(n_lobes-1))+1.7*L.hsh(k, j, 1)
        rr = 0.13+0.12*L.hsh(k, j, 2)
        dd = 0.20+0.14*L.hsh(k, j, 3)
        lobes.append((el*dd*math.cos(a), 0.7*dd*math.sin(a), 0.10+0.10*L.hsh(k, j, 4), rr))
    cx, cy = 0.12*(L.hsh(k, 9, 5)-0.5), 0.08*(L.hsh(k, 9, 6)-0.5)
    for j in range(4):                               # the crown: 4 smaller lobes, stepped up, off-centre
        a = 2*math.pi*j/4+2.0*L.hsh(k, j, 7)
        lobes.append((cx+0.10*math.cos(a), cy+0.07*math.sin(a), 0.27+0.06*L.hsh(k, j, 8), 0.10+0.05*L.hsh(k, j, 10)))
    for (x, y, z, r) in lobes:
        m = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r)
        for v in m['verts']:
            co = v.co
            zz = co.z*(0.7 if co.z < 0 else 1.0)
            v.co = (co.x+x, co.y+y, zz+z)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.shade_smooth()
    ob = bpy.data.objects.new(name, me)
    me.materials.append(mat)
    return ob


def mat_puff(name='puff', light=(-0.97, 0.0, 0.25), shadow='#B9958E', lit='#F7D6AC', rim='#FFE6C0', glow='#EEAE58',
             haze='#C6AFB4', haze_D=16000.0, haze_max=0.75, rim_amt=0.6, wrap=0.6, edge_soft=0.75, base_fade=(0.0, 0.3),
             glow_amt=0.8):
    """a puff's look: SF_Cloud with a very soft silhouette (alpha rises over the outer 75 % of the facing ratio, broken
    by a slow noise so no edge is a clean outline), a base that dissolves (object z over base_fade of its height), and
    the honey glow of the film strongest low in the puff, so its belly is lit from within (never a dark underside)"""
    m, b = L.new_material(name)
    tc = b.node('ShaderNodeTexCoord')
    oz = b.sep(tc.outputs['Object'])[2]
    k = b.attr('k', 'OBJECT').outputs['Fac']
    low = b.sub(1.0, b.smooth(0.0, 0.30, oz))
    cg = b.group('SF_Cloud', Shadow=shadow, Lit=lit, Rim=rim, Glow=glow, Light=light, Wrap=wrap, RimAmount=rim_amt,
                 GlowAmount=glow_amt, GlowMask=low, EdgeSoft=edge_soft)
    c = L.hazed(b, cg.outputs['Color'], haze=haze, D=haze_D, mx=haze_max)
    nz = b.noise(tc.outputs['Object'], 6.0, detail=2.0)
    a = b.mul(cg.outputs['Alpha'], b.smooth(base_fade[0], base_fade[1], b.add(oz, b.mul(0.08, b.sub(nz, 0.5)))))
    a = b.mul(a, b.add(0.8, b.mul(0.4, b.sub(nz, 0.5))))
    a = b.mul(a, k)
    b.out_emission(c, alpha=b.clamp01(a))
    return m


def puff_set(prefix, mat, n=6):
    """n puff prototypes (meshes), kept out of the scene; instances link their mesh data"""
    return [puff_proto(f'{prefix}_proto{k}', k, mat) for k in range(n)]


def place_puffs(prefix, protos, placements, coll=None):
    """placements: list of (x, y, z, width_m, height_m, rot_z, k_alpha, proto_index). Each instance is an object linking a
    prototype's mesh (Cycles instances it); its custom property 'k' (0-1) feeds the material's strength"""
    coll = coll or bpy.context.scene.collection
    obs = []
    for i, (x, y, z, w, h, rz, ka, pi_) in enumerate(placements):
        me = protos[pi_ % len(protos)].data
        ob = bpy.data.objects.new(f'{prefix}_{i:04d}', me)
        ob.location = (x, y, z)
        ob.scale = (w, w*0.8, h/0.45)
        ob.rotation_euler = (0.0, 0.0, rz)
        ob['k'] = float(ka)
        coll.objects.link(ob)
        obs.append(ob)
    return obs


def gap_wall_puffs(gaps, Zfn, step=170.0, seed=0):
    """cloud lobes down the walls and along the rim of each opening: a row inside the edge from the base up (the wall's
    lobes) and a row at the rim leaning in (the ring of heads), fixed by the boundary's arc length and the hash"""
    out = []
    for gi, g in enumerate(getattr(gaps, 'geoms', [gaps])):
        ring = g.exterior
        Lr = ring.length
        n = int(Lr/step)
        for j in range(n):
            s = j*Lr/n
            p = ring.interpolate(s); q = ring.interpolate((s+5.0) % Lr)
            tx, ty = q.x-p.x, q.y-p.y
            tl = math.hypot(tx, ty) or 1.0
            nx_, ny_ = ty/tl, -tx/tl                       # one of the normals; pick the one pointing into the gap
            if g.contains(__import__('shapely').Point(p.x+nx_*20, p.y+ny_*20)) is False:
                nx_, ny_ = -nx_, -ny_
            h1 = L.hsh(gi, j, seed+1); h2 = L.hsh(gi, j, seed+2); h3 = L.hsh(gi, j, seed+3)
            rimz = float(Zfn(p.x, p.y))
            # wall lobe: inside the edge, between the base and the rim
            w = 190.0+150.0*h1
            out.append((p.x+nx_*(40.0+50*h2), p.y+ny_*(40.0+50*h2), 600.0+(rimz-650.0)*(0.15+0.5*h3), w, w*0.55, 6.283*h2, 0.95, j))
            # rim head leaning over the opening
            w2 = 140.0+120.0*h3
            out.append((p.x-nx_*(30.0*h1), p.y-ny_*(30.0*h1), rimz-0.35*w2*0.55, w2, w2*0.6, 6.283*h1, 0.9, j+3))
    return out


# ------------------------------------------------------------------ revision v2: the deck top at region scale (SF2)
def streets_field(X, Y, wind_deg=45.0, cell=1800.0, stretch=3.0, seed=0.0):
    """cumulus clump into cloud streets along the wind (the wind blows toward the north-east, shot plan 2.1): an fbm
    stretched stretch x along the wind; 0-1"""
    a = math.radians(wind_deg)
    u = X*math.cos(a)+Y*math.sin(a); v = -X*math.sin(a)+Y*math.cos(a)
    return L.fbm(u/stretch, v, cell, 3, 0.55, 61.0+seed)


def deck_top_near(name, cam, mat, region=None, gaps=None, base_top=1400.0, r0=800.0, r1=8000.0, half_fov=72.0, na=720,
                  growth=1.003, near=(3600.0, 6800.0), town_pts=(), city_box=None):
    """the billowed deck top near the camera only (shot plan line 23: 'billowed cloud only near the camera'), revision v2
    (review-style-v1 SF2 3): heads at four scales (3,000 / 1,100 / 380 / 130 m) gathered into towers and cloud streets
    along the wind, with clear gaps between the streets where the cloud runs thin (never an even quilt), the heads'
    alpha fading over near[0]-near[1] into the translucent glow beyond. Attributes as deck_top (hrel, eglow, tglow,
    fade)."""
    import shapely
    X, Y = L.polar_xy(cam.pos[0], cam.pos[1], r0, r1, math.pi-math.radians(half_fov), math.pi+math.radians(half_fov), na, growth)
    d = np.hypot(X-cam.pos[0], Y-cam.pos[1])
    st = streets_field(X, Y)
    s = np.clip((st-0.38)/0.30, 0.0, 1.0)
    s = s*s*(3-2*s)                                            # 0 between streets, 1 on a street
    # billows as soft merged cells (sflib.cloud_thickness), never hemispheres: big masses 1.2 km, heads 420 m, small
    # heads 140 m; the towers where a street is strongest
    b1 = L.soft_cells(X, Y, 1300.0, warp=0.55, seed=11.0, lo=0.15, hi=0.85)
    b2 = L.soft_cells(X, Y, 430.0, warp=0.55, seed=12.0, lo=0.15, hi=0.80)
    b3 = L.soft_cells(X, Y, 150.0, warp=0.5, seed=13.0, lo=0.15, hi=0.80)
    H = (330.0*s**1.4*b1**0.6+120.0*(0.25+0.75*s)*b2**0.6+22.0*(0.3+0.7*s)*b3**0.6/(1.0+(d/6000.0)**2))
    Z = base_top-120.0*(1.0-s)+H                               # between streets the top sinks: thin cloud
    hs = 0.6*b2+0.4*b3
    hrel = np.clip(hs/max(np.quantile(hs, 0.95), 1e-6), 0, 1)*(0.5+0.5*s)
    fade = np.clip(1.0-(d-near[0])/(near[1]-near[0]), 0.0, 1.0)
    fade = fade*fade*(3-2*fade)
    fade *= 0.95+0.05*s                                         # (thick cloud: opaque near the camera)
    if region is not None:
        fade *= shapely.contains_xy(region, X, Y)
    if gaps is not None:
        dist = shapely.distance(gaps.boundary, shapely.points(X.ravel(), Y.ravel())).reshape(X.shape)
        gin = shapely.contains_xy(gaps, X, Y)
        wisp = L.fbm(X, Y, 220.0, 3, 0.6, 79.0)
        gg = np.clip((dist-500.0*wisp)/1100.0, 0, 1)
        fade *= np.where(gin, 0.0, gg*gg*(3-2*gg))
    Z = Z-d*d/(2*R_E)
    eg = np.zeros_like(X)
    for (tx, ty, tr) in town_pts:
        eg += np.exp(-((X-tx)**2+(Y-ty)**2)/(tr*tr))
    if city_box is not None:
        x0, x1, y0, y1 = city_box
        sx = 1.0/(1.0+np.exp(-(X-x0)/250.0))*1.0/(1.0+np.exp((X-x1)/250.0))
        sy = 1.0/(1.0+np.exp(-(Y-y0)/250.0))*1.0/(1.0+np.exp((Y-y1)/250.0))
        eg += sx*sy*(0.75+0.25*L.lowfreq(X, Y, 0.6, 1.0))
    eg = np.clip(eg, 0, 1)
    tg = eg*np.clip(0.5+0.5*L.lowfreq(X, Y, 0.35, 2.0), 0, 1)
    F = L.grid_faces(X.shape[0], na)
    keep = fade.ravel()[F].max(1) > 0.0
    return L.mesh_obj(name, np.stack([X, Y, Z], -1).reshape(-1, 3), F[keep][:, ::-1].copy(),
                      attrs={'hrel': ('POINT', hrel.ravel()), 'eglow': ('POINT', eg.ravel()), 'tglow': ('POINT', tg.ravel()),
                             'fade': ('POINT', fade.ravel())}, mat=mat, smooth=True)


def mat_glow_shell(name='deck_glow', lit='#6E5E66', thin='#4C4250', honey='#B47C3A', haze='#B8A0A8', haze_D=90000.0,
                   haze_max=0.6):
    """the deck top at region scale as a translucent honey glow over the land (shot plan line 23 and R8-13: cover
    0.35-0.5, the land's relief, rivers, roads, coast and towns reading through at 3:1 or more): emission over
    transparency; colour from the cloud's thickness (thick: honey-peach lit by the low western sky; thin: lavender),
    alpha per vertex ('a': the cover, feathered at the deck's edges and the gaps)"""
    m, b = L.new_material(name)
    a = b.attr('a').outputs['Fac']
    th = b.attr('th').outputs['Fac']
    tg = b.attr('tg').outputs['Fac']
    c = b.mix(b.smooth(0.2, 0.8, th), thin, lit)                # the top, dimly lit by the dusk sky
    c = b.mix(b.clamp01(b.mul(tg, 0.75)), c, honey)                 # honey pooling over the towns
    c = L.hazed(b, c, haze=haze, D=haze_D, mx=haze_max)
    b.out_emission(c, alpha=a)
    return m


def glow_shell(name, cam, mat, region, gaps=None, base_top=1400.0, r0=1600.0, r1=230000.0, half_fov=72.0, na=700,
               growth=1.004, cover=(0.35, 0.5), edge_w=1800.0, gap_w=1300.0, near=(3600.0, 6800.0), town_pts=()):
    """the translucent glow shell over the deck region (see mat_glow_shell). Near the camera it starts where the
    billowed heads fade (near), so the two hand over; its cover follows the cloud's thickness at 2.5 km cells; it thins
    over its last edge_w toward every outer edge and over gap_w round each gap, in wisps (the thickness breaks the
    feather), never a cut line"""
    import shapely
    X, Y = L.polar_xy(cam.pos[0], cam.pos[1], r0, r1, math.pi-math.radians(half_fov), math.pi+math.radians(half_fov), na, growth)
    d = np.hypot(X-cam.pos[0], Y-cam.pos[1])
    th = L.cloud_thickness(X, Y, cell=2500.0, warp=0.6, clump_cell=9000.0)
    a = cover[0]+(cover[1]-cover[0])*th
    inside = shapely.contains_xy(region, X, Y)
    din = np.zeros_like(X)
    din[inside] = shapely.distance(region.boundary, shapely.points(X[inside], Y[inside]))
    e = np.clip((din-600.0*(1.0-th))/edge_w, 0.0, 1.0)
    a *= np.where(inside, e*e*(3-2*e), 0.0)
    if gaps is not None:
        dist = shapely.distance(gaps.boundary, shapely.points(X.ravel(), Y.ravel())).reshape(X.shape)
        gin = shapely.contains_xy(gaps, X, Y)
        wisp = L.fbm(X, Y, 260.0, 3, 0.6, 77.0)
        g = np.clip((dist-700.0*(1.0-th)*wisp)/gap_w, 0.0, 1.0)
        a *= np.where(gin, 0.0, g*g*(3-2*g))
    nf = np.clip((d-near[0])/(near[1]-near[0]), 0.0, 1.0)
    a *= 0.55+0.45*nf                                           # under the near heads the glow is thinner
    a *= np.clip((d-r0)/1800.0, 0.0, 1.0)                        # and it starts with no edge
    tg = np.zeros_like(X)
    for (tx, ty, tr) in town_pts:
        tg += np.exp(-((X-tx)**2+(Y-ty)**2)/(tr*tr))
    tg = np.clip(tg, 0, 1)
    Z = base_top+40.0*th-d*d/(2*R_E)
    F = L.grid_faces(X.shape[0], na)
    keep = a.ravel()[F].max(1) > 0.003
    return L.mesh_obj(name, np.stack([X, Y, Z], -1).reshape(-1, 3), F[keep][:, ::-1].copy(),
                      attrs={'a': ('POINT', a.ravel()), 'th': ('POINT', th.ravel()), 'tg': ('POINT', tg.ravel())}, mat=mat, smooth=True)


# ------------------------------------------------------------------ revision v2: the wall's face and the cliff base (SF6)
FACE_STOPS = [(0.0, '#E2AC5E'), (0.18, '#E3B36C'), (0.45, '#DDB48A'), (0.75, '#D3B7A8'), (1.0, '#CDBBC0')]   # world.FACE_STOPS


def face_wall(name, cam, mat, face_x, base=600.0, top=1400.0, y0=-2000.0, y1=2000.0, ny=900, nz=360):
    """the deck's cliff face over the quay as a cloud bank (style item 2): a heightfield standing on the face plane, its
    bulge toward the sea built of soft merged heads at four scales (520 / 210 / 90 / 35 m, sflib.soft_cells, never
    hemispheres or rows), stacked as cumulus columns with clear creases between them (cells stretched 1.6 x upward); its
    top edge billowed against the sky (heads 30-140 m tall, never a flat band); its foot the underside's pouches carried
    to the edge: hanging lobes 20-70 m below the base, round-bottomed, so the cliff base is never a ruled line.
    Attributes: f (height fraction 0-1 for the face gradient), crease (0 on a head, 1 in a crease), rim (near the top
    silhouette), foot (near the base)."""
    ys = np.linspace(y0, y1, ny)
    zs = np.linspace(base-90.0, top+170.0, nz)
    Yg, Zg = np.meshgrid(ys, zs)
    c1 = L.soft_cells(Yg, Zg/1.25, 520.0, warp=0.55, seed=31.0, lo=0.1, hi=0.85)
    c2 = L.soft_cells(Yg, Zg/1.2, 210.0, warp=0.55, seed=32.0, lo=0.1, hi=0.85)
    c3 = L.soft_cells(Yg, Zg/1.1, 90.0, warp=0.5, seed=33.0, lo=0.1, hi=0.85)
    c4 = L.soft_cells(Yg, Zg, 35.0, warp=0.5, seed=34.0, lo=0.1, hi=0.85)
    bul = 95.0*c1**0.7+42.0*c2**0.7+16.0*c3**0.7+5.0*c4**0.7
    crease = 1.0-np.clip(0.55*c1+0.3*c2+0.15*c3, 0, 1)
    # the billowed top: heads on the skyline
    tb = top-85.0+85.0*L.soft_cells(ys, np.zeros_like(ys), 260.0, warp=0.4, seed=35.0, lo=0.1, hi=0.85)**0.8 \
        + 35.0*L.soft_cells(ys, np.full_like(ys, 7.0), 95.0, warp=0.4, seed=36.0, lo=0.1, hi=0.85)**0.8
    # the foot: hanging lobes (the underside's pouches carried to the edge)
    fb = base-20.0-50.0*L.soft_cells(ys, np.full_like(ys, 3.0), 150.0, warp=0.4, seed=37.0, lo=0.1, hi=0.85)**0.7
    tbG = np.broadcast_to(tb, Yg.shape); fbG = np.broadcast_to(fb, Yg.shape)
    # rounded top and bottom: the bulge closes toward the silhouettes so heads curl over (never a cut edge)
    ut = np.clip((tbG-Zg)/240.0, 0.0, 1.0); ub = np.clip((Zg-fbG)/60.0, 0.0, 1.0)
    roll = np.sqrt(ut*(2-ut))*np.sqrt(ub*(2-ub))
    strip_k = np.clip((Zg-(base+80.0))/120.0, 0.0, 1.0)            # the strip's band (600-675 m) stays flat, in front
    strip_k = strip_k*strip_k*(3-2*strip_k)
    Xg = face_x+bul*roll*np.maximum(strip_k, (Zg < base)*1.0)+25.0*roll
    Zc = np.clip(Zg, fbG, tbG)
    f = np.clip((Zc-base)/(top-base), 0.0, 1.0)
    rim = 1.0-np.clip((tbG-Zg)/80.0, 0, 1)
    foot = 1.0-np.clip((Zg-fbG)/90.0, 0, 1)
    F = L.grid_faces(nz, ny)
    inside = (Zg <= tbG+1e-3) & (Zg >= fbG-1e-3)
    keep = inside.ravel()[F].all(1)
    return L.mesh_obj(name, np.stack([Xg, Yg, Zc], -1).reshape(-1, 3), F[keep][:, ::-1].copy(),
                      attrs={'f': ('POINT', f.ravel()), 'crease': ('POINT', crease.ravel()), 'rim': ('POINT', rim.ravel()),
                             'foot': ('POINT', foot.ravel())}, mat=mat, smooth=True)


def mat_face(name='deck_face', haze='#B4A2B4', haze_D=30000.0, haze_max=0.6, sky_light=(0.35, 0.0, 1.0), wrap=0.5):
    """the face's look: the plan's FACE_STOPS gradient (honey glowing from within at the base, lavender toward the top),
    lit softly by the sky in front and above (it faces east, away from the afterglow), the creases between heads a step
    darker and cooler, a silver-gold rim where the billowed top is backlit by the afterglow behind it, and the foot's
    hanging lobes deep honey (the underside carried to the edge)"""
    m, b = L.new_material(name)
    f = b.attr('f').outputs['Fac']; cr = b.attr('crease').outputs['Fac']
    rim = b.attr('rim').outputs['Fac']; foot = b.attr('foot').outputs['Fac']
    ramp = b.node('ShaderNodeValToRGB')
    cr_ = ramp.color_ramp
    cr_.interpolation = 'EASE'
    cr_.elements[0].position = 0.0; cr_.elements[0].color = lin(FACE_STOPS[0][1])
    cr_.elements[1].position = 1.0; cr_.elements[1].color = lin(FACE_STOPS[-1][1])
    for (p_, h_) in FACE_STOPS[1:-1]:
        e = cr_.elements.new(p_); e.color = lin(h_)
    b.nt.links.new(f, ramp.inputs[0])
    base_c = ramp.outputs[0]
    geo = b.geo()
    N = geo.outputs['Normal']
    sl = b.vec(tuple(np.array(sky_light)/np.linalg.norm(sky_light)))
    lit = b.smooth(0.0, 1.0, b.math('DIVIDE', b.add(b.dot(N, sl), wrap), 1.0+wrap))
    c = b.cscale(base_c, b.add(0.80, b.mul(0.26, lit)))
    c = b.mix(b.mul(b.smooth(0.35, 0.9, cr), 0.55), c, b.cmul(c, '#B7A3B8'))          # creases: darker, cooler
    I = geo.outputs['Incoming']
    facing = b.math('ABSOLUTE', b.dot(N, I))
    edge = b.mul(b.sub(1.0, facing), b.sub(1.0, facing))
    c = b.cadd(c, b.cscale('#FFE2B8', b.mul(b.mul(edge, rim), 0.55)))               # the backlit rim on the top billows
    c = b.mix(b.mul(foot, 0.75), c, '#7A5A44')                                       # the foot: the underside's lit bellies
    c = L.hazed(b, c, haze=haze, D=haze_D, mx=haze_max)
    alpha = b.smooth(0.0, 0.25, facing)
    b.out_emission(c, alpha=alpha)
    return m
