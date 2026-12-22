# Authoring aid (not part of the film): act 4 (S26-S29), "In this series..." to the question the next film answers.
# Adds the camera, the series pins and the last token to units/world.json and writes units/a4.json. Run after round3_act3.py,
# before round3_soft.py. The JSON is the decision layer; this script does the arithmetic and writes each choice with its reason.
import json, math, re
ROOT = '/home/claude/q4/wt/'
world = json.load(open(ROOT + 'units/world.json'))
cues = json.load(open(ROOT + 'cues.json'))
def nrm(w): return re.sub(r'[^a-z0-9]', '', str(w).lower())
LT = {L['id']: {'at': L['place']['at'], 's0': L['words'][0]['s'], 'words': L['words']} for L in cues['lines']}
def s(line, word, n=1, end=False):
    L = LT[line]; k = 0
    for w in L['words']:
        if nrm(w['w']) == nrm(word):
            k += 1
            if k == n: return round(L['at'] - L['s0'] + (w['e'] if end else w['s']), 3)
    raise KeyError(line + '.' + word)
def add(a, b): return [a[i] + b[i] for i in range(3)]
def mul(a, k): return [x*k for x in a]
def sub(a, b): return [a[i] - b[i] for i in range(3)]
def r2(v): return [round(x, 2) for x in v]
W, H = 1920, 1080; Fpx = H/2/math.tan(math.radians(20))   # the film's 40-degree vertical field of view
def cross(a, b): return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]
def norm(a): l = math.sqrt(sum(x*x for x in a)); return [x/l for x in a]
def basis(cam, tgt):
    f = norm(sub(tgt, cam)); r = norm(cross(f, [0, 1, 0])); u = cross(r, f); return f, r, u
def project(cam, tgt, p):
    f, r, u = basis(cam, tgt); d = sub(p, cam); z = sum(d[i]*f[i] for i in range(3))
    return [W/2 + sum(d[i]*r[i] for i in range(3))*Fpx/z, H/2 - sum(d[i]*u[i] for i in range(3))*Fpx/z, z]
X17, X26 = -300.0, 700.0
def XY(year): return X17 + (year - 2017)*(X26 - X17)/9.0
RIVER_Y = 9.0
R = [880, 330, -90]                      # round 19: the token cloud (round3_act1.py), where the film's first token came from
CBASE = [R[0] - 20.0, round(R[1] + (0.2 - 2.75)*21.0, 1), R[2] + 40.0]   # a point of its flat base, toward the camera
OPEN = add(R, [-40.0, -150.0, 380.0])    # round 19 second preview (r19/prev2 125-133 s: from 230 m the cloud filled the frame as a blurred band behind the question): 410 m out, so the whole cloud stands in the frame's upper half, the token under it at the centre and the question below it over the dark city
LTOK = add(OPEN, mul(sub(CBASE, OPEN), 130.0/math.dist(CBASE, OPEN)))   # the last token comes to rest 130 m in front of the lens, on the line to the cloud's base (drawn 3 times larger than the swarm's motes, so it reads at that distance)

# ---------------- camera ----------------
cam = world['camera']; pos, tgt = cam['pos'], cam['target']
def key(lst, t, v, e=None, *extra): lst.append([t, r2(v)] + ([e] if e else []) + list(extra))
# S26: the series is a line through time. Acts are joined by a cut on the paragraph break (round 4, soft): after 'stands for
# Transformer' the film cuts to over the river just east of 2017, seen from the south side of the avenue 55 degrees above, so the river
# runs across the frame from 2017 (left, west, the past) toward today (right, east): the film's one rule of direction. Matched on the river:
# the last frame of act 3 has the stream leaving the 2017 window, the first of act 4 has that stream running east.
# Then one orbit-dolly out (260 m to 1200 m, the look sliding east along the river to its middle) so the whole line is in frame by
# 'from predicting a word', with room right of today for the last stage's words.
EL, DIST = math.radians(55), 1200.0
SIDEt = [276.0, RIVER_Y, -90.0]   # 1.2 km and 24 m west of the river's middle: at 1.1 km, centred on it, '2017' and 'predicting a word' sat 37 to 51 px from the left edge (text check; title-safe starts at 96)
SIDEp = [SIDEt[0], RIVER_Y + DIST*math.sin(EL), -90.0 + DIST*math.cos(EL)]
# round 6 (review note 10: the cut fell from a lit facade, mean brightness 73, to a dark street seen almost straight down, 44): the
# first frame of act 4 now looks down 28 degrees instead of 55, so its upper third is the hazy far city toward the east (where the
# river goes) and the frame keeps the act's brightness; the orbit-dolly then rises to the 55-degree view as it pulls out.
EL4 = math.radians(28)
A4t = [-200.0, RIVER_Y, -40.0]
A4p = [A4t[0], RIVER_Y + 260*math.sin(EL4), A4t[2] + 260*math.cos(EL4)]
# round 7: act 3 now ends backed out over the avenue with the river across the frame at y 664 px. Act 4 opens on the same river line
# from 1.27 times farther (330 m): the frame is scaled about the river under the 2017 window, so the river stays on its row and the
# window keeps its column, and the pull-out to 1.2 km that follows is a smaller step (ratio 3.9, not 4.6)
Q4 = [X17, RIVER_Y, 0.0]; K4 = 330.0/260.0
A4p = [Q4[i] + K4*(A4p[i] - Q4[i]) for i in range(3)]; A4t = [Q4[i] + K4*(A4t[i] - Q4[i]) for i in range(3)]
def dist(a, b): return math.sqrt(sum((a[i]-b[i])**2 for i in range(3)))
CUT4 = "@named:end+4.3"   # round 7: the cut comes after act 3 has backed out to the river (see round3_act3.py, PB_T)
key(pos, CUT4, A4p, "hold"); key(tgt, CUT4, A4t, "hold")
# round 10 (r9 review B4: the stages and the three lines sat on a frozen aerial for 9 s, a list on a still time line): the camera now
# travels the time line. It pulls out to 800 m (two thirds of the old height) centred just after
# 2018, then trucks east along the river as the stages are named, so each stage's stretch of the river comes into frame as it is
# said, and the older ones pass out of the frame to the left (time moves on). On 'Along the way' it rises to the whole line (1.2 km)
# for the three lines, and keeps drifting east, slowly, while they are read.
DTR = 800.0
def VIEW(xc, D=DTR, el=EL): t = [xc, RIVER_Y, -90.0]; return [xc, RIVER_Y + D*math.sin(el), -90.0 + D*math.cos(el)], t
TR0p, TR0t = VIEW(XY(2018.9)); TR1p, TR1t = VIEW(XY(2023.2))   # round 17: centred nearer 2018 so 'predicting the next word' has its time in frame before the truck carries it out (r16 text check: cut at the left edge at 134 s)
key(pos, "@series.became-0.3", TR0p, "sine", "dolly"); key(tgt, "@series.became-0.3", TR0t, "sine")   # pull-out from 330 m to 800 m over 2 s
# round 17: the TR1 truck key is gone; the camera goes from TR0 straight to the jobs framing below (one move, 2.95 s)     # 430 m east in 3.5 s (about 0.15 of its depth per second): the slowest truck that still holds 'predicting a word' for 2.5 s and brings 'agents doing whole jobs' wholly into the frame as it is said
# 800 m: about seven and a half years of river across the frame, so the truck is short and the labels pass at about 250 px a second
SIDE2p, SIDE2t = VIEW(470.0, 960.0)   # round 18: the slow descent toward today and the lit north bank over the last two lines, from the whole line (1.24 km) to 0.96 km centred on 2024
# round 17 (r16 review B7: from 800 m the job streams read as a sparkler on an empty grid; a first try came in to 300 m in 1.2 s, too
# fast, and then had to rise back out for 'from twenty seventeen to today'): one move instead. As 'became agentic systems' is said the
# camera rises and trucks from the 2018 framing to the whole line (1.22 km, centred 300 m east of 2017's mark... the middle of the line
# and the jobs), arriving 0.5 s after 'agentic' (about 0.55 of its depth a second); from there the line's two ends, the river's head
# splitting into the jobs and the windows lighting are all in the frame, and it stays the one picture for the rest of the act, drifting
# slowly east and in (SIDE2) until the cut, so the jobs, 'from twenty seventeen to today' and the two lines after it are seen on one line.
WHOLEp, WHOLEt = VIEW(260.0, 1240.0)
# round 18 (r17 review N4: from 1.24 km the frame was 70% empty grid and the lit windows a small tangle in a corner): the camera goes from
# the 2018 framing straight to the river's head and the north bank (600 m, centred 100 m east of the head), arriving 0.3 s after 'jobs',
# so the windows lighting outward from today fill most of the frame while 'agentic systems doing jobs' is said; then it rises to the
# whole line, arriving as 'twenty seventeen' is said, for the light that traces the line; then, for 'build an intuitive understanding
# of it: how to use it, and how to live through it', it comes slowly back down toward today and the lit city (the people the series
# is for), until the cut.
JOBSp, JOBSt = VIEW(X26 + 100.0, 600.0)
key(pos, "@series:end+0.3", JOBSp, "sine", "dolly"); key(tgt, "@series:end+0.3", JOBSt, "sine")
key(pos, "@along.twenty+0.1", WHOLEp, "sine", "dolly"); key(tgt, "@along.twenty+0.1", WHOLEt, "sine")
key(pos, "@along:end+0.7", SIDE2p, "sine"); key(tgt, "@along:end+0.7", SIDE2t, "sine")         # the drift runs until the cut (round 15: the cut moved 0.45 s later, r14 review B5)
# S28-S29: the bookend. A cut in the pause after 'alongside it' back to the sky over the east district where the film began, 130 m from
# the one token left there, on the same line of sight as the opening frame; the camera comes in to the opening's 42 m framing over
# 'And we'll begin with a question that sounds simple', so the film ends where it began, as the next film's question is asked.
CUT5 = "@simple.And"   # round 19 (no cuts): not a cut any more; the moment the last token leaves the cloud (the camera's rise into it is in round19_layer.py)
END = round(s('question', 'meaning', end=True) + 4.0, 1)   # round 19 preview (r19/prev: the question faded 0.4 s before a still end, and 'Next' showed for under a second): 4.0 s after the last word, the question, the word and the next film's title stay to the last frame while the camera keeps pushing in; round 19 (Hadi, Dec 21: no still stretch over about 3 s): the end card holds 2.5 s, with a slow push

cam['why'] += (" Act 4: a cut to over the river just east of 2017, seen from the south side of the avenue; it pulls out until the river runs across the frame from 2017 (left) to today (right) while the series' "
  "stages are named along it; then a cut back to the sky where the film began, 130 m from one token, and it comes in to the opening's 42 m framing as the next film's question is asked.")

# ---------------- light ----------------
win = world['city']['windows']
win['gain'] = win['gain'] + [["@along.live", 0.45], ["@along:end", 0.8, "inout"]]   # round 11: the rooms are fully lit by the cut, so the river shot ends as bright as the sky shot opens (r10 review B4)
win['gain_why'] += "; act 4: the city's rooms brighten on 'how to live alongside it': the people the film is for"

amb = next(p for p in world['populations'] if p['id'] == 'amber')
amb['gain'] = amb['gain'] + [["@series.In", 0.95], ["@series.predicting", 0.0, "inout"]]
amb['gain_why'] += "; act 4: the month's streams fade out while the river stands for the time line, so the line ends at 'today' (round 5 review and round 6 stills: seen from 1.2 km, the streams falling into the act 2 street start where the river ends and read as a steep rise, even at a third of their brightness)"
riv = next(p for p in world['populations'] if p['id'] == 'river')
riv['gain'] = riv['gain'] + [["@series.In", 0.4], ["@series.predicting", 0.8, "inout"], ["@along:end", 0.8], ["@question.how", 0.4, "inout"]]
riv['gain_why'] += "; act 4: seen from 1.2 km it is drawn twice as bright while it stands for the series' time line, then quietens for the last question"

# ---------------- the last token ----------------
last = {"id": "last", "count": 1, "color": "#f2a64a", "hot": "#ffcf7a", "size": 2.4, "streak": 0.12, "maxStreak": 5, "gain": 0.65,
  "why": "the film's first token again: one amber mote, alone, where the film began",
  "start": {"kind": "ball", "center": CBASE, "radius": 0.1, "alpha": 0}, "t0": round(s('simple', 'And') - 1.0, 2),
  "flock": next(p for p in world['populations'] if p['id'] == 'amber')['flock'],
  "phases": [{"id": "park", "at": round(s('simple', 'And') - 1.0, 2), "mode": "form", "agents": [0, 1], "shape": {"kind": "points", "points": [CBASE]}, "alpha": 0, "fade": 0.1, "arrive": 1.0, "sway": 0.25,
              "why": "the token waits, unseen, exactly where it will appear: it is never carried off by the start swirl, so it fades in still instead of flying back as a streak"},
             {"id": "p", "at": CUT5, "mode": "form", "agents": [0, 1], "shape": {"kind": "points", "points": [r2(LTOK)]}, "alpha": 1, "fade": 0.12, "arrive": 1.2, "arrive_why": "round 19: it glides down out of the cloud's base to 42 m in front of the lens (one damped move, about 3 s), as the first one did", "fade_why": "round 11: full brightness within about 0.3 s of the cut, where the river's bright head was (r11 stills: with 0.8 it was faint at the cut and the match was lost)", "arrive": 1.0, "sway": 0.25, "size": 6,
              "why": "S28: from the cut itself (round 6: fading in on 'begin' left the sky empty for the first 0.8 s after the cut; the river shot ends on the stream's bright head, so the cut lands on one bright token, alone) one token is there again, drawn as large as in the opening frame (6 times a mote), so the film ends where it began"}]}
world['populations'] = [p for p in world['populations'] if p['id'] != 'last'] + [last]
# ---------------- round 16, beat 35: 'how predicting the next word became agentic systems doing jobs' ----------------
# At today the river (one ability, widened year by year) splits into streams that go into the city's windows, the same act-2 picture of
# tokens going to work in windows: the jobs. Four go into the hero shop windows of act 2 (the jobs the film showed), twelve into windows
# of the east district (a sunflower spread, even, not random). They start on 'agentic' and keep flowing to the end of the river shot.
_HEAD = [X26, RIVER_Y, 0.0]
# round 17 (r16 review B7: sixteen streams from the river's head read as a sparkler; a second try with streams turning into window
# blocks still read as short sparks from 1.2 km): the jobs are drawn the way act 2 drew the cognitive era, as the city's own windows
# lighting in amber, here outward from the river's head (today) across the north bank, from 'agentic' to the end of 'jobs'. The film's
# grammar for work is a lit window (act 2: tokens going to work in windows); the river is the series' time line; so the line's end lighting
# the city around it says that one ability, today, has become work done all over the city.
_BOXES = json.load(open('/home/claude/q4/r14/boxes.json'))
def _windows(sel, origin, every, seed):
    pts = []
    for bx in _BOXES:
        x, z, w, d, h = bx
        if not sel(x, z): continue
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
_jobwin = _windows(lambda x, z: math.hypot(x - X26, z) < 320 and z < -60 and x > 360, (X26, 0.0), 3, 23)   # z < -60: the first row by the river, east of the head, read as the line running on past today
jobs = {"id": "jobs", "count": len(_jobwin), "color": "#f2a64a", "hot": "#ffcf7a", "size": 3.4, "minPx": 4.5, "maxPx": 12, "size_why": "round 18 (r17 review N4: read as glitter): each window drawn at least 4.5 px, a lit window, not a point", "streak": 0, "maxStreak": 0,
  "gain": [[0, 0], ["@series.agentic", 0.95], ["@along:end+0.74", 0.95], ["@along:end+0.76", 0]], "gain_why": "round 18 (r18 review note 3: they blinked out over the last 4 frames before the cut): lit to the cut, gone with the river shot", "t0": round(s('series', 'agentic') - 0.5, 2),
  "start": {"kind": "points", "points": _jobwin, "alpha": 0},
  "phases": [{"id": "light", "at": "@series.agentic", "mode": "form", "agents": [0, len(_jobwin)], "order": {"by": "index"}, "match": "rank",
              "stagger": round(s('series', 'jobs', end=True) - s('series', 'agentic'), 2), "shape": {"kind": "points", "points": _jobwin}, "arrive": 0.3, "alpha": 1, "fade": 0.35,
              "why": "each window lights where it stands, nearest the river's head first, from 'agentic' to the end of 'jobs', so the work spreads out from today while the line is said"}],
  "flock": {"k": 7, "cell": 9, "speed": [10, 15], "turn": 2.2, "separate": 30, "align": 2.6, "cohere": 0.1, "centroid": -0.01, "flat": 1.0, "bound": 0.8, "sep": 11.0, "why": "unused (these lights never flock); speed 10-15 m/s; turn rate at most 2.2 rad/s"},
  "core": 0.5, "soft": 0.6,
  "why": "beat 35: 'agentic systems doing jobs': %d windows on the north bank within 320 m of the river's head light in amber, outward from today" % len(_jobwin)}
world['populations'] = [p for p in world['populations'] if p['id'] not in ('jobs', 'joblit')] + [jobs]
print('job windows', len(_jobwin))
# round 17, beat 36: 'We will trace how it matured from twenty seventeen to today': a comet of light runs the river once, from 2017's mark
# to its head, starting on 'trace' and arriving on 'today', so the line is traced as it is said (one pass, then gone; the river keeps flowing)
_t_tr0, _t_tr1 = s('along', 'trace'), s('along', 'today')
tracer = {"id": "tracer", "count": 160, "color": "#f2a64a", "hot": "#ffe2a8", "size": 2.4, "streak": 0.5, "maxStreak": 6, "gain": 1.0,
  "t0": round(_t_tr0 - 0.5, 2), "start": {"kind": "ball", "center": [XY(2017), RIVER_Y, 0.0], "radius": 0.5, "alpha": 0},
  "flock": next(p for p in world['populations'] if p['id'] == 'amber')['flock'],
  "phases": [{"id": "trace", "at": round(_t_tr0, 2), "mode": "stream", "agents": [0, 160], "paths": [{"points": [[XY(2017), RIVER_Y + 0.5, 0.0], [XY(2021.5), RIVER_Y + 0.5, 0.0], [X26, RIVER_Y + 0.5, 0.0]]}],
              "lanes": 3, "radius": 0.6, "speed": 500.0, "transit": round(_t_tr1 - _t_tr0, 2), "fill": 0.25, "loop": False, "edge": 0.04, "alpha": 1,
              "why": "one pass from 2017 to today, timed from 'trace' to 'today'; the agents enter over 0.25 s, so it is one short comet, not a stream"}],
  "why": "beat 36: 'trace how it matured from twenty seventeen to today' (his words): a light traces the time line once, west to east"}
world['populations'] = [p for p in world['populations'] if p['id'] != 'tracer'] + [tracer]
json.dump(world, open(ROOT + 'units/world.json', 'w'), indent=1)

# ---------------- act 4 words ----------------
def pin(id, p3, tier, txt, t_in, t_out, why):
    return {"type": "pin", "id": id, "at3d": r2(p3), "in": {"at": t_in, "dur": "std", "preset": "rise"}, "out": {"at": t_out, "dur": "std"},
            "pinned": [{"type": "text", "tier": tier, "at": [0, 0], "text": txt, "style": {"align": "center"}, "backing": "rgba(6,8,14,0.6)"}], "why": why}
# the five stages, each over the river near the year it became common, said in order; alternate heights so neighbours never overlap
STAGES = [("st1", "predicting the next word", "predicting", 2018.4, "his words; the first GPT (June 2018) was trained only to predict the next word"),
          ("st5", "agentic systems doing jobs", "agentic", 2026.0, "his words; agents that carry out whole tasks became common in 2025 and are at work today: placed at the river's head, under the windows that light as jobs")]
# round 16 (Hadi, Dec 20: the transcript degraded, and the motion graphics must follow the words): script v6 names two stages, in his
# words, "predicting the next word" and "agentic systems doing jobs"; the three stages between them (writing, conversation, using tools)
# were v4's words, not his, and leave with them (plan/BEATS-r16.md beat 35)
# the stages and the river's two ends leave as the narration turns from the series' history to what the viewer will learn ("Along the
# way"), so each idea has the frame to itself: held to the end of that sentence, six labels stood beside the three new lines
# (round 5 review, 133-137 s). 'agents doing whole jobs' is still on screen 2.3 s.
STAGES_OUT = "@along.We+0.3"
# round 10: the camera travels east along the line while the stages are named, so each label leaves the frame by itself when the
# camera has carried it toward the left edge: its out time is the moment its left edge would cross title-safe (96 px), less the
# fade, found by sampling the camera exactly as the engine does (camsim). A label still in the frame at 'Along' leaves then.
import sys as _sys; _sys.path.insert(0, ROOT + 'tools/author'); import camsim as _cs
_W, _H = 1920, 1080; _F = (_H/2)/math.tan(math.radians(20.0))
def _proj(c, t, q):
    f = [t[i]-c[i] for i in range(3)]; L = math.sqrt(sum(x*x for x in f)); f = [x/L for x in f]
    r = [-f[2], 0.0, f[0]]; Lr = math.sqrt(r[0]**2 + r[2]**2); r = [x/Lr for x in r]
    u = [r[1]*f[2]-r[2]*f[1], r[2]*f[0]-r[0]*f[2], r[0]*f[1]-r[1]*f[0]]
    d = [q[i]-c[i] for i in range(3)]; z = sum(d[i]*f[i] for i in range(3))
    return _W/2 + sum(d[i]*r[i] for i in range(3))*_F/z, _H/2 - sum(d[i]*u[i] for i in range(3))*_F/z
_P, _T, _ = _cs.camera(world)
def label_out(q, half_w, t_in, t_end, fade=0.95):   # 0.95: the std exit (0.9 s) plus a frame, so a label has wholly gone before its edge reaches title-safe (r10 text check)
    t = t_in
    while t < t_end:
        x, _y = _proj(_P(t), _T(t), q)
        if x - half_w < 96 + 4: return round(max(t_in + 1.2, t - fade), 3)
        t += 1/30
    return t_end
def label_in(q, x0, x1, t_from, t_end):
    # the first moment a label spanning x0..x1 px from its anchor is wholly inside title-safe (96 to 1824 px)
    t = t_from
    while t < t_end:
        x, _y = _proj(_P(t), _T(t), q)
        if x + x0 > 100 and x + x1 < 1820: return round(t, 3)
        t += 1/30
    return None
_T_OUT = _cs.resolve(STAGES_OUT)
def _hw(txt): return 0.5*len(txt)*34.0 + 10   # half the label's width: about 34 px a character at the 70 px tiers
kids = []
# round 6 (review: the five labels stood in a staircase, one row higher each, so the later words were 250-350 px above their own
# dots and read as a rising chart): each label now stands one row from the line, above or below, alternating, so every word sits
# next to its own year and the line itself stays the only thing that runs left to right. A short honey stem joins word and dot.
# 'agents doing whole jobs' (2025) is the one label that cannot alternate: its dot is 170 px from 'using tools' and 300 px from
# 'conversation', so it takes the second row above (170 px: a 45 px gap over 'conversation'), the film's present stage, set in amber.
ROWS = {"st1": ("up", 62), "st5": ("down", 88)}   # round 16: two stages, one above, one below
for i, (id, txt, word, yr, why) in enumerate(STAGES):
    side, d = ROWS[id]
    # round 17 (r17 stills: as the camera moves east, 'predicting the next word', centred on its dot, crossed the left edge while still
    # fading, and 'agentic systems doing jobs' came in clipped at the right edge): the first label starts 30 px left of its dot and runs
    # right, so it stays in the frame twice as long; the second comes in when it is wholly inside title-safe
    _q = [XY(yr), RIVER_Y, 0.0]
    if id == "st1":
        _out = label_out(_q, 30, _cs.resolve("@series.%s" % word), _T_OUT)   # its left edge is 30 px left of the dot
        _tin = "@series.%s" % word
    else:   # round 18: 'agentic systems doing jobs' stands centred under the river's head (today), right under the windows it names
        _out = label_out(_q, _hw(txt), _cs.resolve("@series.%s" % word), _T_OUT)
        _tin = label_in(_q, -_hw(txt), _hw(txt), _cs.resolve("@series.%s" % word), _T_OUT) or "@series.%s" % word
    p = pin(id, [XY(yr), RIVER_Y, 0.0], "amber" if id == "st5" else "must", txt, _tin, _out if _out < _T_OUT else STAGES_OUT,
            "S26: '%s', anchored on the river at its place on the time line (%s). The river is the film's time line, 111 m per year; "
            "the words stand one row %s the line, next to their own dot" % (txt, why, "above" if side == "up" else "below"))
    p['pinned'][0]['at'] = [0, -d if side == "up" else d]
    if id == "st1": p['pinned'][0]['at'] = [-30, -d]; p['pinned'][0]['style'] = {"align": "left"}
    if id == "st5": p['out'] = {"at": p['out']['at'], "dur": "quick", "why": "round 18: the camera rises to the whole line from 'We will trace', carrying the label right; it fades quickly so it has gone before its right edge reaches title-safe"}
    if id == "st1": p['out'] = {"at": p['out']['at'], "dur": "quick", "why": "round 18: the camera leaves 2018 for the river's head, so the label fades quickly once read, before its left edge reaches title-safe"}
    stem = [-2, -(d - 18), 4, d - 26] if side == "up" else [-2, 8, 4, d - 54]
    p['pinned'].insert(0, {"type": "rect", "box": stem, "radius": 2, "fill": "rgba(233,187,127,0.55)",
                            "why": "a 4 px honey stem from the dot to the word (secondary-stroke minimum), at half strength so it joins without competing with the words"})
    _ts = "@series.%s" % word
    p['pinned'].insert(0, {"type": "rect", "box": [-24, -24, 48, 48], "radius": 24, "fill": "rgba(255,207,122,0.40)", "shadow": ["rgba(255,190,100,0.55)", 26, 0],
                            "tracks": {"opacity": [[0, 0], [_ts, 0], [_ts + "+0.25", 1, "out"], [_ts + "+1.6", 0.2, "inout"]]},
                            "why": "round 10 (r9 review B4): the river lights at the stage's year as it is named, a soft honey glow that swells and settles, so each stage is an event on the line, not text fading onto a still one"})
    p['pinned'].insert(1, {"type": "rect", "box": [-8, -8, 16, 16], "radius": 8, "fill": "#e9bb7f",
                            "why": "a small honey dot on the river marks the stage's year"})
    kids.append(p)
def screen(id, tier, x, y, txt, t_in, t_out, why, align="left"):
    return {"type": "text", "id": id, "tier": tier, "at": [x, y], "text": txt, "style": {"align": align}, "in": {"at": t_in, "dur": "std", "preset": "rise"}, "out": {"at": t_out, "dur": "std"}, "why": why}
# round 10: with the camera travelling toward today, the motion itself says which way time runs, and the line's east end comes into
# the frame only as the camera rises for the three lines, so 'today' is no longer written (it would stand for 0.3 s); '2017' stays
# under the line's start until the camera carries it out of the frame
for id, yr, txt in [("y17", 2017, "2017")]:
    _q = [XY(yr), RIVER_Y, 0.0]
    # round 10 (text check: '2017' was still fading at the frame edge at 132.5 s): it comes with the first stage, on 'predicting', so it has its full time before the camera carries it out
    if yr == 2017: _tin, _tout = "@series.predicting", label_out(_q, 60, _cs.resolve("@series.predicting"), _cs.resolve("@along:end+0.2"))   # round 17: it stays through 'from twenty seventeen to today' (the camera now holds the whole line) until the drift carries it out
    else: _tin, _tout = label_in(_q, 20, 200, _cs.resolve("@series.became"), _T_OUT), STAGES_OUT   # round 10: 'today' comes in as the travelling camera brings the line's end into the frame
    if isinstance(_tout, float) and _tout >= _cs.resolve("@along:end+0.2"): _tout = "@along:end+0.2"
    if _tin is None: continue
    kids.append({"type": "pin", "id": id, "at3d": _q, "in": {"at": _tin, "dur": "std", "preset": "fade"}, "out": {"at": _tout, "dur": "quick"},
                 "pinned": [{"type": "text", "tier": "source", "at": [0, 70] if yr == 2017 else [20, 70], "text": txt, "style": {"align": "center" if yr == 2017 else "left"}, "backing": "rgba(6,8,14,0.6)"}],
                 "why": "the two ends of the river, under it: where the stages are placed means a year, so the line says which way time runs ('today' starts just right of its point, so it stays clear of 'using tools', the label below the line beside it). Round 7: they fade in as the pull-out comes to rest, since while it moves the river's two ends are still outside the title-safe area"})
_y17b_out = label_out([XY(2017), RIVER_Y, 0.0], 60, _cs.resolve("@along.twenty"), _cs.resolve("@along:end+0.2"))
kids.append({"type": "pin", "id": "y17b", "at3d": [XY(2017), RIVER_Y, 0.0], "in": {"at": "@along.twenty", "dur": "std", "preset": "fade"}, "out": {"at": _y17b_out if isinstance(_y17b_out, float) and _y17b_out < _cs.resolve("@along:end+0.2") else "@along:end+0.2", "dur": "std"},
             "pinned": [{"type": "text", "tier": "source", "at": [0, 70], "text": "2017", "style": {"align": "center"}, "backing": "rgba(6,8,14,0.6)"}],
             "why": "round 18: the camera was at the river's head for the jobs, so 2017 had left the frame; it is dated again as 'twenty seventeen' is said and the whole line is back in the frame"})
def _out_bottom(q, t_in, t_end, fade=0.95):   # round 19 third review (2:12.3: "today" left through the bottom edge at full opacity): gone before its lower edge reaches title-safe
    t = t_in
    while t < t_end:
        _x, y = _proj(_P(t), _T(t), q)
        if y + 70 + 30 > 1080 - 54 - 4: return round(max(t_in + 1.2, t - fade), 3)
        t += 1/30
    return t_end
_y26_out = "@along:end-1.62"   # measured on the final camera (round19_layer rises to the cloud from here; tools-scratch/proj.py): its lower edge reaches title-safe at 132.13 s, so it starts a 0.5 s exit at 131.6 s
_y26_in = "@along:end-3.55"   # round 19 fourth review (2:09.0-2:09.6: "today" slid in through the right edge, clipped): the river's head is right of the frame when "today" is said (127.5 s) and comes in with the rise; measured on the final camera, the label is wholly inside title-safe from 129.66 s, so it fades in then, holds while the head crosses the frame, and leaves before the bottom edge
kids.append({"type": "pin", "id": "y26", "at3d": [X26, RIVER_Y, 0.0], "in": {"at": _y26_in, "dur": "quick", "preset": "fade"}, "out": {"at": _y26_out, "dur": "quick"},
             "pinned": [{"type": "text", "tier": "source", "at": [0, 70], "text": "today", "style": {"align": "center"}, "backing": "rgba(6,8,14,0.6)"}],
             "why": "beat 36 (round 16): 'from twenty seventeen to today': the river's east end is dated as 'today' is said, under the river's head where it splits into the jobs"})
kids += [
  # round 9 (r8 review note 5: the three lines sat as a bullet list in the upper left over a frozen aerial for 9 s): 'Along the way'
  # puts them along the river itself, each over the stretch of time it belongs to: how it works by 2017, where the design began; how to
  # use it well in the years of writing and tools; how to live alongside it by today, as the city's rooms brighten. Above, below, above,
  # so neighbours never overlap (measured widths at 70 px: 420, 610, 800 px). Pinned to the river, they ride the camera's slow breath outward.
  # They leave just before the cut to the sky.
  dict(pin("al2", [XY(2023.0), RIVER_Y, 0.0], "must", "how to use it", "@along.how#2", "@along:end+0.2", "S27 (round 16, his words in v6): the first thing the series gives the viewer, under the river, as it is said"), **{"out": {"at": "@along:end+0.35", "dur": 0.4, "ease": "sine"}, "out_why": "round 15 (r14 review B5): the phrases hold 0.35 s past the last word and fade over 0.4 s into the cut"}),
  dict(pin("al3", [XY(2023.0), RIVER_Y, 0.0], "must", "how to live through it", "@along.how#3", "@along:end+0.2", "S27 (round 16, his words in v6): the second, over the river near today, as the city's rooms brighten"), **{"out": {"at": "@along:end+0.35", "dur": 0.4, "ease": "sine"}, "out_why": "round 15 (r14 review B5): the phrases hold 0.35 s past the last word and fade over 0.4 s into the cut"}),
]
# round 19 preview (r19/prev 121-123 s: with the camera now rising over the avenue, the river and the wires ran through both phrases):
# the two phrases are fixed to the screen at the top centre, over the sky and the far city, where no stream runs at that time
for _i, _k in enumerate(kids):
    if _k.get("id") in ("al2", "al3"):
        _t = dict(_k["pinned"][0]); _t["at"] = [960, 150 if _k["id"] == "al2" else 235]; _t["id"] = _k["id"]
        _t["in"] = _k["in"]; _t["out"] = _k["out"]; _t["why"] = _k["why"] + "; round 19: on the screen's top centre, clear of every stream"
        _t["backing"] = {"fill": "rgba(6,8,14,0.62)", "pad": [30, 16], "feather": 22}
        kids[_i] = _t

Q = "How could a computer turn a word into numbers, and still keep its meaning?"
qw = Q.split(); spoken = [w['w'] for w in LT['question']['words']]
assert [nrm(w) for w in qw] == [nrm(w) for w in spoken], (qw, spoken)
qt = [round(LT['question']['at'] - LT['question']['s0'] + w['s'], 3) for w in LT['question']['words']]
kids.append({"type": "text", "id": "q", "tier": "must", "at": [960, 725],   # round 19 third preview (r19/prev3 134-143 s: at 104 px it ran to three lines, touching the word tile above and the next film's title below): the must-read size, two lines under the tile
             "text": Q, "words": [{"text": w, "t": t} for w, t in zip(qw, qt)], "wrap": 1720, "style": {"align": "center"},
             "in": {"at": "@question.how", "dur": "std", "preset": "rise"}, "out": {"at": END - 0.5, "dur": 0.5},
             "why": "S29: the next film's question, each word as it is spoken, top centre above the token: it is the one thing left in the frame"})
kids.append({"type": "pin", "id": "lastword", "at3d": {"pop": "last", "phase": "p", "k": 0}, "in": {"at": "@question.word", "dur": "std", "preset": "fade"}, "out": {"at": END - 0.5, "dur": 0.5},
  "pinned": [{"type": "rect", "box": [-105, -46, 210, 92], "radius": 14, "fill": "#f2a64a"}, {"type": "text", "tier": "tile", "at": [0, 23], "text": "word"}],
  "why": "S29: the token becomes a word on 'a word' and stays a word: the question is asked, not answered. Round 15 (Hadi, Dec 19: 'don't reveal the answer by showing multiple numbers'): the row of numbers that appeared under it on 'into numbers' is gone, so the next film keeps its answer"})
kids.append({"type": "text", "id": "next", "tier": "must", "at": [960, 975], "text": "Next: How would you turn a word into numbers?", "backing": {"fill": "rgba(6,8,14,0.62)", "pad": [30, 16], "feather": 22},
             "in": {"at": "@question.meaning:end+0.6", "dur": "slow", "preset": "rise"}, "out": {"at": END - 0.5, "dur": 0.5},
             "why": "the invitation: the title of the series' next film, which starts from this question. Round 18 (r18 review N6): no chapter number, because the series repo calls that film Chapter 0 while Hadi calls this film Chapter 0 (Dec 14); the title alone is right either way"})
a4 = {"type": "group", "id": "a4", "chapter": "The series", "time": ["@series:start", END], "children": kids,
      "why": "Act 4 words: the series' stages along the river as they are named, what the viewer will get, and the next film's question."}
json.dump(a4, open(ROOT + 'units/a4.json', 'w'), indent=1, ensure_ascii=False)
for vf in ['scratch.video.json', 'video.json']:
    v = json.load(open(ROOT + vf))
    if not any(u['id'] == 'a4' for u in v['units']): v['units'].append({"id": "a4", "src": "units/a4.json"})
    v['duration'] = END
    v['duration_why'] = "the film ends 6 s after the last word: the question and the next film's title stay on screen long enough to read twice (Hadi allowed up to 3 minutes)"
    json.dump(v, open(ROOT + vf, 'w'), indent=1, ensure_ascii=False)
print('END', END, 'series', s('series', 'In'), 'question', s('question', 'how'))
