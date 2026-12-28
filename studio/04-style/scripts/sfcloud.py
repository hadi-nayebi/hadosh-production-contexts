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
