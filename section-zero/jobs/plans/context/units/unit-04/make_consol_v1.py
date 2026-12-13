#!/usr/bin/env python3
"""Unit 4 v1 consolidation (Unit 1 weights, Unit 2 item set) + appendix. fresh_check filled from fresh_check_v1.md counts (argv)."""
import json, sys, os
H = os.path.dirname(os.path.abspath(__file__))
conf, tot, fc_ev = (int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]) if len(sys.argv) > 3 else (0, 18, 'not run yet')
COL, COLEV = (float(sys.argv[4]), sys.argv[5]) if len(sys.argv) > 5 else (0.7, 'not yet fresh-checked')
items = [
 dict(id='frames', label='Frames from our own player', weight=15, done=1.0, evidence='groundtruth/v1: 24 staging renders 250.9-316.0 s (capture2 --only, work/u04-staging, fragments blob-exact to muse/sz-next 92fbad7), INDEX.csv time/beat/JSON path; every panel frame inside its spoken window'),
 dict(id='words', label='Balloon words exact (locked transcript)', weight=10, done=1.0, evidence='balloons code-lettered from TRANSCRIPT_LOCKED.md (Hadi 21:03): 13 beats + hinge-in, 18 panels, max 2 balloons, Unit 1 lettering; locked text lettered on the 3 audio-owed panels'),
 dict(id='fresh_check', label='Panels vs frames: 0 content, 0 look issues', weight=14, done=round(conf / tot, 3), evidence=f'fresh_check_v1.md (different fresh worker): {fc_ev}'),
 dict(id='description', label='Every line: real spoken time + what moves', weight=15, done=0.95, evidence='desc_v1.json: 18 panels, moves 18/18 from our frames (existing motion incl. skeleton cards named), ASR word times 18/18 (faster-whisper small.en on the staging mix, groundtruth/words.json), keepouts 18/18, one PROPOSED motion idea per beat (13/13) sourced and labelled; left: old audio on 3 lines means 3 spans will move when row 9551 lands'),
 dict(id='clock', label='One clock (screen vs JSON times)', weight=10, done=0.8, evidence='screen clock = staging scene JSON beat windows + ASR words on the rendered mix; panel frames from the same clock; left: no CLOCK_TABLE.md row-by-row JSON vs screen diff yet (final_script.json times are NOT the screen clock: noted)'),
 dict(id='comic', label='Comic-style restyle tested + applied', weight=15, done=0.95, evidence='12 panels restyled from their own frame (prompts in PROMPTS.md before each call, rejected calls logged) + grade_v1_u04.py colour pass + fix_v2.py exact-content patches from our frames (P4, P5, P7, P8, P9, P14-P17, from fresh_check_v1/v2 findings); reuse panels documented; fresh_check_v3/v4/v5: 18/18 CONFIRMED; left: long arrows on P7-P9 slightly greener than the frame (look note, not counted)'),
 dict(id='collage', label='Final pages as a real comic collage', weight=10, done=COL, evidence=f'4 collage pages (Unit 2 collage_u02 layout: big key panel + 2 small + row, big side alternates, full uncropped 16:9 frames, number+beat+time tag in the clearest corner, the same code-placed balloons scaled); {COLEV}'),
 dict(id='noema', label='Cross-check of merged PDF', weight=5, done=0.0, evidence='Noema cross-check of this PDF still open'),
 dict(id='transcript', label='Transcript locked by Hadi', weight=5, done=1.0, evidence='Hadi 21:03 EST: TRANSCRIPT_LOCKED.md'),
 dict(id='approval', label='Hadi approval', weight=1, done=0.0, evidence="Hadi's last 1%"),
]
C = dict(unit='unit-04', version='v2', items=items,
 eta_final_est='v2 after Hadi\'s visual stamp/feedback (est., not a commitment)',
 cover_note='Boundary confirmed ~20:45 · transcript LOCKED 21:03 · frames = our staging player · 80% visual checkpoint',
 left=['Hadi: stamp the visual layer or give feedback (80% checkpoint, 20:36 rule)',
  'Audio: locked takes for B036 s2, B038 s2-3, B044 (row 9551 TX-U04-LOCK), then re-time P2/P6/P13 from the new takes',
  'Collage pages: fix what the fresh check found',
  'Noema cross-check of this PDF',
  'Balloon clearance: 4 storyboard + 8 collage spots within 2 px of a tag/stem (fresh_check_v5.md: P8, P10, P13, P14 storyboard; P8, P10, P13, P14, P15, P18 collage) -> require >=4 px gap, re-check',
  'CLOCK_TABLE.md: JSON vs screen time per beat',
  'Film gaps (not PDF gaps): B043 has no picture (black skeleton card), placeholder captions on B044/B047/B048, no moves in B045-B047, no camera move into the computer at B048',
  'B044 placeholder wav in the measurement copy differs from staging sha (mix unproven for that line)',
  "Hadi's last 1%"])
json.dump(C, open(os.path.join(H, 'consolidation_v1.json'), 'w'), indent=1)
A = [
 ('Boundary', 'Unit 4 = hinge-in "You guessed it again." (Unit 3 last line) + B036 s2 … B048 "Let\'s step inside the computer and look at our map another way." (hinge-out). Confirmed by Hadi ~20:45; transcript locked 21:03. Unit 5 opens at B049.'),
 ('Ground truth', 'Our staging player only: work/u04-staging/system copy of muse/sz-next (state.json head 92fbad7, batch 20:50:30), all fragments blob-sha exact; frames by capture2 --only, one render at a time under nice. Not the old cut, not generated images.'),
 ('Clock', 'Screen seconds = staging scene JSON beat windows (B036 250.17 … B048 314.81) + ASR word times on the rendered mix (capture2 --audio-only 248-336 s, voice mixed). final_script.json times (B036 255.55 …) are a different clock and are not used.'),
 ('Audio owed', 'B036 s2, B038 s2-3 and B044 still play the pre-lock wording on staging (ASR confirmed). Balloons show the LOCKED text; panels tagged AUDIO OWED until row 9551 (TX-U04-LOCK) lands.'),
 ('Skeleton convention', 'Where the video shows a white placeholder caption (B043 black card, B044, B047, B048), the comic does not draw the placeholder: its words are the balloon, and the panel carries the tag "SKELETON on screen". P11/P12 show the real black card with its caption masked.'),
 ('Balloon placement', 'Balloons are placed by code only where our own frame has no sharp content (edge mask of the frame, build_pdf_u04.place_zones) and outside keep-outs; on the 13-tag frames the only free still areas are the blurred window and the tray front / table below the tags, so balloons sit there. Two sentences of one beat are lettered as one balloon when two do not fit (P4, P6). P8 shows 279.33 s (print shrinking) because the full-frame snapshot at 278.6 s leaves no free background.'),
 ('Reuse', 'P15/P16/P17 reuse the P14 comic (frames pixel-identical or differing only by the placeholder caption); P13/P18 reuse P10 (differ only by placeholder caption/skeleton tag, mean |Δ| ≈2.2/255 on 2-3% of pixels). Documented in PROMPTS.md.'),
 ('Unproven', 'assets/audio/voice/placeholder-ravi/B044_ravi.wav in the measurement copy differs from the staging sha; the B044 timing (294.16-294.96 s) is from that mix.'),
 ('Sources for PROPOSED ideas', 'HADI_WALKTHROUGH_20261211-1352.md (Hadi 2026-12-11 13:52), HADI_ARC_20261211-1635.md ARC-4/5, 13-arrow rule (Hadi 2026-12-11 16:47), scene JSON beat notes, context/B0xx.md PROPOSED sections. None of the proposed motion is in the video.'),
]
json.dump(A, open(os.path.join(H, 'appendix_v1.json'), 'w'), indent=1, ensure_ascii=False)
print(round(sum(i['weight'] * i['done'] for i in items), 1))
