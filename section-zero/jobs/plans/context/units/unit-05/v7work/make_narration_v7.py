#!/usr/bin/env python3
"""VISUAL_NARRATION_v7.md = new VISUAL STORY (live clock v2, every fix shown by a panel) + every v6f '## P<n>' block
(headers re-timed to the live beat-local windows, PLANNED lines replaced by their v7 panel) + new blocks for
P104 P108 P122 P124 P126 P134 P135 + WHY IT WORKS (v6f, PLANNED lines resolved, v7 paragraphs added)."""
import json, re, os
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = open(os.path.join(H, 'VISUAL_NARRATION_v6f.md'), encoding='utf-8').read()
LW = {int(k): v for k, v in json.load(open(os.path.join(H, 'v7work', 'live_windows.json'))).items()}
D = json.load(open(os.path.join(H, 'desc_v7.json')))

STORY = open(os.path.join(H, 'v7work', 'story_v7.md'), encoding='utf-8').read().strip()
NEW = json.load(open(os.path.join(H, 'v7work', 'new_blocks_v7.json')))

blocks = {}
for m in re.finditer(r'(?ms)^## P(\d+) — ([^\n]*)\n(.*?)(?=^#{1,2} |\Z)', MD):
    blocks[int(m.group(1))] = (m.group(2).strip(), m.group(3).strip())
REPL = [
    (r'its growth out of the origin on "its own axis" is PLANNED \(no panel yet, flag F4\)\.', 'its growth out of the origin on "its own axis", seen from a low side camera, is shown in P108 (F4).'),
    (r'PLANNED \(no panel yet, flag F5\): a low side camera with the lift animated, ghosts kept only for the three fastest and three slowest\.', 'Shown in P108: a low side camera with the lift animated, ghosts kept only for the three fastest and three slowest (F5).'),
    (r'PLANNED \(no panel yet, flag F7\): one colour map for the whole unit, turning head-on to the SAME arrows the speed print showed in B050 \(P120 and P121 already use the print\'s colours\)\.', 'Shown in P122: one smooth swing from the P121 three-quarter view to head-on, the SAME arrows in the one colour map the whole unit now uses (P101–P103 and P107 re-rendered in it, F7).'),
    (r'PLANNED \(no panel yet, flag F8\): a ghost of the print frame round the fan that dissolves outward on "In here, there is"\.', 'Shown in P124: a ghost of the print frame round the fan that widens and fades on "In here, there is" while the fourth direction runs out of its plane (F8).'),
    (r'PLANNED for this shot \(flag F9\): turn the camera off the axis far enough that every head shows a side\.', 'Flag F9 is covered by P123: the camera turns off the axis far enough that every head shows a side.'),
    (r'PLANNED \(no panel yet, flag F13\): a faint ghost of the first print behind the tips for this line\.', 'Shown in P126 frame 1: a faint ghost of the first print behind the tips for this line (F13).'),
    (r'PLANNED \(no panel yet, flag F11\): the SAME far side shot as P105/P110, origin always left\.', 'Shown in P126 frame 2: the SAME far side shot as P105/P110, origin always left (F11).'),
    (r'PLANNED \(no panel yet, flag F14\): it grows from the origin while the thirteen ease to 60%\.', 'Shown in P134: it grows from the origin while the coloured arrows ease to 60% (F14).'),
    (r'\(its visible growth is PLANNED, flag F14\)', '(its visible growth is P134, just before, F14)'),
    (r'PLANNED \(no panel yet, flag F16\): a steady glow and one pulse on "Hold on to that word"\.', 'Shown in P135: a steady glow and one pulse on "Hold on to that word" (F16).'),
    (r'Wire diagrams of the boats stream', 'Wire diagrams of all the boats (one per arrow, carrack and speedboat included since v7) stream'),
]
def fix(body):
    for a, b in REPL: body = re.sub(a, b, body)
    return body
def head(n, title):
    b, t0, t1 = LW[n]; tgt = '(TARGET)' in title
    span = b if not title.startswith('B048→B049') else 'B048→B049'
    if n == 104: span = 'B048→B049'
    return f'{span} {t0:.1f}–{t1:.1f} s beat-local, live clock' + (' (TARGET)' if tgt else '')

out = ['# VISUAL STORY', '', STORY, '']
for p in D['panels']:
    n = int(p['panel'])
    if n in blocks: t, body = blocks[n]; body = fix(body)
    else: t, body = NEW[str(n)]['title'], NEW[str(n)]['body']
    assert 'PLANNED' not in body, (n, body)
    out += [f'## P{n} — {head(n, t)}', body, '']
why = MD[MD.index('# WHY IT WORKS'):]
why = why.replace('The persistent glow on "Hold on to that word" is PLANNED (no panel yet, flag F16); together they make the visual hook that Unit 10 (B091.2 "Boatness, houseness") can recall.',
                  'The persistent glow and single pulse on "Hold on to that word" (P135) finish the hook; together they make the visual keepsake that Unit 10 (B091.2) recalls.')
why = why.replace('The matching first-print ghost at B054 is PLANNED (no panel yet, flag F13); once built it does the same for "On the tray, those tips looked far apart".',
                  'The matching first-print ghost at B054 (P126) does the same for "On the tray, those tips looked far apart".')
assert 'PLANNED' not in why
why = why.rstrip() + '\n\n' + open(os.path.join(H, 'v7work', 'why_add_v7.md'), encoding='utf-8').read().strip() + '\n'
out.append(why)
txt = '\n'.join(out)
for bad in (r'\broad', r'highway', r'transformer'):
    if re.search(bad, txt, re.I): raise SystemExit('banned word in narration: ' + bad)
open(os.path.join(H, 'VISUAL_NARRATION_v7.md'), 'w', encoding='utf-8').write(txt)
print('blocks', sum(1 for l in out if l.startswith('## P')), 'words', len(txt.split()))
