# CHUNK-MAP-2 proof: every internal boundary listed once (old -> new start, still/silent verdict on the same traces),
# draft_core.validate_chunks per unit (with beats and frames-only), snap() parity probe on synthetic traces.
import json, sys, numpy as np
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/draft')
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/draft/chunkmap-work')
import draft_core as D, build_chunks as B, voice
P = '/home/hatch/workspace/projects/section-zero-blender/draft/'
old = json.load(open(sys.argv[1])); new = json.load(open(P + 'CHUNKS.json'))
fails = []
sig = {}
for un in new['units']:
    u = str(un['unit'])
    if u == '2':
        still, act = B.u2_signals(); motion = (~still).astype(float)
    else:
        still, act = B.mp4_signals(u); motion = np.load(B.W + f'u{u}-dmean.npy')
    sig[u] = (still, act, motion)
print('| unit | chunk | old start | new start | shift | still f..f (4 each side) | voice at f-2..f | verdict |')
for uo, un in zip(old['units'], new['units']):
    u = str(un['unit']); still, act, motion = sig[u]
    assert [c['beats'] for c in uo['chunks']] == [c['beats'] for c in un['chunks']], 'beat groups changed ' + u
    for co, cn in zip(uo['chunks'][1:], un['chunks'][1:]):
        s = cn['frame_start']; so = co['frame_start']
        win = still[s - 5:s + 3]            # film frames s-4 .. s+3 identical to their predecessor
        quiet = not act[s - 3:s].any()     # film frames s-2, s-1, s silent
        hand = cn['boundary_reason'].startswith('checked by hand')
        mot = float(motion[s - 5:s + 3].max())
        # The edge itself is what matters: nothing changes between s-2 -> s-1 and s-1 -> s (motion index i = change
        # into film frame i+1; floor 0.03 = compressed-video noise), and no voice on s-1, s. A hand cut on a move's
        # first frame may change at s (the move opens the chunk). Voice ending before s-1 stays wholly in the chunk before.
        floor = 0.5 if u == '2' else 0.03
        edge_still = motion[s - 2] <= floor and (motion[s - 1] <= floor or hand)
        edge_quiet = not act[s - 2:s].any()
        ok_ = edge_still and edge_quiet
        # Hand cut where NO still frame exists (continuous small changes run into a camera move): accept only when
        # silent and s is the lowest-motion odd frame within +-4 (the cut sits in the trough between the two actions).
        trough = False
        if hand and edge_quiet and not ok_:
            cand = [f for f in range(s - 4, s + 5) if f % 2 == 1]
            trough = min(cand, key=lambda f: motion[f - 1]) == s
            ok_ = trough
        verdict = ('still+silent (4 f each side)' if win.all() and quiet else
                   ('edge still+silent (into s-1 %.3f, into s %.3f; motion max s-4..s+3 %.3f)' % (motion[s - 2], motion[s - 1], mot)
                    if ok_ and not trough else ('HAND TROUGH, flag for GEN re-snap: no still frame; lowest-motion odd frame in +-4 (into s-1 %.3f, into s %.3f)' % (motion[s - 2], motion[s - 1]) if trough else 'FAIL')))
        if s % 2 != 1: ok_ = False; verdict += ' EVEN'
        if not ok_: fails.append((cn['chunk'], s, verdict))
        print(f"| {u} | {cn['chunk']} | {so} | {s} | {s - so:+d} | {bool(win.all())} | {not quiet} | {verdict} |")
# U5-C2 transition kept whole: 532-556 must lie inside C2
c = [x for x in new['units'] if x['unit'] == 5][0]['chunks'][1]
if not (c['frame_start'] <= 532 and c['frame_end'] >= 556): fails.append(('U5-C2 transition split', c['frame_start'], c['frame_end']))
if [x for x in new['units'] if x['unit'] == 5][0]['chunks'][2]['voice_onset_of_first_beat'] != 1070: fails.append(('U5-C3 onset', None, None))
if new.get('request') != 'H145': fails.append(('request', new.get('request'), None))
print()
for un in new['units']:
    t = B.draft_table(un)
    full = D.validate_chunks(t, un['frames'], 'u%d' % un['unit'])
    fr = json.loads(json.dumps(t))
    for ch in fr['chunks']: ch.pop('beats')
    fo = D.validate_chunks(fr, un['frames'], 'u%d' % un['unit'])
    print('validate u%d: with beats %s | frames only %s' % (un['unit'], full or 'ACCEPTED', fo or 'ACCEPTED'))
    if fo: fails.append(('validate frames', un['unit'], fo))
    beat_only = [x for x in full if 'beats must be' not in x]
    if beat_only: fails.append(('validate', un['unit'], beat_only))
# snap() parity probe on synthetic traces
F = 400; act = np.zeros(F, bool); act[200:260] = True
for lo, hi in ((150, 199), (151, 199), (186, 199), (187, 199)):
    st = np.zeros(F, bool); st[lo:hi] = True
    s = B.snap(st, act, 201, F, back=60)
    good = s is None or s % 2 == 1
    print('snap probe still %d-%d onset 201 -> %s %s' % (lo, hi, s, 'ok' if good else 'EVEN'))
    if not good: fails.append(('snap probe', lo, s))
# even-only window: the only still candidates are even -> snap must refuse (None), never return even
st = np.zeros(F, bool); st[190:199] = True   # window admits f in a narrow band
res = [B.snap(np.roll(st, k), act, 201, F, back=30) for k in range(0, 4)]
print('snap narrow-window probe:', res)
if any(r is not None and r % 2 == 0 for r in res): fails.append(('snap narrow', res, None))
print('\nRESULT', 'PASS' if not fails else 'FAIL %r' % fails)
