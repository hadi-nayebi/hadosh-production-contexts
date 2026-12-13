#!/usr/bin/env python3
"""Unit 5 panel list v1 (copied from unit-04/panels_u04.py). Balloons = TRANSCRIPT_LOCKED.md exact text (Hadi 22:25).
Spoken span = ASR words (groundtruth/words.json, staging mix 312-372 s). Staging still plays the PRE-LOCK takes for most
lines: span = the old take's matching words (anchor), panel tagged AUDIO OWED (row 9946). New beats B049.1/B052.1/B053.1 and
the new B055 sentences have NO take and NO slot on staging: they get a PROPOSED slot (where the locked order puts them) and
their frame is taken from the staging moment that shows that idea, or flagged NOT BUILT. frame_t = end of span - 0.25 s
(Unit 3/4 method) unless 'ft' overrides. Writes panels_v1.json."""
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
OW = 'AUDIO OWED: staging take says "{}"'
NEW = 'NEW (no take, no slot on staging): {}'
# beat, balloons, note, anchor words (old take) or None (= balloons are the take), ft override, status
P = [
 ('B048', ["Let's step inside the computer and look at our map another way."], 'hinge-in (Unit 4 last line; mix starts 312.0 s, mid-line)', 'the computer and look at our map another way', None, 'built'),
 ('B049', ["Remember this photograph?"], '', None, None, 'skeleton'),
 ('B049', ["We gave each boat word two numbers, one for size and one for history."], OW.format('We gave each boat word two numbers. One for size, one for history.'), 'We gave each boat word two numbers one for size one for history', None, 'skeleton'),
 ('B049', ["Together they gave each word a direction."], OW.format('Together, they gave the word a direction.'), 'Together they gave the word a direction', None, 'skeleton'),
 ('B049.1', [], NEW.format('silent beat, arrows lift out of the photograph in the picture only; proposed slot right after B049 (staging gap 322.1-323.4 s)'), None, 322.9, 'not built'),
 ('B050', ["Then we gave speed its own axis."], '', None, None, 'skeleton'),
 ('B050', ["That third number lifted some arrows above the plane and sent others below it."], '', None, None, 'skeleton'),
 ('B051', ["Here, each boat sits at the tip of its arrow."], OW.format('Those three properties help us tell boats apart,'), 'Those three properties help us tell boats apart', None, 'skeleton'),
 ('B051', ["Size, history, and speed show how one differs from the next.", "But what makes them all boats?"], OW.format('so where in these directions is the part they all have in common?'), 'so where in these directions is the part they all have in common', None, 'skeleton'),
 ('B052', ["What they share needs one more direction, perpendicular to all three."], OW.format('Look at the tips, keep them where they are,'), 'Look at the tips keep them where they are', 337.2, 'built'),
 ('B052', ["In the workshop there was no room for it.", "In here, there is."], OW.format('and move the shared starting point farther back.'), 'and move the shared starting point farther back', 338.3, 'built'),
 ('B052.1', ["Look closer."], NEW.format('reveal opens; ~3 s slow hold. Picture = the staging B052 recede (tips fixed, origin moves back), which is what B052.1 narrates'), None, 339.0, 'built (at B052 time)'),
 ('B052.1', ["Keep the tips where they are, and follow the arrows back."], NEW.format('picture = staging B052 recede'), None, 339.8, 'built (at B052 time)'),
 ('B052.1', ["They don't start here.", "Their origin is much, much farther away."], NEW.format('picture = staging B052 recede end'), None, 340.8, 'built (at B052 time)'),
 ('B053', ["From the side, most of each arrow runs together."], OW.format('We still have the same arrows. From the side, their tips spread out a little, but most of each arrow runs the same way.'), 'From the side their tips spread out a little but most of each arrow runs the same way', None, 'skeleton'),
 ('B053.1', ["There are two ways to draw these arrows.", "As straight lines from the distant origin."], NEW.format('picture of straight lines from the distant origin exists only in the staging B054 side view (borrowed frame)'), None, 349.0, 'borrowed (B054)'),
 ('B053.1', ["Or curving in toward a local origin, the one every three-dimensional view needs, where they differ only at their tips."], NEW.format('curves into a local origin are NOT BUILT anywhere on staging'), None, 349.0, 'not built'),
 ('B053.1', ["We'll stay with the straight lines, and bring the local view back when we need it."], NEW.format('back to the straight side view (staging B054 picture)'), None, 349.6, 'borrowed (B054)'),
 ('B054', ["On the tray, those tips looked far apart, as if each boat pointed its own way."], OW.format('On the workshop tile, those arrowheads looked far apart.'), 'On the workshop tile those arrowheads looked far apart', None, 'built'),
 ('B054', ["They've been pointing the same way all along."], OW.format('From here, we can see how closely they travel together.'), 'From here we can see how closely they travel together', None, 'built'),
 ('B055', ["This middle arrow is their average."], '', None, None, 'skeleton'),
 ('B055', ["Here in concept space, it stands for what these boats share.", "We'll call it boatness."], '', 'Here in concept space it stands for what these boats share We\'ll call it', None, 'skeleton'),
 ('B055', ["You won't find it in a typical dictionary.", "We made it up."], OW.format('a word you rarely hear.'), 'a word you rarely hear', None, 'skeleton'),
 ('B055', ["Ness usually goes on qualities, like kindness or darkness, not on things like boats.", "Still, you can guess what it means: what makes a boat a boat."], NEW.format('no take; proposed slot after "We made it up."'), None, 362.5, 'skeleton'),
 ('B055', ["Hold on to that word.", "We'll come back to it."], NEW.format('no take; proposed slot, end of B055'), None, 362.8, 'skeleton'),
 ('B056', ["Now look back down that arrow, toward the local origin."], OW.format('Look back along boatness.'), 'Look back along boatness', None, 'built'),
 ('B056', ["As the shafts line up, the pattern from our second photograph comes back into view."], OW.format('As the shafts line up, the pattern from our second workshop photograph comes back into view.'), 'As the shafts line up the pattern from our second workshop photograph comes back into view', None, 'built'),
]
out, last = [], 311.9
for k, (b, bl, note, anc, ft, st) in enumerate(P, 1):
    if anc or (bl and not note.startswith('NEW')):
        t0, t1 = span(anc or ' '.join(bl), last); last = t0
    else:
        t0 = t1 = None
    f = ft if ft is not None else round(t1 - 0.25, 2)
    out.append({'panel': k, 'beat': b, 'balloons': bl, 'balloon_text': bl, 'note': note, 't0': t0, 't1': t1, 'status': st,
                'frame_t': f, 'frame': round(f * 30), 'audio_owed': note.startswith('AUDIO OWED') or note.startswith('NEW')})
json.dump(out, open(os.path.join(H, 'panels_v1.json'), 'w'), indent=1)
for p in out: print(p['panel'], p['beat'], p['t0'], p['t1'], p['frame_t'], p['frame'], p['status'])
print(','.join(sorted(set(str(p['frame']) for p in out), key=int)))
