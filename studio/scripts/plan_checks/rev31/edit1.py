import re
P = '/home/claude/q4/wt/studio/02-boards/shot-plan.md'
s = open(P, encoding='utf-8').read()
def rep(old, new, count=1):
    global s
    n = s.count(old)
    assert n == count, (n, old[:90])
    s = s.replace(old, new)

# ---------- title ----------
rep('# Quadrillion: the shot plan (stage 2, boards and animatic), revision 3\n',
    '# Quadrillion: the shot plan (stage 2, boards and animatic), revision 3.1\n')

# ---------- fix 1: line 4, line 10, C2, K4, A3, R2 row ----------
rep('Line 4\'s composition is in frame 0:11.73-0:12.87 (1.1 s, on "by Google\'s own count").',
    'Line 4\'s composition was claimed in frame 0:11.73-0:12.87; revision 3.1 corrects this: in line 4 the far decks are only an edge sliver, and they are composed in line 10 (A3).')
rep('The deck\'s end, the gap and the far decks share the frame 0:11.73-0:12.87; after that the far decks are out of frame.',
    'Google\'s end enters at 0:11.73; the far decks show only as an edge sliver (880 px or more from centre) until 0:12.9, then leave the frame (A3).')
rep('From 0:11.7 the deck\'s end is in frame at the right, 0.45 km north of the river mouth; past a clear gap of open sky, two more decks of the same kind stand over the bay towns 4-6 km away, dimmed by distance. From 0:12.0 the camera turns a few degrees south, so by 0:13.0 those far decks have left the frame on the right while Google\'s end stays in it.',
    'From 0:11.7 the deck\'s end, 0.45 km north of the river mouth, enters at the right. It is inside title-safe from about 0:11.9, at 630-850 px right of centre, through the end of the line, with open sky beyond it: this coast\'s whole flow is one deck, and it ends. The far decks are not composed in this line. Their nearest corner never comes inside 880 px, so at most a dim sliver shows at the frame edge, and from 0:12.0 the turn south takes it out by 0:12.9.')
rep('The other decks show that there is more beyond Google. They carry no figures',
    'The other decks, composed in line 10, show that there is more beyond Google. They carry no figures')
rep('| "Google alone": all of this coast\'s flow is one company\'s connected system, and it is not the only one. |',
    '| "Google alone": this coast\'s whole flow is one company\'s connected system, and it has an end. |')
rep('Row 10 completes at 0:35.4 and a two-thirds row fills the gap left at the top by 0:35.9. All rows are the same size.',
    'Row 10 completes at 0:35.4 and a two-thirds row fills the gap left at the top by 0:35.9. All rows are the same size. At the right, past the deck\'s end (about 300-360 px right of centre) and a gap of open sky, the other decks stand dim over the bay towns (about 750 px right of centre, inside title-safe): Google alone is not all of it.')
rep('| "More than ten times": the month\'s wall holds more than ten copies of everything people have written. |',
    '| "More than ten times": the month\'s wall holds more than ten copies of everything people have written. "Google alone": past its end, other decks stand over other towns. |')
rep('The deck ends about 300 px right of centre; beyond it, open sky and the far decks, dim, at the right edge (about 750 px right of centre).',
    'The deck ends about 307 px right of centre; beyond it, a gap of open sky, then the far decks, dim, about 750 px right of centre (inside title-safe).')
rep('- Google\'s end enters the frame at 0:11.73, and the far decks leave it at 0:12.87. So line 4\'s composition (the end, the gap and the far decks) holds for 1.1 s, on "by Google\'s own count".',
    '''- Line 4, per frame (revision 3.1, from `c1_c2.py`'s far-deck geometry): Google's end enters the frame at 0:11.73 and is inside title-safe 0:11.87-0:13.07 (629-846 px right of centre through 0:12.87). The far decks' nearest corner never comes inside 880 px of centre (title-safe is 864 px) and leaves the frame at 0:12.9:

  | Time | Yaw | Google's end | Far decks' nearest corner | Gap |
  |---|---|---|---|---|
  | 0:11.75 | 0° | 925 px | 921 px | none (the corner is behind the end) |
  | 0:12.00 | 0° | 797 px | 896 px | 99 px |
  | 0:12.30 | 0.5° | 686 px | 880 px | 194 px |
  | 0:12.75 | 3.5° | 630 px | 929 px | 299 px |
  | 0:12.90 | 4.6° | 644 px | 961 px (out of frame) | - |

  So line 4 shows one deck that ends, not the far decks. **The composition test** is: Google's end, a gap of open sky and the far decks, all inside title-safe. Line 10 (0:29.5-0:36.0, yaw 0, 1,100 m out) passes it: Google's end at 303-364 px (13.3-15.9°), the far decks at 749-766 px, the gap at least 402 px. (`c1_c2.py`'s "line 4 composition" line tests only that both points are inside the frame, so its 0:11.73-0:12.87 is not this test.)''')
open(P, 'w', encoding='utf-8').write(s)
print('ok')
