"""Write deliver/Unit-03-Ravi-v1-changes-log.md from the logs (no invented numbers: missing values say 'not measured')."""
import json, os, csv
W = os.path.expanduser('~/workspace/projects/section-zero-blender/unit3-ravi-v1/')
ap = json.load(open(W + 'logs/apply_u3v1.json'))
rt = {l.split(',')[0]: {'seconds': l.strip().split(',')[-1]} for l in open(W + 'logs/render_times.csv') if l[:1] == 'r' and l.split(',')[1].isdigit()}
rf = [r for r in csv.DictReader(open(W + 'logs/render_full_times.csv')) if (r.get('first') or '').isdigit()]
PAUSES = [(420, -9), (855, -12), (1098, 11), (1648, -10), (3235, -8), (3480, -16), (4070, -17)]
def Wf(f): return f + sum(d for p, d in PAUSES if f > p)
def tc(f): s = (f - 1) / 30; return '%d:%05.2f' % (s // 60, s % 60)
seg_of = {'C1-Label galleon': 'r02', 'C1-Label yacht': 'r04', 'C1-Label runabout': 'r05', 'C1-canoe': 'r07', 'C1-kayak': 'r07', 'C2-X1': 'r01', 'C2-X2a': 'r01',
          'C2-X2b': 'r01', 'C2-X2c': 'r01', 'C2-X3': 'r02', 'C2-X4a': 'r02', 'C2-X4b': 'r02', 'C2-X5': 'r03', 'C2-X6a': 'r08', 'C2-X6b': 'r08', 'C2-X6c': 'r08',
          'C2-X7': 'r09', **{'C1-' + w: 'r08' for w in ('coracle', 'longship', 'trireme', 'carrack', 'hovercraft', 'houseboat', 'speedboat')}, 'C3': 'r06', 'C4': 'r08'}
L = ['# Unit 3 · Ravi v1 — changes log', '',
     'Frames are ORIGINAL Unit 3 local frames (Cut 13/15/16), with the v1 frame and v1 time after the pause edits. Edit and verify seconds are measured by apply_u3v1.py for each step;',
     'render seconds are the changed-range render that carried the change (one Blender at a time, 2 threads; a segment carrying several changes is listed against each).',
     'The final picture is a full re-render of Unit 3 with the current workshop set (the permanent LANGUAGE MODELS sign): %s s total.' % round(sum(float(r['seconds']) for r in rf if r['seconds'] != 'kept'), 1), '',
     '| Step | What | Original F | v1 F (time) | Edit s | Render s | Verify s | Checks |', '|---|---|---|---|---|---|---|---|']
for e in ap['steps']:
    fl = ap['flights'].get(next((n for n in ap['flights'] if e['id'].endswith(n.split('| ')[-1])), ''), None)
    if fl: frames = '%d-%d' % (fl['L'], fl['C'] + 19); v1 = '%d-%d (%s)' % (Wf(fl['L']), Wf(fl['C'] + 19), tc(Wf(fl['C'])))
    else:
        import re
        m = re.findall(r'(\d{2,4})-(\d{2,4})', e['title']); frames = '%s-%s' % m[0] if m else ''
        v1 = '%d-%d (%s)' % (Wf(int(m[0][0])), Wf(int(m[0][1])), tc(Wf(int(m[0][0])))) if m else ''
    s = seg_of.get(e['id'], ''); r = rt.get(s)
    L.append('| %s | %s | %s | %s | %.2f | %s | %.2f | %d/%d pass |' % (e['id'], e['title'].replace('|', '/'), frames, v1, e['apply_s'], ('%s (%s)' % (r['seconds'], s)) if r else 'not measured',
                                                                     e['verify_s'], sum(c['ok'] for c in e['checks']), len(e['checks'])))
L += ['', '## C5 pauses (picture: still frames dropped or held; voice: whole takes moved; music untouched)', '',
      '| After original F | Change | v1 F | Pause before -> after |', '|---|---|---|---|']
info = {420: ('"...move it to show its history?" -> "Let\'s use the space above..."', 1.91), 855: ('"...the galleon. Where would it go?" -> "And where would you put a runabout?"', 2.01),
        1098: ('"...over toward the smaller boats." -> "On the line, we could..."', 0.44), 1648: ('"...better than a single value." -> "Think about a canoe..."', 1.84),
        3235: ('"...point in similar directions?" -> "Look at houseboat and speedboat."', 1.87), 3480: ('"...would you expect to move faster?" -> "They\'re similar in size..."', 2.12),
        4070: ('"...Can you find it?" -> "You guessed it again."', 2.17)}
for p, d in PAUSES:
    w, s = info[p]
    L.append('| %d | %+d frames | %d | %s: %.2f s -> %.2f s |' % (p, d, Wf(p), w, s, s + d / 30))
L += ['', 'Net %+d frames: Unit 3 is now %d frames (%s) instead of 4145. Everything after Unit 3 moves %d frames (%.2f s) earlier.' % (sum(d for _, d in PAUSES), 4145 + sum(d for _, d in PAUSES), tc(4145 + sum(d for _, d in PAUSES) + 1), -sum(d for _, d in PAUSES), -sum(d for _, d in PAUSES) / 30)]
open(W + 'deliver/Unit-03-Ravi-v1-changes-log.md', 'w').write('\n'.join(L) + '\n')
print('\n'.join(L))
