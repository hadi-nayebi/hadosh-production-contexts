"""City sheet panels, round 2 (review-bible-v1 4.5). Every panel is in context (river, streets, ground), never on a
plain. Variation only by design rules: sequences and index hashes (blib.hsh), never unseeded randomness.

  skyline    the old town and mid city from across the river, with the deck above: roof shapes against the sky
             (mansards, gables, chimneys, the spire, the dome), lit crests over a quiet shaded base, warm windows only
             as clusters on the nearest third, the far third as soft planes hazed about 30 %
  herblock   her block in its street: one even stone tone (coursing 30 %), one window type and pitch per floor,
             the top-floor casements, no slits
  landmarks  the dome (smooth copper, 8 ribs, a lantern) on its rotunda (windows, cornice), the clock tower, the
             bridge with its banks and the river under it
  parallel   one wide frame: the power station left (stacks 1.6x thicker, 0.7x as tall; the hall 2x longer, lit tall
             windows), its feeder running beside the street (never across a facade) with soft electron pulses; the
             token cloud above right, one faint thread per roof; the same block lit by both
usage: python3.13 city_sheet2.py PANEL OUT [--res W H]
"""
import sys, os, math, argparse, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
import blib
import bgeo
import bpeople
import cloud2
from blib import BP, hsh

ap = argparse.ArgumentParser()
ap.add_argument('panel')
ap.add_argument('out')
ap.add_argument('--res', type=int, nargs=2, default=(1920, 1080))
ap.add_argument('--spp', type=int, default=16)
a = ap.parse_args([x for x in sys.argv[1:] if x != '--'])
mode = 'paint'
import acts
look = acts.look(dict(haze_D=7000.0, haze_max=0.85))       # 30 % haze at 3 km (city scale); the act's light (ACT env)
sc = blib.new_scene('city2_'+a.panel, 'cycles', a.res[0], a.res[1])
blib.set_engine(sc, mode, spp=a.spp)
acts.sky()
mats = {}
OCHRE2 = '#BCA58A'


def ground(c='#7E7684', size=8000, z=0.0, name='ground', y0=None):
    g = bgeo.Acc(); y0 = -size if y0 is None else y0
    g.quad((-size, y0, z), (size, y0, z), (size, size, z), (-size, size, z))
    return g.build(name, blib.painted(name, 'plain', dict(c=c, bscale=0.05, dab=0.06), mode, look))


def river(y0, y1, x0=-8000, x1=8000):
    w = bgeo.Acc(); w.quad((x0, y0, -0.6), (x1, y0, -0.6), (x1, y1, -0.6), (x0, y1, -0.6))
    return w.build('river', blib.mat_water('water', mode, look))


# the district rules: style sequence and colours by index (a designed rhythm, never a dice roll)
ROW_STYLE = ('brick', 'plaster', 'plaster', 'stone', 'brick', 'plaster', 'plaster', 'brick', 'stone', 'plaster', 'brick', 'plaster')
ROW_COL = (None, BP['plaster_cream'], BP['plaster_rose'], None, '#8E5848', BP['plaster_sage'], OCHRE2, None, None, BP['plaster_cream'], '#94503F', BP['plaster_rose'])
ROW_W = (16.0, 13.0, 19.0, 14.0, 22.0, 12.0, 17.0, 15.0, 20.0, 13.0, 18.0, 16.0)
ROW_FL = (5, 4, 6, 5, 4, 5, 6, 4, 5, 6, 4, 5)
ROOF = dict(brick='mansard', plaster='pitched', stone='flat')


def window_cluster_quads(acc, bid, x0, y0, w, floors, style, r=0.28, frac=0.30):
    """warm lit windows of one front facade as one cluster: a run of 2-4 bays over 1-3 floors, placed by hash"""
    S = bgeo.STYLE[style]
    width = w-2*r
    bays = max(1, int(width // S['pitch']))
    pitch = width/bays
    nb = 2 + int(hsh(bid, 11.0)*3)
    nf = 1 + int(hsh(bid, 12.0)*min(3, floors-1))
    b0 = int(hsh(bid, 13.0)*max(1, bays-nb+1))
    f0 = int(hsh(bid, 14.0)*max(1, floors-nf+1))
    if hsh(bid, 15.0) > 0.45:          # about 45 % of the buildings have a lit cluster
        return 0
    n = 0
    for fl in range(f0, min(floors, f0+nf)):
        for bx in range(b0, min(bays, b0+nb)):
            if (bx+fl+bid) % 5 == 0:   # one dark window inside a cluster: lived-in, not a lit block
                continue
            uc = x0 + r + pitch*(bx+0.5)
            v0 = fl*S['fh'] + S['sill']
            acc.box((uc, y0-0.04, v0+S['win_h']/2), (S['win_w']*0.92, 0.04, S['win_h']*0.94))
            n += 1
    return n


P = a.panel
if P == 'skyline':
    # across the river at 20 m, looking north at the old town's riverfront (about 420 m away) and the mid city
    CAM = (30.0, -235.0, 11.0)
    ground(z=0.0, size=8000, name='ground', y0=-70.0)       # the city's bank (its south edge is the quay at y -70)
    g2 = bgeo.Acc(); g2.quad((-8000, -8000, 0), (8000, -8000, 0), (8000, -250, 0), (-8000, -250, 0))
    g2.build('near_bank', blib.painted('near_bank', 'plain', dict(c='#6E6878', bscale=0.2, dab=0.05), mode, look))
    river(-250.0, -70.0)
    quay = bgeo.Acc(); quay.box((0, -66.0, -0.8), (900, 8.0, 2.2)); quay.box((0, -254.0, -0.8), (900, 8.0, 2.2))
    quay.build('quays', blib.painted('quaystone', 'stone', dict(c1='#A89C94', c2='#A89C94', joint='#8E8288', bw=1.2, rh=0.6), mode, look))
    lit = bgeo.Acc()
    x = -260.0
    i = 0
    nlit = 0
    while x < 300.0:
        st = ROW_STYLE[i % 12]; w = ROW_W[i % 12]; fl = ROW_FL[i % 12]
        bgeo.building(200+i, x, -62.0, w, 14.0, fl, st, mode, mats, faces=(), look=look, wall_col=ROW_COL[i % 12],
                      lit_frac=0.0, r=0.5, roof=ROOF[st], seed_off=i)
        nlit += window_cluster_quads(lit, 200+i, x, -62.0, w, fl, st, r=0.5)
        x += w + 0.4
        i += 1
    lit.build('lit_windows', blib.mat_emit('lit_windows', '#F2C890', strength=0.9))
    # rows behind: the old town (4-6 floors), then the mid city rising (6-10 floors), no openings (soft planes),
    # roofs by style; rows step back by designed depths
    rows = [(-30.0, 0.0, 1.0), (10.0, 0.6, 1.05), (60.0, 0.3, 1.15), (130.0, 0.8, 1.35), (230.0, 0.1, 1.6), (380.0, 0.5, 1.9)]
    k = 0
    for (yr, shift, hk) in rows:
        x = -420.0 + shift*20.0
        j = 0
        while x < 480.0:
            idx = (j*7 + k*5) % 12
            st = ROW_STYLE[idx]; w = ROW_W[(idx+3) % 12]*1.2; fl = int(round(ROW_FL[idx]*hk))
            bgeo.building(400+k*100+j, x, yr, w, 16.0, fl, st, mode, mats, faces=(), look=look, wall_col=ROW_COL[idx],
                          lit_frac=0.0, r=0.8 if yr < 200 else 1.2, roof=ROOF[st], seed_off=j)
            x += w + 3.0 + 6.0*hsh(k, j, 3.0)
            j += 1
        k += 1
    # landmarks: the clock tower in the old town, the dome of the market hall in the mid city
    st_ = blib.painted('lm_stone', 'stone', dict(c1='#CDBEA6', c2='#CDBEA6', bw=1.1, rh=0.5), mode, look)
    cop = blib.painted('copper', 'plain', dict(c='#7A9E8E', bscale=0.4, dab=0.07), mode, look)
    t = bgeo.Acc()
    bgeo.prism(t, bgeo.rrect(-95, 20, -85, 30, 0.8), 0, 44); bgeo.prism(t, bgeo.rrect(-95.8, 19.2, -84.2, 30.8, 0.8), 44, 45.4)
    bgeo.prism(t, bgeo.rrect(-94.2, 20.8, -85.8, 29.2, 0.7), 45.4, 51)
    t.build('tower', st_, smooth=True)
    pr = bgeo.Acc()
    pr.V += [np.array(p, float) for p in ((-95.4, 19.6, 51), (-84.6, 19.6, 51), (-84.6, 30.4, 51), (-95.4, 30.4, 51), (-90, 25, 68))]
    for f in ((0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)):
        pr.face(list(f))
    pr.build('spire', cop)

    def dome(cx, cy, R, z0, coll=None):
        rot = bgeo.Acc()
        bgeo.prism(rot, [(cx+R*math.cos(q), cy+R*math.sin(q)) for q in np.linspace(0, 2*math.pi, 48, endpoint=False)], 0, z0)
        bgeo.prism(rot, [(cx+(R+0.8)*math.cos(q), cy+(R+0.8)*math.sin(q)) for q in np.linspace(0, 2*math.pi, 48, endpoint=False)], z0, z0+1.2)
        rot.build('rotunda', blib.painted('rot', 'plaster', dict(c=BP['plaster_cream']), mode, look), smooth=True)
        dm = bgeo.Acc(); bpeople.ellipsoid(dm, (cx, cy, z0+1.2), R*1.02, R*1.02, R*0.82, seg=48, rings=20)
        dm.build('dome', cop, smooth=True)
        rb = bgeo.Acc()
        for q in range(8):                        # 8 ribs from the drum to the lantern
            ang = q*math.pi/4
            pts = []
            for tt in np.linspace(0.0, 0.92, 14):
                ph = tt*math.pi/2
                pts.append((cx+R*1.03*math.cos(ph)*math.cos(ang), cy+R*1.03*math.cos(ph)*math.sin(ang), z0+1.2+R*0.84*math.sin(ph)))
            for u in range(len(pts)-1):
                bpeople.lathe(rb, pts[u], pts[u+1], [(0, R*0.035, R*0.035), (1, R*0.035, R*0.035)], seg=6, cap=False)
        rb.build('ribs', blib.painted('ribs', 'plain', dict(c='#9CB8A6', bscale=0.5, dab=0.05), mode, look), smooth=True)
        ln = bgeo.Acc()
        bgeo.prism(ln, [(cx+R*0.16*math.cos(q), cy+R*0.16*math.sin(q)) for q in np.linspace(0, 2*math.pi, 12, endpoint=False)], z0+1.2+R*0.78, z0+1.2+R*1.05)
        ln.build('lantern', st_, smooth=True)
        lc = bgeo.Acc(); bpeople.ellipsoid(lc, (cx, cy, z0+1.2+R*1.05), R*0.2, R*0.2, R*0.14, seg=16, rings=8)
        lc.build('lantern_cap', cop, smooth=True)
    dome(110.0, 250.0, 16.0, 30.0)
    # the far third: soft planes (rounded prisms, no openings), hazed by distance
    far = bgeo.Acc()
    for q in range(28):
        xq = -1900.0 + q*140.0 + 40.0*hsh(q, 1.0)
        yq = 1400.0 + 900.0*hsh(q, 2.0)
        wq = 60.0 + 50.0*hsh(q, 3.0); hq = 18.0 + 30.0*hsh(q, 4.0)
        bgeo.prism(far, bgeo.rrect(xq, yq, xq+wq, yq+40.0, 4.0), 0.0, hq)
    far.build('far_city', blib.painted('farc', 'plain', dict(c='#B4A8A4', bscale=0.05, dab=0.04), mode, look), smooth=True)
    for q, xt in enumerate(np.arange(-240.0, 300.0, 18.0)):
        bgeo.tree(mode, mats, xt + 4.0*hsh(q, 5.0), -67.5, h=7.5, crown=2.8, look=look, tid=q)
    deck, dst = cloud2.build_deck(np.array(CAM), -6000.0, 6000.0, -300.0, 14000.0, pools_at=())
    blib.camera(CAM, (30.0, 400.0, 108.0), focal=32.0)
    print('SKYLINE lit windows', nlit, json.dumps(dst, default=float), flush=True)
elif P == 'herblock':
    ground('#8E8690')
    st = bgeo.street(mode, mats, -40.0, 40.0, -18.0, -4.0, look=look, along='x')
    objs = bgeo.building(10, -11.0, 0.0, 22.5, 14.0, 6, 'stone', mode, mats, faces=('s',), look=look, fh=3.95,
                         top_casement=False, skylights=True, wall_col='#D7CDB9', lit_frac=0.0)[0]
    objs += bgeo.building(11, -26.0, 0.0, 14.6, 14.0, 5, 'plaster', mode, mats, faces=('s',), look=look, wall_col=BP['plaster_cream'], lit_frac=0.0)[0]
    objs += bgeo.building(12, 11.9, 0.0, 16.0, 14.0, 5, 'brick', mode, mats, faces=('s',), look=look, lit_frac=0.0)[0]
    for i, x in enumerate((-18.0, 6.0, 24.0)):
        bgeo.tree(mode, mats, x, -5.2, h=7.0, crown=2.4, look=look, tid=i)
    blib.camera((-6.0, -46.0, 9.0), (2.0, 4.0, 13.0), focal=30.0)
elif P == 'landmarks':
    ground('#7E7886', y0=74.0, name='north_bank')
    g2 = bgeo.Acc(); g2.quad((-8000, -8000, 0), (8000, -8000, 0), (8000, 18.0, 0), (-8000, 18.0, 0))
    g2.build('south_bank', blib.painted('south_bank', 'plain', dict(c='#7E7886', bscale=0.05, dab=0.06), mode, look))
    river(18.0, 74.0)
    st_ = blib.painted('lm_stone', 'stone', dict(c1='#CDBEA6', c2='#CDBEA6', bw=1.1, rh=0.5), mode, look)
    cop = blib.painted('copper', 'plain', dict(c='#7A9E8E', bscale=0.6, dab=0.07), mode, look)
    # banks: stone embankments both sides
    bk = bgeo.Acc(); bk.box((0, 16.0, -1.0), (900, 4.0, 2.4)); bk.box((0, 76.0, -1.0), (900, 4.0, 2.4))
    bk.build('banks', blib.painted('bankstone', 'stone', dict(c1='#A89C94', c2='#A89C94', joint='#8E8288'), mode, look))
    # the bridge on the river, landing on both banks
    br = bgeo.Acc()
    br.box((40, 46, 6.6), (74, 8, 1.2))
    for k in range(4):
        cx = 12 + k*18.7
        for q in range(12):
            a0, a1 = math.pi*q/12, math.pi*(q+1)/12
            p0 = np.array([cx+8*math.cos(a0), 42.5, 5.8*math.sin(a0)]); p1 = np.array([cx+8*math.cos(a1), 42.5, 5.8*math.sin(a1)])
            br.box((p0+p1)/2, (np.linalg.norm(p1-p0)+0.2, 7.0, 1.0), R=bpeople.rot_to(np.cross(p1-p0, (0, 1, 0))))
        if k < 3:
            br.box((cx+9.35, 46, 2.6), (2.8, 8, 6.4))
    br.box((40, 42.2, 7.6), (74, 0.4, 1.0)); br.box((40, 49.8, 7.6), (74, 0.4, 1.0))
    br.box((40, 16.5, 3.0), (16, 6, 7.2)); br.box((40, 75.5, 3.0), (16, 6, 7.2))
    br.build('bridge', st_)
    # the dome on its rotunda (windows, cornice)
    cx, cy, R, z0 = -36.0, -26.0, 12.0, 14.0
    rot = bgeo.Acc()
    bgeo.prism(rot, [(cx+R*math.cos(q), cy+R*math.sin(q)) for q in np.linspace(0, 2*math.pi, 48, endpoint=False)], 0, z0)
    bgeo.prism(rot, [(cx+(R+0.6)*math.cos(q), cy+(R+0.6)*math.sin(q)) for q in np.linspace(0, 2*math.pi, 48, endpoint=False)], z0, z0+1.0)
    rot.build('rotunda', blib.painted('rot', 'plaster', dict(c=BP['plaster_cream']), mode, look), smooth=True)
    win = bgeo.Acc()
    for q in range(16):
        ang = q*2*math.pi/16 - math.pi/2
        for zz in (3.2, 8.4):
            c = np.array([cx+(R+0.02)*math.cos(ang), cy+(R+0.02)*math.sin(ang), zz])
            win.box(c, (1.3, 0.06, 2.4), R=bpeople.rot_to((math.cos(ang), math.sin(ang), 0)) @ np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0]]))
    win.build('rot_windows', blib.painted('rotwin', 'plain', dict(c='#5A5468', bscale=4.0), mode, look))
    dm = bgeo.Acc(); bpeople.ellipsoid(dm, (cx, cy, z0+1.0), R*1.01, R*1.01, R*0.80, seg=48, rings=20)
    dm.build('dome', cop, smooth=True)
    rb = bgeo.Acc()
    for q in range(8):
        ang = q*math.pi/4
        pts = [(cx+R*1.02*math.cos(t*math.pi/2)*math.cos(ang), cy+R*1.02*math.cos(t*math.pi/2)*math.sin(ang), z0+1.0+R*0.82*math.sin(t*math.pi/2)) for t in np.linspace(0, 0.92, 14)]
        for u in range(len(pts)-1):
            bpeople.lathe(rb, pts[u], pts[u+1], [(0, 0.35, 0.35), (1, 0.35, 0.35)], seg=6, cap=False)
    rb.build('ribs', blib.painted('ribs', 'plain', dict(c='#9CB8A6', bscale=0.5, dab=0.05), mode, look), smooth=True)
    ln = bgeo.Acc()
    bgeo.prism(ln, [(cx+1.9*math.cos(q), cy+1.9*math.sin(q)) for q in np.linspace(0, 2*math.pi, 12, endpoint=False)], z0+1.0+R*0.78, z0+1.0+R*1.06)
    ln.build('lantern', st_, smooth=True)
    lc = bgeo.Acc(); bpeople.ellipsoid(lc, (cx, cy, z0+1.0+R*1.06), 2.3, 2.3, 1.6, seg=16, rings=8)
    lc.build('lantern_cap', cop, smooth=True)
    # the clock tower
    t = bgeo.Acc()
    bgeo.prism(t, bgeo.rrect(10, -40, 20, -30, 0.7), 0, 40); bgeo.prism(t, bgeo.rrect(9.2, -40.8, 20.8, -29.2, 0.7), 40, 41.4)
    bgeo.prism(t, bgeo.rrect(10.8, -39.2, 19.2, -30.8, 0.6), 41.4, 47)
    t.build('tower', st_, smooth=True)
    pr = bgeo.Acc()
    pr.V += [np.array(p, float) for p in ((9.6, -40.4, 47), (20.4, -40.4, 47), (20.4, -29.6, 47), (9.6, -29.6, 47), (15, -35, 63))]
    for f in ((0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)):
        pr.face(list(f))
    pr.build('spire', cop)
    ck = bgeo.Acc(); bpeople.lathe(ck, (15, -40.05, 36.0), (15, -40.25, 36.0), [(0, 2.2, 2.2), (1, 2.2, 2.2)], seg=32)
    ck.build('clockface', blib.painted('clockf', 'plain', dict(c='#EFE6D2', bscale=4.0, dab=0.02), mode, look))
    for i, x in enumerate((-60.0, -14.0, 30.0)):
        bgeo.tree(mode, mats, x, 10.0, h=7.0, crown=2.4, look=look, tid=i)
    blib.camera((-20.0, -150.0, 16.0), (0.0, 20.0, 16.0), focal=28.0)
elif P == 'parallel':
    ground('#7A7484', 6000)
    # the street running away from the camera between the block and the plant's feeder
    bgeo.street(mode, mats, -6.0, 6.0, -60.0, 300.0, look=look, along='y')
    # the block lit by both: a row of four buildings east of the street
    objs = []
    for i in range(4):
        st = ('stone', 'plaster', 'brick', 'plaster')[i]
        objs += bgeo.building(60+i, 6.5, 20.0+i*22.0, 14.0, 20.0, 5, st, mode, mats, faces=('w',), look=look,
                              wall_col=(None, BP['plaster_rose'], None, BP['plaster_cream'])[i], lit_frac=0.0)[0]
    # the power station, west, far left of frame: hall 180 m, four stacks 1.6x thicker, 0.7x as tall
    bgeo.building(30, -380.0, 160.0, 180.0, 40.0, 1, 'brick', mode, mats, faces=('e', 's'), look=look, fh=22.0, hall=True,
                  wall_col='#8E5A48', lit_frac=0.0)
    hw = bgeo.Acc()
    for q in range(8):
        hw.box((-372.0+q*22.0, 159.75, 11.0), (3.2, 0.2, 13.0))
    hw.build('hall_windows', blib.mat_emit('hallwin', '#CFE0F2', strength=0.9))
    stk = blib.painted('stack', 'plain', dict(c='#B8AA9C', bscale=0.3, dab=0.06), mode, look)
    band = blib.painted('stackband', 'plain', dict(c='#8E6A5E', bscale=0.5), mode, look)
    for i in range(4):
        sx = -360 + i*40
        s_ = bgeo.Acc(); bpeople.lathe(s_, (sx, 215, 0), (sx, 215, 154), [(0, 9.6, 9.6), (1, 6.7, 6.7)], seg=28)
        s_.build(f'stack{i}', stk, smooth=True)
        b2 = bgeo.Acc()
        for z in (105, 140):
            r_ = 9.6-2.9*z/154+0.15
            bpeople.lathe(b2, (sx, 215, z), (sx, 215, z+6), [(0, r_, r_), (1, r_-0.1, r_-0.1)], seg=28)
        b2.build(f'stackb{i}', band, smooth=True)
    # the feeder: posts along the street's west kerb, wires at 9 m running away from the camera (beside the street,
    # never across a facade), soft electron pulses along them (elongated glows)
    pp, wires, pulses = bgeo.Acc(), bgeo.Acc(), bgeo.Acc()
    posts = [(-6.6, y) for y in np.arange(-20.0, 300.0, 32.0)]
    for (x, y) in posts:
        bpeople.lathe(pp, (x, y, 0), (x, y, 9.2), [(0, 0.16, 0.16), (1, 0.12, 0.12)], seg=8)
        pp.box((x+0.6, y, 9.1), (1.4, 0.2, 0.2))
    pp.build('posts', blib.painted('postw', 'plain', dict(c='#5E5260', bscale=3.0), mode, look))
    for k in range(len(posts)-1):
        p0 = np.array((posts[k][0]+1.1, posts[k][1], 9.0)); p1 = np.array((posts[k+1][0]+1.1, posts[k+1][1], 9.0))
        cat = [p0+(p1-p0)*t - np.array([0, 0, 0.9*4*t*(1-t)]) for t in np.linspace(0, 1, 16)]
        for u in range(len(cat)-1):
            bpeople.lathe(wires, cat[u], cat[u+1], [(0, 0.05, 0.05), (1, 0.05, 0.05)], seg=6, cap=False)
        tq = (0.3 + 0.37*k) % 1.0                   # one pulse per span, phased along the line (a travelling train)
        q = p0+(p1-p0)*tq - np.array([0, 0, 0.9*4*tq*(1-tq)])
        bpeople.ellipsoid(pulses, q, 0.35, 3.2, 0.35, seg=10, rings=6)
    wires.build('wires', blib.painted('wirem', 'plain', dict(c='#4E4A58'), mode, look))
    pulses.build('pulses', blib.mat_emit('pulse', BP['electric'], strength=1.4), smooth=True)
    # the token cloud above right: one cell, its base at 150 m here (a diagram's scale), one thread per roof
    ms = cloud2.cell_masses(120.0, 140.0, 150.0, 220.0, 'bank')
    hs = cloud2.grow(ms, 150.0)
    cl = cloud2.cloud_mesh('cloud', hs, 150.0, voxel=1.2, pools=[(60.0, 90.0, 45.0)])
    cl.data.materials.append(cloud2.mat_cloud2('cloud', look, c=dict(haze_D=9.0e5)))
    thr = bgeo.Acc(); beads = bgeo.Acc()
    for i in range(4):
        rx, ry, rz = 13.5, 30.0+i*22.0, 5*3.2+1.5
        top = np.array((60.0+i*4.0, 90.0+i*3.0, 148.0)); bot = np.array((rx, ry, rz))
        bpeople.lathe(thr, top, bot, [(0, 0.10, 0.10), (1, 0.08, 0.08)], seg=6, cap=False)
        for b_ in range(5):
            t_ = (b_+0.3+0.17*i)/5.0
            bpeople.ellipsoid(beads, top+(bot-top)*t_, 0.7, 0.7, 1.1, seg=10, rings=6)
    thr.build('threads', blib.mat_emit('thread', BP['honey'], alpha=0.40))
    beads.build('beads', blib.mat_emit('bead', BP['honey']), smooth=True)
    blib.camera((-24.0, -40.0, 14.0), (-60.0, 120.0, 46.0), focal=20.0)

cold, warm = blib.render(a.out, P, twice=False)
print('STATS', json.dumps(dict(panel=P, cold_s=round(cold, 2))), flush=True)
