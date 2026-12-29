"""Quadrillion key frames: the composed frames, in film order.

Each frame: film time, line, the one idea, camera (position, aim point, lens) and the per-frame state of the world.
Film clock = WAV clock of Quadrillion-v8-take01 + 1.600 s.
"""
import math
import numpy as np
import bpy
import kfw as K
import geo as G
import world as W
import sets as S
from kfw import lin, mix, Geo, h01

OPTIONAL = ['office_glow', 'people_open', 'people_end', 'team_read', 'team_draw', 'team_born', 'plant_windows', 'lights_elec',
            'lights_tok', 'lights_elec_c', 'lights_tok_c']


def reset():
    BBS.clear()
    for n in OPTIONAL:
        ob = bpy.data.objects.get(n)
        if ob:
            ob.hide_render = True
    W.deck_visible(True)
    W.deck_thickness(1.0)
    S.show_rows(0, strip_alpha=0)    # round 2: the strip and its copies exist only for lines 6-11, then pass into the cloud
    for n in ('city', 'city_windows', 'city_far', 'trees', 'lamps', 'bridges', 'harbour', 'hero_shells', 'hero_windows',
              'rooms', 'office', 'plant', 'pylons', 'wires', 'ground', 'hills', 'region', 'ferry'):
        ob = bpy.data.objects.get(n)
        if ob:
            ob.hide_render = False
    S.clear('f_'); S.clear('rain'); S.clear('w_'); S.clear('pg_')
    S.TXT.clear()
    K.TINT.clear()
    bpy.data.objects['ferry'].location = (0, 0, 0)


def no_deck():
    W.deck_visible(False)
    for obs in S.STRIP.values():
        for ob in obs:
            ob.hide_render = True


def show(*names):
    for n in names:
        bpy.data.objects[n].hide_render = False


def hide(*names):
    for n in names:
        ob = bpy.data.objects.get(n)
        if ob:
            ob.hide_render = True


HER_ROOF = (0.0, 64.0, 24.4, 'new', 900)
FACE = G.HER_FACE_Y


def aim(pos, bearing, pitch, d=100.0):
    """aim point from a compass bearing (0 north, 90 east) and a pitch (deg)"""
    b = math.radians(bearing); p = math.radians(pitch)
    return (pos[0] + d * math.cos(p) * math.sin(b), pos[1] + d * math.cos(p) * math.cos(b), pos[2] + d * math.sin(p))


def room_cam(xc, d, off, z):
    """camera d metres off her facade, off degrees east of the window's normal (looking north-west), at height z"""
    a = math.radians(off)
    return (xc + d * math.sin(a), FACE - d * math.cos(a), z)


def under_z(x, y):
    """height of the deck's underside above (x, y) (ray cast)"""
    dg = bpy.context.evaluated_depsgraph_get()
    ob = bpy.data.objects['deck_under']
    if G.CLOUD == 'hero':
        return G.BASE + 12.0          # the hero cloud's base is flat at 300 m with pouches below: a thread ending here enters it
    hit, loc, n, i, o, m = bpy.context.scene.ray_cast(dg, (x, y, 200.0), (0, 0, 1))
    return loc.z if hit else G.BASE


def opening_text(name, body, xc, z, em, toward=None, lines=1):
    """text in a window opening on her floor (plane of the facade, facing the river)"""
    return S.txt(name, body, em, (xc, FACE - 0.05, z), (1, 0, 0), (0, 0, 1), must=True, lsp=0.95)


def token_capsule(g, c, w, h, right, col):
    r = np.array(right, float); u = np.array([0, 0, 1.0]); n = np.cross(r, u)
    g.obox(c, tuple(r), tuple(u), tuple(n), w / 2, h / 2, h * 0.12, col, lit=False)
    for s in (-1, 1):
        g.rod(tuple(np.array(c) + r * s * w / 2 - n * 0.0), tuple(np.array(c) + r * s * w / 2 + n * 0.01), h / 2, h / 2, col, n=12, lit=False)


WORDS2 = ['rain?', 'hola', 'translate this', '2 cups', 'bus times', 'merci', 'is it open?', 'ok!', 'how far?', 'danke',
          'fix my code', 'when?', 'ciao', 'sum this up', 'cheap flights', 'gracias', 'nearest pharmacy', 'grazie', 'what time?',
          'call mum', 'lyrics', 'is it safe?', 'weather', 'obrigado', 'how to', 'recipe', 'spell it', 'near me', 'what is',
          'train times', 'tak', 'why?', 'open now?', 'best way', 'tonight', 'kids menu', 'how long', 'where is', 'arigato', 'map']


def window_streams(cam, sources, n_per=3, step=3.2, px=30.0, lens=24.0, prefix='w_', col='#F3E6C8', seed=0, drift=(0.0, 0.0)):
    """from each source window [(x, y, z, nx, ny)] a short upward trail of words (its own words: no duplicates in frame);
    each word sized to about px on screen at its distance, the lowest just above the window head"""
    out = []
    k = int(seed * 7) % len(WORDS2)
    cp = np.array(cam)
    for n, (x, y, z, nx, ny) in enumerate(sources):
        for j in range(n_per):
            zz = z + 1.6 + j * step * (1 + 0.25 * j)
            p = np.array((x + nx * (1.2 + 0.8 * j) + drift[0] * j, y + ny * (1.2 + 0.8 * j) + drift[1] * j, zz))
            d = np.linalg.norm(p - cp)
            em = max(0.2, px * (1 - 0.12 * j) * d / (1920 * lens / 36.0))
            r, u = K.facing(tuple(p), cam)
            ob = S.txt('%s%03d_%d' % (prefix, n, j), WORDS2[k % len(WORDS2)], em, tuple(p), r, u, col=col)
            bpy.context.view_layer.update()
            bb = K.bbox_px(ob)
            pad = 0.25 * (bb[3] - bb[1])
            if any(not (bb[2] + pad < o[0] or o[2] + pad < bb[0] or bb[3] + pad < o[1] or o[3] + pad < bb[1]) for o in BBS):
                S.TXT.remove(ob.name); bpy.data.objects.remove(ob)
                continue
            BBS.append(bb)
            out.append(ob)
            k += 1
    return out


BBS = []      # screen boxes of the words placed in this frame (no word lands on another)


def bank_windows(xa, xb, side, floors, every, seed, xstep=9.0):
    """lit window positions on the river fronts (north bank side=+1 faces south)"""
    out = []
    for x in np.arange(xa, xb, xstep):
        if G.BLOCK[0] - 2 < x < G.BLOCK[1] + 2 and side > 0:
            continue
        for fl in floors:
            if h01(int(x), fl, side, seed) > every:
                continue
            y = G.bank_line(x, side)
            out.append((x, y - side * 0.2, 4.0 + fl * 3.15, 0.0, -side))
    return out


# ------------------------------------------------------------------ the frames
def kf01(f):
    """her window, before the question rises"""
    show('people_open')
    xc = G.ROOMS['R1']
    opening_text('f_query', 'hamburger\nnear me?', xc - 0.05, 22.15, 0.20)


def kf02(f):
    show('people_open')
    # the hero line has left her window and rises toward the cloud's lip; words rise from windows on both banks
    hp = (5.7, 41.3, 48.6) if G.CLOUD == 'hero' else (9.0, 46.0, 44.0)   # R3-T2: over the hero's dark base (ring p95 0.11), not its sunlit edge
    S.txt('f_hero', 'hamburger near me?', 2.6, hp, *K.facing(hp, f['cam']), must=True)
    # its trail back to her window: a few soft beads
    g = Geo()
    for t in np.linspace(0.12, 0.85, 9):
        p = (0.0 + 9.0 * t, 55.0 - 9.0 * t, 22.5 + (hp[2] - 4.0 - 22.5) * t)
        g.sphere(p, 0.22 + 0.25 * t, lin('#F3E6C8'), nu=6, nv=4, lit=False)
    K.to_mesh('f_trail', g, haze=False)
    # chosen windows (not a scatter): near ones on her bank, a few across the river; each a short trail of its own words
    src = [(-40.0, G.bank_line(-40, 1) - 0.2, 4.0 + 4 * 3.15, 0.0, -1.0), (-62.0, G.bank_line(-62, 1) - 0.2, 4.0 + 2 * 3.15, 0.0, -1.0),
           (-98.0, G.bank_line(-98, 1) - 0.2, 4.0 + 5 * 3.15, 0.0, -1.0), (-150.0, G.bank_line(-150, 1) - 0.2, 4.0 + 3 * 3.15, 0.0, -1.0),
           (-215.0, G.bank_line(-215, 1) - 0.2, 4.0 + 4 * 3.15, 0.0, -1.0), (-300.0, G.bank_line(-300, 1) - 0.2, 4.0 + 2 * 3.15, 0.0, -1.0),
           (-360.0, G.bank_line(-360, -1) + 0.2, 4.0 + 5 * 3.15, 0.0, 1.0), (-640.0, G.bank_line(-640, -1) + 0.2, 4.0 + 2 * 3.15, 0.0, 1.0)]
    window_streams(f['cam'], src, n_per=3, step=3.4, px=30, lens=f['lens'], seed=1)
    S.rain(f['cam'], f['lens'], [], k_beads=0)


def kf03(f):
    # the hero line has drifted out past the cloud's lip and splits where it meets the face's lowest lobes
    S.show_rows(0, strip_alpha=0)
    g = Geo()
    toks = ['ham', 'bur', 'ger', 'near', 'me', '?']
    em = 7.2                    # R3-T1: true em (63-70 px along the row at 1080p from KF03's camera); was 6.0 Blender size = 41 px true
    kk = S.em_k('lora')
    c0 = np.array((46.0, 24.0, min(under_z(46.0 + d, 24.0) for d in (-25, -12, 0, 12, 25)) - 6.0 * 0.8))
    r, u = K.facing(tuple(c0), f['cam'])
    r = np.array(r)
    widths = [len(t) * 0.6 * em * kk + 0.5 * em for t in toks]
    gaps = [0.35 * em + (0.6 * em if k in (2, 4) else 0.0) for k in range(len(toks))]
    x = -0.5 * (sum(widths) + sum(gaps[:-1])) + (34.0 if G.CLOUD == 'hero' else 0.0)   # R3: row centred in frame (it ran off the left edge)
    for k, t in enumerate(toks):
        w = widths[k]
        cc = c0 + r * (x + w / 2) + np.array([0, 0, 1.0]) * (0.3 * em * math.sin(k * 1.3))
        token_capsule(g, tuple(cc - np.cross(r, [0, 0, 1]) * 0.2), w, em * kk * 1.45, r, lin('#E8A94A'))
        S.txt('f_tok%d' % k, t, em, tuple(cc + np.cross(r, [0, 0, 1]) * (em * kk * 1.45 * 0.12 + 0.6)), tuple(r), (0, 0, 1), col='#3A2E26', must=True)   # in front of the capsule's face
        x += w + gaps[k]
    # its trail below: the line's path up from her window
    for t in np.linspace(0.08, 0.9, 10):
        p = (0.0 + (c0[0] - 0.0) * t ** 0.7, 55.0 + (c0[1] - 55.0) * t, 24.0 + (c0[2] - 10 - 24.0) * t)
        g.sphere(p, 0.6 + 0.9 * t, lin('#F3E6C8'), nu=6, nv=4, lit=False)
    K.to_mesh('f_caps', g, haze=False)
    # neighbour words arriving at the face's foot on their own paths (each its own word, bead trail below)
    g = Geo()
    for k, (x0, y0) in enumerate(((40, 170), (35, -120), (20, 300), (42, -250), (30, 430), (-10, 95), (10, -45))):
        z0 = under_z(x0, y0) - 8.0
        p = (x0, y0, z0)
        d = math.dist(p, f['cam'])
        emw = 32.0 * d / (1920 * f['lens'] / 36.0)
        rr, uu = K.facing(p, f['cam'])
        S.txt('w_n%02d' % k, WORDS2[(k * 5 + 3) % len(WORDS2)], emw, p, rr, uu, col='#F3E6C8')
        for j in range(6):
            g.sphere((x0 - 2 * j, y0 - 3 * j, z0 - emw * (1.3 + 1.4 * j)), emw * (0.15 - 0.016 * j), lin('#F3E6C8'), nu=6, nv=4, lit=False)
    K.to_mesh('f_paths', g)


def kf04(f):
    S.show_rows(0, strip_alpha=0)
    bpy.data.objects['ferry'].location = (380.0, -1050.0, 0.0)


def film_2024():
    """May 2024: the month as a thin bright sheet (2.4 m) over the same footprint, at the same base"""
    for n in ('deck_under', 'deck_top', 'deck_face'):
        hide(n)
    for obs in S.STRIP.values():
        for ob in obs:
            ob.hide_render = True
    g = Geo()
    col = lin('#F2E4D4'); col2 = lin('#D8C2B4')
    ys = np.arange(-2600.0, 12000.0, 60.0)
    for ya, yb in zip(ys[:-1], ys[1:]):
        xa, xb = G.deck_west(ya), G.deck_west(yb)
        za, zb = G.BASE, G.BASE + G.FILM2024
        g.face([(xa, ya, za), (G.FACE_X, ya, za), (G.FACE_X, yb, za), (xb, yb, za)], col2, lit=False)
        g.face([(xa, ya, zb), (xb, yb, zb), (G.FACE_X, yb, zb), (G.FACE_X, ya, zb)], col, lit=False)
        g.face([(G.FACE_X, ya, za), (G.FACE_X, yb, za), (G.FACE_X, yb, zb), (G.FACE_X, ya, zb)], lin('#FFF6E8'), lit=False)
    K.to_mesh('f_film', g)


def kf05(f):
    # May 2024: the month was a thin bright film at the base, three tower heights over the roofs (frame at 0:13.6, before the swell)
    film_2024()
    bpy.data.objects['ferry'].location = (900.0, -1500.0, 0.0)


def strip_front(yf):
    """the strip formed from its south end up to y = yf (lines 6-7): band and snippets beyond the front hidden"""
    S.show_rows(0)
    obs = S.STRIP['row0']
    obs[0].hide_render = True
    for ob in obs[1:]:
        ob.hide_render = ob.matrix_world.translation.y > yf
    g = Geo()
    x = G.FACE_X + 9.0 - 0.5
    z = G.BASE + 2.0
    y0s = G.STRIP_Y[0]
    g.face([(x, y0s, z + 2.5), (x, yf, z + 2.5), (x, yf, z + G.ROW - 2.5), (x, y0s, z + G.ROW - 2.5)], W.C['strip'], lit=False)
    # its fill front: a brighter feathered edge where the pages arrive
    g.face([(x - 0.2, yf - 60, z + 2.5), (x - 0.2, yf, z + 2.5), (x - 0.2, yf, z + G.ROW - 2.5), (x - 0.2, yf - 60, z + G.ROW - 2.5)], lin('#F4E8D0'), lit=False)
    for k, yy in enumerate(np.arange(G.STRIP_Y[0], yf, 40.0)):
        hh = 6 + 10 * h01(k, 3)
        g.face([(x - 0.1, yy, z + G.ROW), (x - 0.1, yy + 40, z + G.ROW), (x - 0.1, yy + 40, z + G.ROW + hh * 0.6), (x - 0.1, yy, z + G.ROW + hh)], mix(W.C['strip'], W.C['face_foot'], 0.4), lit=False)
    K.to_mesh('f_strip', g)


def kf06(f):
    # lines 6-7: pages leave the coast's windows street by street and rise in soft streams to the strip's fill front
    yf = G.YF6
    strip_front(yf)
    g = Geo()
    cp = np.array(f['cam'])
    streams = [(-150.0, 12.0), (-60.0, 9.0), (70.0, 15.0), (160.0, 8.0), (250.0, 18.0), (345.0, 11.0), (430.0, 14.0)]
    for si, (y0, z0) in enumerate(streams):
        src = np.array((22.5, y0, z0))
        dst = np.array((G.FACE_X + 8.0, (G.STRIP_Y[0] + 30.0 + (yf - G.STRIP_Y[0] - 60.0) * si / (len(streams) - 1)) if G.CLOUD == 'hero' else y0 + 170.0, G.BASE + 18 + 30 * h01(si, 5)))
        for k in range(11):
            t = (k + 0.5 * h01(si, k)) / 11.0
            p = src + (dst - src) * np.array([t ** 0.6, t, t ** 1.3])
            p = p + np.array([0, 6 * math.sin(k * 1.7 + si), 0])
            s = 7.0 + 6.0 * t
            r, u = K.facing(tuple(p), f['cam'])
            r = np.array(r); up = np.array([0, 0, 1.0])
            tilt = (h01(si, k, 94) - 0.5) * 0.7
            rr = r * math.cos(tilt) + up * math.sin(tilt); uu = -r * math.sin(tilt) + up * math.cos(tilt)
            g.face([p - rr * s * 0.38 - uu * s * 0.5, p + rr * s * 0.38 - uu * s * 0.5, p + rr * s * 0.38 + uu * s * 0.5, p - rr * s * 0.38 + uu * s * 0.5], lin('#F0E6D2'), lit=False)
            for ln in range(4):
                zz = -0.3 + ln * 0.18
                g.face([p - rr * s * 0.28 + uu * s * zz, p + rr * s * 0.25 + uu * s * zz, p + rr * s * 0.25 + uu * s * (zz + 0.06), p - rr * s * 0.28 + uu * s * (zz + 0.06)], lin('#9A8E84'), lit=False)
        # the source window, lit brighter where its page leaves
        g.face([(22.45, y0 - 1.0, z0 - 0.9), (22.45, y0 + 1.0, z0 - 0.9), (22.45, y0 + 1.0, z0 + 0.9), (22.45, y0 - 1.0, z0 + 0.9)], lin('#FFE6B0'), lit=False)
    K.to_mesh('pg_pages', g)
    S.rain(f['cam'], f['lens'], [], k_beads=0)


def kf07(f):
    # line 8: the whole wall and the strip at its foot, glinting: a tenth; the harbour tower gives the scale at its foot
    S.show_rows(0)
    bpy.data.objects['ferry'].location = (700.0, -900.0, 0.0)
    g = Geo()
    x = G.FACE_X + 8.7
    ya, yb = G.STRIP_Y
    g.face([(x, ya, G.BASE + 2 + G.ROW - 1.5), (x, yb, G.BASE + 2 + G.ROW - 1.5), (x, yb, G.BASE + 2 + G.ROW + 2.5), (x, ya, G.BASE + 2 + G.ROW + 2.5)], lin('#FFF4E0'), lit=False)
    K.to_mesh('f_glint', g)


def kf08(f):
    # lines 9-10: the strip and its copies stand flush on the face, ten and two-thirds rows, top on the wall's top line
    S.show_rows(11)
    bpy.data.objects['ferry'].location = (900.0, -700.0, 0.0)


def kf09(f):
    # line 11: the push along the rows: the same snippets row on row, the rows running on into the cloud's surface
    S.show_rows(11)
    if G.CLOUD != 'hero':
        S.cumulus('f_swallow', (G.FACE_X + 20, 1560.0, G.BASE + 10), 300, 820, 23, n=26, col_top='#E6D6D0', col_base='#A89AA6')


def kf10(f):
    # lines 12-13: the first rain leaves the deck and lands on her roof's skylights and her neighbours'
    show('people_open')
    near = sorted(W.ROOFS, key=lambda r: math.hypot(r[0] - HER_ROOF[0], r[1] - HER_ROOF[1]))[:30]
    S.rain(f['cam'], f['lens'], near, k_beads=3, wmin=4.0, keep=0.7)
    g = Geo()
    if G.CLOUD == 'hero':
        # R3-C3: her block stands 650 m east of the hero's base, so each skylight's thread rises and arcs west into
        # the base's east edge; the three arcs run side by side (sources 4.5 m apart, ends 45 m apart), never crossing
        cam, lens = f['cam'], f['lens']
        for j, (k, xc) in enumerate(sorted(G.ROOMS.items(), key=lambda kv: -kv[1])):
            if k not in ('R1', 'R2', 'R3'):
                continue
            p0 = np.array((xc, 57.7, G.BLOCK[4] + 0.5))
            p3 = np.array((G.FACE_X - 170.0 - 45.0 * j, 200.0 + 40.0 * j, G.BASE + 14.0))
            p1 = p0 + np.array((-90.0, 0.0, 150.0)); p2 = p3 + np.array((260.0, 0.0, -25.0))
            pts = [tuple((1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t * t * p2 + t ** 3 * p3) for t in np.linspace(0, 1, 28)]
            thick_line(g, cam, lens, pts, 4.0, '#E8A94A')
            for t in (0.22, 0.47, 0.71):
                q = (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t * t * p2 + t ** 3 * p3
                g.sphere(tuple(q), px_w(cam, lens, tuple(q), 9.0) / 2, lin('#FFE9C0'), nu=8, nv=5, lit=False)
            g.box(xc - 0.8, xc + 0.8, 57.0, 58.4, G.BLOCK[4] + 0.5, G.BLOCK[4] + 0.56, lin('#FFE2A8'), lit=False)
        K.to_mesh('f_hero_threads', g)
        return
    for k, xc in G.ROOMS.items():
        if k in ('R1', 'R2', 'R3'):
            zt = under_z(xc, 57.7)
            g.face([(xc - 0.35, 57.7, G.BLOCK[4] + 0.5), (xc + 0.35, 57.7, G.BLOCK[4] + 0.5), (xc + 0.35, 57.7, zt), (xc - 0.35, 57.7, zt)], lin('#E8A94A'), lit=False)
            g.box(xc - 0.8, xc + 0.8, 57.0, 58.4, G.BLOCK[4] + 0.5, G.BLOCK[4] + 0.56, lin('#FFE2A8'), lit=False)
    K.to_mesh('f_hero_threads', g)


def _room_shot(f, xc):
    show('people_open')
    roofs = [r for r in W.ROOFS if math.hypot(r[0], r[1] - 60) < 600] + [HER_ROOF]
    S.rain(f['cam'], f['lens'], roofs, k_beads=2, wmin=3.0)


def kf11(f):
    _room_shot(f, 0)
    opening_text('f_answer', 'Quay Diner\n400 m', G.ROOMS['R1'] - 0.15, 21.95, 0.19)


def kf12(f):
    _room_shot(f, -4.5)
    xc = G.ROOMS['R2']
    opening_text('f_voice', 'Running\nlate.', xc - 0.35, 22.2, 0.20)
    hp = (xc + 0.3 + 0.06, FACE + 0.3 + 0.70 - 0.08, G.HER_FLOOR + 1.52 * 1.70 / 1.65)
    # the voice's rings leave the phone and drift out of the opening toward the words
    S.sound_rings('f_rings', hp, (xc - 0.2, FACE - 0.6, hp[2] + 0.45), n=3, r0=0.10, dr=0.10)


def kf13(f):
    _room_shot(f, -9)
    xc = G.ROOMS['R3']
    # the lease pages lift off the laptop and fan out of the opening past the window head, toward the roof's thread
    g = Geo()
    for k in range(11):
        t = k / 10.0
        c = np.array((xc + 0.25 + 0.75 * t, FACE + 0.55 - 1.3 * t, G.HER_FLOOR + 0.95 + 2.7 * t ** 1.15))
        a = (k - 5) * 0.16 + 0.12 * math.sin(k * 1.9)
        rr = np.array((math.cos(a), 0.15 * math.sin(k), math.sin(a))); uu = np.array((-math.sin(a), -0.35, math.cos(a)))
        uu = uu / np.linalg.norm(uu)
        g.face([c - rr * 0.105 - uu * 0.148, c + rr * 0.105 - uu * 0.148, c + rr * 0.105 + uu * 0.148, c - rr * 0.105 + uu * 0.148], lin('#F2ECDE'), lit=False)
        for ln in range(5):
            o = c + uu * (0.09 - ln * 0.04) - np.array((0, 0.002, 0))
            g.face([o - rr * 0.07, o + rr * 0.07, o + rr * 0.07 + uu * 0.008, o - rr * 0.07 + uu * 0.008], lin('#A8A096'), lit=False)
    K.to_mesh('f_pages', g, haze=False)
    opening_text('f_summary', "12-month lease,\n60 days' notice", xc - 0.42, 21.75, 0.18)


def kf14(f):
    _room_shot(f, -13.5)
    xc = G.ROOMS['R4']
    hp = S.PCARD['c']
    # the Spanish lifts off the card itself; the English forms above it, in the light of the opening
    S.txt('f_es', 'Llego el martes.', 0.085, (hp[0] - 0.02, hp[1] - 0.05, hp[2] + 0.13), (1, 0, 0), (0, 0, 1), font='hand', col='#F3E6C8')
    opening_text('f_en', 'I arrive\non Tuesday.', xc + 0.45, 21.95, 0.15)



def kf15(f):
    # lines 18-19: lifting off her floor; along the north bank speech leaves windows as rings and turns into words rising
    show('people_open')
    roofs = [r for r in W.ROOFS if math.hypot(r[0] - f['cam'][0], r[1] - f['cam'][1]) < 260]
    S.rain(f['cam'], f['lens'], roofs, k_beads=1, wmin=3.0)
    g = Geo()
    src = bank_windows(-300, 26, 1, (1, 2, 3, 4, 5), 0.16, 21, xstep=4.5)
    near = [s_ for s_ in src if s_[0] > -60]
    cp = np.array(f['cam'])
    words = []
    for n, (x, y, z, nx, ny) in enumerate(src):
        d = math.dist((x, y, z), f['cam'])
        r0 = 0.35 * d / 40.0
        c = (x, y - 0.6, z + 1.5)
        for k in range(2):
            r = r0 * (1 + 0.8 * k)
            pts = [(c[0] + r * math.cos(a), c[1] - (0.5 + 0.6 * k), c[2] + r * math.sin(a) * 0.8) for a in np.linspace(0.6, 2.54, 7)]
            for p, q in zip(pts[:-1], pts[1:]):
                g.rod(p, q, 0.06 * d / 40.0, 0.06 * d / 40.0, lin('#F3E6C8'), n=4, lit=False, caps=False)
        words.append((x, y - 1.5, z + 2.2 + 2.0 * h01(n, 7), 0.0, -1.0))
    window_streams(f['cam'], words, n_per=1, px=26, lens=f['lens'], seed=4)
    K.to_mesh('f_speech', g)


def kf16(f):
    # lines 20-21: answers everywhere, one cloud feeding every roof: near shafts, a soft far curtain
    S.rain(f['cam'], f['lens'], list(W.ROOFS) + [HER_ROOF], k_beads=2, wmin=4.0, reach=2200.0, keep=0.22, near_r=420.0, keep_far=0.022)


def px_w(cam, lens, p, px):
    """world width that draws px pixels wide at point p"""
    return px * max(math.dist(cam, p), 1.0) * 36.0 / (1920.0 * lens)


def honey_shaft(g, cam, lens, x, y, z0, z1, px=6.0, col='#E8A94A', beads=0):
    """a vertical thread from z0 up to z1, billboarded to the camera, px wide at its nearest point"""
    zc = min(max(cam[2], z0), z1)
    w = px_w(cam, lens, (x, y, zc), px)
    dx, dy = cam[0] - x, cam[1] - y
    L = math.hypot(dx, dy) or 1
    rx, ry = -dy / L * w / 2, dx / L * w / 2
    g.face([(x - rx, y - ry, z0), (x + rx, y + ry, z0), (x + rx, y + ry, z1), (x - rx, y - ry, z1)], lin(col), lit=False)
    for k in range(beads):
        bz = z0 + (z1 - z0) * (k + 0.5) / beads
        g.sphere((x, y, bz), w * 1.3, lin('#FFE9C0'), nu=6, nv=4, lit=False)


def thick_line(g, cam, lens, pts, px, col, lit=False):
    """a polyline drawn as rods at least px wide on screen"""
    for p, q in zip(pts[:-1], pts[1:]):
        m = tuple((np.array(p) + np.array(q)) / 2)
        r = px_w(cam, lens, m, px) / 2
        g.rod(p, q, r, r, lin(col) if isinstance(col, str) else col, n=5, lit=lit, caps=False)


def kf17(f):
    # line 22: the power station and its current, the cloud and its rain: both reach the port office on the quay
    show('plant_windows')
    S.plume('f_plume', G.PLANT['stacks'], G.PLANT['stack_h'])
    roofs = [r for r in W.ROOFS if r[1] > -700 and math.hypot(r[0] - 0, r[1] + 300) < 900]
    S.rain(f['cam'], f['lens'], roofs, k_beads=0, skip_near_plant=320.0, reach=2500.0, wmin=1.4, keep=0.0, near_r=10.0, keep_far=0.04)
    g = Geo()
    cam, lens = f['cam'], f['lens']
    px0, px1, py0, py1, ph = G.PORT_OFFICE
    cx, cy = (px0 + px1) / 2, (py0 + py1) / 2
    # the token stream: one bright shaft from the cloud's base onto the office roof
    if G.CLOUD == 'hero':
        # R3-C3: the port office stands 600 m east of the hero's base: its token stream arcs down from the base's east
        # edge onto the roof (one source, one destination; it crosses no wire: the feeder runs north on the coast road)
        p0 = np.array((cx, cy, ph + 0.3)); p3 = np.array((G.FACE_X - 260.0, -250.0, G.BASE + 14.0))
        p1 = p0 + np.array((-60.0, 30.0, 170.0)); p2 = p3 + np.array((260.0, -60.0, -20.0))
        pts = [tuple((1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t * t * p2 + t ** 3 * p3) for t in np.linspace(0, 1, 32)]
        thick_line(g, cam, lens, pts, 7.0, '#E8A94A')
        for t in (0.15, 0.32, 0.5, 0.68, 0.85):
            q = (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t * t * p2 + t ** 3 * p3
            g.sphere(tuple(q), px_w(cam, lens, tuple(q), 12.0) / 2, lin('#FFE9C0'), nu=8, nv=5, lit=False)
    else:
        honey_shaft(g, cam, lens, cx, cy, ph + 0.3, under_z(cx, cy), px=7.0, beads=5)
    g.box(px0 + 3, px1 - 3, py0 + 3, py1 - 3, ph, ph + 0.4, lin('#FFE2A8'), lit=False)
    # the electron stream: the feeder's wires drawn readable, a bright pulse arriving at the office
    for seg in W.FEED_WIRES:
        pts = [seg[0][0]] + [q for p_, q in seg]
        thick_line(g, cam, lens, pts, 3.0, '#CFE0F2')
    last = W.FEED_WIRES[-4:]
    for seg in last:
        for k, (p_, q) in enumerate(seg[-3:]):
            g.sphere(q, px_w(cam, lens, q, 9.0) / 2, lin('#F4FAFF'), nu=8, nv=5, lit=False)
    K.to_mesh('f_thesis', g)
    bpy.data.objects['ferry'].location = (-330.0, -440.0, 0.0)


def kf18(f):
    # line 23: the climb from the sea: the lit city, cranes, the station, ships along the bottom third, the wall towering
    show('plant_windows')
    S.plume('f_plume', G.PLANT['stacks'], G.PLANT['stack_h'])
    roofs = [r for r in W.ROOFS if r[0] > -1500]
    S.rain(f['cam'], f['lens'], roofs, k_beads=0, reach=3500.0, wmin=1.4, keep=0.0, near_r=10.0, keep_far=0.04)
    g = Geo()
    for k, (sx_, sy_, L, yaw) in enumerate(((520.0, -1300.0, 150.0, 2.2), (780.0, -700.0, 120.0, 1.9), (300.0, -2100.0, 170.0, 2.5))):
        c, s_ = math.cos(yaw), math.sin(yaw)
        g.obox((sx_, sy_, 4.0), (c, s_, 0), (-s_, c, 0), (0, 0, 1), L / 2, 11, 5, lin('#3C3A44'))
        g.obox((sx_ - c * L * 0.38, sy_ - s_ * L * 0.38, 14), (c, s_, 0), (-s_, c, 0), (0, 0, 1), 9, 9, 6, lin('#D0C6BE'))
        for j in range(5):
            g.obox((sx_ + c * (j * 22 - 40), sy_ + s_ * (j * 22 - 40), 12), (c, s_, 0), (-s_, c, 0), (0, 0, 1), 9, 8, 3, C_CONT[j % 4])
        g.obox((sx_ - c * L * 0.38, sy_ - s_ * L * 0.38, 15), (c, s_, 0), (-s_, c, 0), (0, 0, 1), 9.2, 9.2, 0.8, lin('#F0CF98'), lit=False)
    bpy.data.objects['ferry'].location = (-200.0, -650.0, 0.0)
    K.to_mesh('f_ships', g)


C_CONT = [lin('#7A5048'), lin('#5A6A72'), lin('#8A7A54'), lin('#5E6A56')]


def high(f, keep_city=False):
    """region scale: the local ground goes, the region's night land shows; the deck dims to a lit cloud field"""
    if not keep_city:
        hide('ground', 'city', 'city_windows', 'city_far', 'trees', 'lamps', 'bridges', 'harbour', 'hero_shells',
             'hero_windows', 'rooms', 'office', 'plant', 'pylons', 'wires', 'ferry', 'hills')   # the local ridge is a flat plate at region scale
    show('lights_elec')
    if not keep_city:
        show('lights_elec_c')          # R3-W3: our city as lights only where the built city is hidden
    for n in ('deck_top', 'deck_face'):
        K.TINT[n] = (0.62, lin('#C9925A'), 0.12)


def kf19(f):
    # lines 23-24: above: our coast under the deck's lit edge; the city's lights spill out from under it and through its breaks
    high(f, keep_city=True)
    hide('trees', 'lamps', 'ferry')


def town_lines(g, col, q, glow=1.0, cam=None, lens=None, px=4.5):
    """blue-white lines along the coast, the rivers and the railways between towns (the industrial grid)"""
    T = W._town_centres()
    Re = 6371000.0
    for n, (ax, ay, s_) in enumerate(T):
        best = sorted(T, key=lambda t: (t[0] - ax) ** 2 + (t[1] - ay) ** 2)[1:3]
        for (bx_, by_, s2) in best:
            L = math.hypot(bx_ - ax, by_ - ay)
            if L > 17000 or L < 1:
                continue
            ux, uy = (bx_ - ax) / L, (by_ - ay) / L
            if any(G.is_sea(ax + (bx_ - ax) * t, ay + (by_ - ay) * t) for t in (0.2, 0.35, 0.5, 0.65, 0.8)):
                continue                                  # no grid line across open water
            w = q * (1.0 + 0.8 * min(s_, s2))
            if cam is not None:
                # R3-W3: the line drawn px wide where it is (4.5 px: a glowing thread), not a fixed 260-600 m band
                # that reads as a white road near the lens
                w = px_w(cam, lens, ((ax + bx_) / 2, (ay + by_) / 2, 0.0), px * (0.8 + 0.4 * min(s_, s2))) / 2
            z = lambda x, y: -((x + 3000) ** 2 + (y - 2000) ** 2) / (2 * Re) + 4.0
            pa = (ax - uy * w, ay + ux * w); pb = (bx_ - uy * w, by_ + ux * w); pc = (bx_ + uy * w, by_ - ux * w); pd = (ax + uy * w, ay - ux * w)
            g.face([(pa[0], pa[1], z(*pa)), (pd[0], pd[1], z(*pd)), (pc[0], pc[1], z(*pc)), (pb[0], pb[1], z(*pb))], col, lit=False)


def kf20(f):
    # line 25a: the industrial grid: electric light along the coast, rivers and railways between the towns
    high(f)
    g = Geo()
    town_lines(g, lin('#DCEAFA'), 260.0, cam=f['cam'], lens=f['lens'])
    K.to_mesh('f_grid', g, haze=False)


def kf21(f):
    # line 25b: a cognitive revolution: honey grows inside each town and rises to its own small cloud: threads to the sky
    high(f, keep_city=True)            # R3-S3: the dive is at 1.1 km: the built city, not its region lights
    hide('trees', 'lamps', 'ferry')
    show('lights_tok')
    W.deck_thickness(0.6)
    g = Geo()
    town_lines(g, mix(lin('#DCEAFA'), lin('#2A2A31'), 0.55), 200.0, cam=f['cam'], lens=f['lens'], px=3.5)
    K.to_mesh('f_grid', g, haze=False)
    t = Geo()
    Re = 6371000.0
    cam, lens = f['cam'], f['lens']
    for n, (tx, ty, s_) in enumerate(W._town_centres()):
        if s_ < 0.75 or G.is_sea(tx, ty) or math.hypot(tx - cam[0], ty - cam[1]) > 90000:
            continue
        if G.CLOUD == 'hero' and math.hypot(tx + 1200.0, ty) < 4000.0:
            continue                      # our city's cloud is the hero cloud (no second thread and cloud over it)
        z0 = -((tx + 3000) ** 2 + (ty - 2000) ** 2) / (2 * Re) + 5
        top = z0 + 2600 + 1800 * s_
        honey_shaft(t, cam, lens, tx, ty, z0, top, px=2.2, col='#E8A94A')
        S.cumulus('f_tc%03d' % n, (tx, ty, top), 2600 * s_, 420 * s_, n, col_top='#F0C88A', col_base='#C98A4A', n=11)
    K.to_mesh('f_tthreads', t, haze=False)


def kf22(f):
    show('office_glow')
    K.TINT['city_windows'] = (0.55, lin('#38333A'), 0.25)
    # line 26: the rewind: the cloud lifts and breaks, the rain climbs back up, one thread stays on the 2017 building
    no_deck()
    g = Geo()
    for k in range(180):
        x = -2600 + 3200 * h01(k, 41); y = -1500 + 2700 * h01(k, 42)
        if h01(k, 43) < 0.4:
            continue
        r = 50 + 80 * h01(k, 44)
        g.sphere((x, y, 520 + 160 * h01(k, 46)), r, mix(lin('#8A7A88'), lin('#C8B8C2'), h01(k, 45)), nu=10, nv=5, sz=0.3)
    K.to_mesh('f_breakup', g)
    t = Geo()
    cam, lens = f['cam'], f['lens']
    for k, r in enumerate(W.ROOFS[::23]):
        x, y, z = r[0], r[1], r[2]
        if x < -2400 or math.hypot(x - cam[0], y - cam[1]) > 900:
            continue
        lift = 70 + 200 * h01(k, 47)
        z0 = z + lift
        ztop = z0 + 60 + 80 * h01(k, 48)
        honey_shaft(t, cam, lens, x, y, z0, ztop, px=2.5, col='#8A6A52')
        t.sphere((x, y, ztop + 4), px_w(cam, lens, (x, y, ztop), 5.0) / 2, lin('#FFE0B0'), nu=6, nv=4, lit=False)   # the head climbing
    wx = S.oxyz(2.9, 0, 0)[0]; wy = G.OFFICE_FACE_Y - 0.6
    honey_shaft(t, cam, lens, wx, wy, 9.4, 900.0, px=7.0, col='#F0B85A')
    t.sphere((wx, wy, 9.6), px_w(cam, lens, (wx, wy, 9.6), 16.0) / 2, lin('#FFF4E0'), nu=10, nv=6, lit=False)
    K.to_mesh('f_threads', t)


def kf23(f):
    show('office_glow')
    hide('lamps')
    K.TINT['city_windows'] = (0.55, lin('#38333A'), 0.25)
    # line 27: the 2017 building on its riverside lane; the last thread into its lit window
    no_deck()
    show('team_read')
    wx = S.oxyz(2.9, 0, 0)[0]
    g = Geo()
    honey_shaft(g, f['cam'], f['lens'], wx, G.OFFICE_FACE_Y - 0.7, 9.0, 160.0, px=6.0, col='#F0B85A', beads=6)
    g.sphere((wx, G.OFFICE_FACE_Y - 0.8, 9.0), 0.16, lin('#FFF4E0'), lit=False)
    # bikes at the door case, the sign plate
    for k in range(3):
        bx_ = G.OFFICE['x0'] + 13.2 + k * 0.9
        for dx in (-0.35, 0.35):
            g.rod((bx_ + dx, G.OFFICE_FACE_Y - 0.6, 0.35), (bx_ + dx, G.OFFICE_FACE_Y - 0.66, 0.35), 0.33, 0.33, lin('#2E2C30'), n=10, caps=False)
        g.rod((bx_ - 0.35, G.OFFICE_FACE_Y - 0.63, 0.35), (bx_ + 0.1, G.OFFICE_FACE_Y - 0.63, 0.85), 0.025, 0.025, lin('#6A3A34'), n=4)
        g.rod((bx_ + 0.1, G.OFFICE_FACE_Y - 0.63, 0.85), (bx_ + 0.35, G.OFFICE_FACE_Y - 0.63, 0.35), 0.025, 0.025, lin('#6A3A34'), n=4)
    K.to_mesh('f_lane', g)


def kf24(f):
    no_deck()
    show('team_read')
    pc = np.array(S.PAPER['pc'])
    up = np.array((-0.55, 0, 0.835)); right = np.array((0, 1.0, 0)); n = np.array((0.835, 0, 0.55))
    S.txt('f_title', 'Attention Is All You Need', 0.0138, tuple(pc + up * 0.105 + n * 0.003), tuple(right), tuple(up), font='times', col='#2A2420', must=True)
    g = Geo()
    for k in range(3):
        c = pc + up * (0.082 - k * 0.006) + n * 0.002
        g.face([c - right * 0.06, c + right * 0.06, c + right * 0.06 + up * 0.002, c - right * 0.06 + up * 0.002], lin('#8A847C'), lit=False)
    for col in (-1, 1):
        for k in range(26):
            c = pc + right * col * 0.047 + up * (0.055 - k * 0.0068) + n * 0.002
            g.face([c - right * 0.04, c + right * 0.04, c + right * 0.04 + up * 0.0025, c - right * 0.04 + up * 0.0025], lin('#A49E96'), lit=False)
    # his thumb on the title margin; a pencil mark beside the title (this matters)
    th = pc + up * 0.1 - right * 0.098 + n * 0.006
    g.rod(tuple(th - up * 0.03), tuple(th), 0.009, 0.0085, lin('#C9A088'), n=8)
    for k in range(3):
        m0 = pc + up * (0.112 - k * 0.003) + right * 0.088 + n * 0.003
        g.face([m0, m0 + right * 0.012, m0 + right * 0.012 + up * 0.0012, m0 + up * 0.0012], lin('#8A5A3A'), lit=False)
    K.to_mesh('f_body', g, haze=False)


def board_words(words, oy0, oz, em, ink='#3A2E26', prefix='f_bw', must=False, special=None):
    """a sentence written word by word on the board from oy0; returns {word index: (oy start, oy end)}"""
    bx = S.oxyz(0.062, 0, 0)[0]
    R = (0, 1, 0); U = (0, 0, 1)
    oy = oy0
    out = {}
    for k, wd in enumerate(words):
        col = special.get(k, ink) if special else ink
        ob = S.txt('%s%02d' % (prefix, k), wd, em, (bx, S.oxyz(0, oy, 0)[1], S.oxyz(0, 0, oz)[2]), R, U, font='hand', col=col, align='LEFT', must=must and k == 0)
        w = max(v[0] for v in ob.bound_box) - min(v[0] for v in ob.bound_box)
        out[k] = (oy, oy + w)
        oy += w + 0.42 * em
    return out


def board_point(oy, oz, dx=0.064):
    return (S.oxyz(dx, 0, 0)[0], S.oxyz(0, oy, 0)[1], S.oxyz(0, 0, oz)[2])


SENT = ['She', 'poured', 'coffee', 'into', 'her']


def board_text(stage):
    """the board at a stage: 'transl' (29), 'cup' (30), 'arch' (31), 'arcs' (32), 'born' (33); returns word spans"""
    spans = {}
    if stage in ('transl', 'cup'):
        board_words(['The cat sat on the mat.'], 1.3, 1.98, 0.15, prefix='f_t1')
        board_words(['Die Katze saß auf der Matte.'], 1.3, 1.76, 0.15, prefix='f_t2')
        s3 = board_words(['Le chat était assis sur le tapis.'], 1.3, 1.54, 0.15, prefix='f_t3')
        if stage == 'transl':
            spans = s3
    if stage == 'cup':
        spans = board_words(SENT + ['cup'], 1.3, 1.2, 0.15, must=True, special={5: '#8A5A14'})
        a, b = spans[5]
        g = Geo()
        p0 = board_point(a - 0.04, 1.11); p1 = board_point(b + 0.08, 1.11)
        g.face([p0, p1, (p1[0], p1[1], p1[2] + 0.012), (p0[0], p0[1], p0[2] + 0.012)], lin('#3A2E26'), lit=False)
        K.to_mesh('f_blank', g, haze=False)
    if stage in ('arch', 'arcs', 'born'):
        g = Geo()
        ink = lin('#3A2E26')
        for sx in (1.5, 2.55):
            for k in range(6):
                zc = 1.0 + k * 0.16
                for (p, q) in (((sx - 0.3, zc), (sx + 0.3, zc)), ((sx - 0.3, zc + 0.12), (sx + 0.3, zc + 0.12)), ((sx - 0.3, zc), (sx - 0.3, zc + 0.12)), ((sx + 0.3, zc), (sx + 0.3, zc + 0.12))):
                    g.rod(board_point(p[0], p[1]), board_point(q[0], q[1]), 0.008, 0.008, ink, n=4, lit=False, caps=False)
        # the attention motif, drawn first, at the centre between the stacks: dots and the arcs between them
        mc = 2.025
        dots = [(mc - 0.18 + 0.09 * j, 1.62) for j in range(5)]
        for (py, pz) in dots:
            g.sphere(board_point(py, pz, 0.066), 0.022, lin('#B9772A'), nu=8, nv=5, lit=False)
        for j in range(4):
            a_, b_ = dots[j], dots[4]
            prev = None
            for t in np.linspace(0, 1, 12):
                p = board_point(a_[0] + (b_[0] - a_[0]) * t, 1.65 + (0.07 + 0.03 * j) * math.sin(math.pi * t), 0.066)
                if prev:
                    g.rod(prev, p, 0.007, 0.007, lin('#B9772A'), n=4, lit=False, caps=False)
                prev = p
        # arrows from stack to stack through the motif
        g.rod(board_point(1.82, 1.4), board_point(2.22, 1.4), 0.009, 0.009, ink, n=4, lit=False, caps=False)
        g.rod(board_point(2.22, 1.4), board_point(2.17, 1.43), 0.009, 0.009, ink, n=4, lit=False, caps=False)
        g.rod(board_point(2.22, 1.4), board_point(2.17, 1.37), 0.009, 0.009, ink, n=4, lit=False, caps=False)
        K.to_mesh('f_arch', g, haze=False)
    if stage in ('arcs', 'born'):
        spans = board_words(SENT + ['cup'], 3.0, 1.22, 0.135, must=(stage == 'arcs'), special={5: '#8A5A14'}, prefix='f_sw')
        g = Geo()
        em = 0.135
        cup = spans[5]; cupc = (cup[0] + cup[1]) / 2
        top = 1.22 + 0.62 * em
        # arcs from the tops of "coffee" and "poured" (thick) and "her" (medium) down onto "cup"
        for (wi, hgt, w) in ((2, 0.34, 0.016), (1, 0.42, 0.016), (4, 0.2, 0.010)):
            a_ = spans[wi]; sy_ = (a_[0] + a_[1]) / 2
            prev = None
            for t in np.linspace(0, 1, 28):
                p = board_point(sy_ + (cupc - sy_) * t, top + hgt * math.sin(math.pi * t), 0.066)
                if prev:
                    g.rod(prev, p, w, w, lin('#B9772A' if stage == 'arcs' else '#E8A94A'), n=4, lit=False, caps=False)
                prev = p
        # the callout ellipse, clear of every glyph by 0.6 em
        y0e, y1e = spans[0][0] - 0.6 * em - 0.08, cup[1] + 0.6 * em + 0.08
        cy0 = (y0e + y1e) / 2; ry = (y1e - y0e) / 2 + 0.1; cz0 = 1.22 + 0.25; rz = 0.62
        pts = [(cy0 + ry * math.cos(a), cz0 + rz * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 72)]
        for p, q in zip(pts[:-1], pts[1:]):
            g.rod(board_point(p[0], p[1]), board_point(q[0], q[1]), 0.007, 0.007, lin('#3A2E26'), n=4, lit=False, caps=False)
        K.to_mesh('f_arcs', g, haze=False)
        ARC_END['p'] = board_point(cupc, top + 0.02, 0.075)
    return spans


ARC_END = {}


def team(g, specs):
    import people as Pp
    for (who, oxy, yaw, pose, arms, kw) in specs:
        Pp.figure(g, who, S.oxyz(oxy[0], oxy[1], 0), yaw, pose, arms, **kw)


def kf25(f):
    no_deck()
    import people as Pp
    g = Geo()
    # B writes the third translation, her back three-quarter to us; A reads at the table; C with chin on hand
    spans = board_text('transl')
    a, b = spans[0]
    tgt = board_point(b + 0.01, 1.57, 0.07)           # the marker's tip at the full stop of the third line
    pos = S.oxyz(0.6, b + 0.45, 0)
    arms = Pp.reach('B', pos, math.pi * 1.03, tgt, side='r')
    team(g, [('B', (0.6, b + 0.45), math.pi * 1.03, 'standing', arms, dict(head_turn=-0.5)),
             ('A', (4.1, 5.55), -math.pi / 2 - 0.3, 'seated', 'paper', dict(head_tilt=-0.4)),
             ('Cc', (2.5, 5.75), -math.pi / 2, 'seated', 'chin', dict(head_tilt=-0.45))])
    K.to_mesh('f_team', g, haze=False)


def kf26(f):
    no_deck()
    import people as Pp
    g = Geo()
    spans = board_text('cup')
    a, b = spans[5]
    tgt = board_point(b - 0.02, 1.16, 0.07)          # the marker's tip on the "p" of "cup"
    pos = S.oxyz(0.6, b + 0.45, 0)
    arms = Pp.reach('B', pos, math.pi * 1.03, tgt, side='r')
    team(g, [('B', (0.6, b + 0.45), math.pi * 1.03, 'standing', arms, dict(head_turn=-0.65)),
             ('A', (1.7, 5.0), math.pi * 1.15, 'standing', 'arms_crossed', {}),
             ('Cc', (3.0, 4.0), math.pi * 0.98, 'seated', 'laptop', {})])
    K.to_mesh('f_team', g, haze=False)
    g = Geo()
    o = S.oxyz(1.55, 4.62, 0.75)
    g.rod(o, (o[0], o[1], o[2] + 0.1), 0.045, 0.045, lin('#E8E2D6'), n=12)
    K.to_mesh('f_mug', g, haze=False)


def kf27(f):
    no_deck()
    import people as Pp
    g = Geo()
    board_text('arch')
    tgt = board_point(2.86, 1.82, 0.07)                 # she draws the second stack's top block, standing to its right
    pos = S.oxyz(0.62, 3.35, 0)
    arms = Pp.reach('B', pos, math.pi * 0.98, tgt, side='r')
    team(g, [('B', (0.62, 3.35), math.pi * 0.98, 'standing', arms, {}),
             ('A', (1.45, 4.5), math.pi * 1.12, 'standing', 'point', {}),
             ('Cc', (3.0, 4.2), math.pi * 0.98, 'seated', 'laptop', {})])
    K.to_mesh('f_team', g, haze=False)


def kf28(f):
    no_deck()
    import people as Pp
    g = Geo()
    board_text('arcs')
    tgt = ARC_END['p']                                  # her marker finishing the last arc at "cup"
    pos = S.oxyz(0.62, (S.oxyz(0, 0, 0)[1] and 0) + 4.55, 0)
    arms = Pp.reach('B', pos, math.pi * 1.06, tgt, side='r')
    team(g, [('B', (0.62, 4.55), math.pi * 1.06, 'standing', arms, dict(head_turn=0.1)),
             ('A', (2.1, 5.2), math.pi * 1.15, 'standing', 'arms_crossed', {})])
    K.to_mesh('f_team', g, haze=False)


def kf29(f):
    no_deck()
    show('team_born')
    board_text('arcs')
    for ob in bpy.data.objects:
        if ob.name.startswith('f_sw'):
            ob['must'] = False
    # the board glows honey; text from the lane comes in through the two windows and arcs over the team into the stacks
    bx = S.oxyz(0.05, 0, 0)[0]
    g = Geo()
    y0, y1 = S.oxyz(0, 1.1, 0)[1], S.oxyz(0, 5.3, 0)[1]
    z0, z1 = S.oxyz(0, 0, 0.85)[2], S.oxyz(0, 0, 2.15)[2]
    wx = S.oxyz(0.012, 0, 0)[0]
    # R3 (KF29): the glow as 28 fine steps from the night wall's own value (outermost) to honey, eased (t^2), so it
    # reads as light on the wall, not six stepped picture frames
    nstep = 28
    for k in range(nstep):
        t = k / (nstep - 1.0)
        e = 0.06 + (1.0 - t) * 0.62
        g.face([(wx + k * 0.0004, y0 - e, z0 - e), (wx + k * 0.0004, y1 + e, z0 - e), (wx + k * 0.0004, y1 + e, z1 + e), (wx + k * 0.0004, y0 - e, z1 + e)],
               mix(lin('#3A3A4E'), lin('#F0C27A'), t * t), lit=False)
    K.to_mesh('f_glow', g, haze=False)
    words = ['the', 'river', 'of', 'news', 'Katze', 'said', 'merci', 'and', 'tapis', 'went', 'home', 'λόγος', 'rain', 'we', 'letters',
             'years', 'mat', 'chat', 'was', 'Haus', 'if', 'today', 'sur', 'night', 'read', 'una', 'story', 'bridge', 'notes', 'city']
    words[11] = 'logos'
    cam = f['cam']
    for k, wd in enumerate(words):
        stream = k % 2
        wxs = (2.9, 6.5)[stream]
        src = np.array(S.oxyz(wxs, 0.2, 1.7)); dst = np.array(S.oxyz(0.07, (1.5, 2.55)[stream], 1.02 + 0.05 * (k % 3)))
        t = ((k // 2) + 0.5) / (len(words) / 2)
        p = src + (dst - src) * t + np.array([0, 0, 1.0]) * 0.95 * math.sin(math.pi * t) + np.array([0, 0.25 * math.sin(k), 0])
        p[2] = max(p[2], S.oxyz(0, 0, 2.2)[2] * (1 if 0.15 < t < 0.85 else 0))
        em = 0.075 + 0.05 * (1 - t)
        r, u = K.facing(tuple(p), cam)
        S.txt('f_w%02d' % k, wd, em, tuple(p), r, u, col='#F3E6C8')


def kf30(f):
    show('office_glow')
    hide('lamps')
    K.TINT['city_windows'] = (0.55, lin('#38333A'), 0.25)
    # line 34: outside, the drawing rises off the building as motes and gathers into a newborn cloud; down the lane,
    # today's lit window where a thread from that cloud lands on a chat screen
    no_deck()
    cam, lens = f['cam'], f['lens']
    g = Geo()
    wx, wy = S.oxyz(2.9, 0, 0)[0], G.OFFICE_FACE_Y
    cloud_c = (wx - 150.0, wy + 85.0, 160.0)
    for k in range(200):
        t = h01(k, 51)
        z = 9.5 + (cloud_c[2] - 30 - 9.5) * t ** 1.1
        x = wx + (cloud_c[0] - wx) * t ** 1.4 + 6 * math.sin(k * 1.7) * t
        y = wy - 2 + (cloud_c[1] - wy) * t ** 1.6 + 10 * (h01(k, 52) - 0.5) * t
        s_ = 0.2 + 1.5 * t
        g.sphere((x, y, z), s_, mix(lin('#E8A94A'), lin('#FFF4E0'), h01(k, 53)), nu=6, nv=4, lit=False)
    # the two-stack glyph rides up inside the motes into the cloud's core
    for (gx, gz) in ((-9.0, 120.0), (9.0, 120.0)):
        for j in range(5):
            c = np.array(cloud_c) + np.array([gx * 0.6, -18.0, gz - cloud_c[2] + j * 7.0])
            g.box(c[0] - 6, c[0] + 6, c[1] - 0.4, c[1] + 0.4, c[2], c[2] + 5, lin('#FFE6B0'), lit=False)
    K.to_mesh('f_motes', g)
    S.cumulus('f_seed', cloud_c, 120, 55, 7, n=20, col_top='#F0DCC8', col_base='#B89878')
    # today's window down the lane: a modern flat with a figure at a laptop; the thread from the newborn cloud lands there
    t = Geo()
    mx = -1500.0; my = G.bank_line(mx, -1) + 0.2
    t.face([(mx + 4.5, my, 4.0), (mx - 4.5, my, 4.0), (mx - 4.5, my, 8.0), (mx + 4.5, my, 8.0)], lin('#FFE2B0'), lit=False)
    t.face([(mx + 1.4, my + 0.05, 5.0), (mx - 1.4, my + 0.05, 5.0), (mx - 1.4, my + 0.05, 7.0), (mx + 1.4, my + 0.05, 7.0)], lin('#D8E8F6'), lit=False)
    for k in range(3):
        bw = 0.5 + 0.25 * (k % 2)
        bw = 1.1 + 0.5 * (k % 2)
        x0b = mx + 1.15 - (0.9 if k % 2 else 0.0)
        t.face([(x0b, my + 0.1, 6.5 - k * 0.5), (x0b - bw, my + 0.1, 6.5 - k * 0.5), (x0b - bw, my + 0.1, 6.8 - k * 0.5), (x0b, my + 0.1, 6.8 - k * 0.5)],
               lin('#8AA6C8') if k % 2 else lin('#E8A94A'), lit=False)
    honey_shaft(t, cam, lens, mx, my + 1.0, 8.0, cloud_c[2] - 30, px=5.0, beads=5)
    K.to_mesh('f_today', t)


def kf31(f):
    show('office_glow')
    hide('wires', 'pylons')
    K.TINT['city_windows'] = (0.55, lin('#38333A'), 0.25)
    # line 35: one ability grew into another: the newborn cloud's first thread falls back into the lane (the next word);
    # then a second kind of flow branches out of it toward the rest of the city
    no_deck()
    cam, lens = f['cam'], f['lens']
    c = (-1360.0, 40.0, 230.0)
    S.cumulus('f_seed', c, 260, 110, 9, n=30, col_top='#F0DCC8', col_base='#A88A80')
    g = Geo()
    wx = S.oxyz(2.9, 0, 0)[0]
    honey_shaft(g, cam, lens, wx, G.OFFICE_FACE_Y - 0.7, 9.4, c[2] - 10, px=4.0, beads=4)
    # the branching flow: one trunk out of the cloud's east side that forks, each branch landing on its own roof
    trunk0 = np.array((-1250.0, 30.0, 215.0)); trunk1 = np.array((-1200.0, 10.0, 150.0))
    thick_line(g, cam, lens, [tuple(trunk0 + (trunk1 - trunk0) * t + np.array((0, 0, 25 * math.sin(math.pi * t)))) for t in np.linspace(0, 1, 9)], 6.0, '#F0B85A')
    picks = [(-1520.0, 240.0), (-1170.0, 270.0), (-1380.0, 390.0), (-1260.0, 160.0), (-1650.0, 420.0)]   # all north of the first thread: no crossing
    targets = [min(W.ROOFS, key=lambda r: (r[0] - px_) ** 2 + (r[1] - py_) ** 2) for (px_, py_) in picks]
    for k, (x, y, z, d_, a_) in enumerate(targets):
        end = np.array((x, y, z + 0.5))
        pts = [tuple(trunk1 + (end - trunk1) * t + np.array((0, 0, 25 * math.sin(math.pi * t) * (1 - t)))) for t in np.linspace(0, 1, 12)]
        thick_line(g, cam, lens, pts, 3.5, '#F0B85A')
        for t in (0.3, 0.6):
            q = trunk1 + (end - trunk1) * t + np.array((0, 0, 25 * math.sin(math.pi * t) * (1 - t)))
            g.sphere(tuple(q), px_w(cam, lens, tuple(q), 7.0) / 2, lin('#FFE9C0'), nu=6, nv=4, lit=False)
        g.sphere((x, y, z + 0.6), px_w(cam, lens, (x, y, z), 9.0) / 2, lin('#FFF0C8'), nu=8, nv=5, lit=False)
    K.to_mesh('f_flows', g)


def kf32(f):
    # line 36: agentic systems doing jobs: at the harbour, where threads land, multi-step work runs on its own
    cam, lens = f['cam'], f['lens']
    roofs = [r for r in W.ROOFS if math.hypot(r[0] + 150, r[1] + 250) < 700]
    S.rain(cam, lens, roofs, k_beads=0, wmin=1.4, keep=0.0, near_r=10.0, keep_far=0.03)
    g = Geo()
    # crane 2 (y -230) lifts a container toward a truck on the quay road
    cy_ = -320.0
    g.rod((30.0, cy_, 40.0), (30.0, cy_, 14.0), 0.15, 0.15, lin('#3A3438'), n=4)
    g.box(24.0, 36.0, cy_ - 1.3, cy_ + 1.3, 11.4, 14.0, C_CONT[0])
    ky, kx = -326.0, 30.0
    g.box(kx - 1.4, kx + 1.4, ky - 10, ky - 6, 2.5, 5.6, lin('#5A6A80'))       # the truck's cab
    g.box(kx - 1.3, kx + 1.3, ky - 6, ky + 7, 2.5, 3.6, lin('#3A3A40'))    # its trailer, waiting under the box
    # the second truck leaving through the open gate with its container
    g.box(-60.0, -57.2, -480.0, -474.0, 2.5, 5.6, lin('#5A6A80'))
    g.box(-60.0, -57.2, -494.0, -480.0, 2.5, 6.2, C_CONT[2])
    g.box(-80.0, -66.0, -472.0, -471.4, 2.5, 4.5, lin('#8A8A92'))              # the gate, swung open
    # the train on the harbour line, its locomotive's lamps lit, pulling out west
    for k in range(7):
        x0t = -100.0 - k * 17.0
        g.box(x0t - 7.5, x0t + 7.5, -455.0, -452.0, 2.5, 5.4, C_CONT[k % 4] if k else lin('#8A3A34'))
    g.box(-108.0, -106.0, -454.0, -453.0, 4.0, 4.8, lin('#FFF0C8'), lit=False)
    # the port office's screen in its lit corner window: a checklist stepping through on its own
    px0, px1, py0, py1, ph = G.PORT_OFFICE
    sx_ = px1 + 0.08
    g.face([(sx_, py0 + 6, 10.0), (sx_, py0 + 12, 10.0), (sx_, py0 + 12, 14.0), (sx_, py0 + 6, 14.0)], lin('#203040'), lit=False)
    for j in range(4):
        z = 13.4 - j * 0.9
        g.face([(sx_ + 0.02, py0 + 6.6, z), (sx_ + 0.02, py0 + 7.2, z), (sx_ + 0.02, py0 + 7.2, z + 0.5), (sx_ + 0.02, py0 + 6.6, z + 0.5)], lin('#E8A94A') if j < 3 else lin('#5A6A80'), lit=False)
        g.face([(sx_ + 0.02, py0 + 7.6, z + 0.1), (sx_ + 0.02, py0 + 11.2, z + 0.1), (sx_ + 0.02, py0 + 11.2, z + 0.35), (sx_ + 0.02, py0 + 7.6, z + 0.35)], lin('#C8D4E0'), lit=False)
    # each workplace fed by its own thread from the cloud, its landing glowing
    for (x, y, z) in ((30.0, cy_, 42.5), (kx, ky - 8, 5.7), (-58.6, -477.0, 5.7), (-100.0, -453.5, 5.5), ((px0 + px1) / 2, (py0 + py1) / 2, ph + 0.3)):
        honey_shaft(g, cam, lens, x, y, z, under_z(x, y), px=5.0, beads=3)
        g.sphere((x, y, z + 0.4), px_w(cam, lens, (x, y, z), 12.0) / 2, lin('#FFF0C8'), nu=8, nv=5, lit=False)
    K.to_mesh('f_jobs', g)


def kf33(f):
    show('office_glow')
    # line 37: from 2017 to today: up the river from the mouth: today's towers and her block near, the old town far
    S.rain(f['cam'], f['lens'], [r for r in W.ROOFS if r[0] > -900], k_beads=0, wmin=3.0, reach=1600.0, keep=0.3, near_r=250.0, keep_far=0.05)
    g = Geo()
    wx = S.oxyz(2.9, 0, 0)[0]
    honey_shaft(g, f['cam'], f['lens'], wx, G.OFFICE_FACE_Y - 0.7, 9.4, under_z(wx, G.OFFICE_FACE_Y), px=4.0, col='#F0B85A')
    g.face([(G.OFFICE['x0'] + 5, G.OFFICE_FACE_Y - 0.1, 7.9), (G.OFFICE['x0'] + 12, G.OFFICE_FACE_Y - 0.1, 7.9), (G.OFFICE['x0'] + 12, G.OFFICE_FACE_Y - 0.1, 9.4), (G.OFFICE['x0'] + 5, G.OFFICE_FACE_Y - 0.1, 9.4)], lin('#FFE2A8'), lit=False)
    K.to_mesh('f_2017', g)


def kf34(f):
    show('people_end')
    S.rain(f['cam'], f['lens'], [r for r in W.ROOFS if math.hypot(r[0], r[1] - 60) < 500] + [HER_ROOF], k_beads=2, wmin=3.0)
    xc = G.ROOMS['R2']
    opening_text('f_son', 'Bus 12\nat 7:40.', xc - 0.55, 21.55, 0.16)


def kf35(f):
    show('people_end')
    S.rain(f['cam'], f['lens'], [r for r in W.ROOFS if math.hypot(r[0], r[1] - 60) < 500] + [HER_ROOF], k_beads=2, wmin=3.0)
    # one word, typed and sent: her question to the next film
    opening_text('f_msg', 'river', G.ROOMS['R1'] - 0.3, 22.05, 0.24)


def kf36(f):
    # line 40: "river" rises over the river from her window, the question left open
    show('people_end')
    S.rain(f['cam'], f['lens'], [r for r in W.ROOFS if math.hypot(r[0], r[1] - 60) < 600] + [HER_ROOF], k_beads=0, wmin=2.0, honey=0.6, keep=0.12, near_r=150.0, keep_far=0.03)
    # R3 (S7's camera, 50 m off her block): the word over the water in frame, 10 deg right of centre, rising toward her
    # window (round 2's place, (6, 2, 10.5), now lay behind the lens: em 3,439 px)
    p = (9.0, 22.0, 2.4)        # low over the water (its ring on the water, 4.5:1); against the facade it read at 1.7:1
    S.txt('f_river', 'river', 1.1, p, *K.facing(p, f['cam']), must=True)
    g = Geo()
    for t in np.linspace(0.1, 0.85, 7):
        q = (0.0 + 4.0 * t, 55.0 - 37.0 * t, 22.3 + (p[2] + 2.0 - 22.3) * t)
        g.sphere(q, 0.15 + 0.2 * t, lin('#F3E6C8'), nu=6, nv=4, lit=False)
    K.to_mesh('f_trail', g, haze=False)


# ------------------------------------------------------------------ the list (time, line, idea, camera)
UNDER = ('#9A8A96', 3200.0)     # haze under the deck at dusk (round 2: lighter, so far cloud bases recede, not darken)
SEA = ('#8E86A0', 7000.0)

FRAMES = [
    dict(id=1, t='0:01.2', line='1', fn=kf01, cam=room_cam(0.0, 4.6, 38, 22.15), tgt=(-1.0, 56.4, 21.15), lens=35, haze=UNDER),
    dict(id=2, t='0:04.6', line='2', fn=kf02, cam=(45.0, 14.0, 32.0), tgt=aim((45.0, 14.0, 32.0), 298, -1), lens=24, haze=UNDER),
    dict(id=3, t='0:07.6', line='3', fn=kf03, cam=(205.0, -55.0, 238.0), tgt=(46.0, 24.0, 276.0), lens=35, haze=UNDER),
    dict(id=4, t='0:11.6', line='4', fn=kf04, cam=(1100.0, -2300.0, 90.0), tgt=aim((1100.0, -2300.0, 90.0), 322, 12), lens=24, haze=SEA, clip=(1, 90000)),
    dict(id=5, t='0:13.6', line='5', fn=kf05, cam=(1500.0, -3300.0, 75.0), tgt=aim((1500.0, -3300.0, 75.0), 316, 7), lens=50, haze=SEA, clip=(1, 90000)),
    dict(id=6, t='0:21.0', line='6-7', fn=kf06, cam=(1500.0, -200.0, 90.0), tgt=aim((1500.0, -200.0, 90.0), 284, 9), lens=35, haze=SEA, clip=(1, 90000)),
    dict(id=7, t='0:25.9', line='8', fn=kf07, cam=(2300.0, -2300.0, 560.0), tgt=aim((2300.0, -2300.0, 560.0), 312, 4), lens=24, haze=SEA, clip=(1, 90000)),
    dict(id=8, t='0:33.0', line='9-10', fn=kf08, cam=(2700.0, -1400.0, 700.0), tgt=(60.0, 610.0, 700.0), lens=40, haze=SEA, clip=(1, 90000)),
    dict(id=9, t='0:37.4', line='11', fn=kf09, cam=(300.0, -700.0, 520.0), tgt=aim((300.0, -700.0, 520.0), 332, 10), lens=28, haze=SEA, clip=(1, 90000)),
    dict(id=10, t='0:41.2', line='12-13', fn=kf10, cam=(40.0, 20.0, 38.0), tgt=aim((40.0, 20.0, 38.0), 312, -6), lens=28, haze=UNDER),
    dict(id=11, t='0:44.3', line='14', fn=kf11, cam=room_cam(0.0, 3.6, 30, 22.1), tgt=(-0.4, 56.6, 21.2), lens=40, haze=UNDER),
    dict(id=12, t='0:46.3', line='15', fn=kf12, cam=room_cam(-4.5, 4.2, 40, 21.9), tgt=(-4.9, 56.0, 21.3), lens=40, haze=UNDER),
    dict(id=13, t='0:48.3', line='16', fn=kf13, cam=room_cam(-9.0, 4.2, 36, 21.0), tgt=(-9.0, 55.5, 21.55), lens=38, haze=UNDER),
    dict(id=14, t='0:50.9', line='17', fn=kf14, cam=room_cam(-13.5, 2.2, 30, 22.2), tgt=(-13.75, 56.6, 21.05), lens=35, haze=UNDER),
    dict(id=15, t='0:55.0', line='18-19', fn=kf15, cam=(32.0, -12.0, 44.0), tgt=aim((32.0, -12.0, 44.0), 310, -4), lens=26, haze=UNDER),
    dict(id=16, t='0:58.6', line='20-21', fn=kf16, cam=(150.0, -100.0, 120.0), tgt=aim((150.0, -100.0, 120.0), 305, -6), lens=24, haze=UNDER),
    dict(id=17, t='1:04.0', line='22', fn=kf17, cam=(520.0, -1150.0, 30.0), tgt=aim((520.0, -1150.0, 30.0), 312, 4), lens=28, haze=SEA, clip=(1, 90000)),
    dict(id=18, t='1:10.0', line='23', fn=kf18, cam=(1100.0, -2100.0, 330.0), tgt=aim((1100.0, -2100.0, 330.0), 322, 4), lens=26, haze=SEA, clip=(2, 200000)),
    dict(id=19, t='1:13.4', line='23-24', fn=kf19, cam=(5200.0, -7600.0, 4800.0), tgt=(-600.0, 1200.0, 0.0), lens=24, haze=('#8C8098', 60000.0), clip=(20, 900000), dip=2.0),
    dict(id=20, t='1:16.8', line='25 (industrial)', fn=kf20, cam=(16000.0, -42000.0, 25000.0), tgt=(-20000.0, 12000.0, -4000.0), lens=20, haze=('#3A3A50', 400000.0), clip=(50, 2000000), dip=5.0),
    dict(id=21, t='1:20.4', line='25 (cognitive)', fn=kf21, cam=(5000.0, -15000.0, 6000.0), tgt=(-12000.0, -1500.0, 0.0), lens=20, haze=('#3A3A50', 200000.0), clip=(20, 2000000), dip=3.0),
    dict(id=22, t='1:25.2', line='26', fn=kf22, cam=(-1050.0, -215.0, 120.0), tgt=aim((-1050.0, -215.0, 120.0), 298, -9), lens=30, haze=('#8E92AC', 3000.0), cool=1.0),
    dict(id=23, t='1:27.8', line='27', fn=kf23, cam=(-1336.0, -22.5, 8.8), tgt=aim((-1336.0, -22.5, 8.8), 306, 1.0), lens=50, haze=('#8E92AC', 1500.0), cool=1.0),
    dict(id=24, t='1:30.6', line='28', fn=kf24, cam=None, lens=85, haze=('#8E92AC', 5000.0), cool=1.0, room=((6.78, 0.82, 1.2), 'paper')),
    dict(id=25, t='1:35.0', line='29', fn=kf25, cam=None, lens=30, haze=('#8E92AC', 5000.0), cool=1.0, room=((6.4, 2.0, 1.55), (0.06, 3.6, 1.5))),
    dict(id=26, t='1:40.0', line='30', fn=kf26, cam=None, lens=35, haze=('#8E92AC', 5000.0), cool=1.0, room=((3.6, 0.9, 1.55), (0.03, 2.7, 1.35))),
    dict(id=27, t='1:44.4', line='31', fn=kf27, cam=None, lens=30, haze=('#8E92AC', 5000.0), cool=1.0, room=((4.0, 0.9, 1.6), (0.03, 2.4, 1.4))),
    dict(id=28, t='1:49.0', line='32', fn=kf28, cam=None, lens=45, haze=('#8E92AC', 5000.0), cool=1.0, room=((4.9, 1.2, 1.55), (0.06, 3.85, 1.42))),
    dict(id=29, t='1:54.0', line='33', fn=kf29, cam=None, lens=24, haze=('#8E92AC', 5000.0), cool=1.0, room=((7.6, 3.4, 1.7), (0.3, 3.4, 1.55))),
    dict(id=30, t='1:58.4', line='34', fn=kf30, cam=(-1316.0, -13.0, 5.0), tgt=aim((-1316.0, -13.0, 5.0), 276, 15), lens=18, haze=('#8E92AC', 2500.0), cool=0.6),
    dict(id=31, t='2:02.6', line='35', fn=kf31, cam=(-760.0, -170.0, 110.0), tgt=aim((-760.0, -170.0, 110.0), 294, 8), lens=24, haze=('#8E8AA6', 2600.0), cool=0.3),
    dict(id=32, t='2:06.9', line='36', fn=kf32, cam=(70.0, -540.0, 44.0), tgt=aim((70.0, -540.0, 44.0), 322, -7), lens=24, haze=UNDER),
    dict(id=33, t='2:10.6', line='37', fn=kf33, cam=(210.0, -150.0, 40.0), tgt=aim((210.0, -150.0, 40.0), 300, -1), lens=32, haze=UNDER),
    dict(id=34, t='2:15.6', line='38', fn=kf34, cam=room_cam(-4.5, 2.6, 34, 21.85), tgt=(-5.0, 57.0, 20.75), lens=30, haze=UNDER),
    dict(id=35, t='2:17.4', line='39', fn=kf35, cam=room_cam(0.0, 3.0, 26, 22.55), tgt=(0.2, 56.6, 21.3), lens=40, haze=UNDER),
    dict(id=36, t='2:22.0', line='40', fn=kf36, cam=(20.0, -50.0, 5.0), tgt=aim((20.0, -50.0, 5.0), 334, 9), lens=28, haze=UNDER),
]


def resolve(f):
    if f.get('room'):
        cpos, aim = f['room']
        f['cam'] = S.oxyz(*cpos)
        if aim == 'paper':
            f['tgt'] = tuple(np.array(S.PAPER['pc']) + np.array((-0.55, 0, 0.835)) * 0.03)
        else:
            f['tgt'] = S.oxyz(*aim)
    return f
