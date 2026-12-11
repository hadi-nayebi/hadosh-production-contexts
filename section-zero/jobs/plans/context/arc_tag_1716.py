#!/usr/bin/env python3
"""CTX-ARC-TAG-1716: one PROPOSED `arc` line per main beat file, by meaning (Hadi 16:35 ARC-1..17, v1.1).
usage: arc_tag_1716.py <first-beat> <last-beat>   (inclusive, script order). Idempotent: skips files already tagged by this pass."""
import json, os, re, sys
B = os.path.expanduser('~/workspace/section-zero/polish/plans/')
SCRIPT = B + '.sz_jobs_base/jobs/P062-full-video/final_script.json'
PASS = 'CTX-ARC-TAG-1716'
NAMES = {1: 'Opening', 2: '1D', 3: '2D', 4: '3D', 5: 'Computer · local space', 6: 'Fan + 4th dimension', 7: 'Boatness',
         8: 'Back to local space · purpose', 9: 'House tour', 10: 'Sphere', 11: 'Back to a 13-arrow view → another space',
         12: 'Language space', 13: 'Back to the sphere · clusters', 14: 'Boatness computed · reverse highway',
         15: 'Directions keep producing', 16: 'Stay inside → Attention', 17: 'Prediction'}

def r(a, b, step, why, open_=None):
    return [(x, step, why, open_) for x in RANGE(a, b)]

# (beat, step(s), why <=12 words, OPEN note or None)
T = {}
def put(ids, step, why, open_=None):
    for i in ids: T[i] = (step, why, open_)

O12 = 'ARC-1/2 split point is OPEN gap 3 (Hadi): proposed split after B008, first number at B009'
put(['B001', 'B002', 'B003', 'B004'], 1, 'opening question: turn words into numbers, before any number appears', O12)
put(['B005', 'B006', 'B007', 'B008'], 1, 'opening framing: stops, predict the move, tools for the series', O12)
put(['B009', 'B010', 'B011'], 2, 'one number per word as a name tag', O12 if False else None)
put(['B012', 'B013', 'B014', 'B015'], 2, 'one number: arbitrary values say nothing about meaning ("twice")')
put(['B016', 'B017', 'B018', 'B019'], 2, 'numbers ordered by size; one line carries one aspect only')
put(['B020'], 2, 'end of 1D: asks how to add era independently → sets up 2D')
put(['B021', 'B022', 'B023'], 3, 'second number: words become points on the plane (size × history)')
put(['B024', 'B025', 'B026'], 3, 'placing yacht and runabout on the 2D plane')
put(['B027', 'B028', 'B029', 'B030'], 3, 'arrows from centre: two numbers give a direction')
put(['B031', 'B032', 'B033'], 3, 'more vessels on the 2D tray; canoe vs hovercraft photo')
put(['B034', 'B035'], 3, 'houseboat vs speedboat on the tray; speed difference has no axis yet',
    'ARC table range ARC-3 "B021–B033/35" vs ARC-4 "B034/36": tagged ARC-3 by meaning (still 2D tray, B036 adds third number)')
put(['B036', 'B037', 'B038'], 4, 'third number straight up from the tray: grid lifts, speed axis')
put(['B039', 'B040'], 4, 'every vessel gets speed: 13 rays in 3D; photo of the pattern',
    'THIRTEEN-ARROW: B039 is the first 13-arrow local object (cut: 11 new + 2 carried, OPEN)')
put(['B041', 'B042', 'B043', 'B044', 'B045'], 4, 'houseboat and cutter close in 3D; purpose has no axis')
put(['B046', 'B047'], 4, 'fourth number needed; no direction left in this room')
put(['B048'], 4, 'step inside the computer: hand-off from ARC-4 to ARC-5')
put(['B049', 'B050'], 5, 'first photo recreated inside the computer: size, history, speed axes')
put(['B051'], 5, 'question returns: what do these boats have in common?')
put(['B052', 'B053', 'B054'], 6, 'move the shared origin back: arrows run together, 4th dimension',
    'ARC-6 asks for fan + halo + dashed origin-to-origin lines; narration shows origin moved back only — fan/halo not in script (OPEN gap 5)')
put(['B055'], 7, 'boatness defined as the average, called a rare word (plant)')
put(['B056'], 8, 'look back along boatness: second workshop photo returns (local view)')
put(['B057', 'B058', 'B059'], 8, 'workshop limit: three axes at a time; home vs patrol has no place')
put(['B060', 'B061'], 8, 'choose a different view: group the boats by purpose',
    'FORK-1 B060-ALT-a/-b (purpose vs motion grouping) raw; ARC-8 says reorder by PURPOSE')
put(['B062', 'B063', 'B064'], 8, 'houseboat step from boatness, copied to origin → house direction (delta → house)')
put(['B065'], 9, 'house arrow resolves into a cluster: start of house tour')
put(['B066', 'B067', 'B068'], 9, 'local map of homes: floor area, age, third property materials',
    'THIRTEEN-ARROW: 2D→3D local map second time (houses) must end at 13 arrows; script does not say how many homes')
put(['B071', 'B072'], 9, 'pull back from homes to the shared origin with the boats')
put(['B073', 'B074', 'B075', 'B075a'], 9, 'new concepts added back on the boat side: patrol, sport, transport steps',
    'ARC-9 says the house tour duplicates the boat sequence; B073–B075a return to boats (cutter/patrol) inside the house tour — order vs ARC table OPEN')
put(['B076', 'B077'], 9, 'house map read the same way: wood, brick, stone directions',
    'ARC-9 OPEN gap 6: materials besides bricks — script names wood, brick, stone')
put(['B078', 'B079'], 10, 'size, age, location get directions: naming concept space, room for many more')
put(['B079a'], 10, 'add every concept, keep only directions: tips cover a ball (sphere)')
put(['B080', 'B081', 'B082'], 10, 'examples on the ball: nature, made things, things people do',
    'ARC-10 asks to connect to ~12,000 dimensions; first mention is B092b — OPEN')
put(['B082a', 'B082b', 'B082c'], 10, 'shared steps across the whole ball: man→woman, king→queen, boat→boats')
put(['B082d'], 11, 'thin the ball to a handful of arrows: drop back to a local view',
    'THIRTEEN-ARROW: ARC-11 wants a 13-arrow view; script thins to 3 arrows (boat, houseboat, house) — OPEN; ARC-10→13 order is OPEN gap 2 (asked 16:50)')
put(['B083', 'B084', 'B085', 'B086'], 12, 'same idea in another language: barco lands near boat',
    'ARC-10→13 order OPEN gap 2 (asked Hadi 16:50, no answer yet)')
put(['B086a', 'B086b', 'B086c', 'B086d'], 12, 'translation as a step; training text lines directions up; text calculator')
put(['B086e'], [12, 13], 'back in concept space, named token space: hinge between language and sphere',
    'by ARC order B086e (back to concept space) reads as ARC-13, but phrase/definition beats (ARC-12) follow it — order OPEN gap 2')
put(['B087', 'B088', 'B089'], 12, 'a phrase points to boatness: definitions define directions',
    'FORK-2 B087-ALT-a/-b (phrase walk vs ness highway) raw')
put(['B092', 'B092a', 'B092b'], 12, 'circular dictionary definitions point where their words point; ~12,000 directions')
put(['B093', 'B094'], 12, 'change the input, the direction changes: calculator again')
put(['B094a', 'B094b', 'B094c', 'B094d'], 13, 'back to the ball with lengths: categories with own starting points (semi-origins)')
put(['B094e', 'B094f', 'B094g'], 14, 'boatness = boat + ness tokens; ness moved to house')
put(['B094h', 'B094i', 'B094j'], 14, 'roads join toward inventions; every ness arrow → quality of being (reverse highway)')
put(['B095', 'B096', 'B097'], 15, 'sentences carry directions: crossing, purpose, three sentences tell the story')
put(['B097a'], 15, 'same story, same place; your prompt becomes a direction')
put(['B099'], 15, 'the book in one line: sentences add up to the journey')
put(['B102'], 15, 'wooden boat borrows from boat and wood directions: directions combine')
put(['B105', 'B106'], 16, 'same word, context changes direction: bank on its own')
put(['B107'], 16, 'meet me at the bank by the river: context decides which bank',
    'ARC-16 "stay inside the computer" conflicts with locked river/bank ending outside (OPEN gap 4); FORK-3 B107-ALT-a/-b raw')
put(['B108'], 16, 'attention space: how much of each earlier word a new word carries')
put(['B109'], 17, 'learned by predicting the next word: ends the section')

def tag_line(bid):
    step, why, open_ = T[bid]
    if isinstance(step, list):
        lab = 'ARC-' + '|'.join(map(str, step)) + ' (split not decided: ' + ' / '.join(NAMES[s] for s in step) + ')'
        src = ' + '.join(f'hadi-chat 2026-12-11 16:35 ARC-{s}' for s in step)
    else:
        lab = f'ARC-{step} ({NAMES[step]})'; src = f'hadi-chat 2026-12-11 16:35 ARC-{step}'
    if 'THIRTEEN' in (open_ or ''): src += ' + hadi-chat 2026-12-11 16:47 ARC-13ARROW'
    return (f'- **arc**: {lab} — why: {why} — src: {src} + .sz_jobs_base/jobs/P062-full-video/final_script.json id {bid} (narration)'
            f' — pass: {PASS} — maturity: raw'), open_

def edit(bid):
    p = B + 'context/' + bid + '.md'
    t = open(p, encoding='utf-8').read()
    if f'pass: {PASS}' in t: return False
    line, open_ = tag_line(bid)
    lines = t.split('\n')
    idx = next((i for i, l in enumerate(lines) if l.startswith('## PROPOSED')), None)
    if idx is None:
        # new PROPOSED section before PASSES/GAPS, else at end
        j = next((i for i, l in enumerate(lines) if re.match(r'## (PASSES|GAPS)', l)), len(lines))
        lines[j:j] = ['## PROPOSED — may be introduced (not in the video)', '', line, '']
    else:
        k = idx + 1
        while k < len(lines) and lines[k].strip() == '': k += 1
        lines.insert(k, line)
    if open_:
        g = next((i for i, l in enumerate(lines) if l.startswith('## GAPS')), None)
        gl = f'- OPEN (arc): {open_} — src: hadi-chat 2026-12-11 16:35 — pass: {PASS} — maturity: raw'
        if g is None: lines += ['', '## GAPS', '', gl]
        else:
            k = g + 1
            while k < len(lines) and lines[k].strip() == '': k += 1
            lines.insert(k, gl)
    pi = next((i for i, l in enumerate(lines) if l.startswith('## PASSES')), None)
    stamp = os.popen("TZ=America/New_York date '+%Y-%m-%d %H:%M'").read().strip()
    pl = f'- {PASS} {stamp}: arc tag added (PROPOSED raw){" + OPEN gap" if open_ else ""}'
    if pi is None: lines += ['', '## PASSES', '', pl]
    else:
        k = pi + 1
        while k < len(lines) and lines[k].strip() == '': k += 1
        lines.insert(k, pl)
    open(p, 'w', encoding='utf-8').write('\n'.join(lines))
    return True

if __name__ == '__main__':
    order = [b['id'] for b in json.load(open(SCRIPT))]
    missing = [b for b in order if b not in T]
    if missing: print('UNMAPPED', missing); sys.exit(1)
    a, z = order.index(sys.argv[1]), order.index(sys.argv[2])
    done = [b for b in order[a:z + 1] if edit(b)]
    print(' '.join('context/%s.md' % b for b in done))
