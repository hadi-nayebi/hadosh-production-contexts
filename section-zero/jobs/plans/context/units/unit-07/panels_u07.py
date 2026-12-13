#!/usr/bin/env python3
"""Unit 7 panel list v1. Balloons = TRANSCRIPT_LOCKED.md narration column, exact text (Hadi 2026-12-13 01:00), split only at
sentence ends (<=2 balloons, <=20 words per balloon). Every staging take says the OLD (pre-lock) line, and the staging film
still has the old order (B072 before B073-B075a, B076/B077 after them; no B067-rewrite/B068.1 slot) -> AUDIO OWED on all 13 beats
(staging row 10628 TX-U07-LOCK). Clock: the locked order has no slots on staging yet, so each beat gets a PROPOSED slot on the
screen clock: start 433.12 s (B066 start on staging, Unit 6 ends there) + speech at 5.0 syl/s (vowel-group syllable estimate,
house pace band 4.8-5.4) + 0.25 s lead + 0.25 s tail, beats back to back. The staging window of the old take (where one exists)
is kept beside it (stg_win). frame_t = the staging frame used (film panels) or the proposed moment (NEW VISUAL panels).
Writes panels_v1.json."""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__))
T0 = 433.118249
LOCK = [  # beat, narration (exact, TRANSCRIPT_LOCKED.md), staging window of the old take (screen s) or None
 ('B066', "At the tip of the house arrow, we have a local map again. Just like the boats, homes spread out by floor area and age.", (433.118249, 439.789749)),
 ('B067', "A timber cabin and a stone cottage land close together. Same size, same age. What would tell them apart?", (439.789749, 444.964353)),
 ('B068', "Give each home a third number: what it's built from. Wood, brick, or stone changes its price and how long it lasts.", (444.964353, 448.712624)),
 ('B068.1', "Now the cabin and the cottage pull apart. And homes built from the same material start to point together.", None),
 ('B071', "Pulling back from the house local space, the arrows draw together into the shared direction for house.", (448.712624, 454.691667)),
 ('B076', "But the differences we saw up close don't vanish. Each material leaves a small step of its own: a direction for wood, for brick, for stone.", (485.308719, 492.027719)),
 ('B073', "The boat map left steps too. The houseboat's step pointed toward house. The cutter's points toward patrol, and the others toward sport and transport.", (462.426854, 469.184354)),
 ('B075.1', "So inside one category, smaller directions sort things into kinds.", (479.776219, 485.308719)),
 ('B072', "From here, boats and houses trace back to one origin.", (454.691667, 462.426854)),
 ('B078', "Size, age, and speed join them, each with a direction of its own.", (498.617719, 504.887719)),
 ('B081', "Now the directions regroup. Wood and stone come from nature. Boats, houses, and bricks are things people make. Size, age, and speed are how we describe them.", (525.102719, 530.870552)),
 ('B082', "Patrol, sport, and transport gather too. They're things people do.", (530.870552, 536.494386)),
 ('B079', "Together, these directions make our concept space. And there's room for many more.", (504.887719, 512.217719)),
]
def syl(w):
    w = re.sub(r"[^a-z]", '', w.lower())
    if not w: return 0
    n = len(re.findall(r'[aeiouy]+', w))
    if w.endswith('e') and not w.endswith(('le', 'ee')) and n > 1: n -= 1
    return max(1, n)
sents = lambda s: re.findall(r'[^.?!]+[.?!]', s)
# panel plan: beat -> list of panels, each = list of sentence indexes (<=2 balloons)
SPLIT = {'B066': [[0], [1]], 'B067': [[0, 1], [2]], 'B068': [[0], [1]], 'B068.1': [[0], [1]], 'B071': [[0]], 'B076': [[0], [1]],
         'B073': [[0, 1], [2]], 'B075.1': [[0]], 'B072': [[0]], 'B078': [[0]], 'B081': [[0, 1], [2, 3]], 'B082': [[0, 1]], 'B079': [[0, 1]]}
# film panels: staging frame (screen s) whose picture matches the locked visual note; everything else = NEW VISUAL
FILM = {1: 435.6, 2: 438.9, 6: 448.4}
beats, t, out, k = {}, T0, [], 0
for b, text, win in LOCK:
    S = [x.strip() for x in sents(text)]
    assert ' '.join(S) == text, b
    sy = sum(syl(w) for w in text.split()); sp = round(sy / 5.0, 2)
    a, z = round(t, 2), round(t + sp + 0.5, 2); t = z
    beats[b] = {'text': text, 'syll': sy, 'speech_s': sp, 'slot': [a, z], 'stg_win': list(win) if win else None}
    # sentence times inside the slot, proportional to syllables
    cur = a + 0.25; st = []
    for s in S:
        d = sum(syl(w) for w in s.split()) / 5.0; st.append((round(cur, 2), round(cur + d, 2))); cur += d
    for grp in SPLIT[b]:
        k += 1; bl = [S[i] for i in grp]
        assert len(bl) <= 2 and all(len(x.split()) <= 20 for x in bl)
        p0, p1 = st[grp[0]][0], st[grp[-1]][1]
        film = k in FILM
        out.append({'panel': k, 'beat': b, 'balloons': bl, 'balloon_text': bl, 't0': p0, 't1': p1,
                    'frame_t': FILM.get(k, round((p0 + p1) / 2, 1)), 'film_frame_t': FILM.get(k),
                    'status': 'built' if film else 'new visual', 'audio_owed': True,
                    'words': sum(len(x.split()) for x in bl), 'note': ''})
chk = ' '.join(' '.join(p['balloons']) for p in out); full = ' '.join(x[1] for x in LOCK)
assert chk == full, 'every locked word exactly once'
json.dump(out, open(os.path.join(H, 'panels_v1.json'), 'w'), indent=1)
json.dump(beats, open(os.path.join(H, 'clock_v1.json'), 'w'), indent=1)
for p in out: print(p['panel'], p['beat'], p['t0'], p['t1'], p['status'], p['words'], p['balloons'])
print('unit end', round(t, 2), 'speech words', len(full.split()))
