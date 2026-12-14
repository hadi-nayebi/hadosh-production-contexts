#!/usr/bin/env python3
"""Unit 3 v5 description (U234-99, 2026-12-13). CLOCK = live v97 (12f52f4b), MIXED mode (default voice per clip from
work/u234-99/liveclock.json) + beat-local offsets (line onset - live beat start), so the PDF stays valid after the JSON
re-compartment (BRIEF UPDATE 16:12). Never reads voices.ravi.time.
Inputs (all in this dir, frozen copies):
  groundtruth/live_v97/words.json  faster-whisper small.en word times of every default-mode live clip B020..B037
                                   (asr_words.py, same model as work/u234-99/asr_live.py, word_timestamps=True)
  groundtruth/live_v97/beats.json  live beat windows (fragments b016-020..b036-040)
  groundtruth/live_v97/07815.png 07917.png 07956.png  live player frames (warm_png via render_slot, live tree)
  desc_v4.json                     panels/balloons/keepouts (stamped visuals)
Changes v4->v5: P23 merged into P22, P28 merged into P27 (show-once rule; identical stamped held frames), P30 picture =
live held frame 260.50 s (no proposal drawn), every time on the live clock, per-beat ASR-vs-locked check."""
import json, os, re, copy, difflib
H = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(H, 'groundtruth', 'live_v97')
D4 = json.load(open(os.path.join(H, 'desc_v4.json')))
W = json.load(open(os.path.join(G, 'words.json')))
BT = json.load(open(os.path.join(G, 'beats.json')))
LOCK = {}
for l in open(os.path.join(H, 'TRANSCRIPT_LOCKED.md')):
    m = re.match(r'^(B\d+[a-z0-9]*)\s{2,}(.+)$', l.strip())
    if m: LOCK[m.group(1)] = m.group(2).strip()
LOCK['B035.1'] = LOCK.pop('B035a'); LOCK['B036'] = LOCK.pop('B036s1')
norm = lambda s: [w for w in re.sub(r"[^a-z0-9' ]", ' ', s.lower().replace('\u2019', "'")).split() if w]
# clip -> beat by spoken content (liveclock's beat_of mislabels voice-025/-026 and the B032-05 / voice-031 straddles)
CLIPBEAT = {'voice-20': 'B020', 'voice-021': 'B021', 'voice-022': 'B022', 'voice-023': 'B023', 'voice-024': 'B024',
            'voice-025': 'B025', 'voice-026': 'B026', 'voice-027': 'B027', 'voice-028': 'B028', 'voice-029': 'B029',
            'take-30': 'B030', 'voice-031': 'B031', 'voice-b032-01': 'B032', 'voice-b032-02': 'B032',
            'voice-b032-03': 'B032', 'voice-b032-04': 'B032', 'voice-b032-05': 'B032', 'voice-b033-01': 'B033',
            'voice-b033-02': 'B033', 'voice-033b': 'B033', 'voice-034': 'B034', 'voice-035': 'B035',
            'voice-035-1': 'B035.1', 'voice-b036': 'B036', 'voice-b037': 'B037'}
# global word stream (absolute live seconds)
S = []
for c in W:
    for w, a, b in c['words']:
        for t in norm(w): S.append(dict(t=t, a=round(c['t0'] + a, 3), b=round(c['t0'] + b, 3), clip=c['clip']))
# --- panels v5
P = [copy.deepcopy(p) for p in D4['panels'] if p['panel'] not in (23, 28)]
by = {p['panel']: p for p in P}; old = {p['panel']: p for p in D4['panels']}
p22 = by[22]; p22['balloon_text'] = [old[22]['balloon_text'][0], old[22]['balloon_text'][1] + ' ' + old[23]['balloon_text'][0]]
p22['balloons'] = list(p22['balloon_text']); p22['text'] = ' '.join(p22['balloon_text'])
p22['merged'] = 'P23 merged in (v5): v4 P22 and P23 were the same stamped held frame (panels_v2b p22 = p23 byte-identical); one picture, both lines.'
p27 = by[27]; p27['beat'] = 'B034/B035'
p27['balloon_text'] = [old[27]['balloon_text'][0], ' '.join(old[28]['balloon_text'])]
p27['balloons'] = list(p27['balloon_text']); p27['text'] = ' '.join(p27['balloon_text'])
p27['merged'] = 'P28 merged in (v5; Noema NOEMA_XCHECK_U03.md): v4 P27 and P28 were the same stamped held frame (panels_v2b p27 = p28 byte-identical); one picture, both lines in reading order.'
p27['note'] = 'B034 question + B035 answer over one held picture'
# balloon clearance fixes (fresh_check_v5.md: gap to 'Longer history' must be >= 6 px native)
by[6]['keepout'][1] = [0.22, 0.33, 0.45, 0.445]
by[14]['keepout'][1] = [0.22, 0.315, 0.45, 0.43]
by[21]['keepout'][0] = [0.21, 0.315, 0.88, 0.47]
# re-check fresh_check_v5 (18:11): replace EVERY old label box in one pass (P9/P17/P22/P25/P30 were 2.9-5.7 px)
for _p in P:
    for _i, _k in enumerate(_p.get('keepout') or []):
        _r = [round(v, 3) for v in _k]
        if _r[:3] == [0.22, 0.34, 0.45] and _r[3] in (0.42, 0.43): _p['keepout'][_i] = [0.22, 0.315, 0.45, 0.43]
        elif _r == [0.21, 0.35, 0.88, 0.47]: _p['keepout'][_i] = [0.21, 0.315, 0.88, 0.47]
by[7]['keepout'][1] = [0.22, 0.315, 0.45, 0.445]  # re-check 4: P7 passed by 0.26 px; same margin as P6
by[19]['band'] = 0.34  # re-check 3 (fresh_check_v5): band 0.6 let balloon 2 drop into the plot over the loop/projections; keep both in the top band like P14/P17
for p in P: p['visual'] = 'frame'; p.pop('audio_owed', None); p['badge'] = None
# align locked panel tokens to the live word stream
ref = []
for p in P:
    for t in norm(' '.join(p['balloon_text'])): ref.append((p['panel'], t))
sm = difflib.SequenceMatcher(a=[r[1] for r in ref], b=[s['t'] for s in S], autojunk=False)
hit = {}
for blk in sm.get_matching_blocks():
    for k in range(blk.size): hit[blk.a + k] = blk.b + k
for p in P:
    idx = [i for i, r in enumerate(ref) if r[0] == p['panel']]
    m = [hit[i] for i in idx if i in hit]
    p['t0'], p['t1'] = S[m[0]]['a'], S[m[-1]]['b']; p['matched'] = f'{len(m)}/{len(idx)}'
    b = p['beat'].split('/')[0]; bs = BT[b][0]
    p['beat_start'] = bs; p['beat_local'] = [round(p['t0'] - bs, 3), round(p['t1'] - bs, 3)]
    p['clips'] = sorted({S[j]['clip'] for j in m}, key=lambda c: S[[k for k in m if S[k]['clip'] == c][0]]['a'])
    p['clock'] = 'live v97 (12f52f4b), mixed mode: clip start (liveclock.json) + faster-whisper word time; beat-local = t0 - live beat start'
    # live moment of the stamped picture: stamped frames are staging frames; staging->live = +2.7425 s over B021-B035
    p['frame_live'] = round(p['frame_t'] + 2.7425, 2) if p['panel'] not in (30, 31) else None
# P30 / P31: live frames
p30 = by[30]; p30['frame_live'] = 260.50; p30['img'] = 'p30.jpg'
p30['note'] = 'NEW BEAT B035.1 (Ravi take live): picture = live held frame'
p30['moves'] = ('LIVE (v97, frame checked 260.50 s, groundtruth/live_v97/07815.png): the picture is FROZEN from 255.97 s to 261.57 s '
                '(root film clock hold, time_insert) on the frame shown: full tag fan, speedboat tag held slightly right of its home, '
                'mid-slide. "So speed needs its own direction" plays over the frozen frame. At 261.57 s the hold ends and the rest of '
                'B035\'s move plays under "perpendicular to both. Can you find it?": at 263.90 s (07917.png) the speedboat tag is back '
                'at its home spot left of the houseboat tag (same x as P26/P27: the size slide returning), same camera. '
                'Nothing lifts or glints; no shimmer is in the film.')
p30['new_visual'] = 'live v97 frame 260.50 s (07815.png), frozen mid-slide; shimmer/glint PROPOSED only (separate note)'
p30['proposal'] = ('PROPOSED, not in the film (Hadi taste call, appendix 1): faint warm shimmer lifting off the speedboat tag on '
                   '"its own direction", Size/History labels glint on "perpendicular to both", ~1 s still on "Can you find it?".')
p31 = by[31]; p31['frame_live'] = 265.20
p31['moves'] = ('LIVE (v97, frame checked 265.20 s, 07956.png): B036\'s camera drop is under way while "You guessed it again." plays: '
                'low angle across the tray, the old tag fan still on it, 3D houseboat and speedboat, readout [6, 2]. The stamped '
                'panel picture is the staging B036 frame (cleared low tray, Size/History axes, [6, 2]); live keeps the tag fan during '
                'the drop (live B036 is a pre-lock build).')
p27['moves'] = ('Hold on the houseboat/speedboat pair (one held picture) while "Which one would you expect to move faster?" is asked; '
                'on B035 the speedboat chip pulses once on "SPEED-boat" (pulse-speedboat-b035) and dashed guides run from the size '
                'axis; the slide starts in the silence after "Where could that show on this map?".')
by[29]['moves'] = old[29]['moves'] + (' LIVE (v97): the root film clock freezes the picture at 255.97 s, inside "Its size or history changes" '
                  '(spoken to 257.72 s), so the slide is cut mid-move and its remainder plays only after the B035.1 hold (see P30).')
p22['moves'] = old[22]['moves'] + ' The canoe-hovercraft capsules stay lit through "Yet both are boats." and fade as B033 begins (live ~228.9 s).'
for p in P: p['frame_t_staging'] = p['frame_t']; p['frame_t'] = p['frame_live']; p['frame'] = round(p['frame_t'] * 30)
# beats: live windows, locked text, ASR per beat
beats = {}
for b in ['B021', 'B022', 'B023', 'B024', 'B025', 'B026', 'B027', 'B028', 'B029', 'B030', 'B031', 'B032', 'B033', 'B034', 'B035', 'B035.1', 'B036']:
    cl = [c for c in W if CLIPBEAT.get(c['clip']) == b]
    asr = ' '.join(' '.join(w[0] for w in c['words']) for c in cl)
    lock = LOCK[b] if b != 'B036' else 'You guessed it again.'
    a_t = norm(asr); l_t = norm(lock)
    if b == 'B021': a_t = a_t[4:] if a_t[:4] == norm('You guessed it right.') else a_t
    if b == 'B036': a_t = a_t[:len(l_t)]
    ops = [o for o in difflib.SequenceMatcher(a=l_t, b=a_t, autojunk=False).get_opcodes() if o[0] != 'equal']
    diff = ['%s locked "%s" -> live "%s"' % (o[0], ' '.join(l_t[o[1]:o[2]]), ' '.join(a_t[o[3]:o[4]])) for o in ops]
    # attach each diff only to the panel whose balloon holds the diffed locked word(s) (fresh_check_v5: P9a/P10/P22)
    for o, dtxt in zip(ops, diff):
        anchor = l_t[o[1]:o[2]] if o[0] != 'insert' else l_t[max(o[1] - 1, 0):o[1] + 1]
        own = [p for p in P if p['beat'].split('/')[0] == b and
               any(norm(' '.join(p['balloon_text']))[k:k + len(anchor)] == anchor for k in range(len(norm(' '.join(p['balloon_text'])))))]
        assert len(own) == 1, (b, dtxt, [p['panel'] for p in own])
        own[0].setdefault('asr_notes', []).append(dtxt)
    sp = [(c['t0'] + c['words'][0][1], c['t0'] + c['words'][-1][2]) for c in cl if c['words']]
    beats[b] = dict(win=BT[b][:2], text=lock, clips=[c['clip'] for c in cl], voice=[c['default_voice'] for c in cl],
                    speech=[round(sp[0][0], 3), round(sp[-1][1], 3)] if sp else None,
                    beat_local=[round(sp[0][0] - BT[b][0], 3), round(sp[-1][1] - BT[b][0], 3)] if sp else None,
                    asr=asr, asr_vs_locked=diff or ['exact'])
# overlaps (file spans and speech spans, mixed mode)
ov = []
cs = sorted(W, key=lambda c: c['t0'])
for a, b in zip(cs, cs[1:]):
    if a['t0'] + a['dur'] > b['t0'] + 1e-3:
        se = a['t0'] + a['words'][-1][2] if a['words'] else None; ss = b['t0'] + b['words'][0][1] if b['words'] else None
        ov.append(dict(prev=a['clip'], next=b['clip'], file_overlap=round(a['t0'] + a['dur'] - b['t0'], 3),
                       speech_gap=round(ss - se, 3) if se and ss else None))
D = dict(version='v5', panels=P, beats=beats, overlaps=ov,
         clock_note='live v97 (12f52f4b), mixed mode; times = clip start + ASR word time; beat_local = onset - live beat start (live fragments). Unit 3 = %.2f-%.2f s live.' % (by[2]['t0'], by[31]['t1']),
         merge_credit='Noema cross-check NOEMA_XCHECK_U03.md (n-900, 16:03 EST): balloons 33/33 == locked, descriptions 32/33 (P30); P27/P28 same picture -> merged in v5.')
json.dump(D, open(os.path.join(H, 'desc_v5.json'), 'w'), indent=1, ensure_ascii=False)
for p in P: print(f"P{p['panel']} {p['beat']} {p['t0']:.2f}-{p['t1']:.2f} local {p['beat_local']} {p['matched']} {p['clips']}")
for b, v in beats.items(): print(b, v['win'], v['speech'], v['beat_local'], v['voice'], v['asr_vs_locked'])
print('overlaps', ov)
