#!/usr/bin/env python3
"""Unit 5 v3 NEW VISUAL panels drawn by code from our own film elements (fresh_check_v3.md redo list).
One canonical 13-arrow fan = our B056 film frame (panels_v2/p26.jpg): directions + colours sampled, one origin.
Void background = that frame with its arrows removed (median filter). Boats = hollow wireframe boats cut from our
B053.1/B054 frames (panels_v2/p16, p20). Every view projects the SAME 13 arrows, so count/origin cannot drift.
usage: make_v3.py [panel ...]   (default: all)   -> panels_v3/pNN.jpg (+ copies of unchanged v2 panels)"""
import os, sys, math, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
H = os.path.dirname(os.path.abspath(__file__)); V2 = os.path.join(H, '..', 'panels_v2')
W, HH, SS = 1280, 720, 2
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
HAND = os.path.join(H, '..', '..', 'unit-01', 'fonts', 'Kalam-Regular.ttf')
O26 = np.array([639., 358.])
# (dx, dy) screen offsets of the 13 tips from the origin in our B056 frame, colours sampled at 55% along each shaft
FAN = [((-217, -123), (225, 154, 168)), ((-76, -150), (144, 216, 204)), ((-7, -126), (215, 215, 216)),
       ((53, -38), (148, 225, 231)), ((96, -28), (140, 180, 238)), ((159, -58), (210, 185, 224)),
       ((193, 22), (243, 198, 117)), ((223, 57), (244, 227, 149)), ((-116, 20), (182, 170, 232)),
       ((-91, 54), (129, 211, 173)), ((-99, 80), (206, 229, 157)), ((-71, 154), (218, 168, 131)),
       ((-54, 154), (178, 202, 142))]
SPEED = [80, 110, 140, 60, -50, 40, -70, -40, 30, -90, -60, -120, -100]   # third number: up (+) / down (-)
assert len(FAN) == 13 and len(SPEED) == 13

def void_bg(src='p26.jpg', l=(0, 250), r=(1030, 1280)):
    """our frame's own void: per-row colour of its empty left and right margins, interpolated across (no glow residue)"""
    a = np.asarray(Image.open(os.path.join(V2, src)).convert('RGB')).astype(float)
    L = np.median(a[:, l[0]:l[1]], axis=1); R = np.median(a[:, r[0]:r[1]], axis=1)
    t = np.linspace(0, 1, W)[None, :, None]
    b = L[:, None, :] * (1 - t) + R[:, None, :] * t
    return Image.fromarray(b.clip(0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(6))

class Canvas:
    """additive glow lines over a background, heads + boats composited on top; drawn at SSx and downsampled"""
    def __init__(self, bg):
        self.bg = bg.resize((W * SS, HH * SS), Image.BICUBIC)
        self.lines = Image.new('RGB', self.bg.size, 0); self.ld = ImageDraw.Draw(self.lines)
        self.top = Image.new('RGBA', self.bg.size, (0, 0, 0, 0)); self.td = ImageDraw.Draw(self.top)
        self.under = Image.new('RGBA', self.bg.size, (0, 0, 0, 0)); self.ud = ImageDraw.Draw(self.under)
    def P(self, p): return (p[0] * SS, p[1] * SS)
    def line(self, a, b, col, w=2.2, alpha=1.0):
        c = tuple(int(v * alpha) for v in col)
        self.ld.line([self.P(a), self.P(b)], fill=c, width=max(1, int(w * SS)))
    def grad_line(self, a, b, col, w=2.2, a0=0.15, a1=1.0, n=40):
        for k in range(n):
            t0, t1 = k / n, (k + 1) / n
            p0 = (a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0); p1 = (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)
            self.line(p0, p1, col, w, a0 + (a1 - a0) * (t0 + t1) / 2)
    def poly(self, pts, col, w=2.0, alpha=1.0):
        for p, q in zip(pts[:-1], pts[1:]): self.line(p, q, col, w, alpha)
    def head(self, tip, frm, col, size=13, alpha=1.0):
        d = np.array(tip, float) - np.array(frm, float); L = np.linalg.norm(d)
        if L < 1e-6: return
        u = d / L; n = np.array([-u[1], u[0]]); t = np.array(tip, float)
        b = t - u * size; pts = [t, b + n * size * 0.48, b - n * size * 0.48]
        fill = tuple(int(min(255, v * 1.05)) for v in col) + (int(255 * alpha),)
        self.td.polygon([self.P(p) for p in pts], fill=fill, outline=(20, 24, 34, int(220 * alpha)))
        self.td.line([self.P(pts[0]), self.P(pts[1]), self.P(pts[2]), self.P(pts[0])], fill=(20, 24, 34, int(200 * alpha)), width=SS)
    def arrow(self, a, b, col, w=2.2, size=13, alpha=1.0):
        d = np.array(b, float) - np.array(a, float); L = np.linalg.norm(d)
        bb = np.array(b) - d / max(L, 1e-6) * size * 0.8
        self.line(a, tuple(bb), col, w, alpha); self.head(b, a, col, size, alpha)
    def dot(self, p, r, col, alpha=1.0, glow=True):
        x, y = self.P(p)
        if glow:
            for k, aa in ((5.0, 0.10), (3.0, 0.18), (1.8, 0.35)):
                rr = r * k * SS; self.ld.ellipse([x - rr, y - rr, x + rr, y + rr], fill=tuple(int(v * aa * alpha) for v in col))
        rr = r * SS; self.td.ellipse([x - rr, y - rr, x + rr, y + rr], fill=col + (int(255 * alpha),))
    def ring(self, p, r, col, alpha=0.5, w=1.6):
        x, y = self.P(p); rr = r * SS
        self.td.ellipse([x - rr, y - rr, x + rr, y + rr], outline=col + (int(255 * alpha),), width=int(w * SS))
    def text(self, p, s, size, col, alpha=1.0, font=None):
        f = ImageFont.truetype(font or HAND, int(size * SS)); self.td.text(self.P(p), s, font=f, fill=col + (int(255 * alpha),))
    def paste_boat(self, boat, center, width, flip=False):
        b = boat.transpose(Image.FLIP_LEFT_RIGHT) if flip else boat
        s = width * SS / b.size[0]; b = b.resize((int(b.size[0] * s), int(b.size[1] * s)), Image.LANCZOS)
        x, y = int(center[0] * SS - b.size[0] / 2), int(center[1] * SS - b.size[1])
        self.boats.append((b, (x, y)))
    boats = None
    def render(self):
        glow = self.lines.filter(ImageFilter.GaussianBlur(5 * SS))
        out = ImageChops.add(self.bg, ImageChops.multiply(glow, Image.new('RGB', glow.size, (150, 150, 150))))
        out = ImageChops.lighter(out, self.lines) if False else ImageChops.add(out, ImageChops.multiply(self.lines, Image.new('RGB', glow.size, (235, 235, 235))))
        out = Image.alpha_composite(out.convert('RGBA'), self.under)
        for b, (x, y) in (self.boats or []):
            region = out.crop((x, y, x + b.size[0], y + b.size[1])).convert('RGB')
            out.paste(ImageChops.lighter(region, b), (x, y))
        out = Image.alpha_composite(out, self.top).convert('RGB')
        return out.resize((W, HH), Image.LANCZOS)

def new_canvas(bg):
    c = Canvas(bg); c.boats = []; return c

# ---- boat library: hollow wireframe boats cut from OUR frames (rows 55-178) ----
BOATS_SRC = [('p16.jpg', 159, 275, 'three-masted ship'), ('p16.jpg', 382, 470, 'cabin cruiser'), ('p16.jpg', 561, 708, 'canoe'),
             ('p16.jpg', 786, 902, 'houseboat'), ('p16.jpg', 979, 1129, 'galley with oars'), ('p20.jpg', 555, 612, 'coracle'),
             ('p20.jpg', 728, 855, 'sailboat'), ('p20.jpg', 930, 1073, 'tug with funnel')]
def boat_lib():
    out = []
    for f, x0, x1, name in BOATS_SRC:
        a = np.asarray(Image.open(os.path.join(V2, f)).convert('RGB').crop((x0 - 4, 52, x1 + 4, 180))).astype(float)
        lum = a.max(2); a = a * np.clip((lum[..., None] - 30) / 60, 0, 1)   # keep only the drawn lines (black = transparent under 'lighter')
        out.append((Image.fromarray(a.astype('uint8')), name))
    return out

# ---- 3D fan projection ----
def fan3d(lift=1.0, flat=False):
    return [np.array([dx, -dy, 0.0 if flat else s * lift]) for ((dx, dy), _), s in zip(FAN, SPEED)]
def project(p, center, el=90, az=0, scale=1.0, F=2200):
    a, e = math.radians(az), math.radians(el)
    x = p[0] * math.cos(a) - p[1] * math.sin(a); y = p[0] * math.sin(a) + p[1] * math.cos(a); z = p[2]
    sy = -(y * math.sin(e) + z * math.cos(e)); depth = y * math.cos(e) - z * math.sin(e)
    f = F / (F + depth)
    return (center[0] + scale * f * x, center[1] + scale * f * sy)

def save(img, n): img.save(os.path.join(H, f'p{n:02d}.jpg'), quality=93); print('wrote', f'p{n:02d}.jpg')

# ---------------- panels ----------------
def _inpaint(a, mask, iters=60):
    fill = a.copy(); known = ~mask
    for _ in range(iters):
        if known.all(): break
        acc = np.zeros_like(fill); cnt = np.zeros(known.shape)
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            k = np.roll(np.roll(known, dy, 0), dx, 1); v = np.roll(np.roll(fill, dy, 0), dx, 1)
            acc += v * k[..., None]; cnt += k
        new = (~known) & (cnt > 0); fill[new] = acc[new] / cnt[new][:, None]; known |= new
    return fill

def p03():
    """B049 (v3 r3, fresh_check_v4 P3 OFF): grown photo; the tray floor is re-laid clean (smooth floor fitted to the
    photo's own beige + a clean perspective grid sampled to its corners), so no old rays, smears, steps or grid stubs
    survive; Size/History plain pencil axes + the photo's own handwritten words; the same 13 flat arrows as P4 from the
    axes' crossing; each toy boat (cut from the photo, thin lines opened away) re-placed so it sits exactly on ITS tip:
    rowing boat on ray 9, teal boat on the yellow ray 7; no other ray runs behind a boat, every ray keeps its head"""
    from scipy import ndimage as nd
    src = Image.open(os.path.join(V2, 'p03.jpg')).convert('RGB'); a = np.asarray(src).astype(float)
    yy, xx = np.mgrid[0:HH, 0:W]
    ref = a[300:330, 300:330].reshape(-1, 3).mean(0); dist = np.abs(a - ref).max(2)
    lab, n = nd.label(dist < 38); szs = nd.sum(dist < 38, lab, range(1, n + 1)); tray = lab == (np.argmax(szs) + 1)
    tray = nd.binary_fill_holes(nd.binary_closing(tray, iterations=6)); inner = nd.binary_erosion(tray, iterations=3)
    # smooth floor: quadratic fit of the photo's beige over clean floor pixels
    good = inner & (dist < 22); X = np.stack([np.ones(good.sum()), xx[good], yy[good], xx[good] ** 2, yy[good] ** 2, xx[good] * yy[good]], 1) / 1.0
    A = np.stack([np.ones(xx.size), xx.ravel(), yy.ravel(), xx.ravel() ** 2, yy.ravel() ** 2, (xx * yy).ravel()], 1)
    floor = np.stack([(A @ np.linalg.lstsq(X, a[good][:, ch], rcond=None)[0]).reshape(HH, W) for ch in range(3)], 2)
    edge = (np.abs(xx - 1176) < 22) & (np.abs(yy - 509) < 14); a = _inpaint(a, edge, 40)   # old axis arrowhead on the rim
    words = ((np.abs(xx - 765) < 52) & (np.abs(yy - 279) < 18)) | ((np.abs(xx - 1127) < 36) & (np.abs(yy - 541) < 22))
    E1 = ((595, 551), (84, 30)); E2 = ((938, 545), (76, 52))
    ell = lambda c, r, g=1.0: ((xx - c[0]) / (r[0] * g)) ** 2 + ((yy - c[1]) / (r[1] * g)) ** 2 < 1
    def cut(c, r):   # boat = the region its own black ink outline encloses (largest component), old ray pixels on it repaired
        ink = ell(c, r, 1.15) & (a.max(2) < 85)
        m = nd.binary_fill_holes(nd.binary_closing(ink, iterations=2)); lb, k = nd.label(m)
        if k > 1: m = lb == (np.argmax(nd.sum(m, lb, range(1, k + 1))) + 1)
        m = nd.binary_fill_holes(m)
        return np.asarray(Image.fromarray((nd.binary_dilation(m, iterations=1) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(0.8)))
    m2 = cut(*E2)
    ang = math.radians(-10.7); rx, ry = (xx - 596) * math.cos(ang) + (yy - 552) * math.sin(ang), -(xx - 596) * math.sin(ang) + (yy - 552) * math.cos(ang)
    m1 = ((rx / 84.) ** 2 + (ry / 26.) ** 2 < 1)   # rowing boat hull (its outline is open, so a fitted tilted ellipse)
    m1 = np.asarray(Image.fromarray((m1 * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.0)))
    cyan = (a[..., 1] > 165) & (a[..., 2] > 150) & (a[..., 0] < 160) & ((m2 > 0) | (m1 > 0)) & ~ell((560, 535), (14, 22))
    a_src = _inpaint(a, nd.binary_dilation(cyan, iterations=2), 40); src = Image.fromarray(a_src.clip(0, 255).astype('uint8'))
    wink = words & (a.max(2) < 150) & inner
    fill = np.where((inner & ~wink)[..., None], floor, a)
    base = Image.fromarray(fill.clip(0, 255).astype('uint8')).convert('RGBA')
    ov = Image.new('RGBA', (W, HH), (0, 0, 0, 0)); dg = ImageDraw.Draw(ov)
    TL, TR, BR, BL = np.array([298., 228.]), np.array([1090., 250.]), np.array([1192., 630.]), np.array([228., 598.])
    Q = lambda u, v: (1 - v) * ((1 - u) * TL + u * TR) + v * ((1 - u) * BL + u * BR)
    O = (685, 490)
    def near_axis(p, q, ax):   # skip a grid line that would run within 14 px of an axis (reads as a stepped axis)
        A0, A1 = np.array(O, float), np.array(ax, float); dv = A1 - A0; nrm = np.array([-dv[1], dv[0]]) / np.linalg.norm(dv)
        return all(abs(np.dot(np.array(t) - A0, nrm)) < 14 for t in (p, q)) or abs(np.dot((np.array(p) + np.array(q)) / 2 - A0, nrm)) < 10
    for u in np.linspace(0.04, 0.96, 12):
        p, q = tuple(Q(u, 0)), tuple(Q(u, 1))
        if not near_axis(Q(u, 0.1), Q(u, 0.6), (693, 262)): dg.line([p, q], fill=(110, 160, 132, 150), width=1)
    for v in np.linspace(0.06, 0.94, 8):
        p, q = tuple(Q(0, v)), tuple(Q(1, v))
        if not near_axis(Q(0.55, v), Q(0.95, v), (1168, 507)): dg.line([p, q], fill=(110, 160, 132, 150), width=1)
    dg.line([O, (693, 262)], fill=(90, 86, 78, 255), width=2); dg.line([O, (1168, 507)], fill=(90, 86, 78, 255), width=2)
    out = Image.alpha_composite(base, ov).convert('RGB')
    wl = Image.new('L', (W, HH)); wl.paste(Image.fromarray((nd.binary_dilation(wink, iterations=1) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(0.6)))
    out.paste(Image.fromarray(a.clip(0, 255).astype('uint8')), (0, 0), wl)
    k, vy = 1.18, 0.82
    tipv = [np.array([dx * k, dy * k * vy]) for ((dx, dy), _) in FAN]
    unit = lambda i: tipv[i] / np.linalg.norm(tipv[i])
    new1 = np.array(O) + unit(10) * 205; new2 = np.array(O) + unit(7) * 318
    sh1 = tuple(int(round(v)) for v in (new1 - np.array(E1[0]))); sh2 = tuple(int(round(v)) for v in (new2 - np.array(E2[0])))
    def shifted(m, sh): mm = Image.new('L', (W, HH)); mm.paste(Image.fromarray(m), sh); return np.asarray(mm) > 60
    nb1, nb2 = shifted(m1, sh1), shifted(m2, sh2)
    nb1 = shifted((((a_src.max(2) < 110) & (m1 > 0)) * 255).astype('uint8'), sh1)   # rowing boat: its drawn hull outline (r4)
    def draw(cv, i, tip):
        col2 = tuple(int(v * 0.86) for v in FAN[i][1])
        cv.td.line([cv.P(O), cv.P(tip)], fill=(40, 40, 45, 190), width=int(4.4 * SS))
        cv.td.line([cv.P(O), cv.P(tip)], fill=col2 + (255,), width=int(2.8 * SS))
        cv.head(tip, O, col2, 14)
    c = Canvas(out); c.boats = []
    for i in range(13):
        if i not in (7, 10): draw(c, i, tuple(np.array(O) + tipv[i]))
    c.dot(O, 3.4, (250, 250, 250), glow=False)
    out = c.render()
    for m, sh in ((m1, sh1), (m2, sh2)):   # boats first ...
        layer = Image.new('RGB', (W, HH)); layer.paste(src, sh); mm = Image.new('L', (W, HH)); mm.paste(Image.fromarray(m), sh)
        out.paste(layer, (0, 0), mm)
    c = Canvas(out); c.boats = []   # ... then rays 7 and 9 on top, each head ending exactly at its boat's hull (r4: fresh_check_v5 P3)
    for i in (7, 10):
        bm = nb2 if i == 7 else nb1; far = np.array(O) + unit(i) * 420; tip = np.array(O) + tipv[i]
        for t in np.linspace(0, 1, 840):
            p = np.array(O) + (far - np.array(O)) * t
            if bm[int(p[1]), int(p[0])]: tip = p - unit(i) * 1; break
        draw(c, i, tuple(tip))
    c.dot(O, 3.4, (250, 250, 250), glow=False)
    out = c.render()
    save(out, 3)

def p05():
    """B049.1 silent: the whole fan (13, one origin) lifts off the photo as one body while the camera tips toward 3D"""
    bg = void_bg(); c = new_canvas(bg)
    C, el, h = (640, 260), 40, 210
    floor = [np.array(p) for p in ((-280, -200, -h), (280, -200, -h), (280, 200, -h), (-280, 200, -h))]
    fq = [c.P(project(p, C, el, scale=1.3)) for p in floor]
    c.ud.polygon(fq, fill=(240, 228, 196, 92), outline=(248, 238, 208, 170))
    inner = [c.P(project(np.array([p[0] * 0.88, p[1] * 0.84, p[2]]), C, el, scale=1.3)) for p in floor]
    c.ud.polygon(inner, fill=(226, 218, 196, 70), outline=(120, 170, 140, 130))
    for gx in np.linspace(-0.88, 0.88, 11):   # the photo's faint tray grid, fading with it
        c.ud.line([c.P(project(np.array([280 * gx, -200 * 0.84, -h]), C, el, scale=1.3)), c.P(project(np.array([280 * gx, 200 * 0.84, -h]), C, el, scale=1.3))], fill=(130, 175, 150, 70), width=SS)
    for gy in np.linspace(-0.84, 0.84, 7):
        c.ud.line([c.P(project(np.array([-280 * 0.88, 200 * gy, -h]), C, el, scale=1.3)), c.P(project(np.array([280 * 0.88, 200 * gy, -h]), C, el, scale=1.3))], fill=(130, 175, 150, 70), width=SS)
    V = fan3d(flat=True)
    o_top, o_bot = project(np.array([0, 0, 0]), C, el, scale=1.3), project(np.array([0, 0, -h]), C, el, scale=1.3)
    for k in range(10):   # one faint dotted lift line under the shared origin
        t0, t1 = k / 10, (k + 0.45) / 10
        c.line((o_bot[0] + (o_top[0] - o_bot[0]) * t0, o_bot[1] + (o_top[1] - o_bot[1]) * t0), (o_bot[0] + (o_top[0] - o_bot[0]) * t1, o_bot[1] + (o_top[1] - o_bot[1]) * t1), (200, 210, 220), 1.4, 0.5)
    for v, ((_, _), col) in zip(V, FAN):
        c.arrow(o_top, project(v, C, el, scale=1.3), col, 2.4, 14)
    c.dot(o_top, 3.5, (245, 245, 250))
    save(c.render(), 5)

def p06():
    """B050 'Then we gave speed its own axis.': fan still flat on the tilted photo plane; a new axis stands perpendicular to it"""
    bg = void_bg(); c = new_canvas(bg)
    C, el, S6 = (560, 440), 30, 1.35
    plane = [np.array(p) for p in ((-300, -250, 0), (300, -250, 0), (300, 250, 0), (-300, 250, 0))]
    q = [c.P(project(p, C, el, scale=S6)) for p in plane]
    c.ud.polygon(q, fill=(232, 222, 196, 30), outline=(240, 230, 200, 120))
    V = fan3d(flat=True); o = project(np.array([0, 0, 0]), C, el, scale=S6)
    for v, ((_, _), col) in zip(V, FAN): c.arrow(o, project(v, C, el, scale=S6), col, 2.4, 14)
    top = project(np.array([0, 0, 260]), C, el, scale=S6)
    c.arrow(o, top, (235, 238, 245), 2.6, 15)
    # right-angle mark where the axis meets the plane
    a1 = project(np.array([22, 0, 0]), C, el, scale=S6); a2 = project(np.array([22, 0, 22]), C, el, scale=S6); a3 = project(np.array([0, 0, 22]), C, el, scale=S6)
    c.poly([a1, a2, a3], (235, 238, 245), 1.4, 0.7)
    c.text((top[0] + 14, top[1] - 6), 'speed', 22, (225, 230, 238), 0.9)
    c.dot(o, 3.2, (245, 245, 250))
    save(c.render(), 6)

def p07():
    """B050 'That third number lifted some arrows above the plane and sent others below it.' (v3 r2: redrawn from the
    SAME 13-arrow fan so the count cannot drift): low side-on view, translucent teal plane through the shared origin,
    each arrow lifted (+) or dropped (-) by its speed number, dotted drop-line from every tip to the plane"""
    bg = void_bg(); c = new_canvas(bg)
    C, el, az, sc = (640, 380), 12, 18, 1.55
    pl = [np.array(p) for p in ((-340, -260, 0), (340, -260, 0), (340, 260, 0), (-340, 260, 0))]
    c.ud.polygon([c.P(project(p, C, el, az, sc)) for p in pl], fill=(60, 150, 150, 70), outline=(110, 200, 200, 150))
    for gx in np.linspace(-1, 1, 15):
        c.ud.line([c.P(project(np.array([340 * gx, -260, 0]), C, el, az, sc)), c.P(project(np.array([340 * gx, 260, 0]), C, el, az, sc))], fill=(120, 210, 210, 45), width=SS)
    o = project(np.array([0, 0, 0]), C, el, az, sc)
    V = fan3d(lift=1.25)
    for v, ((_, _), col) in zip(V, FAN):
        t = project(v, C, el, az, sc); f = project(np.array([v[0], v[1], 0]), C, el, az, sc)
        n = 12
        for k in range(n):
            t0, t1 = k / n, (k + 0.45) / n
            c.line((t[0] + (f[0] - t[0]) * t0, t[1] + (f[1] - t[1]) * t0), (t[0] + (f[0] - t[0]) * t1, t[1] + (f[1] - t[1]) * t1), (215, 220, 230), 1.1, 0.55)
    for v, ((_, _), col) in zip(V, FAN):
        c.arrow(o, project(v, C, el, az, sc), col, 2.6, 15)
    top = project(np.array([0, 0, 230]), C, el, az, sc); bot = project(np.array([0, 0, -200]), C, el, az, sc)
    c.line(bot, top, (200, 205, 215), 1.3, 0.45)
    c.text((top[0] + 10, top[1] - 4), 'speed', 21, (220, 225, 235), 0.85)
    c.dot(o, 3.4, (245, 245, 250))
    save(c.render(), 7)

def boats_at_tips(c, tips, lib, width=64):
    order = [0, 1, 2, 3, 4, 5, 6, 7, 2, 4, 1, 6, 3]       # 8 kinds; repeats are mirrored and sized differently
    for i, t in enumerate(tips):
        b, _ = lib[order[i]]; rep = i >= 8
        c.paste_boat(b, (t[0], t[1] - 4), width * (0.82 if rep else 1.0) * (0.75 if order[i] == 5 else 1.0), flip=rep)

def p08():
    """B051 'each boat sits at the tip of its arrow': the lifted 13-arrow fan (speed in), a wireframe boat on every tip"""
    bg = void_bg(); c = new_canvas(bg); lib = boat_lib()
    C, el = (640, 420), 28
    V = fan3d(); o = project(np.array([0, 0, 0]), C, el, scale=1.45)
    tips = [project(v, C, el, scale=1.45) for v in V]
    for t, ((_, _), col) in zip(tips, FAN): c.arrow(o, t, col, 2.4, 14)
    boats_at_tips(c, tips, lib, 84)
    c.dot(o, 3.4, (245, 245, 250))
    save(c.render(), 8)

def p09():
    """B051 'Size, history, and speed…': same 13 arrows + boats, view turned ~35°, three faint labelled axes"""
    bg = void_bg(); c = new_canvas(bg); lib = boat_lib()
    C, el, az, sc = (640, 470), 24, 35, 1.12
    o = project(np.array([0, 0, 0]), C, el, az, sc)
    for vec, name in ((np.array([290, 0, 0]), 'size'), (np.array([0, 270, 0]), 'history'), (np.array([0, 0, 230]), 'speed')):
        e = project(vec, C, el, az, sc); n = 16
        for k in range(n):
            t0, t1 = k / n, (k + 0.55) / n
            c.line((o[0] + (e[0] - o[0]) * t0, o[1] + (e[1] - o[1]) * t0), (o[0] + (e[0] - o[0]) * t1, o[1] + (e[1] - o[1]) * t1), (205, 212, 225), 1.5, 0.55)
        c.head(e, o, (205, 212, 225), 10, 0.75)
        c.text((e[0] + 8, e[1] - 26), name, 21, (210, 216, 228), 0.85)
    V = fan3d(); tips = [project(v, C, el, az, sc) for v in V]
    for t, ((_, _), col) in zip(tips, FAN): c.arrow(o, t, col, 2.3, 13)
    boats_at_tips(c, tips, lib, 70)
    c.dot(o, 3.2, (245, 245, 250))
    save(c.render(), 9)

def side_tips(C, sx, sy):
    return [(C[0] + dx * sx, C[1] + dy * sy) for ((dx, dy), _) in FAN]

def p13():
    """B052.1 'Keep the tips where they are, and follow the arrows back.': 13 shafts only, tips kept, running back
    toward a far origin off the left edge; a faint ring marks the old crossing point inside the bundle"""
    bg = void_bg(); c = new_canvas(bg)
    C = (840, 380); tips = side_tips(C, 0.85, 1.25); O = (-420, 410)
    for t, ((_, _), col) in zip(tips, FAN):
        d = np.array(t) - np.array(O); bb = np.array(t) - d / np.linalg.norm(d) * 10
        c.grad_line(O, tuple(bb), col, 2.3, 0.0, 1.0); c.head(t, O, col, 14)
    c.ring(C, 15, (230, 235, 245), 0.55, 1.6)
    save(c.render(), 13)

def p14():
    """B052.1 'Their origin is much, much farther away.': wide view, ONE bright origin far left, every shaft from it to its tip"""
    bg = void_bg(); c = new_canvas(bg)
    C = (1100, 380); tips = side_tips(C, 0.26, 0.55); O = (110, 395)
    for t, ((_, _), col) in zip(tips, FAN):
        d = np.array(t) - np.array(O); bb = np.array(t) - d / np.linalg.norm(d) * 7
        c.grad_line(O, tuple(bb), col, 1.9, 0.25, 1.0); c.head(t, O, col, 11)
    c.ring(C, 8, (230, 235, 245), 0.45, 1.3)
    c.dot(O, 4.2, (250, 250, 255))
    save(c.render(), 14)

def p17():
    """B053.1 'Or curving in toward a local origin…': straight shafts arrive nearly parallel from the far left, curve steeply
    into ONE local origin, and the 13 arrows open to the right from it like a bunch, differing only at their tips"""
    src = Image.open(os.path.join(V2, 'p16.jpg')).convert('RGB')
    s = void_bg('p26.jpg')
    mm = np.zeros((HH, W)); mm[:178] = 1; r = np.arange(178, 222); mm[178:222] = (1 - (r - 178) / 44.)[:, None]
    m = Image.fromarray((mm * 255).astype('uint8'))
    s.paste(src, (0, 0), m)                                 # keep our frame's wireframe boat row along the top
    c = new_canvas(s)
    L = (790, 468); xs = L[0] - 300
    angs = np.linspace(-38, 38, 13); lens = [250, 270, 285, 295, 300, 296, 290, 300, 288, 280, 272, 262, 250]
    for i, ((_, col), a, ln) in enumerate(zip(FAN, angs, lens)):
        y0 = L[1] + (i - 6) * 7.0                            # nearly parallel, from one far point to the left
        pts = [(x, y0) for x in np.linspace(-10, xs, 12)]
        for t in np.linspace(0, 1, 40)[1:]:
            pts.append((xs + (L[0] - xs) * t, y0 + (L[1] - y0) * t ** 4))
        c.poly(pts, col, 1.3, 0.45)
        r = math.radians(a); tip = (L[0] + ln * math.cos(r), L[1] + ln * math.sin(r))
        c.arrow(L, tip, col, 2.2, 12)
    c.dot(L, 3.6, (250, 245, 225))
    save(c.render(), 17)

def p24():
    """B055: v2 panel kept; the 'ness' of 'kindness' now lit the same way as in 'darkness'"""
    im = Image.open(os.path.join(V2, 'p24.jpg')).convert('RGB'); a = np.asarray(im).astype(float)
    dk = a[1240 * 0 + 0:1, 0:1]  # placeholder (unused)
    # locate 'kindness' (pale text, upper area) and its last 4 letters
    reg = a[180:260, 860:1060]; lum = reg.mean(2); cols = np.where((lum > 110).any(0))[0]; rows = np.where((lum > 110).any(1))[0]
    x0, x1 = cols.min() + 860, cols.max() + 860; y0, y1 = rows.min() + 180, rows.max() + 180
    nx0 = int(x0 + (x1 - x0) * 0.50)                          # 'kind' | 'ness' split (8 letters, n-e-s-s ≈ last half by width)
    box = (nx0 - 1, y0 - 3, x1 + 3, y1 + 3)
    sub = a[box[1]:box[3], box[0]:box[2]]; l = sub.mean(2)
    txt = np.clip((l - 70) / 90, 0, 1)[..., None]
    lit = sub * (1 - txt) + np.array([255, 238, 186]) * txt
    a[box[1]:box[3], box[0]:box[2]] = lit
    out = Image.fromarray(a.clip(0, 255).astype('uint8'))
    glow = Image.new('RGB', (W, HH), 0); gm = Image.fromarray((np.pad(txt[..., 0], ((box[1], HH - box[3]), (box[0], W - box[2]))) * 255).astype('uint8'))
    glow.paste(Image.new('RGB', (W, HH), (120, 100, 50)), (0, 0), gm.filter(ImageFilter.GaussianBlur(5)))
    out = ImageChops.add(out, glow.filter(ImageFilter.GaussianBlur(4)))
    print('kindness box', (x0, y0, x1, y1), 'ness from x', nx0)
    save(out, 24)

def retag(img, box):
    """redraw the 'boatness' tag larger (old box fully covered), same cream tag look"""
    d = ImageDraw.Draw(img); f = ImageFont.truetype(FONT, 25)
    x0, y0, x1, y1 = box
    d.rounded_rectangle([x0, y0, x1, y1], 8, fill=(250, 237, 192), outline=(55, 46, 36), width=2)
    tw = d.textlength('boatness', font=f); d.text(((x0 + x1 - tw) / 2, y0 + 6), 'boatness', font=f, fill=(38, 33, 28))
    return img
TAGBOX = (945, 356, 1059, 398)

def p22():
    save(retag(Image.open(os.path.join(V2, 'p22.jpg')).convert('RGB'), TAGBOX), 22)
def p23():
    save(retag(Image.open(os.path.join(V2, 'p23.jpg')).convert('RGB'), TAGBOX), 23)

def p25():
    """B055 '…what makes a boat a boat.': boatness arrow brighter, six distinct boat kinds lined up along it"""
    base = Image.open(os.path.join(V2, 'p22.jpg')).convert('RGB')
    a = np.asarray(base).astype(float)
    # brighten the warm-white middle arrow a little (pixels already near-cream)
    m = (a.min(2) > 150) & (a[..., 0] - a[..., 2] < 80); a[m] = np.minimum(255, a[m] * 1.08)
    base = Image.fromarray(a.astype('uint8')); retag(base, TAGBOX)
    c = new_canvas(base); c.bg = base.resize((W * SS, HH * SS), Image.BICUBIC); lib = boat_lib()
    # white arrow: shaft y ~ 410 from x~190 to ~1040 (p22); boats sit just above it, evenly spaced
    kinds = [0, 6, 1, 4, 2, 7]
    for k, i in enumerate(kinds):
        x = 300 + k * 118
        c.paste_boat(lib[i][0], (x, 398 - 3), 92 if i not in (5,) else 60)
    save(c.render(), 25)

PANELS = {3: p03, 5: p05, 6: p06, 7: p07, 8: p08, 9: p09, 13: p13, 14: p14, 17: p17, 22: p22, 23: p23, 24: p24, 25: p25}
if __name__ == '__main__':
    want = [int(x) for x in sys.argv[1:]] or list(PANELS)
    for n in range(1, 28):
        if n not in PANELS and not os.path.exists(os.path.join(H, f'p{n:02d}.jpg')):
            shutil.copy(os.path.join(V2, f'p{n:02d}.jpg'), os.path.join(H, f'p{n:02d}.jpg'))
    for n in want: PANELS[n]()
