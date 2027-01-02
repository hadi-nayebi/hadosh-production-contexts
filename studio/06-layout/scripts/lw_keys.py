"""Layout v1 camera keys (06-layout): the one continuous camera, keyed where each beat's picture is composed.

Pure Python. Each key: id, film time t (s), camera position (m, geo frame), aim (a world point + the screen offset in
1080p px where that point lands: off=(du, dv), +du right, +dv down), lens (mm, 36 mm-wide sensor), and the design in
words (subject / framing / why / blocking). layout.md's beat table is written from these rows.
Times come from the v8 word timings (film clock = WAV + 1.600 s); the word each key serves is named in `cue`.
"""
import math

FPX_PER_MM = 1920 / 36.0


def bp(p, t):
    dx, dy, dz = t[0] - p[0], t[1] - p[1], t[2] - p[2]
    return math.degrees(math.atan2(dx, dy)) % 360, math.degrees(math.atan2(dz, math.hypot(dx, dy)))


def K(id, t, pos, look, off, lens, cue, subject, framing, why, blocking='', via=False):
    b, p = bp(pos, look)
    f = lens * FPX_PER_MM
    b += math.degrees(math.atan2(-off[0], f))
    p += math.degrees(math.atan2(off[1], f))
    return dict(id=id, t=float(t), pos=tuple(float(v) for v in pos), bearing=b % 360, pitch=p, lens=float(lens),
                look=look, off=off, cue=cue, subject=subject, framing=framing, why=why, blocking=blocking, via=via)


# ---- places (geo frame; lw_world builds them)
CLOUD = (-3150.0, 900.0, 900.0)          # body centre of the one cloud
CBASE = (-3150.0, 900.0, 430.0)
CEAST = (-2340.0, 900.0, 700.0)          # its east face
HER = (0.2, 56.95, 20.95)                # her eyes, seated at the desk under her window (bay 0, floor 19.75)
HER_SCREEN = (0.35, 56.35, 20.62)
NEIGH = (-1.9, 54.35, 21.3)              # the neighbour on the shared balcony, phone at her ear
GF = (-3.85, 56.85, 20.85)               # the grandfather in his armchair, bay -3.4
FAMILY = (-1.5, 57.4, 17.6)              # the family table one floor down (bays 0 and -3.4)
HERWIN = (0.0, 55.0, 21.5)
STATION = (-90.0, -806.0, 60.0)
PORT = (-25.0, -453.0, 12.0)
HOUSE_WIN = (-1351.5, -8.0, 8.65)        # the 2017 office's east window (the paper is there)
PAGE = (-1351.6, -7.55, 8.45)            # the printout lifted into the lamp light on "Attention" (89.4 s)
BOARD = (-1354.6, -0.95, 8.55)

KEYS = [
    # ===================================================== Act 1: the fact
    K(0, 0.0, (1.75, 52.85, 21.25), HER, (260, 40), 38, 'film start (line 1 at 1.73)',
      'her, typing one question at her lit window',
      'medium close, 38 mm from 4.5 m, eye level (camera 0.3 m over her eyes), 23 deg east of the window normal; she on the '
      'right third at about 38 % of the frame height, the opening\'s west jamb a dark soft edge on the left, the lamp-lit '
      'room behind her as the second plane',
      'the film opens on one person and one question before any number (line 1): intimacy first, scale after. Keyed at 0.0 '
      '(review-keyframes-v4 s5) so the pull-back has 5.6 s; the camera already moves on frame 1',
      'she types (hands on the keys), the query "hamburger near me?" forms on her screen and lifts off it at 1.9 s'),
    K(1, 2.8, (5.2, 44.8, 23.6), (-2.0, 55.2, 23.2), (160, -40), 30, '"know?" 2.14-2.47',
      'her words leaving the window',
      'the camera has pulled straight back along its own axis (an axial move: the image grows from the centre, it does not '
      'slide) and starts to rise; the query is just outside the opening, the window and its neighbours a soft grid around it',
      'the question leaves the person: her words are the thing the camera now follows up',
      'the query rises out of the opening and up the front, word order kept, facing the camera', via=True),
    K(2, 5.9, (45.0, 14.0, 34.0), (-3150.0, 900.0, 880.0), (-440, -120), 24, '"processed every month" 5.10-6.10',
      'her line joining the flow that rises from every window into the one immense cloud',
      'wide, 24 mm, high over the river mouth, 4 deg down: the river canyon a diagonal from the lower left to the cloud\'s '
      'foot; the cloud on the left third with its crown inside the frame and 60+ px of sky over it; her mansard lower right '
      'carrying her line; other lines rising from windows on both banks at 20-60 px',
      'the number is stated: one month\'s flow is shown as thousands of lines rising from a whole city into one cloud that '
      'dwarfs it (scale logic: many sources visible, one destination)',
      'her query rests on the slate of her mansard, readable (em 74 px), then climbs on toward the cloud'),
    K(3, 7.9, (92.0, -38.0, 96.0), (-3150.0, 900.0, 1000.0), (-470, -400), 28, '"piece of one" 8.07-8.67',
      'at the top of its climb her line comes apart into its pieces: tokens',
      'over the mouth, 28 mm, level: the six pieces "ham bur ger near me ?" across the lower middle over the dark north-bank '
      'roofs (a quiet ground for the type), each leaving as a token streak toward the cloud on the upper left',
      'line 3 defines a token: the split has to be the biggest, clearest thing in frame when "word" and "piece" are said',
      'the word splits on "word," (7.3) and the pieces part on "piece" (8.1); each piece flies off as one bead trail'),
    K(4, 12.4, (1300.0, -1850.0, 45.0), CLOUD, (-170, -40), 24, '"Google alone" 10.23-11.00',
      'the whole cloud as one company\'s month',
      'wide, 24 mm, low over the sea 350 m off the headland, 7 deg up: headland and lighthouse a dark foreground across the '
      'right; the cloud on the left third standing over the city; the station and skyline a band at its foot',
      'one company: the cloud is seen whole, alone in the sky, with nothing beside it; the sea foreground gives its scale',
      'the streams into its base continue (the flow never stops)'),
    K(5, 14.6, (2200.0, -2600.0, 70.0), CBASE, (-300, 40), 60, '"monthly processing" 13.28-14.17',
      'May 2024\'s month: a small cloud over the ruler of the station stacks and towers',
      'long lens (60 mm) from far out at sea, 70 m up: the stacks and harbour towers sharp across the lower fifth as the '
      'ruler; today\'s cloud becomes a faint outline and the 2024 cloud (1/333 of its volume) sits inside it, then swells',
      'growth needs a ruler: the same buildings the viewer just flew over measure the small cloud and the full one',
      'the cloud shrinks to its 2024 size over 0.8 s on "Its monthly" (13.1-13.9), then swells through "grew by more than '
      'three hundred times in two years" (14.2-16.8), one continuous ease, no steps'),
    K(6, 21.0, (520.0, -300.0, 50.0), CBASE, (-260, -60), 35, '"public text written by people" 20.45-21.95',
      'everything people have written in public rising from real windows into one band at the cloud\'s foot',
      '35 mm over the harbour mouth, 6 deg up: the quay fronts a strong diagonal across the lower third; paper-light '
      'streams rise from named windows in four non-crossing lanes to the band forming at the cloud\'s foot',
      'a second quantity is gathered in front of the viewer, from people (windows), not from the cloud',
      'the band fills from the south end northward while "estimated" is said (22.3)'),
    K(7, 25.9, (700.0, -1050.0, 170.0), CLOUD, (-190, -60), 45, '"a tenth" 25.45-25.67',
      'people\'s text as the lowest tenth of the cloud\'s height',
      '45 mm from the south-east: the cloud fills about 80 % of the frame height on the left two-thirds, the band at its '
      'foot a tenth of it, the new-town towers lower right as the human ruler',
      'the comparison is framed whole: both quantities in one frame with their heights readable',
      'a glint runs along the band\'s top edge on "tenth"'),
    K(8, 33.0, (1450.0, -330.0, 330.0), CLOUD, (40, -40), 50, '"ten times" 32.04-32.67',
      'the cloud holding ten and two-thirds copies of people\'s text',
      '50 mm from 4.6 km out over the sea on the line cloud - her block - camera, 15 deg off the face: ten rows and a two-thirds row wrapped up the face bottom to crown, '
      'rows converging right as leading lines; top and base of the cloud inside title-safe for the whole count',
      'the line states the ratio: the frame must hold all rows and the whole height while it is said',
      'rows stack one per 0.45 s from 29.5 to 34.3 s (copies of the same band, bottom to top)'),
    K(9, 37.2, (150.0, -20.0, 80.0), (-3150.0, 900.0, 700.0), (-300, -80), 40, '"again and again" 37.90-38.60',
      'the same words coming round again and again',
      '40 mm, pushed in at a raking angle along the rows: the rows run from the lower left into the face, the same snippets '
      'repeating row on row',
      'reuse: the identical rows pass close, so the viewer sees they are the same words',
      'the rows slide along the face, each carrying the same snippet past the same point'),
    K(10, 41.5, (8.0, 38.0, 30.0), (-6.0, 62.0, 26.0), (300, 140), 28, '"here is what it does" 39.62-40.46',
      'every token goes to work: the streams from the cloud\'s base land on real roofs, hers first',
      '28 mm, high 3/4 over her mansard from the south-east, 25 deg down: her roof and skylights large lower right, the '
      'roofs of the north bank filling the frame, no skyline; token streams enter from the upper left and land on skylights',
      'from how much to what for: the flow arrives somewhere; the steep angle keeps this frame unlike the Act 1 skylines',
      'streams land on her skylight first (40.9), then on the roofs beyond, each landing a warm bloom'),
    K(11, 44.9, (1.6, 52.6, 21.35), HER, (250, 20), 38, '"written answer" 44.40-44.98',
      'her question coming back answered',
      'medium close, 38 mm from 4.6 m, eye level, 20 deg east of the normal: she on the right third (38 % of the height), '
      'the answer "Quay Diner 400 m" forming above her laptop inside the opening, left of her',
      'the first job is hers: the same person from the opening gets her answer, and she smiles',
      'she stops typing, reads, smiles (44.6); the answer lifts off her screen on "answer"'),
    K(12, 46.2, (0.1, 50.6, 21.5), NEIGH, (-250, 0), 36, '"voice becomes text" 45.68-46.73',
      'the neighbour on the shared balcony speaking into her phone',
      'medium, 36 mm from 4.3 m, the camera has trucked 2 m west along the front: the neighbour at the rail on the left '
      'third (waist up, 42 % of the height), her voice leaving as a short token stream that becomes "Running late."; her '
      'window soft on the right edge',
      'a voice becomes text: the speaker and the written words in one frame, the speaker the largest thing in it',
      'she talks (mouth open, head nodding), the stream leaves the phone, not her mouth, and forms the text above the rail'),
    K(13, 48.3, (-0.9, 52.4, 21.4), GF, (-160, 20), 36, '"a summary" 48.38-48.80',
      'the grandfather in his armchair: a long letter becomes a summary',
      'medium, 36 mm from 4.9 m, trucked on 1.8 m west, the neighbour now a soft foreground on the right edge: he on the left '
      'third in the lamp light, the long letter\'s pages fanning up off his lap and condensing into two lines',
      'long against short in one frame: the fan of pages and the two-line summary are both visible',
      'he holds the letter; the pages lift (47.5) and fold into "12-month lease, 60 days\' notice" (48.4)'),
    K(14, 50.5, (-1.3, 53.3, 21.1), GF, (120, 60), 45, '"read in another" 51.09-51.84',
      'the grandfather reading a postcard: one language read in another',
      'pushed in and lower, 45 mm from 4.2 m: he holds the postcard up to the lamp (right of centre), "Llego el martes." '
      'lifts off the card and re-forms as "I arrive on Tuesday."',
      'the translation is read on his face: he looks at the card, then smiles at the English',
      'he raises the card (49.4), the Spanish lifts (50.1), the English forms (51.1)'),
    K(15, 56.6, (22.0, -28.0, 42.0), (-150.0, 90.0, 15.0), (-40, 60), 35, '"hours of speech" 54.15-54.91',
      'the single jobs multiplying into every window on both banks',
      '35 mm, lifted and backed out over the river, 11 deg down: the north-bank fronts recede right as a diagonal; words '
      'rise from windows in depth on both banks toward the cloud on the left third',
      'it all adds up: the jobs just seen, now everywhere at once (many sources visible)',
      'words rise from hundreds of windows, near ones large, far ones small, never overlapping'),
    K(16, 59.2, (170.0, -150.0, 150.0), CLOUD, (-200, -200), 24, '"One stream" 59.44-59.87',
      'one stream does all of this: one trunk from the cloud branching to the whole city',
      '24 mm, higher over the mouth, 5 deg down: one trunk leaves the cloud\'s base (upper left third) and branches like a '
      'delta to roofs across the city; the river below draws the same shape',
      '"one" must be countable: one trunk, one source, many branches',
      'the branches light from the trunk outward on "all of this"'),
    K(17, 64.9, (330.0, -600.0, 22.0), STATION, (-600, -60), 24, '"electron stream" 61.64-62.44 / "token stream" 64.67-65.27',
      'the electron stream and the token stream: two general streams feeding the same city',
      '24 mm, low over the water north-east of the station looking into the afterglow: the station large on the left third '
      '(stacks, hall, steam), its pylon line a diagonal into the port office right of centre; the cloud on the right third '
      'with its token arc leaving the base into the same block',
      'the thesis line: the two streams side by side as equals, the same block fed by both',
      'a current pulse runs the pylon line on "electron stream" (61.6); the token arc lights on "token stream" (64.7)'),
    K(18, 70.0, (900.0, -1500.0, 430.0), CLOUD, (300, -120), 26, '"humanity, with its machines" 67.99-69.79',
      'humanity and its machines at this scale',
      '26 mm climbing out over the sea, 11 deg down: the coast city, harbour, station and ships across the lower half, the '
      'cloud over the city on the left third, the coast running on to the horizon',
      'pull back to everyone: the city that was the stage becomes one place on a coast',
      ''),
    K(19, 73.4, (6000.0, -5200.0, 2600.0), (-1500.0, 600.0, 0.0), (220, 160), 28, '"Think about it" 73.03-73.64',
      'take it in: our city and its cloud on the coast',
      '28 mm, high south-east over the sea: our coast and river in the lower third, the cloud over the city, the land '
      'running to a soft horizon',
      'the hush: a slow, open frame with one anchor (our river mouth)',
      ''),
    K(20, 76.6, (9000.0, -19000.0, 5200.0), (-13500.0, -1200.0, 0.0), (0, 0), 30, '"industrial revolution" 74.63-75.75',
      'the industrial revolution multiplied physical power: electric webs from each station to every town',
      '30 mm from over the sea south-east of the coast: the towns along rivers and coast, the current running out to each '
      'as a travelling wave; the one cloud small over our city',
      'physical power: the same electron stream, multiplied across a region',
      'the web lights outward from the stations through "multiplied humanity\'s physical power"'),
    K(21, 80.2, (1500.0, -2600.0, 700.0), (-6000.0, 400.0, 0.0), (-60, 120), 30, '"cognitive revolution" 79.36-80.40',
      'a cognitive revolution: the same towns fill with honey light from within',
      '30 mm descending toward the coast: the towns warm from within and send up soft honey columns; the one cloud right of '
      'centre over our city',
      'cognitive power: a second, warmer signature on the same towns (not the same dots re-coloured)',
      'honey columns rise from each town on "cognitive revolution" and "multiplies"'),
    # ===================================================== Act 3: how it started
    K(22, 85.4, (-1290.0, -62.0, 17.0), (-1352.0, -9.0, 12.0), (40, 60), 24, '"set this in motion" 84.73-85.68',
      'time running back: the streams climb away, the afterglow drains, one thread stays',
      '24 mm low on the riverside lane, looking up 14 deg: the old-town fronts a strong diagonal, the spire against the '
      'draining sky, the ochre 2017 house on the right third with one thread coming down into its window',
      'the rewind is a change of light and of the flow\'s direction, seen on a street the viewer can stand in',
      'threads withdraw upward into the cloud, which drains and is gone by 86.5; one thread stays on the house'),
    K(23, 88.0, (-1345.1, -13.6, 9.5), HOUSE_WIN, (-120, -40), 35, '"a paper from twenty seventeen" 87.46-88.77',
      'the trail leads back to one window in 2017',
      '35 mm, 4.5 m off the house, 3/4 from the east: its lit office window on the left third, the thread entering it; '
      'ochre plaster, shutters, bikes on the lane below',
      'one building with an identity, its one lit window the brightest thing in frame',
      'the reader is seen through the window at his desk with the printout'),
    K(24, 90.6, (-1350.75, -8.9, 8.8), PAGE, (0, 0), 50, '"Attention Is All You Need" 89.39-90.69',
      'the paper itself: the title on the printout in the reader\'s hands',
      '78 mm from the open window, 1.5 m from the page, just over the reader\'s shoulder, 5 deg down: the page square to '
      'the lens, title at about 40 px em (recognition; the narration speaks it), his thumb on the margin, the lamp pool',
      'the title is the subject while it is said; the reader lifts the page into the light, so the last magnification is '
      'acting, not camera speed (review-keyframes-v4 s5)',
      'he lifts the page from the desk toward the window light on "Attention" (89.4-90.4)'),
    K(25, 95.4, (-1351.2, -6.5, 9.3), (-1353.8, -2.0, 8.3), (60, 0), 38, '"understand and translate" 94.06-95.34',
      'the long hope: machines that understand and translate',
      '38 mm, 3/4 across the table from the window corner, 8 deg down: dictionaries open on the table (foreground), the '
      'team at the table, the board on the far wall with three translations',
      'the old way (dictionaries) and the hope (the board) in one deep frame',
      'the coder leafs a dictionary; the writer walks to the board'),
    K(26, 100.2, (-1352.9, -4.9, 8.9), (-1354.6, -0.95, 8.75), (-120, 0), 38, '"offered a way" 99.95-100.52',
      'a sentence with its next word missing, then predicted',
      '38 mm behind the writer\'s shoulder at 30 deg to the board: "She poured coffee into her ___" and "cup" filling the '
      'blank; her marker below the word',
      'prediction is shown as an act: her hand writes the missing word',
      'she writes "cup" on "predict the next word" (99.0-99.7)'),
    K(27, 104.6, (-1353.9, -4.5, 8.75), (-1355.0, -1.0, 8.6), (80, 0), 32, '"around attention" 104.79-105.52',
      'a team builds a new design around attention',
      '32 mm, swung 15 deg round: the board fills 60 % of the frame; she draws the arc between the two stacks; two '
      'colleagues watch from the table on the left third',
      '"a team": three people in frame, one drawing, two watching',
      'she draws the arc on "attention" (105.1)'),
    K(28, 109.2, (-1354.9, -4.2, 8.6), (-1355.6, -0.95, 8.8), (-60, 10), 42, '"pay more attention" 108.57-109.27',
      'the earlier words that matter light up and count more',
      '42 mm, nearer and lower: arcs from "poured", "coffee", "her" land on "cup"; her hand finishes the last arc above the '
      'word, never over it',
      'the clearest explanatory beat: the frame holds the whole sentence and the arcs',
      'arcs draw on "earlier words" (107.0) and brighten on "more attention" (108.8)'),
    K(29, 113.8, (-1355.2, -7.3, 8.9), (-1356.5, -1.4, 8.6), (40, 0), 26, '"vast collections of text" 114.93-116.27',
      'the Transformer born, taking in vast collections of text',
      '26 mm backed out to the window corner: two streams of words pour in through the two windows over the team into the '
      'board, which glows from within; its light on their faces',
      'born + learns from vast text: the room fills with text arriving from outside',
      'streams enter through the two windows on "vast collections" (114.9), never crossing'),
    K(30, 119.0, (-1350.0, -36.0, 20.0), (-1500.0, 120.0, 90.0), (-300, -200), 28, '"the tee in Chat G P T" 117.92-119.56',
      'today: the motes leave the window and carry the T up into the one cloud reborn over the city',
      '32 mm out over the lane looking up 12 deg: the 2017 house lower left; the motes rising and forming a clean T over '
      'the old roofs; the afterglow returns and the cloud re-forms upper left',
      'from 2017 to now in one move: the light and the cloud return as the T is named',
      'the cloud re-forms from 116.8 to 119.5; the T forms on "tee" (117.9)'),
    # ===================================================== Act 4: the invitation
    K(31, 123.2, (-860.0, -300.0, 140.0), (-1350.0, 0.0, 10.0), (-100, 60), 28, '"one ability grew into another" 122.32-123.92',
      'one ability grows into another',
      '28 mm over the old town looking north-west: one next-word stream reaches the lane, and from where it lands a second, '
      'branching flow grows along the streets to the roofs; the cloud upper left with a lit rim',
      'growth of one thing out of another, drawn as one stream branching',
      'the branching flow grows on "grew into another"'),
    K(32, 127.2, (300.0, -420.0, 50.0), (22.0, -260.0, 30.0), (120, 40), 26, '"agentic systems doing jobs" 126.43-128.05',
      'next-word prediction became agentic systems doing jobs',
      '26 mm over the harbour water, 3 deg down: a ship-to-shore crane lifting a box (left third), trucks leaving the gate, '
      'the port office\'s lit screen; one kind of thread from the cloud starts each job',
      'jobs, not words: machines visibly working, each started by a thread',
      'the crane lifts on "doing jobs" (127.4); trucks roll out'),
    K(33, 130.8, (90.0, -30.0, 34.0), (0.0, 60.0, 14.0), (300, 60), 28, '"twenty seventeen to today" 130.37-131.68',
      'from 2017 to today: the river laid out as the path the series follows',
      '28 mm south-east of her block over the water: today near (her block on the right third, lit), the river running '
      'away left through the city to the old town, the spire and the 2017 lane far under the cloud',
      'the series\' path as a real place: 2017 far, today near, one river between',
      ''),
    K(34, 135.3, (5.5, 50.0, 19.0), FAMILY, (60, 0), 55, '"live through it" 135.77-136.26',
      'how to use it and how to live through it: the family at their table',
      '38 mm, 3/4 from the east, 7.5 m from the table, one floor below hers: the boy at the table\'s near end with his phone, '
      'the mother glancing at it, the father passing the dish across; the pendant on its cord',
      'the viewer\'s own stake: ordinary life with the stream in it',
      '"Bus 12 at 7:40." lifts off the boy\'s phone (134.9); the father passes the dish on "live through it" (135.8)'),
    K(35, 137.6, (5.0, 48.0, 20.6), HER, (180, 60), 62, '"a simple question" 137.61-138.32',
      'back to one person, one question',
      '62 mm from 7.5 m (pulled back and up from the family window one floor below), looking down 6 deg: her face lit by her phone; the word '
      '"river" leaving the screen',
      'the bookend: the film returns to her, now with a different question',
      'she types on her phone; "river" lifts off it on "question" (138.0)'),
    K(36, 142.1, (27.0, -2.0, 2.6), (0.0, 55.0, 21.0), (340, -260), 28, '"keep its meaning" 141.63-142.39',
      'the open question: can a word become numbers and keep its meaning?',
      '28 mm low over the water (2.5 m), looking up 6 deg: ripples carry window reflections across the lower third; '
      '"river" rising over the real river; her lit window small and high on the right; the cloud\'s edge at the top; open sky '
      'left for the question',
      'the word meets the thing it names: the meaning the question is about is in the frame, no answer shown',
      '"river" rises over the water and holds; the camera keeps drifting until the fade (144.4-145.4)'),
    K(37, 145.4, (44.0, -15.0, 4.8), (0.0, 55.0, 22.0), (340, -280), 28, 'end',
      'the end frame drifting into the fade', 'as K36, drifting', 'a soft landing: no stop before the fade', ''),
]
