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
# Round 7 (review r6, blocker 2: "a 2 x 2 grid of text cards on a flat facade"): the four shops stand in one row along the street, and
# the camera walks from one to the next, so each job has the frame to itself while it is named. The narration now pauses between the
# jobs (take_pace_v4.py: 1.3 s after 'answer' and 'summary', a 0.8 s breath at 'text;'), and each walk takes 1.6-1.8 s: 6.2 m at 8.5 m
# from the glass peaks under 0.8 of its distance per second.
WINS = [(765.7, 6.0), (771.9, 6.0), (778.1, 6.0), (784.3, 6.0)]   # window centres (facade.py holes at 13.7, 19.9, 26.1, 32.3 m from the left edge, y 6.0)
WIN = [x for x, y in WINS]
SWIN, HWIN = 5.4, 3.8                     # shop windows 5.4 x 3.8 m, 0.8 m of stone between them (6.2 m apart)
WIN_Y = 6.0
GRID = [HERO_X, WIN_Y, -20.5]             # centre of the row
ROOM_Z = GLASS_Z - 1.2                     # rooms 1.2 m behind the glass, side by side (6.2 m each, one per shop): from 8.5 m the hole shows 6.2 m of room
CAM_D = 8.5                               # camera distance from the glass: a window (5.4 x 3.8 m) is 942 x 663 px, 49% of the frame's width and 61% of its height

# round 9 (r8 review B2: nothing in frame said 'factory' as 'run a factory' was said): the power station of the old industrial district,
# a row of four stacks (140 m, 13 m wide, windowless) on the district's east edge. From the end of the fly-back (about 1.75 km) they stand
# about 120 px tall over the roofs (round 9 stills: at 90 m and 2 km they were 40 px and lost in the haze), dark against the cold sky glow that rises behind them on 'run a factory';
# in the widest shot they mark the old district on the left third. One row, even spacing: a plant is built to a plan, so nothing is scattered.
STACKS = [{"x": -720.0, "z": z, "w": 13.0, "d": 13.0, "h": 140.0, "plain": 2, "why": "a stack of the old district's power station (S15 'run a factory', S17 'the strength of our hands')"} for z in (-360.0, -430.0, -500.0, -570.0)]
city = world['city']
city['hero'] = [
    {"x": HERO_X, "z": -41.0, "w": HERO_W, "d": 30.0, "h": HERO_H, "plain": True, "why": "the hero building; its street face is set back to z -26 so the rooms can stand between it and the window plate"},
    {"x": 725.5, "z": -35.5, "w": 53.0, "d": 30.0, "h": 18.0, "why": "street wall, west neighbour: lower (older), flush with the glass line"},
    {"x": 675.5, "z": -35.5, "w": 45.0, "d": 30.0, "h": 23.0, "why": "street wall continues west"},
    {"x": 824.5, "z": -35.5, "w": 51.0, "d": 30.0, "h": 34.0, "why": "street wall, east neighbour: taller (east is the present)"},
    {"x": 876.0, "z": -35.5, "w": 50.0, "d": 30.0, "h": 41.0, "why": "street wall continues east"},
] + STACKS
city['hero_why'] = "the act 2 street: one building with four big windows, between neighbours that close the street so the windows read as part of a city, not a set"
city['lights']['inset'] = 16
city['lights']['inset_why'] = "the avenue's lamps stand 16 m in from each kerb (4 m either side of the centre line), behind the camera while it faces the windows from 12.9 m, so no lamp crosses the glass text"
city['lights']['median'] = True
city['lights']['median_why'] = "round 10 (r9 review B3: the avenue's two middle rows, 8 m apart, merged into a pair of white rails toward the horizon): the avenue is a boulevard with one row of lamps on its centre line (still 20 m from each facade, behind the camera at the windows); side-street lamps now stop at its kerbs, so no grid of dots crosses it, and each lamp lights a pool on the road"

plates = []
plates.append({"id": "facade", "asset": "hero_facade", "at": [HERO_X, HERO_H/2, GLASS_Z], "size": [HERO_W, HERO_H], "gain": 1.0, "alphaTest": 0.5,
  "why": "the hero facade: dark wall, upper windows on the city's own 3.0 x 3.4 m window grid (same as every building), four large shop windows cut out"})
rooms = ["room_search_row", "room_voice_row", "room_document_row", "room_language_row"]
for k, ((x, y), a) in enumerate(zip(WINS, rooms)):
    plates.append({"id": "room%d" % (k+1), "asset": a, "at": [x, y, ROOM_Z], "size": [6.2, 4.9], "gain": 0.9,
      "why": "the room behind shop %d, out of focus behind the glass (depth of field), lamp-lit: a person is at work there; the middle 6.2 m of the room render, so the four shops stand side by side and, while the camera walks, the next shop's room shows at the edge of the glass" % (k+1)})
    plates.append({"id": "frame%d" % (k+1), "asset": "window_frame_shop", "at": [x, y, GLASS_Z + 0.05], "size": [SWIN, HWIN], "gain": 1.0, "alphaTest": 0.5,
      "why": "a shop window's frame, one pane with no transom (round 6: a transom bar ran between the two lines of each question): the glass is a surface the words are written on"})
# round 7 (B3): the sky over the old industrial district glows cold blue while 'run a factory' is said, so the factories read at 2 km
# as a lit district, the way a powered town lights the haze above it. Additive light (it brightens, never covers), facing the
# avenue camera (yaw 76 deg), its horizon line on the district's roofs (16 m); it fades as the token stream takes over the story.
plates.append({"id": "factory_glow", "asset": "glow_cold", "at": [-1150, 142, -520], "size": [1500, 450], "yaw": 76.4, "blend": "add",
  "depthWrite": False, "alphaTest": 0.0, "fog": False, "gain": 1.0,
  "opacity": [[0, 0], ["@power.energy", 0], ["@power.energy:end", 0.55, "inout"], ["@stream.token+1.0", 0.55], ["@stream.stream:end", 0, "inout"]],
  "why": "the sky glow of a powered district: shows where the current 'runs a factory' (cold blue = the industrial past)"})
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
        side = -1                               # round 7: every stream comes down on the stone pier to its window's left and runs in along the sill, so walking left to right the stream is met before the words
        xo = end[0] + side*(SWIN/2 + 0.4)
        # over the roofs to a point 120 m above the block's outer edge, then straight down past the facade 2 m outside the window
        # frames (so they fall through the frame after the cut, beside the windows, never across them), then in along the sill line.
        # The point at 120 m makes the stream vertical by 70 m, so the bend never swings out toward the camera.
        pts = [src, [src[0] + (end[0]-src[0])*0.12, src[1]*0.62, src[2] + (end[2]-src[2])*0.12], [xo, 120.0, GLASS_Z + 2.0], [xo, 70.0, GLASS_Z + 2.0],
               [xo, end[1], GLASS_Z + 1.2], [end[0] + side*1.5, end[1], GLASS_Z + 0.5], end]
    else:
        pts = [src, [src[0] + (end[0]-src[0])*0.12, src[1]*0.62, src[2] + (end[2]-src[2])*0.12], [src[0] + (end[0]-src[0])*0.75, end[1] + 45, src[2] + (end[2]-src[2])*0.75], end]
    paths.append({"points": [r1(p) for p in pts], "share": 4 if k < 4 else 1, "why": why_end[k]})
L1 = plen(paths[0]['points'])
T_START = wt('where', 'And')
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
work = {"id": "work", "at": "@where.And", "mode": "stream", "agents": [0, 6000], "order": {"by": "axis", "axis": [0, -1, 0]}, "paths": paths,
  "lanes": 9, "radius": 0.5, "radius_why": "round 15 (Hadi, Dec 19: swarm density not proper in places; stills at 42-51 s: each 2.4 m-wide, 19-lane stream spread over the piers and sills like drizzle around the words on the glass): 0.5 m and 9 lanes, so a stream falling on a 0.8 m pier stays on the pier and reads as one thread delivering the work, a secondary layer beside the words, which are the characters here; earlier: 1.2 m, 19 lanes", "widthAlong": [[0, 1], [0.85, 1], [1, 0.45]], "speed": SPEED, "transit": round(T_ARRIVE - T_START, 3), "transit_why": "every stream takes the same %.2f s from the month to its window, so the month drains evenly from its lowest layer up (a level floor rising), from the question 'so where does it all go?' until the first tokens reach the first window as 'a search' is spoken" % (T_ARRIVE - T_START), "slow": SLOW, "slow_why": "work arriving: a stream runs fast through the sky and eases down to 8 m/s over its last 80 m, so the last stretch past the facade takes about two seconds and each token is seen going in (the motes close up as they slow, like traffic, so the ribbon thickens at the glass)", "loop": True, "edge": 0.005, "edge_why": "motes fade in and out over the first and last 2.5 m of a stream (0.5% of its length), so they are seen going in through the glass", "arrive": 0.12, "arrive_why": "a mote follows its lane closely (0.12 s spring), so a stream stays laminar through its bends", "alpha": 1,
  "tint": 0, "tintFade": 0.6,
  "share_why": "round 15: 4 parts (was 7), with the narrower lane: the same line density as before in a thread a third as wide, so the shop shots lose the scattered drops, not the flow. The four streams the camera follows into the windows carry 7 parts each and the twenty others 1 part, so a stream seen from 8 m is dense enough to read as a flow; seen from the sky all 24 read as threads", "speed_why": "one speed profile for every stream (%.0f m/s in the sky): the first tokens reach the first window as 'a search' is spoken (path 1 is %.0f m, from 'and' at %.2f s to %.2f s)" % (SPEED, L1, T_START, T_ARRIVE),
  "widthAlong_why": "each stream narrows to 45% as it enters a window: the same density through a smaller opening",
  "loop_why": "the month's tokens keep working: once through, a mote starts again at the sky end, so the city never runs dry",
  "tint_why": "at work they are tokens again: the cream count-colour of the comparison fades back to amber as they leave",
  "path_why": "every stream first falls straight down out of the month (the sky), then bends toward its window low over the roofs: tokens come down into the city, they do not burst outward", "why": "S10: 'So where does it all go? Each token is part of a small job': the month drains from its lowest layer first into 24 streams that come down into the city's windows; four of them go into the four windows of the street the camera visits. A stream is laminar: each mote keeps its lane."}
phases.append(work)
amber['phases'] = phases
cream = next(p for p in world['populations'] if p['id'] == 'cream')
cream['phases'] = [p for p in cream['phases'] if p['id'] != 'cback'] + [
  {"id": "cfade", "at": "@where.And", "mode": "form", "keep": True, "agents": {"phase": "ccube"}, "shape": next(p for p in cream['phases'] if p['id'] == 'ccube')['shape'],
   "alpha": 0, "fade": 0.2, "arrive": 0.8, "sway": 0.15, "swayRate": 0.25,
   "why": "the comparison is over: people's text holds its cube and fades out (0.2 s time constant, gone in about 0.6 s, before the first drop reaches the street), so the only thing that moves is the month going to work"}]
amber['near'] = [[0, [6, 16]], ["@howmuch:end-0.5", [6, 16]], ["@howmuch:end", [40, 90], "sine"], ["@tenth:end+0.4", [40, 90]], ["@tenth:end+1.4", [6, 16], "sine"], ["@search.A-0.4", [6, 16]], ["@search.A", [2.0, 4.0], "sine"], ["@lang:end+0.2", [2.0, 4.0]], ["@power.electron", [6, 16], "sine"]]
amber['near_why'] = "round 17 (r16 review B4: as the camera rose to the cube on 'a tenth', the gathering motes passed the lens and filled the frame): motes nearer than 40-90 m fade from the end of 'How much' until the cube has formed; r14 and r15 stills at 9.5-12.5 s: with the camera inside the 92 m swarm for the token line, motes filled every part of the frame as even noise behind the word tiles): while the token is defined the motes nearer than 40-75 m fade, so the swarm shows as one body in the distance and the tiles stand on clear ground; motes closer than 6-16 m fade (inside a swarm they would be blurred blobs at the lens); at the windows the camera is 8 m from the glass, so the fade moves to 2-4 m there and the streams stay seen"
amber['gain'] = amber['gain'] + [["@lang:end+0.45", 0.65], ["@power.electron+0.3", 0.0, "inout"], ["@stream.token", 0.0], ["@stream.token+0.8", 0.5, "inout"], ["@stream.stream:end", 0.55, "inout"], ["@minds.cognitive", 0.55], ["@minds:end+0.85", 0.85, "inout"]]   # round 12 (r11 review B2: the cut into the 2026 street lost the stream as the element the two shots share): the stream brightens again over the held wide frame, after both captions are on (seen from 800 m its core no longer clips), so it is the brightest moving thing in the frame at the cut and the street shot picks it up   # round 11 (r10 review B2: the stream cores still clipped to white over the lit city): 0.55   # round 9 (r8 review B2: as the camera flew back past the falling streams, their cores clipped to white at 58.9 s): the streams ease to 0.42 while the camera is close to them, and rise once it has landed high over the city   # act 1's keys (the cube's easing) stay
amber['gain_why'] = "round 18 (r17 review N1: at 0.25 the near shop streams still read at full strength and crossed the electron caption): 0 while the electron stream is named (r18 review note 1: at 0.05 faint threads still ran behind its caption); round 16 review B2: while 'the electron stream' is said the token streams dim to 0.25 so the cold current is the one stream that reads, and they come back on 'token'; 0.65 keeps the dense swarm from blooming white; the streams brighten from 'Tokens' to 'one stream' because that line names them"

# ---------------- light: the grid, the windows, the two eras ----------------
city['lights']['gain'] = [[0, 0.25], ["@power.electron", 0.25], ["@power.energy:end", 0.45, "inout"], ["@power.energy:end", 0.45], ["@stream.stream:end", 0.3, "sine"]]; city['lights']['size'] = 1.9; city['lights']['avenueStep'] = 1.0; city['lights']['avenueStep_why'] = "round 9 (r8 B3): the avenue's two middle rows had a lamp every 7 m, so from the air they merged into two bright rails; one every 14 m, as on the side streets, reads as a row of lamps"; city['lights']['size_why'] = "round 9 (r8 review B3: the avenue's rows of lights read as white rails): each light is a larger, softer mote at about half the brightness, so a row reads as a feathered current of light along the street; the rise on 'Electricity' is still a doubling"   # round 8: peak 0.9 (was 1.5: the lamp rows read as laser lanes, r7 review B3); the rise is still a doubling, so the grid still visibly brightens on 'Electricity'
win_cold_why = "round 8 (r7 review B2: the rooms the current lit were the same honey as every other window, so no room visibly lit by electricity): while the electricity line is said, the rooms the wave lights take the grid's own cold blue (the colour the film gives the industrial past and electricity); they warm back to honey over 'Tokens are becoming something like that', the comparison the next line draws"
city['lights']['gain_why'] = "the street lights are the electric grid: they brighten over 'Electricity became a general kind of energy' (the line names them), hold while it lights rooms and runs factories, then settle as the tokens take over"
win = city['windows']
win['lit'] = 0.16
win['wave'] = {"center": [HERO_X, GLASS_Z], "radius": [[0, 0], ["@power.energy", 0], ["@stream.intelligence:end", 2600, "inout"]],
  "lit": [[0, 0.16], ["@power.energy", 0.16], ["@power.energy:end", 0.6, "inout"]], "radius_why": "round 16: the rooms light outward from the street as the electron stream's front reaches it, on 'energy'",
  "why": "S14: 'one current could light a room': from the street the camera leaves, a wave of lit rooms spreads slowly across the whole city (2.6 km, from 'light' to the end of 'many kinds of work'): one current, every room"}
win['waveCold'] = [[0, 0], ["@power.energy", 0], ["@power.energy+0.4", 1, "inout"], ["@stream.token", 1], ["@stream.intelligence:end", 0, "inout"]]
win['waveCold_why'] = win_cold_why
win['gain'] = [[0, 0.55], ["@stream.token", 0.55], ["@stream.intelligence:end", 0.8, "inout"], ["@minds.If", 0.8], ["@minds.physical:end", 0.45, "inout"]]
win['gain_why'] = "brighter while the tokens' 'many kinds of work' is said; dimmed for the last line of the act so the two eras can be lit in turn"
win['coldGain'] = [[0, 1], ["@power.electron", 1], ["@power.energy:end", 3.5, "inout"], ["@stream.token", 3.5], ["@stream.stream:end", 1, "inout"], ["@minds.industrial", 1], ["@minds.physical:end", 4.0, "inout"], ["@minds.cognitive", 4.0], ["@minds.power#2:end", 1.4, "inout"]]
win['coldGain_why'] = "the old industrial district (north-west, cold blue) is where the current 'ran a factory': it glows on 'run a factory' (3.5x: at 2.2 km, the left third of the frame, it has to read through the haze), rests, and lights fully on 'the strength of our hands' before it gives way to the minds"
city['tint'] = {"color": "#ffb347", "zone": [[0, [1050, -260, 0, 450]], ["@minds.this", [1050, -260, 0, 450]], ["@minds.cognitive", [1050, -260, 520, 450], "sine"], ["@minds.power#2:end+0.6", [1050, -260, 1100, 450], "inout"]],
  "gain": [[0, 0], ["@minds.this", 0], ["@minds.this+1.0", 1, "sine"]], "zone_why": "round 16 (beat 24): the east district lights amber from where the token streams went, window by window outward, from 'this could be the start of an era' to 'cognitive power'; before that only the old district is lit (beat 23)", "gain_why": "round 10 (r9 review B2: the whole district switched to honey in 0.5 s on 'many kinds of work', +48% mean brightness, and lit the honey caption's background to 3.1:1): the spread starts after both captions have left and grows over 2.8 s, with the disc's radius, as the next line begins",
  "why": "amber windows spread outward from where the token streams went (the sunflower centre, 1050/-260): first on 'many kinds of work' (420 m), then wider on 'the reach of our minds'; a soft disc that grows, so it reads as spreading, not as a box switching on"}
win['coldLit'] = [[0, 0], ["@power.energy", 0], ["@power.energy:end", 0.65, "inout"], ["@minds.industrial", 0.65], ["@minds.physical:end", 0.75, "inout"]]
win['coldLit_why'] = "the old industrial district fills with cold electric light on 'run a factory' and fills further on 'the strength of our hands' (more windows, not only brighter ones), so it reads at 3.5 km"
world['fog']['density'] = [[0, 0.00062], ["@power.energy", 0.00062], ["@power.energy:end+0.5", 0.0004, "inout"], ["@stream.token", 0.0004], ["@minds.industrial", 0.00015, "inout"]]   # round 11: the wide frame now sees the old district from 3.3 km (r11 stills: lost in the haze at 0.00024; at 0.00012 the bare land past the city showed)
world['fog']['density_why'] = "the haze thins a little on 'run a factory', so the factory district on the horizon (2.2 km) can be seen lighting, and more for the widest shot of the film (both eras, 4 km apart, in one frame); elsewhere it keeps far blocks quiet"

# ---------------- round 16, beat 19: the electron stream ----------------
# 'If the electron stream was a general form of energy': a cold blue-white current (the film's colour for electricity and the
# industrial past) leaves the old district's power station (the four stacks, x -720) as the line starts, runs east along the avenue's
# lamp line (its centre, z 0, lamp height) and peels off into the cross streets on the way, so it reaches every street; its front
# reaches the hero street on 'energy', where the rooms then light (the window wave). The camera flies back west over the avenue, so the
# current comes toward it down the avenue. 'the token stream is a general form of intelligence': the amber streams keep falling into the
# same street's windows beside it, the parallel drawn on the same streets; the current fades as the crane rises (it has been named and
# compared; from there the two eras are shown as districts).
_ES = [-700.0, 10.0, -330.0]; _EA = [-640.0, 7.0, 0.0]; _EH = [700.0, 7.0, 0.0]   # stills (r16, 62.6 s): ending at the hero block put the current 3.5 m under the lens as the fly-back passed over the avenue; it ends at the cross street west of the block
_ES = [-760.0, 7.0, 0.0]   # stills (r16, 64.5 s): a bend from the stacks (z -330) onto the avenue read as a hook from the avenue camera, so the current starts in the old district where the avenue begins, under the glowing sky of the power station, and runs straight
_epaths = [{"points": [_ES, _EA, [0.0, 7.0, 0.0], _EH], "share": 6, "why": "the trunk: from the old district along the avenue's lamp line to the hero street"}]
# stills (r16, 64.5-66.5 s): branches into cross streets turned into loops at the trunk (the path's rounded corners seen end-on), so the
# current is one trunk; that it reaches every street is shown by the lamps of every street brightening as it arrives (city lights gain)

sys.path.insert(0, ROOT + "tools/author"); import camsim
_te0, _te1 = camsim.resolve("@power.electron"), camsim.resolve("@power.energy")
_eL = sum(dist(_epaths[0]['points'][i], _epaths[0]['points'][i+1]) for i in range(3))
electron = {"id": "electron", "count": 2400, "color": "#b9c9ea", "hot": "#e6eeff", "size": 1.0, "streak": 0.06, "maxStreak": 8.0,
  "gain": [[0, 0], ["@power.electron", 0], ["@power.electron+0.3", 0.5, "sine"], ["@minds.physical:end+0.3", 0.5], ["@minds.era", 0, "sine"]],
  "gain_why": "on with the line that names it; it stays lit, beside the token stream, through 'So humanity, with its machines, is now processing language at this scale' (round 16 review B2: it died at 69.7 s), and goes as 'Think about it' is said",
  "t0": round(_te0 - 0.2, 2), "near": [[0, [14.0, 30.0]]], "near_why": "r16 stills (63.4 s): the current passed 12 m from the lens as the camera left the street, a blurred white bar at the frame edge; motes nearer than 14-30 m fade", "start": {"kind": "ball", "center": _ES, "radius": 2, "alpha": 0},
  "phases": [{"id": "current", "at": "@power.electron", "mode": "stream", "agents": [0, 2400], "paths": _epaths, "lanes": 5, "radius": 1.2,
              "speed": round(_eL/(_te1 - _te0), 1), "speed_why": "the front reaches the hero street on 'energy' (%.2f s after 'electron'): electricity is the fastest thing in the film" % (_te1 - _te0),
              "slow": {"last": 1.0, "speed": round(_eL/(_te1 - _te0), 1)}, "loop": True, "edge": 0.02, "arrive": 0.15, "alpha": 1}],
  "flock": {"k": 7, "cell": 9, "speed": [10, 15], "turn": 2.2, "separate": 30, "align": 2.6, "cohere": 0.1, "centroid": -0.01, "flat": 1.0, "bound": 0.8, "sep": 11.0, "why": "unused (the current only streams); speed 10-15 m/s; turn rate at most 2.2 rad/s"},
  "core": 0.3, "soft": 0.8,
  "why": "beat 19, 'the electron stream': a current, drawn with the same stream grammar as the tokens but in the cold colour of electricity, from the power station into every street"}
world['populations'] = [p for p in world['populations'] if p['id'] != 'electron'] + [electron]
# round 18 (r17 review N1: while 'the electron stream' is said the camera is still at shop 4's glass and the current is out of frame until
# 'energy'): the same current also runs along the shop street itself, along the sills of the hero windows in front of the lens, west to east
# from where the avenue's trunk ends, so a cold current is in the frame from the word 'electron'; it fades as the camera leaves the street
# and the trunk down the avenue takes over
_esh = [[700.0, 7.0, 0.0], [735.0, 5.0, -16.0], [760.0, 4.3, -19.8], [800.0, 4.3, -19.8], [860.0, 4.3, -19.8]]
eshop = {"id": "eshop", "count": 2600, "color": "#b9c9ea", "hot": "#e6eeff", "size": 0.3, "streak": 0.3, "maxStreak": 14.0,
  "gain": [[0, 0], ["@power.electron", 0], ["@power.electron+0.25", 0.6, "sine"], ["@power.energy", 0.6], ["@power.energy:end+0.4", 0, "sine"]],
  "t0": round(_te0 - 6.0, 2), "near": [[0, [1.5, 3.0]]], "near_why": "it passes 6-9 m from the lens at the glass; only motes nearer than 1.5-3 m fade",
  "start": {"kind": "ball", "center": _esh[0], "radius": 1, "alpha": 0},
  "phases": [{"id": "street", "at": round(_te0 - 5.5, 2), "mode": "stream", "agents": [0, 2600], "paths": [{"points": _esh, "why": "from the trunk's end along the shop windows' sills, west to east"}], "lanes": 3, "radius": 0.15,
              "speed": 40.0, "loop": True, "edge": 0.02, "arrive": 0.15, "alpha": 1,
              "why": "already flowing (it starts 5.5 s before the word, unseen, the time its front takes to run the 175 m street at 40 m/s, so the street is full of current when it fades in on 'electron')"}],
  "flock": electron["flock"], "core": 0.3, "soft": 0.8,
  "why": "beat 19, 'the electron stream': the cold current in the street the camera is in, as it is named"}
world['populations'] = [p for p in world['populations'] if p['id'] != 'eshop'] + [eshop]
_fg = next(pl for pl in plates if pl['id'] == 'factory_glow')
_fg['opacity'] = [[0, 0], ["@power.electron", 0], ["@power.electron+0.8", 0.55, "inout"], ["@stream.token+1.0", 0.55], ["@stream:end", 0, "inout"]]
_fg['opacity_why'] = "round 16: the power station's sky glows as the current leaves it, on 'electron'"
# ---------------- round 17 (review B1): the two eras get their own picture ----------------
# 'If the industrial revolution multiplied humanity's physical power': the old district in the west (the past) lights window by window
# in the cold colour of electricity, outward from the power station's stacks, from 'industrial' to 'physical power'.
# 'this could be the start of an era that multiplies humanity's cognitive power': the east district (where the token streams went)
# lights window by window in amber, outward from the streams' centre, from 'era' to 'cognitive power'. Both are drawn as lit windows on
# the city's own buildings (the Blender city's boxes, the faces the wide camera sees, on the city's 3.0 x 3.4 m window grid), appearing in
# place in order of distance, so each era visibly spreads; the camera holds still.
BOXES = json.load(open('/home/claude/q4/r14/boxes.json'))
def era_windows(sel, origin, every, seed):
    pts = []
    for bx in BOXES:
        x, z, w, d, h = bx
        if not sel(x, z): continue
        if h >= 100 and w <= 14: continue   # round 19 second review B8 (the four stacks wore lit windows and read as tower blocks): a chimney has no windows
        floors = max(1, int(h/3.4 - 0.5))
        for face in ('x', 'z'):
            span = d if face == 'x' else w; cols = max(1, int(span/3.0))
            for fl in range(floors):
                for c in range(cols):
                    k = (int(x*7) * 73856093 ^ int(z*7) * 19349663 ^ (fl*31 + c) * 83492791 ^ seed) % 997
                    if k % every: continue
                    off = -span/2 + 3.0*(c + 0.5)
                    p = [x + w/2 + 0.3, fl*3.4 + 1.8, z + off] if face == 'x' else [x + off, fl*3.4 + 1.8, z + d/2 + 0.3]
                    pts.append([round(v, 1) for v in p])
    pts.sort(key=lambda q: math.hypot(q[0] - origin[0], q[2] - origin[1]))
    return pts
west_pts = era_windows(lambda x, z: -1250 < x < -450 and -750 < z < -150, (-720.0, -465.0), 3, 7)
east_pts = era_windows(lambda x, z: math.hypot(x - 1050, (z + 260)/0.8) < 650, (1050.0, -260.0), 9, 11)
def era_pop(id, pts, color, hot, t_on, t_full, why):
    return {"id": id, "count": len(pts), "color": color, "hot": hot, "size": 3.0, "minPx": 2.2, "maxPx": 6, "streak": 0, "maxStreak": 0,
            "gain": [[0, 0], [t_on, 0.9], ["@minds:end+0.85", 0.9], ["@begin", 0, "sine"]], "t0": round(_cs.resolve(t_on) - 0.5, 2),
            "start": {"kind": "points", "points": pts, "alpha": 0},
            "phases": [{"id": "light", "at": t_on, "mode": "form", "agents": [0, len(pts)], "order": {"by": "index"}, "match": "rank",
                        "stagger": round(_cs.resolve(t_full) - _cs.resolve(t_on), 2), "shape": {"kind": "points", "points": pts}, "arrive": 0.3, "alpha": 1, "fade": 0.35,
                        "why": "each window lights where it stands, nearest the origin first, so the era spreads across its district while the line is said"}],
            "flock": {"k": 7, "cell": 9, "speed": [10, 15], "turn": 2.2, "separate": 30, "align": 2.6, "cohere": 0.1, "centroid": -0.01, "flat": 1.0, "bound": 0.8, "sep": 11.0, "why": "unused (these lights never flock); speed 10-15 m/s; turn rate at most 2.2 rad/s"},
            "core": 0.5, "soft": 0.6, "why": why}
import camsim as _cs
west_pop = era_pop("era_old", west_pts, "#b9c9ea", "#e6eeff", "@minds.industrial", "@minds.physical:end",
  "beat 23: the industrial revolution, physical power: %d windows of the old district light in the cold colour of electricity, outward from the power station" % len(west_pts))
east_pop = era_pop("era_new", east_pts, "#f2a64a", "#ffcf7a", "@minds.era", "@minds.cognitive:end",
  "beat 24: an era that multiplies cognitive power: %d windows of the east district light in amber (the token colour), outward from where the token streams went" % len(east_pts))
west_pop.update({"size": 3.2, "minPx": 3.5, "maxPx": 9, "size_why": "round 18 (r17 review N2: the old district's windows read as outline dots): from 1 km each lit window is drawn at least 3.5 px, so the district reads as lit windows"})
east_pop.update({"minPx": 3.0, "maxPx": 9})
world['populations'] = [p for p in world['populations'] if p['id'] not in ('era_old', 'era_new')] + [west_pop, east_pop]
print('era windows: old', len(west_pts), 'new', len(east_pts))
# ---------------- camera ----------------
cam = world['camera']
pos, tgt = cam['pos'], cam['target']
WIDEp, WIDEt = [1300.0, 300.0, 400.0], [0.0, 0.0, -600.0]   # round 14 (r13 review B1: the crane reached 460 m/s, the second-fastest move in the film): the wide frame is now 300 m up and 520 m from the held avenue frame instead of 600 m and 1170 m, so the same bell-shaped move peaks near 120 m/s; in the soft city (Blender, round 14) both eras still read, the old town soft in the haze far up left. Earlier:    # round 11 (r10 review B2: the crane to [-50, 1050, 1850] was the fastest move in the film, 14.5 per frame at 65.5 s, mostly the 84-degree turn from the avenue to due north): the wide frame now looks north-west across the city from its south-east, so the turn is about 40 degrees and the climb 500 m instead of 950. The old district stands far and upper left (592, 427), the token district near and lower right (1727, 790): past in the distance, present close, still left and right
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
CUT = "@where.work"  # cut as "a small job" is said (the jobs are seen as they are named); measured on the real take (Dec 15): the first hero tokens cross the new frame's top edge (y 16 m at the facade) at 37.8 s (lower windows) and 38.0 s (upper), so at the cut they are falling into it; at "part" (37.38) the frame stayed empty for 0.4 s
key(pos, "@where.every", add(pos[-1][1], [-2, -4, 4]), "sine"); key(tgt, "@where.every", TA, "sine")
key(pos, CUT, B0, "hold"); key(tgt, CUT, add(GRID, [0, 6.0, 0]), "hold")   # round 7 (review B4: the falling streams, central in act 1's last frame, were missing from act 2's first; stills: the first hero tokens enter the frame's top only at 40.2 s): the first frame looks 6 m higher up the facade, so the streams are already falling through it at the cut, and the look comes down with them to the first shop
# round 7: one shop at a time. In to the first shop as 'a search comes back' is said, then a walk along the street to each next shop in the
# pause after its job (sine, 1.5-1.6 s for 6.2 m), once the job's last word has been written and read (0.35-0.6 s after the line ends),
# landing as the next job is named; between walks a slow 0.2-0.25 m push keeps it alive. Each shop's words fade as the walk leaves it
# (0.35 s into the walk, before they reach the frame edge), so no word is ever cut by the frame; the last shop's stay until 'Electricity'
P = lambda k: [WINS[k][0], WIN_Y + 0.35, GLASS_Z + CAM_D]
T = lambda k: [WINS[k][0], WIN_Y, GLASS_Z]
key(pos, "@search.back+0.1", P(0), "sine", "dolly", r1(T(0))); key(tgt, "@search.back+0.1", T(0), "sine")   # 2.3 s from the cut: arrives as the question finishes typing, under 0.8 of depth per second
key(pos, "@search.answer:end-0.25", add(P(0), [0.5, 0, -0.2]), "sine"); key(tgt, "@search.answer:end-0.25", add(T(0), [0.5, 0, 0]), "sine")   # round 19 (v7 has no paced gaps between the jobs): the walks start as each job's last word is said and take 1.3-1.4 s on a glide (even speed, eased ends)
# round 19 (no move-stop-move; tools/qa/stopstart_json.py): at the first two windows the camera keeps trucking 0.5 m right while the words are written, so the walk along the row slows at each window but never stops (the smoothing passes through these keys at speed)
key(pos, "@voice.becomes+0.2", P(1), "glide"); key(tgt, "@voice.becomes+0.2", T(1), "glide")
key(pos, "@voice.text:end-0.1", add(P(1), [0.5, 0, -0.15]), "sine"); key(tgt, "@voice.text:end-0.1", add(T(1), [0.5, 0, 0]), "sine")
key(pos, "@voice.summary", P(2), "glide"); key(tgt, "@voice.summary", T(2), "glide")
key(pos, "@hours:start-0.1", add(P(2), [0, 0, -0.2]), "sine"); key(tgt, "@hours:start-0.1", T(2), "sine")
# round 16 (Hadi, Dec 20: the motion graphics must play along with the words; script v6 adds 'Millions of hours of speech become text.
# Billions of searches are answered in written words.'): one job, multiplied. The camera steps back from shop 3 over the whole of
# 'Millions of hours of speech become text' (2.0 s, 8.3 to 30 m: 0.64 of depth per second, under the act's 0.8) until the shop's
# building fills the frame, 4 floors of windows over the four shops, and every window in it does the job the line names (FACADE_JOBS,
# below); it holds through 'Billions of searches are answered in written words' with a 0.6 m push, then goes in to shop 4 as
# 'Words written' is said (2.0 s, 0.62 of depth per second), where one of those jobs is shown up close again.
WIDE_F = [HERO_X, 14.0, GLASS_Z + 30.0]; WIDE_FT = [HERO_X, 14.0, GLASS_Z]   # 40 deg vertical: 21.8 x 38.8 m of facade, y 3.1-24.9 (shop sills to the top floor)
import camsim as _cs16
def geo_move(ra, rb, pA, gA, pB, gB):
    # distance to the glass changes geometrically (even depth rate, glide-eased ends); x, y and the look-at point follow the same fraction
    ta, tb = _cs16.resolve(ra), _cs16.resolve(rb); n = int(round((tb - ta)*15)); dA, dB = pA[2] - GLASS_Z, pB[2] - GLASS_Z
    for k in range(1, n + 1):
        e = _cs16.EASE['glide'](k/n); d = dA*(dB/dA)**e; f = (d - dA)/(dB - dA)
        pp = [pA[0] + (pB[0] - pA[0])*f, pA[1] + (pB[1] - pA[1])*f, GLASS_Z + d]; gg = [gA[i] + (gB[i] - gA[i])*f for i in range(3)]
        lbl = round(ta + (tb - ta)*k/n, 3)   # film time from the word refs (the authoring re-runs when the take changes)
        key(pos, lbl, pp if k < n else pB, "linear"); key(tgt, lbl, gg if k < n else gB, "linear")
geo_move("@hours:start-0.1", "@hours:end+0.4", add(P(2), [0, 0, -0.2]), T(2), WIDE_F, WIDE_FT)
key(pos, "@billions:end-1.5", add(WIDE_F, [0, 0, -0.6]), "sine"); key(tgt, "@billions:end-1.5", WIDE_FT, "sine")
geo_move("@billions:end-1.5", "@lang.written+0.6", add(WIDE_F, [0, 0, -0.6]), WIDE_FT, P(3), T(3))
# round 7 (review B3: the old pull-back ended looking east, so the factory that 'one current could run' was never in frame).
# Electricity is shown as the avenue: its street lights are the grid, and they run west, out of the lit street, to the old factory
# district on the horizon. The camera leaves the last shop by flying back along the avenue: it steps out to the avenue's middle
# (z +6; the avenue is 40 m wide, so the path never enters a block: at 80 m up a straight pull-back passed through one), and rises
# to 100 m (above the avenue's roofs, so the horizon shows over them) as it travels 236 m east, turning to look back west down the avenue. Distance from the shop grows geometrically (glide:
# even speed, eased ends, compiler.js), keyed every 0.25 s. It starts once the Spanish sentence is written (0.15 s after the line ends;
# the words fade on 'Electricity') and lands 1.0 s into 'Tokens' (most of the way there as 'factory' is said). At the end (project(), Dec 15) the street
# where the jobs were is right of centre (1298, 738), the avenue's lights lead from it west, and the factory district 1.7-2.4 km away
# lies over the roofs on the horizon (1270-1835, 259-292), where a cold sky glow (plate factory_glow) rises on 'run a factory'; on the way the rooms along the avenue light ('light a room').
# The view turns from the shop to the west evenly over the whole move.
sys.path.insert(0, ROOT + 'tools/author'); import camsim
CUp = [1020.0, 100.0, 6.0]
_az, _el = math.radians(-97.5), math.radians(-13.0)
CUt = r1([CUp[0] + 500*math.sin(_az)*math.cos(_el), CUp[1] + 500*math.sin(_el), CUp[2] - 500*math.cos(_az)*math.cos(_el)])
FLY0 = 0.45   # round 7: the fly-back starts 0.45 s after the last shop's line, so the Spanish line is read at full size (2 s) before the camera leaves (text check: it shrank under 63 px at 54.5 s)
_ts, _t1 = camsim.resolve("@lang:end+%.2f" % FLY0), camsim.resolve("@stream.general+0.3")   # round 9 (r8 review B2: the camera was still flying, and turning, while "electricity · one current / tokens · one stream" was read): it lands 0.3 s into "something", before both captions come up on "like that" (the comparison), and holds while they are read; an earlier landing would cross more than 0.8 of its depth per second. Round 7: lands 0.3 s later, so the later start keeps it under 0.8 of its depth per second
key(pos, "@lang:end+%.2f" % FLY0, add(P(3), [0, 0, -0.4]), "sine"); key(tgt, "@lang:end+%.2f" % FLY0, T(3), "sine")
_p0 = add(P(3), [0, 0, -0.4]); _D0 = dist(_p0, T(3)); _D1 = dist(CUp, T(3)); _m = int(round((_t1 - _ts)/(1/15)))   # round 10 (r9 review B2: keyed every 0.25 s, the eased landing showed as steps): keyed every other frame
for _k in range(1, _m + 1):
    _e = camsim.EASE['glide'](_k/_m); _D = _D0*(_D1/_D0)**_e
    _Z = CUp[2] - T(3)[2]; _z = T(3)[2] + _D0 + (_Z - _D0)*math.tanh((_D - _D0)/(_Z - _D0))   # out to the avenue's middle first (eased: tanh), then along it
    _y = _p0[1] + (CUp[1] - _p0[1])*((_D - _D0)/(_D1 - _D0))**1.15   # round 8 (r7 review B2: with the rise in the second half (power 1.5) the camera was still low, 33-71 m, when it flew fastest (70-97 m/s at 58.9-59.7 s), so the roofs under it raced through the frame, the fastest change in the film): the rise is now even with distance (power 1.15; 0.75 and 1.0 rose faster than 0.8 of the depth per second near the shop) and the landing is 0.2 s later, so by the fast part it is high over the roofs and they pass slowly
    _x = T(3)[0] + math.sqrt(max(0.0, _D*_D - (_z - T(3)[2])**2 - (_y - T(3)[1])**2))   # the rest of the distance along the avenue
    key(pos, "@lang:end+%.3f" % (FLY0 + (_t1 - _ts)*_k/_m), [_x, _y, _z] if _k < _m else CUp, "linear")
# the turn west: the view direction is turned evenly (slerp, glide-eased) from the shop to the final view over the same time; the target is keyed every
# 0.25 s on that direction, as far ahead as the shop is (the depth the viewer sees), so the turn rate stays even
_P, _T, _ = camsim.camera(world)
_t0 = _ts
_d0 = norm(sub(T(3), _P(_t0))); _d1 = norm(sub(CUt, CUp)); _w = math.acos(sum(_d0[i]*_d1[i] for i in range(3)))
_n = int(round((_t1 - _t0)/(1/15)))
for _k in range(1, _n + 1):
    _tt = _t0 + (_t1 - _t0)*_k/_n; _e = camsim.EASE['glide'](_k/_n)
    _dir = [(math.sin((1-_e)*_w)*_d0[i] + math.sin(_e*_w)*_d1[i])/math.sin(_w) for i in range(3)]
    _pp = _P(_tt); _dist = max(8.0, dist(_pp, T(3)))
    key(tgt, "@lang:end+%.3f" % (FLY0 + _tt - _t0), add(_pp, mul(_dir, _dist)) if _k < _n else CUt, "linear")
if __import__("os").environ.get("CR_A", "@stream.stream:end+0.3") == "@stream.intelligence:end+0.2": key(pos, "@stream.intelligence:end+0.2", CUp, "sine"); key(tgt, "@stream.intelligence:end+0.2", CUt, "sine")   # round 9 (r8 B2): held still while both S15 captions are read (they leave at If-0.3)
# round 12 (r11 review B1: the round 11 crane stayed near roof height while it travelled, so it passed 20 m from a 270 m tower at 67.5 s and a
# tower clipped into the frame on 'hands'; it also moved while both captions were read). Now one move that rises first and travels second:
# the height climbs (in its logarithm) mostly in the first half, above the tallest roofs (276 m) before most of the sideways travel, and the
# travel comes late, when the roofs are far below and pass slowly. Its speed follows one smooth bell (a beta curve, a 1.2 / b 2.5): a gentle
# start from the held frame, a peak early, then a long slow landing, so the camera is all but still when 'hands' is said and stops 1.55 s
# later; it holds still through 'the reach of our minds' until both captions leave. Keyed every other frame.
# round 13 (r12 review B1: the round 12 crane was still the fastest move in the film, 13.8 per frame at 65.4 s, because its 500 m climb and
# 40-degree turn were packed into 5.3 s with the speed peak early). It now starts 0.3 s after 'one stream' is said, inside the held caption frame
# (the captions sit at the frame's top left and the move starts from rest), so it has 6.4 s; its speed is one symmetric bell (beta 2 / 2) and
# the climb is less front-loaded (height exponent 2.4, travel 2.0). Measured on the ground-grid flow proxy: peak 9.9 per frame (was 13.9),
# nearest building 66 m (round 11: 20 m); stills every 0.4 s show no building near the lens and the stream in or at the edge of the frame
# throughout. The CR_* environment knobs exist only to measure variants; the defaults are the decision.
# round 15 (r14 review B1: peak image motion was still 10.8 per frame at 65.4 s and above 6 for 3.3 s; the hands caption drifted 206 px while
# read). The move now has the whole of 'one stream, many kinds of work' and 'If machines ... reach of our minds': it starts on 'language'
# (2 s after the fly-in lands, at walking pace) and lands on 'minds'; its speed is a plain parabola (beta 1 / 1) instead of the steeper
# bell, because most of the image motion is the 40-degree turn, which follows the same curve. Ground-grid flow proxy (/tmp/flow.py):
# peak 6.0 per frame (round 14: 10.3), one hump, nearest building 39 m. Holding the look-at point on the ground (CR_TY=1) and a nearer
# wide frame (CR_WK) measured worse or no better, so both stay off. Both S17 captions are now fixed to the screen (below), so nothing
# read moves while the city turns under it.
import os as _os
_A = _os.environ.get("CR_A", "@stream.general+0.3"); _B = _os.environ.get("CR_B", "@think")   # round 16 (beats 21-22): it starts where the fly-back lands, rises over 'So humanity ... at this scale' until the whole city is in frame, and stops as 'Think about it' is said: the held beat
_al, _be = float(_os.environ.get("CR_AL", "1")), float(_os.environ.get("CR_BE", "1"))
_eh, _ex = float(_os.environ.get("CR_QH", "2.4")), float(_os.environ.get("CR_QX", "2.0")); _TG = _os.environ.get("CR_TG", "old"); _TY = _os.environ.get("CR_TY", "0") == "1"
_WK = float(_os.environ.get("CR_WK", "1"))
if _WK != 1: WIDEp = [CUp[i] + (WIDEp[i] - CUp[i])*_WK for i in range(3)]
_ta, _tb = camsim.resolve(_A), camsim.resolve(_B); _m = int(round((_tb - _ta)*15))
if _A != "@stream.intelligence:end+0.2": key(pos, _A, CUp, "sine"); key(tgt, _A, CUt, "sine")
_N = 2000; _v = [((i + 0.5)/_N)**_al*(1 - (i + 0.5)/_N)**_be for i in range(_N)]; _cum = [0.0]
for _x in _v: _cum.append(_cum[-1] + _x)
_P = lambda s: _cum[int(round(s*_N))]/_cum[-1]
_d0 = norm(sub(CUt, CUp)); _d1 = norm(sub(WIDEt, WIDEp)); _w = math.acos(sum(_d0[i]*_d1[i] for i in range(3)))
for _k in range(1, _m + 1):
    _u = _P(_k/_m); _qh = 1 - (1 - _u)**_eh; _qx = _u**_ex
    _h = CUp[1]*(WIDEp[1]/CUp[1])**_qh
    _p = [CUp[0] + (WIDEp[0] - CUp[0])*_qx, _h, CUp[2] + (WIDEp[2] - CUp[2])*_qx]
    _lbl = "%s+%.3f" % (_A, (_tb - _ta)*_k/_m) if "+" not in _A else "%s+%.3f" % (_A.split("+")[0], float(_A.split("+")[1]) + (_tb - _ta)*_k/_m)
    if _TG == "ground":
        _g = [CUt[0] + (WIDEt[0] - CUt[0])*_u, CUt[1] + (WIDEt[1] - CUt[1])*_u, CUt[2] + (WIDEt[2] - CUt[2])*_u]
    else:
        _dir = [(math.sin((1-_u)*_w)*_d0[i] + math.sin(_u*_w)*_d1[i])/math.sin(_w) for i in range(3)]
        _g = add(_p, mul(_dir, 500 + (dist(WIDEp, WIDEt) - 500)*_qx))
        if _TY: _g[1] = CUt[1] + (WIDEt[1] - CUt[1])*_u   # round 15 (r14 review B1 fix 1): the look-at point stays on the ground while the camera climbs
    key(pos, _lbl, _p if _k < _m else WIDEp, "linear")
    key(tgt, _lbl, _g if _k < _m else WIDEt, "linear")
# round 18 (r17 review N2: "physical power" was a 480 x 110 px dotted silhouette on the horizon, 2.3 km away in haze, while "cognitive
# power" lit the near east district: a big warm present beside a ghost of a past): the camera now flies over the city from the past to
# the present with the sentence. As 'industrial' is said it travels west to 1 km from the old district, which fills about half the frame
# as its windows light in cold light ('physical power' lands as it arrives); after 'physical power' it flies east along the city to
# 0.9 km from the east district, arriving as 'cognitive power' is said while the amber spreads. Each district is seen as large as the
# other, one after the other, as the sentence compares them.
WESTt = [-800.0, 30.0, -430.0]; WESTp = add(WESTt, [650.0, 380.0, 700.0])
EASTt = [1050.0, 30.0, -260.0]; EASTp = add(EASTt, [350.0, 390.0, 780.0])
key(pos, "@minds.industrial-0.2", WIDEp, "sine"); key(tgt, "@minds.industrial-0.2", WIDEt, "sine")
key(pos, "@minds.physical", WESTp, "sine", "dolly"); key(tgt, "@minds.physical", WESTt, "sine")
key(pos, "@minds.physical:end+0.4", add(WESTp, [8.0, -3.0, -10.0]), "sine"); key(tgt, "@minds.physical:end+0.4", WESTt, "sine")
key(pos, "@minds.cognitive", EASTp, "sine", "dolly"); key(tgt, "@minds.cognitive", EASTt, "sine")
key(pos, "@minds.power#2:end+0.3", add(EASTp, [-6.0, -3.0, -8.0]), "sine"); key(tgt, "@minds.power#2:end+0.3", EASTt, "sine")
cam['why'] = cam['why'] + (" Act 2: it tilts down from the month as the streams fall, cuts late in the paragraph break to 22 m from the block of four windows as the streams fall into the frame beside them, and comes in to it, "
  "holds still while the four jobs are written one after another, pulls up and back while electricity lights the rooms around the street and the old factory district, "
  "drifts over the lit city while tokens are compared to that current, and rises slowly over the whole of 'Tokens are becoming...' to the widest frame, so both eras are in one frame for 'hands' and 'minds'. "
  "Soft: every move eases in and out (cubic, not quint), and the long moves take a whole sentence.")

json.dump(world, open(ROOT + 'units/world.json', 'w'), indent=1)

# ---------------- act 2 words ----------------
REF = CAM_D
OUT = "@power.electron-0.1"     # the last shop's words stay until "Electricity" is said (round 7: and leave quickly, before the fly-back has taken them under 63 px) (the earlier shops' words fade as the camera walks on); the camera pulls away only after they have gone
# round 19 text check: as the walk trucks on and the camera pulls back, each shop's words ride out with their window; the narration has
# left them by then (shop 1 at 'A voice', shop 4 at 'One stream'), so their read window ends there and they are checked only for overlap after it
READ_UNTIL = {0: "@search:end+0.2", 3: "@onestream+0.6"}
def glass(id, k, dy, tier, words, why, wrap=700, t_out=OUT):
    x, y = WINS[k]
    return {"type": "pin", "id": id, "at3d": [x, round(y + dy, 3), GLASS_Z + 0.1], "scaleWithDepth": REF, "out": {"at": t_out, "dur": "quick"},   # quick: a shop's words are gone before the walk takes them to the frame edge (text check)
     
      "pinned": [{"type": "text", "tier": tier, "at": [0, 0], "text": " ".join(w[0] for w in words), "words": [{"text": w[0], "t": w[1]} for w in words], "wrap": wrap, "readUntil": READ_UNTIL.get(k, t_out),
                  "backing": {"fill": "rgba(6,8,14,0.62)", "pad": [30, 16], "feather": 22}}],
      "why": why + " (written on the glass: it scales with the window as the camera moves)"}
def typed(text, t0, rate=0.11):
    return [(w, round(t0 + i*rate, 3)) for i, w in enumerate(text.split())]
def spoken(pairs): return [(w, round(t, 3)) for w, t in pairs]
# layout inside a 7 x 3.8 m window seen from 12.9 m (115 px per metre, window 805 x 437 px; text 70 px, wrap 700 px):
# the person's words on the upper half (two lines, baseline 1.25 m above centre), the answer on the lower half (baseline 0.53 m below),
# the stream lands on the sill under both, so nothing crosses a word
# round 7 layout inside a 5.4 x 3.8 m shop window seen from 8.5 m (174.5 px per metre, window 942 x 663 px; text 70 px, wrap 700 px,
# at least 120 px from the frame at the sides): the person's words on the upper half (first baseline 1.10 m above centre, its tops 79 px
# under the frame), the answer on the lower half (first baseline 0.25 m below centre); the stream lands on the sill under both
YI, YO = 1.10, -0.25
s = wt
kids = [
  glass("w1-in", 0, YI, "must", typed("how far away is the Moon?", s('search', 'search') + 0.35), "shop 1, a search: the question a person typed, in cream (people's text)", t_out="@search.answer:end+0.2"),
  glass("w1-out", 0, YO, "amber", spoken([("About", s('search', 'back')), ("384,400", s('search', 'as')), ("km", s('search', 'written')), ("on", s('search', 'answer')), ("average.", s('search', 'answer') + 0.2)]),
        "shop 1: the answer is written word by word in amber as the stream arrives (tokens out); Moon's mean distance 384,400 km (NASA)", t_out="@search.answer:end+0.2"),
]
# window 2: a voice, drawn as a cream waveform (what a person said), then the amber text
env = [0.30, 0.55, 0.85, 0.70, 0.40, 0.20, 0.60, 0.95, 0.80, 0.50, 0.25, 0.15, 0.45, 0.75, 1.00, 0.65, 0.35, 0.20, 0.55, 0.85, 0.60, 0.30, 0.15, 0.10]
t0, t1 = s('voice', 'voice'), s('voice', 'becomes')
bars = [{"type": "rect", "box": [-358 + 30*i, -int(52*e), 16, int(104*e)], "radius": 8, "fill": "#f3e7d3", "in": {"at": round(t0 + (t1 - t0)*i/len(env), 3), "dur": 0.15, "preset": "fade"}} for i, e in enumerate(env)]
kids.append({"type": "pin", "id": "w2-in", "at3d": [WINS[1][0], round(WINS[1][1] + 0.95, 3), GLASS_Z + 0.1], "scaleWithDepth": REF, "out": {"at": "@voice.text:end+0.45", "dur": "quick"}, "pinned": bars,
  "why": "shop 2, a voice: the spoken words as a cream waveform (24 bars, 720 px), drawn left to right while 'a voice' is said, on the line the person's words take in the other windows; its envelope follows the words below (one cluster per word), not noise"})
kids.append(glass("w2-out", 1, YO, "amber", spoken([("Running", s('voice', 'text')), ("ten", s('voice', 'text') + 0.18), ("minutes", s('voice', 'text') + 0.36), ("late.", s('voice', 'text') + 0.54)]),
  "shop 2: the same words as text, in amber", t_out="@voice.text:end+0.45"))
kids.append(glass("w3-in", 2, 1.15, "must", typed("Residential lease", s('voice', 'long') + 0.6, 0.2), "shop 3, a long document: names the lease on the desk behind the glass (round 17 text check: typed from 0.6 s after 'long', when the camera has brought the window wholly inside title-safe)", t_out="@hours:start+0.1"))
for j, (line, word, dt) in enumerate([("12-month lease", 'summary', 0.0), ("Rent due on the 1st", 'summary', 0.3), ("60 days' notice", 'summary', 0.6)]):
    kids.append(glass("w3-out%d" % j, 2, round(0.45 - 0.49*j, 2), "amber", typed(line, s('voice', word) + dt, 0.035),
      "shop 3: the summary, three one-line terms, written as 'a summary' is said; they are clauses 1, 2 and 5 printed on the lease asset (term, rent day, notice)", t_out="@hours:start+0.1"))
kids.append(glass("w4-in", 3, YI, "must", typed("Where is the train station?", s('lang', 'written'), 0.09), "shop 4: words written in one language (cream)"))
kids.append(glass("w4-out", 3, YO, "amber", spoken([(w, s('lang', 'read') + 0.12*i) for i, w in enumerate("¿Dónde está la estación de tren?".split())]),
  "shop 4: read in another, written in amber as 'are read in another' is spoken"))
# ---------------- round 16: beats 16-17, every window of the shop's building does the job the line names ----------------
# 'Millions of hours of speech become text': in each window a cream waveform (a person's voice, the same mark as shop 2) is drawn and
# turns into two amber lines of writing (machine output); the windows take it up one after another outward from the four shops, so the
# count grows while the camera steps back ('millions'). 'Billions of searches are answered in written words': each window clears and
# takes a short cream line ending in a question mark's dot (a person's search, as typed in shop 1) and then three amber lines under it
# (the written answer), again outward from the shops. The marks are texture (no words to read at 83 px a window); what is read is the
# narration. Order: by distance from the middle of the shop row, so it spreads from where the jobs were first shown.
FACADE_JOBS = []
_fx0 = HERO_X - HERO_W/2
for _fl in range(3, 7):
    for _cl in range(15):
        FACADE_JOBS.append(([round(_fx0 + (_cl + 0.5)*3.0, 2), round(_fl*3.4 + 0.53*3.4, 2)], 1.0, "u%d_%d" % (_fl, _cl)))
for _k in range(3):   # shops 1-3 (shop 4 is kept clear for the line written there next)
    FACADE_JOBS.append(([WINS[_k][0], WINS[_k][1] + 0.3], 2.3, "s%d" % _k))
FACADE_JOBS.sort(key=lambda j: math.hypot(j[0][0] - GRID[0], (j[0][1] - WIN_Y)*1.3))
_tH0, _tH1 = camsim.resolve("@hours:start+0.45"), camsim.resolve("@hours:end+0.1")
_tB0, _tB1 = camsim.resolve("@billions:start+0.25"), camsim.resolve("@billions:end-0.5")
_CR, _AM = "#f3e7d3", "#f7d29b"
_wenv = [0.35, 0.8, 0.55, 1.0, 0.45, 0.7, 0.3]
_N = len(FACADE_JOBS)
for _i, (_xy, _sc, _nm) in enumerate(FACADE_JOBS):
    _u = (_i/(_N - 1))**0.8
    th = round(_tH0 + (_tH1 - _tH0)*_u, 3); tb = round(_tB0 + (_tB1 - _tB0)*_u, 3)
    _q = lambda v: round(v*_sc, 1)
    els = []
    for _j, _e in enumerate(_wenv):   # the voice: 7 bars, drawn left to right in 0.28 s
        _h = 96*_e
        els.append({"type": "rect", "box": [_q(-104 + 32*_j), _q(-40 - _h/2), _q(16), _q(_h)], "radius": _q(8), "fill": _CR,
                    "in": {"at": round(th + 0.04*_j, 3), "dur": 0.12, "preset": "fade"}, "out": {"at": round(th + 0.55, 3), "dur": 0.2}})
    for _j, _w in enumerate([208, 150]):   # ... becomes two lines of text, where the voice was
        els.append({"type": "rect", "box": [_q(-104), _q(-62 + 44*_j), _q(_w), _q(16)], "radius": _q(8), "fill": _AM,
                    "in": {"at": round(th + 0.6 + 0.12*_j, 3), "dur": 0.2, "preset": "fade"}, "out": {"at": tb, "dur": 0.15}})
    els.append({"type": "rect", "box": [_q(-104), _q(-92), _q(120), _q(16)], "radius": _q(8), "fill": _CR,   # the search, typed
                "in": {"at": round(tb + 0.15, 3), "dur": 0.15, "preset": "fade"}, "out": {"at": "@lang.written+0.4", "dur": "quick"}})
    els.append({"type": "rect", "box": [_q(28), _q(-92), _q(16), _q(16)], "radius": _q(8), "fill": _CR,
                "in": {"at": round(tb + 0.3, 3), "dur": 0.12, "preset": "fade"}, "out": {"at": "@lang.written+0.4", "dur": "quick"}})
    for _j, _w in enumerate([208, 186, 120]):   # the written answer, line by line
        els.append({"type": "rect", "box": [_q(-104), _q(-40 + 38*_j), _q(_w), _q(16)], "radius": _q(8), "fill": _AM,
                    "in": {"at": round(tb + 0.5 + 0.12*_j, 3), "dur": 0.2, "preset": "fade"}, "out": {"at": "@lang.written+0.4", "dur": "quick"}})
    kids.append({"type": "pin", "id": "fj-" + _nm, "at3d": [_xy[0], _xy[1], GLASS_Z + 0.12], "scaleWithDepth": REF, "pinned": els,
                 "why": "beats 16-17 (window %d of %d to take up the job): a voice becomes text on 'Millions of hours of speech become text', "
                        "then a search is answered in writing on 'Billions of searches are answered in written words'" % (_i + 1, _N)})
def screen(id, tier, y, txt, t_in, t_out, why, x=960, wrap=None, align=None, backing=None):
    ex = {}
    if backing: ex["backing"] = backing
    if wrap: ex["wrap"] = wrap; ex["words"] = [{"text": w, "t": -1e9} for w in txt.split()]
    if align: ex["style"] = {"align": align}
    return {"type": "text", "id": id, "tier": tier, "at": [x, y], "text": txt, **ex, "in": {"at": t_in, "dur": "std", "preset": "rise"}, "out": {"at": t_out, "dur": "quick"}, "why": why}
_s15 = []
kids += _s15 + [
  screen("s15-e", "cold", 154, "the electron stream · energy", "@power.electron", "@stream.intelligence:end+0.15", "S15: names what the brightening street lights are, while the line about electricity is said; upper left, clear of the city's centre. Round 7: shortened to the comparison itself (the narration says the uses), so it ends at x 870, left of the streams that fall into the street (x 1300); it waits until the camera has pulled back far enough that those streams are right of it (while the camera is close they fill the frame). Round 11 (r10 review B5: 'current' measured 3.0-3.3:1 over the pink sky): a feathered dark backing, as on the glass, for at least 4.5:1", x=110, align="left", backing={"fill": "rgba(6,8,14,0.6)", "pad": [30, 14], "feather": 26}),
  screen("s15-t", "amber", 236, "the token stream · intelligence", "@stream.token", "@stream.intelligence:end+0.15", "S15: the other half of the comparison, under it, in the token colour, as 'Tokens are becoming something like that' is said; round 11: the same backing as the line above", x=110, align="left", backing={"fill": "rgba(6,8,14,0.6)", "pad": [30, 14], "feather": 26}),
  {"type": "pin", "id": "s17-phys", "at3d": [-291, 0, -232], "at3d_why": "round 11: the wide frame now looks north-west (B2) and the old district stands far up and left (592, 427), so the caption stands on the ground just under it in the frame, about (560, 520); earlier: round 10: the lower wide shot (r9 review B2) puts x -820 at 390 px, so the 848 px caption crossed title-safe (r10 text check); at -610, the street just east of the old district and 110 m from its stacks, it stands at about 530 px, wholly inside", "in": {"at": "@minds.physical", "dur": "std", "preset": "fade"}, "in_why": "round 11 (r10 review B2: it came 2.2 s after 'hands' was said): it now comes on 'hands', riding the district as the camera rises; earlier: round 9: the caption waits until the wide camera move has nearly landed (it ends at 'something' + 0.7), because the old district stands left of the frame until then (r9 text check: at 'start' it showed outside title-safe); the two captions then come as a pair, hands first, minds on 'reach'", "out": {"at": "@minds.power#2:end+0.3", "dur": "quick"},
   "pinned": [{"type": "text", "tier": "cold", "at": [0, 0], "text": "physical power", "style": {"align": "center"}, "backing": "rgba(6,8,14,0.62)"}], "why": "S17: a caption on the near edge of the old industrial district (where the current ran the factories), as 'the strength of our hands' is said. Round 7: both S17 captions follow one rule, ground level on the same street line (z 120) under their own district, so they read as a left/right pair (past/present) with 70 px between them instead of floating over the sky and nearly touching"},
  {"type": "pin", "id": "s17-cog", "at3d": [699, 0, -418], "at3d_why": "round 14: the wide frame is lower and nearer (crane re-blocked), and at [900, 0, -450] the caption centre fell at (1688, 785), so its right end left the frame (r14 stills, 70.5 s); [699, 0, -418] puts it at (1373, 715) again, inside the honey disc as it spreads; earlier: round 11: on the token district's near edge in the new wide frame, about (1373, 715), 260 px below the hands caption so the two read as two lines; earlier: round 8 (r7 review B2: the two captions sat on one line, 45 px apart, and read as one sentence): the minds caption stands 420 m further into the east district (round 10: 70 m west, at x 690, so its right edge stays inside title-safe in the lower wide shot), 116 px higher in the frame (605 against 721 at 69 s), so each caption is over its own district and the two read as two lines; the farther place suits 'reach'", "in": {"at": "@minds.cognitive", "dur": "std", "preset": "fade"}, "out": {"at": "@minds.power#2:end+0.3", "dur": "quick"},
   "pinned": [{"type": "text", "tier": "amber", "at": [0, 0], "text": "cognitive power", "style": {"align": "center"}, "backing": "rgba(6,8,14,0.62)"}], "why": "S17: the caption on the near edge of the east district the token streams went into, as 'the reach of our minds' is said; same street line as the hands caption (see s17-phys)"},
]
# round 19 second review B3 (1:04.55-1:05.35: the rain onto the shops' roof ran behind the last letters of "intelligence", x 1110-1160):
# both lines are set at 64 px (must-read minimum 63) from x 110 (title-safe 96), so the longer one ends at about 1035 px, 75 px left of the
# nearest rain (projected 1107-1137 px from 64.5 to 66.5 s; stills r19/w3/b3)
for _c in kids:
    if isinstance(_c, dict) and _c.get('id') in ('s15-e', 's15-t'):
        _c.setdefault('style', {})['size'] = 64; _c['size_why'] = "round 19 second review B3: 64 px from x 110 keeps the longer line 75 px clear of the rain onto the shops' roof"
a2 = {"type": "group", "id": "a2", "chapter": "Work", "time": ["@where.And", "@begin:start"], "children": kids,
  "why": "Act 2 words: on the glass, what a person gave (cream) and what the tokens gave back (amber), each written as it is spoken; then only the scales and names the narration says."}
# round 15 (r14 review B1 fix 3): the two S17 captions stand where their districts land in the wide frame, fixed to the screen, so they
# hold still while read during the last of the crane (the 3D pin drifted 206 px over 'the strength of our hands')
def _screenfix(n):
    if isinstance(n, dict):
        for k in ('children', 'entities'):
            for i, c in enumerate(n.get(k, [])):
                if isinstance(c, dict) and c.get('id') in ('s17-phys', 's17-cog') and c.get('type') == 'pin':
                    _fp, _ft = (WESTp, WESTt) if c['id'] == 's17-phys' else (EASTp, EASTt)   # round 18: each caption is placed in its own district's framing
                    x, y, _z = project(_fp, _ft, c['at3d']); t = c['pinned'][0]
                    n[k][i] = {"type": "text", "id": c['id'], "tier": t['tier'], "at": [round(x), round(y)], "text": t['text'], "style": t.get('style', {"align": "center"}),
                               "backing": ({"fill": t["backing"]} if isinstance(t.get("backing"), str) else t.get("backing")), "in": c["in"], "out": c['out'],
                               "at_why": "round 15: fixed to the screen at the point where %s stands in the landed wide frame (was a 3D pin that drifted while read, r14 review B1)" % (c['at3d'],),
                               "why": c['why']}
                else: _screenfix(c)
_screenfix(a2)
# round 18: in the new district framings each district fills the lower two thirds of the frame, so each caption stands above its district,
# in the haze over the far city (clear of the lit windows), the cold one left of centre, the amber one right of it, on the same line;
# 'physical power' leaves as the camera starts east, so each caption is read over its own district
for _c in a2['children']:
    if _c.get('id') == 's17-phys': _c['at'] = [360, 480]; _c['at_r19_why'] = "round 19 (the west view): just above the power station's four stacks (x 80-400 px, tops at about 560 px), the thing it names"; _c['out'] = {"at": "@minds.physical:end+0.45", "dur": "quick"}; _c['at_why'] = "round 18: above the old district in its framing (the district spans 280-1640 px across and 374-994 px down)"
    if _c.get('id') == 's17-cog': _c['at'] = [1060, 330]; _c['at_r19_why'] = "round 19 (the west view): left of and under the cloud (about 1420-1600 px across, its base at 210 px down) and 110 px left of its rain"; _c['at_why'] = "round 18: above the east district in its framing (the lit disc reaches up to 358 px)"
json.dump(a2, open(ROOT + 'units/a2.json', 'w'), indent=1, ensure_ascii=False)
print('speed', SPEED, 'L1', round(L1), 'start', T_START)
