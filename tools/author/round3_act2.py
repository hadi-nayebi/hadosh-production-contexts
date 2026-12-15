# Authoring aid (not part of the film): adds act 2 (S10-S17, "every token of it goes to work" to "cognitive power")
# to units/world.json and writes units/a2.json. Run after round3_act1.py. The JSON is the decision layer; this script only
# does the arithmetic (camera framings, path lengths, word times) and writes each choice with its reason.
import json, math, sys
sys.path.insert(0, '/home/claude/q4/wt/tools/author')
W, H, FOV = 1920, 1080, 40.0
Fpx = (H/2)/math.tan(math.radians(FOV/2))
def add(a, b): return [a[i]+b[i] for i in range(3)]
def sub(a, b): return [a[i]-b[i] for i in range(3)]
def mul(a, k): return [x*k for x in a]
def lerp(a, b, k): return [a[i] + (b[i]-a[i])*k for i in range(3)]
def norm(a): l = math.sqrt(sum(x*x for x in a)); return [x/l for x in a]
def cross(a, b): return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]
def r1(v): return [round(x, 2) for x in v]
def dist(a, b): return math.sqrt(sum((a[i]-b[i])**2 for i in range(3)))
def basis(cam, tgt):
    f = norm(sub(tgt, cam)); r = norm(cross(f, [0, 1, 0])); u = cross(r, f); return f, r, u
def project(cam, tgt, p):
    f, r, u = basis(cam, tgt); d = sub(p, cam); z = sum(d[i]*f[i] for i in range(3))
    return [W/2 + sum(d[i]*r[i] for i in range(3))*Fpx/z, H/2 - sum(d[i]*u[i] for i in range(3))*Fpx/z, z]

ROOT = '/home/claude/q4/wt/'
world = json.load(open(ROOT + 'units/world.json'))
cues = json.load(open(ROOT + 'cues.json'))
LS = {L['id']: [L['place']['at'], L['place']['at'] + L['words'][-1]['e'] - L['words'][0]['s']] for L in cues['lines']}   # line start/end as the compiler places them (v4: every line has place.at)
import re
def nrm(w): return re.sub(r'[^a-z0-9ñáéíóúüß]', '', str(w).lower())
LT = {}
for L in cues['lines']:
    c0 = LS[L['id']][0] - L['words'][0]['s']
    LT[L['id']] = {'start': LS[L['id']][0], 'end': LS[L['id']][1], 'words': [{'key': nrm(w['w']), 's': c0 + w['s'], 'e': c0 + w['e']} for w in L['words']]}
def wt(line, word, n=1, end=False):
    k = 0
    for w in LT[line]['words']:
        if w['key'] == nrm(word):
            k += 1
            if k == n: return w['e'] if end else w['s']
    raise KeyError(line + '.' + word)

# ---------------- the street of four windows ----------------
# The north side of the avenue (z = -20) between x 700 and 910 is a street wall built by hand. The hero building's street face is a
# plate with four large shop windows in a 2 x 2 block; each window shows one job a token does, in reading order (top left, top right,
# bottom left, bottom right) as the narration names them (search, voice, document, language). Round 4 (soft): the jobs are about two
# seconds apart, so a camera trucking window to window had to move 7.5 m in 0.6 s (4.5 times its distance per second). With all four in
# one frame the camera holds still and the eye moves from window to window as each job is written.
HERO_X, HERO_W, HERO_H = 775.0, 46.0, 26.0
GLASS_Z = -20.5
WINS = [(771.05, 10.6), (778.95, 10.6), (771.05, 6.0), (778.95, 6.0)]   # window centres (facade.py holes at 19.05 / 26.95 m from the left edge, y 6.0 and 10.6)
WIN = [x for x, y in WINS]
SWIN, HWIN = 7.0, 3.8                     # shop windows 7 x 3.8 m, 0.9 m of stone between columns, 0.8 m between rows
WIN_Y = 6.0
GRID = [HERO_X, 8.3, -20.5]               # centre of the 2 x 2 block
ROOM_Z = GLASS_Z - 1.6                     # rooms 1.6 m behind the glass: from the camera's 7.8 m the hole shows 7.3 m of room, inside one 7.5 m plate
CAM_D = 12.9                              # camera distance from the glass: the block (14.9 x 8.4 m) fills 89% of the frame's width and height; each window is 805 x 437 px
city = world['city']
city['hero'] = [
    {"x": HERO_X, "z": -41.0, "w": HERO_W, "d": 30.0, "h": HERO_H, "plain": True, "why": "the hero building; its street face is set back to z -26 so the rooms can stand between it and the window plate"},
    {"x": 725.5, "z": -35.5, "w": 53.0, "d": 30.0, "h": 18.0, "why": "street wall, west neighbour: lower (older), flush with the glass line"},
    {"x": 675.5, "z": -35.5, "w": 45.0, "d": 30.0, "h": 23.0, "why": "street wall continues west"},
    {"x": 824.5, "z": -35.5, "w": 51.0, "d": 30.0, "h": 34.0, "why": "street wall, east neighbour: taller (east is the present)"},
    {"x": 876.0, "z": -35.5, "w": 50.0, "d": 30.0, "h": 41.0, "why": "street wall continues east"},
]
city['hero_why'] = "the act 2 street: one building with four big windows, between neighbours that close the street so the windows read as part of a city, not a set"
city['lights']['inset'] = 16
city['lights']['inset_why'] = "the avenue's lamps stand 16 m in from each kerb (4 m either side of the centre line), behind the camera while it faces the windows from 12.9 m, so no lamp crosses the glass text"

plates = []
plates.append({"id": "facade", "asset": "hero_facade", "at": [HERO_X, HERO_H/2, GLASS_Z], "size": [HERO_W, HERO_H], "gain": 1.0, "alphaTest": 0.5,
  "why": "the hero facade: dark wall, upper windows on the city's own 3.0 x 3.4 m window grid (same as every building), four large shop windows cut out"})
rooms = ["room_search", "room_voice", "room_document", "room_language"]
for k, ((x, y), a) in enumerate(zip(WINS, rooms)):
    plates.append({"id": "room%d" % (k+1), "asset": a, "at": [x, y, ROOM_Z - 0.02*k], "size": [8.4, 4.9], "gain": 0.9,
      "why": "the room behind window %d, out of focus behind the glass (depth of field), lamp-lit: a person is at work there; 0.7 m wider than the glass each side so no edge shows through it from 12.9 m" % (k+1)})
    plates.append({"id": "frame%d" % (k+1), "asset": "window_frame_shop", "at": [x, y, GLASS_Z + 0.05], "size": [SWIN, HWIN], "gain": 1.0, "alphaTest": 0.5,
      "why": "a shop window's frame, one pane with no transom (round 6: a transom bar ran between the two lines of each question): the glass is a surface the words are written on"})
world['plates'] = plates

# ---------------- the work streams ----------------
amber = next(p for p in world['populations'] if p['id'] == 'amber')
phases = [p for p in amber['phases'] if p['id'] not in ('cube_back', 'work')]
cube = next(p for p in phases if p['id'] == 'cube')['shape']
cc, side = cube['center'], cube['size'][0]
bottom = cc[1] - side/2
srcs = []
for k in range(24):
    i, j = k % 6, k // 6
    srcs.append([round(cc[0] - side*0.4 + side*0.8*i/5, 1), round(bottom - 2, 1), round(cc[2] - side*0.3 + side*0.6*j/3, 1)])
ends, why_end = [], []
SILL = lambda y: y - HWIN/2 + 0.25
for k, (x, y) in enumerate(WINS):
    ends.append([x, SILL(y), GLASS_Z + 0.3]); why_end.append("hero window %d: the stream ends on the glass just above its sill, under the line where its answer is written, so it never crosses words" % (k+1))
GOLD = 2.399963
for m in range(20):
    rr = 650*math.sqrt((m + 0.5)/20); th = m*GOLD
    ends.append([round(1050 + rr*math.cos(th), 1), 12.0, round(-260 + rr*math.sin(th)*0.8, 1)]); why_end.append("a window elsewhere in the east district (sunflower spread: even, not random)")
paths = []
def plen(pts):
    return sum(dist(pts[i], pts[i+1]) for i in range(len(pts)-1))*1.03
for k, end in enumerate(ends):
    # hero streams use the four sources nearest the street (west-front corner), so they do not cross the others
    src = srcs[[0, 1, 6, 7][k]] if k < 4 else srcs[k]
    if k < 4:
        side = -1 if k % 2 == 0 else 1          # left column enters from the left, right column from the right: the block's middle stays clear
        xo = end[0] + side*5.5
        # over the roofs to a point 120 m above the block's outer edge, then straight down past the facade 2 m outside the window
        # frames (so they fall through the frame after the cut, beside the windows, never across them), then in along the sill line.
        # The point at 120 m makes the stream vertical by 70 m, so the bend never swings out toward the camera.
        pts = [src, [src[0] + (end[0]-src[0])*0.12, src[1]*0.62, src[2] + (end[2]-src[2])*0.12], [xo, 120.0, GLASS_Z + 2.0], [xo, 70.0, GLASS_Z + 2.0],
               [xo, end[1], GLASS_Z + 2.0], [end[0] + side*1.5, end[1], GLASS_Z + 0.6], end]
    else:
        pts = [src, [src[0] + (end[0]-src[0])*0.12, src[1]*0.62, src[2] + (end[2]-src[2])*0.12], [src[0] + (end[0]-src[0])*0.75, end[1] + 45, src[2] + (end[2]-src[2])*0.75], end]
    paths.append({"points": [r1(p) for p in pts], "share": 7 if k < 4 else 1, "why": why_end[k]})
L1 = plen(paths[0]['points'])
T_START = wt('where', 'So')
T_ARRIVE = wt('search', 'search') - 0.15
SLOW = {"last": 80.0, "speed": 8.0}
def transit(L, V):
    n, tt = 400, 0.0
    for k in range(1, n + 1):
        d = L*(k - 0.5)/n
        v = V if d < L - SLOW['last'] else V + (SLOW['speed'] - V)*(0.5 - 0.5*math.cos(math.pi*(d - (L - SLOW['last']))/SLOW['last']))
        tt += (L/n)/v
    return tt
lo, hi = 20.0, 400.0
for _ in range(60):
    mid = (lo + hi)/2
    if transit(L1, mid) > T_ARRIVE - T_START: lo = mid
    else: hi = mid
SPEED = round(hi, 1)
work = {"id": "work", "at": "@where.So", "mode": "stream", "agents": [0, 6000], "order": {"by": "axis", "axis": [0, -1, 0]}, "paths": paths,
  "lanes": 19, "radius": 2.2, "widthAlong": [[0, 1], [0.85, 1], [1, 0.45]], "speed": SPEED, "transit": round(T_ARRIVE - T_START, 3), "transit_why": "every stream takes the same %.2f s from the month to its window, so the month drains evenly from its lowest layer up (a level floor rising), from the question 'so where does it all go?' until the first tokens reach the first window as 'a search' is spoken" % (T_ARRIVE - T_START), "slow": SLOW, "slow_why": "work arriving: a stream runs fast through the sky and eases down to 8 m/s over its last 80 m, so the last stretch past the facade takes about two seconds and each token is seen going in (the motes close up as they slow, like traffic, so the ribbon thickens at the glass)", "loop": True, "edge": 0.005, "edge_why": "motes fade in and out over the first and last 2.5 m of a stream (0.5% of its length), so they are seen going in through the glass", "arrive": 0.12, "arrive_why": "a mote follows its lane closely (0.12 s spring), so a stream stays laminar through its bends", "alpha": 1,
  "tint": 0, "tintFade": 0.6,
  "share_why": "the four streams the camera follows into the windows carry 7 parts each and the twenty others 1 part, so a stream seen from 8 m is dense enough to read as a flow; seen from the sky all 24 read as threads", "speed_why": "one speed profile for every stream (%.0f m/s in the sky): the first tokens reach the first window as 'a search' is spoken (path 1 is %.0f m, from 'and' at %.2f s to %.2f s)" % (SPEED, L1, T_START, T_ARRIVE),
  "widthAlong_why": "each stream narrows to 45% as it enters a window: the same density through a smaller opening",
  "loop_why": "the month's tokens keep working: once through, a mote starts again at the sky end, so the city never runs dry",
  "tint_why": "at work they are tokens again: the cream count-colour of the comparison fades back to amber as they leave",
  "path_why": "every stream first falls straight down out of the month (the sky), then bends toward its window low over the roofs: tokens come down into the city, they do not burst outward", "why": "S10: 'So where does it all go? Each token is part of a small job': the month drains from its lowest layer first into 24 streams that come down into the city's windows; four of them go into the four windows of the street the camera visits. A stream is laminar: each mote keeps its lane."}
phases.append(work)
amber['phases'] = phases
cream = next(p for p in world['populations'] if p['id'] == 'cream')
cream['phases'] = [p for p in cream['phases'] if p['id'] != 'cback'] + [
  {"id": "cfade", "at": "@where.So", "mode": "form", "keep": True, "agents": {"phase": "ccube"}, "shape": next(p for p in cream['phases'] if p['id'] == 'ccube')['shape'],
   "alpha": 0, "fade": 0.2, "arrive": 0.8, "sway": 0.15, "swayRate": 0.25,
   "why": "the comparison is over: people's text holds its cube and fades out (0.2 s time constant, gone in about 0.6 s, before the first drop reaches the street), so the only thing that moves is the month going to work"}]
amber['near'] = [[0, [6, 16]], ["@search.A-0.4", [6, 16]], ["@search.A", [2.0, 4.0], "sine"], ["@lang:end+0.2", [2.0, 4.0]], ["@power.Electricity", [6, 16], "sine"]]
amber['near_why'] = "motes closer than 6-16 m fade (inside a swarm they would be blurred blobs at the lens); at the windows the camera is 8 m from the glass, so the fade moves to 2-4 m there and the streams stay seen"
amber['gain'] = amber['gain'] + [["@stream.Tokens", 0.65], ["@stream.stream:end", 0.95, "inout"]]   # act 1's keys (the cube's easing) stay
amber['gain_why'] = "0.65 keeps the dense swarm from blooming white; the streams brighten from 'Tokens' to 'one stream' because that line names them"

# ---------------- light: the grid, the windows, the two eras ----------------
city['lights']['gain'] = [[0, 0.5], ["@power.Electricity", 0.5], ["@power.energy:end", 1.5, "inout"], ["@power.factory:end", 1.5], ["@stream.stream:end", 0.8, "sine"]]
city['lights']['gain_why'] = "the street lights are the electric grid: they brighten over 'Electricity became a general kind of energy' (the line names them), hold while it lights rooms and runs factories, then settle as the tokens take over"
win = city['windows']
win['lit'] = 0.16
win['wave'] = {"center": [HERO_X, GLASS_Z], "radius": [[0, 0], ["@power.light", 0], ["@stream.work:end", 2600, "inout"]],
  "lit": [[0, 0.16], ["@power.light", 0.16], ["@power.room:end", 0.6, "inout"]],
  "why": "S14: 'one current could light a room': from the street the camera leaves, a wave of lit rooms spreads slowly across the whole city (2.6 km, from 'light' to the end of 'many kinds of work'): one current, every room"}
win['gain'] = [[0, 0.55], ["@stream.Tokens", 0.55], ["@stream.work:end", 0.8, "inout"], ["@minds.If", 0.8], ["@minds.hands:end", 0.45, "inout"]]
win['gain_why'] = "brighter while the tokens' 'many kinds of work' is said; dimmed for the last line of the act so the two eras can be lit in turn"
win['coldGain'] = [[0, 1], ["@power.run", 1], ["@power.factory:end", 2.5, "inout"], ["@stream.Tokens", 2.5], ["@stream.stream:end", 1, "inout"], ["@minds.strength", 1], ["@minds.hands:end", 4.0, "inout"], ["@minds.reach", 4.0], ["@minds.minds:end", 1.4, "inout"]]
win['coldGain_why'] = "the old industrial district (north-west, cold blue) is where the current 'ran a factory': it glows on 'run a factory', rests, and lights fully on 'the strength of our hands' before it gives way to the minds"
city['tint'] = {"color": "#ffb347", "zone": [[0, [1050, -260, 0, 450]], ["@stream.many", [1050, -260, 0, 450]], ["@stream.work:end", [1050, -260, 420, 450], "inout"], ["@minds.reach", [1050, -260, 420, 450]], ["@minds.minds:end+0.6", [1050, -260, 1100, 450], "inout"]],
  "gain": [[0, 0], ["@stream.many", 0], ["@stream.many+0.6", 1, "inout"]],
  "why": "amber windows spread outward from where the token streams went (the sunflower centre, 1050/-260): first on 'many kinds of work' (420 m), then wider on 'the reach of our minds'; a soft disc that grows, so it reads as spreading, not as a box switching on"}
win['coldLit'] = [[0, 0], ["@power.run", 0], ["@power.factory:end", 0.5, "inout"], ["@minds.strength", 0.5], ["@minds.hands:end", 0.75, "inout"]]
win['coldLit_why'] = "the old industrial district fills with cold electric light on 'run a factory' and fills further on 'the strength of our hands' (more windows, not only brighter ones), so it reads at 3.5 km"
world['fog']['density'] = [[0, 0.00062], ["@stream.Tokens", 0.00062], ["@minds.strength", 0.00024, "inout"]]
world['fog']['density_why'] = "the haze thins for the widest shot of the film (both eras, 4 km apart, in one frame); elsewhere it keeps far blocks quiet"

# ---------------- camera ----------------
cam = world['camera']
pos, tgt = cam['pos'], cam['target']
GP, GT = [GRID[0], GRID[1] + 0.3, GLASS_Z + CAM_D + 0.7], list(GRID)   # 0.7 m further than the words' reference distance: at 12.9 m the top window's words sat 53 px from the top edge (text check, title-safe starts at 54); here they keep 66 px and stay inside title-safe     # the block, straight on, from across the street
CUp, CUt = [520.0, 190.0, 250.0], [760.0, 10.0, -420.0]     # S14: up and back over the east district; the street's ribbon falls on the right third, the left third stays clear for the words
WIDEp, WIDEt = [-50.0, 1500.0, 2400.0], [-50.0, 0.0, -600.0]  # S17: the whole city; the camera sits on the midline between the two districts so the old one lands on the left third (past = left) and the new one on the right third
for nm, p in (("west district", [-1150, 40, -520]), ("east", [1300, 60, -400]), ("street", [HERO_X, 10, GLASS_Z])):
    print('WIDE sees', nm, [round(v) for v in project(WIDEp, WIDEt, p)])
def key(lst, t, v, e=None, *extra): lst.append([t, r1(v)] + ([e] if e else []) + list(extra))
# Round 4 (soft): the cut into act 2. From the two volumes to the street is 357 m down and a 100-degree change of view; done as one
# move in the 6.5 s between 'again' and 'a search', it would cross the scene at 1 to 3.6 times its depth per second (measured). So:
# shot A: the camera stays with the month and tilts down as the streams start to fall out of it (40 deg from 'So where does it all go?' to 'Each',
#   under 20 deg/s); cut on the paragraph break after 'go?', matched on the motion: the streams keep falling in the next frame;
#   the cut comes on "small" in "part of a small job", when the first tokens of the four hero streams are at the top of the new frame, so they fall
#   straight into the new frame (measured: a cut at the end of 'go?' showed an empty facade for 1.6 s);
# shot B: 22 m from the block, over the avenue, looking 15 deg down at the block of four windows as the streams fall into frame beside
#   them; it comes in to 12.9 m (an orbit-dolly about the block's centre, under 0.8 of its depth per second), arriving as 'a search
#   comes' is said, and holds: the four jobs are written one after another and the eye moves, not the camera (a 0.6 m push keeps it alive).
TA = [920.0, 200.0, -235.0]                                   # under the month, where the streams fall straight down before they bend
B0 = add(GRID, [0, 22*0.2588, 22*0.9659])
CUT = "@where.small"  # cut as "a small job" is said (the jobs are seen as they are named); measured on the real take (Dec 15): the first hero tokens cross the new frame's top edge (y 16 m at the facade) at 37.8 s (lower windows) and 38.0 s (upper), so at the cut they are falling into it; at "part" (37.38) the frame stayed empty for 0.4 s
key(pos, "@where.Each", add(pos[-1][1], [-2, -4, 4]), "sine"); key(tgt, "@where.Each", TA, "sine")
key(pos, CUT, B0, "hold"); key(tgt, CUT, GRID, "hold")
key(pos, "@search.comes", GP, "sine", "dolly", r1(GRID)); key(tgt, "@search.comes", GT, "sine")
key(pos, "@power.became", add(GP, [0, 0, -0.6]), "sine"); key(tgt, "@power.became", GT, "sine")   # held until the window words have gone (they leave on "Electricity"): the text check found them shrinking to 55 px when the pull began at the end of the line before
# the pull-back for electricity: one orbit-dolly about the block (12.9 m out to 310 m, up and back over the east district) over the
# 'became a general kind of energy, one current could light a room or run...', ending as 'run' is said (it starts once the window words have left)
CUp = add(GRID, mul(sub(CUp, GRID), 0.75))
key(pos, "@power.run", CUp, "sine", "dolly", r1(GRID)); key(tgt, "@power.run", CUt, "sine")
key(pos, "@stream.Tokens", add(CUp, [-20, 25, 40]), "sine"); key(tgt, "@stream.Tokens", CUt, "sine")
key(pos, "@minds.strength", WIDEp, "sine", "dolly"); key(tgt, "@minds.strength", WIDEt, "sine")
key(pos, "@minds.minds:end", add(WIDEp, [0, -20, -60]), "sine"); key(tgt, "@minds.minds:end", WIDEt, "sine")
cam['why'] = cam['why'] + (" Act 2: it tilts down from the month as the streams fall, cuts late in the paragraph break to 22 m from the block of four windows as the streams fall into the frame beside them, and comes in to it, "
  "holds still while the four jobs are written one after another, pulls up and back while electricity lights the city's rooms, "
  "drifts over the lit city while tokens are compared to that current, and rises slowly over the whole of 'Tokens are becoming...' to the widest frame, so both eras are in one frame for 'hands' and 'minds'. "
  "Soft: every move eases in and out (cubic, not quint), and the long moves take a whole sentence.")

json.dump(world, open(ROOT + 'units/world.json', 'w'), indent=1)

# ---------------- act 2 words ----------------
REF = CAM_D
OUT = "@power.Electricity"     # all four jobs stay written, four kinds of work at once in one building, until "Electricity" is said; the camera pulls away only after they have gone
def glass(id, k, dy, tier, words, why, wrap=700, t_out=OUT):
    x, y = WINS[k]
    return {"type": "pin", "id": id, "at3d": [x, round(y + dy, 3), GLASS_Z + 0.1], "scaleWithDepth": REF, "out": {"at": t_out, "dur": "std"},
      "pinned": [{"type": "text", "tier": tier, "at": [0, 0], "text": " ".join(w[0] for w in words), "words": [{"text": w[0], "t": w[1]} for w in words], "wrap": wrap,
                  "backing": {"fill": "rgba(6,8,14,0.62)", "pad": [30, 16], "feather": 22}}],
      "why": why + " (written on the glass: it scales with the window as the camera moves)"}
def typed(text, t0, rate=0.11):
    return [(w, round(t0 + i*rate, 3)) for i, w in enumerate(text.split())]
def spoken(pairs): return [(w, round(t, 3)) for w, t in pairs]
# layout inside a 7 x 3.8 m window seen from 12.9 m (115 px per metre, window 805 x 437 px; text 70 px, wrap 700 px):
# the person's words on the upper half (two lines, baseline 1.25 m above centre), the answer on the lower half (baseline 0.53 m below),
# the stream lands on the sill under both, so nothing crosses a word
YI, YO = 1.25, -0.53
s = wt
kids = [
  glass("w1-in", 0, YI, "must", typed("how far away is the moon?", s('search', 'search')), "window 1 (top left), a search: the question a person typed, in cream (people's text)"),
  glass("w1-out", 0, YO, "amber", spoken([("About", s('search', 'back')), ("384,400", s('search', 'as')), ("km", s('search', 'written')), ("on", s('search', 'answer')), ("average.", s('search', 'answer') + 0.2)]),
        "window 1: the answer is written word by word in amber as the stream arrives (tokens out); Moon's mean distance 384,400 km (NASA)"),
]
# window 2: a voice, drawn as a cream waveform (what a person said), then the amber text
env = [0.30, 0.55, 0.85, 0.70, 0.40, 0.20, 0.60, 0.95, 0.80, 0.50, 0.25, 0.15, 0.45, 0.75, 1.00, 0.65, 0.35, 0.20, 0.55, 0.85, 0.60, 0.30, 0.15, 0.10]
t0, t1 = s('voice', 'voice'), s('voice', 'becomes')
bars = [{"type": "rect", "box": [-358 + 30*i, -int(52*e), 16, int(104*e)], "radius": 8, "fill": "#f3e7d3", "in": {"at": round(t0 + (t1 - t0)*i/len(env), 3), "dur": 0.15, "preset": "fade"}} for i, e in enumerate(env)]
kids.append({"type": "pin", "id": "w2-in", "at3d": [WINS[1][0], round(WINS[1][1] + 1.06, 3), GLASS_Z + 0.1], "scaleWithDepth": REF, "out": {"at": OUT, "dur": "std"}, "pinned": bars,
  "why": "window 2 (top right), a voice: the spoken words as a cream waveform (24 bars, 720 px), drawn left to right while 'a voice' is said, on the line the person's words take in the other windows; its envelope follows the words below (one cluster per word), not noise"})
kids.append(glass("w2-out", 1, YO, "amber", spoken([("Running", s('voice', 'text')), ("ten", s('voice', 'text') + 0.18), ("minutes", s('voice', 'text') + 0.36), ("late.", s('voice', 'text') + 0.54)]),
  "window 2: the same words as text, in amber"))
kids.append(glass("w3-in", 2, 1.3, "must", typed("Residential lease", s('voice', 'long'), 0.2), "window 3 (bottom left), a long document: names the lease on the desk behind the glass"))
for j, (line, word, dt) in enumerate([("12-month lease", 'summary', 0.0), ("Rent due on the 1st", 'summary', 0.3), ("60 days' notice", 'summary', 0.6)]):
    kids.append(glass("w3-out%d" % j, 2, round(0.43 - 0.74*j, 2), "amber", typed(line, s('voice', word) + dt, 0.07),
      "window 3: the summary, three one-line terms, written as 'a summary' is said; they are clauses 1, 2 and 5 printed on the lease asset (term, rent day, notice)"))
kids.append(glass("w4-in", 3, YI, "must", typed("Where is the train station?", s('lang', 'written'), 0.09), "window 4 (bottom right): words written in one language (cream)"))
kids.append(glass("w4-out", 3, YO, "amber", spoken([(w, s('lang', 'read') + 0.12*i) for i, w in enumerate("¿Dónde está la estación de tren?".split())]),
  "window 4: read in another, written in amber as 'are read in another' is spoken"))
def screen(id, tier, y, txt, t_in, t_out, why, x=960, wrap=None, align=None):
    ex = {}
    if wrap: ex["wrap"] = wrap; ex["words"] = [{"text": w, "t": -1e9} for w in txt.split()]
    if align: ex["style"] = {"align": align}
    return {"type": "text", "id": id, "tier": tier, "at": [x, y], "text": txt, **ex, "in": {"at": t_in, "dur": "std", "preset": "rise"}, "out": {"at": t_out, "dur": "quick"}, "why": why}
kids += [
  screen("s15-e", "cold", 150, "electricity · one current, many uses", "@power.became", "@minds.If-0.3", "S15: names what the brightening street lights are, while the line about electricity is said; upper left, clear of the city's centre", x=150, align="left"),
  screen("s15-t", "amber", 240, "tokens · one stream, many kinds of work", "@stream.Tokens", "@minds.If-0.3", "S15: the other half of the comparison, under it, in the token colour, as 'Tokens are becoming something like that' is said", x=150, align="left"),
  {"type": "pin", "id": "s17-phys", "at3d": [-880, 300, -520], "in": {"at": "@minds.strength", "dur": "std", "preset": "fade"}, "out": {"at": "@minds.minds:end+0.6", "dur": "quick"},
   "pinned": [{"type": "text", "tier": "cold", "at": [0, 0], "text": "the strength of our hands", "style": {"align": "center"}, "backing": "rgba(6,8,14,0.62)"}], "why": "S17: over the old industrial district (where the current ran the factories) as 'the strength of our hands' is said"},
  {"type": "pin", "id": "s17-cog", "at3d": [800, 300, -260], "in": {"at": "@minds.reach", "dur": "std", "preset": "fade"}, "out": {"at": "@minds.minds:end+0.6", "dur": "quick"},
   "pinned": [{"type": "text", "tier": "amber", "at": [0, 0], "text": "the reach of our minds", "style": {"align": "center"}, "backing": "rgba(6,8,14,0.62)"}], "why": "S17: over the east district the token streams went into, as 'the reach of our minds' is said"},
]
a2 = {"type": "group", "id": "a2", "chapter": "Work", "time": ["@where.So", "@begin:start"], "children": kids,
  "why": "Act 2 words: on the glass, what a person gave (cream) and what the tokens gave back (amber), each written as it is spoken; then only the scales and names the narration says."}
json.dump(a2, open(ROOT + 'units/a2.json', 'w'), indent=1, ensure_ascii=False)
print('speed', SPEED, 'L1', round(L1), 'start', T_START)
