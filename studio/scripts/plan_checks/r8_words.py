"""Revision 8: what rising and arriving words look like at each size (story #2, V4-11, V4-24, line 38), and the rewind's
pace (story #6, line 26). Run: python3 r8_words.py   (output: out_rev8/r8_words.txt)

1. The rising words (§2.1 Word): a word's line height is its height above the ground / 45; its em is line height / 1.28.
   Revision 8 draws a rising word by its em on screen (never a dash with upright ticks, which read as ships):
   em 20 px or more: real short words in Lora SemiBold cream ("rain?", "hola", "translate this", "2 cups", "bus times",
   "merci", "is it open?", "定食", "ok!"), readable; 8-20 px: word-shaped cream blocks (rounded ends, a varied x-height
   band with two or three ascender and descender bumps, word gaps), 2-4 words to a line; under 8 px: soft cream motes,
   fading into the underside's glow; all of them together cover 3 % of the underside or less, so it reads as cloud.
   Printed: the distance at which a rising word at a given height reaches each class, for the lenses that see them.
2. The son's reply (line 38) and the old town's text inside the 2017 room (line 33): their em on screen.
3. The rewind (line 26): the threads in frame, from dense rain to the one thread left, over 1.25 s (was about 0.5 s).
"""
import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out_rev8', 'r8_words.txt')
L = []
def say(s=''): print(s); L.append(s)
pxpm = lambda d, f: 1080*f/(20.25*d)
say('Revision 8: words by size, and the rewind\'s pace (r8_words.py)\n')
say('1. a rising word\'s em on screen (px at 1080p) by its height and its distance from the lens')
for f in (35.0, 42.0, 45.0, 24.0):
    row = []
    for h in (30.0, 60.0, 120.0, 300.0):
        em_m = h/45.0/1.28
        d20 = em_m*pxpm(1.0, f)/20.0; d8 = em_m*pxpm(1.0, f)/8.0
        row.append(f'h {h:3.0f} m: real words within {d20:5.0f} m, blocks to {d8:5.0f} m, motes beyond')
    say(f'  {f:.0f} mm: ' + '; '.join(row))
say('  so in line 2 (C1, 35-42 mm) the words rising from the nearest blocks (within 100-250 m) are readable short words,')
say('  the rest word-shaped blocks and, far off, motes: a word is always a word-shape, never a dash with ticks.')
say('\n2. the son\'s reply and the room stream')
em_m = 22.0/45.0/1.28
for d in (11.0, 10.6, 10.2):
    say(f'  line 38, the reply at window scale (line height 0.489 m, em {em_m:.3f} m) at {d} m on 42 mm: em {em_m*pxpm(d, 42.0):.0f} px '
        f'(recognition text: "Bus 12 at 7:40." in two short lines, cream, rising 0.3 m off his phone and held 1.2 s, then shrinking onto it)')
for d in (2.0, 3.0, 4.5, 6.0):
    say(f'  line 33, a block of 1-3 real words inside the 2017 room (em 0.045 m) at {d} m on 65 mm: em {0.045*pxpm(d, 65.0):.0f} px')
say('  (the WMT 2014 sets\' languages: English, German, French fragments: "the house", "das Haus", "la maison", "is open", "ist offen")')
say('\n3. the rewind: threads in frame (share of those raining at 1:23.61)')
sched = [(83.61, 1.00), (83.90, 0.78), (84.20, 0.50), (84.50, 0.22), (84.70, 0.08), (84.86, 0.0)]
for t, s in sched:
    say(f'  1:{t-60:05.2f}  {s*100:3.0f} %')
say('  the near threads (the frame\'s bottom edge and sides) lift first, the far ones last; each tip climbs its thread at 368-805 px/s;')
say('  dense rain to the one thread left takes 1.25 s (1:23.61-1:24.86), over 1 s, and the thread left leads on to the window.')
with open(OUT, 'w') as fh: fh.write('\n'.join(L)+'\n')
