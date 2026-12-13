#!/usr/bin/env python3
"""Unit 3 desc v1: balloons = TRANSCRIPT_LOCKED.md exact text; spoken times = ASR word times (faster-whisper small.en)
on the STAGING mix (u03-measure scene = staging root+fragments b001-040 blob-exact, mixed voice), groundtruth/words.json.
B035 audio still old wording (Where could we show that difference.../Its size or its history...): times from the old
take's matching sentence spans; B035a has NO audio (slot proposed). frame_t = panel moment rendered by capture2."""
import json, re, os
H = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(os.path.join(H, 'groundtruth', 'words.json')))
norm = lambda s: re.sub(r"[^a-z0-9']", '', s.lower().replace('’', "'"))
toks = [norm(w['w']) for w in W]
P = [  # beat, balloons, note, (anchor phrase for timing if differs from text)
 ('B021', ["You guessed it right."], 'hinge-in (Unit 2 last line)', None),
 ('B021', ["You can add one more number to every word."], '', None),
 ('B021', ["With two numbers, we can now place every word at a point on a plane."], '', None),
 ('B022', ["Think about the galleon.", "On our line, we had a place for it among the larger boats."], '', None),
 ('B022', ["Where could we move it to show its history?"], '', None),
 ('B023', ["Let's use the space above the line for boats whose designs go back a long way,", "and the space below for more recent designs."], '', None),
 ('B024', ["What about a yacht?", "Picture one with a modern design, about as big as the galleon."], '', None),
 ('B024', ["Where would it go?"], '', None),
 ('B025', ["And where would you put a runabout?", "It's a small motorboat, so it belongs on the modern side with the yacht, over toward the smaller boats."], '', None),
 ('B026', ["On the line, we could arrange these boats by size.", "On the plane, we can see how they compare both size and history."], '', None),
 ('B027', ["Now draw an arrow from the center to each word."], '', None),
 ('B027', ["Unlike a single number, two numbers start to point in a direction."], '', None),
 ('B027', ["And a direction fits words and their meanings better than a single value."], '', None),
 ('B028', ["Think about a canoe and a kayak.", "Both are small boats with long histories."], '', None),
 ('B028', ["Which way would their arrows point?"], '', None),
 ('B029', ["They point almost the same way.", "Now look at the yacht."], '', None),
 ('B029', ["It's larger, and its design is more recent.", "Its arrow points a different way."], '', "Its larger and its design is more recent Its arrow points a different way"),
 ('B030', ["With one number, we could only say bigger or smaller."], '', None),
 ('B030', ["With a direction, we can see that the canoe and kayak are alike in more than one way:", "in size and in history."], '', None),
 ('B031', ["Let's add a few more vessel words."], '', None),
 ('B032', ["The canoe and kayak pointed almost the same way.", "Their direction gave us a clue to their meaning."], '', None),
 ('B032', ["Now look at the canoe and the hovercraft.", "Their arrows point almost opposite ways."], '', None),
 ('B032', ["Yet both are boats."], '', None),
 ('B033', ["Let's keep that picture for later."], '', None),
 ('B033', ["Now, back to the tray.", "Can you spot another pair whose arrows point in similar directions?"], '', None),
 ('B034', ["Look at houseboat and speedboat.", "Their arrows point almost the same way."], '', None),
 ('B034', ["Which one would you expect to move faster?"], '', None),
 ('B035', ["They're similar in size and history, but the speedboat is faster.", "Where could that show on this map?"], 'AUDIO OWED (old take: "Where could we show that difference on this map?")', "They're similar in size and history but the speedboat is faster Where could we show that difference on this map"),
 ('B035', ["Slide the speedboat across the tray.", "Its size or history changes."], 'AUDIO OWED (old take: "Its size or its history changes.")', "Slide the speedboat across the tray Its size or its history changes"),
 ('B035a', ["So speed needs its own direction, perpendicular to both.", "Can you find it?"], 'NEW BEAT, NO AUDIO YET (row 9221); motion PROPOSED', None),
 ('B036', ["You guessed it again."], 'hinge-out (last line of Unit 3)', None),
]
pos = 0
def find(phrase):
    global pos
    q = [norm(x) for x in phrase.split() if norm(x)]
    for i in range(pos, len(toks) - len(q) + 1):
        if toks[i:i + len(q)] == q: pos = i + len(q); return W[i]['t0'], W[i + len(q) - 1]['t1']
    raise SystemExit(f'not found: {phrase}')
out = []
for i, (b, pcs, note, anchor) in enumerate(P, 1):
    if b == 'B035a': t0, t1 = 249.9, 252.9   # proposed slot (needs +3.0 s gap before "You guessed it again." once the take lands)
    else: t0, t1 = find(anchor or ' '.join(pcs))
    ft = round(t1 - 0.25, 2) if b != 'B035a' else 249.7
    if i == 1: ft = round(t1 - 0.2, 2)
    out.append(dict(panel=i, beat=b, text=' '.join(pcs), balloons=pcs, balloon_text=pcs, words=len(' '.join(pcs).split()),
                    t0=round(t0, 2), t1=round(t1, 2), frame_t=ft, frame=round(ft * 30), note=note, keepout=[], moves=''))

# v1 split (balloon space): P9 and P10 carry 27/23 words and the screen changes between their sentences, so each becomes
# two panels at the real moments: 9a/10a = first sentence (own frame), 9/10 = second sentence (existing frame).
spl = []
for p in out:
    if p['panel'] in (9, 10):
        q = [norm(x) for x in p['balloons'][0].split()]
        pos = 0
        a0, a1 = find(p['balloons'][0]) if False else (None, None)
        # first-sentence span from ASR
        for k in range(len(toks) - len(q) + 1):
            if toks[k:k + len(q)] == q and W[k]['t0'] >= p['t0'] - 0.05: a0, a1 = W[k]['t0'], W[k + len(q) - 1]['t1']; break
        fa = round(a1 - 0.25, 2)
        spl.append(dict(p, panel=f"{p['panel']}a", img=f"p{p['panel']:02d}a.jpg", text=p['balloons'][0], balloons=[p['balloons'][0]],
                        balloon_text=[p['balloons'][0]], words=len(q), t0=round(a0, 2), t1=round(a1, 2), frame_t=fa, frame=round(fa * 30)))
        b = p['balloons'][1]
        spl.append(dict(p, text=b, balloons=[b], balloon_text=[b], words=len(b.split()), t0=round(next(w['t0'] for w in W if w['t0'] > a1), 2)))
    else: spl.append(p)
out = spl
assert all(len(x.split()) <= 20 for p in out for x in p['balloons']) and all(len(p['balloons']) <= 2 for p in out)
assert all(p['words'] <= 30 for p in out)
clips = {'B021':(123.31,130.9),'B022':(131.015,138.115),'B023':(138.715,146.01),'B024':(146.365,151.975),'B025':(152.275,160.25),
 'B026':(160.36,167.325),'B027':(167.781,177.991),'B028':(179.22,185.8),'B029':(186.227,195.058),'B030':(195.967,204.594),
 'B031':(205.738,207.891),'B032':(208.69,220.815),'B033':(221.035,229.176),'B034':(229.908,236.958),'B035':(237.353,249.818),
 'B035a':(249.9,252.9),'B036':(250.268,251.2)}   # staging audio[] screen windows; B033 = b033-01+02+033b; B035a proposed; B036 = s1 only
T = {}
for l in open(os.path.join(H, 'TRANSCRIPT_LOCKED.md')):
    m = re.match(r'(B\d{3}a?)(s1)?\s+(.*)', l.strip())
    if m: T[m.group(1)] = m.group(3).strip()
beats = {b: dict(t0=a, t1=z, win=[a, z], text=T[b]) for b, (a, z) in clips.items()}
beats['B021']['text'] = '(You guessed it right.) ' + T['B021']
mv = os.path.join(H, 'moves_v1.json')
if os.path.exists(mv):
    M = json.load(open(mv))
    for p in out:
        m = M.get(str(p['panel']), {}); p['moves'] = m.get('moves', ''); p['keepout'] = m.get('keepout', [])
        if 'band' in m: p['band'] = m['band']
json.dump(dict(version='v1', panels=out, beats=beats), open(os.path.join(H, 'desc_v1.json'), 'w'), indent=1)
print(len(out), 'panels'); print(','.join(str(p['frame']) for p in out))
for p in out: print(p['panel'], p['beat'], p['t0'], p['t1'], p['frame_t'])
