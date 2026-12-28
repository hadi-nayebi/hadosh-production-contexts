"""Colour script: one small colour key per beat, built in Blender with the bible's kit and rendered in the chosen rule
(paint, 480x270, 8 spp). The keys show value and colour per act, not finished frames.
usage: python3.13 ckey.py KEY OUT
"""
import sys
import os
import math
import argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
import blib
import bgeo
import bpeople
import bcloud
from blib import BP

ap = argparse.ArgumentParser()
ap.add_argument('key')
ap.add_argument('out')
ap.add_argument('--res', type=int, nargs=2, default=(480, 270))
a = ap.parse_args([x for x in sys.argv[1:] if x != '--'])
K = a.key
mode = 'paint'

# ---- lighting keys per act (the bible's lighting design, section 4): the colour arc of the film
DUSK = dict(blib.LOOK_DUSK, ao_samples=2, key_dir=(-0.35, 0.88, 0.32))                                            # Act 1: lavender dusk, peach afterglow
DEEP = dict(DUSK, key='#F6BFA0', key_k=1.0, shadow='#5E4A6E', fill='#8A76A8', haze='#9C86AA', rim='#FFB48C')       # Act 2: rose dusk
BLUE = dict(DUSK, key='#C8B8D8', key_k=0.85, shadow='#47496E', fill='#6670A0', haze='#6E74A0', rim='#C0C8F0')      # Act 2: blue hour
SPACE = dict(DUSK, key='#F0B890', key_k=1.0, shadow='#3E3E62', fill='#4E5888', haze='#2E3456', haze_D=40000.0, rim='#FFC090')
NIGHT = dict(DUSK, key='#8E9CC8', key_k=0.55, shadow='#33354E', fill='#465080', haze='#3A3E5C', haze_D=4000.0, rim='#8EA4D0')  # Act 3
ROOM17 = dict(DUSK, key_dir=(0.5, -0.6, 0.6), key='#FFD49A', key_k=1.1, shadow='#5E4A52', fill='#6E6A8E', fill_k=0.18,
              haze_D=1e6, haze_max=0.0, rim='#9FB2D6', occl_dist=0.4)
RETURN = dict(DUSK, key='#FFD0AE', key_k=1.05, shadow='#62527A', fill='#8A80B4', haze='#A294B6', rim='#FFC294')     # Act 4
SKY = dict(dusk=(blib.SKY_DUSK_W, blib.SKY_DUSK_E),
           deep=([(-5, '#7A6080'), (0, '#F2A88A'), (4, '#E0A0A0'), (12, '#B090B4'), (30, '#7E70A4'), (70, '#544C80')],
                 [(-5, '#5A5274'), (0, '#A086A8'), (10, '#7E709E'), (40, '#56508A'), (70, '#46427A')]),
           blue=([(-5, '#4A4C70'), (0, '#D09A98'), (3, '#9C88B0'), (12, '#6C70A6'), (35, '#4A5288'), (70, '#323A6A')],
                 [(-5, '#3A3E60'), (0, '#6E70A0'), (10, '#525A8E'), (40, '#3A4274'), (70, '#2C3462')]),
           space=([(-90, '#0E1020'), (-3, '#1A1E34'), (-0.5, '#E8A880'), (0.8, '#8C7AA8'), (4, '#2E3460'), (20, '#141830'), (90, '#0A0C18')],
                  [(-90, '#0E1020'), (-3, '#1A1E34'), (0, '#4A5080'), (3, '#22284A'), (20, '#10142A'), (90, '#0A0C18')]),
           night=([(-5, '#22243A'), (0, '#4A4C72'), (6, '#363A62'), (30, '#242846'), (70, '#181C34')],
                  [(-5, '#22243A'), (0, '#3C3E62'), (10, '#2C3050'), (40, '#20243E'), (70, '#181C34')]),
           ret=([(-5, '#7C6C8E'), (0, '#F4C09A'), (3, '#EDB8A0'), (10, '#C0A8C0'), (24, '#9088B4'), (60, '#625C90')],
                [(-5, '#625A7E'), (0, '#B8A4BC'), (8, '#A094B8'), (22, '#8880AC'), (60, '#625C90')]))
look = dict(c1=DUSK, c2=DUSK, c3=DUSK, r1=DEEP, r2=DEEP, p1=BLUE, u1=SPACE, u2=SPACE, w1=NIGHT, o1=NIGHT, o2=ROOM17,
            s1=NIGHT, f1=RETURN, f2=RETURN, e1=RETURN)[K]
sky = dict(c1='dusk', c2='dusk', c3='dusk', r1='deep', r2='deep', p1='blue', u1='space', u2='space', w1='night', o1='night',
           o2='night', s1='night', f1='ret', f2='ret', e1='ret')[K]
sc = blib.new_scene('key_'+K, 'cycles', a.res[0], a.res[1])
blib.set_engine(sc, mode, spp=8)
blib.sky_world(*SKY[sky], west=(-0.25, 0.92))
mats = {}


def city(y0=60.0, n=9, step=22.0, x0=-100.0, floors=(4, 5, 4, 6, 5, 4, 5, 6, 4), lit=0.45, styles=('brick', 'plaster', 'stone'), faces=('s',)):
    cols = (None, BP['plaster_cream'], None, BP['plaster_ochre'], None, BP['plaster_sage'], None, BP['plaster_rose'], None)
    for i in range(n):
        st = styles[i % len(styles)]
        bgeo.building(500+i, x0+i*step, y0+(i % 3)*4.0, step-3.0, 14.0, floors[i % len(floors)], st, mode, mats, faces=faces,
                      look=look, wall_col=cols[i % len(cols)] if st == 'plaster' else None, lit_frac=lit, seed_off=i)


def ground(c='#6E6878', z=0.0):
    g = bgeo.Acc(); g.quad((-30000, -30000, z), (30000, -30000, z), (30000, 30000, z), (-30000, 30000, z))
    g.build('ground', blib.painted('ground', 'plain', dict(c=c, bscale=0.05, dab=0.05), mode, look))


def cloud(cx, cy, base=600.0, w=900.0, d=420.0, seed=2.0, c=None, scale=1.0):
    P = bcloud.puffs_cumulus(w=w, d=d, base=base, seed=seed)
    P = [(x+cx, y+cy, z, r) for (x, y, z, r) in P]
    cl = bcloud.cumulus_mesh('cloud', P, base, lobe_cell=70.0*scale, lobe_depth=30.0*scale, seed=seed)
    cl.data.materials.append(bcloud.mat_cloud('cloud', mode, look, c=c, scale=scale))
    return cl


def threads(pts, z_top, z_bot, w=0.6):
    thr = blib.mat_emit('thread', BP['honey'], alpha=0.45)
    bead = blib.mat_emit('bead', BP['honey'])
    bcloud.rain_threads('rain', [(x, y, z_top) for (x, y) in pts], [z_bot]*len(pts), thr, bead, beads=5, width=w, bead_r=w*2.2)


def word(text, loc, em, yaw=0.0, col=BP['cream_light']):
    from sflib import text_obj
    ob = text_obj('w_'+text, text, 'lora', em, loc, (1, 0, 0), (0, 0, 1), blib.mat_emit('wordm', col))
    ob.rotation_euler = (math.radians(90), 0, math.radians(yaw))
    return ob


def room(x0, y0, z0, w=4.0, d=3.5, h=2.8, warm='#E8B070', wall='#8E7462', k=0.6):
    r = bgeo.Acc()
    r.quad((x0, y0+d, z0), (x0+w, y0+d, z0), (x0+w, y0+d, z0+h), (x0, y0+d, z0+h))
    r.quad((x0, y0, z0), (x0+w, y0, z0), (x0+w, y0+d, z0), (x0, y0+d, z0))
    r.quad((x0, y0, z0), (x0, y0+d, z0), (x0, y0+d, z0+h), (x0, y0, z0+h))
    r.quad((x0+w, y0+d, z0), (x0+w, y0, z0), (x0+w, y0, z0+h), (x0+w, y0+d, z0+h))
    cx, cy = x0+w*0.3, y0+d*0.5

    def pool(b):
        p = b.geo().outputs['Position']
        dd = b.vmath('LENGTH', b.vmath('SUBTRACT', p, b.vec((cx, cy, z0+1.0))))
        return b.cscale(b.rgb(warm), b.mul(k, b.clamp01(b.sub(1.0, b.mul(dd, 0.4)))))
    r.build('room', blib.painted('roomw', 'plaster', dict(c=wall), mode, look, emit_add=pool))


# ------------------------------------------------------------------ the keys
if K == 'c1':     # 0:00 her window at dusk, the question rises
    ground('#7A7484')
    bgeo.building(1, -12, 0, 24, 12, 6, 'stone', mode, mats, faces=('s',), look=look, fh=3.95, top_casement=True, wall_col='#D7CDB9')
    word('hamburger near me?', (0, -1.5, 25.5), 1.0)
    blib.camera((0, -26, 21.5), (0, 0, 22.5), focal=40)
elif K == 'c2':   # 0:05 under the cloud base, words rising over the city
    ground('#6E6878')
    city(y0=120, n=12, step=30, x0=-170)
    P = bcloud.puffs_bank(L=4000.0, seed=4.0)
    P = [(x, y+700, z, r) for (x, y, z, r) in P]
    cl = bcloud.cumulus_mesh('deck', P, 600.0, res=18.0, lobe_cell=85.0, lobe_depth=24.0, seed=4.0, flat_band=90.0)
    cl.data.materials.append(bcloud.mat_cloud('deck', mode, look))
    for i, t in enumerate(('rain?', 'hola', 'bus times', 'merci', 'ok!')):
        word(t, (-150+i*75, 420, 90+i*45), 16.0+i*4.0)
    blib.camera((0, -150, 30), (-40, 700, 420), focal=24)
elif K == 'c3':   # 0:25 the wall: face, strip
    ground('#6A6474')
    P = bcloud.puffs_bank(L=5000.0, seed=4.0)
    P = [(x, y+600, z, r) for (x, y, z, r) in P]
    cl = bcloud.cumulus_mesh('deck', P, 600.0, res=18.0, lobe_cell=85.0, lobe_depth=24.0, seed=4.0, flat_band=90.0)
    cl.data.materials.append(bcloud.mat_cloud('deck', mode, dict(look, key_dir=(-0.25, 0.92, 0.22))))
    st = bgeo.Acc(); st.quad((-2600, 380, 610), (2600, 380, 610), (2600, 380, 690), (-2600, 380, 690))
    st.build('strip', blib.mat_emit('strip', '#EDE2CC', alpha=0.65))
    city(y0=200, n=14, step=70, x0=-480, floors=(5, 6, 5, 7))
    blib.camera((0, -1500, 820), (0, 600, 980), focal=24)
elif K == 'r1':   # 0:45 the answer arrives in her window
    ground('#7A7484')
    bgeo.building(1, -12, 0, 24, 12, 6, 'stone', mode, mats, faces=('s',), look=look, fh=3.95, top_casement=True, wall_col='#D7CDB9')
    threads([(-1.5+k_*1.5, 4) for k_ in range(3)], 120, 25.6, w=0.15)
    word('Quay Diner 400 m', (0, -1.5, 22.6), 0.75)
    blib.camera((0, -24, 23.5), (0, 0, 23.5), focal=40)
elif K == 'r2':   # 0:52 the same rain on every roof
    ground('#665E72')
    city(y0=60, n=14, step=26, x0=-180, lit=0.6)
    P = bcloud.puffs_bank(L=3000.0, seed=5.0, T=500.0)
    P = [(x, y+300, z-180, r) for (x, y, z, r) in P]
    cl = bcloud.cumulus_mesh('deck', P, 420.0, res=14.0, lobe_cell=70.0, lobe_depth=20.0, seed=5.0, flat_band=80.0)
    cl.data.materials.append(bcloud.mat_cloud('deck', mode, look, c=dict(base=420.0, thick=500.0)))
    threads([(-170+k_*13.0, 66+(k_ % 3)*4.0) for k_ in range(27)], 425, 20, w=0.7)
    blib.camera((0, -160, 60), (0, 120, 110), focal=24)
elif K == 'p1':   # 1:02 the power station; current lights the blocks
    ground('#5E586C')
    city(y0=200, n=12, step=30, x0=-200, lit=0.7)
    st = blib.painted('stack', 'plain', dict(c='#9A8E90'), mode, look)
    for i in range(4):
        s = bgeo.Acc(); bpeople.lathe(s, (-60+i*20, 400, 0), (-60+i*20, 400, 220), [(0, 6, 6), (1, 4, 4)], seg=16); s.build(f'stk{i}', st)
    w = bgeo.Acc()
    for k_ in range(6):
        w.box((-150+k_*60, 150, 30), (60, 0.8, 0.8))
    w.build('wire', blib.mat_emit('wire', BP['electric']))
    blib.camera((40, -60, 25), (-20, 300, 80), focal=26)
elif K == 'u1':   # 1:12 above the deck, lit land through the gaps
    g = bgeo.Acc()
    n = 60
    for i in range(n+1):
        for j in range(n+1):
            x, y = -30000+60000*i/n, -2000+40000*j/n
            z = 1400 + 120*math.sin(x/900.0)*math.cos(y/700.0) + 60*math.sin(x/310.0+y/270.0)
            g.V.append(np.array([x, y, z]))
    for i in range(n):
        for j in range(n):
            o = i*(n+1)+j
            g.face([o, o+n+1, o+n+2, o+1])
    ob = g.build('decktop', None, smooth=True)
    ob.data.materials.append(bcloud.mat_cloud('deck', mode, dict(look, key_dir=(-0.2, 0.95, 0.12)), c=dict(seam_k=0.0, glow_k=0.25, edge=0.0, haze_D=30000, base=1300.0, thick=300.0)))
    P = bcloud.puffs_bank(L=6000.0, seed=6.0, T=500.0)
    P = [(x, y+2500, z+700, r) for (x, y, z, r) in P]
    cb = bcloud.cumulus_mesh('heads', P, 1300.0, res=22.0, flat=False, seed=6.0)
    cb.data.materials.append(bcloud.mat_cloud('heads', mode, dict(look, key_dir=(-0.2, 0.95, 0.12)), c=dict(base=1300.0, thick=600.0)))
    ground('#2E2C3A', z=0)
    pts = bgeo.Acc()
    for i in range(400):
        x = -20000+40000*blib.hsh(i, 1); y = 4000+30000*blib.hsh(i, 2)
        bpeople.ellipsoid(pts, (x, y, 5), 40, 40, 10, seg=6, rings=4)
    pts.build('lights', blib.mat_emit('lights', BP['electric']))
    blib.camera((0, -2500, 2600), (0, 9000, 1500), focal=24)
elif K == 'u2':   # 1:19 the planet at night: electric lights, honey inside them
    import bmesh
    me = bpy.data.meshes.new('planet'); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=48, radius=6371.0); bm.to_mesh(me); bm.free(); me.shade_smooth()
    pl = bpy.data.objects.new('planet', me); sc.collection.objects.link(pl); pl.location = (0, 0, -6371.0)
    me.materials.append(blib.painted('land', 'plain', dict(c='#3A3E58', bscale=0.002, dab=0.2), mode, dict(NIGHT, key_dir=(-0.2, 0.9, 0.1), haze='#2A2E4A', haze_D=3000.0)))
    pts = bgeo.Acc(); hp = bgeo.Acc()
    R = 6371.0
    for i in range(900):
        a_ = -0.14 + 0.28*blib.hsh(i, 1); b_ = -0.06 + 0.30*blib.hsh(i, 2)**0.8
        # settlements cluster along a few 'coasts' (bands), as lights do from orbit
        if abs(math.sin(a_*40 + b_*25)) > 0.55 and blib.hsh(i, 5) > 0.25:
            continue
        p = np.array([R*math.sin(a_)*math.cos(b_), R*math.sin(b_), R*math.cos(a_)*math.cos(b_) - R])
        rr = 3.0 + 7.0*blib.hsh(i, 4)**3
        bpeople.ellipsoid(pts, p, rr, rr, rr, seg=6, rings=4)
        if blib.hsh(i, 3) < 0.35:
            bpeople.ellipsoid(hp, p + np.array([rr*1.3, 0, rr*0.2]), rr*0.7, rr*0.7, rr*0.7, seg=6, rings=4)
    pts.build('elec', blib.mat_emit('elec', BP['electric']))
    hp.build('honey', blib.mat_emit('honeyp', BP['honey']))
    blib.camera((0, -900, 420), (0, 700, -40), focal=28)
elif K == 'w1':   # 1:23 the rewind: the deck sinks, one thread left
    ground('#5E586C')
    city(y0=60, n=14, step=26, x0=-180, lit=0.3)
    P = bcloud.puffs_bank(L=3000.0, seed=5.0, T=260.0)
    P = [(x, y+300, z-180, r) for (x, y, z, r) in P]
    cl = bcloud.cumulus_mesh('deck', P, 420.0, res=10.0, lobe_cell=60.0, lobe_depth=12.0, seed=5.0, flat_band=40.0)
    cl.data.materials.append(bcloud.mat_cloud('deck', mode, look, c=dict(base=420.0, thick=160.0)))
    threads([(10, 66)], 425, 20, w=0.9)
    blib.camera((0, -160, 60), (0, 120, 110), focal=24)
elif K == 'o1':   # 1:27 the 2017 office at night: lamp-lit window in the old town
    ground('#3A3848')
    bgeo.building(20, -5.0, 0.0, 9.0, 11.0, 4, 'brick', mode, mats, faces=('e', 's'), look=look, office2017=True, wall_col='#A0563E')
    bgeo.building(21, -5.0, 11.4, 10.0, 12.0, 4, 'plaster', mode, mats, faces=('e',), look=look, wall_col=BP['plaster_cream'])
    blib.camera((22.0, -18.0, 4.0), (0.0, 4.0, 8.5), focal=28.0)
elif K == 'o2':   # 1:45 the whiteboard inside: lamp light, honey arcs
    room(-3, 0, 0, w=6, d=4, h=3.0, warm='#E8B070', wall='#8A7466', k=0.5)
    bd = bgeo.Acc(); bd.box((0, 3.95, 1.6), (3.4, 0.05, 1.6)); bd.build('board', blib.painted('board', 'plain', dict(c='#EEEAE0', dab=0.02), mode, look))
    arc = bgeo.Acc()
    for k_ in range(4):
        pts_ = [np.array([-1.0+k_*0.35+0.9*math.cos(t), 3.9, 1.6+0.5*math.sin(t)]) for t in np.linspace(0.2, math.pi-0.2, 12)]
        for i in range(len(pts_)-1):
            bpeople.lathe(arc, pts_[i], pts_[i+1], [(0, 0.025, 0.025), (1, 0.025, 0.025)], seg=6)
    arc.build('arcs', blib.mat_emit('arc', BP['arc']))
    bpeople.person('res1', 'point', 'talk', origin=(-1.9, 3.0, 0), yaw_deg=150, mode=mode, look=look)
    blib.camera((0.3, -2.2, 1.5), (0.0, 3.9, 1.55), focal=28)
elif K == 's1':   # 1:58 the newborn seed rising from the old town
    ground('#5E586C')
    city(y0=200, n=10, step=24, x0=-120, lit=0.3, styles=('brick',))
    cloud(-60, 600, base=300, w=340, d=150, seed=7.0, c=dict(glow_k=0.55, ao_d=20.0, dab=14.0, base=300.0, thick=150.0), scale=0.4)
    blib.camera((0, -300, 40), (-30, 500, 260), focal=34)
elif K == 'f1':   # 2:05 the film spreads, its arc front over the coast
    ground('#6A6474')
    city(y0=500, n=14, step=60, x0=-400, floors=(5, 6, 5, 7))
    g = bgeo.Acc()
    R = 9000.0
    for i in range(41):
        for j in range(81):
            r = R*i/40; th = math.radians(-30+60*j/80)
            g.V.append(np.array([r*math.sin(th), 900+R-r*math.cos(th), 600.0 + 8.0*math.sin(r/150.0+th*9)]))
    for i in range(40):
        for j in range(80):
            o = i*81+j
            g.face([o, o+1, o+82, o+81])
    ob = g.build('film', None, smooth=True)
    ob.data.materials.append(bcloud.mat_cloud('film', mode, look, scale=1.6, c=dict(glow_k=0.6, seam_k=0.0, edge=0.0, opacity=0.7, base=560.0, thick=60.0, under='#8E6A60', under_b='#B08260')))
    blib.camera((0, -150, 110), (0, 1600, 640), focal=24)
elif K == 'f2':   # 2:08 the wall again, side-on as in Act 1
    ground('#6A6474')
    P = bcloud.puffs_bank(L=5000.0, seed=4.0)
    P = [(x, y+600, z, r) for (x, y, z, r) in P]
    cl = bcloud.cumulus_mesh('deck', P, 600.0, res=18.0, lobe_cell=85.0, lobe_depth=24.0, seed=4.0, flat_band=90.0)
    cl.data.materials.append(bcloud.mat_cloud('deck', mode, dict(look, key_dir=(-0.25, 0.92, 0.22))))
    city(y0=200, n=14, step=70, x0=-480, floors=(5, 6, 5, 7))
    blib.camera((0, -1500, 820), (0, 600, 980), focal=24)
elif K == 'e1':   # 2:20 the first window again: "river" rises
    ground('#6E6878')
    bgeo.building(1, -12, 0, 24, 12, 6, 'stone', mode, mats, faces=('s',), look=look, fh=3.95, top_casement=True, wall_col='#D7CDB9')
    word('river', (1.2, -1.5, 25.2), 0.9)
    blib.camera((0, -26, 21.5), (0, 0, 22.5), focal=40)

blib.render(a.out, K, twice=False)
