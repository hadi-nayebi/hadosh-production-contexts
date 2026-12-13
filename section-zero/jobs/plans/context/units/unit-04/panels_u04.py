#!/usr/bin/env python3
"""Unit 4 panel list v1: balloons = TRANSCRIPT_LOCKED.md exact text; spoken span = ASR words (groundtruth/words.json,
staging mix). For the 3 lines changed at lock (B036 s2, B038 s2-3, B044 s2) the staging take still says the OLD words:
span = the old take's matching sentence (anchor). frame_t = end of span - 0.25 s (Unit 3 method). Writes panels_v1.json."""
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
P = [  # beat, balloons, note, anchor (old-take words when audio owed)
 ('B036', ["You guessed it again."], 'hinge-in (Unit 3 last line)', None),
 ('B036', ["We need a third number, pointing straight up from the tray."], 'AUDIO OWED: staging take says "We need a third number, and its direction, straight up from the tray, perpendicular to the last two."', "We need a third number and its direction straight up from the tray perpendicular to the last two"),
 ('B037', ["Let this grid mark a reference speed."], '', None),
 ('B037', ["The speedboat points above it.", "The slower houseboat points below."], '', "The speed boat points above it the slower houseboat points below"),
 ('B038', ["Watch the speedboat rise."], '', "Watch the speed boat rise"),
 ('B038', ["Its mark on the tray stays put.", "Speed changes without touching size or history."], 'AUDIO OWED: staging take says "Its mark stays put. Speed can change on its own because its axis is perpendicular to both directions on the tray."', "Its mark stays put Speed can change on its own because its axis is perpendicular to both directions on the tray"),
 ('B039', ["What would our map look like if we gave every vessel a number for speed?"], '', None),
 ('B040', ["Let's keep a picture of this pattern, too."], '', None),
 ('B041', ["Which two arrows still point almost the same way?"], '', None),
 ('B042', ["Look at the houseboat and the cutter."], '', None),
 ('B043', ["This cutter patrols the coast."], '', None),
 ('B043', ["On our map, it comes close to the houseboat in size, history, and speed."], '', None),
 ('B044', ["But the houseboat was designed to be a home.", "Where does that purpose show up?"], 'AUDIO OWED: staging take says "Where does that show up?"', "But the houseboat was designed to be a home Where does that show up"),
 ('B045', ["Move it this way, and its size changes.", "This way changes its history."], '', "Move it this way and its size changes This way changes its history"),
 ('B045', ["Lift it, and its speed changes."], '', None),
 ('B046', ["To give purpose a direction of its own, we'd need a fourth number."], '', None),
 ('B047', ["Where could its arrow go?", "There's no direction left in this room that's perpendicular to all three."], '', "Where could its arrow go There's no direction left in this room that's perpendicular to all three"),
 ('B048', ["Let's step inside the computer and look at our map another way."], 'hinge-out (Unit 4 ends; Unit 5 opens on "Remember this photograph?")', None),
]
out, last = [], 249
for k, (b, bl, note, anc) in enumerate(P, 1):
    t0, t1 = span(anc or ' '.join(bl), last); last = t0
    out.append({'panel': k, 'beat': b, 'balloons': bl, 'balloon_text': bl, 'note': note, 't0': t0, 't1': t1,
                'frame_t': round(t1 - 0.25, 2), 'frame': round((t1 - 0.25) * 30), 'audio_owed': note.startswith('AUDIO OWED')})
json.dump(out, open(os.path.join(H, 'panels_v1.json'), 'w'), indent=1)
for p in out: print(p['panel'], p['beat'], p['t0'], p['t1'], p['frame_t'], p['frame'])
print(','.join(str(p['frame']) for p in out))
