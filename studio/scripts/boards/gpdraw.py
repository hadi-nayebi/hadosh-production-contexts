"""Grease Pencil storyboard canvas (Blender 5.3, GP v3).

Everything is drawn in world space (metres; x east from the mid-city bridge, y north,
z up) and rendered through a real Blender camera that carries the shot plan's
position, pitch, yaw and focal length (36 mm sensor width, as in Appendix A).
The render is 2304 x 1440: the inner 1920 x 1080 is the film frame at 1:1 pixel
scale; the 192/180 px border is the margin, where the production notes go.

Draw order is painter's order (far to near) inside one GP object with 2D stroke
order, so occlusion is decided here, not by a depth buffer. Line widths are given
in screen pixels; each point's world radius is set from its depth so a line keeps
its pixel width at any distance.
"""
import math
import numpy as np
import bpy
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen

W, H = 2304, 1440          # render canvas
FW, FH = 1920, 1080        # film frame
MX, MY = (W-FW)//2, (H-FH)//2
SENSOR_W = 36.0*W/FW
TRI_MODE = False
TILT = 0.0


def hex2lin(h, a=1.0):
    h = h.lstrip('#')
    c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    lin = [x/12.92 if x <= 0.04045 else ((x+0.055)/1.055)**2.4 for x in c]
    return (lin[0], lin[1], lin[2], a)


def mix_hex(a, b, t):
    a, b = a.lstrip('#'), b.lstrip('#')
    ca = [int(a[i:i+2], 16) for i in (0, 2, 4)]
    cb = [int(b[i:i+2], 16) for i in (0, 2, 4)]
    t = min(max(t, 0.0), 1.0)
    return '#%02X%02X%02X' % tuple(int(round(ca[i]+(cb[i]-ca[i])*t)) for i in range(3))


# ---------------------------------------------------------------- camera
def basis(pitch_deg, yaw_deg=0.0):
    """forward, right, up for a camera facing west, yawed toward the south by
    yaw_deg and pitched up by pitch_deg (same as plan_checks/common.py)."""
    p, y = math.radians(pitch_deg), math.radians(yaw_deg)
    fwd = np.array([-math.cos(p)*math.cos(y), -math.cos(p)*math.sin(y), math.sin(p)])
    right = np.array([-math.sin(y), math.cos(y), 0.0])
    up = np.cross(right, fwd)
    return fwd, right, up


class Cam:
    def __init__(self, pos, pitch, yaw, focal, near=None):
        self.pos = np.asarray(pos, float)
        self.pitch, self.yaw, self.focal = pitch, yaw, focal
        self.fwd, self.right, self.up = basis(pitch, yaw)
        self.fpx = focal/36.0*FW
        self.near = near if near is not None else max(0.01, 0.02*min(1.0, self.pos[2]))

    def to_cam(self, P):
        r = np.asarray(P, float)-self.pos
        return np.stack([r @ self.right, r @ self.up, r @ self.fwd], axis=-1)

    def px(self, P):
        """frame pixel coordinates (0,0 = frame top-left) and depth"""
        c = self.to_cam(P)
        z = c[..., 2]
        return 960+c[..., 0]/z*self.fpx, 540-c[..., 1]/z*self.fpx, z

    def from_px(self, x, y, depth):
        """world point at the given depth on the ray through frame pixel (x, y)"""
        cx = (x-960)/self.fpx*depth
        cy = (540-y)/self.fpx*depth
        return self.pos+self.right*cx+self.up*cy+self.fwd*depth

    def matrix(self):
        from mathutils import Matrix
        m = Matrix(((self.right[0], self.up[0], -self.fwd[0], self.pos[0]),
                    (self.right[1], self.up[1], -self.fwd[1], self.pos[1]),
                    (self.right[2], self.up[2], -self.fwd[2], self.pos[2]),
                    (0, 0, 0, 1)))
        return m

    def px_per_m(self, depth):
        return self.fpx/depth


# ---------------------------------------------------------------- fonts
class _FlatPen(BasePen):
    def __init__(self, glyphset, steps=6):
        super().__init__(glyphset)
        self.contours, self.cur, self.steps = [], [], steps

    def _moveTo(self, p):
        self.cur = [p]

    def _lineTo(self, p):
        self.cur.append(p)

    def _curveToOne(self, p1, p2, p3):
        p0 = self.cur[-1]
        for i in range(1, self.steps+1):
            t = i/self.steps; u = 1-t
            self.cur.append((u**3*p0[0]+3*u*u*t*p1[0]+3*u*t*t*p2[0]+t**3*p3[0],
                             u**3*p0[1]+3*u*u*t*p1[1]+3*u*t*t*p2[1]+t**3*p3[1]))

    def _qCurveToOne(self, p1, p2):
        p0 = self.cur[-1]
        for i in range(1, self.steps+1):
            t = i/self.steps; u = 1-t
            self.cur.append((u*u*p0[0]+2*u*t*p1[0]+t*t*p2[0], u*u*p0[1]+2*u*t*p1[1]+t*t*p2[1]))

    def _closePath(self):
        pts = []
        for p in self.cur:
            if not pts or abs(p[0]-pts[-1][0])+abs(p[1]-pts[-1][1]) > 1e-6:
                pts.append(p)
        if len(pts) > 1 and abs(pts[0][0]-pts[-1][0])+abs(pts[0][1]-pts[-1][1]) < 1e-6:
            pts.pop()
        # drop collinear points (polyfill dislikes them)
        out = []
        n = len(pts)
        for i in range(n):
            a, b, c = pts[i-1], pts[i], pts[(i+1) % n]
            cr = (b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0])
            if abs(cr) > 1e-9:
                out.append(b)
        if len(out) > 2:
            self.contours.append(out)
        self.cur = []

    _endPath = _closePath


class Font:
    """glyph outlines from a TTF. Sizes are given as the font's line height
    (ascender - descender + line gap), which is how the plan measures text."""
    def __init__(self, path, line_spacing=None):
        self.tt = TTFont(path)
        self.gs = self.tt.getGlyphSet()
        self.cmap = self.tt.getBestCmap()
        self.upm = self.tt['head'].unitsPerEm
        hh = self.tt['hhea']
        self.line_em = line_spacing if line_spacing else (hh.ascent-hh.descent+hh.lineGap)/self.upm
        self.asc = hh.ascent/self.upm
        self.cache = {}

    def glyph(self, ch):
        if ch in self.cache:
            return self.cache[ch]
        name = self.cmap.get(ord(ch))
        if name is None:
            name = self.cmap.get(ord('?'))
        pen = _FlatPen(self.gs)
        self.gs[name].draw(pen)
        adv = self.tt['hmtx'][name][0]/self.upm
        cont = [np.array(c, float)/self.upm for c in pen.contours]
        self.cache[ch] = (adv, cont)
        return self.cache[ch]

    def glyph_groups(self, ch):
        """the glyph as clean fill groups (outer ring + its holes) under the non-zero rule.
        Fonts often carry overlapping or self-intersecting contours, which an even-odd
        fill (what GP does) would punch holes into; so the outline is re-noded and every
        face kept whose winding number is non-zero."""
        key = ('g', ch)
        if key in self.cache:
            return self.cache[key]
        adv, conts = self.glyph(ch)
        if not conts:
            self.cache[key] = (adv, []); return self.cache[key]
        from shapely.geometry import MultiLineString, Polygon, MultiPolygon
        from shapely.ops import unary_union, polygonize

        def winding(pt, c):
            x, y = pt; wn = 0; n = len(c)
            for i in range(n):
                x1, y1 = c[i]; x2, y2 = c[(i+1) % n]
                cr = (x2-x1)*(y-y1)-(x-x1)*(y2-y1)
                if y1 <= y < y2 and cr > 0:
                    wn += 1
                elif y2 <= y < y1 and cr < 0:
                    wn -= 1
            return wn
        lines = MultiLineString([np.vstack([c, c[:1]]).tolist() for c in conts])
        faces = list(polygonize(unary_union(lines)))
        keep = []
        for f in faces:
            rp = f.representative_point()
            if sum(winding((rp.x, rp.y), c) for c in conts) != 0:
                keep.append(f)
        geom = unary_union(keep) if keep else None
        groups = []
        if geom is not None:
            polys = [geom] if isinstance(geom, Polygon) else list(getattr(geom, 'geoms', []))
            for pg in polys:
                if pg.area <= 0:
                    continue
                g = [np.array(pg.exterior.coords[:-1])]
                g += [np.array(r.coords[:-1]) for r in pg.interiors]
                groups.append(g)
        self.cache[key] = (adv, groups)
        return self.cache[key]

    def width(self, s, line_h):
        em = line_h/self.line_em
        return sum(self.glyph(ch)[0] for ch in s)*em

    def cap_height(self, line_h):
        em = line_h/self.line_em
        os2 = self.tt['OS/2']
        return getattr(os2, 'sCapHeight', 0.7*self.upm)/self.upm*em


# ---------------------------------------------------------------- canvas
class Canvas:
    """collects strokes for one board, then writes them into one GP object."""
    def __init__(self, cam):
        self.cam = cam
        self.items = []
        self.fid = 1
        self.notes = []          # measured values for boards-notes
        self.measures = []       # must-read text, measured as em (px on the 1080p frame)

    # ---- low level
    def _clip_poly(self, C):
        """clip to the near plane and to the canvas frustum (+300 px), so no fill vertex lies
        far off screen (GP fills render wrongly when a triangle has vertices far off canvas)"""
        n = self.cam.near
        # fills stay 30 px inside the canvas edge (in the margin): GP mis-draws fills whose
        # vertices touch the frustum edge (wedges, translucent triangles)
        a = (W/2-30)/self.cam.fpx
        b = (H/2-30)/self.cam.fpx
        planes = [lambda p: p[2]-n, lambda p: a*p[2]-p[0], lambda p: a*p[2]+p[0],
                  lambda p: b*p[2]-p[1], lambda p: b*p[2]+p[1]]
        poly = list(C)
        for f in planes:
            if len(poly) < 3:
                return None
            out = []
            m = len(poly)
            for i in range(m):
                p0, p1 = poly[i], poly[(i+1) % m]
                f0, f1 = f(p0), f(p1)
                if f0 >= 0:
                    out.append(p0)
                if (f0 >= 0) != (f1 >= 0):
                    t = f0/(f0-f1)
                    out.append(p0+(p1-p0)*t)
            poly = out
        return np.array(poly) if len(poly) >= 3 else None

    @staticmethod
    def _clean(P):
        """drop repeated and collinear points of a clipped polygon (GP's fill triangulation
        breaks on them: a missing wedge)"""
        P = [np.asarray(p, float) for p in P]
        out = []
        for p in P:
            if not out or np.linalg.norm(p-out[-1]) > 1e-7*max(1.0, abs(p[2])):
                out.append(p)
        if len(out) > 1 and np.linalg.norm(out[0]-out[-1]) <= 1e-7*max(1.0, abs(out[0][2])):
            out.pop()
        changed = True
        while changed and len(out) > 3:
            changed = False
            for i in range(len(out)):
                a, b, c = out[i-1], out[i], out[(i+1) % len(out)]
                cr = np.linalg.norm(np.cross(b-a, c-b))
                if cr <= 1e-9*max(np.linalg.norm(b-a)*np.linalg.norm(c-b), 1e-30):
                    out.pop(i)
                    changed = True
                    break
        return np.array(out) if len(out) >= 3 else None

    def _tiles(self, Cc, tile=480.0):
        """split a large clipped fill into screen tiles (GP's fill triangulation of a big polygon
        that spans most of the canvas can drop a triangle: a diagonal gap in the fill)"""
        x = Cc[:, 0]/Cc[:, 2]*self.cam.fpx
        y = Cc[:, 1]/Cc[:, 2]*self.cam.fpx
        if not TRI_MODE:      # no tiling: the wedges were fills touching the canvas edge (see _clip_poly)
            q = self._clean(Cc)
            return [q] if q is not None else []
        if TRI_MODE:
            q = self._clean(Cc)
            if q is None:
                return []
            return [np.array([q[0], q[i], q[i+1]]) for i in range(1, len(q)-1)]
        out = []
        f = self.cam.fpx
        for x0 in np.arange(np.floor(x.min()/tile)*tile, x.max(), tile):
            for y0 in np.arange(np.floor(y.min()/tile)*tile, y.max(), tile):
                a0, a1, b0, b1 = x0/f, (x0+tile)/f, y0/f, (y0+tile)/f
                planes = [lambda p, a0=a0: p[0]-a0*p[2], lambda p, a1=a1: a1*p[2]-p[0],
                          lambda p, b0=b0: p[1]-b0*p[2], lambda p, b1=b1: b1*p[2]-p[1]]
                poly = list(Cc)
                for fn in planes:
                    if len(poly) < 3:
                        break
                    o = []
                    m = len(poly)
                    for i in range(m):
                        p0, p1 = poly[i], poly[(i+1) % m]
                        f0, f1 = fn(p0), fn(p1)
                        if f0 >= 0:
                            o.append(p0)
                        if (f0 >= 0) != (f1 >= 0):
                            t = f0/(f0-f1)
                            o.append(p0+(p1-p0)*t)
                    poly = o
                if len(poly) >= 3:
                    q = self._clean(poly)
                    if q is not None:
                        out.append(q)
        return out

    def _clip_line(self, C):
        n = self.cam.near
        runs, cur = [], []
        for i in range(len(C)):
            p = C[i]
            if p[2] >= n:
                if i > 0 and C[i-1][2] < n:
                    a = C[i-1]; t = (n-a[2])/(p[2]-a[2]); cur.append(a+(p-a)*t)
                cur.append(p)
            else:
                if cur:
                    a = C[i-1]; t = (n-a[2])/(p[2]-a[2]); cur.append(a+(p-a)*t)
                    runs.append(np.array(cur)); cur = []
        if len(cur) >= 2:
            runs.append(np.array(cur))
        return [r for r in runs if len(r) >= 2]

    def _visible(self, C, slack=200):
        z = C[:, 2]
        x = C[:, 0]/z*self.cam.fpx
        y = C[:, 1]/z*self.cam.fpx
        hw, hh = W/2+slack, H/2+slack
        return not (np.all(x < -hw) or np.all(x > hw) or np.all(y < -hh) or np.all(y > hh))

    def clip_since(self, n0, region, depth_add=0.0):
        """revision 8 (R8-10): clip every item pushed since index n0 to a screen-space region (a shapely geometry in
        frame px), so a room can be drawn through a window opening; items are rebuilt on their rays at their mean depth"""
        from shapely.geometry import Polygon as _P, LineString as _L
        f = self.cam.fpx
        keep = self.items[:n0]
        for it in self.items[n0:]:
            C = it['C']
            z = C[:, 2]
            if np.any(z <= 1e-6):
                continue
            xs = 960+C[:, 0]/z*f; ys = 540-C[:, 1]/z*f
            zm = float(np.mean(z))
            if it['kind'] == 'fill':
                try:
                    g = _P(list(zip(xs, ys))).buffer(0).intersection(region)
                except Exception:
                    continue
                geoms = [g] if g.geom_type == 'Polygon' else [q for q in getattr(g, 'geoms', []) if q.geom_type == 'Polygon']
                for q in geoms:
                    if q.is_empty or q.area < 0.05:
                        continue
                    pts = np.array(q.exterior.coords[:-1])
                    Cn = np.stack([(pts[:, 0]-960)/f*zm, (540-pts[:, 1])/f*zm, np.full(len(pts), zm)], axis=-1)
                    keep.append(dict(it, C=Cn, depth=it['depth']+depth_add))
            else:
                try:
                    g = _L(list(zip(xs, ys))).intersection(region)
                except Exception:
                    continue
                geoms = [g] if g.geom_type == 'LineString' else [q for q in getattr(g, 'geoms', []) if q.geom_type == 'LineString']
                for q in geoms:
                    if q.is_empty or len(q.coords) < 2:
                        continue
                    pts = np.array(q.coords)
                    Cn = np.stack([(pts[:, 0]-960)/f*zm, (540-pts[:, 1])/f*zm, np.full(len(pts), zm)], axis=-1)
                    keep.append(dict(it, C=Cn, depth=it['depth']+depth_add))
        self.items = keep

    def _push(self, kind, C, col, w, alpha, layer, depth, fid=None, soft=0.0):
        if depth is None:
            depth = float(np.mean(np.linalg.norm(C, axis=1)))
        self.items.append(dict(kind=kind, C=C, col=col, w=w, alpha=alpha, layer=layer,
                               depth=depth, fid=fid, soft=soft))

    # ---- world primitives
    def poly(self, P, fill=None, line=None, w=2.0, alpha=1.0, layer=5, depth=None, line_alpha=1.0, fid=None):
        C = self.cam.to_cam(np.asarray(P, float))
        if depth is None:
            depth = float(np.linalg.norm(np.mean(C, axis=0)))
        if fill:
            Cc = self._clip_poly(C)
            if Cc is not None and self._visible(Cc):
                if fid is None:
                    for piece in self._tiles(Cc):
                        self._push('fill', piece, fill, 0, alpha, layer, depth, self.fid); self.fid += 1
                else:
                    self._push('fill', Cc, fill, 0, alpha, layer, depth, fid)
        if line:
            closed = np.vstack([C, C[:1]])
            for run in self._clip_line(closed):
                if self._visible(run):
                    self._push('line', run, line, w, line_alpha, layer, depth-1e-6)

    def line(self, P, col, w=2.0, alpha=1.0, layer=5, depth=None, closed=False, soft=0.0):
        C = self.cam.to_cam(np.asarray(P, float))
        if depth is None:
            depth = float(np.linalg.norm(np.mean(C, axis=0)))
        if closed:
            C = np.vstack([C, C[:1]])
        for run in self._clip_line(C):
            if self._visible(run):
                self._push('line', run, col, w, alpha, layer, depth, soft=soft)

    def dot(self, P, col, w, layer=5, depth=None, alpha=1.0):
        """a round mark of w pixels at world point P (for beads under a few px)"""
        c = self.cam.to_cam(np.asarray(P, float))
        if c[2] < self.cam.near:
            return
        d = c[2]
        off = self.cam.right*0.25*w/self.cam.fpx*d
        self.line([np.asarray(P)-off, np.asarray(P)+off], col, w, alpha=alpha, layer=layer, depth=depth)

    def sd(self):
        """depth for screen-space strokes: draw order is 2D, so only the clip start matters"""
        return max(2.0, self.cam.near*4)

    # ---- screen-space primitives (frame px; placed on the ray at a chosen depth)
    def spoly(self, XY, fill=None, line=None, w=2.0, alpha=1.0, layer=0, depth=None, sd=None, fid=None):
        sd = sd if sd is not None else self.sd()
        # the screen plane is tilted slightly about the camera's right axis: a fill plane whose
        # normal ties two world axes (pitch exactly 45 deg) breaks GP's fill triangulation
        P = [self.cam.from_px(x, y, sd*(1+TILT*(y-540)/1080)) for (x, y) in XY]
        if depth is None:
            depth = 1e12 if layer == 0 else 0.0
        self.poly(P, fill=fill, line=line, w=w, alpha=alpha, layer=layer, depth=depth, fid=fid)

    def sline(self, XY, col, w=2.0, alpha=1.0, layer=0, depth=None, sd=None, closed=False, soft=0.0):
        sd = sd if sd is not None else self.sd()
        P = [self.cam.from_px(x, y, sd) for (x, y) in XY]
        if depth is None:
            depth = 1e12 if layer == 0 else 0.0
        self.line(P, col, w, alpha=alpha, layer=layer, depth=depth, closed=closed, soft=soft)

    # ---- text
    def text(self, s, font, origin, u, v, line_h, col, align='center', layer=5, depth=None,
             alpha=1.0, valign='baseline', measure=None, lead=1.0, halo=None):
        """text on the plane (origin, u right, v up); line_h is the font's line height in
        metres. Multiple lines with '\\n'. Returns the text's (width, height) in metres.
        halo=(colour, alpha): a soft dark glow hugging the glyphs (animatic v4: legibility of light words over
        the cloud's textured underside), drawn as copies of the glyphs behind them, offset round three rings
        of 0.05, 0.10 and 0.16 em, sixteen directions each, alpha falling outward; it reaches the 9 px ring
        that the contrast measure reads round the glyphs at em 60-90 px"""
        origin, u, v = np.asarray(origin, float), np.asarray(u, float), np.asarray(v, float)
        u = u/np.linalg.norm(u); v = v/np.linalg.norm(v)
        em = line_h/font.line_em
        lines = s.split('\n')
        wmax = max(font.width(l, line_h) for l in lines)
        total_h = line_h*lead*len(lines)
        if valign == 'center':
            y0 = total_h/2-font.asc*em*0.92
        elif valign == 'top':
            y0 = -font.asc*em
        else:
            y0 = 0.0
        if depth is None:
            depth = float(np.linalg.norm(self.cam.to_cam(origin)))
        rings = [(0.0, 0.0, col, alpha, depth)]
        if halo:
            hc, ha = halo
            rings = []
            for (r, a_, dd) in ((0.16, 0.16, 0.012), (0.10, 0.22, 0.011), (0.05, 0.30, 0.010)):
                for k in range(16):
                    th = 2*math.pi*(k+0.5*(r == 0.10))/16
                    rings.append((r*math.cos(th), r*math.sin(th), hc, ha*a_*0.75*alpha, depth+dd))
            rings.append((0.0, 0.0, col, alpha, depth))
        for (ox, oy, cc, aa, dp) in rings:
            for li, l in enumerate(lines):
                wl = font.width(l, line_h)
                x = {'center': -wl/2, 'left': 0.0, 'right': -wl}[align]
                y = y0-li*line_h*lead
                for ch in l:
                    adv, groups = font.glyph_groups(ch)
                    for grp in groups:
                        fid = self.fid; self.fid += 1
                        for c in grp:
                            P = origin[None, :]+np.outer(x+ox*em+c[:, 0]*em, u)+np.outer(y+oy*em+c[:, 1]*em, v)
                            self.poly(P, fill=cc, alpha=aa, layer=layer, depth=dp, fid=fid)
                    x += adv*em
        if measure:
            # measured from the text's left end on its first baseline, whatever the alignment
            x0 = {'center': -wmax/2, 'left': 0.0, 'right': -wmax}[align]
            self.measure_em(measure, origin+u*x0+v*y0, u, v, em, wmax)
        return wmax, total_h

    def measure_em(self, name, origin, u, v, em, wmax):
        """revision 5 (§2.3 rule 2): must-read text is measured as its font size (em) on the
        1080p frame: the on-screen length of one em along the text's up direction (on a plane
        seen at an angle, its foreshortened height)"""
        c = self.cam.to_cam(origin)
        if c[2] <= 0:
            return
        a = np.array(self.cam.px(origin)[:2]); b = np.array(self.cam.px(origin+v*em)[:2])
        e = np.array(self.cam.px(origin+u*wmax)[:2])
        em_px = float(np.linalg.norm(b-a)); w_px = float(np.linalg.norm(e-a))
        xs = [a[0], b[0], e[0]]; ys_ = [a[1], b[1], e[1]]
        if max(xs) < 0 or min(xs) > 1920 or max(ys_) < 0 or min(ys_) > 1080:
            return                                   # not in the frame: nothing to read
        corners = [origin-v*em*0.3, origin+v*em*1.0, origin+u*wmax-v*em*0.3, origin+u*wmax+v*em*1.0]
        pc = np.array([self.cam.px(q)[:2] for q in corners])
        box = [round(float(pc[:, 0].min()), 1), round(float(pc[:, 1].min()), 1), round(float(pc[:, 0].max()), 1), round(float(pc[:, 1].max()), 1)]
        self.measures.append(dict(name=name, em=round(em_px, 1), width=round(w_px), dist=round(float(c[2]), 2), box=box))
        self.notes.append(f'{name}: em {em_px:.1f} px, width {w_px:.0f} px at {c[2]:.1f} m')

    def stext(self, s, font, x, y, px, col, align='left', layer=9, alpha=1.0):
        """screen-space text, px = line height in pixels, (x, y) = baseline start (frame px)"""
        sd = self.sd()
        k = sd/self.cam.fpx
        origin = self.cam.from_px(x, y, sd)
        return self.text(s, font, origin, self.cam.right, self.cam.up, px*k, col, align=align,
                         layer=layer, depth=0.0, alpha=alpha)

    # ---- emit to Blender
    def build(self, name, scene):
        gp = bpy.data.grease_pencils.new(name)
        ob = bpy.data.objects.new(name, gp)
        scene.collection.objects.link(ob)
        ob.location = tuple(self.cam.pos)      # positions relative to the camera: full float precision
        ob.use_grease_pencil_lights = False
        mats = {}

        def mat(col, fill):
            key = (col, fill)
            if key not in mats:
                m = bpy.data.materials.new(f'{"F" if fill else "L"}{col}')
                bpy.data.materials.create_gpencil_data(m)
                g = m.grease_pencil
                c = hex2lin(col)
                g.color = c; g.fill_color = c
                g.show_stroke = not fill; g.show_fill = fill
                gp.materials.append(m)
                mats[key] = len(gp.materials)-1
            return mats[key]

        layer = gp.layers.new('board')
        d = layer.frames.new(1).drawing
        items = sorted(self.items, key=lambda it: (it['layer'], -it['depth']))
        sizes = [len(it['C']) for it in items]
        if not sizes:
            return ob
        d.add_strokes(sizes)
        npts = sum(sizes)
        pos = np.zeros((npts, 3)); rad = np.zeros(npts); opa = np.ones(npts)
        cyc = np.zeros(len(items), bool); mi = np.zeros(len(items), int)
        fid = np.zeros(len(items), int); fop = np.ones(len(items)); soft = np.zeros(len(items))
        k = 0
        cam = self.cam
        for i, it in enumerate(items):
            C = it['C']; n = len(C)
            Pw = np.outer(C[:, 0], cam.right)+np.outer(C[:, 1], cam.up)+np.outer(C[:, 2], cam.fwd)
            pos[k:k+n] = Pw
            if it['kind'] == 'fill':
                rad[k:k+n] = C[:, 2]*0.5/cam.fpx
                cyc[i] = True; mi[i] = mat(it['col'], True); fid[i] = it['fid']; fop[i] = it['alpha']
                opa[k:k+n] = it['alpha']          # revision 8: a translucent fill's edge is as translucent as its fill
            else:
                rad[k:k+n] = C[:, 2]*0.5*it['w']/cam.fpx
                opa[k:k+n] = it['alpha']; mi[i] = mat(it['col'], False); fid[i] = 0
                soft[i] = it['soft']
            k += n

        def A(name, typ, dom):
            a = d.attributes.get(name)
            return a if a is not None else d.attributes.new(name, typ, dom)
        d.attributes['position'].data.foreach_set('vector', pos.ravel())
        A('radius', 'FLOAT', 'POINT').data.foreach_set('value', rad)
        A('opacity', 'FLOAT', 'POINT').data.foreach_set('value', opa)
        A('cyclic', 'BOOLEAN', 'CURVE').data.foreach_set('value', cyc)
        A('material_index', 'INT', 'CURVE').data.foreach_set('value', mi)
        A('fill_id', 'INT', 'CURVE').data.foreach_set('value', fid)
        A('fill_opacity', 'FLOAT', 'CURVE').data.foreach_set('value', fop)
        # explicit zero vertex and fill colours, so GP mixes nothing into a stroke's material colour
        A('fill_color', 'FLOAT_COLOR', 'CURVE').data.foreach_set('color', np.zeros(len(items)*4))
        A('vertex_color', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.zeros(npts*4))
        if soft.any():
            A('softness', 'FLOAT', 'CURVE').data.foreach_set('value', soft)
        return ob


def setup_scene(name, cam, clip_end=None):
    sc = bpy.data.scenes.new(name)
    sc.render.engine = 'BLENDER_WORKBENCH'
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = 'Standard'
    sc.display.render_aa = '8'
    sc.render.image_settings.file_format = 'JPEG'
    sc.render.image_settings.quality = 90
    w = bpy.data.worlds.new(name+'_w'); sc.world = w; w.color = hex2lin('#F4F1EA')[:3]
    cd = bpy.data.cameras.new(name+'_cam')
    cd.lens = cam.focal; cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = SENSOR_W
    cd.clip_start = cam.near*0.5
    cd.clip_end = clip_end if clip_end else 1e7
    co = bpy.data.objects.new(name+'_cam', cd)
    sc.collection.objects.link(co)
    co.matrix_world = cam.matrix()
    sc.camera = co
    return sc
