#!/usr/bin/env python3
"""Unit 2 desc_v4.json (UPDF-99-U02-1600, 2026-12-13 16:15 EST).
Clock = live v97 (12f52f4b), MIXED mode (work/u234-99/liveclock.json windows) + beat-local offsets
(voice onset / word time minus the beat's start in the live JSON beats[]). Never voices.ravi.time.
Panel text, balloons, keepouts, moves, images: unchanged from desc_v3.json (visuals stamped by Hadi 23:02).
Spoken times: groundtruth/ASR_WORDS_LIVE.json word times (asr_live_u02.py), panel words consumed in order per beat.
Frame times: the v3 frame's beat-local offset (frame_t - beat start in the player it was captured from,
work/alt-wt) re-expressed on the live clock (live beat start + same offset)."""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__)); PO = os.path.expanduser('~/workspace/section-zero/polish/work')
D3 = json.load(open(H + '/desc_v3.json')); A = {a['beat']: a for a in json.load(open(H + '/groundtruth/ASR_WORDS_LIVE.json'))}
def starts(root):
    s = {}
    for f in ('b006-010', 'b011-015', 'b016-020', 'b021-025'):
        for b in json.load(open(f'{PO}/{root}/system/scenes/section-zero/{f}.json'))['beats']: s[b['id']] = (b['start'], b['end'])
    return s
LIVE, OLD = starts('audio-layer/live'), starts('alt-wt')
NUM = {'2': 'two', '4': 'four', '8': 'eight'}
norm = lambda w: NUM.get(re.sub(r"[^\w']", '', w.lower()).replace("'s", "s"), re.sub(r"[^\w']", '', w.lower()).replace("'s", "s"))
D4 = {'version': 'v4', 'clock': "live v97 (12f52f4b), mixed mode; beat-local = time minus live beat start (beats[].start)",
      'panels': [], 'beats': {}, 'merge_credit': D3['merge_credit'], 'asr_log': [], 'audio_vs_locked': [], 'overlaps': []}
cur = {}
for p in D3['panels']:
    p = dict(p); b = p['beat']; a = A[b]; i = cur.get(b, 0); n = len(p['text'].split())
    ws = a['words'][i:i + n]; cur[b] = i + n
    lw = p['text'].split(); diff = [(x, y['w']) for x, y in zip(lw, ws) if norm(x) != norm(y['w'])]
    t0 = max(ws[0]['s'], a['t0']); t1 = ws[-1]['e']; bs = LIVE[b][0]
    fl = p['frame_t'] - OLD[b][0]; fr = round(bs + fl, 3)
    p.update(t0=round(t0, 3), t1=round(t1, 3), t0_local=round(t0 - bs, 3), t1_local=round(t1 - bs, 3),
             frame_t_v3=p['frame_t'], frame_local=round(fl, 3), frame_t=fr,
             clock=f"live v97 mixed, ASR word times ({n - len(diff)}/{n} words match locked, clip {a['asset']}, {a['voice']} voice)",
             asr_diff=diff)
    p.pop('t0_wordprop', None); p.pop('t1_wordprop', None)
    if 'LOCKED' in p.get('note', ''):   # P14 / P23: their own takes are live now
        p['note'] = {'B015': 'LOCKED arithmetic line (Hadi 19:19); live Ravi take ravi-b015 says it (row 8954); Hadi clone owed (film)',
                     'B019': "LOCKED 'by one property' (Hadi 23:02); live Ravi take ravi-b019 says it (row 10092); Hadi clone owed (film)"}[b]
    p.pop('audio_owed', None)
    inwin = a['t0'] - 0.05 <= fr <= a['t1'] + 0.6
    D4['asr_log'].append(f"P{p['panel']} {b} {t0:.2f}-{t1:.2f} (local {t0 - bs:.2f}-{t1 - bs:.2f}) frame {fr:.2f} (local {fl:.2f}) {'IN' if inwin else 'OUT'} clip window")
    D4['panels'].append(p)
# moves text: old-player seconds -> live seconds (same beat-local offset); only beats whose live start moved
for p in D4['panels']:
    sh = LIVE[p['beat']][0] - OLD[p['beat']][0]
    if abs(sh) > 1e-3:
        p['moves'] = re.sub(r'(?<![\d.])(\d{2,3}(?:\.\d+)?)(?=\s?s\b|–| s\))', lambda m: f"{float(m.group(1)) + sh:.1f}", p['moves'])
    p['visual'] = 'frame'
    if p['panel'] == 14:
        p['moves'] = p['moves'].replace('On screen now (existing video, frame 82.6 s)',
            'On screen (our player, frame 82.6 s = B015 beat-local 7.66 s, the held end state of B015 while the line is spoken)')
        p['moves'] = p['moves'].replace('PROPOSED motion for this new line (not in the video yet)', 'PROPOSED motion for this line (not in the video yet; A/B seed only)')
# one-copy rule (visual_gate, Hadi 23:02/00:10): v3 P6 and P7 were pixel-identical frames -> one panel, two balloons
p6, p7 = D4['panels'][5], D4['panels'][6]; assert (p6['panel'], p7['panel']) == (6, 7)
p6.update(text=p6['text'] + ' ' + p7['text'], balloons=p6['balloons'] + p7['balloons'], balloon_text=p6['balloon_text'] + p7['balloon_text'],
          words=p6['words'] + p7['words'], t1=p7['t1'], t1_local=p7['t1_local'], keepout=p6['keepout'] + [k for k in p7['keepout'] if k not in p6['keepout']],
          label='P6–P7', low_band=[0.28, 0.56],   # 2nd balloon on the empty felt above the line (top band holds only one)
 note='P6+P7 merged in v4: one still picture, both B012 lines (v3 showed the same frame twice)',
          clock=p6['clock'] + ' + ' + p7['clock'].split('(')[1].split(',')[0] + ' (second line)',
          moves=p6['moves'] + ' The same still picture holds, unchanged, through "What could they tell you about the meanings of the words?" (v3 P7 frame 58.9 s was pixel-identical, so v4 shows it once).')
D4['panels'].remove(p7)
# fresh_check_v4.md P23 OFF: balloon 2 + tag strip covered the order register (y 0.58-0.76) B019 is about.
# Code-only fix: keep-clear the guide/register (fresh check value); balloon 2 goes below the guide (felt/rim strip).
p23 = next(p for p in D4['panels'] if p['panel'] == 23)
p23['keepout'] = p23['keepout'] + [[0.15, 0.56, 0.88, 0.78]]
p23['low_band'] = [0.79, 0.985]
for b, a in A.items():
    bs = LIVE[b][0]
    D4['beats'][b] = dict(t0=a['t0'], t1=a['t1'], win=[a['t0'], a['t1']], beat_start=bs, beat_end=LIVE[b][1],
                          onset_local=round(a['t0'] - bs, 3), dur=a['dur'], voice=a['voice'], asset=a['asset'],
                          text=D3['beats'][b]['text'], asr=' '.join(w['w'] for w in a['words']))
    if a.get('overlap_s'): D4['overlaps'].append(f"{b} ends {a['real_end']} > next t0 {a['next_t0']} by {a['overlap_s']} s")
for p in D4['panels']:
    for x, y in p['asr_diff']: D4['audio_vs_locked'].append(f"{p['beat']} P{p['panel']}: locked '{x}' / ASR hears '{y}'")
p15 = next(p for p in D4['panels'] if p['panel'] == 15)  # Noema t-084 adopted ALLOC-1840: motion direction for the weakest panel
p15['moves'] += ' Adopted motion (Noema t-084, ALLOC-1840): the size guide slides in ON "choose the numbers more carefully" and is fully in by "in order by size"; no new label.'
json.dump(D4, open(H + '/desc_v4.json', 'w'), indent=1)
print('\n'.join(D4['asr_log'])); print('audio vs locked:', D4['audio_vs_locked']); print('overlaps:', D4['overlaps'] or 'none')
