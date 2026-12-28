"""The street corner (style bible v2): the old-town street running north to the quay, the river, the far bank, the
deck over the city. Shared by the moving test (mt_test.py) and the hero frame (hero.py).

Round-2 changes against rr_test.py (review-bible-v1 4.1):
  - the lamp posts move off her line (west pavement at y 17, east pavement at y 24), so no post grows from her head;
  - the far bank is soft lit/shade planes with roofs and a few warm window clusters (about 45 % of the floors lit,
    grouped by building), never a grid of windows;
  - the ochre corner plaster is 25 % less saturated (#BCA58A), so the honey of the tokens stays the warmest accent;
  - the lighter value key (blib.LOOK_DUSK2);
  - the deck over the city replaces the lone puff over the far bank.
Every variation is a hash of an index (blib.hsh) or a designed sequence."""
import math
import numpy as np
import bpy
import blib
import bgeo
from blib import BP, hsh

OCHRE2 = '#BCA58A'


def bake_look(look):
    """the look the static set is built with for baking: lightmap reads on, live AO off, view-dependent parts off"""
    return dict(look, keyvis=True, aovis=True, ao_samples=0, rim_k=0.0, haze_max=0.0)


def far_bank(mode, look, coll=None):
    """the far bank at y 205-232: ten soft buildings, roofs against the sky, warm window clusters, no grid"""
    far_look = dict(look, haze_D=230.0, haze_max=0.80) if look.get('haze_max', 0.85) > 0 else dict(look)
    mats = {}
    out = []
    fb = [(-160, 6, 'plaster', BP['plaster_rose'], 'mansard'), (-128, 5, 'plaster', BP['plaster_cream'], 'pitched'),
          (-100, 7, 'stone', None, 'flat'), (-64, 5, 'brick', None, 'pitched'), (-40, 6, 'plaster', BP['plaster_sage'], 'mansard'),
          (-12, 5, 'plaster', OCHRE2, 'pitched'), (14, 6, 'stone', None, 'mansard'), (46, 5, 'brick', '#8E5848', 'pitched'),
          (72, 6, 'plaster', BP['plaster_cream'], 'mansard'), (100, 5, 'plaster', BP['plaster_rose'], 'pitched')]
    for i, (x, fl, st, wc, rt) in enumerate(fb):
        objs, H = bgeo.building(20+i, x, 205.0, 25.0, 16.0, fl, st, mode, mats, faces=(), look=far_look, wall_col=wc,
                                r=0.9, seed_off=i, roof=rt, lit_frac=0.0)
        out += objs
    for k in list(mats):
        mats[k].name = 'far_'+mats[k].name
    gb = bgeo.Acc(); gb.box((0, 203.0, -0.5), (900, 8, 1.4))
    out.append(gb.build('far_quay', blib.painted('far_pave', 'plain', dict(c=BP['pave']), mode, far_look), coll=coll))
    # the landmark: a clock tower with a belfry stage and a copper pyramid roof
    t = bgeo.Acc()
    bgeo.prism(t, bgeo.rrect(-36, 222, -26, 232, 0.8), 0, 40)
    bgeo.prism(t, bgeo.rrect(-36.8, 221.2, -25.2, 232.8, 0.8), 40, 41.4)
    bgeo.prism(t, bgeo.rrect(-35.2, 222.8, -26.8, 231.2, 0.7), 41.4, 47)
    bgeo.prism(t, bgeo.rrect(-36.4, 221.6, -25.6, 232.4, 0.7), 47, 48.2)
    mt = blib.painted('far_tower', 'stone', dict(c1='#CDBEA6', c2='#C3B49C', bw=1.1, rh=0.5), mode, far_look)
    mc = blib.painted('far_copper', 'plain', dict(c='#7A9E8E', bscale=0.5, dab=0.08), mode, far_look)
    out.append(t.build('tower', mt, smooth=True, coll=coll))
    pr = bgeo.Acc()
    pr.V += [np.array(p, float) for p in ((-36.6, 221.4, 48.2), (-25.4, 221.4, 48.2), (-25.4, 232.6, 48.2), (-36.6, 232.6, 48.2), (-31, 227, 62))]
    for f in ((0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)):
        pr.face(list(f))
    out.append(pr.build('spire', mc, coll=coll))
    return out, far_look


def window_clusters(look, coll=None):
    """warm lit windows on the far bank as soft clusters (emissive, not baked): per building a designed count of lit
    floors and bays, grouped, never a grid. 45 % of the floors lit overall."""
    import bpeople as _bp
    acc = bgeo.Acc()
    fb_x = (-160, -128, -100, -64, -40, -12, 14, 46, 72, 100)
    fl = (6, 5, 7, 5, 6, 5, 6, 5, 6, 5)
    for i, (x, f) in enumerate(zip(fb_x, fl)):
        n_lit = int(round(f*(0.30 + 0.30*hsh(i, 7.0))))          # 30-60 % of this building's floors
        f0 = int(hsh(i, 8.0)*max(1, f-n_lit))
        bays = (2, 3, 2, 4, 3, 2, 3, 2, 3, 2)[i]
        b0 = 1 + int(hsh(i, 9.0)*(7-bays))
        for fi in range(f0, f0+n_lit):
            for bj in range(b0, b0+bays-((fi+i) % 2)):
                cx = x + 1.6 + bj*2.9
                cz = 1.4 + fi*3.2 + 1.0
                acc.box((cx, 204.85, cz), (1.1, 0.1, 1.5))
    m = blib.mat_emit('far_windows', '#EFC48A', strength=0.85)
    return acc.build('far_windows', m, coll=coll)


def build_set(look, coll=None):
    """the static set (baked) and the live parts. Returns (groups for bbake, live objects)."""
    lb = bake_look(look)
    mode = 'paint'
    mats = {}
    G = {}
    G['street'] = bgeo.street(mode, mats, -5.5, 5.5, -30.0, 27.0, pave_w=2.0, look=lb)
    G['b1'] = bgeo.building(1, 5.5, -30.0, 13.0, 20.0, 4, 'brick', mode, mats, faces=('w',), look=lb, shop_faces=('w',))[0]
    G['b2'] = bgeo.building(2, 5.5, -10.0, 13.0, 22.5, 5, 'plaster', mode, mats, faces=('w', 'n'), look=lb, wall_col=OCHRE2)[0]
    G['b3'] = bgeo.building(3, -18.5, -30.0, 13.0, 19.0, 4, 'plaster', mode, mats, faces=('e',), look=lb, wall_col=BP['plaster_cream'], seed_off=3)[0]
    G['b4'] = bgeo.building(4, -18.5, -11.0, 13.0, 23.5, 3, 'brick', mode, mats, faces=('e', 'n'), look=lb, wall_col='#9A6252', seed_off=5)[0]
    q = bgeo.Acc()
    q.box((0.0, 31.0, -1.2), (80.0, 8.0, 2.6))
    q.box((0.0, 35.2, -1.0), (80.0, 0.5, 2.4))
    q.box((0.0, 35.0, 0.55), (80.0, 0.45, 0.9))
    for x in np.arange(-38, 39, 4.0):
        q.box((x, 35.0, 1.05), (0.55, 0.55, 0.15))
    G['quay'] = [q.build('quay', mats['pave'], coll=coll)]
    tr = []
    for i, x in enumerate((-12.0, 9.0, 21.0)):
        tr += bgeo.tree(mode, mats, x, 32.5, h=7.5, crown=2.8, look=lb, tid=i)
    G['trees'] = tr
    lp = []
    for (x, y) in ((-4.6, 17.0), (4.6, 24.0)):
        lp += bgeo.lamp_post(mode, mats, x, y, look=lb)
    G['lamps'] = [o for o in lp if o.name.startswith('lamp_post')]
    live = [o for o in lp if not o.name.startswith('lamp_post')]
    fbo, far_look = far_bank(mode, lb)
    G['farbank'] = fbo
    # live (not baked): glass, water, halos, lit far windows
    wat = blib.mat_water('water', mode, look)
    w = bgeo.Acc(); w.quad((-3000, 35.4, -0.6), (3000, 35.4, -0.6), (3000, 600, -0.6), (-3000, 600, -0.6))
    live.append(w.build('river', wat, coll=coll))
    live.append(window_clusters(look, coll))
    # move glass (not painted) out of the groups; re-haze it with the real look
    for g, objs in G.items():
        keep = []
        for o in objs:
            if o is None:
                continue
            ok = all(s.material is not None and any(n.bl_idname == 'ShaderNodeAttribute' and n.attribute_name == 'keyvis'
                                                    for n in s.material.node_tree.nodes) for s in o.material_slots)
            (keep if ok else live).append(o)
        G[g] = keep
    far_real = dict(look, haze_D=230.0, haze_max=0.80)
    looks = {g: (far_real if g == 'farbank' else look) for g in G}
    return G, live, looks


def key_lamp(look, angle=10.0):
    return blib.key_lamp(look, strength=math.pi, angle_deg=angle, name='key_bake')
