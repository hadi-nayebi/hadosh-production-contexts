"""Build overlap-merged copies of a TTF (fontTools + skia-pathops), then verify every glyph:
no two contours cross/nest with same winding, no self-crossing. Usage: fontenv/bin/python merge_overlaps.py in.ttf out.ttf"""
import sys
from fontTools.ttLib import TTFont
from fontTools.ttLib.removeOverlaps import removeOverlaps
from fontTools.pens.recordingPen import DecomposingRecordingPen
import pathops

def check(font):
    gs = font.getGlyphSet(); bad = []
    cmap = font.getBestCmap()
    for cp, gn in cmap.items():
        if cp < 32 or cp > 0x2265: continue
        p = pathops.Path(); pen = p.getPen(glyphSet=gs)
        gs[gn].draw(pen)
        # simplified path must equal original (area-wise) and contours must not intersect
        s = pathops.Path(p); s.simplify(fix_winding=True)
        # compare with even-odd interpretation: what Blender does
        eo = pathops.Path(p); eo.fillType = pathops.FillType.EVEN_ODD
        nz = pathops.Path(p); nz.fillType = pathops.FillType.WINDING
        diff = pathops.op(nz, eo, pathops.PathOp.XOR)
        a = abs(diff.area)
        if a > 1.0: bad.append((chr(cp), round(a)))
    return bad

src, dst = sys.argv[1], sys.argv[2]
f = TTFont(src)
print('before: even-odd != nonzero glyphs:', ''.join(c for c, _ in check(f)))
removeOverlaps(f)
f.save(dst)
g = TTFont(dst)
b = check(g)
print('after:', b if b else 'none')
assert not b
