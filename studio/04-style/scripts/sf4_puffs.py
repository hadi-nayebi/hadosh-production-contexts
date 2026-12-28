"""Style frame 4, film time 2:05.3 (C13, 900 m up over the sea, 24 mm, pitch +1.15): Act 4's spreading layer.

v3 (review-style-v2 SF4 1-4):
- the layer is a newborn field of small cumulus CLUMPS, never cotton balls, popcorn or emoji: each clump one mesh on a
  flat base (a shared dark base line with a faint honey glow from within), a main crown with two to seven smaller heads
  merging into it, cauliflower lumps on the crowns, wider than tall, stretched along the wind into short cloud streets;
  one light for the whole layer (the low sun behind it in the west: faces toward the camera in cool mauve shade, crowns
  lifted by the sky, a warm rim on backlit silhouettes); larger and closer on the streets, small and sparse between, the
  outer 900 m breaking into scattered small clumps (R82-1); nearer clumps overlap farther ones;
- the rain falls only from under a clump's base, as soft veils about 26 px wide;
- the city: roofs in families by district (no checkerboard), walls a step darker than roofs so the near facades read,
  its paved ground fading into the land through a ragged footprint, the suburbs in the city's tones, woodlots and tree
  belts round its edge, roads out into the land;
- the land beyond is the region of SF2 and SF3 at dusk: relief rising inland, the western hills and river valleys,
  fields, woods, towns as built-up patches with their lights and the roads between them, hazing into the dusk.
Pass: 'a layer of small clouds forming over a city at dusk, rain falling from them'; fail: cotton balls, popcorn, emoji,
jellyfish, a tray on an empty plain, a quilt.
"""
import sys
import os
import math
import time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sflib as L
from sflib import PAL, lin, hsh
import bpy

T = 125.3
TAG = 'sf4_0205'
ENV = os.environ
t0 = time.time()
sc = L.new_scene(TAG)
L.make_groups()
cam = L.camera_at(T, clip_start=2.0, clip_end=3.0e5)

import sfstage as S
import sfcloud as K
import sfchar as C
import world as Wd
import timeline as Tl
import sfregion as RG
import shapely

FILM = 600.0
R = Tl.film_r(T)                  # 2,465.8 m: the front has reached the cliff line
XC, YC = Tl.FILM_XC, Tl.FILM_YC

# ---- the dusk sky from 900 m (no deck overhead): peach afterglow on the horizon, lavender above
L.world_gradient([(-4.0, '#C7A79E'), (-0.9, PAL['afterglow_hot']), (1.0, '#E3BCA0'), (3.5, '#D6B3AA'), (8.0, '#C2AAB8'),
                  (18.0, PAL['sky_low']), (35.0, PAL['sky_mid']), (80.0, PAL['sky_top'])])

# ---- the stage: the city at dusk, the terrain to the hills, the river and its trees
haze_air = '#B39CA8'             # open dusk air (no deck): lighter, peach-mauve (for the clouds)
haze_land = '#8E7E90'            # the land and city under it: the dusk air seen down onto shaded ground
m_city = S.mat_stage('stage_city', haze=haze_land, haze_D=13000.0, haze_max=0.7, honey_from_above=0.06, sky=0.40, roof_sky=0.14,
                     win_fade=(3000.0, 6000.0), win_gain=1.25, roof_var=0.16, roof_family=0.22, wall_k=0.58)   # v3: roofs in families, facades read
blds = S.visible_buildings(cam, maxd=12000.0, margin_px=300.0, pool=S.with_landmarks(Wd.CITY))
S.city_mesh('city', blds, m_city, chamfer=1.2, cam=cam, detail_d=1500.0, roof_d=5000.0)
SUB = S.suburbs()
for b_ in SUB:                     # v3: the suburbs in the city's own plaster tones (v2 darkened them to nothing), so the
    b_.col = L.mix_hex(b_.col, '#9C927E', 0.30)      # built area runs out raggedly into the land, never a tray's edge
S.city_mesh('suburbs', SUB, m_city, chamfer=0.8, cam=cam, detail_d=0.0, roof_d=5000.0)
m_ground = S.mat_ground('stage_ground', haze=haze_land, haze_D=18000.0, haze_max=0.75, fields=1.0, light=1.0,
                         far_haze=('#C9A99E', 16000.0, 32000.0))
# v3 (review-style-v2 SF4 3): the region beyond the city is the land of SF2 and SF3 at dusk (relief rising inland, the
# western hills, the river valleys, fields), with its towns, villages and roads lit, the far ridges hazing into the dusk
_SETS = [(x, y, rk) for (x, y, rk, kind, ang) in RG.settlements(r_max=110000.0)]
_SX = np.array([q[0] for q in _SETS]); _SY = np.array([q[1] for q in _SETS]); _SR = np.array([q[2] for q in _SETS])*1000.0


def ground_v3(X, Y, Z):
    """v3: the city's paved ground fades into the land through a ragged, domain-warped footprint that runs out along
    its roads (sfregion.city_density3), never a rectangle (the tray)"""
    C = S.ground_colour(X, Y, Z)
    D, _ = RG.city_density3(X, Y)
    land = np.array(lin(PAL['land'])[:3], np.float32); street = np.array(lin(PAL['street'])[:3], np.float32)
    k = np.clip(D/0.22, 0.0, 1.0)[..., None]
    outer = ((X < -1300.0) | (np.abs(Y) > 1600.0))[..., None]
    sea = (X > np.vectorize(Wd.shore_x)(Y))[..., None]
    inner = np.where(outer, street*k+land*(1-k), C)
    out = np.where(sea, C, np.where(outer, inner, C*(0.6+0.4*k)+land*(0.4-0.4*k)))
    # the region: towns as built-up grey-brown patches, woods darker, slopes shaded by the low western light
    from scipy.spatial import cKDTree
    tr = cKDTree(np.stack([_SX, _SY], 1))
    dd, ii = tr.query(np.stack([X.ravel(), Y.ravel()], 1), k=3)
    tw = np.zeros(X.size)
    for j in range(3):
        tw = np.maximum(tw, np.exp(-(dd[:, j]/(0.55*_SR[ii[:, j]]))**2))
    tw = tw.reshape(X.shape)[..., None]
    town = np.array(lin('#7A7068')[:3], np.float32)
    wood = np.array(lin('#4A5444')[:3], np.float32)
    wk = (np.clip((L.fbm(X, Y, 1800.0, 3, 0.55, 41.0)-0.58)/0.1, 0.0, 1.0)*0.8)[..., None]
    reg = out*(1-wk)+wood*wk
    reg = reg*(1-0.85*tw)+town*0.85*tw
    zr = RG.relief(X, Y, curvature=False)
    gx = np.gradient(zr, axis=0); gy = np.gradient(zr, axis=1)
    slope = np.clip(0.5-0.018*(gx+gy), 0.0, 1.0)[..., None]        # a crude western light on the slopes
    reg = reg*(0.82+0.36*slope)
    far = (outer & ~sea)
    return np.where(far, reg, out)


S.terrain('terrain', cam, m_ground, r0=200.0, r1=110000.0, half_fov=45.0, na=520, growth=1.0052,
          z_fn=lambda X, Y: RG.relief(X, Y, cam), colour=ground_v3)
m_water = S.mat_water('stage_water', near_col='#4E5470', refl_near='#7E7088', refl_far=PAL['afterglow_hot'], far=(2500.0, 9000.0),
                      haze=haze_land, haze_D=9000.0, haze_max=0.6)
S.river('river', m_water)
m_tree = S.mat_trees('stage_trees', haze=haze_land, haze_D=9000.0, haze_max=0.8)
S.river_trees('river_trees', m_tree, x0=1700.0, x1=-3000.0)
S.street_trees('street_trees', m_tree, cam, maxd=4200.0, kinds=('mid', 'new', 'town'))
# v3: woodlots and tree belts round the city's edge and its suburbs (clustered by a slow field), breaking the blocks'
# straight edges into the land
import bmesh as _bm
_b = _bm.new(); _bm.ops.create_icosphere(_b, subdivisions=1, radius=1.0)
_tv = np.array([v.co[:] for v in _b.verts]); _tf = np.array([[v.index for v in f.verts] for f in _b.faces]); _b.free()
TVs, TFs = [], []
gx_, gy_ = np.meshgrid(np.arange(-3400.0, 1800.0, 22.0), np.arange(-3600.0, 3600.0, 22.0))
gx_ = gx_.ravel()+(L.hsh_np(gx_.ravel(), gy_.ravel(), 601.0)-0.5)*18.0; gy_ = gy_.ravel()+(L.hsh_np(gy_.ravel(), gx_.ravel(), 602.0)-0.5)*18.0
dxr = np.maximum(np.maximum(-1240.0-gx_, gx_-1700.0), 0.0); dyr = np.maximum(np.maximum(-1520.0-gy_, gy_-1520.0), 0.0)
band = np.hypot(dxr, dyr)
wl = L.fbm(gx_, gy_, 420.0, 3, 0.55, 611.0)
keep = (band > 0.0) & (band < 1800.0) & (wl > 0.55) & (L.hsh_np(gx_, gy_, 603.0) < 0.75)
keep &= gx_ < np.vectorize(Wd.shore_x)(gy_)-40.0
keep &= np.abs(gy_-RG.river_y3(gx_)) > 70.0
tx, ty = gx_[keep], gy_[keep]
tz = RG.relief(tx, ty, curvature=False)
for i_, (x, y, z) in enumerate(zip(tx, ty, tz)):
    r_ = 5.0+4.0*L.hsh(i_, 1, 604)
    TVs.append(_tv*np.array([r_, r_, r_*0.9])+np.array([x, y, z+r_*0.8])); TFs.append(_tf+i_*len(_tv))
if TVs:
    m_wood = L.new_material('woodlots'); mw_, b = m_wood
    nzw = b.sep(b.geo().outputs['Normal'])[2]
    b.out_emission(L.hazed(b, b.cscale(b.rgb('#3A4636'), b.add(0.85, b.mul(0.3, b.math('MAXIMUM', nzw, 0.0)))), haze=haze_land, D=13000.0, mx=0.7))
    L.mesh_obj('woodlots', np.concatenate(TVs), np.concatenate(TFs).astype(np.int32), mat=mw_, smooth=True)

# ---- the layer (v3, review-style-v2 SF4 1): small cumulus CLUMPS, never icons. Clump centres on a fixed 240 m world
#      lattice inside the film's ragged outline; on the cloud streets (along the wind) they are larger and closer, between
#      them small and sparse; each clump is one mesh on a flat base (a shared dark-honey base line) with a main crown and
#      two to seven smaller heads merging into it; one light for the whole layer; nearer clumps overlap farther ones; in
#      the outer 900 m the edge breaks into scattered small clumps (R82-1: never a closed outline).
G = 240.0
clumps = []
ixa = int((XC-R)//G)-1; ixb = int(min(XC+R, Wd.FACE)//G)+1
iya = int((YC-R)//G)-1; iyb = int((YC+R)//G)+1
for ix in range(ixa, ixb+1):
    for iy in range(iya, iyb+1):
        px_ = (ix+0.2+0.6*Wd.hsh(ix, iy, 821))*G
        py_ = (iy+0.2+0.6*Wd.hsh(ix, iy, 822))*G
        if px_ > Wd.FACE-30.0:
            continue
        dx, dy = px_-XC, py_-YC
        dist = math.hypot(dx, dy)
        q = math.atan2(dy, dx)
        redge = R*Tl._film_shape(q, T)
        if dist >= redge:
            continue
        age = T-Tl._film_t_of_r(dist/Tl._film_shape(q, T))
        outer = (redge-dist) < 900.0
        ek = min(max(((redge-dist)/900.0-0.85*Wd.hsh(ix, iy, 827))/0.15, 0.0), 1.0)
        k = Tl._sm(min(age/0.5, 1.0))*ek
        if k <= 0.03:
            continue
        cc = cam.to_cam(np.array([px_, py_, FILM]))
        if cc[2] < 30.0 or abs(cc[0]) > cc[2]*1.2*960.0/cam.fpx+300.0:
            continue
        st = float(K.streets_field(np.array(px_), np.array(py_), cell=700.0, stretch=2.6))
        sv = min(max((st-0.32)/0.36, 0.0), 1.0)
        if Wd.hsh(ix, iy, 831) > 0.30+0.70*sv:
            continue
        R0 = (70.0+150.0*sv**1.2*(0.6+0.4*Wd.hsh(ix, iy, 832)))*(0.55 if outer else 1.0)
        H0 = R0*(0.36+0.12*Wd.hsh(ix, iy, 833))
        nh = 2+int((3+3*sv)*Wd.hsh(ix, iy, 834))
        heads = [(0.12*R0*(Wd.hsh(ix, iy, 835)-0.5), 0.12*R0*(Wd.hsh(ix, iy, 836)-0.5), 0.62*R0, H0)]
        for j in range(nh):
            a_ = 6.283*(j/nh)+1.3*Wd.hsh(ix, iy, 840+j)
            rr = R0*(0.45+0.35*Wd.hsh(ix, iy, 850+j))
            # along the wind (north-east) clumps stretch a little: cloud streets
            ca_, sa_ = math.cos(a_)*1.25*rr, math.sin(a_)*0.75*rr     # stretched along the wind (north-east): a street
            ox, oy = 0.707*(ca_-sa_), 0.707*(ca_+sa_)
            heads.append((ox, oy, R0*(0.28+0.22*Wd.hsh(ix, iy, 860+j)), H0*(0.40+0.40*Wd.hsh(ix, iy, 870+j))))
        clumps.append(dict(base=(px_, py_, FILM-6.0+12.0*Wd.hsh(ix, iy, 838)), heads=heads, k=min(1.0, 0.4+0.8*k), R0=R0,
                           seed=float(ix*31+iy*17)))
m_clump = K.mat_clump('film_clump', haze=haze_air)
K.clump_mesh('film_clumps', clumps, m_clump)
place = clumps

# ---- the faint haze of the film under the puffs (nested, the outermost clear): one soft disc, its alpha by radius
m_fh = L.new_material('film_haze')
mf, b = m_fh
a = b.attr('fa').outputs['Fac']
b.out_emission(L.hazed(b, b.rgb('#F0C27E'), haze=haze_air, D=12000.0, mx=0.7), alpha=a)
nrr, naa = 40, 240
rr = np.linspace(0, 1, nrr)
aa = np.linspace(0, 2*math.pi, naa, endpoint=False)
V, A = [], []
for r_ in rr:
    for q in aa:
        rad = R*Tl._film_shape(q, T)*r_
        x, y = XC+rad*math.cos(q), YC+rad*math.sin(q)
        V.append((min(x, Wd.FACE), y, FILM-12.0))
        A.append(0.08*max(0.0, 1.0-r_/0.75)**1.5)
F = []
for i in range(nrr-1):
    for j in range(naa):
        a0 = i*naa+j; a1 = i*naa+(j+1) % naa
        F.append((a0, a1, a1+naa, a0+naa))
L.mesh_obj('film_haze', np.array(V), np.array(F, np.int32), attrs={'fa': ('POINT', np.array(A))}, mat=mf)

# ---- the first rain under the film: soft striated shafts from the film to 0.36 of the roofs it covers, each with a
#      landing glow; only shafts whose roof is inside the frame (so nothing hangs to the frame edge)
f_ = 0.36
m_thr = L.new_material('rain_shaft')
mt, b = m_thr
uvn = b.node('ShaderNodeUVMap'); uvn.uv_map = 'uv'
u_, v_, _ = b.sep(uvn.outputs[0])
st1 = b.noise(b.comb(b.mul(u_, 16.0), b.mul(v_, 0.3), b.attr('seed').outputs['Fac']), 1.0, detail=2.0, rough=0.5)
stri = b.smooth(0.45, 0.7, st1)                                       # striations along the fall
edge = b.mul(b.smooth(0.0, 0.25, u_), b.sub(1.0, b.smooth(0.75, 1.0, u_)))
grad = b.add(0.25, b.mul(0.75, b.smooth(0.0, 0.85, v_)))              # fading in toward the roof (v = 1 at the roof)
top = b.smooth(0.0, 0.08, v_)
a_sh = b.mul(b.mul(b.mul(stri, edge), b.mul(grad, top)), b.attr('ta').outputs['Fac'])
b.out_emission(L.hazed(b, b.rgb(PAL['honey']), haze=haze_air, D=9000.0, mx=0.6), alpha=a_sh)
from scipy.spatial import cKDTree
_ctree = cKDTree(np.array([c['base'][:2] for c in clumps]))
TV, TF, TA, TUV, TS = [], [], [], [], []
_taken = []
beads, bsz, lands, lsz = [], [], [], []
for bld in Wd.CITY:
    if bld.kind not in ('new', 'mid', 'old', 'town', 'bay'):
        continue
    x, y = float(bld.c[0]), float(bld.c[1])
    if not (Wd.hsh(bld.i, bld.j, 13) < f_ and Tl.in_film(x, y, T, 60.0)):
        continue
    qq = math.atan2(y-YC, x-XC)
    if math.hypot(x-XC, y-YC) > R*Tl._film_shape(qq, T)-250.0:     # only under the ragged layer itself
        continue
    dd_, ii_ = _ctree.query((x, y))
    if dd_ > 0.55*clumps[ii_]['R0']:                               # v3: rain falls only from under a clump's base
        continue
    cc = cam.to_cam(np.array([x, y, 300.0]))
    if cc[2] < 50 or abs(cc[0]/cc[2]*cam.fpx) > 1000:
        continue
    rx, ry, rz = cam.px(np.array([x, y, bld.h]))
    if not (0.0 < float(ry) < L.H-24.0 and 24.0 < float(rx) < L.W-24.0):
        continue                                    # its roof must be in frame
    d = float(np.linalg.norm(cc))
    if d > 4200.0:
        continue
    bx = cc[0]/cc[2]*cam.fpx
    if any(abs(bx-o_) < 12.0 for o_ in _taken):     # shafts at least 12 px apart
        continue
    _taken.append(bx)
    fade = min(1.0, (4200.0-d)/1500.0)
    w = max(12.0, 26.0*cc[2]/cam.fpx)               # v3: a soft veil about 26 px wide on screen (rain from a cloud's base)
    top_ = np.array([x, y, FILM-8.0]); bot = np.array([x, y, bld.h+0.5])
    side = cam.right*w/2
    i = len(TV)
    TV += [top_-side, top_+side, bot+side, bot-side]
    TF.append((i, i+1, i+2, i+3)); TA += [0.34*fade]*4; TS += [float(len(TF))*1.7]*4
    TUV += [(0, 0), (1, 0), (1, 1), (0, 1)]
    lands.append((x, y, bld.h+1.0)); lsz.append((max(3.0, 5.0*cc[2]/cam.fpx), fade))
    fp, vc = Wd.fall_profile(bld.h)
    for kb in range(4):
        tau = ((Wd.hsh(bld.i, bld.j, 70)+kb/3.5) % 1.0)*1.2
        zb, vb = fp(tau)
        if zb < bld.h+1:
            continue
        beads.append((x, y, zb)); bsz.append((max(2.75, 3.4*cc[2]/cam.fpx), fade))
if TV:
    ob = L.mesh_obj('rain_shafts', np.array(TV), np.array(TF, np.int32), attrs={'ta': ('POINT', np.array(TA)), 'seed': ('POINT', np.array(TS))}, mat=mt)
    uvl = ob.data.uv_layers.new(name='uv'); uvl.data.foreach_set('uv', np.array(TUV, np.float32).ravel())
m_bd = C.mat_sprite('rain_bead', halo=0.3, core=0.32, soft=0.12)
if beads:
    bcol = np.tile(np.array(lin(L.mix_hex(PAL['honey'], PAL['warm_white'], 0.35))[:3], np.float32), (len(beads), 1))
    C.sprites('rain_beads', cam, np.array(beads), np.array([s_[0] for s_ in bsz])/0.32*0.5,
              bcol, np.array([0.45*s_[1] for s_ in bsz]), m_bd, lift=1.0, elong=1.8)      # each drop's drawn smear (rule 5.0.6)
if lands:                                           # the landing glow on each roof (the room under it warming)
    m_ld = C.mat_sprite('landing_glow', halo=0.5, core=0.18, soft=0.12)
    C.sprites('landing_glow', cam, np.array(lands), np.array([s_[0] for s_ in lsz])*1.6,
              np.tile(np.array(lin(PAL['honey'])[:3], np.float32), (len(lands), 1)), np.array([0.8*s_[1] for s_ in lsz]), m_ld, lift=2.0)

# ---- v3: the region's towns and roads at dusk (lights on, dim against the dusk land), beyond the city; the city's edge
#      runs out into the land along its roads (dark ribbons with lamps), never a tray on a plain
el = np.array(lin(PAL['electric'])[:3]); wa = np.array(lin('#F2E6CE')[:3])
SET = RG.settlements(r_max=110000.0)
vis_set, P_l, W_l, C_l = [], [], [], []
for i, (x, y, rk, kind, ang) in enumerate(SET):
    c = cam.to_cam(np.array([x, y, 0.0]))
    if c[2] < 800 or abs(c[0]/c[2]*cam.fpx) > 1100 or abs(c[1]/c[2]*cam.fpx) > 700:
        continue
    if math.hypot(x-200.0, y) < 2600.0:
        continue
    vis_set.append((x, y, rk, kind, ang))
    tp, tw = RG.town_points(x, y, rk, kind, ang, i)
    for (px_, py_), w in zip(tp, tw):
        if RG.on_land(px_, py_, 30.0):
            P_l.append((px_, py_)); W_l.append(w); C_l.append(wa if hsh(i, int(px_), 562) < 0.6 else el)
m_road = L.new_material('roads'); mrd, b = m_road
b.out_emission(L.hazed(b, b.rgb('#4A4650'), haze=haze_land, D=16000.0, mx=0.8))
RV, RF = [], []
ROUTES = RG.roads(vis_set+[(200.0, 0.0, 2.6, 'city', 0.0)], max_len=26000.0)
allp = np.concatenate(ROUTES) if ROUTES else np.zeros((0, 2))
allz = RG.relief(allp[:, 0], allp[:, 1], cam)+1.5 if len(allp) else np.zeros(0)
landm = np.array([RG.on_land(x, y, 40.0) for (x, y) in allp]) if len(allp) else np.zeros(0, bool)
off = 0
for route in ROUTES:
    n_ = len(route)
    zr = allz[off:off+n_]; lm = landm[off:off+n_]; off += n_
    cum = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(route, axis=0).T))])
    for k_ in range(n_-1):
        p0, p1 = route[k_], route[k_+1]
        if not (lm[k_] and lm[k_+1]):
            continue
        d0 = float(np.hypot(p0[0]-cam.pos[0], p0[1]-cam.pos[1]))
        w_ = max(9.0, 1.6*math.hypot(d0, cam.pos[2])/cam.fpx)
        t_ = np.array(p1)-np.array(p0); t_ /= max(np.linalg.norm(t_), 1e-6); nrm = np.array([-t_[1], t_[0]])*w_/2
        z0, z1 = float(zr[k_]), float(zr[k_+1])
        i_ = len(RV)
        RV += [(p0[0]+nrm[0], p0[1]+nrm[1], z0), (p0[0]-nrm[0], p0[1]-nrm[1], z0), (p1[0]-nrm[0], p1[1]-nrm[1], z1), (p1[0]+nrm[0], p1[1]+nrm[1], z1)]
        RF.append((i_, i_+1, i_+2, i_+3))
    s_ = 0.0
    while s_ < cum[-1]:
        x = np.interp(s_, cum, route[:, 0]); y = np.interp(s_, cum, route[:, 1])
        dd = float(np.linalg.norm(np.array([x, y, 0.0])-cam.pos))
        if RG.on_land(x, y, 40.0) and math.hypot(x-200.0, y) > 4500.0:
            P_l.append((x, y)); W_l.append(0.35+0.2*hsh(int(x), int(y), 563)); C_l.append(wa)
        s_ += max(30.0, (4.0+3.0*hsh(int(s_), 3, 564))*dd/cam.fpx)
if RF:
    L.mesh_obj('roads', np.array(RV), np.array(RF, np.int32), mat=mrd)
if P_l:
    P2 = np.array(P_l)
    P3 = np.column_stack([P2, RG.relief(P2[:, 0], P2[:, 1], cam)+4.0]); Wl = np.array(W_l); Cl = np.array(C_l)
    ok = RG.in_view(cam, P3); P3, Wl, Cl = P3[ok], Wl[ok], Cl[ok]
    ok = RG.thin_by_pixels(cam, P3, Wl, min_px=3.0); P3, Wl, Cl = P3[ok], Wl[ok], Cl[ok]
    d_l = np.linalg.norm(P3-cam.pos[None, :], axis=1)
    g = np.clip((Wl-0.5)/0.5, 0, 1)
    far = np.clip(1.0-(d_l-10000.0)/24000.0, 0.0, 1.0)**1.5
    core = np.clip((1.0+1.6*g)*(8000.0/d_l)**0.2, 1.0, 2.6)
    m_tl = C.mat_sprite('town_lights', halo=0.2, core=0.36, soft=0.14)
    C.sprites('town_lights', cam, P3, RG.sprite_px(cam, P3, core, 2.8), Cl, np.clip((0.25+0.55*g)*far, 0, 1), m_tl, lift=3.0)

t_build = time.time()-t0
if ENV.get('SF_TEST'):
    sc.render.resolution_percentage = int(ENV.get('SF_PCT', '50'))
    sc.cycles.samples = int(ENV.get('SF_SAMPLES', '8'))
    sc.cycles.seed = int(ENV.get('SF_SEED', '0'))
    if ENV.get('SF_MASK_RAIN'):                      # a mask of the rain (shafts, beads, landing glows) for the seed test
        import bpy as _b
        L.render_mask(ENV['SF_MASK_RAIN'], [o for o in _b.context.scene.objects if o.name.startswith(('rain_', 'landing_'))])
    sc.render.filepath = '/tmp/sf/test4_'+ENV['SF_TEST']+'.png'
    bpy.ops.render.render(write_still=True)
    raise SystemExit
frame = f'{L.OUT}/frames/{TAG}.png'
times = L.render_timed(frame, warm=True)
size = L.save_blend(f'{L.OUT}/{TAG}.blend')
info = dict(tag=TAG, t=T, build_s=round(t_build, 1), render=times, blend_mb=round(size, 1), clumps=len(place), shafts=len(TF),
            beads=len(beads), buildings=len(blds), camera=dict(pos=cam.pos.tolist(), pitch=cam.pitch, yaw=cam.yaw, focal=cam.focal))
L.log_json(f'{L.OUT}/frames/{TAG}.json', info)
print(info)
