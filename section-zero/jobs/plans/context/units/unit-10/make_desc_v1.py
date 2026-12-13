#!/usr/bin/env python3
"""Unit 10 desc_v1.json: per panel (one per locked beat) the locked spoken words + estimated time + what moves.
Times are ESTIMATES (no audio yet): syllables/5.1 per line (house band 4.8-5.4) + 0.6 s gaps; silent beats B087 4 s,
B091.5 2 s, B094.2 2 s (TRANSCRIPT_LOCKED.md). Unit clock starts at 0; film position set by TX-U10-LOCK row 11762.
All visuals are NEW VISUAL (not yet in film): real 3D Blender renders from v1work/ (seeded data, Hermite bends)."""
import json, re, os
H = os.path.dirname(os.path.abspath(__file__))
L = open(os.path.join(H, 'TRANSCRIPT_LOCKED.md')).read().split('\n')
rows = {}
for i, l in enumerate(L, 1):
    if l.startswith('| B0'):
        p = [x.strip() for x in l.split('|')]; rows[p[1]] = dict(text=p[2], vis=p[3], line=i)
def syl(t):
    t = t.lower().replace('twelve thousand', 'twelve thousand'); n = 0
    for w in re.findall(r"[a-z']+", t):
        w2 = re.sub(r"(es|ed|e)$", "", w) if len(w) > 3 else w
        n += max(1, len(re.findall(r'[aeiouy]+', w2)))
    return n
SIL = {'B087': 4.0, 'B091.5': 2.0, 'B094.2': 2.0}
t = 0.0; beats = {}
for b, r in rows.items():
    if r['text'].startswith('(silent'):
        d = SIL[b]; beats[b] = dict(r, t0=round(t, 1), t1=round(t + d, 1), syl=0); t += d + 0.3
    else:
        s = syl(r['text']); d = s / 5.1; beats[b] = dict(r, t0=round(t, 1), t1=round(t + d, 1), syl=s); t += d + 0.6
MOVES = {
 'B087': 'Opens where Unit 9 ended, back in English: the 13 anchor directions of our concept space from one glowing origin (nature green, things people make gold, how we describe blue, things people do pink). No sphere build, no explosion. Boatness brightens to white-gold, thicker than the rest.',
 'B087.1': 'Camera moves in on boatness: the other twelve dim and slip to the edges; the boatness tube and cone fill the frame.',
 'B087.2': 'Closer still, from a new side: boatness alone in bright white-gold, the rest faint behind it (the made-up word, planted in Unit 5).',
 'B087.3': 'The addition, in 3D: the gold boat arrow from the origin, the small teal ness arrow added at its tip, and the white boatness arrow from the origin to the end of ness. Boat, plus ness.',
 'B087.4': 'Two glowing token blocks, boat (gold) and ness (teal), with a small plus between them; the concept directions faint behind. (Spoken recall of the Quadrillions video; no extra on-screen label.)',
 'B090': 'Camera drops onto the boat direction itself, riding just above it toward home; the tiny teal ness arrow rides alongside at the boat tip, perpendicular to the line. Other families are far away.',
 'B090.1': 'The ride (~4 s): along the boat line toward the first halo ahead; the soft gold halo is the inventions family origin. The line will bend there.',
 'B091': 'Arrive at halo 1: the inventions phantom origin glows; the boat line bends into it, joining the shared stem; sibling invention directions appear around it in 3D.',
 'B091.1': 'The house direction joins with its own tiny ness arrow (houseness), coming into the same origin from another side.',
 'B091.2': 'At the bent origin the two tiny ness arrows (boatness, houseness) meet: one combined ness arrow stands at the inventions origin, pointing the same way.',
 'B091.3': 'Ride the inventions stem toward halo 2 ahead (the ideas family origin), the combined ness arrow behind us.',
 'B091.4': 'At halo 2, the new, useful and clever directions join, each with its own tiny ness arrow (newness, usefulness, cleverness).',
 'B091.5': 'Silent ~2 s: the arrows combine at origin 2; one bigger ness arrow stands at the ideas origin; the inventions stem and its ness arrow arrive.',
 'B094': 'Near the center, the skyscraper view: the camera is low, looking up as the ness arrows grow fast into tall teal columns, all pointing one way: ness itself.',
 'B094.3': 'Side view of the whole ride: every ness arrow (boat, house, new, useful, clever, and the two combined ones at the origins) stands parallel. One direction. Hold, then the pull back begins.',
 'B094.2': 'Silent ~2 s: slow pull back from the center begins; the ideas and inventions branch comes into view with a couple of neighbouring families.',
 'B088': 'Stepping back: the whole route we rode appears behind us, highlighted white-gold from the center through ideas and inventions out to boat.',
 'B088.1': 'Same route from the far end: the boat direction highlighted end to end, every other family dimmed.',
 'B088.2': 'The global origin glows brighter; copies of it drift outward along each family stem (moving the origin).',
 'B088.3': 'Phantom origins sit at every family on the path and beyond: small glowing spheres at the nodes where the arrows bend (like the boat and house local spaces we built).',
 'B088.4': 'Close on one phantom origin (inventions): its seven directions spread apart into a 3D ball, each bending away near the origin by the Hermite equation, so small differences become easy to see.',
 'B088.5': 'Full view with every direction lit: the on-screen counter reads 50 (the 50 leaf directions drawn in this picture; nine glowing origins).',
 'B088.6': 'The boat direction lit through every phantom origin it passes; a thin dashed white straight line from the center to the boat tip hints that in twelve thousand dimensions it is one straight direction.',
 'B088.7': 'The full tree-like view settles: the token space. The parallel ness arrows on boat, house, new, useful and clever are re-highlighted.',
 'B094.1': 'Hold on the full token-space view from a new angle (Unit 11 opens on this view).',
}
out = []
for k, (b, v) in enumerate(beats.items(), 1):
    out.append(dict(panel=k, beat=b, balloons=[] if v['syl'] == 0 else [v['text']], balloon_text=[] if v['syl'] == 0 else [v['text']],
                    t0=v['t0'], t1=v['t1'], frame_t=round((v['t0'] + v['t1']) / 2, 1), img=f'p{k:02d}.jpg', visual='new',
                    moves='NEW VISUAL (not yet in film): ' + MOVES[b], src=f"units/unit-10/TRANSCRIPT_LOCKED.md:{v['line']}", note=''))
json.dump(dict(version='v1', clock='unit clock, estimated from syllables (no audio yet)', total_est_s=round(t, 1), panels=out,
               beats={k: dict(text=v['text'], t0=v['t0'], t1=v['t1'], syl=v['syl'], line=v['line']) for k, v in beats.items()}),
          open(os.path.join(H, 'desc_v1.json'), 'w'), indent=1, ensure_ascii=False)
print('total est', round(t, 1), 's;', len(out), 'panels')
