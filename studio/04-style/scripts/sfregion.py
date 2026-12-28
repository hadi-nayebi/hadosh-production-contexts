"""Quadrillion stage 3: the region at night (SF2 under the deck's glow, SF3 "cognitive"), revision v2.

One land for both frames (review-style-v1 SF2 4, SF3 1-8):
- the land is real land: relief (the western hills, a regional fbm inland, river valleys carved into it), shaded at
  6-10 % luminance by a low cool sky light from the west, so a descent registers; never a flat tabletop;
- the coast is natural (world.shore_x) and soft: the land/sea edge is feathered over about 2.5 px on screen (a signed
  distance to the coast, scaled by the camera distance), never stair-stepped; the sea is dark and carries no light;
- rivers run continuously from the hills to the coast (the city's river, four regional rivers), at least 2 px wide on
  screen, a cool dark line a step below the land, never stopping mid-land;
- settlements are organic: each town is a dense bright core thinning outward on its own street grid, with arms along
  its roads and its river; villages on a jittered 3 km grid where land is low and near water; the city is drawn from
  its own blocks (the old town densest and brightest), its river and its dark park (the meadows), suburbs thinning out;
- roads are faint strings of small lights between neighbouring settlements (curved routes, never straight lines);
- lights are sized in pixels and fall with distance: cores 1.4-3 px, halos at most 3 x the core; far towns read as
  clusters of small points with one faint shared glow, never single large discs (no bubbles, no bokeh);
- honey (SF3) grows inside the white clusters, at its own positions between the white points, densest at the cores;
  never a fixed-offset twin of a white point, and never over water.
Everything is deterministic (fixed hashes and world functions).
"""
import math
import numpy as np
import bpy
import sflib as L
from sflib import PAL, lin, hsh
import world as Wd
import scenes as Sc

R_E = 6371000.0

# ------------------------------------------------------------------ the coast as a table (vectorised shore_x)
SHORE_Y = np.arange(-420000.0, 420001.0, 40.0)
SHORE_X = np.array([Wd.shore_x(y) for y in SHORE_Y])
_SL = np.gradient(SHORE_X, SHORE_Y)


def shore_xv(Y):
    return np.interp(Y, SHORE_Y, SHORE_X)


def coast_sd(X, Y):
    """signed distance to the coast in metres (+ on land), by the coastline's local slope"""
    s = np.interp(Y, SHORE_Y, _SL)
    return (shore_xv(Y)-X)/np.sqrt(1.0+s*s)


def on_land(x, y, margin=0.0):
    return x < Wd.shore_x(y)-margin


# ------------------------------------------------------------------ rivers (continuous, hills to coast)
def _walk(x, y, heading, length, k):
    """a meandering path from (x, y) for `length` metres (2-12 km meanders), 250 m steps"""
    pts = []
    a = math.radians(heading)
    for i in range(int(length/250.0)+1):
        s = i*250.0
        m = (math.sin(s/11000.0+k)*0.55+math.sin(s/3700.0+2*k)*0.35+math.sin(s/1300.0+3*k)*0.15)
        pts.append((x, y))
        x += 250.0*math.cos(a+m); y += 250.0*math.sin(a+m)
    return np.array(pts)


def river_y3(x):
    """v3 (review-style-v2 SF3 2): the city's river as world.river_y through the city, then meandering west of it with an
    amplitude growing from 0 at x -1.5 km to about 420 m by x -5 km (wavelengths 3.4 and 7.9 km), so from the air it
    bends like a river, never a ruler-straight bar (shot plan Revision 8.3, R83-4)"""
    x = np.asarray(x, float)
    a = 420.0*np.clip((-1500.0-x)/3500.0, 0.0, 1.0)**1.5
    m = a*(0.75*np.sin((x+1500.0)/540.0)+0.35*np.sin((x+1500.0)/1260.0+0.8))
    out = -60.0+25.0*np.sin((x+1600.0)/700.0)+m
    return float(out) if out.ndim == 0 else out


def rivers():
    """continuous rivers, each from its source to its mouth on the coast (points ordered source -> mouth)"""
    out = []
    xs = np.arange(1850.0, -16000.0, -120.0)
    p1 = np.array([(x, river_y3(x)) for x in xs])                    # the city's river, mouth -> the hills (v3: bending west of the city)
    w1 = np.array([max(Wd.river_w(x), 40.0) for x in xs])
    up = _walk(p1[-1, 0], p1[-1, 1], 180.0, 70000.0, 0.7)[1:]       # on west from the hills to its source
    p = np.concatenate([up[::-1], p1[::-1]])
    w = np.concatenate([np.linspace(25.0, 40.0, len(up)), w1[::-1]])
    out.append((p, w))
    for k, (my, ln, hd) in enumerate(((-34000.0, 90000.0, 190.0), (-15500.0, 60000.0, 200.0),
                                      (9500.0, 70000.0, 205.0), (22000.0, 80000.0, 170.0))):
        q = _walk(Wd.shore_x(my)-20.0, my, hd, ln, 1.3+1.7*k)[::-1]
        out.append((q, np.linspace(30.0, 150.0, len(q))))
    keep = []
    for p, w in out:            # keep each from its source to its first meeting with the sea (the mouth)
        land = np.array([on_land(x, y, -30.0) for (x, y) in p])
        if not land.all():
            first_sea = int(np.argmin(land))
            p, w = p[:first_sea+1], w[:first_sea+1]
        keep.append((p, w))
    return keep


RIVERS = rivers()


def river_ribbons(name, cam, mat, minpx=2.2, z_fn=None, keep_fn=None):
    """the rivers as ribbons at least minpx wide on screen (their real width near, widened with distance); keep_fn(x, y)
    -> bool drops the stretches that thick cloud hides (v3)"""
    V, F = [], []
    for p, w in RIVERS:
        n = len(p)
        if n < 2:
            continue
        t = np.gradient(p, axis=0)
        t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
        nrm = np.stack([-t[:, 1], t[:, 0]], 1)
        d = np.hypot(p[:, 0]-cam.pos[0], p[:, 1]-cam.pos[1])
        dd = np.sqrt(d*d+cam.pos[2]**2)
        ww = np.maximum(w, minpx*dd/cam.fpx)
        z = z_fn(p[:, 0], p[:, 1]) if z_fn is not None else np.zeros(n)
        k0 = len(V)
        for i in range(n):
            V.append((p[i, 0]+nrm[i, 0]*ww[i]/2, p[i, 1]+nrm[i, 1]*ww[i]/2, z[i]+3.0))
            V.append((p[i, 0]-nrm[i, 0]*ww[i]/2, p[i, 1]-nrm[i, 1]*ww[i]/2, z[i]+3.0))
        kp = keep_fn(p[:, 0], p[:, 1]) if keep_fn is not None else np.ones(n, bool)
        for i in range(n-1):
            if not (kp[i] and kp[i+1]):
                continue
            a = k0+2*i
            F.append((a, a+2, a+3, a+1))
    return L.mesh_obj(name, np.array(V), np.array(F, np.int32), mat=mat)


def river_distance(X, Y, step=400.0):
    """distance to the nearest river (metres), on a coarse raster then interpolated (for carving valleys)"""
    from scipy.ndimage import distance_transform_edt, map_coordinates
    x0, x1 = X.min()-2000, X.max()+2000
    y0, y1 = Y.min()-2000, Y.max()+2000
    nx = int((x1-x0)/step)+1; ny = int((y1-y0)/step)+1
    if nx*ny > 9e6:
        step *= math.sqrt(nx*ny/9e6); nx = int((x1-x0)/step)+1; ny = int((y1-y0)/step)+1
    grid = np.ones((ny, nx), bool)
    for p, w in RIVERS:
        # densify to the raster step
        for i in range(len(p)-1):
            a, b = p[i], p[i+1]
            m = max(2, int(np.hypot(*(b-a))/(0.5*step)))
            for u in np.linspace(0, 1, m):
                q = a+(b-a)*u
                ix = int((q[0]-x0)/step); iy = int((q[1]-y0)/step)
                if 0 <= ix < nx and 0 <= iy < ny:
                    grid[iy, ix] = False
    dist = distance_transform_edt(grid)*step
    return map_coordinates(dist, [(Y-y0)/step, (X-x0)/step], order=1, mode='nearest')


# ------------------------------------------------------------------ relief
def relief(X, Y, cam=None, curvature=True):
    """the land's height: the western hills (sfstage.hills), a regional relief inland (fbm, 0-320 m, rising away from
    the coast), river valleys carved into both; the sea at -2 m; the earth's curvature from the camera"""
    import sfstage as S
    z = S.hills(X, Y)
    sd = coast_sd(X, Y)
    inland = np.clip(sd/18000.0, 0.0, 1.0)
    reg = 320.0*L.fbm(X, Y, 14000.0, 4, 0.5, 9.0)**2.2*inland
    rd = river_distance(X, Y)
    valley = 1.0-0.75*np.exp(-(rd/2200.0)**2)
    z = np.maximum(z, reg)*valley
    z = np.where(sd < 0, -2.0, z*np.clip(sd/400.0, 0, 1))
    if curvature and cam is not None:
        d = np.hypot(X-cam.pos[0], Y-cam.pos[1])
        z = z-d*d/(2*R_E)
    return z


def mat_night_land(name='night_land', land='#37322E', land_hi='#4D4640', sea=PAL['night_sea'], haze='#2E3242',
                   haze_D=60000.0, haze_max=0.9, far_haze=None, feather_px=2.5, fpx=1000.0, relief_k=0.55, honey=None,
                   honey_col='#6A4A2A'):
    """the night land, pre-lit: a cool sky light from the west and above shades the relief (6-10 % luminance), the field
    tone varies slowly (attr 'tone'), the sea is darker and cooler, the coast feathered over feather_px on screen.
    honey: (strength) a faint honey wash pooling around the towns (attr 'hglow'), for SF2's glow-lit land."""
    m, b = L.new_material(name)
    geo = b.geo()
    N = geo.outputs['Normal']
    nx, ny, nz = b.sep(N)
    tone = b.attr('tone').outputs['Fac']
    sd = b.attr('sd').outputs['Fac']
    d = b.camdist()
    w = b.mul(d, feather_px/fpx)
    landk = b.smooth(b.mul(w, -0.5), b.mul(w, 0.5), sd)
    sh = b.attr('shade').outputs['Fac']          # hill shading baked from the relief (3 x vertical), 0-1, 0.5 flat
    lt = b.add(1.0, b.mul(relief_k, b.sub(sh, 0.5)))
    c = b.cscale(b.mix(tone, land, land_hi), lt)
    c = b.mix(landk, sea, c)
    if honey:
        hg = b.attr('hglow').outputs['Fac']
        c = b.mix(b.mul(b.mul(hg, honey), landk), c, honey_col)
    c = L.hazed(b, c, haze=haze, D=haze_D, mx=haze_max)
    if far_haze:
        c = L.hazed(b, c, haze=far_haze[0], D=far_haze[2], mx=0.95, start=far_haze[1])
    b.out_emission(c)
    return m


def land_mesh(name, cam, mat, r0=300.0, r1=230000.0, half_fov=75.0, na=640, growth=1.006, hglow=None):
    X, Y = L.polar_xy(cam.pos[0], cam.pos[1], r0, r1, math.pi-math.radians(half_fov), math.pi+math.radians(half_fov), na, growth)
    Z = relief(X, Y, cam)
    sd = coast_sd(X, Y)
    tone = np.clip(0.5+0.5*L.lowfreq(X, Y, 6.0, 1.3)*0.8+0.3*(L.fbm(X, Y, 3000.0, 3, 0.5, 4.0)-0.5), 0, 1)
    Zr = Z+np.hypot(X-cam.pos[0], Y-cam.pos[1])**2/(2*R_E)          # relief without the curvature
    nrm = L.vertex_normals(X, Y, 3.0*Zr)
    lv = np.array([-0.55, 0.25, 0.80]); lv /= np.linalg.norm(lv)       # a low cool light from the west-north-west
    shade = np.clip(0.5+1.6*(nrm @ lv-lv[2]), 0.0, 1.0)
    attrs = {'tone': ('POINT', tone.ravel()), 'sd': ('POINT', sd.ravel()), 'shade': ('POINT', shade.ravel())}
    if hglow is not None:
        attrs['hglow'] = ('POINT', hglow(X, Y).ravel())
    F = L.grid_faces(X.shape[0], na)
    return L.mesh_obj(name, np.stack([X, Y, Z], -1).reshape(-1, 3), F[:, ::-1].copy(), attrs=attrs, mat=mat, smooth=True), (X, Y, Z)


# ------------------------------------------------------------------ settlements
def _pt(x, y):
    import shapely
    return shapely.Point(x, y)


def settlements(r_max=120000.0):
    """inhabited places: the world's list (scenes.TOWNS, unchanged) and villages on a jittered 3 km grid over the
    land within r_max, likelier near rivers and the coast, rarer on high ground, none on the hill crest's gaps' rims
    beyond the one lit village (world.VILLAGE). Each: (x, y, radius km, kind, angle)."""
    out = []
    for i, (x, y, rk, kind) in enumerate(Sc.TOWNS):
        if i == 0:
            continue                     # the city is drawn from its own blocks (city_lights)
        out.append((x, y, rk, kind, math.pi*hsh(i, 3, 501)))
    cand = []
    for (g, rin, rout, sd_) in ((2000.0, 0.0, 16000.0, 0), (3000.0, 16000.0, r_max, 1000)):
        xs = np.arange(-rout, 4000.0, g); ys = np.arange(-rout, rout, g)
        for i, x in enumerate(xs):
            for j, y in enumerate(ys):
                px = x+g*(0.15+0.7*hsh(i+sd_, j, 511)); py = y+g*(0.15+0.7*hsh(i+sd_, j, 512))
                r = np.hypot(px, py)
                if r < max(rin, 3200.0) or r >= rout or not on_land(px, py, 600.0):
                    continue
                cand.append((px, py, i+sd_, j))
    if cand:
        P = np.array([(c[0], c[1]) for c in cand])
        rd = river_distance(P[:, 0], P[:, 1])
        sd = coast_sd(P[:, 0], P[:, 1])
        hz = relief(P[:, 0], P[:, 1], curvature=False)
        for k, (px, py, i, j) in enumerate(cand):
            p = 0.18+0.45*math.exp(-(rd[k]/2500.0)**2)+0.25*math.exp(-(sd[k]/5000.0)**2)
            p *= 1.0-0.85*min(1.0, hz[k]/160.0)*(1.0-math.exp(-(rd[k]/1500.0)**2))   # valleys stay lived in
            if Wd.GAPS_TOP_U.buffer(500.0).contains(_pt(px, py)) and np.hypot(px-Wd.VILLAGE[0], py-Wd.VILLAGE[1]) > 600:
                p = 0.0                  # the gaps over the uninhabited hill crest: only the one lit village
            if hsh(i, j, 513) < p:
                rk = 0.5+0.7*hsh(i, j, 514)**2
                out.append((px, py, rk, 'village', math.pi*hsh(i, j, 515)))
    out.append((Wd.VILLAGE[0], Wd.VILLAGE[1], 0.35, 'village', 0.4))
    return out


def town_points(x, y, rk, kind, ang, seed, arms_out=False):
    """one settlement's lights: nodes of its own street grid (spacing 90-160 m, turned by ang) kept with a probability
    falling from its core (exp(-(r/0.42R)^1.6)), plus arms along 3-5 roads out of it; jittered a third of a block.
    Returns (P (n,2), w (n,)) where w is 1 at the core, about 0.55 at the edge"""
    R = rk*1000.0*(1.25 if kind == 'city' else 1.0)
    s = 90.0+70.0*hsh(seed, 1, 521)
    ca, sa = math.cos(ang), math.sin(ang)
    n = int(R*1.6/s)+1
    ii = np.arange(-n, n+1)
    U, Vv = np.meshgrid(ii*s, ii*s)
    U = U.ravel(); Vv = Vv.ravel()
    r = np.hypot(U, Vv)
    h1 = L.hsh_np(U+seed*3.1, Vv, 523.0)
    keep = h1 < np.exp(-(r/(0.42*R))**1.6)*(0.85 if kind != 'village' else 0.95)
    arms = 3+int(2*hsh(seed, 2, 524))
    for a in range(arms):
        aa = 2*math.pi*(a+0.3*hsh(seed, a, 525))/arms
        ux, uy = math.cos(aa), math.sin(aa)
        along = U*ux+Vv*uy
        perp = np.abs(-U*uy+Vv*ux)
        keep |= (perp < 0.75*s) & (along > 0) & (L.hsh_np(U+seed*7.7, Vv+a, 526.0) < np.exp(-along/(1.3*R))*0.8)
    core_keep = h1 < np.exp(-(r/(0.42*R))**1.6)*(0.85 if kind != 'village' else 0.95)
    arm = (keep & ~core_keep)[keep]
    U, Vv, r = U[keep], Vv[keep], r[keep]
    jx = (L.hsh_np(U+seed, Vv, 527.0)-0.5)*0.66*s; jy = (L.hsh_np(U, Vv+seed, 528.0)-0.5)*0.66*s
    Px = x+(U+jx)*ca-(Vv+jy)*sa; Py = y+(U+jx)*sa+(Vv+jy)*ca
    w = 0.55+0.45*np.exp(-(r/(0.35*R))**2)
    if arms_out:
        return np.stack([Px, Py], 1), w, arm
    return np.stack([Px, Py], 1), w


def honey_points(x, y, rk, kind, ang, seed, frac=0.5):
    """honey growing inside a settlement: its own positions on the half-block lattice (between the white points),
    densest at the core (probability exp(-(r/0.32R)^1.4)); never a twin beside a white point"""
    R = rk*1000.0*(1.25 if kind == 'city' else 1.0)
    s = 90.0+70.0*hsh(seed, 1, 521)
    ca, sa = math.cos(ang), math.sin(ang)
    n = int(R*1.2/s)+1
    ii = np.arange(-n, n)+0.5
    U, Vv = np.meshgrid(ii*s, ii*s)
    U = U.ravel(); Vv = Vv.ravel()
    r = np.hypot(U, Vv)
    keep = L.hsh_np(U+seed*5.3, Vv, 531.0) < frac*np.exp(-(r/(0.32*R))**1.4)
    U, Vv, r = U[keep], Vv[keep], r[keep]
    jx = (L.hsh_np(U+seed, Vv, 532.0)-0.5)*0.5*s; jy = (L.hsh_np(U, Vv+seed, 533.0)-0.5)*0.5*s
    Px = x+(U+jx)*ca-(Vv+jy)*sa; Py = y+(U+jx)*sa+(Vv+jy)*ca
    w = 0.6+0.4*np.exp(-(r/(0.3*R))**2)
    return np.stack([Px, Py], 1), w


OLD_C = (-780.0, -40.0)          # the old town's centre (the city's core)
CITY_RECT = (-1240.0, 1700.0, -1520.0, 1520.0)


def city_density(X, Y):
    """how lit the city is at a point (0-1): densest at the old town's core, a second soft peak over the mid city,
    falling toward the city's edge through a ragged (fbm-broken) margin, so its outline is never a rectangle; the
    meadows' park edge ragged the same way"""
    X = np.asarray(X, float); Y = np.asarray(Y, float)
    r_old = np.hypot(X-OLD_C[0], (Y-OLD_C[1])*1.1)
    r_mid = np.hypot(X-250.0, Y)
    D = 0.95*np.exp(-(r_old/1250.0)**1.6)+0.30*np.exp(-(r_mid/1900.0)**2)
    x0, x1, y0, y1 = CITY_RECT
    din = np.minimum(np.minimum(X-x0, x1-X), np.minimum(Y-y0, y1-Y))
    rag = 1100.0*(L.fbm(X, Y, 1100.0, 3, 0.55, 21.0)-0.5)
    edge = np.clip((din+rag+150.0)/700.0, 0.0, 1.0)
    mx0, mx1 = Wd.BREAK_X; my0, my1 = Wd.BREAK_Y
    dm = np.maximum(np.maximum(mx0-X, X-mx1), np.maximum(my0-Y, Y-my1))       # >0 outside the meadows
    park = np.clip((dm+820.0*(L.fbm(X, Y, 520.0, 3, 0.5, 23.0)-0.5)+60.0)/200.0, 0.0, 1.0)
    east = 0.45+0.55*np.exp(-(np.maximum(X+300.0, 0.0)/1100.0)**2)      # the old town leads; the mid city a step dimmer
    return np.clip(D, 0, 1)*(0.25+0.75*edge)*park*east, edge*park


def city_lights(step=1.0):
    """the city's own lights: street lamps along its real street grid (every 80 m block, every 31 m lane in the old
    town), main avenues (every fourth street) brighter, and a few building lights, all kept by city_density (densest
    and brightest in the old town's core, a ragged edge, a dark park), so it reads as a city at night from the air:
    lines of light on a street grid, never an even scatter or a rectangle. Suburbs thin out beyond. Returns (P, w, k)
    with k 1 for street lamps, 0 for buildings."""
    import sfstage as S
    P, Wt, K = [], [], []

    def lamp_line(pts, main):
        pts = np.asarray(pts)
        D, e = city_density(pts[:, 0], pts[:, 1])
        h = L.hsh_np(pts[:, 0]*0.37, pts[:, 1]*0.53, 571.0)
        keep = h < np.clip(1.25*D, 0, 0.98)*(e > 0.02)
        for (x, y), d_, k_ in zip(pts[keep], D[keep], keep[keep]):
            if abs(y-Wd.river_y(x)) < Wd.river_w(x)/2+6 or x > Wd.shore_x(y)-15:
                continue
            P.append((x, y)); Wt.append(min(1.0, (0.55 if main else 0.42)+0.5*d_)); K.append(1)

    x0, x1, y0, y1 = CITY_RECT
    for k, x in enumerate(np.arange(x0-1200.0, x1+80.0, 80.0)):        # the street grid runs on past the blocks into
        ys = np.arange(y0-1200.0, y1+1200.0, 32.0*step)                 # the suburbs, thinned by city_density
        lamp_line(np.column_stack([np.full(len(ys), x), ys]), k % 4 == 0)
    for k, y in enumerate(np.arange(y0-1200.0, y1+1200.0, 80.0)):
        xs = np.arange(x0-1200.0, x1+200.0, 32.0*step)
        lamp_line(np.column_stack([xs, np.full(len(xs), y)]), k % 4 == 0)
    for x in np.arange(x0+40.0, -300.0, 80.0):            # the old town's lanes between its 2 x 2 buildings
        ys = np.arange(y0, y1, 26.0*step)
        lamp_line(np.column_stack([np.full(len(ys), x), ys]), False)
    for y in np.arange(y0+40.0, y1, 80.0):
        xs = np.arange(x0, -300.0, 26.0*step)
        lamp_line(np.column_stack([xs, np.full(len(xs), y)]), False)
    for b in Wd.CITY+S.suburbs():
        if b.i < 0:
            continue
        cx, cy = (b.x0+b.x1)/2, (b.y0+b.y1)/2
        D, e = city_density(np.array([cx]), np.array([cy]))
        k = (b.i*7919+b.j*104729) % 9973
        n = (b.x1-b.x0)*(b.y1-b.y0)/1800.0*float(D[0]+0.15*(b.kind in ('town', 'village')))*step
        cnt = int(n)+(1 if hsh(k, 1, 541) < n-int(n) else 0)
        for c in range(cnt):
            P.append((b.x0+(b.x1-b.x0)*hsh(k, c, 542), b.y0+(b.y1-b.y0)*hsh(k, c, 543)))
            Wt.append(0.6+0.35*float(D[0])); K.append(0)
    mx0, mx1 = Wd.BREAK_X; my0, my1 = Wd.BREAK_Y
    for k in range(3):                                    # three curving lit paths across the park
        ya = my0+(my1-my0)*(0.2+0.3*k+0.1*hsh(k, 1, 545)); yb = my0+(my1-my0)*(0.15+0.35*k*hsh(k, 2, 546))
        for u in np.linspace(0, 1, 40):
            x = mx0-60+(mx1-mx0+120)*u
            y = ya+(yb-ya)*u+60.0*math.sin(math.pi*u*2+k)
            if abs(y-Wd.river_y(x)) > Wd.river_w(x)/2+6:
                P.append((x, y)); Wt.append(0.4); K.append(1)
    return np.array(P), np.array(Wt), np.array(K)


def city_honey(frac=0.55):
    """honey in the city: at its own positions in the blocks (never the river, the park or the sea), by city_density,
    so it is densest in the old town's core"""
    P, Wt = [], []
    for b in Wd.CITY:
        if b.i < 0:
            continue
        cx, cy = (b.x0+b.x1)/2, (b.y0+b.y1)/2
        D, e = city_density(np.array([cx]), np.array([cy]))
        k = (b.i*7919+b.j*104729) % 9973
        n = (b.x1-b.x0)*(b.y1-b.y0)/900.0*frac*float(D[0])**1.3
        cnt = int(n)+(1 if hsh(k, 3, 547) < n-int(n) else 0)
        for c in range(cnt):
            P.append((b.x0+(b.x1-b.x0)*(0.15+0.7*hsh(k, c, 548)), b.y0+(b.y1-b.y0)*(0.15+0.7*hsh(k, c, 549))))
            Wt.append(0.7+0.3*float(D[0]))
    return np.array(P), np.array(Wt)


def roads(sel, max_len=30000.0):
    """routes between neighbouring settlements (each to its two nearest), curved; returns a list of polylines"""
    out = []
    xy = np.array([(s[0], s[1]) for s in sel])
    for i, s in enumerate(sel):
        d = np.hypot(xy[:, 0]-s[0], xy[:, 1]-s[1])
        d[i] = 1e18
        for j in np.argsort(d)[:2]:
            Ln = d[j]
            if j < i and i in np.argsort(np.hypot(xy[:, 0]-xy[j, 0], xy[:, 1]-xy[j, 1]))[:3]:
                continue
            if Ln > max_len:
                continue
            x2, y2 = xy[j]
            nx, ny = -(y2-s[1])/Ln, (x2-s[0])/Ln
            bend = (hsh(i, int(j), 551)-0.5)*0.3*Ln
            route = []
            for u in np.linspace(0, 1, max(6, int(Ln/400))):
                w = math.sin(math.pi*u)*bend+0.03*Ln*math.sin(7*u+i)*math.sin(math.pi*u)
                route.append((s[0]+(x2-s[0])*u+nx*w, s[1]+(y2-s[1])*u+ny*w))
            out.append(np.array(route))
    return out


# ------------------------------------------------------------------ light sprites in pixels
def sprite_px(cam, P3, core_px, halo_k=2.6):
    """the half size in metres of a sprite whose quad spans halo_k x its core diameter in pixels"""
    d = np.linalg.norm(P3-cam.pos[None, :], axis=1)
    return core_px*halo_k*0.5*d/cam.fpx


def in_view(cam, P3, margin=40.0):
    c = cam.to_cam(P3)
    z = c[:, 2]
    ok = z > 10.0
    sx = np.where(ok, c[:, 0]/np.maximum(z, 1e-3)*cam.fpx, 1e9)
    sy = np.where(ok, c[:, 1]/np.maximum(z, 1e-3)*cam.fpx, 1e9)
    return ok & (np.abs(sx) < L.W/2+margin) & (np.abs(sy) < L.H/2+margin)


def thin_by_pixels(cam, P3, w, min_px=2.5):
    """drop points closer than min_px on screen to a stronger kept point (a far town becomes a cluster of separate
    small points, never a smear), deterministic: by weight then index"""
    c = cam.to_cam(P3)
    sx = c[:, 0]/c[:, 2]*cam.fpx; sy = c[:, 1]/c[:, 2]*cam.fpx
    cell = min_px
    order = np.lexsort((np.arange(len(w)), -w))
    taken = {}
    keep = np.zeros(len(w), bool)
    for i in order:
        k = (int(sx[i]//cell), int(sy[i]//cell))
        if k in taken:
            continue
        taken[k] = True
        keep[i] = True
    return keep



# ------------------------------------------------------------------ v3: the city at night as an organic city (SF3; review-style-v2 SF3 1-2)
def city_density3(X, Y):
    """v3: how lit the city is (0-1) with no rectangle in it: a core round the old town (stretched along the river), the
    outer city at 40-60 % of the core's density, its edge an irregular, domain-warped outline that runs out along the
    main roads into suburbs; the meadows' park dark; nothing east of the shore. Returns (D, core) where core (0-1) says
    how much of the regular street grid shows (only in the old town's core)."""
    X = np.asarray(X, float); Y = np.asarray(Y, float)
    wx = 600.0*(L.fbm(X, Y, 1600.0, 2, 0.5, 31.0)-0.5); wy = 600.0*(L.fbm(X, Y, 1600.0, 2, 0.5, 32.0)-0.5)
    r_old = np.hypot((X+wx-OLD_C[0])/1.25, Y+wy-OLD_C[1])
    core = np.exp(-(r_old/700.0)**1.8)
    body = 0.45+0.55*np.exp(-(r_old/1150.0)**1.6)
    rr = np.hypot((X+wx-150.0)/1.15, (Y+wy)/1.0)
    edge = np.clip((2350.0-rr)/700.0, 0.0, 1.0)
    edge = edge*edge*(3-2*edge)
    arms = np.zeros_like(X)
    for k, ang in enumerate((0.35, 1.25, 1.95, 2.7, 3.45, 4.4, 5.2)):
        ux, uy = math.cos(ang), math.sin(ang)
        ax, ay = X-OLD_C[0], Y-OLD_C[1]
        along = ax*ux+ay*uy; perp = np.abs(-ax*uy+ay*ux)
        arms = np.maximum(arms, 0.55*np.exp(-(perp/(140.0+60.0*(k % 3)))**2)*np.exp(-np.maximum(along-1500.0, 0.0)/2600.0)*(along > 0))
    D = np.maximum(body*edge*(0.75+0.25*L.fbm(X, Y, 500.0, 2, 0.5, 33.0)), arms*(1.0-edge)*0.9)
    mx0, mx1 = Wd.BREAK_X; my0, my1 = Wd.BREAK_Y
    dm = np.maximum(np.maximum(mx0-X, X-mx1), np.maximum(my0-Y, Y-my1))
    park = np.clip((dm+820.0*(L.fbm(X, Y, 520.0, 3, 0.5, 23.0)-0.5)+60.0)/200.0, 0.0, 1.0)
    sea = np.clip((shore_xv(Y)-25.0-X)/40.0, 0.0, 1.0)
    return np.clip(D, 0, 1)*park*sea, core


def city_lights3():
    """v3: the city's lights. Street lamps on the street grid only where the old town's core shows it; elsewhere the lamp
    lines are jittered and broken (blocks of light, never grid rows), thinned by city_density3; brighter lines along the
    main roads (radial, out into the suburbs) and the quays on both banks; 5 bridges as short bright lines across the
    river; the park's lit paths. Returns (P, w, kind) with kind 0 building, 1 lamp, 2 main road / quay, 3 bridge."""
    import sfstage as S
    P, Wt, K = [], [], []
    rng_k = 0

    def add(pts, w0, kind, thin=True):
        pts = np.asarray(pts, float)
        if len(pts) == 0:
            return
        D, core = city_density3(pts[:, 0], pts[:, 1])
        j = (1.0-core)*26.0
        jx = (L.hsh_np(pts[:, 0]*0.71, pts[:, 1]*0.37, 581.0)-0.5)*2*j
        jy = (L.hsh_np(pts[:, 0]*0.29, pts[:, 1]*0.83, 582.0)-0.5)*2*j
        brk = L.fbm(pts[:, 0], pts[:, 1], 140.0, 2, 0.5, 583.0)                    # lines broken into runs
        h = L.hsh_np(pts[:, 0]*0.37, pts[:, 1]*0.53, 571.0)
        keep = (h < np.clip(1.55*D, 0, 0.97)) if thin else (D > 0.05)
        keep &= (brk > 0.22*(1.0-core)+0.12) | (not thin)
        for (x, y), d_, c_, ok in zip(pts+np.stack([jx, jy], 1), D, core, keep):
            if not ok:
                continue
            if abs(y-river_y3(x)) < Wd.river_w(x)/2+6 or x > Wd.shore_x(y)-15:
                continue
            P.append((x, y)); Wt.append(min(1.0, w0+0.45*d_)); K.append(kind)

    x0, x1, y0, y1 = CITY_RECT
    for k, x in enumerate(np.arange(-3400.0, x1+80.0, 80.0)):
        ys = np.arange(-3600.0, 3600.0, 32.0)
        add(np.column_stack([np.full(len(ys), x), ys]), 0.40, 1)
    for k, y in enumerate(np.arange(-3600.0, 3600.0, 80.0)):
        xs = np.arange(-3400.0, x1+200.0, 32.0)
        add(np.column_stack([xs, np.full(len(xs), y)]), 0.40, 1)
    for x in np.arange(x0+40.0, -300.0, 80.0):            # the old town's lanes between its 2 x 2 buildings
        ys = np.arange(y0, y1, 26.0)
        add(np.column_stack([np.full(len(ys), x), ys]), 0.38, 1)
    # main roads: radial from the old town, curving a little, brighter and continuous into the suburbs
    for k, ang in enumerate((0.35, 1.25, 1.95, 2.7, 3.45, 4.4, 5.2)):
        pts = []
        for s_ in np.arange(150.0, 3800.0, 34.0):
            a2 = ang+0.10*math.sin(s_/900.0+k)
            pts.append((OLD_C[0]+s_*math.cos(a2), OLD_C[1]+s_*math.sin(a2)))
        pts = np.array(pts)
        D, _ = city_density3(pts[:, 0], pts[:, 1])
        brk = L.fbm(pts[:, 0], pts[:, 1], 260.0, 2, 0.5, 584.0)
        for (x, y), d_, bk in zip(pts, D, brk):
            if d_ > 0.12 and bk > 0.33 and abs(y-river_y3(x)) > Wd.river_w(x)/2+6 and x < Wd.shore_x(y)-15:
                P.append((x, y)); Wt.append(min(1.0, 0.45+0.4*d_)); K.append(2)
    # the quays: both banks, lit through the city and on into its suburbs
    for xq in np.arange(-3600.0, 1840.0, 28.0):
        yr, w = river_y3(xq), Wd.river_w(xq)
        D, _ = city_density3(np.array([xq]), np.array([yr+w]))
        if float(D[0]) < 0.10:
            continue
        for sg in (-1, 1):
            P.append((xq, yr+sg*(w/2+9.0))); Wt.append(0.5+0.3*float(D[0])); K.append(2)
    # bridges: short bright lines across the river
    for xb in (-1050.0, -560.0, -150.0, 420.0, 1150.0):
        yr, w = river_y3(xb), Wd.river_w(xb)
        for yy in np.arange(yr-w/2-6.0, yr+w/2+6.1, 15.0):
            P.append((xb, yy)); Wt.append(0.62); K.append(3)
    # building lights by the density alone, on a jittered 36 m lattice (never by the blocks' footprint, whose rectangle
    # showed as a straight edge across the lit city)
    gx, gy = np.meshgrid(np.arange(-4200.0, 1850.0, 36.0), np.arange(-4200.0, 4200.0, 36.0))
    gx = gx.ravel(); gy = gy.ravel()
    gx = gx+(L.hsh_np(gx, gy, 591.0)-0.5)*30.0; gy = gy+(L.hsh_np(gy, gx, 592.0)-0.5)*30.0
    D, core = city_density3(gx, gy)
    keep = L.hsh_np(gx*0.13, gy*0.17, 593.0) < 0.85*D
    for x, y, d_ in zip(gx[keep], gy[keep], D[keep]):
        if abs(y-river_y3(x)) < Wd.river_w(x)/2+8 or x > Wd.shore_x(y)-15:
            continue
        P.append((x, y)); Wt.append(0.55+0.35*float(d_)); K.append(0)
    mx0, mx1 = Wd.BREAK_X; my0, my1 = Wd.BREAK_Y
    for k in range(4):                                    # four lit paths across the park (never a ring: a ring read as a track)
        ya = my0+(my1-my0)*(0.12+0.25*k+0.08*hsh(k, 1, 545)); yb = my0+(my1-my0)*(0.85-0.22*k+0.08*hsh(k, 2, 546))
        for u in np.linspace(0, 1, 30):
            x = mx0-40+(mx1-mx0+80)*u
            y = ya+(yb-ya)*u+25.0*math.sin(math.pi*u*3+2*k)
            if abs(y-river_y3(x)) > Wd.river_w(x)/2+6 and hsh(k, int(u*100), 547) < 0.8:
                P.append((x, y)); Wt.append(0.5); K.append(1)
    return np.array(P), np.array(Wt), np.array(K)


def city_honey3(frac=0.55):
    """v3: honey in the city by city_density3 (densest in the old town's core), on its own jittered lattice (offset from
    the building lights'), never the river, the park or the sea"""
    P, Wt = [], []
    gx, gy = np.meshgrid(np.arange(-4200.0, 1850.0, 52.0)+26.0, np.arange(-4200.0, 4200.0, 52.0)+26.0)
    gx = gx.ravel(); gy = gy.ravel()
    gx = gx+(L.hsh_np(gx, gy, 594.0)-0.5)*40.0; gy = gy+(L.hsh_np(gy, gx, 595.0)-0.5)*40.0
    D, core = city_density3(gx, gy)
    keep = L.hsh_np(gx*0.11, gy*0.19, 596.0) < frac*D*(0.55+0.6*core)
    for x, y, d_ in zip(gx[keep], gy[keep], D[keep]):
        if abs(y-river_y3(x)) < Wd.river_w(x)/2+8 or x > Wd.shore_x(y)-15:
            continue
        P.append((x, y)); Wt.append(0.6+0.4*float(d_))
    return np.array(P), np.array(Wt)
