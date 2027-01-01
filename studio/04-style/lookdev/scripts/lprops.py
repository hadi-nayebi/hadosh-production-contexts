"""Props and set pieces for the people tests (rounded, soft, hand-made shapes; pre-lit like the people):
laptop, phone, page (printed), marker, dish, table, chair, desk, armchair, floor lamp, pendant, whiteboard, walls."""
import math
import os
import numpy as np
import lsdf as SD
import lshade as SH

LOOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEX = os.path.join(LOOK, 'bake', 'tex')
os.makedirs(TEX, exist_ok=True)


def sdf_part(name, f, lo, hi, vox, col, kind='prop', R=None, o=None, cell=None):
    G = SD.Grid(lo, hi, vox)
    V, T = SD.mesh_from(G, f(G.X, G.Y, G.Z))
    xf = (o, R) if R is not None else None
    return SH.add_part(name, V, T, SH.lin3(col) if isinstance(col, str) else col, kind, xform=xf, cell=cell)


def quad(name, c, u, v, w, h, col, kind='prop', image=None, nu=24, nv=24, bend=0.0, face=None):
    """a subdivided rectangle centred at c spanned by unit vectors u (width w) and v (height h); optional bend
    (sag along the normal, m) for pages; uv for an image. The front is u x v; `face` (a point) turns the front toward
    it (v1 bug: walls and the board faced away from the room, so they took no lamp light and the board's print was
    seen from behind, mirrored). When the front is turned, u is mirrored in the UVs so print reads from the front.
    The pre-light treats quads as two-sided (normals turned to the camera)."""
    c = np.asarray(c, float); u = np.asarray(u, float); v = np.asarray(v, float)
    n = np.cross(u, v)
    flip = face is not None and float(np.dot(np.asarray(face, float) - c, n)) < 0.0
    V, UV = [], []
    for j in range(nv + 1):
        for i in range(nu + 1):
            a, b = i / nu, j / nv
            p = c + u * (a - 0.5) * w + v * (b - 0.5) * h + n * bend * (1 - (2 * a - 1) ** 2)
            V.append(p); UV.append(((1.0 - a) if flip else a, b))
    T = []
    for j in range(nv):
        for i in range(nu):
            k = j * (nu + 1) + i
            T += [(k, k + 1, k + nu + 2), (k, k + nu + 2, k + nu + 1)]
    T = np.array(T, np.int32)
    if flip:
        T = T[:, ::-1].copy()
    ob = SH.add_part(name, np.array(V, np.float32), T, SH.lin3(col) if isinstance(col, str) else col,
                     kind, uv=np.array(UV, np.float32), image=image)
    SH.PARTS[-1]['twosided'] = True
    return ob


def frame_from(y, z):
    y = np.asarray(y, float); y /= np.linalg.norm(y)
    z = np.asarray(z, float); z = z - y * (z @ y); z /= np.linalg.norm(z)
    return np.stack([np.cross(y, z), y, z], axis=1)


def phone(name, o, R, screen=True, screen_col='#BFD6F4'):
    """phone: 72 x 150 x 8 mm, local y long axis, z the screen normal; origin at its centre"""
    sdf_part(name, lambda X, Y, Z: SD.rbox(X, Y, Z, (0, 0, 0), (0.036, 0.075, 0.0042), 0.004),
             (-0.045, -0.085, -0.01), (0.045, 0.085, 0.01), 0.0012, '#2A2A34', R=R, o=o)
    if screen:
        R = np.asarray(R); o = np.asarray(o)
        quad(name + '_scr', o + R @ np.array([0, 0, 0.0047]), R[:, 0], R[:, 1], 0.064, 0.138,
             SH.lin3(screen_col) * 1.6, 'screen', nu=2, nv=2)


def laptop(name, o, yaw, open_deg=105, screen_col='#C6D8F2', base_col='#8E8E9A'):
    """base on a desk at o (centre of the base's top), facing +y rotated by yaw; the lid hinged at the back"""
    Ry = SD.rot((0, 0, 1), yaw)
    sdf_part(name + '_base', lambda X, Y, Z: SD.rbox(X, Y, Z, (0, 0, -0.008), (0.16, 0.11, 0.008), 0.006),
             (-0.18, -0.13, -0.03), (0.18, 0.13, 0.01), 0.002, base_col, R=Ry, o=np.asarray(o))
    hinge = np.asarray(o) + Ry @ np.array([0.0, 0.105, 0.0])          # the hinge at the far edge (away from the user)
    Rl = Ry @ SD.rot((1, 0, 0), -(open_deg - 90))
    # lid: local z is its back; the screen faces -y of the lid frame... build in a frame where the lid stands on y=0
    sdf_part(name + '_lid', lambda X, Y, Z: SD.rbox(X, Y, Z, (0, 0.005, 0.105), (0.16, 0.005, 0.105), 0.006),
             (-0.18, -0.03, -0.01), (0.18, 0.02, 0.23), 0.002, base_col, R=Rl, o=hinge)
    c = hinge + Rl @ np.array([0.0, -0.0012, 0.108])
    quad(name + '_scr', c, Rl[:, 0], Rl[:, 2], 0.29, 0.18, SH.lin3(screen_col) * 1.5, 'screen', nu=2, nv=2)
    return hinge, Rl


def page_texture(kind='letter'):
    from PIL import Image, ImageDraw, ImageFont
    path = os.path.join(TEX, 'page_%s.png' % kind)
    if os.path.exists(path):
        return path
    W, H = 840, 1188
    im = Image.new('RGB', (W, H), (246, 240, 228))
    d = ImageDraw.Draw(im)
    fnt = ImageFont.truetype('/mnt/skills/examples/canvas-design/canvas-fonts/CrimsonPro-Regular.ttf', 30)
    fb = ImageFont.truetype('/mnt/skills/examples/canvas-design/canvas-fonts/CrimsonPro-Bold.ttf', 40)
    y = 110
    d.text((90, y), 'Dear Tomas,', font=fb, fill=(60, 52, 58)); y += 80
    words = ('the rain came early this year and the garden is green again. the children ask about you every day, '
             'and the little one has learned to write her name. we will come in the spring if the trains run. ').split()
    line = ''
    while y < H - 160:
        for w_ in words:
            t = (line + ' ' + w_).strip()
            if d.textlength(t, font=fnt) > W - 180:
                d.text((90, y), line, font=fnt, fill=(78, 70, 76)); y += 46; line = w_
                if y > H - 160:
                    break
            else:
                line = t
    im.save(path)
    return path


def board_texture(lines, path_name, w=1600, h=900, ink=(46, 52, 74), accent=(196, 98, 48)):
    from PIL import Image, ImageDraw, ImageFont
    path = os.path.join(TEX, path_name)
    im = Image.new('RGB', (w, h), (238, 236, 230))
    d = ImageDraw.Draw(im)
    fnt = ImageFont.truetype('/mnt/skills/examples/canvas-design/canvas-fonts/NothingYouCouldDo-Regular.ttf', 92)
    y = 150
    for item in lines:
        t, col = item[0], item[1]
        yy = item[2] if len(item) > 2 else y
        if '{' in t:
            # an inline accent word (v2: the answer written IN the blank, underlined, as concept KF26)
            a, rest = t.split('{', 1)
            wd, b = rest.split('}', 1)
            d.text((120, yy), a, font=fnt, fill=ink)
            x1 = 120 + d.textlength(a, font=fnt)
            d.text((x1, yy), wd, font=fnt, fill=accent)
            x2 = x1 + d.textlength(wd, font=fnt)
            d.line([(x1 - 6, yy + 112), (x2 + 10, yy + 110)], fill=ink, width=7)
            board_texture.word_uv = ((x1 + x2) / 2 / w, (yy + 60) / h)
        else:
            d.text((120, yy), t, font=fnt, fill=col or ink)
        y = yy + 170
    # faint ghosts of old writing (a used board)
    im.save(path)
    return path


def marker(name, o, axis, col='#2E3A6A'):
    a = np.asarray(o); ax = np.asarray(axis, float); ax /= np.linalg.norm(ax)
    lo = np.minimum(a, a + ax * 0.13) - 0.02; hi = np.maximum(a, a + ax * 0.13) + 0.02
    sdf_part(name, lambda X, Y, Z: SD.capsule(X, Y, Z, a, a + ax * 0.13, 0.0075, 0.0085), lo, hi, 0.0012, '#E8E4DC')
    sdf_part(name + '_cap', lambda X, Y, Z: SD.capsule(X, Y, Z, a + ax * 0.10, a + ax * 0.135, 0.0092), lo, hi, 0.0012, col)


def dish(name, o, r=0.11, col='#E9E2D6', food='#C46A3A'):
    o = np.asarray(o, float)
    f = lambda X, Y, Z: SD.smax(np.abs(SD.sphere(X, Y, Z, o + (0, 0, r * 1.25), r * 1.45)) - 0.004,
                                (Z - (o[2] + r * 0.34)), 0.004)
    sdf_part(name, lambda X, Y, Z: SD.smax(f(X, Y, Z), -(Z - o[2] + 0.0), 0.003), o - (r + 0.02, r + 0.02, 0.02), o + (r + 0.02, r + 0.02, r * 0.5), 0.0016, col)
    sdf_part(name + '_food', lambda X, Y, Z: SD.ellipsoid(X, Y, Z, o + (0, 0, r * 0.28), (r * 0.78, r * 0.78, r * 0.16)),
             o - (r, r, 0.0), o + (r, r, r * 0.5), 0.002, food)


def table(name, c, w, d, h, col='#8A5E44', top_t=0.035, legs=True):
    c = np.asarray(c, float)
    sdf_part(name, lambda X, Y, Z: SD.rbox(X, Y, Z, c + (0, 0, h - top_t / 2), (w / 2, d / 2, top_t / 2), 0.012),
             c + (-w / 2 - 0.02, -d / 2 - 0.02, h - top_t - 0.02), c + (w / 2 + 0.02, d / 2 + 0.02, h + 0.02), 0.006, col, cell=0.02)
    if legs:
        for sx in (-1, 1):
            for sy in (-1, 1):
                p = c + (sx * (w / 2 - 0.06), sy * (d / 2 - 0.06), 0.0)
                sdf_part(name + '_leg%d%d' % (sx, sy), lambda X, Y, Z, p=p: SD.capsule(X, Y, Z, p, p + (0, 0, h - top_t), 0.022, 0.028),
                         p - (0.04, 0.04, 0.0), p + (0.04, 0.04, h), 0.006, col, cell=0.02)


def chair(name, c, yaw, col='#6E4A3A', seat_h=0.46):
    c = np.asarray(c, float); R = SD.rot((0, 0, 1), yaw)
    f = lambda X, Y, Z: SD.smin(SD.rbox(X, Y, Z, (0, 0, seat_h - 0.02), (0.21, 0.20, 0.022), 0.012),
                                SD.rbox(X, Y, Z, (0, -0.19, seat_h + 0.25), (0.20, 0.018, 0.17), 0.012), 0.02)

    def g(X, Y, Z):
        d = f(X, Y, Z)
        for sx in (-1, 1):
            for sy in (-1, 1):
                d = np.minimum(d, SD.capsule(X, Y, Z, (sx * 0.18, sy * 0.17, 0.0), (sx * 0.18, sy * 0.17, seat_h), 0.015))
        return d
    sdf_part(name, g, (-0.25, -0.25, -0.01), (0.25, 0.25, seat_h + 0.46), 0.006, col, R=R, o=c, cell=0.02)


def armchair(name, c, yaw, col='#7A5A6E'):
    c = np.asarray(c, float); R = SD.rot((0, 0, 1), yaw)

    def g(X, Y, Z):
        d = SD.rbox(X, Y, Z, (0, 0, 0.22), (0.38, 0.36, 0.20), 0.08)                   # seat block
        d = SD.smin(d, SD.rbox(X, Y, Z, (0, -0.30, 0.58), (0.38, 0.10, 0.36), 0.08), 0.04)  # back
        for sx in (-1, 1):
            d = SD.smin(d, SD.rbox(X, Y, Z, (sx * 0.33, 0.0, 0.42), (0.08, 0.34, 0.20), 0.07), 0.03)   # arms
        d = SD.smax(d, -SD.rbox(X, Y, Z, (0, 0.05, 0.62), (0.25, 0.36, 0.20), 0.05), 0.02)        # the sitting hollow
        return d
    sdf_part(name, g, (-0.45, -0.45, -0.01), (0.45, 0.45, 1.0), 0.008, col, R=R, o=c, cell=0.02)


def floor_lamp(name, base, head, shade_col='#E8C48E', pole_col='#3A3230', glow='#FFE0A8'):
    base = np.asarray(base, float); head = np.asarray(head, float)
    sdf_part(name + '_pole', lambda X, Y, Z: SD.smin(SD.capsule(X, Y, Z, base, head, 0.012),
                                                     SD.rbox(X, Y, Z, base, (0.12, 0.12, 0.012), 0.01), 0.01),
             np.minimum(base, head) - 0.15, np.maximum(base, head) + 0.15, 0.006, pole_col, cell=0.02)
    # shade: an open truncated cone (shell), the bulb glowing inside
    sh = lambda X, Y, Z: SD.smax(np.abs(SD.capsule(X, Y, Z, head + (0, 0, 0.10), head - (0, 0, 0.08), 0.10, 0.17)) - 0.004,
                                 np.abs(Z - head[2] - 0.01) - 0.09, 0.004)
    sdf_part(name + '_shade', sh, head - 0.22, head + 0.22, 0.004, SH.lin3(shade_col) * 1.0, 'glow')   # v2: 1.6 clipped to flat white
    sdf_part(name + '_bulb', lambda X, Y, Z: SD.sphere(X, Y, Z, head, 0.04), head - 0.05, head + 0.05, 0.004, SH.lin3(glow) * 3.0, 'glow')


def pendant(name, c, col='#E8C890'):
    c = np.asarray(c, float)
    sh = lambda X, Y, Z: SD.smax(np.abs(SD.sphere(X, Y, Z, c + (0, 0, 0.10), 0.20)) - 0.004, Z - c[2] - 0.06, 0.004)
    sdf_part(name + '_shade', sh, c - 0.22, c + 0.22, 0.004, '#B88A5E')   # v2: warm enamel (v1 teal read as a green bowl)
    sdf_part(name + '_bulb', lambda X, Y, Z: SD.sphere(X, Y, Z, c, 0.045), c - 0.06, c + 0.06, 0.004, SH.lin3('#FFE2B0') * 3.0, 'glow')
    sdf_part(name + '_cord', lambda X, Y, Z: SD.capsule(X, Y, Z, c + (0, 0, 0.29), c + (0, 0, 1.4), 0.005), c + (-0.02, -0.02, 0.2), c + (0.02, 0.02, 1.45), 0.003, '#2A2A2A')


def wall(name, c, u, w, h, col, nu=40, nv=24, face=None):
    u = np.asarray(u, float)
    return quad(name, c, u, (0, 0, 1), w, h, col, nu=nu, nv=nv, face=face)
