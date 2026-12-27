"""Revision 8: contrast for the hero line, "hamburger" and "river" by placement, with no halo (V4-10; plan §2.3 rule 3).

Run: python3 r8_contrast.py           (output: out_rev8/r8_contrast.txt)

Animatic v4 passed 4.5:1 against the ring of pixels round the glyphs only through a dark glow drawn behind the glyphs,
which §2.3 rule 3 forbids. Without it the editor measured 3.7:1 (the hero line, 0:06.4) and 4.15:1 ("river", 2:23.2)
at the ring's 95th percentile: the textured underside behind them (its glow pockets, its lit lobe edges) was brighter
than the plan's 0.13 cap. Revision 8 keeps the rule and darkens the background instead, only where it matters:
inside each text's clear zone (its glyph box plus one em on screen, the zone that already keeps out rising words,
threads and beads), the underside's 95th-percentile luminance is held to 0.11 or less (no glow pocket, no lit lobe
edge, no wisp inside the zone; the mist cap holds the zone's far field down), and the zone's edge is feathered over
one more em so no dark patch shows. Printed: the cream's luminance, the background each ratio needs, the v4 rings
without the halo, and revision 8's figures.
"""
import os
from colours import lum
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out_rev8', 'r8_contrast.txt')
L = []
def say(s=''): print(s); L.append(s)
Lc = lum('#F3E6C8')
need = lambda r: (Lc+0.05)/r - 0.05
ratio = lambda lb: (Lc+0.05)/(lb+0.05)
say('Revision 8: text contrast by placement, no halo (r8_contrast.py)')
say(f'cream #F3E6C8 relative luminance {Lc:.3f}; the background needed for 4.5:1 is {need(4.5):.3f} or darker, for 5.0:1 {need(5.0):.3f}')
for name, r in (('the hero line at 0:06.4 (v4, no halo)', 3.70), ('"river" at 2:23.2 (v4, no halo)', 4.15)):
    say(f'  {name}: {r:.2f}:1, so the ring\'s 95th percentile was luminance {need(r):.3f}')
say(f'  the plan\'s underside cap 0.13 (#8A5A14 = {lum("#8A5A14"):.3f}) gives {ratio(0.13):.2f}:1 at the mean, but its pockets and lit lobe edges reach')
say('  the v4 rings\' 0.18 / 0.155: the cap held on average, not at the 95th percentile, which is what the ring measure reads.')
for lb in (0.11, 0.10):
    say(f'revision 8: the clear zone\'s 95th percentile at {lb:.2f} gives {ratio(lb):.2f}:1 (design margin over 4.5:1)')
say(f'  a deep honey at that luminance: #7E5110 = {lum("#7E5110"):.3f}, #7A4E10 = {lum("#7A4E10"):.3f} (the same hue as the underside, darker)')
say('  the zone: glyph box + 1 em, feathered over 1 more em to the surrounding 0.13; no glow pocket inside it (the hero line\'s own')
say('  entry pocket brightens only after the split, round the capsules, whose ink is on honey: 6.4:1); no rising word, thread or bead')
say('  (the culling of revisions 6-7); the afterglow band stays 0.66 em or more below the hero line\'s glyphs (r8_camstop, r7_act1).')
with open(OUT, 'w') as fh: fh.write('\n'.join(L)+'\n')
