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
LS = json.load(open('/home/claude/q4/scratch/linetimes.json'))   # line start/end as the compiler places them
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
# plate with four large windows; each window shows one job a token does, in the order the narration names them (L09, L10, L10, L13).
HERO_X, HERO_W, HERO_H = 775.0, 46.0, 26.0
GLASS_Z = -20.5
WIN = [763.75, 771.25, 778.75, 786.25]     # window centres, 7.5 m apart (texture holes at 11.75, 19.25, 26.75, 34.25 m from the left edge)
WIN_Y = 6.0                               # windows span y 4.2 to 7.8 (second floor of a shopfront street)
ROOM_Z = GLASS_Z - 1.6                     # rooms 1.6 m behind the glass: from the camera's 7.8 m the hole shows 7.3 m of room, inside one 7.5 m plate
CAM_D = 7.8                               # camera distance from the glass: the 6 m window is 59% of the frame width (subject >= 50%)
city = world['city']
city['hero'] = [
    {"x": HERO_X, "z": -41.0, "w": HERO_W, "d": 30.0, "h": HERO_H, "plain": True, "why": "the hero building; its street face is set back to z -26 so the rooms can stand between it and the window plate"},
    {"x": 725.5, "z": -35.5, "w": 53.0, "d": 30.0, "h": 18.0, "why": "street wall, west neighbour: lower (older), flush with the glass line"},
    {"x": 675.5, "z": -35.5, "w": 45.0, "d": 30.0, "h": 23.0, "why": "street wall continues west"},
    {"x": 824.5, "z": -35.5, "w": 51.0, "d": 30.0, "h": 34.0, "why": "street wall, east neighbour: taller (east is the present)"},
    {"x": 876.0, "z": -35.5, "w": 50.0, "d": 30.0, "h": 41.0, "why": "street wall continues east"},
]
city['hero_why'] = "the act 2 street: one building with four big windows, between neighbours that close the street so the windows read as part of a city, not a set"
city['lights']['inset'] = 10
city['lights']['inset_why'] = "the avenue's lamps stand 10 m in from each kerb, behind the camera while it faces the windows, so no lamp crosses the glass text"

plates = []
plates.append({"id": "facade", "asset": "hero_facade", "at": [HERO_X, HERO_H/2, GLASS_Z], "size": [HERO_W, HERO_H], "gain": 1.0, "alphaTest": 0.5,
  "why": "the hero facade: dark wall, upper windows on the city's own 3.0 x 3.4 m window grid (same as every building), four large shop windows cut out"})
rooms = ["room_search", "room_voice", "room_document", "room_language"]
for k, (x, a) in enumerate(zip(WIN, rooms)):
    plates.append({"id": "room%d" % (k+1), "asset": a, "at": [x, WIN_Y, ROOM_Z - 0.02*k], "size": [7.5, 4.5], "gain": 0.9,
      "why": "the room behind window %d, out of focus behind the glass (depth of field), lamp-lit: a person is at work there" % (k+1)})
    plates.append({"id": "frame%d" % (k+1), "asset": "window_frame", "at": [x, WIN_Y, GLASS_Z + 0.05], "size": [6.0, 3.6], "gain": 1.0, "alphaTest": 0.5,
      "why": "window frame and transom: the glass is a surface the words are written on"})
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
for k, x in enumerate(WIN):
    ends.append([x, WIN_Y - 0.55, GLASS_Z + 0.3]); why_end.append("hero window %d: the stream ends on the glass, on the line where its answer is written" % (k+1))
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
        near = [end[0], end[1] + 3.0, GLASS_Z + 3.5]
        pts = [src, [src[0] + (end[0]-src[0])*0.12, src[1]*0.62, src[2] + (end[2]-src[2])*0.12], [end[0] + 25, 60.0, end[2] + 25], near, end]
    else:
        pts = [src, [src[0] + (end[0]-src[0])*0.12, src[1]*0.62, src[2] + (end[2]-src[2])*0.12], [src[0] + (end[0]-src[0])*0.75, end[1] + 45, src[2] + (end[2]-src[2])*0.75], end]
    paths.append({"points": [r1(p) for p in pts], "share": 7 if k < 4 else 1, "why": why_end[k]})
L1 = plen(paths[0]['points'])
T_START = wt('L08', 'and')
T_ARRIVE = wt('L09', 'search') - 0.15
SLOW = {"last": 30.0, "speed": 8.0}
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
work = {"id": "work", "at": "@L08.and", "mode": "stream", "agents": [0, 6000], "order": {"by": "axis", "axis": [0, -1, 0]}, "paths": paths,
  "lanes": 19, "radius": 2.2, "widthAlong": [[0, 1], [0.85, 1], [1, 0.45]], "speed": SPEED, "transit": round(T_ARRIVE - T_START, 3), "transit_why": "every stream takes the same %.2f s from the month to its window, so the month drains evenly from its lowest layer up (a level floor rising), and the first tokens reach the first window as 'a search' is spoken" % (T_ARRIVE - T_START), "slow": SLOW, "slow_why": "work arriving: a stream runs fast through the sky and eases down to 8 m/s over its last 30 m, so at a window each token is seen going in (the motes close up as they slow, like traffic, so the ribbon thickens at the glass)", "loop": True, "edge": 0.005, "edge_why": "motes fade in and out over the first and last 2.5 m of a stream (0.5% of its length), so they are seen going in through the glass", "arrive": 0.12, "arrive_why": "a mote follows its lane closely (0.12 s spring), so a stream stays laminar through its bends", "alpha": 1,
  "tint": 0, "tintFade": 0.6,
  "share_why": "the four streams the camera follows into the windows carry 7 parts each and the twenty others 1 part, so a stream seen from 8 m is dense enough to read as a flow; seen from the sky all 24 read as threads", "speed_why": "one speed profile for every stream (%.0f m/s in the sky): the first tokens reach the first window as 'a search' is spoken (path 1 is %.0f m, from 'and' at %.2f s to %.2f s)" % (SPEED, L1, T_START, T_ARRIVE),
  "widthAlong_why": "each stream narrows to 45% as it enters a window: the same density through a smaller opening",
  "loop_why": "the month's tokens keep working: once through, a mote starts again at the sky end, so the city never runs dry",
  "tint_why": "at work they are tokens again: the cream count-colour of the comparison fades back to amber as they leave",
  "path_why": "every stream first falls straight down out of the month (the sky), then bends toward its window low over the roofs: tokens come down into the city, they do not burst outward", "why": "S10: 'every token of it goes to work': the month drains from its lowest layer first into 24 streams that come down into the city's windows; four of them go into the four windows of the street the camera visits. A stream is laminar: each mote keeps its lane."}
phases.append(work)
amber['phases'] = phases
cream = next(p for p in world['populations'] if p['id'] == 'cream')
cream['phases'] = [p for p in cream['phases'] if p['id'] != 'cback'] + [
  {"id": "cfade", "at": "@L08.and", "mode": "form", "keep": True, "agents": {"phase": "ccube"}, "shape": next(p for p in cream['phases'] if p['id'] == 'ccube')['shape'],
   "alpha": 0, "fade": 0.2, "arrive": 0.8, "sway": 0.15, "swayRate": 0.25,
   "why": "the comparison is over: people's text holds its cube and fades out (0.2 s time constant, gone in about 0.6 s, before the first drop reaches the street), so the only thing that moves is the month going to work"}]
amber['near'] = [[0, [6, 16]], ["@L09.a-0.4", [6, 16]], ["@L09.a", [2.0, 4.0], "sine"], ["@L11.millions", [2.0, 4.0]], ["@L11.millions+1.0", [6, 16], "sine"]]
amber['near_why'] = "motes closer than 6-16 m fade (inside a swarm they would be blurred blobs at the lens); at the windows the camera is 8 m from the glass, so the fade moves to 2-4 m there and the streams stay seen"
amber['gain'] = [[0, 0.65], ["@L14.token", 0.65], ["@L14.stream#2:end", 0.95, "quint"]]
amber['gain_why'] = "0.65 keeps the dense swarm from blooming white; the streams brighten on 'the token stream' (L14) because that line names them"

# ---------------- light: the grid, the windows, the two eras ----------------
city['lights']['gain'] = [[0, 0.5], ["@L14.electron", 0.5], ["@L14.stream", 1.5, "quint"], ["@L15.humanity", 1.5], ["@L15.scale:end", 0.8, "sine"]]
city['lights']['gain_why'] = "the street lights are the electric grid: they brighten on 'electron stream' (the line names them), then settle"
win = city['windows']
win['lit'] = 0.16
win['wave'] = {"center": [HERO_X, GLASS_Z], "radius": [[0, 0], ["@L11.millions", 0], ["@L12.words:end", 2600, "inout"]],
  "lit": [[0, 0.16], ["@L11.millions", 0.16], ["@L11.millions+0.5", 0.6, "quint"]],
  "why": "S14: 'millions of hours of speech... billions of searches': from the street the camera leaves, a wave of lit windows spreads across the whole city (2.6 km in 5 s): the four jobs are happening in every window"}
win['gain'] = [[0, 0.55], ["@L15.humanity", 0.55], ["@L15.machines:end", 0.8, "quint"], ["@L17.industrialization", 0.8], ["@L17.industrialization:end", 0.45, "inout"]]
win['gain_why'] = "brighter on 'humanity, with its machines': people and machines together; dimmed for L17 so the two eras can be lit in turn"
win['coldGain'] = [[0, 1], ["@L17.industrialization", 1], ["@L17.power:end", 4.0, "quint"], ["@L17.era", 4.0], ["@L17.cognitive", 1.4, "inout"]]
win['coldGain_why'] = "L17: the old industrial district (north-west, cold blue) lights up on 'industrialization... physical power'"
city['tint'] = {"color": "#ffb347", "zone": [[0, [1050, -260, 0, 450]], ["@L17.era", [1050, -260, 0, 450]], ["@L17.cognitive:end", [1050, -260, 1100, 450], "inout"]],
  "gain": [[0, 0], ["@L17.era", 0], ["@L17.era+0.2", 1, "quint"]],
  "why": "L17: amber windows spread outward from where the token streams went (the sunflower centre, 1050/-260) on 'an era that multiplies cognitive power'; a soft disc that grows, so it reads as spreading, not as a box switching on"}
win['coldLit'] = [[0, 0], ["@L17.industrialization", 0], ["@L17.power:end", 0.7, "quint"]]
win['coldLit_why'] = "L17: the old industrial district fills with cold electric light on 'physical power' (more windows, not only brighter ones), so it reads at 3.5 km"
world['fog']['density'] = [[0, 0.00062], ["@L16.think", 0.00062], ["@L17.industrialization", 0.00024, "inout"]]
world['fog']['density_why'] = "the haze thins for the widest shot of the film (both eras, 4 km apart, in one frame); elsewhere it keeps far blocks quiet"

# ---------------- camera ----------------
cam = world['camera']
pos, tgt = cam['pos'], cam['target']
WV = lambda k: ([WIN[k], WIN_Y + 0.4, GLASS_Z + CAM_D], [WIN[k], WIN_Y, GLASS_Z])
HWp, HWt = [520.0, 260.0, 520.0], [860.0, 150.0, -140.0]     # high wide: the draining month (top right) and the street (bottom left) in one frame
for nm, p in (("cube", cc), ("street", [HERO_X, 10, GLASS_Z])):
    print('HW sees', nm, [round(v) for v in project(HWp, HWt, p)])
CUp, CUt = [520.0, 190.0, 250.0], [760.0, 10.0, -420.0]     # S14: up and back over the east district; the street's ribbon falls on the right third, the left third stays clear for the words
WIDEp, WIDEt = [-50.0, 1500.0, 2400.0], [-50.0, 0.0, -600.0]  # S17: the whole city; the camera sits on the midline between the two districts so the old one lands on the left third (past = left) and the new one on the right third
for nm, p in (("west district", [-1150, 40, -520]), ("east", [1300, 60, -400]), ("street", [HERO_X, 10, GLASS_Z])):
    print('WIDE sees', nm, [round(v) for v in project(WIDEp, WIDEt, p)])
def key(lst, t, v, e=None): lst.append([t, r1(v)] + ([e] if e else []))
key(pos, "@L08.and", add(pos[-1][1], [2, 0, -2]), "sine"); key(tgt, "@L08.and", tgt[-1][1])
key(pos, "@L08.every", HWp, "inoutquint"); key(tgt, "@L08.every", HWt, "inoutquint")
key(pos, "@L08.work", add(HWp, [8, -4, -8]), "sine"); key(tgt, "@L08.work", HWt, "sine")
# crane down along the hero streams into window 1; arrives as 'a search' is spoken
w0p, w0t = WV(0)
key(pos, "@L09.a", w0p, "inoutquint"); key(tgt, "@L09.a", w0t, "inoutquint")
# each next window: the camera holds (a slow 0.4 m push) until 0.6 s before that job's first word, then trucks right 7.5 m (in-out quint)
holds = ["@L10.a", "@L10.a#2", "@L13.words"]
prev_p, prev_t = w0p, w0t
for k in range(1, 4):
    p, q = WV(k)
    key(pos, holds[k-1] + "-0.6", add(prev_p, [0, 0, -0.4]), "sine"); key(tgt, holds[k-1] + "-0.6", prev_t, "sine")
    key(pos, holds[k-1], p, "inoutquint"); key(tgt, holds[k-1], q, "inoutquint")
    prev_p, prev_t = p, q
key(pos, "@L11.millions-0.6", add(prev_p, [0, 0, -0.4]), "sine"); key(tgt, "@L11.millions-0.6", prev_t, "sine")
key(pos, "@L11.millions", CUp, "inoutquint"); key(tgt, "@L11.millions", CUt, "inoutquint")
key(pos, "@L12.words:end", add(CUp, [-30, 40, 60]), "sine"); key(tgt, "@L12.words:end", CUt, "sine")
key(pos, "@L14.if", add(CUp, [-30, 40, 60]), "sine"); key(tgt, "@L14.if", CUt, "sine")
key(pos, "@L15.scale:end", add(CUp, [-60, 70, 120]), "sine"); key(tgt, "@L15.scale:end", add(CUt, [0, 0, -40]), "sine")
key(pos, "@L16.it:end+0.2", add(CUp, [-60, 70, 120]), "sine"); key(tgt, "@L16.it:end+0.2", add(CUt, [0, 0, -40]), "sine")
key(pos, "@L17.industrialization", WIDEp, "inoutquint"); key(tgt, "@L17.industrialization", WIDEt, "inoutquint")
key(pos, "@L17.power#2:end+0.6", add(WIDEp, [0, -20, -60]), "sine"); key(tgt, "@L17.power#2:end+0.6", WIDEt, "sine")
cam['why'] = cam['why'] + (" Act 2: it rises to see the month drain into the city (L08), comes down along the streams into the first window as a search is spoken (L09), "
  "trucks right one window per job, each move in the 0.5 s before that job is named (L10, L13), cranes up and back as the work spreads to every window (L11-L12), "
  "drifts over the lit city while electricity and tokens are compared (L14-L16), and pulls out to the whole city so both eras are in one frame (L17).")

json.dump(world, open(ROOT + 'units/world.json', 'w'), indent=1)

# ---------------- act 2 words ----------------
REF = CAM_D
def glass(id, x, y, tier, words, t_out, why, wrap=1060):
    return {"type": "pin", "id": id, "at3d": [x, y, GLASS_Z + 0.1], "scaleWithDepth": REF, "out": {"at": t_out, "dur": "quick"},
      "pinned": [{"type": "text", "tier": tier, "at": [0, 0], "text": " ".join(w[0] for w in words), "words": [{"text": w[0], "t": w[1]} for w in words], "wrap": wrap,
                  "backing": {"fill": "rgba(6,8,14,0.62)", "pad": [30, 16], "feather": 22}}],
      "why": why + " (written on the glass: it scales with the window as the camera moves)"}
def typed(text, t0, rate=0.11):
    return [(w, round(t0 + i*rate, 3)) for i, w in enumerate(text.split())]
def spoken(pairs): return [(w, round(t, 3)) for w, t in pairs]
YI, YO = WIN_Y + 0.75, WIN_Y - 0.55
s = wt
kids = [
  glass("w1-in", WIN[0], YI, "must", typed("how far away is the moon?", s('L09', 'search')), "@L10.a-0.6", "window 1, a search: the question a person typed, in cream (people's text)"),
  glass("w1-out", WIN[0], YO, "amber", spoken([("About", s('L09', 'back')), ("384,400", s('L09', 'as')), ("km", s('L09', 'written')), ("on", s('L09', 'answer')), ("average.", s('L09', 'answer') + 0.2)]), "@L10.a-0.6",
        "window 1: the answer is written word by word in amber as the stream arrives (tokens out); Moon's mean distance 384,400 km (NASA)"),
]
# window 2: a voice, drawn as a cream waveform (what a person said), then the amber text
env = [0.30, 0.55, 0.85, 0.70, 0.40, 0.20, 0.60, 0.95, 0.80, 0.50, 0.25, 0.15, 0.45, 0.75, 1.00, 0.65, 0.35, 0.20, 0.55, 0.85, 0.60, 0.30, 0.15, 0.10]
t0, t1 = s('L10', 'voice'), s('L10', 'becomes')
bars = [{"type": "rect", "box": [-552 + 48*i, -int(70*e), 26, int(140*e)], "radius": 13, "fill": "#f3e7d3", "in": {"at": round(t0 + (t1 - t0)*i/len(env), 3), "dur": 0.15, "preset": "fade"}} for i, e in enumerate(env)]
kids.append({"type": "pin", "id": "w2-in", "at3d": [WIN[1], YI, GLASS_Z + 0.1], "scaleWithDepth": REF, "out": {"at": "@L10.a#2-0.6", "dur": "quick"}, "pinned": bars,
  "why": "window 2, a voice: the spoken words as a cream waveform, drawn left to right while 'a voice' is said; its envelope follows the five words below (one cluster per word), not noise"})
kids.append(glass("w2-out", WIN[1], YO, "amber", spoken([("Running", s('L10', 'text')), ("ten", s('L10', 'text') + 0.18), ("minutes", s('L10', 'text') + 0.36), ("late.", s('L10', 'text') + 0.54)]), "@L10.a#2-0.6",
  "window 2: the same words as text, in amber"))
kids.append(glass("w3-in", WIN[2], YI, "must", typed("Residential lease", s('L10', 'long'), 0.2), "@L13.words-0.6", "window 3, a long document: names the lease on the desk behind the glass"))
for j, (line, word, dt) in enumerate([("12-month lease", 'summary', 0.0), ("Rent due on the 1st", 'summary', 0.3), ("60 days' notice to leave", 'summary', 0.6)]):
    kids.append(glass("w3-out%d" % j, WIN[2], YO - 0.0 - 0.42*j + 0.25, "amber", typed(line, s('L10', word) + dt, 0.07), "@L13.words-0.6",
      "window 3: the summary, three lines, written as 'a summary' is said; the three terms are the ones printed on the lease asset"))
kids.append(glass("w4-in", WIN[3], YI, "must", typed("Where is the train station?", s('L13', 'written'), 0.09), "@L11.millions+0.3", "window 4: words written in one language (cream)"))
kids.append(glass("w4-out", WIN[3], YO, "amber", spoken([(w, s('L13', 'read') + 0.12*i) for i, w in enumerate("¿Dónde está la estación de tren?".split())]), "@L11.millions+0.3",
  "window 4: read in another, written in amber as 'are read in another' is spoken"))
def screen(id, tier, y, txt, t_in, t_out, why, x=960, wrap=None, align=None):
    ex = {}
    if wrap: ex["wrap"] = wrap; ex["words"] = [{"text": w, "t": -1e9} for w in txt.split()]
    if align: ex["style"] = {"align": align}
    return {"type": "text", "id": id, "tier": tier, "at": [x, y], "text": txt, **ex, "in": {"at": t_in, "dur": "std", "preset": "rise"}, "out": {"at": t_out, "dur": "quick"}, "why": why}
kids += [
  screen("s14-a", "mustL", 170, "millions of hours of speech → text", "@L11.millions", "@L12.billions-0.3", "S14: the narration's first scale, while it is said, upper left (the streams fall on the right)", x=150, wrap=900),
  screen("s14-b", "mustL", 170, "billions of searches → written answers", "@L12.billions", "@L12.words:end+1.0", "S14: the second scale, in the same place", x=150, wrap=900),
  screen("s15-e", "cold", 150, "electricity · a general form of energy", "@L14.electron", "@L15.so", "S15: names what the brightening street lights are; upper left, clear of the streams on the right", x=150, align="left"),
  screen("s15-t", "amber", 240, "tokens · a general form of intelligence", "@L14.token", "@L15.so", "S15: the other half of the comparison, under it, in the token colour", x=150, align="left"),
  {"type": "pin", "id": "s17-phys", "at3d": [-1150, 300, -520], "in": {"at": "@L17.physical", "dur": "std", "preset": "fade"}, "out": {"at": "@L18:start-0.2", "dur": "quick"},
   "pinned": [{"type": "text", "tier": "cold", "at": [0, 0], "text": "physical power", "backing": "rgba(6,8,14,0.62)"}], "why": "S17: over the old industrial district as 'physical power' is said"},
  {"type": "pin", "id": "s17-cog", "at3d": [1050, 300, -260], "in": {"at": "@L17.cognitive", "dur": "std", "preset": "fade"}, "out": {"at": "@L18:start-0.2", "dur": "quick"},
   "pinned": [{"type": "text", "tier": "amber", "at": [0, 0], "text": "cognitive power", "backing": "rgba(6,8,14,0.62)"}], "why": "S17: over the east district the token streams went into, as 'cognitive power' is said"},
]
a2 = {"type": "group", "id": "a2", "chapter": "Work", "time": ["@L08.and", "@L18:start"], "children": kids,
  "why": "Act 2 words: on the glass, what a person gave (cream) and what the tokens gave back (amber), each written as it is spoken; then only the scales and names the narration says."}
json.dump(a2, open(ROOT + 'units/a2.json', 'w'), indent=1, ensure_ascii=False)
print('speed', SPEED, 'L1', round(L1), 'start', T_START)
