#!/usr/bin/env python3
"""Unit 6 panel list v1 (Unit 5 method). Balloons = TRANSCRIPT_LOCKED.md exact text (Hadi 23:53). Spoken span = ASR words on the
staging Ravi takes (groundtruth/words.json, screen clock = clip start + word time). Staging takes match the locked text word for
word in every beat except B060 (old line "Here we can choose a different view, group the boats by purpose, and similar directions
now mean similar uses." -> AUDIO OWED, row 10372) and new B059.1 (no take, no slot). frame_t = chosen moment inside the span
(after the cue the line names). Writes panels_v1.json."""
import json, re, os
H = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(os.path.join(H, 'groundtruth', 'words.json')))
norm = lambda s: re.sub(r"[^a-z0-9']", '', s.lower().replace('’', "'"))
toks = [norm(w['w']) for w in W]
def span(phrase, after=0):
    p = [norm(x) for x in phrase.replace('-', ' ').split() if norm(x)]
    for i in range(len(toks)):
        if W[i]['t0'] >= after and toks[i:i + len(p)] == p: return W[i]['t0'], W[i + len(p) - 1]['t1']
    raise SystemExit('no match: ' + phrase)
OW = 'AUDIO OWED (row 10372): staging take says "{}"'
NEW = 'NEW (no take, no slot on staging): {}'
# beat, balloons, note, anchor words (None = balloons are the take), frame_t, status
P = [
 ('B057', ["Our workshop map had a limit."], '', None, 371.4, 'built'),
 ('B057', ["The houseboat and the cutter came close on size, age, and speed."], '', None, 375.1, 'built'),
 ('B058', ["One was designed to be a home."], '', None, 377.4, 'built'),
 ('B058', ["The other was built to patrol."], '', None, 379.1, 'built'),
 ('B058', ["Where could we put that difference on our three axes?"], '', None, 382.0, 'built'),
 ('B059', ["We could describe these boats with many more properties."], '', None, 385.4, 'built'),
 ('B059', ["We chose three because we can picture three dimensions at once."], '', None, 388.8, 'built'),
 ('B059.1', ["So let's choose a different three."], NEW.format('slot machine (dials roll ~2 s through other properties) is NOT BUILT; picture = staging B060 start, axes fading under the old "different view" take'), None, 390.8, 'not built'),
 ('B060', ["Try price, how much a boat can carry, and the time people spend on board."], OW.format('Here we can choose a different view, group the boats by purpose,'), 'Here we can choose a different view group the boats by purpose', 392.0, 'built'),
 ('B060', ["Together, they turn boats with similar uses toward similar directions."], OW.format('and similar directions now mean similar uses.'), 'and similar directions now mean similar uses', 395.3, 'built'),
 ('B061', ["Some boats carry goods."], '', None, 397.4, 'built'),
 ('B061', ["Others are built for sport or patrol."], '', None, 399.6, 'built'),
 ('B061', ["A cruise ship and a houseboat both make room for people to stay aboard."], '', None, 402.9, 'built'),
 ('B062', ["Look at the houseboat.", "That little step from the tip of boatness sets it apart."], '', None, 408.2, 'built'),
 ('B062', ["Where does that direction come from?"], '', None, 410.3, 'built'),
 ('B063', ["Let's take a copy of that little step back to the common origin."], '', None, 414.6, 'skeleton'),
 ('B063', ["As the copy grows, it still points the same way."], '', None, 418.0, 'skeleton'),
 ('B064', ["That step points toward the idea of a house."], '', None, 421.4, 'built'),
 ('B064', ["It is part of what makes the houseboat a boat you can live on."], '', None, 425.2, 'built'),
 ('B065', ["As we draw closer, the house arrow resolves into a cluster."], '', None, 429.9, 'skeleton'),
 ('B065', ["The direction we followed was its average."], '', None, 432.5, 'skeleton'),
]
out, last = [], 369.8
for k, (b, bl, note, anc, ft, st) in enumerate(P, 1):
    if note.startswith('NEW'): t0 = t1 = None
    else: t0, t1 = span(anc or ' '.join(bl), last); last = t0
    out.append({'panel': k, 'beat': b, 'balloons': bl, 'balloon_text': bl, 'note': note, 't0': t0, 't1': t1, 'status': st,
                'frame_t': ft, 'frame': round(ft * 30), 'audio_owed': note.startswith('AUDIO OWED') or note.startswith('NEW'),
                'words': sum(len(x.split()) for x in bl)})
json.dump(out, open(os.path.join(H, 'panels_v1.json'), 'w'), indent=1)
for p in out: print(p['panel'], p['beat'], p['t0'], p['t1'], p['frame_t'], p['frame'], p['status'])
