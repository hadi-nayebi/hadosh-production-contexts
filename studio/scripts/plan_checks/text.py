"""Text widths measured from the font files (A9) and the hero line's bead row.

Line height = the font's line spacing (ascender - descender + line gap in hhea),
so a width in px at a given line height is advance_sum / line_spacing * px.
"""
import sys
from fontTools.ttLib import TTFont

LORA = '/home/claude/q4/wt/assets/fonts/Lora-SemiBold.ttf'
HAND = '/mnt/skills/examples/canvas-design/canvas-fonts/NothingYouCouldDo-Regular.ttf'

class Face:
    def __init__(self, path):
        f = TTFont(path)
        self.cmap = f.getBestCmap()
        self.hmtx = f['hmtx']
        hh = f['hhea']
        self.upm = f['head'].unitsPerEm
        self.spacing = hh.ascent - hh.descent + hh.lineGap
        self.kern = None
    def adv(self, ch):
        g = self.cmap.get(ord(ch))
        if g is None:
            raise KeyError(ch)
        return self.hmtx[g][0]
    def width(self, s, px):
        return sum(self.adv(c) for c in s)/self.spacing*px
    def centres(self, s, parts, px):
        """centre x (px) of each consecutive substring in parts, inside s"""
        out, pos = [], 0
        for p in parts:
            i = s.index(p, pos)
            a = self.width(s[:i], px); b = self.width(s[:i+len(p)], px)
            out.append((a+b)/2); pos = i+len(p)
        return out

lora, hand = Face(LORA), Face(HAND)

def bead_row(glyph_px):
    """beads (1.15 x line height) centred on their tokens' glyph centres in the
    one-line 'hamburger near me?'; returns row width and the smallest gap"""
    s = 'hamburger near me?'
    toks = ['ham', 'bur', 'ger', 'near', 'me', '?']
    c = lora.centres(s, toks, glyph_px)
    d = 1.15*glyph_px
    gaps = [c[i+1]-c[i]-d for i in range(len(c)-1)]
    return c[-1]-c[0]+d, min(gaps), gaps

if __name__ == '__main__':
    print('Lora SemiBold line spacing (units)', lora.spacing, 'upm', lora.upm,
          '=', round(lora.spacing/lora.upm, 3), 'em')
    rows = [('hamburger', 105, 653), ('near me?', 105, 653), ('hamburger near me?', 105, 1728),
            ('384,400 km', 73, 514), ('to the Moon.', 73, 514), ('Running late.', 73, 514),
            ('12-month lease', 73, 514), ("60 days' notice", 73, 514),
            ('I arrive', 73, 514), ('on Tuesday.', 73, 514),
            ('Chapter One. It rained.', 130, 1728), ('How do I fix a leaking tap?', 130, 1728),
            ('Once there was a lighthouse', 130, 1728), ('Paris is the capital of France.', 130, 1728),
            ('Preheat the oven to 180 °C.', 130, 1728), ('Great hotel, friendly staff.', 130, 1728),
            ('Meet me by the river', 105, 1728), ('at six.', 105, 1728), ('river', 105, 1728),
            ('The cat sat on the mat.', 80, 1728), ('Die Katze saß auf der Matte.', 80, 1728),
            ('Le chat était assis sur le tapis.', 80, 1728), ('She poured coffee into her ___', 80, 1728)]
    for s, px, lim in rows:
        w = lora.width(s, px)
        print(f'Lora {s!r:36} at {px:3d} px: {w:6.0f} px (limit {lim}) {"ok" if w <= lim else "OVER"}')
    w = hand.width('Llego el martes.', 73)
    print(f'Nothing You Could Do {"Llego el martes."!r} at 73 px: {w:.0f} px (limit 514)',
          '| line spacing', round(hand.spacing/hand.upm, 3), 'em')
    for g in (78, 76, 75):
        W, gmin, gaps = bead_row(g)
        print(f'bead row at glyph {g} px: width {W:.0f} px, beads {1.15*g:.0f} px, gaps',
              [round(x) for x in gaps])

TOKENS = ['ham', 'bur', 'ger', 'near', 'me', '?']

def capsule_row(glyph_px, gap=0.3):
    """revision 3 layout: a bead that carries a glyph is a capsule whose height is
    the bead diameter (1.15 x line height) and whose length is its glyph's width
    plus 0.35 line height (never shorter than its height); gaps of 0.3 bead height"""
    d = 1.15*glyph_px
    lens = [max(d, lora.width(t, glyph_px) + 0.35*glyph_px) for t in TOKENS]
    return sum(lens) + gap*d*(len(lens)-1), lens, d

if __name__ == '__main__':
    for g in (78, 76, 75):
        W, lens, d = capsule_row(g)
        print(f'capsule row at glyph {g} px: height {d:.0f} px, lengths {[round(x) for x in lens]}, '
              f'gaps {0.3*d:.0f} px, row {W:.0f} px (title-safe 1,728)')
