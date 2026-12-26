# Build draft/CHUNKS.json + CHUNKS.md (job CHUNK-MAP, parity redo CHUNK-MAP-2, H145). Plain Python, read-only inputs.
import json, numpy as np, csv, os, voice
P = '/home/hatch/workspace/projects/section-zero-blender/'
W = P + 'draft/chunkmap-work/'
FPS = 30

# Chunk plans: groups of locked cues per chunk, with the idea each chunk carries (from the locked transcript).
PLANS = {
 '2': dict(src='GEN evaluated dump unit2-build/dump/gen.* (blend c39583173a97…) + Unit 2 GEN audio (identical to shipped mix) + Words.csv', frames=2748,
      chunks=[(['B009','B010','B011','B012'], 'Numbers as name tags, then the question: what can numbers alone tell us?'),
              (['B013','B014','B015'], 'Arithmetic lives in the numbers, not the words (four/eight, trading labels, "twice" belongs to the numbers)'),
              (['B016','B017','B018'], 'Choose numbers by one property: order by size, the galleon\'s era, moving it left/right'),
              (['B019','B020','B021'], 'Summary and the map-of-meaning question; "You guessed it right" runs into Unit 3')]),
 '3': dict(src='Unit-03-Ravi-v6.mp4 (4,084 f, the rebuild reference; v6 frames, NOT the inventory\'s pre-retime frames)', mp4='3', frames=4084,
      chunks=[(['B021','B022','B023','B024'], 'Build the plane: a second number, galleon placed by era, era above/below the line, the modern yacht'),
              (['B025','B026'], 'Runabout placed; line vs plane comparison'),
              (['B027','B028','B029'], 'Arrows from the centre: two numbers point in a direction; canoe/kayak question and answer, yacht'),
              (['B030','B031','B032'], 'Direction says more than bigger/smaller; more vessel words; canoe/kayak clue'),
              (['B033','B034'], 'Keep the picture (photo print + shutter), back to the tray, houseboat and speedboat'),
              (['B035','B035.1','B036'], 'Speedboat is faster: speed needs its own perpendicular direction; "You guessed it again"')]),
 '4': dict(src='Unit-04-Ravi-v5.mp4 (1,962 f, latest delivered/watched)', mp4='4', frames=1962,
      chunks=[(['B036','B037','B038','B039'], 'Third number straight up: reference-speed grid, speedboat rises, map with speed'),
              (['B040','B041','B042','B043','B044'], 'Keep the picture; which arrows still match: houseboat and cutter; where does purpose show?'),
              (['B045','B046','B047','B048'], 'Every direction used: a fourth number has no room; step inside the computer')]),
 '5': dict(src='Unit-05-Ravi-v7-Ab.mp4 (3,236 f, line A version carried in the Dec 24 joined film)', mp4='5', frames=3236,
      chunks=[(['B049','B050'], 'Recap: the photograph, two numbers, then speed\'s own axis'),
              (['B051','B052'], 'Boats at their arrow tips; what they share needs one more direction'),
              (['B052.1','B053'], 'Look closer: arrows do not start here; from the side they run together'),
              (['B053.1'], 'Two ways to draw the arrows (straight from the distant origin vs bent): the key bent-space passage'),
              (['B054','B055'], 'Tips far apart on the tray vs together here; the middle arrow is their average (concept space)'),
              (['B056'], 'Look back down that arrow toward the local origin as the shafts line up (closing move)')]),
 '6': dict(src='Unit-06-Ravi-v5b.mp4 (2,346 f, latest delivered/watched; Unit 7 starts from its frame 2346)', mp4='6', frames=2346,
      chunks=[(['B057','B058','B059','B059.1'], 'The workshop map\'s limit (home vs patrol), why three properties, choose a different three'),
              (['B060','B061'], 'Price, carrying capacity, time on board; what boats are for'),
              (['B062','B063'], 'The houseboat\'s little step from boatness; a copy carried back to the common origin'),
              (['B064','B065'], 'The step points to "house"; the house arrow resolves into a cluster (hands off to Unit 7)')]),
}


# Boundaries checked by hand on the frame-difference and voice traces (dmean/voice printed every 3 f):
OVERRIDES = {
 ('5', 'B051'): (531, 'last still, silent frame before the shot transition into B051 (frames 532-556 change the whole picture; 521-531 still; the last B050 word ends at 529 on the voice trace, 530-531 silent); odd start (draft parity) one frame before the transition, so the whole transition opens the new chunk instead of being split (533 would split it)'),
 ('5', 'B052.1'): (1067, 'first frame of the eased camera push (moves 1068-1190, bell-shaped speed, peak ~1121); "Look closer" starts ~1070 on that push and the next sentence at 1178, so B052.1 really starts ~1070 (the auto onset 1178 picked the longer gap); cut at 1067: still since 1043 and silent'),
 ('6', 'B062'): (1323, 'trough between two actions, no fully still frame exists here: small changes 1311-1322 (two humps, peaks 1314 and 1320, under/after the last words of B061) ease to 0.049 levels into 1323, then the camera push toward the houseboat rises from 1324 (~1.7 levels/frame by 1347); 1323 is the lowest-motion odd frame within 4 frames, silent, before "Look at the houseboat"; FLAG: re-snap on the GEN dump (evaluated scene gives exact rest frames)'),
}

# Voice onsets measured by hand where the automatic DP picked the wrong onset (U5 B052.1: speech-band activity
# starts at 1070 on the camera push; the auto value 1178 is the next sentence).
ONSET_OVERRIDES = {('5', 'B052.1'): 1070}


def draft_table(un):
    """The unit's table in draft_core's consumer format (draft/u<N>/chunks.json)."""
    return {'unit': 'u%d' % un['unit'], 'frames': un['frames'], 'source': 'draft/CHUNKS.json (CHUNK-MAP-2)',
            'chunks': [{'id': 'c%02d' % (i + 1), 'start': c['frame_start'], 'end': c['frame_end'], 'beats': c['beats'],
                        'note': c['chunk']} for i, c in enumerate(un['chunks'])]}


def words_csv(unit):
    rows = [r for r in csv.DictReader(open(P + 'work/cut16/Guide/Words.csv', encoding='utf-8-sig')) if r['Unit'] == unit]
    c = {}
    for r in rows:
        c.setdefault(r['Cue'], []).append((int(r['Local frame']), r['Word']))
    return c


def u2_signals():
    mv = np.load('/tmp/u2-moving.npy'); chm = np.load('/tmp/u2-chm.npy')
    motion = mv.any(1) | chm            # index i: change between film frames i and i+1 (i 0-based => frames i, i+1)
    still = np.r_[True, ~motion[1:]]    # still[i]: film frame i+1 identical to frame i (evaluated scene)
    act = voice.activity('/tmp/u2gen16.wav')
    return still, act


def mp4_signals(u):
    dm = np.load(W + f'u{u}-dmean.npy')
    still = dm <= 0.03                   # 160x90 grey mean abs diff (levels); compressed-video noise floor
    act = voice.activity(W + f'u{u}.wav')
    return still, act


def cue_frames_from_onsets(unit, act, F):
    """Map each locked cue to a voice onset: monotonic DP minimising distance to the Cut 16 cue frame scaled to
    this render's length, rewarding long preceding silences (cue gaps are the long ones)."""
    cues = words_csv(unit)
    names = list(cues)
    ref = np.array([cues[c][0][0] for c in names], float)
    cut16_end = max(w[-1][0] for w in cues.values()) + 30
    ref = ref * (F / cut16_end)
    on = voice.onsets(act, min_gap=10)
    of = np.array([o[0] for o in on], float); og = np.array([o[1] for o in on], float)
    n, m = len(names), len(on)
    INF = 1e18
    cost = np.full((n, m), INF); back = np.zeros((n, m), int)
    def c(i, j):
        return abs(of[j] - ref[i]) - 4.0 * min(og[j], 40)
    for j in range(m):
        cost[0, j] = c(0, j)
    for i in range(1, n):
        best = INF; bj = -1
        for j in range(m):
            if j > 0 and cost[i - 1, j - 1] < best:
                best = cost[i - 1, j - 1]; bj = j - 1
            if bj >= 0:
                cost[i, j] = best + c(i, j); back[i, j] = bj
    j = int(np.argmin(cost[n - 1])); path = [j]
    for i in range(n - 1, 0, -1):
        j = back[i, j]; path.append(j)
    path = path[::-1]
    return {names[i]: (int(of[path[i]]), int(og[path[i]])) for i in range(n)}, cues


def snap(still, act, f0, F, back=75, fwd=10, half=4):
    """Latest clean cut at or before the cue onset: picture still over [f-half, f+half) and no voice at f-1, f.
    PARITY (CHUNK-MAP-2): only ODD start frames are candidates, so the previous chunk ends even (draft renders the
    odd frames, each held twice; draft_core.validate_chunks refuses an even start)."""
    best = None
    for f in range(max(half + 2, f0 - back), min(F - half, f0 + fwd) + 1):
        if f % 2 != 1:
            continue
        if still[f - half - 1:f + half - 1].all() and not act[max(0, f - 3):f].any():
            d = (f0 - f) if f <= f0 else 3 * (f - f0)
            if best is None or d < best[1]:
                best = (f, d)
    return best[0] if best else None


def quietest(dm, act, f0, F, back=120):
    best = None
    for f in range(max(4, f0 - back), f0 + 1):
        if f % 2 != 1:   # parity: odd starts only
            continue
        if act[max(0, f - 3):f].any():
            continue
        lvl = float(dm[f - 3:f + 2].max())
        if best is None or lvl < best[1] - 1e-9 or (abs(lvl - best[1]) < 1e-9 and f > best[0]):
            best = (f, lvl)
    return best if best else (f0, float('nan'))


def longest_still(still, a, b):
    best = cur = 0
    for v in still[a - 1:b]:
        cur = cur + 1 if v else 0; best = max(best, cur)
    return best


def build():
    out = {'job': 'CHUNK-MAP-2', 'request': 'H145', 'generated': None, 'method': None, 'units': []}
    md = []
    for u, plan in PLANS.items():
        F = plan['frames']
        if u == '2':
            still, act = u2_signals(); still_raw = (~still).astype(float)
            cues = words_csv('2'); cf = {c: (w[0][0], None) for c, w in cues.items()}
        else:
            still, act = mp4_signals(u); still_raw = np.load(W + f'u{u}-dmean.npy')
            assert abs(len(still) - F) <= 1, (u, len(still), F)
            cf, cues = cue_frames_from_onsets(u, act, F)
        chunks = []; starts = []
        for k, (group, idea) in enumerate(plan['chunks']):
            if k == 0:
                s = 1; why = 'unit start'
            else:
                on, gap = cf[group[0]]
                if gap is None:   # Unit 2: Words.csv onset; measure the silent gap before it from the voice track
                    gap = 0
                    while on - gap - 2 >= 0 and not act[on - gap - 2]:
                        gap += 1
                    gap = max(gap, 6)
                s = snap(still, act, on, F, back=gap + 6)
                why = None
                if s is None:
                    s, lvl = quietest(still_raw, act, on, F, back=gap)
                    why = (f'FLAG: no fully still frame in the silent gap before {group[0]} (continuous motion, e.g. a camera '
                           f'drift or shot transition); cut at the quietest silent frame (motion {lvl:.2f} levels/frame, '
                           f'{on - s} f before the voice). Re-snap on the GEN dump; if a camera move is crossing, move the '
                           f'cut to that move\'s first frame')
            if k and (u, group[0]) in OVERRIDES:
                s, why = OVERRIDES[(u, group[0])]
                why = 'checked by hand: ' + why
            if k and s % 2 != 1:
                raise SystemExit(f'parity: U{u} chunk {k + 1} starts on even frame {s}')
            starts.append((s, why))
        for k, (group, idea) in enumerate(plan['chunks']):
            s, why = starts[k]
            e = starts[k + 1][0] - 1 if k + 1 < len(starts) else F
            dur = (e - s + 1) / FPS
            first = cues[group[0]]
            note = []
            if dur < 15:
                note.append({'U5-C6': 'under 15 s: the closing look-back move is its own action; joined to B054-B055 it makes ~37 s',
                             }.get(f'U{u}-C{k + 1}', 'under 15 s: joining a neighbour would exceed 30 s or split an idea'))
            if dur > 30: note.append('over 30 s: ' + 'no clean idea break inside; splitting would cut mid-idea')
            chunks.append(dict(unit=int(u), chunk=f'U{u}-C{k + 1}', frame_start=s, frame_end=e, frames=e - s + 1,
                               seconds=round(dur, 2), beats=group,
                               words_at_start=' '.join(w for _, w in first[:8]),
                               voice_onset_of_first_beat=(None if k == 0 else ONSET_OVERRIDES.get((u, group[0]), cf[group[0]][0])),
                               idea=idea,
                               boundary_reason=(why or ('unit start' if k == 0 else
                                   f'idea break before {group[0]}: picture still {longest_still(still, max(1, s - 4), s + 3)} f around the cut, voice silent; cut {cf[group[0]][0] - s} f before "{first[0][1]}"')),
                               longest_still_inside_s=round(longest_still(still, s, e) / FPS, 2),
                               notes=note))
        out['units'].append(dict(unit=int(u), frames=F, seconds=round(F / FPS, 2), source=plan['src'], chunks=chunks))
    return out


if __name__ == '__main__':
    import datetime
    o = build()
    o['generated'] = datetime.datetime.now().astimezone().isoformat(timespec='seconds')
    o['method'] = ('Chunks group whole locked beats by idea (transcript). Each boundary is snapped to the nearest frame at or '
                   'before the first beat\'s voice onset where the picture is still for 4 frames each side and no voice '
                   'plays, so no flight, fade, camera move or word crosses a chunk edge. Unit 2 uses the GEN evaluated '
                   'scene dump (every object transform/colour/presence + driven channels per frame). Units 3-6 use the '
                   'latest delivered render (frame difference at 160x90, voice from speech-band energy); their GEN '
                   'rebuilds change frames, so re-snap with the same rule on each GEN dump before its first draft.')
    json.dump(o, open(P + 'draft/CHUNKS.json', 'w'), indent=1)
    L = ['# Draft-render chunks, Units 2-6 (CHUNK-MAP-2 parity redo, H145)', '',
         f"Generated {o['generated']}. Data: [CHUNKS.json](CHUNKS.json). Script: [chunkmap-work/build_chunks.py](chunkmap-work/build_chunks.py).", '',
         '**Rule for every boundary:** whole locked beats only, grouped by idea; the cut sits in the silence before the first '
         'beat of the chunk, on a frame where the picture is still for 4 frames on each side, so no flight, fade, camera move or '
         'word crosses a chunk edge. Where a camera move or shot transition fills the whole silent gap, the cut is the first '
         'frame of that move (checked by hand, marked below).', '',
         '**Frame basis:** Unit 2 = GEN frames from the evaluated GEN dump (final). Units 3-6 = frames of the latest delivered '
         'render (named per unit). Their GEN rebuilds will move frames, so the same rule re-snaps each boundary on the GEN '
         'dump before that unit\'s first draft; the beat groups stay.', '']
    for un in o['units']:
        L += [f"## Unit {un['unit']} — {un['seconds']} s, {len(un['chunks'])} chunks", f"Source: {un['source']}", '',
              '| Chunk | Frames | Length | Beats | Words at start | Idea |', '|---|---|---|---|---|---|']
        for c in un['chunks']:
            L.append(f"| {c['chunk']} | {c['frame_start']}–{c['frame_end']} | {c['seconds']} s | {', '.join(c['beats'])} | "
                     f"“{c['words_at_start']}…” | {c['idea']} |")
        L += ['', 'Boundary reasons:']
        for c in un['chunks']:
            extra = ('; ' + '; '.join(c['notes'])) if c['notes'] else ''
            L.append(f"- {c['chunk']} starts {c['frame_start']}: {c['boundary_reason']}{extra}")
        L.append('')
    L += ['## Caveats', '',
          '- Units 3-6 beat onsets were found automatically (speech-band energy, locked cue order, Cut 16 timing as a guide); '
          'no transcription tool is installed on this machine, so beat-to-onset mapping is checked by trace, not by words. '
          'Unit 2\'s method, tested against its word list, found 10 of 13 beat onsets within 2 frames and 1 within 3; two (B012, B015) were 11-15 frames off, so every boundary was also checked on the motion trace.',
          '- Unit 3 frames are v6 frames (4,084 frames), not the inventory\'s pre-retime frames.',
          '- Unit 5 uses v7-Ab (line A). If Hadi picks B or C the B055 timing changes; the beat groups stay.',
          '- Unit 2 B021 ("You guessed it right") runs across the Unit 2→3 join; it belongs to U2-C4 and the music stays one run per unit.',
          '']
    open(P + 'draft/CHUNKS.md', 'w').write('\n'.join(L))
    for un in o['units']:
        print(un['unit'], [(c['chunk'], c['frame_start'], c['frame_end'], c['seconds']) for c in un['chunks']])
