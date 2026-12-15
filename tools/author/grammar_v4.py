# Authoring aid (not part of the film): writes the film's visual grammar into video.json (and scratch.video.json), with a reason for
# every rule, and checks the unit files against it. Run last, after round3_soft.py. Any rule a node breaks is printed and written to
# qa/grammar-check.json; the cut is not delivered while that list is not empty.
import json, re, math
ROOT = '/home/claude/q4/wt/'
cues = json.load(open(ROOT + 'cues.json'))
def nrm(w): return re.sub(r'[^a-z0-9]', '', str(w).lower())
LINES = {L['id']: L for L in cues['lines']}
def resolve(ref):
    if isinstance(ref, (int, float)): return float(ref)
    m = re.match(r'^@([A-Za-z][A-Za-z0-9]*)(?:\.([^#:+\-]+)(?:#(\d+))?)?(?::(start|end))?([+\-][\d.]+)?$', ref)
    if not m: raise ValueError(ref)
    L = LINES[m.group(1)]; off = L['place']['at'] - L['words'][0]['s']; add = float(m.group(5) or 0)
    if not m.group(2):
        return (L['place']['at'] if m.group(4) != 'end' else off + L['words'][-1]['e']) + add
    k = int(m.group(3) or 1)
    for w in L['words']:
        if nrm(w['w']) == nrm(m.group(2)):
            k -= 1
            if k == 0: return off + (w['e'] if m.group(4) == 'end' else w['s']) + add
    raise KeyError(ref)

GRAMMAR = {
 "why": "Hadi (Dec 14): no choice in the film may be random; each is made once, here, with its reason, and every node follows it. tools/author/grammar_v4.py checks the units against these rules.",
 "space": {
   "time_axis": "west is the past and east is the present: on screen, earlier is left and later is right whenever the camera shows time (the past swarm in S5, the river of years, the series line in S26)",
   "why": "one rule for time, so the viewer never has to relearn which way the story runs",
   "places": {"sky over the east district": "where tokens are counted (acts 1 and 4): the amount of the month, seen as a swarm over the city whose language it is",
              "the hero street's four windows": "where tokens work (act 2): each window is one small job, seen from the street the way you would see people at work",
              "the 2017 window and room": "where it began (act 3): a lamp-lit room with the paper on the desk",
              "the river along the avenue": "time: one thread out of the 2017 window, joined by later windows, running east to today"}},
 "characters": {
   "token": {"look": "one round, soft honey mote; a word tile (honey, dark brown serif) only when the film reads a token as text", "colour": "#e8ad63",
             "why": "one recurring character; the same size at the same depth in every shot, so a count of motes is a count of tokens"},
   "people's text": {"look": "the same mote in cream", "colour": "#ead2a6", "rule": "it rises from the city's windows (people write it), never falls from the sky",
                     "why": "the comparison between people's text and the month only works if the two are the same kind of thing in two colours"},
   "the industrial past": {"look": "muted cold blue windows in the old west district", "colour": "#a4b8de",
                           "why": "the one other colour: the physical-power era the narration compares tokens to"}},
 "motion": {
   "flock": "an amount at rest: a swarm that holds together and turns slowly (topological neighbours, wide turns). Used for every amount (the month, people's text, May 2024).",
   "form": "an amount made into a shape so it can be compared or read: a number, a row of word tiles, a cube. Motes arrive nearest-first and settle with a small living sway.",
   "stream": "tokens at work: motes in lanes that run from where they come from to where they are used (sky to window, earlier word to later word, west to east). A stream never wanders and a flock never runs in lanes.",
   "why": "Hadi (Dec 14, 18:48): a swarm must not move like a stream, nor a stream like a swarm. Each mode has one meaning, so the motion itself tells the viewer what the tokens are doing.",
   "camera": "orbit-dollies with sine easing: the distance changes geometrically so the scene grows or shrinks at an even rate, and no move crosses more than about 0.8 of its depth per second or turns faster than 25 deg/s; it holds still while words are read and moves only between ideas, starting on the word that ends one idea and landing on the word that needs the new view. Each act is one continuous shot; acts are joined by a soft cut matched on a shared element: into act 2 on 'a small job', as the streams that began to fall on 'So where does it all go?' fall into the new frame; into acts 3 and 4 on the paragraph break, on the river; into the closing question on the one token. A cut, because each change of place is hundreds of metres and could not be made softly in the time between ideas",
   "text": "words appear when they are spoken, rising 14 px with a short blur; they leave before the next idea's words arrive"},
 "type": {
   "spoken or written words": "a warm serif (Lora), cream, for anything a person says or writes; amber for what the tokens give back",
   "labels and sources": "IBM Plex Sans, smaller and lighter, for dates, sources and the end card",
   "why": "the series writes words as printed serif (Section Zero); numbers and labels stay quiet so the words lead"},
 "timing": {"rule": "every entrance is tied to a spoken word (an @line.word cue), never to a clock time, so a new voice take retimes the whole film",
            "why": "the voice carries the film; pictures arrive with the words that name them"},
 "structure": [
   {"act": 1, "lines": ["hook", "token", "google", "growth", "howmuch", "tenfold", "again"], "place": "sky over the east district",
    "idea": "the fact: the month's count, what a token is, how fast it grew and how big it is next to all text people have written",
    "link": "the month's cube drains from its lowest layer into the street below: the amount goes to work"},
   {"act": 2, "lines": ["where", "search", "voice", "lang", "power", "stream", "minds"], "place": "the hero street's four windows, then the whole city at dusk",
    "idea": "what it means: each token is part of a small job, and together they become a general kind of power, as electricity did",
    "link": "the camera rises over the whole city, then glides down the river of years to the 2017 window"},
   {"act": 3, "lines": ["begin", "hope", "predict", "team", "lookback", "tryit", "dock", "horse", "tested", "named", "inside", "tee"], "place": "the 2017 room",
    "idea": "how it started: the attention paper, shown on the viewer's own guess (boat to dock, horse to post)",
    "link": "the Transformer is born and the river starts again from it; the camera steps back out of the window"},
   {"act": 4, "lines": ["series", "along", "simple", "question"], "place": "above the river, then the sky where the film began",
    "idea": "the invitation: what the series will follow, and the question the next film (Section Zero) answers",
    "link": "one token again, alone, in the first shot's framing: the film ends where it began, as a word becoming numbers"}]}

v_paths = ['video.json', 'scratch.video.json']
for vf in v_paths:
    v = json.load(open(ROOT + vf))
    v['grammar'] = GRAMMAR
    v['style']['idea'] = ("Token light at dusk. A token is a small, soft honey mote, the film's one recurring character. It lives over a city at the blue hour "
      "(humanity, whose language it is); every amount in the film is a count of these motes at one physical scale. People's text is cream; "
      "the industrial past is a muted cold blue. Nothing else gets a colour.")
    v.pop('beats', None)   # the old beat sheet (round 2 lines) is replaced by grammar.structure, which names the v4 lines
    json.dump(v, open(ROOT + vf, 'w'), indent=1, ensure_ascii=False)

# ---------------- checks ----------------
issues = []
world = json.load(open(ROOT + 'units/world.json'))
PAL = {"#e8ad63", "#ead2a6", "#f2a64a", "#a4b8de"}
for p in world['populations']:
    if not p.get('why'): issues.append("population %s has no why" % p['id'])
    for ph in p.get('phases', []):
        if not ph.get('why'): issues.append("phase %s.%s has no why" % (p['id'], ph['id']))
        if ph['mode'] not in ('flock', 'form', 'stream'): issues.append("phase %s.%s mode %s is not in the grammar" % (p['id'], ph['id'], ph['mode']))
    if p.get('color') not in PAL: issues.append("population %s colour %s is not in the palette" % (p['id'], p.get('color')))
# camera keys must run forward in time (two keys out of order make the camera jump)
for track in ('pos', 'target'):
    ts = [resolve(k[0]) for k in world['camera'][track]]
    for a, b, k in zip(ts, ts[1:], world['camera'][track][1:]):
        if b < a - 1e-6: issues.append("camera %s key %s (%.2f s) comes before the key above it (%.2f s)" % (track, k[0], b, a))
# camera speed as the viewer feels it: sampled along the eased path, the speed divided by the distance to what the camera looks at
# (1.0/s means the scene's own depth is crossed in one second) and the turn rate of the view in degrees per second.
import sys; sys.path.insert(0, ROOT + 'tools/author'); import camsim    # the same sampler as the engine (eases, orbit-dolly, fixed pivot)
P, Tg, tsP = camsim.camera(world)
fast = []; dt = 1/30; t = 0.0; seg = None; worst = {}
def view(t): p = P(t); q = Tg(t); d = [q[i]-p[i] for i in range(3)]; L = math.sqrt(sum(x*x for x in d)); return p, [x/L for x in d], L
cuts = [camsim.resolve(k[0]) for k in world['camera']['pos'] if len(k) > 2 and k[2] == 'hold']   # declared cuts: not a move
while t < json.load(open(ROOT + 'video.json'))['duration'] - dt:
    if any(t - 1e-6 <= c < t + dt + 1e-6 for c in cuts): t += dt; continue
    p0, f0, L0 = view(t); p1, f1, L1 = view(t + dt)
    rel = math.dist(p0, p1)/dt/max(1.0, L0); turn = math.degrees(math.acos(max(-1, min(1, sum(f0[i]*f1[i] for i in range(3))))))/dt
    k = max([x for x in tsP if x <= t] or [0])
    w = worst.setdefault(k, [0, 0, 0]); 
    if rel > w[0]: w[0], w[2] = rel, t
    w[1] = max(w[1], turn); t += dt
for k, (rel, turn, tt) in sorted(worst.items()):
    if rel > 0.8 or turn > 25: fast.append("from %.2f s: %.2f/s of its depth, turning %.0f deg/s (worst at %.2f s)" % (k, rel, turn, tt))
# words: every entrance tied to a spoken word, and every node has a reason
def walk(n, unit, parent_why=False):
    if isinstance(n, dict):
        t = n.get('type')
        if t in ('text', 'pin', 'counter', 'group') and not n.get('why') and not parent_why: issues.append("%s: %s %s has no why" % (unit, t, n.get('id', '?')))
        i = n.get('in')
        if isinstance(i, dict) and t in ('text', 'pin', 'counter') and not (isinstance(i.get('at'), str) and i['at'].startswith('@')):
            if not n.get('words'): issues.append("%s: %s %s enters at a clock time (%s), not on a spoken word" % (unit, t, n.get('id', '?'), i.get('at')))
        for k in ('in', 'out'):
            if isinstance(n.get(k), dict) and isinstance(n[k].get('at'), str):
                try: resolve(n[k]['at'])
                except Exception as e: issues.append("%s: %s %s cue %s does not resolve" % (unit, t, n.get('id', '?'), n[k]['at']))
        for c in n.get('children', []): walk(c, unit, bool(n.get('why')) and t == 'pin')
        for c in n.get('pinned', []): walk(c, unit, True)
for u in ['a1', 'a2', 'a3', 'a4']:
    walk(json.load(open(ROOT + 'units/%s.json' % u)), u)
json.dump({"issues": issues, "fast_camera": fast}, open(ROOT + 'qa/grammar-check.json', 'w'), indent=1)
print('grammar written;', len(issues), 'issues;', len(fast), 'fast camera moves')
for x in issues[:40]: print('  ', x)
for x in fast: print('  fast:', x)
