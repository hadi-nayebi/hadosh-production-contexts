P = '/home/claude/q4/wt/studio/02-boards/shot-plan.md'
s = open(P, encoding='utf-8').read()
def rep(old, new, count=1):
    global s
    n = s.count(old); assert n == count, (n, old[:100]); s = s.replace(old, new)
lines = s.split('\n')
def row(prefix, new):
    global s, lines
    lines = s.split('\n')
    idx = [i for i, l in enumerate(lines) if l.startswith(prefix)]
    assert len(idx) == 1, (prefix, idx)
    lines[idx[0]] = new; s = '\n'.join(lines)

rep('the authors and abstract are soft (f/11, K10)', 'the authors and abstract are soft texture (f/11, K10)')

row('| 30 | 1:39.1-1:42.9 |', '| 30 | 1:39.1-1:42.9 | And learning to predict the next word offered a way into the patterns of language. | At the bottom of the board, under the translations (0.62-0.75 m up, 0.45-1.96 m from the south wall): "She poured coffee into her ___" in marker, while the camera begins its drift north. On "predict the next word" a single honey bead settles into the blank and opens into the word "cup" in deep honey (#8A5A14, §2.2). It stays honey: it is the prediction itself, not an answer delivered to anyone. The first token of the film\'s story is a predicted word. | C11 | "She poured coffee into her ___" (read 1:39.7-1:42.2), then "cup" (deep honey) | A single soft tone as "cup" appears. | A sentence with its next word missing, and the next word predicted. |')
rep('| 31 | 1:43.4-1:46.4 | So a team at Google built a new architecture around attention. | Further along: the architecture drawn in marker, two stacks of six layers each with a dashed link from the first stack into the second, as in the 2017 paper (§3.1).',
    '| 31 | 1:43.4-1:46.4 | So a team at Google built a new architecture around attention. | Further along, as the drift peaks (267 px/s, no text in this line): the architecture drawn in marker (2.15-2.90 m from the south wall, 0.62-1.55 m up), two stacks of six layers each with a dashed link from the first stack into the second, as in the 2017 paper (§3.1).')
rep('At the board\'s north end, a large circle drawn out of one layer of the diagram holds the same sentence: "She poured coffee into her ___".',
    'At the board\'s north end, an elliptical callout (1.8 × 0.7 m, 3.00-4.80 m from the south wall, 1.00-1.70 m up) drawn out of one layer of the diagram holds the same sentence (1.20-1.33 m up): "She poured coffee into her ___".')
rep('Then "cup" lands in the blank. [The weights are illustrative',
    'Then "cup" lands in the blank, in deep honey. [The weights are illustrative')
rep('| C11 | the sentence, then "cup" | - | The earlier words that matter',
    '| C11 | the sentence (read 1:46.9-1:48.7, then the arcs), then "cup" | - | The earlier words that matter')
rep('On "a model of language" the camera backs straight out east through the north east window and rises.',
    'On "a model of language" the camera backs straight out east through the north east window, between its two casement leaves opened flat against the brick, and rises.')

# §2.1 token glyph colour; §2.2 ink row and honey row
rep('a bead that carries a glyph stretches sideways into a capsule just long enough to hold it (glyph width + 0.35 line height), so no glyph is ever cut (A1).',
    'a bead that carries a glyph stretches sideways into a capsule just long enough to hold it (glyph width + 0.35 line height), so no glyph is ever cut (A1). Its glyph is dark warm ink #3A2E26, 6.4:1 against the honey core and 12.0:1 against the warm-white centre (#FFF4E0). A capsule\'s glyph is never cream (1.66:1 on honey). Any other choice must measure at least 4.5:1 against the capsule directly behind the glyph.')
rep('| Dark warm ink #3A2E26 | Ink in people\'s text, marker on the 2017 whiteboard | - | Readable on cream and white. It is the colour of writing. |',
    '| Dark warm ink #3A2E26 | Ink in people\'s text, marker on the 2017 whiteboard, the glyph a token carries | - | Readable on cream, white and honey (6.4:1 on #E8A94A). It is the colour of writing. |')
rep('"cup" on the 2017 board stays honey, because it is the prediction itself, not delivered to anyone. |',
    '"cup" on the 2017 board stays honey, because it is the prediction itself, not delivered to anyone; it is drawn in deep honey #8A5A14 (5.9:1 on white, 5.2:1 on the board\'s lit off-white #F2F0EA), the only honey text on a light ground, because #E8A94A on white is 2.06:1. |')

# §2.5 turn rates: image-speed report
rep('| Turn rates | Yaw ≤ 8°/s, pitch ≤ 10°/s, roll 0, each at its peak | Round 28 "whips too fast to read". |',
    '| Turn rates | Yaw ≤ 8°/s, pitch ≤ 10°/s, roll 0, each at its peak. The camera scan also reports each turn\'s image speed (°/s × focal, in px/s at the frame centre); C11\'s tilt is the one above 446 px/s and is tested in previz (§7) | Round 28 "whips too fast to read", which was a screen-speed fault. |')

# §3 2017 building
rep('Brick and sash windows. The **2017 building** is a three-storey brick office at -0.7 on the north bank (y +0.08), facing east along a riverside lane. Its east face has two lit sash windows on the second floor (floor at 7.0 m), a south one and a north one: each 1.0 m wide, sill at 7.9 m, head at 9.2 m (1.3 m clear), in a 0.3 m brick reveal. The office behind them is 8 m deep (east-west) and 5 m wide. The desk stands by the windows (top at 7.75 m), with the paper\'s title 0.6 m in from the window, and the whiteboard is on the west wall. |',
    'Brick and sash windows. The **2017 building** is a three-storey brick office at -0.7 on the north bank (y +0.08), facing east along a riverside lane. Its east face has two lit windows on the second floor (floor at 7.0 m), a south one and a north one: **side-hung casement windows, two leaves each, opened fully outward flat against the brick** (so nothing crosses the opening, and the leaves stay clear of the desk and the paper), each 1.0 m wide, sill at 7.9 m, head at 9.2 m (1.3 m clear), in a 0.3 m brick reveal, with **window centres 1.0 m and 4.0 m from the office\'s south wall, 3.0 m apart**. The office behind them is 8 m deep (east-west) and 5 m wide. The desk stands by the windows (top at 7.75 m), with the paper\'s title 0.6 m in from the window (7.4 m from the board) and a brass desk lamp 0.4 m north of the title, off C10\'s last 1.3 m. A low shelf of bilingual dictionaries (0.9 m tall, 0.3 m deep) stands against the south wall 0.5-1.5 m east of the board: the camera sees it at the frame\'s left and never passes it (nearest 4.1 m). The whiteboard is on the west wall, 0.1-4.9 m from the south wall, its surface 0.55-2.00 m above the office floor; its layout is in §5.1 #15. |')

# §5.0 rule 7
rep('between 5 and 2 km (1:24.4-1:25.4), where buildings are a few pixels.', 'between 5 and 2 km (1:24.5-1:25.5), where buildings are a few pixels.')

# §5.1 #9, #10, #14, #15
rep('from 1:25.0 the film clears outward from C10\'s ground track (6 km/s) and its last light gathers into the thread (A11).',
    'from 1:25.0 the film clears outward from C10\'s ground track (6 km/s) and its last light gathers into the thread, which starts 100 m south of C10\'s ground track over the river and runs straight to the south east window, so it is never end-on to the camera (A6, A11).')
rep('the thread of Act 3; the honey cores (shared with planet).', 'the thread of Act 3 (a straight line from the film\'s last light, 100 m south of C10\'s ground track, to the south east window); the honey cores (shared with planet).')
rep('exterior (the south and north east sash windows on the second floor, each 1.0 × 1.3 m clear in a 0.3 m reveal, sill at 7.9 m; lane, river edge) and interior (desk by the east windows at 7.75 m, lamp, printed paper, shelf of worn bilingual dictionaries, a chair, the whiteboard on the west wall with its ghosting).',
    'exterior (the south and north east windows on the second floor: side-hung casement windows, two leaves each, opened fully outward flat against the brick, each 1.0 × 1.3 m clear in a 0.3 m reveal, sill at 7.9 m, centres 1.0 and 4.0 m from the office\'s south wall; lane, river edge) and interior (desk by the east windows at 7.75 m; the brass lamp 0.4 m north of the title; printed paper; a low shelf of worn bilingual dictionaries against the south wall 0.5-1.5 m east of the board; a chair; the whiteboard on the west wall, surface 0.55-2.00 m above the floor, with its ghosting).')
rep('| 15 | `board_drawings.blend` | Grease Pencil marker drawings on the board, in 12.7 cm marker letters (80 px at 5.5 m and 65 mm): the three translation sentences, the next-word sentence, the two-stack, six-layer diagram, the circled attention close-up. Honey elements: the "cup" bead and word, the attention arcs with set thicknesses, the arc-fan glints, the "born" light-up. |',
    '| 15 | `board_drawings.blend` | Grease Pencil marker drawings on the board, in 12.7 cm marker letters (80 px at 5.5 m and 65 mm). Positions in metres from the office\'s south wall (along) and above the office floor (up); every line of writing lies between 0.60 and 1.59 m up, inside title-safe at every read (A6): the English "The cat sat on the mat." 0.30-1.37 along, 1.42-1.55 up; arrows down-right to "Die Katze saß auf der Matte." 0.45-1.79 along, 1.15-1.28 up, and "Le chat était assis sur le tapis." 0.45-1.85 along, 0.88-1.01 up; the next-word sentence "She poured coffee into her ___" 0.45-1.96 along, 0.62-0.75 up; the two-stack, six-layer diagram 2.15-2.90 along, 0.62-1.55 up (stacks 0.30 m wide, 0.15 m apart, layers 0.155 m); the elliptical callout 3.00-4.80 along, 1.00-1.70 up (1.8 × 0.7 m), led from one layer of the right stack (about 1.3 m up), holding the sentence again at 3.15-4.66 along, 1.20-1.33 up, with its arcs above it inside the ellipse. Honey elements: the "cup" bead and word (deep honey #8A5A14 on the board), the attention arcs with set thicknesses, the arc-fan glints, the "born" light-up. |')
s = s  # done
open(P, 'w', encoding='utf-8').write(s)
print('ok')
