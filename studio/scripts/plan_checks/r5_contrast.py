"""Revision 5: contrast (WCAG 2.2 relative luminance) for every must-read and recognition
item, including the hero line and "river" against what is behind them now that the deck
has no visible end (rules fault F16: the line crossed the peach afterglow at 1.5-1.6:1).
Run: python3 r5_contrast.py
"""
from colours import lum, ratio

def mix(a, b, wa):
    """linear-light mix of two sRGB colours (wa of a)"""
    la, lb = lum(a), lum(b)
    return wa*la+(1-wa)*lb

def r_l(l1, l2):
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi+0.05)/(lo+0.05)

CREAM, INK, HONEY, UNDER = '#F3E6C8', '#3A2E26', '#E8A94A', '#8A5A14'
PEACH, LAVENDER = '#F2B48C', '#A79BC8'          # the dusk sky's afterglow and overhead lavender (style frames)
if __name__ == '__main__':
    print('hero line and "river" (cream):')
    print(f'  on the shaded underside #8A5A14 (luminance {lum(UNDER):.3f}): {ratio(CREAM, UNDER):.2f}:1 (>= 4.5 passes)')
    print(f'  the underside with the mist pass capped at luminance 0.13 toward the horizon: {r_l(lum(CREAM), 0.13):.2f}:1')
    print(f'  on peach afterglow {PEACH} (revision 4 risk; now only a band under 1.3 deg, 5.5 deg below the glyphs): {ratio(CREAM, PEACH):.2f}:1 (never behind text)')
    print(f'  on lavender sky {LAVENDER}: {ratio(CREAM, LAVENDER):.2f}:1 (never behind text)')
    print(f'  on the opening block\'s shaded facade (luminance <= 0.12 in the style frames): {r_l(lum(CREAM), 0.12):.2f}:1')
    print('room answers (cream) in the window openings: the room behind the text zone is held at luminance <= 0.12')
    print(f'  {r_l(lum(CREAM), 0.12):.2f}:1')
    paper = mix(CREAM, HONEY, 0.6)
    print(f'the strip: ink {INK} on paper-light (cream at 60 %) over the honey-lit face: background {paper:.3f}: {r_l(lum(INK), paper):.2f}:1')
    print(f'  the tidemark, deep honey-brown {UNDER} on that paper-light: {r_l(lum(UNDER), paper):.2f}:1 (graphic, 3:1 passes); '
          f'the glint warm-white #FFF4E0 is the brightest pixel in frame while it runs')
    for a, ca, b, cb in [('capsule glyph', INK, 'honey core', HONEY), ('marker', INK, 'board #F2F0EA', '#F2F0EA'),
                         ('"cup"', UNDER, 'board #F2F0EA', '#F2F0EA'), ('attention arcs #B9772A', '#B9772A', 'board', '#F2F0EA'),
                         ('paper title (Times Bold, near black #1A1A1A)', '#1A1A1A', 'lamp-lit paper #F4EEE2', '#F4EEE2')]:
        print(f'{a:45s} on {b:20s} {ratio(ca, cb):5.2f}:1')
    print('the words an attention arc lands on brighten from ink to deep honey #8A5A14 on the board: '
          f'{ratio(UNDER, "#F2F0EA"):.2f}:1 (still >= 4.5)')
