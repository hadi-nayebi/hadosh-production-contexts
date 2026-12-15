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
X17, X26 = -300.0, 700.0
def XY(year): return X17 + (year - 2017)*(X26 - X17)/9.0
RIVER_Y = 9.0
R = [950, 340, -250]                     # the month's roost: where the film's first token was
C2 = add(R, [-150, -40, 230])
OPEN = add(R, mul(sub(C2, R), 0.15))     # the film's first camera position, 42 m from the first token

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
A4t = [-200.0, RIVER_Y, -40.0]
A4p = [A4t[0], RIVER_Y + 260*math.sin(EL), A4t[2] + 260*math.cos(EL)]
def dist(a, b): return math.sqrt(sum((a[i]-b[i])**2 for i in range(3)))
CUT4 = "@tee:end+0.6"
key(pos, CUT4, A4p, "hold"); key(tgt, CUT4, A4t, "hold")
key(pos, "@series.predicting", SIDEp, "sine", "dolly"); key(tgt, "@series.predicting", SIDEt, "sine")
key(pos, "@along:end", add(SIDEp, mul(sub(SIDEp, SIDEt), 0.03)), "sine"); key(tgt, "@along:end", SIDEt, "sine")   # held while the words are read: only a 3% breath outward, so nothing leaves the frame
# S28-S29: the bookend. A cut in the pause after 'alongside it' back to the sky over the east district where the film began, 130 m from
# the one token left there, on the same line of sight as the opening frame; the camera comes in to the opening's 42 m framing over
# 'And we'll begin with a question that sounds simple', so the film ends where it began, as the next film's question is asked.
CUT5 = "@along:end+0.3"
u0 = mul(sub(OPEN, R), 1/dist(OPEN, R))
key(pos, CUT5, add(R, mul(u0, 130)), "hold"); key(tgt, CUT5, R, "hold")
key(pos, "@question.how", OPEN, "sine", "dolly"); key(tgt, "@question.how", R, "sine")
END = round(s('question', 'meaning', end=True) + 6.0, 1)
key(pos, END, add(OPEN, mul(sub(R, OPEN), 0.25)), "sine", "dolly"); key(tgt, END, R, "sine")
cam['why'] += (" Act 4: a cut to over the river just east of 2017, seen from the south side of the avenue; it pulls out until the river runs across the frame from 2017 (left) to today (right) while the series' "
  "stages are named along it; then a cut back to the sky where the film began, 130 m from one token, and it comes in to the opening's 42 m framing as the next film's question is asked.")

# ---------------- light ----------------
win = world['city']['windows']
win['gain'] = win['gain'] + [["@along.live", 0.45], ["@along:end+0.6", 0.8, "inout"]]
win['gain_why'] += "; act 4: the city's rooms brighten on 'how to live alongside it': the people the film is for"

riv = next(p for p in world['populations'] if p['id'] == 'river')
riv['gain'] = riv['gain'] + [["@series.In", 0.4], ["@series.predicting", 0.8, "inout"], ["@along:end", 0.8], ["@question.how", 0.4, "inout"]]
riv['gain_why'] += "; act 4: seen from 1.2 km it is drawn twice as bright while it stands for the series' time line, then quietens for the last question"

# ---------------- the last token ----------------
last = {"id": "last", "count": 1, "color": "#f2a64a", "hot": "#ffcf7a", "size": 0.8, "streak": 0.12, "maxStreak": 5, "gain": 0.65,
  "why": "the film's first token again: one amber mote, alone, where the film began",
  "start": {"kind": "ball", "center": R, "radius": 0.1, "alpha": 0}, "t0": round(s('simple', 'And') - 1.0, 2),
  "flock": next(p for p in world['populations'] if p['id'] == 'amber')['flock'],
  "phases": [{"id": "park", "at": round(s('simple', 'And') - 1.0, 2), "mode": "form", "agents": [0, 1], "shape": {"kind": "points", "points": [R]}, "alpha": 0, "fade": 0.1, "arrive": 1.0, "sway": 0.25,
              "why": "the token waits, unseen, exactly where it will appear: it is never carried off by the start swirl, so it fades in still instead of flying back as a streak"},
             {"id": "p", "at": "@simple.begin", "mode": "form", "agents": [0, 1], "shape": {"kind": "points", "points": [R]}, "alpha": 1, "fade": 1.2, "arrive": 1.0, "sway": 0.25, "size": 6,
              "why": "S28: from 'begin' (so it is there by 'a question that sounds simple'; round 5 review: starting on 'question' left the sky empty for a second) one token is there again, drawn as large as in the opening frame (6 times a mote), so the film ends where it began"}]}
world['populations'] = [p for p in world['populations'] if p['id'] != 'last'] + [last]
json.dump(world, open(ROOT + 'units/world.json', 'w'), indent=1)

# ---------------- act 4 words ----------------
def pin(id, p3, tier, txt, t_in, t_out, why):
    return {"type": "pin", "id": id, "at3d": r2(p3), "in": {"at": t_in, "dur": "std", "preset": "rise"}, "out": {"at": t_out, "dur": "std"},
            "pinned": [{"type": "text", "tier": tier, "at": [0, 0], "text": txt, "style": {"align": "center"}, "backing": "rgba(6,8,14,0.6)"}], "why": why}
# the five stages, each over the river near the year it became common, said in order; alternate heights so neighbours never overlap
STAGES = [("st1", "predicting a word", "predicting", 2018.4, "the first GPT (June 2018) was trained only to predict the next word"),
          ("st2", "writing", "writing", 2019.6, "GPT-2 (February 2019) and GPT-3 (2020) wrote whole passages"),
          ("st3", "conversation", "conversation", 2022.9, "ChatGPT (November 2022) made it a conversation"),
          ("st4", "using tools", "using", 2023.8, "function calling and plugins (2023) let models use tools"),
          ("st5", "agents doing whole jobs", "agents", 2025.0, "agents that carry out whole tasks became common in 2025")]
# the stages and the river's two ends leave as the narration turns from the series' history to what the viewer will learn ("Along the
# way"), so each idea has the frame to itself: held to the end of that sentence, six labels stood beside the three new lines
# (round 5 review, 133-137 s). 'agents doing whole jobs' is still on screen 2.3 s.
STAGES_OUT = "@along.Along+0.3"
kids = []
for i, (id, txt, word, yr, why) in enumerate(STAGES):
    p = pin(id, [XY(yr), RIVER_Y, 0.0], "amber" if id == "st5" else "must", txt, "@series.%s" % word, STAGES_OUT,
            "S26: '%s', anchored on the river near the year it became common (%s). The river is the film's time line, 111 m per year; "
            "each stage's words stand one row (85 px, more than a line of type) higher than the one before, so the line of words climbs as the ability grew" % (txt, why))
    p['pinned'][0]['at'] = [0, -(50 + 85*i)]
    p['pinned'].insert(0, {"type": "rect", "box": [-8, -8, 16, 16], "radius": 8, "fill": "#e9bb7f",
                            "why": "a small honey dot on the river marks the stage's year; the words stand straight above it (no stem, so no line crosses other words)"})
    kids.append(p)
def screen(id, tier, x, y, txt, t_in, t_out, why, align="left"):
    return {"type": "text", "id": id, "tier": tier, "at": [x, y], "text": txt, "style": {"align": align}, "in": {"at": t_in, "dur": "std", "preset": "rise"}, "out": {"at": t_out, "dur": "std"}, "why": why}
for id, yr, txt in [("y17", 2017, "2017"), ("y26", 2026, "today")]:
    kids.append({"type": "pin", "id": id, "at3d": [XY(yr), RIVER_Y, 0.0], "in": {"at": "@series.predicting", "dur": "std", "preset": "fade"}, "out": {"at": STAGES_OUT, "dur": "std"},
                 "pinned": [{"type": "text", "tier": "source", "at": [0, 70], "text": txt, "style": {"align": "center"}, "backing": "rgba(6,8,14,0.6)"}],
                 "why": "the two ends of the river, under it: where the stages are placed means a year, so the line says which way time runs"})
kids += [
  screen("al1", "mustL", 150, 140, "how it works", "@along.how", "@simple.And", "S27: what the series gives the viewer, each part as it is said, upper left (the river and its stages fill the lower frame)"),
  screen("al2", "mustL", 150, 225, "how to use it well", "@along.how#2", "@simple.And", "S27: the second part, under the first"),
  screen("al3", "mustL", 150, 310, "how to live alongside it", "@along.how#3", "@simple.And", "S27: the third part, under the second"),
]
Q = "How could a computer turn a word into numbers, and still keep its meaning?"
qw = Q.split(); spoken = [w['w'] for w in LT['question']['words']]
assert [nrm(w) for w in qw] == [nrm(w) for w in spoken], (qw, spoken)
qt = [round(LT['question']['at'] - LT['question']['s0'] + w['s'], 3) for w in LT['question']['words']]
kids.append({"type": "text", "id": "q", "tier": "titleL", "at": [960, 175], "text": Q, "words": [{"text": w, "t": t} for w, t in zip(qw, qt)], "wrap": 1500, "style": {"align": "center"},
             "in": {"at": "@question.how", "dur": "std", "preset": "rise"}, "out": {"at": END - 0.4, "dur": "slow"},
             "why": "S29: the next film's question, each word as it is spoken, top centre above the token: it is the one thing left in the frame"})
kids.append({"type": "pin", "id": "lastword", "at3d": {"pop": "last", "phase": "p", "k": 0}, "in": {"at": "@question.word", "dur": "std", "preset": "fade"}, "out": {"at": END - 0.4, "dur": "slow"},
  "pinned": [{"type": "rect", "box": [-105, -46, 210, 92], "radius": 14, "fill": "#f2a64a"}, {"type": "text", "tier": "tile", "at": [0, 23], "text": "word"},
             {"type": "text", "tier": "amber", "at": [0, 170], "text": "[ 0.21, −1.30, 0.84, … ]", "in": {"at": "@question.numbers", "dur": "slow", "preset": "rise"}}],
  "why": "S29: the token becomes a word on 'a word', and under it a row of numbers appears on 'into numbers': the question the next film answers, shown, not answered (the numbers are illustrative)"})
kids.append({"type": "text", "id": "next", "tier": "source", "at": [960, 975], "text": "Next · Chapter 0: How would you turn a word into numbers?",
             "in": {"at": "@question.meaning:end+1.2", "dur": "slow", "preset": "rise"}, "out": {"at": END - 0.4, "dur": "slow"},
             "why": "the invitation: the title of the series' next film (Section Zero, Chapter 0), which starts from this question"})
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
