"""Write changes-log.csv/.md for Unit 2 · Ravi v1 (pass 3 = merged pass: sign + shared arc rule + Unit 1 bounces)."""
import json, csv
W = '/home/hatch/workspace/projects/section-zero-blender/unit2-ravi-v1/'
L = json.load(open(W + 'logs/apply_u2v1.json'))
R = {}
for f in ('logs/render_times.csv', 'logs/render_times.csv.pass2', 'logs/render_times_pass3.csv', 'logs/render_times_pass4.csv'):
    try:
        for r in csv.DictReader(open(W + f)):
            if r.get('seconds') and r['segment'][0] in 'snrl': R[r['segment']] = float(r['seconds'])
    except FileNotFoundError:
        pass
A = json.load(open(W + 'logs/verify_audio_v1.json'))
import csv as _c
for r in _c.DictReader(open(W + 'logs/look_match_times.csv')):
    if r.get('seconds'): R['lm-' + r['step']] = float(r['seconds'])
R['lm-sweep'] = 19.0
EX = json.load(open(W + 'logs/exit_plan.json'))['rows']
FL = L['flights']; BO = L['bounces']
P = L['pauses']
def shift(f): return f + sum(d for p, d, _ in P if f > p)
def steps(ids): return [e for e in L['steps'] if e['id'] in ids]
def span(names, bounce=True): return '%d–%d' % (min(shift(FL[n]['L']) for n in names), max(shift(FL[n]['C']) + (19 if bounce else 0) for n in names))
def rise(names): return ', '.join('%s %.0f px%s' % (n.split('| ')[-1], FL[n]['rise_px'], '' if FL[n]['met'] else ' (frame top limits it)') for n in names)
G = [
 ('C1', 'Word ID cards (canoe, yacht, galleon) fly out of the dictionary on ballistic arcs, grow from a 3% dot to full size at the apex, land on their words.',
  ['A-ID-canoe', 'A-ID-yacht', 'A-ID-galleon'], ['n01'], span(['ID | print canoe', 'ID | print yacht', 'ID | print galleon']), 'n01 shared with C9 and C10'),
 ('C2', 'Trade cards (galleon, yacht, canoe) fly out of the dictionary the same way. Galleon lands on "galleon", yacht on "yacht?". Canoe (no spoken cue) now lands 12 frames earlier so its bounces finish before the trade starts.',
  ['A-TR-galleon', 'A-TR-yacht', 'A-TR-canoe'], ['n05'], span(['B013 | Card galleon', 'B013 | Card yacht', 'B013 | Card canoe']), 'n05 shared with C7 and C9'),
 ('C3', 'Size cards (canoe, yacht, galleon) fly out of the dictionary the same way, landing on their old frames.',
  ['A-RK-canoe', 'A-RK-yacht', 'A-RK-galleon'], ['n07'], span(['Rank | canoe', 'Rank | yacht', 'Rank | galleon']), 'n07 shared with C9'),
 ('C4', '"c. 1600" era ticket flies out of the dictionary and lands on "era" (before: faded in 40 frames early).', ['A-ERA'], ['n09'], span(['B017 | Era ticket']), 'n09 shared with C9'),
 ('C5', 'Counter "4" pops out of the printed 4 (ballistic hop, grows from a dot), lands on "four" F196. Its own tap-bounce 196–217 untouched.', ['B-4-in'], ['n02'], '180–196', 'n02 shared with C6'),
 ('C6', 'Counter "4" hops to the yacht label in one 16-frame arc (before: 45-frame slide). Lands F357; tie-on 357–373 untouched.', ['B-4-hop'], ['n02'], '341–357', 'n02 shared with C5'),
 ('C7', 'Pauses set to researched values by moving whole voice takes (music untouched). Net −34 frames. The "twice a yacht?" pause is now inserted at old F775 (was F772) so it does not freeze the yacht card mid-bounce.',
  ['P'], ['s04', 's06', 's10'], 'whole unit', 'unchanged segments reused from pass 1; F775 insert re-rendered in n05'),
 ('C8', 'ONE shared arc rule (kit/motion.py, same code as Unit 1, regression-tested): smallest gravity whose apex is ≥ 80 px above launch on screen; if the frame top stops it, the highest arc that fits. Measured rise: ' +
  rise(['ID | print canoe', 'ID | print yacht', 'ID | print galleon', 'B013 | Card galleon', 'B013 | Card yacht', 'B013 | Card canoe', 'Rank | canoe', 'Rank | yacht', 'Rank | galleon', 'B017 | Era ticket']) + '; counter hop %.0f px.' % FL['B010 | Carry the four']['rise_px'],
  ['A-ID-canoe', 'A-ID-yacht', 'A-ID-galleon', 'A-TR-galleon', 'A-TR-yacht', 'A-TR-canoe', 'A-RK-canoe', 'A-RK-yacht', 'A-RK-galleon', 'A-ERA', 'B-4-in', 'B-4-hop'], [], 'all flights', 'edit/verify = the flight steps (same steps as C1–C6); rendered in n01–n09'),
 ('C9', "Unit 1 landing on all 10 flying cards: three shrinking bounces, contacts at landing +0, +9, +15, +19 frames, one gravity, peaks 10g : 4.5g : 2g (measured from Unit 1 FINAL). First hop 22.9 px on screen, as Unit 1 WORDS.",
  ['L-print-canoe', 'L-print-yacht', 'L-print-galleon', 'L-Card-galleon', 'L-Card-yacht', 'L-Card-canoe', 'L-canoe', 'L-yacht', 'L-galleon', 'L-Era-ticket'], [], ', '.join('%d–%d' % (shift(v['C']), shift(v['C']) + 19) for v in BO.values()), 'rendered in n01, n05, n07, n09'),
 ('C10', 'Cut 14 persistent LANGUAGE MODELS sign merged (opening/stage.py from work/cut14): its bottom edge shows on the back bench in frames 1–9 of the camera push.',
  [], ['n01'], '1–9', 'stage.py copy took < 1 s; rendered inside n01 (Cycles backdrops of the push)'),
 ('C11', 'Exits chosen per asset (Hadi 00:46): 7 groups that faded in Cut 13 now shrink with Unit 1\'s 14-frame slow-fast-slow curve into their own origin (table below). kit/exits.py neighbourhood check: 0 flags at 5 s and at 30 s across the Unit 1 -> 2 join (Cut 13 had 4 at 30 s).',
  ['X1', 'X2', 'X3', 'X4', 'X5', 'X6', 'X7'], ['r1', 'r3', 'r4', 'r5', 'r6', 'r7', 'r8'], ', '.join(r['v1_local'] for r in EX if r['id'] != 'kept'), 'one render per exit window (pass 4)'),
 ('C13', 'Look match (Hadi 00:46): frame 783 rendered both ways (fast tray path and full Cycles), side-by-side + numbers in look-match.jpg/.json. Then 37 shadow settings swept; none matched Cycles better than Cut 13, so the fast path is unchanged.',
  [], ['lm-plate', 'lm-fast', 'lm-cycles', 'lm-sweep'], 'frame 783 only', 'edit = raster_tunable.cpp + sweep scripts (~10 min coding); no change shipped'),
 ('C12', 'Canoe trade-card bounce tail (new F836–845) re-rendered: the bounce from C9 ran past the old segment edge.', [], ['r2'], '836–845', 'pass 4'),
]
rows = []
for cid, what, ids, segs, fr, note in G:
    st = steps(ids)
    rows.append(dict(change=cid, what=what, new_frames=fr, edit_s=round(sum(e['apply_s'] for e in st), 1) if st else 0.5,
                     render_s=' + '.join('%s %.1f' % (s, R[s]) for s in segs if s in R) or 'see note', verify_s=round(sum(e['verify_s'] for e in st), 1) if st else '-',
                     checks=('all passed' if all(e['ok'] for e in st) else 'FAILED') if st else 'visual check', note=note))
with open(W + 'changes-log.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
md = ['# Unit 2 · Ravi v1 · Changes log (merged passes 3 + 4)', '',
      'Times in seconds. Edit = scripted change in Blender. Render = segment render (blender -t 2, one at a time). Verify = automatic checks (curves, arcs, grow, landing, bounces, untouched frames).',
      'Segments are shared by several changes, so render times are per segment, not per change.', '',
      '| Change | What | New frames | Edit s | Render s | Verify s | Checks | Note |', '|---|---|---|---|---|---|---|---|']
md += ['| %s | %s | %s | %s | %s | %s | %s | %s |' % tuple(r[k] for k in ('change', 'what', 'new_frames', 'edit_s', 'render_s', 'verify_s', 'checks', 'note')) for r in rows]
md += ['', '## Exits, per asset', '', '| Asset | Local frames (Cut 13 → v1) | Cut 13 exit | v1 exit | Reason |', '|---|---|---|---|---|']
md += ['| %(asset)s | %(cut13_local)s → %(v1_local)s | %(cut13_exit)s | %(v1_exit)s | %(reason)s |' % r for r in EX]
md += ['', '## Arc rise per flight (shared rule, target ≥ 80 px)', '']
md += ['- %s: %.1f px above launch, %s, top of element %.0f px below the frame top (v1 frames %d–%d)' % (n, v['rise_px'], 'target met' if v['met'] else 'NOT met: frame top limits it', v['top_px'], shift(v['L']), shift(v['C'])) for n, v in FL.items()]
md += ['', '## Landing bounces (Unit 1 timing)', '']
md += ['- %s: lands v1 F%d, hop peaks %s px' % (n, shift(v['C']), v['hop_px']) for n, v in BO.items()]
md += ['', '## Verification', '',
       '- kit/motion.py reproduces Unit 1 FINAL exactly: 4 flights (max error 2e-7), their bounces (2e-8), contact frames, and the solved gravity (kit/test_unit1_regression.json).',
       '- Every curve not named in a change: unchanged (frame by frame, all curves, after each step).',
       '- Word cues: %d words, 0 off by more than 1 frame between voice and picture.' % A['word_cues'],
       '- Music: bed = u2-score from sample 0, one unbroken run, sample-exact except a 10 ms volume fade at the new end (%d/%d one-second blocks at their own position). Audio file bit-identical to the earlier v1 build.' % (A['blocks_at_own_position'], A['blocks']),
       '- Voice takes sample-exact at their new places; only silence between takes.',
       '- Pauses measured after the edit: ' + ', '.join('%s %.2f s' % (p['between'], p['seconds']) for p in A['pauses_v1']) + '.']
open(W + 'changes-log.md', 'w').write('\n'.join(md))
json.dump(rows, open(W + 'logs/changes_rows.json', 'w'), indent=1, ensure_ascii=False)
print('\n'.join(md))
