"""Write changes-log.csv/.md and the 'Ravi v1 changes' doc-section JSON from logs."""
import json, csv
W = '/home/hatch/workspace/projects/section-zero-blender/unit2-ravi-v1/'
L = json.load(open(W + 'logs/apply_u2v1.json'))
R = {}
for f in ('logs/render_times.csv', 'logs/render_times.csv.pass2'):
    for r in csv.DictReader(open(W + f)):
        if r['segment'].startswith('s') and r.get('seconds'): R[r['segment']] = float(r['seconds'])
A = json.load(open(W + 'logs/verify_audio_v1.json')); Q = json.load(open(W + 'logs/qa_v1.json'))
def chk(ids, word):
    out = []
    for e in L['steps']:
        if e['id'] in ids:
            for c in e['checks']:
                if word in c['what']: out.append(c['detail'])
    return out
G = [('C1', 'Word ID cards (canoe, yacht, galleon) fly out of the dictionary on ballistic arcs, grow from a 3% dot to full size at the apex, and land on their words (F57, F92, F126). Before: they floated in and faded up from nowhere, settling 5–7 frames late.', ['A-ID-canoe', 'A-ID-yacht', 'A-ID-galleon'], ['s01'], '41–126'),
     ('C2', 'Trade cards (galleon, yacht, canoe) fly out of the dictionary the same way. Galleon lands on "galleon", yacht on "yacht?", canoe at its old landing frame.', ['A-TR-galleon', 'A-TR-yacht', 'A-TR-canoe'], ['s05'], '721–834'),
     ('C3', 'Size cards (canoe, yacht, galleon) fly out of the dictionary the same way, landing on their old frames.', ['A-RK-canoe', 'A-RK-yacht', 'A-RK-galleon'], ['s07'], '1517–1577'),
     ('C4', '"c. 1600" era ticket flies out of the dictionary and lands on "era". Before: it faded in 40 frames early.', ['A-ERA'], ['s09'], '1751–1767'),
     ('C5', 'Counter "4" pops out of the printed 4 on the line (ballistic hop, grows from a dot) and lands on "four" (F196). The bounce after it (196–217) is untouched.', ['B-4-in'], ['s03'], '180–196'),
     ('C6', 'Counter "4" hops to the yacht label in one 16-frame arc (before: a slow 45-frame slide). Lands F357; the tie-on (357–373) is untouched.', ['B-4-hop'], ['s03'], '341–357'),
     ('C7', 'Pauses set to researched values by moving whole voice takes (music untouched): 3 question pauses up to ~1.6 s; section pause 3.8 s down to 1.5 s; 2 question pauses 1.9 s down to 1.6 s; "So one number…" 0.7 s up to 1.2 s; one idea pause 1.67 s down to 1.5 s. Net −34 frames.', ['P'], ['s02', 's04', 's06', 's08', 's10'], 'whole unit')]
rows = []
for cid, what, ids, segs, fr in G:
    st = [e for e in L['steps'] if e['id'] in ids]
    rows.append(dict(change=cid, what=what, new_frames=fr, edit_s=round(sum(e['apply_s'] for e in st), 1), render_s=round(sum(R[s] for s in segs), 1),
                     verify_s=round(sum(e['verify_s'] for e in st), 1), checks='all passed' if all(e['ok'] for e in st) else 'FAILED',
                     rise_px='; '.join(chk(ids, 'apex above launch')), top_margin='; '.join(chk(ids, 'no clipping'))))
rows[0]['note'] = 'render includes 58 Cycles backdrop frames of the camera push'
for r in rows: r.setdefault('note', '')
rows[4]['note'] = rows[5]['note'] = 'C5+C6 share one render segment (175–360)'
rows[6]['note'] = 'render = every segment without motion changes'
with open(W + 'changes-log.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
md = ['# Unit 2 · Ravi v1 · Changes log', '', 'Times in seconds. Edit = scripted change in Blender; render = segment render; verify = automatic checks (curves, arcs, grow, landing, untouched frames).', '',
      '| Change | What | New frames | Edit s | Render s | Verify s | Checks |', '|---|---|---|---|---|---|---|']
md += ['| %s | %s | %s | %s | %s | %s | %s |' % (r['change'], r['what'], r['new_frames'], r['edit_s'], r['render_s'], r['verify_s'], r['checks']) for r in rows]
md += ['', '## Arc details', ''] + ['- %s: apex above launch: %s. Highest point: %s.' % (r['change'], r['rise_px'] or '—', r['top_margin'] or '—') for r in rows[:6]]
md += ['', '## Verification', '',
       '- Every curve not named in a change: unchanged (checked frame by frame on all %d curves after each step).' % 1867,
       '- Word cues: %d words, 0 off by more than 1 frame between voice and picture.' % A['word_cues'],
       '- Music: bed = u2-score from sample 0, one unbroken run, sample-exact except a 10 ms volume fade at the new end (%d/%d one-second blocks at their own position).' % (A['blocks_at_own_position'], A['blocks']),
       '- Voice takes: sample-exact at their new places; only silence between takes.',
       '- Pauses measured after the edit: ' + ', '.join('%s %.2f s' % (p['between'], p['seconds']) for p in A['pauses_v1']) + '.']
open(W + 'changes-log.md', 'w').write('\n'.join(md))
json.dump(rows, open(W + 'logs/changes_rows.json', 'w'), indent=1)
print('\n'.join(md[:14]))
