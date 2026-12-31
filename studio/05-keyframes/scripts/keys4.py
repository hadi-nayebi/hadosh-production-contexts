"""Round 4 key cameras (05-keyframes, section R4 of keyframes.md): the camera pass in the locked Afterglow look.

One row per key frame. Film times are round 3's (voice-timed: film clock = v8 WAV + 1.600 s). Each row keeps the
camera (pos m, bearing deg 0 north / 90 east, pitch deg, lens mm on a 36 mm-wide sensor) and the shot design in words:
idea, subject, angle, composition. Pure Python (no Blender): read by path3.py (--keys keys4), compose4.py and the
round-4 builders (r4*.py).
Geography is the proof's (dlayout / geo.py + the proof kit): her block at the river mouth (south face y 55, her window
x 0, floor 19.75), the one cloud at (-3150, 900) with its base at 420 m (pouches to 305 m) and crown 1,462 m, the same
mesh, size and place in every frame it is in (R4-G1), our station on the coast at (-90, -806), the 2017 house at
x -1,350 on the riverside lane.
"""
import math

FACE = 55.0
HER_FLOOR = 19.75
FAM_FLOOR = 16.70
FPX24 = 1280.0


def bp(p, t):
    dx, dy, dz = t[0] - p[0], t[1] - p[1], t[2] - p[2]
    return math.degrees(math.atan2(dx, dy)) % 360, math.degrees(math.atan2(dz, math.hypot(dx, dy)))


def K(id, t, line, pos, bearing, pitch, lens, fam, idea, comp, look_at=None, off=(0.0, 0.0)):
    """look_at: aim the optical axis at a world point, then offset the aim by off=(du, dv) px (so the subject lands
    off centre where the composition wants it: e.g. off=(du, dv) lands the target at about (960+du, 540+dv): off=(-320, 0) puts it on the left third)."""
    if look_at is not None:
        b, p = bp(pos, look_at)
        fpx = lens / 36.0 * 1920.0
        b += math.degrees(math.atan2(-off[0], fpx))
        p += math.degrees(math.atan2(off[1], fpx))
        bearing, pitch = b, p
    return dict(id=id, t=t, line=line, pos=tuple(float(v) for v in pos), bearing=float(bearing), pitch=float(pitch),
                lens=float(lens), fam=fam, idea=idea, comp=comp)


CLOUD = (-3150.0, 900.0, 880.0)       # the cloud's body centre (x, y, mid height)
CBASE = (-3150.0, 900.0, 420.0)
STATION = (-90.0, -806.0, 70.0)
HERWIN = (0.0, 55.0, 21.0)
OFFICE_WIN = (-1351.5, -8.0, 8.6)

KEYS = [
    # ------------------------------------------------------------------ Act 1: the fact (dusk, low sun at 255)
    K(1, 0.8, '1', (6.25, 44.17, 22.4), 0, 0, 54, 'room',
      'one person types one question at her window',
      'outside her window 12.5 m out, 30 deg east of the normal, eye 0.6 m over hers (she looks down to the screen); '
      '62 mm; she on the right third at 40 % of frame height, the east jamb a dark soft foreground at the right edge, '
      '54 mm (the opening and its shutters fill the height; the facade\'s next window only a soft edge); her words rise off the screen into the dark '
      'upper left of the opening', look_at=(-0.25, 56.6, 20.95), off=(200, 120)),
    K(2, 5.6, '2', (45.0, 14.0, 34.0), 0, 0, 24, 'city',
      'her line joins the flow rising from every window into the one immense cloud',
      'rising away high over the river mouth, 24 mm, 4 deg down: the river canyon a diagonal from the lower left to the '
      'cloud\'s foot; the cloud on the left third, its crown inside the frame; her mansard lower right carries her line '
      'on its dark slate; the towers on the right third; horizon on the upper third', look_at=CLOUD, off=(-440, -120)),
    K(3, 8.3, '3', (92.0, -38.0, 96.0), 0, 0, 28, 'city',
      'at the top of its climb her line comes apart into its pieces: tokens',
      'over the mouth looking down 9 deg on the north bank\'s dark roofs (dark ground for the pieces); the six pieces '
      '"ham bur ger near me ?" across the lower middle, each leaving as a token streak toward the cloud upper left; '
      'the cloud on the left third, other lines arriving at its base', look_at=(-3150.0, 900.0, 1000.0), off=(-470, -400)),
    K(4, 11.6, '4', (800.0, -2150.0, 16.0), 0, 0, 24, 'sea',
      'the whole cloud is one company\'s month',
      'low over the sea 350 m off the headland, 24 mm, 7 deg up: the headland and its lighthouse a dark foreground across the right two-thirds; '
      'the cloud on the left third standing over the city; our station centre-right on the coast; the skyline a soft '
      'band; the sea a lit sheet carrying the afterglow', look_at=CLOUD, off=(-170, -40)),
    K(5, 13.9, '5', (2200.0, -2600.0, 70.0), 0, 0, 60, 'sea',
      'May 2024\'s month was a small cloud; it swells past three hundred times',
      'long lens from far out at sea, 70 m up: the station\'s stacks and the harbour towers sharp across the lower fifth '
      'as the ruler; the 2024 cloud (1/333 of today\'s volume) over them on the left third, already swelling; today\'s '
      'cloud\'s silhouette as a faint lighter sky shape it grows into', look_at=CBASE, off=(-300, 40)),
    K(6, 21.0, '6-7', (520.0, -300.0, 50.0), 0, 0, 35, 'sea',
      'everything people have written in public rises from real windows and gathers into one band',
      'over the harbour mouth, 35 mm, 6 deg up: the quay fronts a strong diagonal across the lower third; pages rise '
      'from named windows in four non-crossing streams converging on the band forming at the cloud\'s foot; the '
      'cloud upper left, open sky right', look_at=CBASE, off=(-260, -60)),
    K(7, 25.9, '8', (420.0, -1050.0, 170.0), 0, 0, 45, 'sea',
      'people\'s text is a tenth of the month: one band at the foot of the cloud\'s height',
      'nearer and lower than round 3, 45 mm from the south-east: the cloud fills 80 % of the frame height on the left '
      'two-thirds, the strip as its lowest tenth with a glint running along its top; the new-town towers in the lower '
      'right as the human ruler', look_at=CLOUD, off=(-190, -60)),
    K(8, 33.0, '9-10', (250.0, -1500.0, 330.0), 0, 0, 40, 'sea',
      'the month holds ten and two-thirds copies of people\'s text',
      'swung 15 deg round to the south-east (3/4 on the face), 40 mm: the column of ten rows and a shorter two-thirds '
      'row stacked up the face, rows converging to the right as leading lines; the untouched cloud beside it; the '
      'coast city along the foot', look_at=CLOUD, off=(-120, -40)),
    K(9, 37.4, '11', (-700.0, -900.0, 470.0), 0, 0, 40, 'sea',
      'the same words come round again and again',
      'pushed in at a raking angle along the rows, 45 mm: the rows run from the lower left into the face, the same '
      'snippets repeating row on row; the rows enter a soft opening in the cloud', look_at=(-2500.0, 400.0, 700.0), off=(-80, 0)),
    # ------------------------------------------------------------------ Act 2: what it means now
    K(10, 40.7, '12-13', (58.0, 2.0, 43.0), 0, 0, 28, 'city',
      'every token goes to work: the cloud\'s streams land on real roofs, hers first',
      'high 3/4 over her mansard from the south-east, 28 mm, 8 deg down: her roof and skylights large lower right; '
      'token streams arc down from the cloud\'s base (upper left third) and land on her skylights with a warm bloom; '
      'the far city hazed into a skyline', look_at=(-14.0, 64.0, 26.0), off=(260, 210)),
    K(11, 44.7, '14', (8.7, 45.3, 21.6), 0, 0, 85, 'room',
      'her question comes back answered',
      'her window from 11 m, 37 deg east of the normal, 60 mm, eye level with hers: she on the right third, the answer '
      'forming off her screen above the laptop; next door\'s lit window soft on the left', look_at=(-1.6, 56.5, 20.9), off=(310, 40)),
    K(12, 46.0, '15', (6.3, 44.1, 21.7), 0, 0, 85, 'room',
      'a voice becomes text',
      'the same set-up panned 8 deg west and pushed 2 m: the neighbour at her rail in profile (left third), her phone '
      'voice leaving as token streaks that become "Running late."; her own window now soft at the right edge',
      look_at=(-4.5, 56.0, 21.0), off=(-180, -30)),
    K(13, 48.9, '16', (0.3, 43.0, 21.2), 0, 0, 85, 'room',
      'a long document becomes a summary',
      'trucked 6 m west along the facade, 55 mm, 30 deg east of room B\'s normal: the young man at his desk on the left '
      'third; the lease\'s pages fan up off his laptop toward the window head and condense into the two-line summary',
      look_at=(-9.0, 56.6, 20.9), off=(-130, 30)),
    K(14, 50.8, '17', (-2.4, 45.6, 21.3), 0, 0, 70, 'room',
      'words written in one language are read in another',
      'pushed in and swung 10 deg onto the grandfather in his armchair at the same window, 70 mm, lower: he holds the '
      'postcard to the light (right third); "Llego el martes." lifts off the card and re-forms as "I arrive on Tuesday."',
      look_at=(-10.6, 56.2, 20.8), off=(230, 40)),
    K(15, 55.8, '18-19', (52.0, -40.0, 66.0), 0, 0, 35, 'city',
      'the single jobs multiply into every window on both banks',
      'lifted and backed out over the river, 35 mm, 11 deg down: the north bank\'s fronts recede right as a diagonal; '
      'words rise from windows in depth on both banks (near large, far small, never overlapping) toward the cloud on '
      'the left third', look_at=(-600.0, 160.0, 20.0), off=(-40, 60)),
    K(16, 59.2, '20-21', (170.0, -150.0, 150.0), 0, 0, 24, 'city',
      'one stream does all of this',
      'higher over the mouth, 24 mm, 5 deg down: one trunk of tokens leaves the cloud\'s base (upper left third) and '
      'branches like a delta to roofs across the city; the real river below draws the same shape', look_at=CLOUD, off=(-200, -200)),
    K(17, 64.0, '22', (330.0, -600.0, 22.0), 268.0, 6.0, 24, 'sea',
      'the electron stream and the token stream: two general streams feeding the same city',
      'low over the water north-east of the station looking into the afterglow, 24 mm: the station large on the left '
      'third (stacks, hall, steam, backlit), its pylon line a diagonal into the port office right of centre; the cloud '
      'on the right third with its token arc leaving the base edge into the same block; sky between the two sources; a '
      'collier in the near water'),
    K(18, 70.0, '23', (900.0, -1500.0, 430.0), 0, 0, 26, 'sea',
      'humanity and its machines, at this scale',
      'climbing out over the sea, 26 mm, 11 deg down: the coast city, harbour, station and ships across the lower '
      'half, the cloud over the city on the left third, the coast running on to the horizon', look_at=CLOUD, off=(220, -120)),
    K(19, 73.4, '23-24', (6000.0, -5200.0, 2600.0), 0, 0, 28, 'region',
      'take it in: our city and its cloud on the coast',
      'high south-east of the city over the sea, 28 mm: our coast and river anchored in the lower third, the cloud over '
      'the city, the land running to a soft horizon', look_at=(-1500.0, 600.0, 0.0), off=(220, 160)),
    K(20, 76.4, '25 (industrial)', (9000.0, -19000.0, 5200.0), 0, 0, 30, 'region',
      'the industrial revolution multiplied physical power: one electron web from each station',
      'from over the sea south-east of the coast, 30 mm (the proof\'s view turned to the film\'s sea side, the cloud at '
      'its one size): the inland station left, ours right, the current running out to every town as a travelling '
      'warm wave', look_at=(-13500.0, -1200.0, 0.0), off=(0, 0)),
    K(21, 80.2, '25 (cognitive)', (3600.0, -5600.0, 1500.0), 0, 0, 30, 'region',
      'a cognitive revolution: the same towns fill with honey light and send it up to one forming haze',
      'descending toward the coast, 30 mm: the same towns warm from within and rise as soft honey columns; the one '
      'cloud right of centre over our city', look_at=(-6000.0, 400.0, 0.0), off=(-60, 160)),
    # ------------------------------------------------------------------ Act 3: how it started (2017, night)
    K(22, 85.0, '26', (-1290.0, -62.0, 17.0), 0, 0, 24, 'city',
      'time runs back: the afterglow drains, the streams climb away into a thinning cloud; one thread stays',
      'low on the riverside lane, 24 mm, looking up 14 deg: the old-town fronts along the lane a strong diagonal, the '
      'spire against the draining sky, the 2017 house on the right third with one thread coming down into its window',
      look_at=(-1352.0, -9.0, 12.0), off=(40, 60)),
    K(23, 87.2, '27', (-1347.6, -11.5, 9.0), 0, 0, 35, 'office_ext',
      'the trail leads back to one window in 2017',
      '4.5 m off the 2017 house, 35 mm, 3/4 from the east: its lit window on the left third, the thread entering it and '
      'lighting the paper on the desk; ochre plaster, reveals, shutters, a door case and bikes on the lane below',
      look_at=OFFICE_WIN, off=(-200, -40)),
    K(24, 91.2, '28', (-1351.15, -8.15, 8.9), 0, 0, 78, 'office',
      'the paper itself',
      'from the open window over his shoulder onto the printout he reads seated by the window, 85 mm: the title printed on the page (recognition size, '
      'about 33 px: the narration speaks it; no caption), his thumb on the margin, a pencil, the coffee cup; the lamp '
      'pool. The camera stays in the window opening (R4-P2)', look_at=(-1351.95, -7.2, 7.95), off=(0, -30)),
    K(25, 96.0, '29', (-1350.5, -7.3, 9.35), 0, 0, 40, 'office',
      'the long hope: machines that understand and translate',
      '3/4 across the table from the window corner, high, 40 mm, 8 deg down: dictionaries open on the table (foreground), the '
      'team, the board on the far wall with three translations whole and readable', look_at=(-1355.5, -1.6, 8.2), off=(60, 0)),
    K(26, 100.0, '30', (-1353.0, -4.6, 8.85), 0, 0, 40, 'office',
      'a sentence with its next word missing, then predicted',
      'behind her shoulder at 30 deg to the board, 40 mm: "She poured coffee into her ___" and "cup" filling; her '
      'marker below the word, elbow bent', look_at=(-1356.2, -0.95, 8.75), off=(-120, 0)),
    K(27, 104.4, '31', (-1352.6, -4.9, 8.75), 0, 0, 32, 'office',
      'a team builds a new design around attention',
      'swung 15 deg round, 32 mm: the board fills 60 % of the frame; she draws the arc between the two stacks; two '
      'colleagues watch from the table (left third)', look_at=(-1355.8, -1.0, 8.6), off=(80, 0)),
    K(28, 109.0, '32', (-1353.4, -5.0, 8.85), 0, 0, 45, 'office',
      'the earlier words that matter light up and count more',
      'nearer and lower, 45 mm: arcs from "poured", "coffee", "her" land on "cup"; her hand finishes the last arc '
      'above the word, never over it', look_at=(-1356.3, -0.95, 8.85), off=(-60, 10)),
    K(29, 114.0, '33', (-1351.2, -6.6, 9.0), 0, 0, 26, 'office',
      'the Transformer is born and takes in vast collections of text',
      'backed out to the window corner, 26 mm: two streams of words pour in through the two windows over the team '
      'into the board\'s stacks, which glow from within (the board\'s own light on their faces)', look_at=(-1356.0, -1.4, 8.7), off=(40, 0)),
    K(30, 118.4, '34', (-1318.0, -26.0, 14.0), 0, 0, 32, 'city',
      'today: the motes leave the window and carry the T into the one cloud reborn over the city',
      'out over the lane, 32 mm, looking up 12 deg: the 2017 house lower left; the motes rising and forming a clean '
      'T over the old roofs; the afterglow returns and the cloud re-forms upper left; down the lane a present-day '
      'window with a chat answer on screen', look_at=(-1500.0, 120.0, 90.0), off=(-300, -200)),
    # ------------------------------------------------------------------ Act 4: the invitation
    K(31, 122.6, '35', (-860.0, -300.0, 95.0), 0, 0, 28, 'city',
      'one ability grows into another',
      'over the old town looking north-west, 28 mm: one next-word stream reaches the lane, and from where it lands a '
      'second, branching flow grows along the streets to the roofs; the cloud upper left with a lit rim',
      look_at=(-1350.0, 0.0, 10.0), off=(120, 40)),
    K(32, 126.9, '36', (115.0, -470.0, 32.0), 0, 0, 26, 'harbour',
      'next-word prediction became agentic systems doing jobs',
      'over the harbour water, 26 mm, 3 deg down: a ship-to-shore crane lifting a box (left third), trucks leaving the '
      'gate, the port office\'s lit screen ticking a list; one kind of thread from the cloud starts each job',
      look_at=(-120.0, -250.0, 12.0), off=(40, 40)),
    K(33, 131.0, '37', (75.0, -60.0, 34.0), 0, 0, 28, 'city',
      'from 2017 to today: the river laid out as the path the series follows',
      'south-east of her block over the water, 28 mm: today near (her block on the right third, lit), the river '
      'path running away left through the city to the old town, the spire and the 2017 lane far under the cloud',
      look_at=(0.0, 60.0, 14.0), off=(420, 60)),
    K(34, 135.4, '38', (7.4, 45.0, 18.5), 0, 0, 55, 'room',
      'how to use it and how to live through it',
      'the family at their kitchen table one floor below hers, 55 mm, 3/4 from the east: the boy whole at the table\'s '
      'near end with his phone, the mother glancing at it, the father passing the dish; steam, the pendant on its cord',
      look_at=(-0.8, 57.4, 17.6), off=(60, 0)),
    K(35, 137.6, '39', (6.0, 46.6, 22.6), 0, 0, 62, 'room',
      'back to one person, one question',
      'closer and higher than KF01, 70 mm, looking down 12 deg: her face lit by her phone; the word "river" leaving '
      'the screen', look_at=(0.4, 57.2, 21.1), off=(160, 60)),
    K(36, 141.6, '40', (30.0, -6.0, 2.5), 0, 0, 28, 'city',
      'the open question: can a word become numbers and keep its meaning?',
      'low over the water, 2 m up, 28 mm, looking up 6 deg: the river\'s ripples carrying window reflections across '
      'the lower third; "river" rising over the water; her lit window small and high on the right; the cloud\'s edge '
      'at the top; the sky left open for the question', look_at=(0.0, 55.0, 21.0), off=(340, -160)),
]
BY_ID = {k['id']: k for k in KEYS}


def tstr(t):
    return '%d:%04.1f' % (int(t // 60), t % 60)
