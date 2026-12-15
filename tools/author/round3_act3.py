# Authoring aid (not part of the film): adds act 3 (S18-S25, "what set this in motion" to "the T in ChatGPT stands for Transformer")
# to units/world.json and writes units/a3.json. Run after round3_act1.py and round3_act2.py. The JSON is the decision layer; this
# script only does the arithmetic (positions, path lengths, word times, text widths) and writes each choice with its reason.
import json, math, sys, re
from PIL import ImageFont
sys.path.insert(0, '/home/claude/q4/wt/tools/author')
ROOT = '/home/claude/q4/wt/'
W, H, FOV = 1920, 1080, 40.0
Fpx = (H/2)/math.tan(math.radians(FOV/2))
def add(a, b): return [a[i]+b[i] for i in range(3)]
def sub(a, b): return [a[i]-b[i] for i in range(3)]
def lerp(a, b, k): return [a[i] + (b[i]-a[i])*k for i in range(3)]
def r1(v): return [round(x, 2) for x in v]
def r3(v): return [round(x, 3) for x in v]
def dist(a, b): return math.sqrt(sum((a[i]-b[i])**2 for i in range(3)))
def plen(pts): return sum(dist(pts[i], pts[i+1]) for i in range(len(pts)-1))

world = json.load(open(ROOT + 'units/world.json'))
cues = json.load(open(ROOT + 'cues.json'))
LS = {L['id']: [L['place']['at'], L['place']['at'] + L['words'][-1]['e'] - L['words'][0]['s']] for L in cues['lines']}   # line start/end as the compiler places them (v4: every line has place.at)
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

# ---------------- geography of act 3: the avenue is a time line ----------------
# The river of years runs along the avenue (z = 0) from 2017 in the west to today in the east (right = later, the film's rule).
X17, X26 = -300.0, 700.0
def XY(year): return X17 + (year - 2017)*(X26 - X17)/9.0
XEND = 760.0                       # the river ends at today's street (act 2's four windows stand at x 752-798)
RIVER_Y = 9.0                      # above the street lamps (y 6), below the second-floor windows' tops
GLASS_Z = -20.5; WIN_Y = 6.0; ROOM_Z = GLASS_Z - 1.6; CAM_D = 7.8
city = world['city']
city['hero'] += [
  {"x": X17, "z": -41.0, "w": 30.0, "d": 30.0, "h": 18.0, "plain": True, "why": "the 2017 building: one window on the avenue, set back so its room stands between it and the window plate"},
  {"x": X17 - 35.0, "z": -35.5, "w": 40.0, "d": 30.0, "h": 12.0, "why": "street wall, west neighbour: low (the west is the past)"},
  {"x": X17 + 35.0, "z": -35.5, "w": 40.0, "d": 30.0, "h": 15.0, "why": "street wall, east neighbour"},
]
STACK_C = [X17 + 6.5, 6.0, GLASS_Z + 2.5]
plates = world['plates']
plates += [
  {"id": "facade17", "asset": "facade_2017", "at": [X17, 9.0, GLASS_Z], "size": [30.0, 18.0], "gain": 1.0, "alphaTest": 0.5,
   "why": "the 2017 building's street face: the same stone and window grid as act 2's building (one city), its upper windows dark, one large window lit"},
  {"id": "room17", "asset": "room_2017", "at": [X17 + 0.0, WIN_Y, ROOM_Z], "size": [7.5, 4.5], "gain": 0.9,
   "why": "the room behind the 2017 window: a desk under a lamp with a paper on it (the Blender render), out of focus while the camera reads the glass"},
  {"id": "room17s", "asset": "room_2017_sharp", "at": [X17 + 0.0, WIN_Y, ROOM_Z + 0.01], "size": [7.5, 4.5], "gain": 0.9,
   "opacity": [[0, 0], ["@begin.Attention", 0], ["@begin.Is", 1, "inout"], ["@hope.People", 1], ["@hope.understand-0.4", 0, "inout"],
               ["@team.team", 0], ["@team.design", 1, "inout"], ["@lookback.Before-0.2", 1], ["@lookback.guessing", 0, "inout"]],
   "why": "rack focus: the paper on the desk comes into focus when it is named (L18, the camera pushes in to read its title) and again when the team that wrote it is named (L21); it goes soft whenever words are written on the glass, so the glass and the room are never both sharp"},
  {"id": "frame17", "asset": "window_frame_shop", "at": [X17, WIN_Y, GLASS_Z + 0.05], "size": [6.0, 3.6], "gain": 1.0, "alphaTest": 0.5,
   "why": "the same one-pane frame as act 2 (round 6: the transom bar crossed the paper's title, 'Attention Is', as the camera pushed in): the glass is a surface the words are written on"},
]
PAPER = [X17 + 0.19, WIN_Y + 0.76, ROOM_Z]    # the paper's title on the room plate (paper2017.py prints it at plate px 840, 318)

# ---------------- the river of years ----------------
# Tributaries: every year more sources feed the river (windows along the avenue near that year's place). Each tributary keeps its own
# place in the river's cross-section, the oldest at the centre and each year's new ones outside them (like rings in a tree), so the
# river widens year by year from one thread. The count per year is an illustration of growth, not a measurement; no number is shown.
PER_YEAR = [1, 1, 2, 2, 3, 4, 6, 8, 10, 12]
GOLD = 2.399963
def ring(i):
    if i == 0: return 0.0, 0.0
    r = 0.95*math.sqrt(i + 0.5); th = i*GOLD
    return r*math.cos(th), 0.55*r*math.sin(th)   # (z, y) offset: the river is wider than it is deep
def river_paths(born):
    paths, i = [], 0
    for yk, n in enumerate(PER_YEAR):
        year = 2017 + yk
        for j in range(n):
            oz, oy = ring(i)
            if year == 2017:
                if born:
                    pts = [[STACK_C[0] + 2.0, STACK_C[1], STACK_C[2]], [X17 + 16, 7.5, -10.0], [X17 + 45, RIVER_Y + oy, oz]]
                    why = "the first thread: born at the Transformer in front of the 2017 window, it turns east into the avenue"
                else:
                    pts = [[X17 + 2.6, WIN_Y - 1.2, GLASS_Z + 0.3], [STACK_C[0] + 2.0, STACK_C[1], STACK_C[2]], [X17 + 16, 7.5, -10.0], [X17 + 45, RIVER_Y + oy, oz]]
                    why = "the first thread: out of the 2017 window, east along the avenue"
            else:
                side = -1 if (i % 2) else 1                    # alternate north and south faces of the avenue
                sx = XY(year) + (-30 + 60*(j + 0.5)/n)          # spread evenly across the year's 111 m
                sy = 8.0 + 10.0*((j*0.618) % 1.0)               # window heights by the golden ratio: even, not random
                src = [sx, sy, side*20.5]
                pts = [src, [sx + 12, (sy + RIVER_Y + oy)/2, side*12.0 + oz*0.3], [sx + 40, RIVER_Y + oy, oz]]
                why = "a %d source: a window on the avenue near %d joins the river, outside the older threads" % (year, year)
            pts.append([XEND, RIVER_Y + oy, oz])
            paths.append({"points": [r1(p) for p in pts], "year": year, "why": why})
            i += 1
    for p in paths: p["share"] = round(plen(p["points"]), 1)
    return paths
RIVER_N = 16000
rpaths0, rpaths1 = river_paths(False), river_paths(True)
RSPEED = 60.0
T0 = round(plen(rpaths0[0]['points'])/RSPEED, 2)
river = {"id": "river", "count": RIVER_N, "color": "#f2a64a", "hot": "#ffcf7a", "size": 0.5, "streak": 0.12, "maxStreak": 4, "t0": round(LT['begin']['start'] - 30.0, 2),
  "gain": [[0, 0], ["@minds:end+0.4", 0], ["@begin.How", 0.4, "inout"]],
  "gain_why": "the river is drawn from the moment the narration asks what set all this in motion (the camera is coming down to it)",
  "near": [[0, [3, 8]]], "near_why": "the camera flies low over the river: motes within 3-8 m fade so none smears across the lens",
  "start": {"kind": "ball", "center": [X17, RIVER_Y, 0], "radius": 1, "alpha": 0},
  "phases": [
    {"id": "flow0", "at": round(LT['begin']['start'] - 29.0, 2), "mode": "stream", "agents": [0, RIVER_N], "paths": rpaths0, "lanes": 3, "radius": 0.35,
     "speed": RSPEED, "loop": True, "edge": 0.004, "arrive": 0.12, "alpha": 1,
     "why": "S18: the river of years, already flowing when it is first seen (it started %.0f s before, one transit of the longest thread)" % T0},
    {"id": "hide", "at": "@begin.Need:end", "mode": "form", "keep": True, "agents": {"phase": "flow0"}, "shape": {"kind": "ball", "center": [X17, RIVER_Y, 0], "radius": 1},
     "alpha": 0, "fade": 0.3, "why": "inside 2017 the river is not drawn: the story now tells how it began (the motes stop where they are, unseen)"},
    {"id": "born", "at": "@named.Transformer", "mode": "stream", "agents": {"phase": "flow0"}, "paths": rpaths1, "lanes": 3, "radius": 0.35,
     "speed": RSPEED, "loop": True, "edge": 0.004, "arrive": 0.12, "alpha": 1,
     "why": "S24: 'the Transformer was born': the river starts again from its sources, the first thread now out of the Transformer, and grows east at 60 m/s"},
  ],
  "lanes_why": "each tributary is a thin strand of 3 lanes 0.35 m across, so the river's width is the number of its tributaries",
  "speed_why": "60 m/s: one even current (the river carries time forward, it does not rush)",
  "share_why": "each tributary carries motes in proportion to its length, so every strand has the same density",
  "why": "The river of years: the token stream from 2017 (west) to today (east, where act 2's windows are). It starts as one thread out of the 2017 window and widens as each year's new sources join it."}
river['flock'] = next(p for p in world['populations'] if p['id'] == 'amber')['flock']
world['populations'] = [p for p in world['populations'] if p['id'] not in ('river', 'attn', 'corpus')] + [river]

# ---------------- the words on the 2017 glass ----------------
# measured with the font the words are drawn in: round3_soft.py sets the must/amber/title tiers to Lora 600 (Lora-SemiBold.ttf),
# 70 px and 104 px. Measuring with Plex Sans left the amber word with no space before it ('Once upon atime') in the round 5 review.
FONT = ROOT + 'assets/fonts/Lora-SemiBold.ttf'
def tw(text, size=70): return ImageFont.truetype(FONT, size).getlength(text)
REF = CAM_D
PXM = Fpx/REF          # px per metre on the glass at the reference distance
def G(px, py, ref=REF): f = Fpx/ref; return [round(X17 + px/f, 3), round(WIN_Y - py/f, 3), round(GLASS_Z + 0.1, 3)]   # glass pixel offset -> world
BACK = {"fill": "rgba(6,8,14,0.78)", "pad": [30, 16], "feather": 22}   # the room behind the glass is bright where the lamp falls
def gpin(id, at_px, children, t_out, why, ref=REF, t_in=None):
    n = {"type": "pin", "id": id, "at3d": G(at_px[0], at_px[1], ref), "scaleWithDepth": ref, "out": {"at": t_out, "dur": "quick"}, "pinned": children,
         "why": why + " (written on the 2017 window's glass)"}
    if t_in: n["in"] = {"at": t_in, "dur": "std", "preset": "fade"}
    return n
def words_node(tier, words, backing=True, wrap=1400):
    t = {"type": "text", "tier": tier, "at": [0, 0], "text": " ".join(w for w, _ in words), "words": [{"text": w, "t": round(tt, 3)} for w, tt in words], "wrap": wrap}
    if backing: t["backing"] = BACK
    return t
def typed(text, t0, rate): return [(w, t0 + i*rate) for i, w in enumerate(text.split())]
def layout(words, size=70):
    # left-aligned line: word centres (px from the line's left end), as the compiler sets them (same font file, space = its own width)
    sp = tw(' ', size); x = 0; out = []
    for w in words:
        wl = tw(w, size); out.append((w, x + wl/2, wl)); x += wl + sp
    return out, x - sp
s = wt
kids = []
# S18: the paper's title is read on the paper itself (rack focus); the glass carries only where it came from
# a label at a fixed reading size (like act 1's labels), not scaled with depth: the camera pushes in from 16 m to 4.3 m while it is up,
# and scaled with depth it was under 48 px for all but its last second (round 5 review)
# round 6: no source label on the glass here. The year is on the counter as it is said, the paper shows its own title and authors, and
# the narration names Google eight seconds later ('A team at Google'); the old label 'Google · 2017' repeated the year and sat on the
# abstract (round 5 review, note 16).
# S19: the holy grail: understand and translate; the translation is not there yet
kids.append(gpin("grail", (0, -60), [words_node("must", typed("The cat sat on the mat.", s('hope', 'understand'), 0.09)),
  {"type": "text", "tier": "source", "at": [0, 80], "text": "in French: …", "in": {"at": "@hope.translate", "dur": "std", "preset": "fade"}}],
  "@predict.One-0.3", "S19: an English sentence (understand) and the empty place where its French should be (translate): the goal, not yet reached; the same sentence is translated in S23"))
# S20: predict the next word
once, once_w = layout(["Once", "upon", "a"])
x0 = -(once_w + tw(' ') + tw('time'))/2
kids.append(gpin("once", (x0, 0), [
  {"type": "text", "tier": "mustL", "at": [0, 0], "text": "Once upon a", "words": [{"text": w, "t": round(s('predict', 'learn') + 0.16*i, 3)} for i, w in enumerate(["Once", "upon", "a"])], "wrap": 1400, "backing": BACK},
  {"type": "text", "tier": "amberL", "at": [round(once_w + tw(' '), 1), 0], "text": "time", "words": [{"text": "time", "t": round(s('predict', 'word'), 3)}], "wrap": 400}],
  "@team.A", "S20: 'learning to predict the next word': a sentence a person began (cream) and the next word the model writes (amber), on 'next word'"))

# S22 and S29: attention. Each earlier word sends a stream of motes to the blank; its width (its share of motes) is how much the
# model attends to that word. The weights are an illustration chosen for each sentence's meaning, not measured from a model.
YS = 90                    # sentence baseline, px below the glass centre: the arcs rise above the words, so the words sit low enough
                           # that the highest arc stays inside the upper glass, clear of the frame (round 6 stills: at 0 they were pressed into a flat band)
def att_sentence(words, blank_w=170):
    lay, wl = layout(words); x0 = -(wl + tw(' ') + blank_w)/2
    return lay, wl, x0, x0 + wl + tw(' ') + blank_w/2
# the streams leave each word from above it and land on the blank from above (85 px over the baseline: Lora's ascenders reach about
# 52 px and the dark backing 16 px more), so no mote crosses a written word (round 5 review: at 60 px they ran through the letters' tops)
LIFT0 = 85
# Attention, drawn in the glass's own plane (round 6; round 5 review: the 3D motes read as a drizzle of sparks crossing the words, and
# attention was not visible). One arc from the blank back to every earlier word: it is drawn from the blank outward, because the place
# being predicted is the one that looks back (the narration: "it could look back"); then an even stream of beads runs along every arc
# from the word to the blank (what each word gives to the guess), on one phase grid, so the streams read as one current, not sparks.
# An arc's width and its number of beads are that word's weight. The weights are an illustration chosen for each sentence's meaning,
# not measured from a model, and the glass says so.
ARC_Y = -LIFT0
ARC = {"lift": 40, "liftK": 0.15, "minWidth": 3, "maxWidth": 11, "color": "#f2a64a", "glow": 10, "strokeAlpha": 0.75,
       "beads": {"per": 5, "rate": 0.45, "size": 3.5, "grow": 3.5, "color": "#ffcf7a"}}
ARC_WHY = ("arc lift 40 px + 0.15 of its span: each arc stands clear of its neighbours, and the highest stays inside the glass, clear of the frame; "
           "beads cross an arc in 2.2 s (0.45 a second), slower than reading, so they drift like a current rather than flick")
def arcs_node(lay, blank_local_x, wts, t_draw, t_weigh, why, t_in=None, t_out=None, draw_dur=0.9):
    top = max(wts)
    final = [round(w/top, 3) for w in wts]
    even = [round(1/len(wts) + 0.2, 3)]*len(wts)
    n = dict(ARC, type="arcs", **{"from": [[round(cx, 1), ARC_Y] for _, cx, _ in lay], "to": [round(blank_local_x, 1), ARC_Y]})
    n["tracks"] = {"draw": [[0, 0], [t_draw, 0], [t_draw + draw_dur, 1, "inout"]],
                   "weights": [[0, even], [t_weigh, even], [t_weigh + 0.9, final, "inout"]]}
    n["in"] = {"at": t_in or t_draw, "dur": "quick", "preset": "fade"}
    if t_out: n["out"] = t_out
    n["why"] = why + "; " + ARC_WHY
    return n
def note_node(x_center, t_in, t_out=None):
    n = {"type": "text", "tier": "source", "at": [round(x_center, 1), 112], "text": "illustration · a thicker line means that word counts more",
         "style": {"align": "center"}, "backing": BACK, "in": {"at": t_in, "dur": "std", "preset": "fade"},
         "why": "the weights are invented to show the idea (plan/facts.md), so the glass says it is an illustration"}
    if t_out: n["out"] = t_out
    return n
def glow_node(x_left, word, t_in, t_out, why):
    w = tw(word)
    g = {"type": "rect", "box": [round(x_left - 14, 1), -62, round(w + 28, 1), 84], "radius": 18, "fill": "rgba(242,166,74,0.20)",
            "shadow": ["rgba(242,166,74,0.6)", 34, 0], "in": {"at": t_in, "dur": "std", "preset": "fade"}, "why": why}
    if t_out: g["out"] = t_out
    return g
# L22: once upon a time -> there
A_words = ["Once", "upon", "a", "time"]; A_wts = [3, 2, 1, 5]
layA, wlA, x0A, bA = att_sentence(A_words)
kids.append(gpin("attA", (x0A, YS), [
  {"type": "text", "tier": "mustL", "at": [0, 0], "text": "Once upon a time", "wrap": 1400, "backing": BACK, "in": {"at": "@lookback.Before", "dur": "std", "preset": "fade"}},
  {"type": "rect", "box": [round(bA - x0A - 85, 1), 14, 170, 8], "radius": 4, "fill": "#f2a64a", "in": {"at": "@lookback.Before+0.3", "dur": "std", "preset": "fade"}},
  {"type": "text", "tier": "amberL", "at": [round(bA - x0A - tw('there')/2, 1), 0], "text": "there", "words": [{"text": "there", "t": round(s('lookback', 'most'), 3)}], "wrap": 400},
  arcs_node(layA, bA - x0A, A_wts, s('lookback', 'look'), s('lookback', 'mattered'),
            "S22: on 'look back' the blank looks back at every earlier word (the arcs are drawn from it); on 'mattered most' they part: 'time' and 'Once' carry the most"),
  note_node((bA - x0A + 85)/2, "@lookback.mattered")],
  "@tryit.I-0.5", "S22 (held through 'Try it', gone as 'I' is written, so the glass is not left bare): a sentence and the blank after it; streams from each earlier word into the blank, widest from the words that matter most; the next word is written on 'predicting the next word'"))
# N29: I tied my boat at the -> dock; boat -> horse -> post
B_words = ["I", "tied", "my", "boat", "at", "the"]; B_wts = [1, 3, 1, 9, 2, 1]
C_words = ["I", "tied", "my", "horse", "at", "the"]; C_wts = [1, 4, 1, 9, 2, 1]
layB, wlB, x0B, bB = att_sentence(B_words)
layC, wlC, x0C, bC = att_sentence(C_words)
xB = x0B
# the horse sentence keeps the boat sentence's left edge, so in the cross-fade "I tied my" stays where it is and only the changed word
# moves (round 5 review: re-centred, the two lines sat 20 px apart and the words doubled at 102.5 s)
x0C = x0B; bC = x0B + wlC + tw(' ') + 170/2
n29 = [s('tryit', 'i'), s('tryit', 'tied'), s('tryit', 'my'), s('tryit', 'boat'), s('tryit', 'at'), s('tryit', 'the')]
# One pin holds both sentences (round 5 review: two whole sentences cross-faded and the shared words doubled at 102.5 s). Only what the
# narration changes changes, in the order it is said: "I tied my" stays; on "boat" that word fades and "at the" with the blank slides
# right by the extra width of "horse" (one shared ease and duration, so the outgoing and incoming copies stay on top of each other);
# on "horse" the new word is written in the room that was made; "post" is written at the new blank. The dark backing is held by two clear copies of the whole sentences, so the pieces' backings do not overlap.
HB = "@horse.horse"; HC = "@horse.boat"
DX = round(tw('horse') - tw('boat'), 1)
left = {w: round(cx - wl/2, 1) for w, cx, wl in layB}
SLIDE = {"at": HC, "dur": "quick", "ease": "inout"}
CLEAR = "rgba(0,0,0,0)"
kids.append(gpin("attB", (xB, YS), [
  {"type": "text", "tier": "mustL", "at": [0, 0], "text": "I tied my boat at the", "color": CLEAR, "words": [{"text": w, "t": round(t, 3)} for w, t in zip(B_words, n29)],
   "wrap": 1400, "backing": BACK, "out": {"at": HC, "dur": "std", "preset": "fade", "ease": "inout"}, "why": "backing of the boat sentence, revealed with its words"},
  {"type": "text", "tier": "mustL", "at": [0, 0], "text": "I tied my horse at the", "color": CLEAR, "wrap": 1400, "backing": BACK,
   "in": {"at": HC, "dur": "std", "preset": "fade", "ease": "inout"}, "why": "backing of the horse sentence"},
  {"type": "text", "tier": "mustL", "at": [0, 0], "text": "I tied my", "words": [{"text": w, "t": round(t, 3)} for w, t in zip(B_words[:3], n29[:3])], "wrap": 1400,
   "why": "the words both sentences share stay put"},
  {"type": "text", "tier": "mustL", "at": [left["boat"], 0], "text": "boat", "words": [{"text": "boat", "t": round(n29[3], 3)}], "wrap": 400,
   "out": {"at": HC, "dur": "quick", "preset": "fade"}, "why": "the word the narration changes, leaving as it is named"},
  {"type": "text", "tier": "mustL", "at": [left["boat"], 0], "text": "horse", "wrap": 400,
   "in": {"at": HB, "dur": "quick", "preset": "fade"}, "why": "written in the same place as 'horse' is said"},
  {"type": "text", "tier": "mustL", "at": [left["at"], 0], "text": "at the", "words": [{"text": w, "t": round(t, 3)} for w, t in zip(B_words[4:], n29[4:])], "wrap": 400,
   "out": dict(SLIDE, preset="fade", to={"x": DX}), "why": "slides right by the extra width of 'horse'"},
  {"type": "text", "tier": "mustL", "at": [left["at"] + DX, 0], "text": "at the", "wrap": 400,
   "in": dict(SLIDE, preset="fade", **{"from": {"x": -DX}}), "why": "the same words, arriving where the outgoing copy goes"},
  {"type": "rect", "box": [round(bB - xB - 85, 1), 14, 170, 8], "radius": 4, "fill": "#f2a64a",
   "in": {"at": "@tryit.the:end", "dur": "std", "preset": "fade"}, "out": dict(SLIDE, preset="fade", to={"x": DX}),
   "tracks": {"opacity": [[0, 1], ["@tryit.the:end+0.5", 1], ["@dock.You-0.45", 0.45, "inout"], ["@dock.You", 1, "inout"]]},
   "why": "the blank, sliding with 'at the'; in the pause it dims and returns once, like a cursor waiting for the viewer's answer"},
  {"type": "rect", "box": [round(bB - xB - 85 + DX, 1), 14, 170, 8], "radius": 4, "fill": "#f2a64a",
   "in": dict(SLIDE, preset="fade", **{"from": {"x": -DX}}), "why": "the blank after the slide"},
  {"type": "text", "tier": "amberL", "at": [round(bB - xB - tw('dock')/2, 1), 0], "text": "dock", "words": [{"text": "dock", "t": round(s('dock', 'dock'), 3)}], "wrap": 400,
   "out": {"at": s('horse', 'change'), "dur": "quick"}},
  {"type": "text", "tier": "amberL", "at": [round(bC - x0C - tw('post')/2, 1), 0], "text": "post", "words": [{"text": "post", "t": round(s('horse', 'post'), 3)}], "wrap": 400},
  glow_node(left["boat"], "boat", "@dock.boat", {"at": HC, "dur": "quick", "preset": "fade"},
            "'The word boat led you there': the attention colour gathers on 'boat' as it is said"),
  glow_node(left["boat"], "horse", HB, None, "the new word takes the light as it is said"),
  arcs_node(layB, bB - xB, B_wts, s('dock', 'the'), s('dock', 'boat'),
            "N29: after 'You probably thought dock', on 'The word boat' the blank (now 'dock') looks back; on 'boat' the arcs part and the widest runs from 'boat'",
            t_out={"at": HC, "dur": "quick", "preset": "fade"}),
  arcs_node(layC, bC - xB, C_wts, s('horse', 'horse'), s('horse', 'horse') + 0.01,
            "'Change boat to horse': the arcs are drawn again from the new blank; 'horse' is widest and 'tied' gains (one ties a horse to a post)",
            draw_dur=0.7),
  note_node((bB - xB + 85)/2, "@dock.The")],
  "@tested.Tested-0.2", "S22: 'finish the sentence': typed as it is read and 'dock' written as it is said; then 'change boat to horse': only that word changes, the rest of the line makes room, the streams move with it, and 'post' is written"))
# the light on 'boat' and 'horse' sits behind the words, over the backing: drawn after the two backing holders, before any word
_pin = kids[-1]['pinned']; _glows = [c for c in _pin if c['type'] == 'rect' and c.get('shadow')]
kids[-1]['pinned'] = _pin[:2] + _glows + [c for c in _pin[2:] if c not in _glows]
# N30: the same sentence as S19, now translated; the paper's two records
EN, DE, FR = "The cat sat on the mat.", "Die Katze saß auf der Matte.", "Le chat était assis sur le tapis."
kids.append(gpin("trans", (0, 0), [
  {"type": "text", "tier": "must", "at": [0, -215], "text": EN, "backing": BACK, "in": {"at": "@tested.translation", "dur": "std", "preset": "fade"}},
  {"type": "text", "tier": "amber", "at": [0, -80], "text": DE, "words": [{"text": w, "t": round(s('tested', 'german') + 0.07*i, 3)} for i, w in enumerate(DE.split())], "wrap": 1400, "backing": BACK},
  {"type": "text", "tier": "source", "at": [0, -15], "text": "translation score 28.4 · a new record", "in": {"at": "@tested.records", "dur": "std", "preset": "fade"}},
  {"type": "text", "tier": "amber", "at": [0, 120], "text": FR, "words": [{"text": w, "t": round(s('tested', 'french') + 0.07*i, 3)} for i, w in enumerate(FR.split())], "wrap": 1400, "backing": BACK},
  {"type": "text", "tier": "source", "at": [0, 185], "text": "translation score 41.8 · a new single-model record", "in": {"at": "@tested.records+0.25", "dur": "std", "preset": "fade"}}],
  "@named.Transformer-0.5", "S23: S19's sentence, now written in German and French as each is named; the paper's two scores, named in plain words, 'translation score' (round 5 review: 'BLEU' is jargon; arXiv 1706.03762 abstract: 28.4 BLEU English-German, 41.8 English-French single model) on 'set new records'; held until just before the name is said, so the glass is never empty while 'They named it' is spoken (round 5 review: a bare window for 1 s at 109.5)"))

# ---------------- attention motes ----------------
ATT_N = 1200
# the Transformer: two towers (encoder and decoder), six layers each, the paper's base model (N = 6); the motes that did the attending become it
def towers(n):
    pts = []; per = n//12; wd, th, dp, gap = 1.5, 0.28, 1.0, 0.24
    for tower, cx in enumerate([STACK_C[0] - 0.95, STACK_C[0] + 0.95]):
        for layer in range(6):
            cy = STACK_C[1] - 2.5*(th + gap) + layer*(th + gap)
            nx, ny, nz = 15, 2, 5
            k = 0
            for ix in range(nx):
                for iy in range(ny):
                    for iz in range(nz):
                        h = ((ix*73856093) ^ (iy*19349663) ^ (iz*83492791) ^ ((tower*6 + layer)*2654435761)) & 0xffffffff
                        jx, jy, jz = ((h & 1023)/1023 - 0.5)*0.8, (((h >> 10) & 1023)/1023 - 0.5)*0.8, (((h >> 20) & 1023)/1023 - 0.5)*0.8
                        pts.append([round(cx - wd/2 + wd*(ix + 0.5 + jx)/nx, 3), round(cy - th/2 + th*(iy + 0.5 + jy)/ny, 3), round(STACK_C[2] - dp/2 + dp*(iz + 0.5 + jz)/nz, 3)])
    return pts
TW = towers(ATT_N)
attn = {"id": "attn", "count": ATT_N, "color": "#f2a64a", "hot": "#ffcf7a", "size": 0.32, "streak": 0.05, "maxStreak": 0.6, "gain": 0.9, "t0": round(s('lookback', 'Before') - 1.0, 2),
  "near": [[0, [0.8, 1.6]]], "near_why": "the camera is 6-11 m away; only a mote that passes within 1.6 m of the lens fades",
  "start": {"kind": "ball", "center": r3(G(0, -60)), "radius": 0.6, "alpha": 0},
  "phases": [
    {"id": "tf", "at": "@named.Transformer", "mode": "form", "agents": [0, ATT_N], "shape": {"kind": "points", "points": TW, "center": STACK_C}, "order": {"by": "distance", "from": STACK_C},
     "stagger": 0.9, "arrive": 0.45, "sway": 0.02, "swayRate": 0.3, "alpha": 1, "fade": 0.6,
     "why": "S24 'the Transformer was born': motes leave the glass where the attention was drawn and gather into it beside the window (form: a stated fact), two towers of six layers, the paper's encoder and decoder"},
  ],
  "why": "The motes of the first Transformer: they leave the glass, where attention was drawn as arcs, and form the two towers (round 6: the sentence-scale streams are now arcs in the glass's plane)."}
attn['flock'] = river['flock']
world['populations'].append(attn)

# the corpus: cream motes (text people wrote) stream into the Transformer from windows up and down the avenue on 'learn from vast collections of text'
CORP_N = 2400
csrc = []
for k in range(16):
    side = -1 if k % 2 else 1
    x = X17 - 150 + 300*((k*0.618) % 1.0)
    csrc.append([round(x, 1), round(8.0 + 9.0*((k*0.382) % 1.0), 1), side*20.5])
cpaths = []
for k, sp in enumerate(csrc):
    tgt = add(STACK_C, [(-1.6 if sp[0] < STACK_C[0] else 1.6), 1.2 - 2.4*((k*0.618) % 1.0), 0.0])
    mid = [(sp[0] + tgt[0])/2, max(sp[1], tgt[1]) + 10.0, (sp[2] + tgt[2])/2]
    cpaths.append({"points": [r1(sp), r1(mid), r3(tgt)], "share": 1, "why": "a window on the avenue: text people wrote, carried to the model"})
corpus = {"id": "corpus", "count": CORP_N, "color": "#e3c48e", "hot": "#efd9ae", "size": 0.45, "streak": 0.1, "maxStreak": 2.0, "gain": 0.6, "t0": round(s('named', 'learn') - 1.0, 2),
  "near": [[0, [1.0, 2.5]]], "start": {"kind": "ball", "center": [X17, 10, 0], "radius": 1, "alpha": 0},
  "phases": [{"id": "feed", "at": "@named.learn", "mode": "stream", "agents": [0, CORP_N], "paths": cpaths, "lanes": 7, "radius": 0.25, "speed": 22.0, "slow": {"last": 6.0, "speed": 3.0},
              "loop": True, "edge": 0.02, "arrive": 0.15, "alpha": 1, "why": "S24 'learn from vast collections of text': cream (people's text) flows into the model from the city's windows"},
             {"id": "feedoff", "at": "@inside.today:end", "mode": "form", "keep": True, "agents": {"phase": "feed"}, "shape": {"kind": "ball", "center": [0, 0, 0], "radius": 1}, "alpha": 0, "fade": 0.5,
              "why": "the training is over; the name is read"}],
  "why": "people's text (cream) going into the first Transformer"}
corpus['flock'] = river['flock']
world['populations'].append(corpus)

# ---------------- light: back to 2017 ----------------
win = city['windows']
win['wave']['lit'] = win['wave']['lit'] + [["@begin.trail", 0.6], ["@begin.seventeen", 0.16, "inout"]]
win['wave']['lit_why'] = "act 2's wave lit the city (the four jobs in every window); travelling back to 2017 the windows go back to the city's ordinary night"
city['tint']['gain'] = city['tint']['gain'] + [["@begin.trail", 1], ["@begin.seventeen", 0, "inout"]]
win['coldGain'] = win['coldGain'] + [["@begin.trail", 4.0], ["@begin.seventeen", 1, "inout"]]
win['coldLit'] = win['coldLit'] + [["@begin.trail", 0.75], ["@begin.seventeen", 0, "inout"]]
world['fog']['density'] = world['fog']['density'] + [["@begin.trail", 0.00024], ["@begin.Attention", 0.0009, "inout"]]
world['fog']['density_why'] += "; low over the avenue (act 3) the haze returns, so the far end of the river fades into the distance (depth)"

# ---------------- camera ----------------
cam = world['camera']; pos, tgt = cam['pos'], cam['target']
def key(lst, t, v, e=None, *extra): lst.append([t, r1(v) if max(abs(x) for x in v) > 50 else r3(v)] + ([e] if e else []) + list(extra))
# S18 (round 4, soft): acts are joined by a cut on the paragraph break, each act one continuous shot. From the widest frame to
# the 2017 window is about 2.8 km; one move in the 6.5 s before the paper is named would cross 1.4 times its depth per second.
# So: cut after 'minds' to low over the river near 2019, looking west along it to the 2017 building (the trail), and come down the
# trail to the paper on the desk in one orbit-dolly about the paper (227 m to 5.9 m, under 0.8 of its depth per second), arriving as
# 'People had long hoped' begins; the title is in reading size while 'Attention Is All You Need' is said (5 m out).
PAPp = [PAPER[0], PAPER[1] + 0.1, GLASS_Z + 4.3]      # 4.3 m from the glass: the paper's title reads at 68 px
W17p, W17t = [X17, WIN_Y + 0.4, GLASS_Z + CAM_D], [X17, WIN_Y, GLASS_Z]
CUT3 = "@minds:end+0.4"
# round 6 (review: a hard cut from the aerial city to a low street, nothing shared): the first frame of act 3 looks down on the
# lit avenue and the river from 70 m, like act 2's last frame looks down on the city, and the sky comes into view only as the camera
# comes down the trail
R3 = add(PAPER, [XY(2018.8) - PAPER[0], 70.0, 30.0])
key(pos, CUT3, R3, "hold"); key(tgt, CUT3, PAPER, "hold")
key(pos, "@hope.People", PAPp, "sine", "dolly", r3(PAPER)); key(tgt, "@hope.People", PAPER, "sine")
# reading the glass: the camera holds with a slow push (0.3 m per beat) so the frame is never frozen
key(pos, "@hope.understand-0.3", W17p, "sine", "dolly"); key(tgt, "@hope.understand-0.3", W17t, "sine")
key(pos, "@predict.learn-0.5", add(W17p, [0, 0, -0.6]), "sine"); key(tgt, "@predict.learn-0.5", W17t, "sine")
key(pos, "@team.team", add(W17p, [0, 0, -0.9]), "sine"); key(tgt, "@team.team", W17t, "sine")
# S21: the paper comes back into focus (the rack focus does the work; the camera keeps its slow push)
key(pos, "@team.attention:end", add(W17p, [0, 0, -1.2]), "sine"); key(tgt, "@team.attention:end", W17t, "sine")
# S22: back to the glass, a little closer than before (the sentence is the subject: 6.5 m)
ATp, ATt = [X17, WIN_Y + 0.35, GLASS_Z + 6.5], [X17, WIN_Y + 0.15, GLASS_Z]
# round 6 (review: a near-freeze from 'Try it' to 'led you there'): one slow move per idea, all one way. The camera trucks right, the
# way the sentences are read, while it looks at the glass, so the room 1.6 m behind the glass slides against the window (parallax,
# about 30 px over the example): 'look back' and its arcs, then the viewer's guess, then why 'dock', then the changed word.
key(pos, "@lookback.Before", add(ATp, [-0.45, 0, 0]), "sine"); key(tgt, "@lookback.Before", ATt, "sine")
key(pos, "@tryit.Try", add(ATp, [-0.15, 0, -0.3]), "sine"); key(tgt, "@tryit.Try", ATt, "sine")
key(pos, "@dock.The", add(ATp, [0.1, 0, -0.45]), "sine"); key(tgt, "@dock.The", ATt, "sine")
key(pos, "@horse.Change", add(ATp, [0.3, 0, -0.6]), "sine"); key(tgt, "@horse.Change", ATt, "sine")
key(pos, "@horse.post:end", add(ATp, [0.4, 0, -0.65]), "sine"); key(tgt, "@horse.post:end", ATt, "sine")
key(pos, "@tested.Tested", W17p, "sine"); key(tgt, "@tested.Tested", W17t, "sine")
key(pos, "@tested.records", add(W17p, [0, 0, -0.3]), "sine"); key(tgt, "@tested.records", W17t, "sine")
# S24-S25: back and to the right, so the window and the Transformer beside it share the frame (11 m from the glass)
# round 6 (review note 8: the right tower ran off the frame's right edge): 12.5 m from the glass and 3.3 m right of the window's centre,
# so the window's left edge stands 160 px in from the left and the right tower ends at about 1750 px, inside action-safe (1786)
TWOp, TWOt = [X17 + 3.3, WIN_Y + 0.9, GLASS_Z + 12.5], [X17 + 3.3, WIN_Y + 0.3, GLASS_Z]
key(pos, "@named.They-0.2", add(W17p, [0, 0, -0.3]), "sine"); key(tgt, "@named.They-0.2", W17t, "sine")   # held until the translations have gone (the text check found them shrinking to 45 px when the step back began on 'records')
key(pos, "@named.learn", TWOp, "sine", "dolly"); key(tgt, "@named.learn", TWOt, "sine")     # 2.1 s, as 'They called it the Transformer, and it could learn' is said
key(pos, "@tee.The-0.4", add(TWOp, [0, 0, -0.5]), "sine"); key(tgt, "@tee.The-0.4", TWOt, "sine")
key(pos, "@tee.Transformer:end+0.4", add(TWOp, [0, 0, -0.8]), "sine"); key(tgt, "@tee.Transformer:end+0.4", TWOt, "sine")
cam['why'] += (" Act 3: a cut on the paragraph break to low over the river near 2019, looking west along it to 2017 (the trail); it comes down the trail "
  "to the paper on the desk as it is named (L18); it reads the glass with a slow push, refocuses on it when its authors are named (L21), "
  "comes back to the glass for attention (L22, N29) and the translations (N30), then steps back so the Transformer forming beside the window shares the frame (L23, N32).")

# the year we are flying over: one counter at the top of the frame, its value keyed with the same times and easings as the camera's
# x, so it is the year at the camera's place on the river (111 m per year), counting back from today to 2017
# the trail leads back: one counter at the top of the frame counts from today (2026, where act 2 ended) to 2017 while the camera
# comes down the trail, keyed to the camera's distance from the paper on a log scale (the scale the descent itself moves on), so
# the count slows as the camera slows and reaches 2017 as 'twenty seventeen' is said (round 5 review: it began at 2019, the camera's place on the river, which the viewer had no way to know)
import camsim
Pc, _ = camsim.track(pos)
t0c, t1c = camsim.resolve(CUT3), camsim.resolve("@begin.seventeen")   # 2017 is reached as the year is said
d0, d1 = dist(R3, PAPER), dist(Pc(t1c), PAPER)
def yr_d(t): return round(2017 + 9.0*max(0.0, math.log(max(dist(Pc(t), PAPER), d1)/d1))/math.log(d0/d1), 3)
yk = [[0, 2026], [CUT3, 2026, "hold"]] + [[round(t0c + (t1c - t0c)*i/16, 3), yr_d(t0c + (t1c - t0c)*i/16), "linear"] for i in range(1, 17)]
kids.append({"type": "counter", "id": "yearc", "tier": "title", "at": [960, 190], "format": {"style": "year"},
  "tracks": {"value": yk},
  "in": {"at": CUT3, "dur": "quick", "preset": "fade"}, "out": {"at": "@begin.Attention+0.5", "dur": "std"},
  "why": "S18: the trail leads back from today: the year counts down from 2026 to 2017 with the camera's descent to the 2017 window (sampled every sixteenth of the move)"})
# S24: 'Transformer' on the glass; S25: the T in ChatGPT
REF2 = 12.5   # the glass words of S24-S25 are sized for the camera's distance in that shot (TWOp, 12.5 m)
ct1, ct2 = tw("ChatGP", 104), tw("T", 104)
x0 = -(ct1 + ct2)/2
# 'Transformer' leaves as the sentence about today ends, so it is gone (quick, 0.5 s) before 'ChatGP' is written on "The":
# leaving 0.3 s before "The", the two names overlapped on the glass (round 5 review, 117.5 s)
kids.append(gpin("tfname", (0, -95*REF2/REF2), [{"type": "text", "tier": "amber", "at": [0, 0], "text": "Transformer", "words": [{"text": "Transformer", "t": round(s('named', 'transformer'), 3)}], "wrap": 900, "backing": BACK}],
  "@inside:end", "S24: the model's name, as it is said, in amber (it is the token machine)", ref=REF2))
kids.append(gpin("gpt", (x0, -40), [
  {"type": "text", "tier": "titleL", "at": [0, 0], "text": "ChatGP", "words": [{"text": "ChatGP", "t": round(s('tee', 'the'), 3)}], "wrap": 1400, "backing": BACK},
  {"type": "text", "tier": "titleAmberL", "at": [round(ct1, 1), 0], "text": "T", "words": [{"text": "T", "t": round(s('tee', 't'), 3)}], "wrap": 300}],
  "@series.In-0.3", "S25: 'the T in ChatGPT': the name, with its T in the token colour", ref=REF2))
g1 = "Generative Pre-trained"
# two centred lines inside the glass: on one line the three words ran past the window's frame and out of title-safe (text check);
# 'Transformer' is the word the narration lands on, so it takes the reading size in amber, under the source-sized expansion
kids.append(gpin("gptx", (0, 60), [
  {"type": "text", "tier": "source", "at": [0, 0], "text": g1, "style": {"align": "center"}, "in": {"at": "@tee.stands", "dur": "std", "preset": "fade"}},
  {"type": "text", "tier": "amber", "at": [0, 85], "text": "Transformer", "style": {"align": "center"}, "in": {"at": "@tee.Transformer", "dur": "std", "preset": "fade"}}],
  "@series.In-0.3", "S25: what GPT stands for; 'Transformer' in amber as it is said", ref=REF2))

kids.append({"type": "pin", "id": "towers", "at3d": [STACK_C[0], round(STACK_C[1] - 2.5*(0.28 + 0.24) - 0.6, 3), STACK_C[2]],
  "in": {"at": "@named.Transformer+1.0", "dur": "std", "preset": "fade"}, "out": {"at": "@series.In-0.3", "dur": "quick"},
  "pinned": [{"type": "text", "tier": "source", "at": [0, 34], "text": "two stacks of six layers, as in the 2017 paper", "wrap": 560,
              "words": [{"text": w, "t": -1e9} for w in "two stacks of six layers, as in the 2017 paper".split()], "style": {"align": "center"}, "backing": BACK}],
  "why": "S24: says what the two towers are (round 5 review, note 8: rows of motes with no stated meaning): the paper's encoder and decoder are each a stack of N = 6 identical layers (section 3.1), drawn as six layers of motes each; under the towers, once they have formed"})
a3 = {"type": "group", "id": "a3", "chapter": "Origin", "time": ["@minds:end", "@tee:end+0.6"], "children": kids,
  "why": "Act 3 words: the year markers, then what is written on the 2017 window's glass (cream: people's text; amber: what the model writes)."}
json.dump(world, open(ROOT + 'units/world.json', 'w'), indent=1)
json.dump(a3, open(ROOT + 'units/a3.json', 'w'), indent=1, ensure_ascii=False)
print('T0', T0, 'river paths', len(rpaths0), 'x0A', round(x0A), 'bA', round(bA))
