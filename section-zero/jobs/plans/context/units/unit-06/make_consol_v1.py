#!/usr/bin/env python3
"""Unit 6 v1 consolidation (Unit 3 v2 weights, same item set as Unit 5) + appendix. Recomputed from this unit's files; never copied.
80% GATE (Hadi 2026-12-13 00:23, UNIT.md): any panel without an actual visual caps the total at 79.
argv: conf tot fc_evidence [collage_done collage_evidence]"""
import json, sys, os
H = os.path.dirname(os.path.abspath(__file__))
conf, tot, fc_ev = (int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]) if len(sys.argv) > 3 else (0, 21, 'not run yet')
COL, COLEV = (float(sys.argv[4]), sys.argv[5]) if len(sys.argv) > 5 else (0.7, 'not yet fresh-checked')
P = json.load(open(os.path.join(H, 'panels_v1.json'))); S = json.load(open(os.path.join(H, 'panel_plan_v1.json')))
NEWV = json.load(open(os.path.join(H, 'newvis_panels_v1.json')))
visual = [p['panel'] for p in P if os.path.exists(os.path.join(H, 'panels_v1', f"p{p['panel']:02d}.jpg"))]
no_visual = [p['panel'] for p in P if p['panel'] not in visual]
gen = [n for n in visual if S.get(str(n), 'code') != 'code']
comic_done = round(len(gen) / len(P), 2)
items = [
 dict(id='frames', label='Frames from our own player', weight=15, done=1.0, evidence='groundtruth/v1: 21 staging renders 371.4-432.5 s (capture2 --only via render_slot heavy lane, work/u04-staging copy; fragments b056-060/b061-065 blob-exact to muse/sz-next fc85c6d) + the same frames with only the skel-cap-b057..b065 caption nodes removed (nocap, scratch); INDEX.csv per panel = time, beat, frame, JSON path'),
 dict(id='words', label='Balloon words exact (locked transcript)', weight=10, done=1.0, evidence='balloons code-lettered from TRANSCRIPT_LOCKED.md (Hadi 23:53): 10 beats incl. B059.1, 21 panels, max 2 balloons, Unit 1 lettering module; locked text lettered on the AUDIO OWED B059.1/B060 panels'),
 dict(id='fresh_check', label='Panels vs frames: 0 content, 0 look issues', weight=14, done=round(conf / tot, 3), evidence=f'fresh_check (different fresh worker): {fc_ev}'),
 dict(id='description', label='Every line: real spoken time + what moves', weight=15, done=0.93, evidence='desc_v1.json: 21 panels, moves 21/21 from our frames + node why cue times (built / NEW VISUAL / film-today named on every new panel); ASR take times on 20/21 panels (B059.1 has no take: proposed slot 389.35-391.35 s); B060 times are the old take'),
 dict(id='clock', label='One clock (screen vs JSON times)', weight=10, done=0.9, evidence='CLOCK_TABLE.md: staging JSON beat windows vs ASR speech per beat, no panel outside its window; left: B059.1 has no window until row 10372 lands'),
 dict(id='comic', label='Comic-style restyle tested + applied', weight=15, done=comic_done, evidence=f'{len(gen)}/{len(P)} panels comic-restyled (template T) from their own frame or NEW VISUAL base; every word label / chip / slot strip restored pixel-exact from the panel\'s own picture (grade_v1_u06.py RESTORE); 14 generator calls; P01/P04/P12/P13/P19 fell back to the deterministic code cel pass of their own frame after generator ghosts failed fresh checks v1b/v1c (PROMPTS.md verdicts)'),
 dict(id='collage', label='Final pages as a real comic collage', weight=10, done=COL, evidence=f'4 collage pages (big key panel + 2 small + a row, big side alternates, full uncropped 16:9) = the storyboard; all 21 panels; every comic image appears once (no 2x2 repeat); {COLEV}'),
 dict(id='noema', label='Cross-check of merged PDF', weight=5, done=0.0, evidence='Noema has not cross-checked Unit 6 v1 yet'),
 dict(id='transcript', label='Transcript locked by Hadi', weight=5, done=1.0, evidence='Hadi 23:53 EST: TRANSCRIPT_LOCKED.md (v3)'),
 dict(id='approval', label='Hadi approval', weight=1, done=0.0, evidence="Hadi's last 1%"),
]
raw = sum(i['weight'] * i['done'] for i in items)
gate = f'80% gate: {len(visual)}/{len(P)} panels have an actual visual (15 staging frames + {len(NEWV)} NEW VISUALS)' + (f'; NO VISUAL on {no_visual} -> capped at 79' if no_visual else '; gate passed')
C = dict(unit='unit-06', version='v1', items=items, raw=round(raw, 1), gate=gate, cap79=bool(no_visual),
 eta_final_est="v2 after Hadi's visual stamp (est.)",
 cover_note='Boundary confirmed 23:29 · transcript LOCKED 23:53 · frames = our staging player · 6 NEW VISUAL panels where the film has no picture yet',
 left=['Hadi: stamp the visual layer, including the 6 NEW VISUAL panels (slot machine, new axes, copy-and-grow, house cluster)',
  'Audio: B059.1 new take + B060 locked take (row 10372); then re-time P8-P10 from the new takes',
  'Film gaps (not PDF gaps): B059.1 slot + slot machine, B060 new axis names, B063 copy/grow (LAYER-B063-2), B065 cluster not built; placeholder captions everywhere',
  'Noema cross-check of this PDF',
  "Hadi's last 1%"])
json.dump(C, open(os.path.join(H, 'consolidation_v1.json'), 'w'), indent=1)
A = [
 ('Boundary', 'Unit 6 = B057 "Our workshop map had a limit." … B065 "The direction we followed was its average." incl. new B059.1 ("So let\'s choose a different three." + ~2 s dial roll). Boundary confirmed by Hadi 23:29; transcript LOCKED 23:53 (v3, 10 beats). Unit 7 opens at B066 (433.12 s).'),
 ('Ground truth', 'Our staging player only: work/u04-staging/system; fragments b056-060.json and b061-065.json blob-exact to muse/sz-next head fc85c6d (goal hidden_files/stage/state.json); the root differs only by Unit 1 clock/cue rows, so the Unit 6 picture is unchanged.'),
 ('Placeholder captions (nocap)', 'Every Unit 6 frame carries a white skeleton caption. For restyle input and balloon placement the same frames were rendered from a scratch copy (work/u06-pdf/nocap) with only the skel-cap-b057…b065 nodes removed (b056-060 16→12 nodes, b061-065 14→9). Never staged.'),
 ('NEW VISUAL panels (Hadi 00:23)', 'P8 (B059.1 slot machine rolling), P9 (B060 dials landed, axes renamed price / carrying / time on board), P16-P17 (B063 copy of the step to the common origin, then growing), P20-P21 (B065 house arrow resolving into a 13-arrow cluster, the followed direction = its average). Built by code (newvis_u06.py) from our own frames (P7, P11, P15, P19 and the void) and staging JSON geometry (fan origin 551.2/396.8, boatness tip 717.2/378.6, houseboat tip 928.4/194.2, house arrow 278.0/510.1 → 421.3/208.5), then comic-restyled like every panel. Sources: HADI_WALKTHROUGH_20261211-1352.md §13-14, assets-intake/computer/purpose_return.py (groups sport/patrol/transport/home; house cluster spread), TRANSCRIPT_LOCKED.md. Labelled on every page; the description says what the film shows today.'),
 ('Clock', 'Screen seconds = staging scene JSON beat windows (B057 369.82 … B065 433.12) + ASR word times of the placed Ravi takes (faster-whisper, groundtruth/words.json). Fragment node time = film − 2.133333. CLOCK_TABLE.md lists both per beat.'),
 ('Audio owed', 'Every staging take matches the locked text word for word except B060 (old line: "Here we can choose a different view, group the boats by purpose, and similar directions now mean similar uses.") and B059.1 (no take). Row 10372 TX-U06-LOCK.'),
 ('Words never redrawn', 'The generator may not change a word: after grading, every label / chip / ceramic / slot-strip box (staging JSON node boxes, +8 px) is copied back pixel-exact from the panel\'s own picture (restore_boxes_v1.json).'),
 ('Beat ids', 'Point numbers for inserted beats (B059.1), never letters (Hadi 23:08, BEAT_IDS.md).'),
 ('Sources for PROPOSED ideas', 'context/B057…B065.md curiosity / proposed lines, HADI_WALKTHROUGH_20261211-1352.md §13-14, purpose_return.py, plans/B061-065.md. None of the proposed motion is in the video.'),
]
json.dump(A, open(os.path.join(H, 'appendix_v1.json'), 'w'), indent=1, ensure_ascii=False)
tot_s = min(raw, 79.0) if no_visual else raw
print(round(raw, 1), '->', round(tot_s, 1), gate, 'comic', comic_done)
