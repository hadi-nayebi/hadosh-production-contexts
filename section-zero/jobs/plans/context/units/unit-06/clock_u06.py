#!/usr/bin/env python3
"""CLOCK_TABLE.md: staging scene JSON beat windows (screen clock) vs ASR speech on the staging takes (same clock)."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); W = json.load(open(os.path.join(H, 'groundtruth/words.json')))
WIN = [('B057', 369.822687, 375.551312), ('B058', 375.551312, 382.624187), ('B059', 382.624187, 389.351666), ('B060', 389.351666, 396.05752),
       ('B061', 396.05752, 403.929207), ('B062', 403.929207, 411.055124), ('B063', 411.055124, 418.733228), ('B064', 418.733228, 426.135936),
       ('B065', 426.135936, 433.118249)]
L = ['# Unit 6 clock table (v1, 2026-12-13 ~00:20 EST)', '',
     'One clock = screen seconds of our staging film (work/u04-staging; fragments b056-060/b061-065 blob-exact to muse/sz-next fc85c6d). '
     'Beat windows = staging scene JSON beats[].start/end; speech = faster-whisper small.en words on each placed Ravi take (screen time = audio_runs time[0] + word time; groundtruth/words.json). '
     'Lead = speech start - window start; tail = window end - speech end. B059.1 has no window yet (row 10372); B060 plays the pre-lock take (AUDIO OWED). '
     'Fragment node times = film - 2.133333 (stated in every b056-065 node why); all times here are film/screen times.', '',
     '| beat | JSON window (s) | speech first-last word (s) | lead | tail | first / last word |', '|---|---|---|---|---|---|']
for b, a, z in WIN:
    ws = [w for w in W if w['beat'] == b]
    s, e = ws[0]['t0'], ws[-1]['t1']
    L.append(f"| {b} | {a:.2f}-{z:.2f} | {s:.2f}-{e:.2f} | {s - a:+.2f} | {z - e:+.2f} | {ws[0]['w']} / {ws[-1]['w']} |")
L.append('| B059.1 | (none: new beat, row 10372) | (no take) | | | |')
L += ['', 'Check: every panel frame time (panels_v1.json frame_t) lies inside its beat window; B059.1 sits at its proposed moment (B059/B060 seam).']
P = json.load(open(os.path.join(H, 'panels_v1.json'))); bad = []
for p in P:
    w = [x for x in WIN if x[0] == p['beat']]
    if w and not (w[0][1] <= p['frame_t'] < w[0][2]): bad.append(f"P{p['panel']} {p['beat']} {p['frame_t']}")
L.append('Panels outside their window: ' + (', '.join(bad) if bad else 'none'))
open(os.path.join(H, 'CLOCK_TABLE.md'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L[-14:]))
