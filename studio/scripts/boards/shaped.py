"""Shaped text for the strip of real public text (revision 5, R5-8): Arabic joined right to
left, Devanagari with its conjuncts and vowel signs, Chinese from a .ttc, all through
HarfBuzz (uharfbuzz), so every snippet is correctly written. Glyph outlines come from
fontTools, filled under the non-zero rule (as gpdraw.Font does), and may be clipped to a
height on their plane (the strip filling up from its foot)."""
import numpy as np
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from gpdraw import _FlatPen


def groups_from_contours(conts):
    from shapely.geometry import MultiLineString, Polygon
    from shapely.ops import unary_union, polygonize
    if not conts:
        return None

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
    keep = [f for f in faces if sum(winding((f.representative_point().x, f.representative_point().y), c) for c in conts) != 0]
    return unary_union(keep) if keep else None


class ShapedFont:
    def __init__(self, path, index=0):
        self.path = path
        self.tt = TTFont(path, fontNumber=index) if path.endswith('.ttc') else TTFont(path)
        self.gs = self.tt.getGlyphSet()
        self.upm = self.tt['head'].unitsPerEm
        blob = hb.Blob.from_file_path(path)
        self.hbfont = hb.Font(hb.Face(blob, index))
        self.cache = {}

    def shape(self, s):
        buf = hb.Buffer()
        buf.add_str(s)
        buf.guess_segment_properties()
        hb.shape(self.hbfont, buf, {})
        out, x = [], 0.0
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            out.append((info.codepoint, (x+pos.x_offset)/self.upm, pos.y_offset/self.upm))
            x += pos.x_advance
        return out, x/self.upm

    def width_em(self, s):
        return self.shape(s)[1]

    def geom(self, gid):
        if gid in self.cache:
            return self.cache[gid]
        name = self.tt.getGlyphName(gid)
        pen = _FlatPen(self.gs)
        self.gs[name].draw(pen)
        g = groups_from_contours([np.array(c, float)/self.upm for c in pen.contours])
        self.cache[gid] = g
        return g

    def draw(self, cv, s, origin, u, v, em, col, depth=None, layer=5, alpha=1.0, align='left', vclip=None, measure=None):
        """s at font size em (metres) on the plane (origin = baseline start, u right, v up).
        vclip: only the part below this height above the baseline (metres), or between (lo, hi), is drawn."""
        from shapely.geometry import box, Polygon
        from shapely.affinity import translate
        origin, u, v = np.asarray(origin, float), np.asarray(u, float), np.asarray(v, float)
        glyphs, wem = self.shape(s)
        x0 = {'left': 0.0, 'center': -wem/2, 'right': -wem}[align]
        if vclip is not None and not isinstance(vclip, (tuple, list)):
            vclip = (-1e9, vclip)
        clip = box(-1e6, max(vclip[0]/em, -1e6), 1e6, min(vclip[1]/em, 1e6)) if vclip is not None else None
        for gid, gx, gy in glyphs:
            g = self.geom(gid)
            if g is None:
                continue
            g = translate(g, x0+gx, gy)
            if clip is not None:
                g = g.intersection(clip)
                if g.is_empty:
                    continue
            polys = [g] if isinstance(g, Polygon) else [p for p in getattr(g, 'geoms', []) if isinstance(p, Polygon)]
            for pg in polys:
                if pg.area <= 0:
                    continue
                fid = cv.fid; cv.fid += 1
                for ring in [pg.exterior]+list(pg.interiors):
                    c = np.array(ring.coords[:-1])
                    P = origin[None, :]+np.outer(c[:, 0]*em, u)+np.outer(c[:, 1]*em, v)
                    cv.poly(P, fill=col, alpha=alpha, layer=layer, depth=depth, fid=fid)
        if measure:
            cv.measure_em(measure, origin+u*x0*em, u, v, em, wem*em)
        return wem*em
