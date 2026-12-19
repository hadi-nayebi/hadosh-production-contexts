# Authoring aid (not part of the film): adds act 3 (S18-S25, "what set this in motion" to "the T in ChatGPT stands for Transformer")
# to units/world.json and writes units/a3.json. Run after round3_act1.py and round3_act2.py. The JSON is the decision layer; this
# script only does the arithmetic (positions, path lengths, word times, text widths) and writes each choice with its reason.
import json, math, sys, re
from PIL import ImageFont
sys.path.insert(0, '/home/claude/q4/wt/tools/author')
import camsim
ROOT = '/home/claude/q4/wt/'
W, H, FOV = 1920, 1080, 40.0
Fpx = (H/2)/math.tan(math.radians(FOV/2))
def add(a, b): return [a[i]+b[i] for i in range(3)]
def mul(a, k): return [x*k for x in a]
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
# ---------------- the 2017 room (round 7) ----------------
# Review r6 (B1): act 3 read as a slideshow on a window. The camera now comes down the trail and through the 2017 window into the
# room behind it, a lamp-lit desk with the paper standing on it (the Blender render, room_2017_blank), and each idea is written in ink
# on its own page of the paper; a page lifts away when the next idea begins. The room is a box built from plates: the render is its
# back wall (14.25 x 8.55 m, its bottom on the floor), two side walls, a ceiling, and over it a roof, so it is a room from every angle
# the camera takes. One sentence per page, one slow eased move per idea (motion-graphics-explainer s5).
GLASS_Z = -20.5; WIN_Y = 6.0; CAM_D = 7.8
ROOM_D = 9.0; PL_Z = GLASS_Z - ROOM_D          # the back wall (the render) 9 m behind the glass
RW, RH = 14.25, 8.55; PM = RW/1600              # the render is 1600 x 960 px: 8.9 mm per px
def plate_pt(px, py, dz=0.0): return [X17 + (px - 800)*PM, RH/2 + (480 - py)*PM, PL_Z + dz]
PAGE_C = plate_pt(838, 441); PAGE_W, PAGE_H = 500*PM, 682*PM     # the sheet's front face in the render (room2017_pages.py crop 588-1088, 100-782)
PX = PAGE_C[0]
PAPER = plate_pt(840, 318)                      # the paper's title (paper2017.py prints it at px 840, 250-376)
YT = 5.35                                       # the writing line on every page: the upper middle of the sheet, at the camera's height
city = world['city']
city['hero'] += [
  {"x": X17, "z": -45.0, "w": 30.0, "d": 30.0, "h": 18.0, "plain": True, "why": "the 2017 building: its front face 9.5 m behind its street face, so the room (9 m deep) stands between them"},
  {"x": X17 - 35.0, "z": -35.5, "w": 40.0, "d": 30.0, "h": 12.0, "why": "street wall, west neighbour: low (the west is the past)"},
  {"x": X17 + 35.0, "z": -35.5, "w": 40.0, "d": 30.0, "h": 15.0, "why": "street wall, east neighbour"},
]
STACK_C = [PX + 3.4, 4.4, PL_Z + 1.2]           # the Transformer stands on the desk, right of the paper, in the lamp's light
plates = world['plates']
PAPER_GAIN = 0.88   # the lamp-lit paper stays a warm mid-light (about 200,175,145), so dark ink reads at 6:1 and amber ink at 4.5:1 or more
FLIP_D = [0.0, 6.4, 0.5]; FLIP_T = 0.9
def flip_tracks(base, events):
    # a page lifts up and toward the viewer (6.4 m up: out of the frame's top, 0.5 m forward: clear of the page under it) over 0.9 s,
    # eased in and out, fading only in its last third; a page that comes back down does the same in reverse
    at, op, up = [[0, r3(base)]], [[0, 1]], False
    for ref, go_up in events:
        t = camsim.resolve(ref); a, b = (base, add(base, FLIP_D)) if go_up else (add(base, FLIP_D), base)
        at += [[round(t, 3), r3(a)], [round(t + FLIP_T, 3), r3(b), "inout"]]
        op += ([[round(t + 0.55, 3), 1], [round(t + FLIP_T, 3), 0, "in"]] if go_up else [[round(t, 3), 0], [round(t + 0.35, 3), 1, "out"]])
    return at, op
PAGES = {   # front to back: the title page, then three blank pages, then the sheet in the render itself
  "title": (0.06, "title_2017", [("@hope.understand-0.9", True), ("@team.A", False), ("@lookback.Before", True)],
            "the paper's first page (its title, authors, abstract): read as it is named; it lifts during 'People had long hoped', ending as the page under it is written on (round 8, r7 review B1: a lift at the line's start showed a blank page for 1.5 s), comes back down for 'A team at Google built...' (the team and its idea are on it) and lifts again for 'look back'"),
  "p1": (0.05, "page_2017", [("@tryit.i-0.9", True)], "page 1: the hope (understand and translate) at the top, then, under it, the way in (predict the next word) and, after the title page has come and gone for the team, the same sentence looking back (round 9, r8 review B1: one sentence per page turned the page on every line; now lines gather on one page and it turns only when the idea changes, at 'Try it')"),
  "p3": (0.03, "page_2017", [("@tested.Tested", True)], "page 3: the viewer's own guess (boat, horse); it lifts as 'Tested on translation' begins"),
  "p4": (0.012, "page_2017", [], "round 15 (stills at 111 s: with the engine's room plate stepped aside for the rendered study, the last sheet, where the translation and the Transformer are written, was the render's own sheet, so the stage grade turned it grey and it read as part of the room, not the page): the last page is the paper plate again, a figure like the pages above it, at full cream"),
}
POFF = {}
for k, (dz, asset, ev, why) in PAGES.items():
    base = [PX, PAGE_C[1], PL_Z + dz]; at, op = flip_tracks(base, ev)
    POFF[k] = [[x[0], r3(sub(x[1], base))] + x[2:] for x in at]
    plates.append({"id": "page17_" + k, "asset": asset, "at": r3(base), "size": [round(PAGE_W, 3), round(PAGE_H, 3)], "gain": PAPER_GAIN, "opacity": op, "tracks": {"at": at},
                   "why": why + " (a page of the paper, cut from the same render, so it is lit like the sheet under it)"})
POFF["base"] = [[0, [0, 0, 0]]]
plates += [
  {"id": "room17", "asset": "room_2017_blank", "at": r3([X17, RH/2, PL_Z]), "size": [RW, RH], "gain": PAPER_GAIN,
   "why": "the room's back wall: the desk under the lamp with the paper standing on it (the Blender render), its front sheet blank; the last idea is written on it"},
  {"id": "room17_wl", "asset": "wall_2017_l", "at": r3([X17 - RW/2, RH/2, PL_Z + ROOM_D/2]), "size": [ROOM_D, RH], "yaw": 90, "gain": 1.0,
   "why": "the room's left wall (faces in), in the render's own darks, lighter toward the lamp at the back"},
  {"id": "room17_wr", "asset": "wall_2017_r", "at": r3([X17 + RW/2, RH/2, PL_Z + ROOM_D/2]), "size": [ROOM_D, RH], "yaw": -90, "gain": 1.0,
   "why": "the room's right wall (faces in)"},
  {"id": "room17_c", "asset": "ceil_2017", "at": r3([X17, RH, PL_Z + ROOM_D/2]), "size": [RW, ROOM_D], "pitch": 90, "gain": 1.0,
   "why": "the room's ceiling (faces down), on the render's top edge"},
  {"id": "roof17", "asset": "roof_2017", "at": r3([X17, 18.0, PL_Z + ROOM_D/2 - 0.25]), "size": [30.0, ROOM_D + 0.5], "pitch": -90, "gain": 1.0, "opacity": [[0, 1], ["@tee:end+4.45", 1], ["@tee:end+4.46", 0, "hold"]], "opacity_why": "round 12 (r11 review B5: from 800 m in act 4 the roof plate, which takes no haze, read as an unexplained dark dash at the river's west end): it is not drawn after the cut into act 4",
   "why": "the roof between the street face and the building behind it (faces up), so the room cannot be seen from above as the camera comes down"},
  {"id": "side17_w", "asset": "roof_2017", "at": r3([X17 - 15.0, 9.0, PL_Z + ROOM_D/2 - 0.25]), "size": [ROOM_D + 0.5, 18.0], "yaw": -90, "gain": 1.0,
   "why": "closes the gap above the west neighbour (12 m) between the street face and the building"},
  {"id": "side17_e", "asset": "roof_2017", "at": r3([X17 + 15.0, 9.0, PL_Z + ROOM_D/2 - 0.25]), "size": [ROOM_D + 0.5, 18.0], "yaw": 90, "gain": 1.0,
   "why": "closes the gap above the east neighbour (15 m)"},
  {"id": "facade17", "asset": "facade_2017", "at": [X17, 9.0, GLASS_Z], "size": [30.0, 18.0], "gain": 1.0, "alphaTest": 0.5,
   "why": "the 2017 building's street face: the same stone and window grid as act 2's building (one city), its upper windows dark, one large window lit"},
  {"id": "frame17", "asset": "window_frame_shop", "at": [X17, WIN_Y, GLASS_Z + 0.05], "size": [6.0, 3.6], "gain": 1.0, "alphaTest": 0.5,
   "why": "the same one-pane frame as act 2: the window the camera passes through, and at the end the glass the name is written on"},
]
CUT3 = "@minds:end+0.85"     # round 7: 0.85 s into the paragraph break, after the 'hands' and 'minds' captions have gone (text check: they were still there at the cut)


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
                    pts = [[STACK_C[0], 5.7, STACK_C[2]], [STACK_C[0] - 0.6, 8.0, STACK_C[2] + 2.0], [X17 + 2.0, 7.4, GLASS_Z + 0.5], [X17 + 16, 7.5, -10.0], [X17 + 45, RIVER_Y + oy, oz]]
                    why = "the first thread: born at the Transformer on the desk, it rises under the ceiling, leaves through the top of the 2017 window and turns east into the avenue"
                else:
                    pts = [[X17 + 2.0, 7.4, GLASS_Z + 0.5], [X17 + 16, 7.5, -10.0], [X17 + 45, RIVER_Y + oy, oz]]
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
  "gain": [[0, 0], [CUT3, 0], ["@minds:end+0.851", 0.85, "hold"], ["@begin.begin:end", 0.4, "sine"]],
  "gain_why": "round 15 (r14 review B2: the aerial stream is a dense bright ribbon and the street river came in at 0.4 as a thin dotted arc, so the stream changed form across the cut): the river opens at 0.85, as dense as the stream it continues, and settles to 0.4 over 'How did it begin?'; round 13 (r12 review B2: the river faded up from 0 after the cut, so the first street frame had no stream and the cut from the city's amber stream was unmatched): the river is at full strength on the first frame after the cut, so the stream is the element the two shots share",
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
# ---------------- the words on the 2017 paper's pages (round 7) ----------------
# measured with the font the words are drawn in: round3_soft.py sets the ink tiers to Lora 600 (Lora-SemiBold.ttf), 70 px.
FONT = ROOT + 'assets/fonts/Lora-SemiBold.ttf'
def tw(text, size=70): return ImageFont.truetype(FONT, size).getlength(text)
REF = CAM_D
REFP = 6.0; FP = Fpx/REFP   # the page words are sized for the camera's reading distance in the room (5.6-6.0 m): 247 px per metre. Round 7 stills: read from 5 m the page filled the frame like a slide; from 6 m the sheet's edges, the desk and the lamp light stay in the frame
def ppt(px, py, dz): return [PX + px/FP, YT - py/FP, PL_Z + dz]
def ride(page, p):   # a point on a page follows the page when it lifts
    return [[x[0], r3(add(p, x[1]))] + x[2:] for x in POFF[page]] if len(POFF[page]) > 1 else r3(p)
def ppin(id, page, at_px, children, t_out, why, ref=REFP, t_in=None):
    dz = PAGES[page][0] + 0.005 if page != "base" else 0.01
    n = {"type": "pin", "id": id, "at3d": ride(page, ppt(at_px[0], at_px[1], dz)), "scaleWithDepth": ref, "out": {"at": t_out, "dur": "quick"}, "pinned": children,
         "why": why + " (written in ink on the paper's %s)" % ("first sheet, under the pages" if page == "base" else "page " + page[1] if page != "title" else "title page")}
    if t_in: n["in"] = {"at": t_in, "dur": "std", "preset": "fade"}
    return n
INK_A = "#6a2c00"   # the model's words: the token colour as a deep amber ink (at least 4.5:1 on the lamp-lit page)
WASH = "rgba(242,166,74,0.28)"
def wash(x_left, w, t_in, t_out=None, why="the model's word sits on a soft amber wash, like a highlighter: the token colour on paper"):
    g = {"type": "rect", "box": [round(x_left - 14, 1), -62, round(w + 28, 1), 84], "radius": 16, "fill": WASH, "shadow": ["rgba(242,166,74,0.35)", 18, 0],
         "in": {"at": t_in, "dur": "quick", "preset": "fade"}, "why": why}
    if t_out: g["out"] = t_out
    return g
def words_node(tier, words, wrap=1400, color=None):
    t = {"type": "text", "tier": tier, "at": [0, 0], "text": " ".join(w for w, _ in words), "words": [{"text": w, "t": round(tt, 3)} for w, tt in words], "wrap": wrap}
    if color: t["color"] = color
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
# L18: the paper's own title is read on its title page as it is named (the camera arrives in the room on 'Attention Is All You Need')
# S19: the hope, on page 1: an English sentence (understand) and the empty place where its French should be (translate)
kids.append(ppin("grail", "p1", (0, -300), [words_node("ink", typed("The cat sat on the mat.", s('hope', 'understand'), 0.09)),
  {"type": "text", "tier": "inkS", "at": [-10, 80], "text": "in French:", "style": {"align": "right"}, "in": {"at": "@hope.translate", "dur": "std", "preset": "fade"},
   "why": "the goal not yet reached, in the film's own sign for a missing word: the underlined blank (r7 review B6: 'in French: …' read as an unfilled placeholder)"},
  {"type": "rect", "box": [10, 90, 150, 6], "radius": 3, "fill": INK_A, "in": {"at": "@hope.translate+0.2", "dur": "std", "preset": "fade"},
   "why": "the blank where the French will go, the same amber underline as the blanks on pages 2 and 3"}],
  "@tryit.i", "S19: an English sentence (understand) and the empty place where its French should be (translate): the goal, not yet reached; the same sentence is translated in S23"))

# S22 and S29: attention, drawn on the page: one arc from the blank back to every earlier word, then an even stream of beads along
# every arc from the word to the blank, on one phase grid. An arc's width and its number of beads are that word's weight. The weights
# are an illustration chosen for each sentence's meaning, not measured from a model, and the page says so.
YS1 = 130                  # round 9: on page 1 the predict/look-back line sits under the hope (at -300), so the arcs (up to about 225 px over it) clear the hope's blank
YS = 90                    # sentence baseline, px below the writing line: the arcs rise above the words
def att_sentence(words, blank_w=170):
    lay, wl = layout(words); x0 = -(wl + tw(' ') + blank_w)/2
    return lay, wl, x0, x0 + wl + tw(' ') + blank_w/2
LIFT0 = 85                 # the arcs leave each word 85 px over its baseline (Lora's ascenders reach about 52 px), so no bead crosses a letter
ARC_Y = -LIFT0
ARC = {"lift": 40, "liftK": 0.15, "minWidth": 3, "maxWidth": 11, "color": "#9a4a10", "glow": 0, "strokeAlpha": 0.85,
       "beads": {"per": 5, "rate": 0.45, "size": 10.0, "grow": 6.0, "color": "#d9822a"}}
ARC_WHY = ("arc lift 40 px + 0.15 of its span: each arc stands clear of its neighbours; drawn in amber ink with no glow (ink on paper does not glow); "
           "beads are the film's honey tokens on paper (round 8, r7 review B1: at 3.5 px in the arc's own colour they read as ink dots; round 10, r9 review B1: at 6 px they were too small to carry the pause): 10 px, growing 6 px with weight, a brighter honey amber than the arc, so the eye sees tokens carried along each line; beads cross an arc in 2.2 s (0.45 a second), slower than reading, so they drift like a current rather than flick")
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
def note_nodes(x_center, t_in, t_out=None):
    # the weights are invented to show the idea (plan/facts.md), so the page says it is an illustration; two short lines under the
    # sentence (one line ran 1278 px, wider than the page)
    out = []
    for y, txt in ((120, "an illustration · a thicker line"), (180, "means that word counts more")):
        n = {"type": "text", "tier": "inkS", "at": [round(x_center, 1), y], "text": txt, "style": {"align": "center"}, "in": {"at": t_in, "dur": "std", "preset": "fade"},
             "why": "the weights are an illustration (plan/facts.md), so the page says so, in two short lines under the sentence"}
        if t_out: n["out"] = t_out
        out.append(n)
    return out
# L20 and L22 share page 2 and one sentence: 'Once upon a' and the next word the model writes ('time'), then, after the title page has
# come down for the team and gone up again, the same words wait for a next word and look back at each other
A_words = ["Once", "upon", "a", "time"]; A_wts = [3, 2, 1, 5]
layA, wlA, x0A, bA = att_sentence(A_words)
once, once_w = layout(["Once", "upon", "a"])
kids.append(ppin("once", "p1", (x0A, YS1), [
  {"type": "text", "tier": "inkL", "at": [0, 0], "text": "Once upon a", "words": [{"text": w, "t": round(s('predict', 'learn') + 0.16*i, 3)} for i, w in enumerate(["Once", "upon", "a"])], "wrap": 1400},
  wash(round(once_w + tw(' '), 1), tw('time'), round(s('predict', 'word'), 3)),
  {"type": "text", "tier": "inkL", "color": INK_A, "at": [round(once_w + tw(' '), 1), 0], "text": "time", "words": [{"text": "time", "t": round(s('predict', 'word'), 3)}], "wrap": 400}],
  "@lookback.Before+0.3", "S20: 'learn to predict the next word': a sentence a person began (dark ink) and the next word the model writes (amber ink), on 'next word', under the hope on the same page; the title page comes down over it for the team, and as it lifts again the line becomes the look-back sentence in place"))
kids.append(ppin("attA", "p1", (x0A, YS1), [
  {"type": "text", "tier": "inkL", "at": [0, 0], "text": "Once upon a time", "wrap": 1400, "in": {"at": "@lookback.Before", "dur": "std", "preset": "fade"}},
  {"type": "rect", "box": [round(bA - x0A - 85, 1), 14, 170, 8], "radius": 4, "fill": INK_A, "in": {"at": "@lookback.Before+0.3", "dur": "std", "preset": "fade"}},
  wash(round(bA - x0A - tw('there')/2, 1), tw('there'), round(s('lookback', 'most'), 3)),
  {"type": "text", "tier": "inkL", "color": INK_A, "at": [round(bA - x0A - tw('there')/2, 1), 0], "text": "there", "words": [{"text": "there", "t": round(s('lookback', 'most'), 3)}], "wrap": 400},
  arcs_node(layA, bA - x0A, A_wts, s('lookback', 'look'), s('lookback', 'mattered'),
            "S22: on 'look back' the blank looks back at every earlier word (the arcs are drawn from it); on 'mattered most' they part: 'time' and 'Once' carry the most"),
  *note_nodes((bA - x0A + 85)/2, "@lookback.mattered")],
  "@tryit.i-0.9", "S22: the same sentence, now whole, and the blank after it; arcs from each earlier word into the blank, widest from the words that matter most; it lifts away with its page on 'Try it'",
  t_in="@lookback.Before"))
# N29: I tied my boat at the -> dock; boat -> horse -> post (page 3)
B_words = ["I", "tied", "my", "boat", "at", "the"]; B_wts = [1, 3, 1, 9, 2, 1]
C_words = ["I", "tied", "my", "horse", "at", "the"]; C_wts = [1, 4, 1, 9, 2, 1]
layB, wlB, x0B, bB = att_sentence(B_words)
layC, wlC, x0C, bC = att_sentence(C_words)
xB = x0B
x0C = x0B; bC = x0B + wlC + tw(' ') + 170/2     # the horse sentence keeps the boat sentence's left edge: only the changed word moves
n29 = [s('tryit', 'i'), s('tryit', 'tied'), s('tryit', 'my'), s('tryit', 'boat'), s('tryit', 'at'), s('tryit', 'the')]
HB = "@horse.horse"; HC = "@horse.boat"
DX = round(tw('horse') - tw('boat'), 1)
left = {w: round(cx - wl/2, 1) for w, cx, wl in layB}
SLIDE = {"at": HC, "dur": "quick", "ease": "inout"}
kids.append(ppin("attB", "p3", (xB, YS), [
  wash(left["boat"], tw("boat"), "@dock.boat", {"at": HC, "dur": "quick", "preset": "fade"}, "'The word boat led you there': the attention colour gathers on 'boat' as it is said"),
  wash(left["boat"], tw("horse"), HB, None, "the new word takes the light as it is said"),
  wash(round(bB - xB - tw('dock')/2, 1), tw('dock'), round(s('dock', 'dock'), 3), {"at": s('horse', 'change'), "dur": "quick"}),
  wash(round(bC - x0C - tw('post')/2, 1), tw('post'), round(s('horse', 'post'), 3)),
  {"type": "text", "tier": "inkL", "at": [0, 0], "text": "I tied my", "words": [{"text": w, "t": round(t, 3)} for w, t in zip(B_words[:3], n29[:3])], "wrap": 1400,
   "why": "the words both sentences share stay put"},
  {"type": "text", "tier": "inkL", "at": [left["boat"], 0], "text": "boat", "words": [{"text": "boat", "t": round(n29[3], 3)}], "wrap": 400,
   "out": {"at": HC, "dur": "quick", "preset": "fade"}, "why": "the word the narration changes, leaving as it is named"},
  {"type": "text", "tier": "inkL", "at": [left["boat"], 0], "text": "horse", "wrap": 400,
   "in": {"at": HB, "dur": "quick", "preset": "fade"}, "why": "written in the same place as 'horse' is said"},
  {"type": "text", "tier": "inkL", "at": [left["at"], 0], "text": "at the", "words": [{"text": w, "t": round(t, 3)} for w, t in zip(B_words[4:], n29[4:])], "wrap": 400,
   "out": dict(SLIDE, preset="fade", to={"x": DX}), "why": "slides right by the extra width of 'horse'"},
  {"type": "text", "tier": "inkL", "at": [left["at"] + DX, 0], "text": "at the", "wrap": 400,
   "in": dict(SLIDE, preset="fade", **{"from": {"x": -DX}}), "why": "the same words, arriving where the outgoing copy goes"},
  {"type": "rect", "box": [round(bB - xB - 85, 1), 14, 170, 8], "radius": 4, "fill": INK_A,
   "in": {"at": "@tryit.the:end", "dur": "std", "preset": "fade"}, "out": dict(SLIDE, preset="fade", to={"x": DX}),
   "tracks": {"opacity": [[0, 1], ["@tryit.the:end+0.5", 1], ["@dock.You-0.45", 0.45, "inout"], ["@dock.You", 1, "inout"]]},
   "why": "the blank, sliding with 'at the'; in the pause it dims and returns once, like a cursor waiting for the viewer's answer"},
  {"type": "rect", "box": [round(bB - xB - 85 + DX, 1), 14, 170, 8], "radius": 4, "fill": INK_A,
   "in": dict(SLIDE, preset="fade", **{"from": {"x": -DX}}), "why": "the blank after the slide"},
  {"type": "text", "tier": "inkL", "color": INK_A, "at": [round(bB - xB - tw('dock')/2, 1), 0], "text": "dock", "words": [{"text": "dock", "t": round(s('dock', 'dock'), 3)}], "wrap": 400,
   "out": {"at": s('horse', 'change'), "dur": "quick"}},
  {"type": "text", "tier": "inkL", "color": INK_A, "at": [round(bC - x0C - tw('post')/2, 1), 0], "text": "post", "words": [{"text": "post", "t": round(s('horse', 'post'), 3)}], "wrap": 400},
  arcs_node(layB, bB - xB, B_wts, s('tryit', 'the') + 0.45, s('dock', 'boat'),
            "N29: in the pause after 'I tied my boat at the', while the viewer guesses, the blank looks back at every word (the arcs are drawn and honey tokens run along all of them evenly: round 9, r8 review B1, the pause read as a freeze); on 'boat' the arcs part and the widest runs from 'boat'",
            t_out={"at": HC, "dur": "quick", "preset": "fade"}),
  arcs_node(layC, bC - xB, C_wts, s('horse', 'horse'), s('horse', 'horse') + 0.01,
            "'Change boat to horse': the arcs are drawn again from the new blank; 'horse' is widest and 'tied' gains (one ties a horse to a post)",
            draw_dur=0.7),
  *note_nodes((bB - xB + 85)/2, "@dock.The")],
  "@tested.Tested", "S22: 'Try it': typed as it is read and 'dock' written as it is said; then 'change boat to horse': only that word changes, the rest of the line makes room, the arcs move with it, and 'post' is written; it lifts away with its page on 'Tested'"))
# N30: the same sentence as S19, now translated, on the sheet under the pages; the paper's two records, each under its line
EN, DE, FR = "The cat sat on the mat.", "Die Katze saß auf der Matte.", "Le chat était assis sur le tapis."
kids.append(ppin("trans", "base", (0, 0), [
  {"type": "text", "tier": "ink", "at": [0, -330], "text": EN, "in": {"at": "@tested.translation", "dur": "std", "preset": "fade"}},
  {"type": "text", "tier": "ink", "color": INK_A, "at": [0, -228], "text": DE, "words": [{"text": w, "t": round(s('tested', 'german') + 0.07*i, 3)} for i, w in enumerate(DE.split())], "wrap": 560,
   "why": "two lines ('Die Katze saß' / 'auf der Matte.', wrap 560 px): on one line (943 px) it nearly filled the page"},
  {"type": "text", "tier": "inkS", "at": [0, -48], "text": "translation score 28.4", "in": {"at": "@tested.records", "dur": "std", "preset": "fade"}},
  {"type": "text", "tier": "inkS", "at": [0, 4], "text": "a new record", "in": {"at": "@tested.records", "dur": "std", "preset": "fade"}},
  {"type": "text", "tier": "ink", "color": INK_A, "at": [0, 105], "text": FR, "words": [{"text": w, "t": round(s('tested', 'french') + 0.07*i, 3)} for i, w in enumerate(FR.split())], "wrap": 600,
   "why": "two lines ('Le chat était assis' / 'sur le tapis.', wrap 600 px)"},
  {"type": "text", "tier": "inkS", "at": [0, 262], "text": "translation score 41.8", "in": {"at": "@tested.records+0.25", "dur": "std", "preset": "fade"}},
  {"type": "text", "tier": "inkS", "at": [0, 314], "text": "a new single-model record", "in": {"at": "@tested.records+0.25", "dur": "std", "preset": "fade"}}],
  "@named.They-0.3", "S23: S19's sentence, now written in German and French (amber ink: the model writes them) as each is named; the paper's two scores in plain words, 'translation score' (arXiv 1706.03762 abstract: 28.4 BLEU English-German, 41.8 English-French single model) on 'set new records'; each score on two short lines under its sentence"))

# ---------------- attention motes ----------------
ATT_N = 144
# the Transformer: two towers (encoder and decoder), six layers each, the paper's base model (N = 6); the motes that did the attending become it.
# Round 15 (Hadi, Dec 19: the number and density of dots were not right in places; r14 frames 115-126 s: 1,200 jittered motes made each layer a
# fuzzy block, twelve dotted bricks that read as texture): each layer is now one clean row of 12 tokens, evenly spaced, no jitter, 144 in all,
# drawn larger (size 0.6), so the eye counts two towers of six layers, which is what the caption says
def towers(n):
    pts = []; per = n//12; wd, th, gap = 1.2, 0.28, 0.24
    for tower, cx in enumerate([STACK_C[0] - 0.8, STACK_C[0] + 0.8]):
        for layer in range(6):
            cy = STACK_C[1] - 2.5*(th + gap) + layer*(th + gap)
            for ix in range(per):
                pts.append([round(cx - wd/2 + wd*(ix + 0.5)/per, 3), round(cy, 3), round(STACK_C[2], 3)])
    return pts
TW = towers(ATT_N)
attn = {"id": "attn", "count": ATT_N, "color": "#f2a64a", "hot": "#ffcf7a", "size": 0.6, "streak": 0.05, "maxStreak": 0.6, "gain": 0.9, "t0": round(s('lookback', 'Before') - 1.0, 2),
  "near": [[0, [0.8, 1.6]]], "near_why": "the camera is 6-11 m away; only a mote that passes within 1.6 m of the lens fades",
  "start": {"kind": "ball", "center": r3([PX + 1.6, YT + 0.9, PL_Z + 0.1]), "radius": 0.6, "alpha": 0},
  "phases": [
    {"id": "tf", "at": "@named.Transformer", "mode": "form", "agents": [0, ATT_N], "shape": {"kind": "points", "points": TW, "center": STACK_C}, "order": {"by": "distance", "from": STACK_C},
     "stagger": 0.9, "arrive": 0.45, "sway": 0.02, "swayRate": 0.3, "alpha": 1, "fade": 0.6,
     "why": "S24 'the Transformer was born': motes leave the paper, where attention was drawn, and gather into it on the desk beside it (form: a stated fact), two towers of six layers, the paper's encoder and decoder"},
  ],
  "why": "The motes of the first Transformer: they leave the glass, where attention was drawn as arcs, and form the two towers (round 6: the sentence-scale streams are now arcs in the glass's plane)."}
attn['flock'] = river['flock']
world['populations'].append(attn)

# dust in the lamp's light: the room's ambient layer (motion-graphics-explainer s2: three motion layers in every shot). Points on a
# Halton grid (even, not random) in the beam right of the sheet, so no mote crosses a written word; each drifts slowly about its place.
def halton(i, b):
    f, r = 1.0, 0.0
    while i > 0: f /= b; r += f*(i % b); i //= b
    return r
DUST_N = 70
DUSTP = [[round(PX + 2.35 + 2.25*halton(i + 1, 2), 3), round(3.0 + 3.2*halton(i + 1, 3), 3), round(PL_Z + 0.5 + 2.5*halton(i + 1, 5), 3)] for i in range(DUST_N)]
dust = {"id": "dust", "count": DUST_N, "color": "#e9cfa4", "hot": "#f3dfbb", "size": 0.06, "streak": 0.0, "maxStreak": 0.05, "gain": 0.28, "t0": round(LT['begin']['start'], 2),
  "near": [[0, [0.6, 1.2]]], "start": {"kind": "ball", "center": r3([PX + 3.6, 5.2, PL_Z + 1.7]), "radius": 1.2, "alpha": 0},
  "phases": [{"id": "hang", "at": CUT3, "mode": "form", "agents": [0, DUST_N], "shape": {"kind": "points", "points": DUSTP, "center": r3([PX + 3.6, 5.2, PL_Z + 1.7])},
              "stagger": 0.0, "arrive": 2.0, "sway": 0.12, "swayRate": 0.08, "alpha": 1, "fade": 2.0,
              "why": "dust hanging in the lamp's beam, drifting 12 cm about its place at a slow rate: the room is alive while the words are read (it settles before the camera arrives)"},
             {"id": "settle", "at": "@inside:end", "mode": "form", "keep": True, "agents": {"phase": "hang"}, "shape": {"kind": "ball", "center": [0, 0, 0], "radius": 1}, "alpha": 0, "fade": 0.8,
              "why": "outside, the dust is not seen"}],
  "why": "the room's ambient life: faint dust in the lamp light over the desk, right of the paper (round 7 stills: 160 bright motes up to the ceiling read as snow; now 70, faint, only in the lit air under the lamp) (x from 2.35 m right of its centre: the words end 1.9 m right of it)"}
dust['flock'] = river['flock']
world['populations'].append(dust)

# the corpus: cream motes (text people wrote) stream into the Transformer from windows up and down the avenue on 'learn from vast collections of text'
CORP_N = 2400
csrc = []
for k in range(16):
    side = -1 if k % 2 else 1
    x = X17 - 150 + 300*((k*0.618) % 1.0)
    csrc.append([round(x, 1), round(8.0 + 9.0*((k*0.382) % 1.0), 1), side*20.5])
cpaths = []
for k, sp in enumerate(csrc):
    tgt = add(STACK_C, [(-1.5 if k % 2 else 1.5), 1.2 - 2.4*((k*0.618) % 1.0), 0.0])
    ent = [X17 + 0.8 + 2.0*((k*0.618) % 1.0), 6.6 + 1.0*((k*0.382) % 1.0), GLASS_Z - 0.3]   # in through the upper right of the 2017 window (golden-ratio spacing: even, not random)
    outp = [ent[0], ent[1] + 2.0, GLASS_Z + 6.0]
    mid = [(sp[0] + outp[0])/2, max(sp[1], outp[1]) + 10.0, (sp[2] + outp[2])/2]
    cpaths.append({"points": [r1(sp), r1(mid), r3(outp), r3(ent), r3(tgt)], "share": 1, "why": "a window on the avenue: text people wrote, carried in through the 2017 window to the model on the desk"})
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
world['fog']['density'] = world['fog']['density'] + [[CUT3, 0.0028, "hold"], ["@begin.seventeen", 0.0009, "sine"]]   # round 7: thick at the cut, thinning on the way down
world['fog']['density_why'] += ("; act 3 opens in haze (round 7, review B4: the misty aerial at the end of act 2, mean brightness 69, cut to a dark, sharp street, 55): "
  "at 210 m the same mauve haze as the 2.8 km aerial needs about 12 times the density (stills: 15 times brightened the cut from 69 to 79), so the cut keeps the light and the haze thins on the way down "
  "to the 2017 window, as if the past comes into focus; low over the avenue a light haze stays, so the far end of the river fades into the distance (depth)")
# ---------------- camera ----------------
cam = world['camera']; pos, tgt = cam['pos'], cam['target']
def key(lst, t, v, e=None, *extra): lst.append([t, r1(v) if max(abs(x) for x in v) > 50 else r3(v)] + ([e] if e else []) + list(extra))
def _proj(Pc, Tc, X):
    f = [Tc[i]-Pc[i] for i in range(3)]; n = math.sqrt(sum(a*a for a in f)); f = [a/n for a in f]
    r = [-f[2], 0.0, f[0]]; rn = math.sqrt(r[0]**2 + r[2]**2); r = [a/rn for a in r]
    u = [r[1]*f[2]-r[2]*f[1], r[2]*f[0]-r[0]*f[2], r[0]*f[1]-r[1]*f[0]]
    d = [X[i]-Pc[i] for i in range(3)]; z = sum(d[i]*f[i] for i in range(3))
    return 960 + Fpx*sum(d[i]*r[i] for i in range(3))/z, 540 - Fpx*sum(d[i]*u[i] for i in range(3))/z
def _aim(Pc, X, sx, sy):   # a look direction from Pc that puts X at screen (sx, sy), no roll
    d = [X[i]-Pc[i] for i in range(3)]; D = math.sqrt(sum(a*a for a in d))
    yaw = math.atan2(d[0], -d[2]); pit = math.asin(d[1]/D)
    for _ in range(40):
        Tc = [Pc[0] + math.sin(yaw)*math.cos(pit), Pc[1] + math.sin(pit), Pc[2] - math.cos(yaw)*math.cos(pit)]
        x, y = _proj(Pc, Tc, X); yaw += math.atan((x - sx)/Fpx)*0.8; pit -= math.atan((y - sy)/Fpx)*0.8
    return [Pc[0] + D*math.sin(yaw)*math.cos(pit), Pc[1] + D*math.sin(pit), Pc[2] - D*math.cos(yaw)*math.cos(pit)]
# S18: a cut on the paragraph break to high over the river near 2019, looking west along it to the 2017 building (the trail); one
# orbit-dolly about the paper's title (glide: even speed in its middle) comes down the trail, through the 2017 window and into the
# room, landing 7 m from the paper as 'Attention Is All You Need' ends, so the title is read on the page as it is named.
R3 = [XY(2018.8), 76.76, 7.9]
IN_T = [PX, PAPER[1] + 0.15, PL_Z + 7.0]
# round 7 (review B4: the act 2 aerial cut to an unrelated street): act 3's first frame puts the 2017 window's paper on the same
# screen point where act 2's last frame (2.8 km out, the whole city) has it, so the cut is a jump in toward one place, and the aim
# then slides the paper to the frame's centre on the descent's own glide (solved every 0.15 s, so it moves one way only)
_P2, _T2, _ = camsim.camera(world)
_t3 = camsim.resolve(CUT3)
# round 8 (r7 review B3: the eye was on act 2's last bright thing, the amber stream at 74% of the width, and after the cut the river line
# sat at 33%, so the cut read as a jump): the paper's building now takes the screen point where the eye already is, the stream's head as
# it enters the minds district in act 2's last frame (1421, 617, measured on the round 8 still at 71.58 s; it lies on the line to the
# sunflower centre, which projects to 1506, 616). The eye stays put through the cut, and the descent then slides the paper to the centre.
_sx, _sy = 1421.0, 617.0
# round 15 (r14 review B2: after the round 14 crane the aerial's stream comes down into the city at about (980, 890), and the street's river
# rises from the bottom at about (1176, 1005), so across the cut the stream jumped 10% of the width): the first street frame is aimed 196 px
# left and 115 px up of the round 8 point, so the river's near arc takes the aerial stream's foot; measured on the r15 stills at 71.55 and 71.70 s
_sx, _sy = _sx - 196.0, _sy - 115.0
# round 15 (r13 review B4: "the room is never established"; the page filled the frame for 36 s): the descent now lands just inside the
# window, 8.8 m from the paper (the page then spans 39% of the frame width), so the study is seen whole as the paper's title is read:
# the desk, the lamp, the books, the shelves and the window onto the old town (tools/blender/room2017.py); it drifts 0.3 m nearer
# while 'People had long hoped' begins, and glides in to the reading distance only as the hope is written on the page
IN_T = [PX, PAPER[1] + 0.25, PL_Z + 8.8]
key(pos, CUT3, R3, "hold"); key(tgt, CUT3, _aim(R3, PAPER, _sx, _sy), "hold")
key(pos, "@begin.Need:end", IN_T, "glide", "dolly", r3(PAPER))
_a, _b = camsim.resolve(CUT3), camsim.resolve("@begin.Need:end")
_Pd, _ = camsim.track([[_a, R3], [_b, IN_T, "glide", "dolly", PAPER]])
_N3 = int(round((_b - _a)/0.15))
for _i in range(1, _N3):
    _t = _a + (_b - _a)*_i/_N3; _e = camsim.EASE['glide'](_i/_N3)
    key(tgt, round(_t, 3), _aim(_Pd(_t, lambda _x: PAPER), PAPER, _sx + (960 - _sx)*_e, _sy + (540 - _sy)*_e), "linear")
key(tgt, "@begin.Need:end", PAPER, "linear")
key(pos, "@hope.hoped", add(IN_T, [0, 0, -0.3]), "sine"); key(tgt, "@hope.hoped", PAPER, "sine")
# reading the pages: one slow eased move per idea. Each page is read from 6.0 m with the writing line a little below the frame's centre,
# and the camera eases 0.3-0.4 m closer while the idea is said, so the frame is never frozen and the move ends as the idea does.
# round 8 (r7 review B1: 98-104 s read as a freeze; 0.4 m of push over 6 s is not seen): the camera reads each idea the way an eye reads
# a line, a slow 0.4 m truck from left to right (with the push) while the idea is said, and back to the left as the page turns,
# like the eye's return to the margin. Right is the film's 'later'; the page's words shift about 50 px each way, inside title-safe.
RD = 0.2
def PG(D, dx=0.0, dy=0.0): return [PX + dx, YT + 0.35 + dy, PL_Z + D]
def PGT(dx=0.0, dy=0.0): return [PX + dx, YT + 0.2 + dy, PL_Z]
# round 9 (r8 B1): page 1 gathers three ideas; the camera reads down it like an eye: up on the hope line (dy 1.0 m: the hope at -300 px sits at the frame's centre), then a slow crane down to the line under it as 'One way in' is said (dy 0.3: both lines in the frame)
HOPE_DY, P1_DY = 1.0, 0.3
PGt = PGT()   # the writing line a little below the frame's centre, the sheet's top edge near the frame's top
TT = [PX, PAPER[1] + 0.15, PL_Z + 6.6]
key(pos, "@hope.understand", PG(6.0, -RD, HOPE_DY), "sine"); key(tgt, "@hope.understand", PGT(-RD, HOPE_DY), "sine")
key(pos, "@hope:end", PG(5.6, RD, HOPE_DY), "sine"); key(tgt, "@hope:end", PGT(RD, HOPE_DY), "sine")
key(pos, "@predict.learn", PG(6.0, -RD, P1_DY), "sine"); key(tgt, "@predict.learn", PGT(-RD, P1_DY), "sine")   # down the page to the next line, back to its left margin
key(pos, "@predict.word:end", PG(5.6, RD, P1_DY), "sine"); key(tgt, "@predict.word:end", PGT(RD, P1_DY), "sine")
# round 12 (r11 review B4: Act 3 is one cream page at a time for 36 s and the room is never seen as a place): on 'A team at Google built a
# new design' the camera steps back to 9 m and a metre right, so the desk, the window over the street and the lamp (top right of the room
# render) frame the title page: the paper is seen lying in a room where people worked, then the camera returns to the writing line on 'Before'
TTW = [PX + 1.0, PAPER[1] + 0.35, PL_Z + 9.0]; TTWt = [PX + 1.0, PAPER[1] - 0.35, PL_Z]
key(pos, "@team.A+0.4", PG(5.6, RD, P1_DY), "sine"); key(tgt, "@team.A+0.4", PGT(RD, P1_DY), "sine")   # held until the title page has replaced the line page (r12 text check: the line page's words shrank under 63 px as they faded)
key(pos, "@team.design+0.5", TTW, "sine"); key(tgt, "@team.design+0.5", TTWt, "sine")              # up to the title as the title page comes back
key(pos, "@team:end", add(TTW, [-0.2, 0, -0.3]), "sine"); key(tgt, "@team:end", add(TTWt, [-0.2, 0, 0]), "sine")
key(pos, "@lookback.Before+0.6", PG(6.0, -RD, P1_DY), "sine"); key(tgt, "@lookback.Before+0.6", PGT(-RD, P1_DY), "sine")
key(pos, "@lookback.most:end", PG(5.6, RD, P1_DY), "sine"); key(tgt, "@lookback.most:end", PGT(RD, P1_DY), "sine")
# round 10 (r9 review B1: from 'Try it' to 'post' the camera crept 0.4 m sideways and the frame was near-still for 7 s): one slow
# orbit about the sentence, 12 degrees left of square to 12 degrees right, at the reading distance, so the words keep their size and
# stay square enough to read (cos 12 = 0.98) while the room behind the paper (the window, the lamp light, the street's bokeh) slides
# past: the viewer looks at the guess from the side of the desk as they make it. Sine-eased over 9.2 s (about 1.3 degrees a second).
def PGO(D, deg): a = math.radians(deg); c = PGT(0.0); return [c[0] + D*math.sin(a), c[1] + 0.15, c[2] + D*math.cos(a)]
# round 11 (r10 review B1: at 12 degrees each way the orbit did not show; the page filled 60% of the width and the frame read as frozen,
# 0.15 per frame): 26 degrees left of square to 16 right (42 degrees over 9.9 s, about 4 degrees a second at most), from 6.5 m in to 5.75 (r11 text check: at 6.0 the secondary caption fell to 47 px), so the
# sheet stands in the room and turns against the window and the street's lights behind it; at 26 degrees the words keep 90% of their width.
# It ends 16 degrees right so the return to square for 'Tested' (2 s) stays slow.
key(pos, "@tryit.i", PGO(6.5, -26.0), "sine"); key(tgt, "@tryit.i", PGT(0.0), "sine")
key(pos, "@dock.boat", PGO(6.25, -5.0), "sine"); key(tgt, "@dock.boat", PGT(0.0), "sine")
key(pos, "@horse.post:end", PGO(5.75, 16.0), "sine"); key(tgt, "@horse.post:end", PGT(0.0), "sine")
key(pos, "@tested.Tested+0.9", PG(6.0, -RD), "sine"); key(tgt, "@tested.Tested+0.9", PGT(-RD), "sine")
key(pos, "@tested:end", PG(5.6, RD), "sine"); key(tgt, "@tested:end", PGT(RD), "sine")
key(pos, "@named.They-0.2", PG(5.55, RD), "sine"); key(tgt, "@named.They-0.2", PGT(RD), "sine")
# S24: the camera steps back and to the right as the name is said, so the Transformer forming on the desk beside the paper shares the frame
ROOMW = [PX + 2.0, YT + 0.3, PL_Z + 8.0]; ROOMWt = [PX + 2.0, 4.0, PL_Z]   # aimed low enough that the desk under the towers and their label are in the frame
key(pos, "@named.learn", ROOMW, "sine"); key(tgt, "@named.learn", ROOMWt, "sine")
key(pos, "@inside.That", add(ROOMW, [0, 0, -0.3]), "sine"); key(tgt, "@inside.That", ROOMWt, "sine")
# S25: back out through the window to the street, 10 m from the glass, where the name of today's model is written on it
TWOp, TWOt = [X17 - 0.5, WIN_Y + 0.6, GLASS_Z + 10.0], [X17 - 0.2, WIN_Y - 0.3, GLASS_Z]
key(pos, "@inside:end", TWOp, "sine"); key(tgt, "@inside:end", TWOt, "sine")
key(pos, "@tee:end+0.9", add(TWOp, [0, 0, -0.5]), "sine"); key(tgt, "@tee:end+0.9", TWOt, "sine")
# S25 to S26 (round 7, review B4: the cut to act 4 jumped from the glass to a city seen from 260 m, with nothing on screen in both):
# once the glass words have left, one orbit-dolly about the window backs out and up across the avenue, ending looking north 28 degrees
# down (act 4's first angle), with the river running straight across the frame at y 664 px and the 2017 window at x 352 px: the
# same two places they hold in act 4's first frame, so the cut keeps the river and the building still and only the distance changes.
PB_T = "@tee:end+4.45"                 # 3.55 s: the move also turns about 35 degrees (level to 28 degrees down, and right to keep the window at x 352), so it takes 3.55 s to stay under 0.8 of its depth and 25 degrees per second
_el = math.radians(28); _f = [0.0, -math.sin(_el), -math.cos(_el)]
PB_p = [X17 + 20.0, RIVER_Y + 25*math.tan(math.radians(28 + math.degrees(math.atan(124/Fpx)))), 25.0]   # 25 m south of the river
PB_t = add(PB_p, mul(_f, 49.0))
key(pos, PB_T, PB_p, "glide", "dolly", r3(TWOt))
# the look during the move: a lookAt that eased straight from the window to the end view swung the window left to x 222 px and back to
# 356 (round 7 stills); instead the aim is solved every 0.15 s so the window slides one way only, from the centre to its end place,
# on the same glide as the move itself, and the look tilts down with it
_t0, _t1 = camsim.resolve("@tee:end+0.9"), camsim.resolve(PB_T)
_Pt, _ = camsim.track([[_t0, add(TWOp, [0, 0, -0.5])], [_t1, PB_p, "glide", "dolly", TWOt]])
_ex, _ey = _proj(PB_p, PB_t, TWOt)
_N = int(round((_t1 - _t0)/0.15))
for _i in range(1, _N + 1):
    _t = _t0 + (_t1 - _t0)*_i/_N; _e = camsim.EASE['glide'](_i/_N)
    key(tgt, round(_t, 3), _aim(_Pt(_t, lambda _x: TWOt), TWOt, 960 + (_ex - 960)*_e, 540 + (_ey - 540)*_e), "linear")
cam['why'] += (" Act 3: a cut on the paragraph break to high over the river near 2019, looking west along it to 2017 (the trail); one move comes down the trail, "
  "through the 2017 window and into the lamp-lit room, landing on the paper as its title is said (L18); each idea is read on its own page with one slow push, "
  "the title page coming back for the team (L21); it steps back so the Transformer forming on the desk shares the frame (L23), then backs out through the window to the street for the name (N32).")

# the trail leads back: one counter at the top of the frame counts from today (2026, where act 2 ended) to 2017 while the camera
# comes down the trail, keyed to the camera's distance from the paper on a log scale (the scale the descent itself moves on), so
# the count slows as the camera slows and reaches 2017 as 'twenty seventeen' is said (round 5 review: it began at 2019, the camera's place on the river, which the viewer had no way to know)
Pc, _ = camsim.track(pos)
t0c, t1c = camsim.resolve(CUT3), camsim.resolve("@begin.seventeen")   # 2017 is reached as the year is said
d0, d1 = dist(R3, PAPER), dist(Pc(t1c), PAPER)
def yr_d(t): return round(2017 + 9.0*max(0.0, math.log(max(dist(Pc(t), PAPER), d1)/d1))/math.log(d0/d1), 3)
yk = [[0, 2026], [CUT3, 2026, "hold"]] + [[round(t0c + (t1c - t0c)*i/16, 3), yr_d(t0c + (t1c - t0c)*i/16), "linear"] for i in range(1, 17)]
kids.append({"type": "counter", "id": "yearc", "tier": "title", "at": [960, 190], "format": {"style": "year"},
  "tracks": {"value": yk},
  "in": {"at": CUT3, "dur": "quick", "preset": "fade"}, "out": {"at": "@begin.seventeen+0.5", "dur": "quick"},
  "why": "S18: the trail leads back from today: the year counts down from 2026 to 2017 with the camera's descent to the 2017 window (sampled every sixteenth of the move)"})
# S24: 'Transformer' on the glass; S25: the T in ChatGPT
REF2 = 12.5   # the glass words of S24-S25 are sized for the camera's distance in that shot (TWOp, 12.5 m)
ct1, ct2 = tw("ChatGP", 104), tw("T", 104)
x0 = -(ct1 + ct2)/2
# 'Transformer' leaves as the sentence about today ends, so it is gone (quick, 0.5 s) before 'ChatGP' is written on "The":
# L21: the team's one idea: an amber wash over 'Attention' in the paper's title, like a highlighter, as 'attention' is said (title page)
_hl = plate_pt(810.2, 282, 0.065)    # 'Attention' in the title (Liberation Serif Bold 58 at px 692-928, 261-303 on the render)
_k = PM*FP                            # screen px per render px at the reading distance
kids.append({"type": "pin", "id": "attn_hl", "at3d": ride("title", _hl), "scaleWithDepth": REFP,
  "in": {"at": "@team.attention", "dur": "std", "preset": "fade"}, "out": {"at": "@lookback.Before", "dur": "quick"},
  "pinned": [{"type": "rect", "box": [round(-251*_k/2, 1), round(-62*_k/2, 1), round(251*_k, 1), round(62*_k, 1)], "radius": 24, "fill": WASH, "shadow": ["rgba(242,166,74,0.35)", 22, 0]}],
  "why": "L21: 'a new design around one idea, attention': the word in the paper's own title is marked in the token colour as it is said; it lifts away with the title page"})
# S24: the name, written in amber ink on the sheet under the pages as it is said (sized for the step back to 8 m)
kids.append(ppin("tfname", "base", (0, 0), [wash(round(-tw('Transformer')/2, 1), tw('Transformer'), round(s('named', 'transformer'), 3)),
  {"type": "text", "tier": "ink", "color": INK_A, "at": [0, 0], "text": "Transformer", "words": [{"text": "Transformer", "t": round(s('named', 'transformer'), 3)}], "wrap": 900}],
  "@inside.That+0.3", "S24: the model's name, as it is said, in amber ink (it is the token machine)", ref=8.0))
# S25: the T in ChatGPT, on the 2017 window's glass, seen from the street
REF2 = 10.0   # the camera is 10 m from the glass in this shot
def G(px, py, ref): f = Fpx/ref; return [round(X17 + px/f, 3), round(WIN_Y - py/f, 3), round(GLASS_Z + 0.1, 3)]
BACK = {"fill": "rgba(6,8,14,0.78)", "pad": [30, 16], "feather": 22}   # the room behind the glass is bright where the lamp falls
def gpin(id, at_px, children, t_out, why, ref):
    return {"type": "pin", "id": id, "at3d": G(at_px[0], at_px[1], ref), "scaleWithDepth": ref, "out": {"at": t_out, "dur": "quick"}, "pinned": children,
            "why": why + " (written on the 2017 window's glass)"}
ct1, ct2 = tw("ChatGP", 104), tw("T", 104)
x0 = -(ct1 + ct2)/2
kids.append(gpin("gpt", (x0, -40), [
  {"type": "text", "tier": "titleL", "at": [0, 0], "text": "ChatGP", "words": [{"text": "ChatGP", "t": round(s('tee', 'ChatGPT'), 3)}], "wrap": 1400, "backing": BACK},
  {"type": "text", "tier": "titleAmberL", "at": [round(ct1, 1), 0], "text": "T", "words": [{"text": "T", "t": round(s('tee', 't'), 3)}], "wrap": 300}],
  "@tee:end+0.9", "S25: 'the T in ChatGPT': the amber T is written first, as 'T' is said, and the rest of the name forms around it as 'ChatGPT' is said (round 6 review note 4: 'ChatGP' had appeared on 'The', before its word)", REF2))
g1 = "Generative Pre-trained"
kids.append(gpin("gptx", (0, 335), [   # under the window, on the dark wall: the window bottom is py +267 at 10 m, so no mote of the towers behind the glass crosses the words (r8 review B5)
  {"type": "text", "tier": "source", "at": [0, 0], "text": g1, "style": {"align": "center"}, "backing": BACK, "in": {"at": "@tee.stands", "dur": "std", "preset": "fade"}},
  {"type": "text", "tier": "amber", "at": [0, 85], "text": "Transformer", "style": {"align": "center"}, "backing": BACK, "in": {"at": "@tee.Transformer", "dur": "std", "preset": "fade"}}],
  "@tee:end+0.9", "S25: what GPT stands for; 'Transformer' in amber as it is said (round 7 stills: without a backing, both lines sat on the lit page behind the glass and were hard to read; r8 review B5: on the glass they sat over the towers' motes, so they now stand on the wall under the window, where nothing moves behind them)", REF2))
kids.append({"type": "pin", "id": "towers", "at3d": [STACK_C[0], round(STACK_C[1] - 1.8, 3), STACK_C[2]],   # 0.34 m under the towers' lowest layer, so no mote crosses the words
  "in": {"at": "@named.Transformer+1.0", "dur": "std", "preset": "fade"}, "out": {"at": "@inside.That", "dur": "quick"},
  "pinned": [{"type": "text", "tier": "inkS", "at": [0, 0], "text": "two stacks of six layers,", "style": {"align": "center"}},
             {"type": "text", "tier": "inkS", "at": [0, 56], "text": "as in the 2017 paper", "style": {"align": "center"}}],
  "why": "S24: says what the two towers are: the paper's encoder and decoder are each a stack of N = 6 identical layers (section 3.1), drawn as six layers of motes each; on the desk under the towers, in ink, once they have formed"})

# round 9: page 1's ink is drawn as an overlay, so it does not know when the title page lies on top of it; while the title page is
# down for 'A team at Google' (it falls from 'team.A' and is opaque within 0.35 s), page 1's lines fade with it and come back as it
# lifts on 'Before' (r9 stills: at 88.5 s the hope and the 'Once upon a time' line showed through the title page)
# the times come from the title page's own fall and lift (FLIP_D 6.4 m over FLIP_T 0.9 s, the compiler's inout ease): its lower edge
# passes the hope line at +0.36 s and the 'Once upon a' line at +0.46 s on the way down, and uncovers them at +0.46 to +0.57 s on the way up
COVER = [[0, 1], ["@team.A+0.25", 1], ["@team.A+0.45", 0, "in"], ["@lookback.Before+0.5", 0], ["@lookback.Before+0.8", 1, "out"]]
# round 13 (r12 review B6): the falling page's lower edge reaches the hope line at +0.35 s (frame 87.60 in the r12 strip at 30 fps), and with
# the 'in' ease the hope was still about half visible there, so for 4 frames the cat line sat on top of the sliding title page. The hope now
# fades over +0.10 to +0.30 s with a symmetric ease, so it is gone a frame before the edge arrives; page 1's lower lines keep COVER
COVER_TOP = [[0, 1], ["@team.A+0.10", 1], ["@team.A+0.30", 0, "inout"], ["@lookback.Before+0.62", 0], ["@lookback.Before+0.88", 1, "out"]]
for _n in kids:
    if _n.get("id") in ("grail", "once", "attA"):
        # the hope sits highest on the page, so the lifting page uncovers it last (r9 stills: at +0.53 s its lower edge still crossed the hope line)
        _n["tracks"] = dict(_n.get("tracks", {}), opacity=(COVER_TOP if _n["id"] == "grail" else COVER))
        _n["cover_why"] = "hidden while the title page lies on page 1 (see COVER)"

a3 = {"type": "group", "id": "a3", "chapter": "Origin", "time": ["@minds:end", "@tee:end+4.45"], "children": kids,
  "why": "Act 3 words: the year markers, then what is written on the 2017 window's glass (cream: people's text; amber: what the model writes)."}
json.dump(world, open(ROOT + 'units/world.json', 'w'), indent=1)
json.dump(a3, open(ROOT + 'units/a3.json', 'w'), indent=1, ensure_ascii=False)
print('T0', T0, 'river paths', len(rpaths0), 'x0A', round(x0A), 'bA', round(bA))