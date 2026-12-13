"""Recompute consolidation_v2.json from evidence files (honest page-1 score, v1 categories and weights). usage: score_v2.py <confirmed>/<total>"""
import json, sys, os
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); C = json.load(open(os.path.join(H, 'consolidation_v2.json')))
c, t = map(int, sys.argv[1].split('/')); D = json.load(open(os.path.join(H, 'desc_v2.json'))); P = D['panels']
asr = sum(1 for p in P if p.get('clock', '').startswith('ASR')); keep = sum(1 for p in P if p['keepout'])
E = {'frames': (1.0, "groundtruth/v1 p01-p25 (19:17) + groundtruth/v2 p20a/p21a in-window frames (capture2 --only 3090,3240, 21:00 EST); every panel frame now inside its spoken window"),
 'words': (1.0, "balloons lettered by code from TRANSCRIPT_v1.md (LOCKED 19:19); transcript_check.py: 28 sentences, 26 panels, 0 defects (desc_v2_check_2113.md)"),
 'fresh_check': (c / t, f"fresh_check_v2.md (fresh worker, 21:23 EST): 19/26 CONFIRMED, 7 OFF, 0 MISSING; 7 fixed by grade_v2 (felt+rim from frame, P3 label, P21 board, P23 wood) and re-checked by another fresh worker (fresh_recheck_v2.md, 21:32): P3, P21 now CONFIRMED -> {c}/{t}; P5/P10/P12/P14/P23 still OFF for invented felt specks/dots/glow (content all correct) + P5 'galleon' n smear"),
 'description': (0.95, f"desc_v2.json: 26 panels, moves 26/26 from our frames (existing motion), ASR word times {asr}/26 (P14 slot only: line not recorded), keepouts {keep}/26 (tools/keepouts_v2.py), PROPOSED motion only on P14 (new line) and labelled so"),
 'clock': (0.95, f"one clock: groundtruth/CLOCK_TABLE.md (row 9166, re-verified row 9298: 0 mismatches) + ASR word times (faster-whisper small.en on the exact scene clips, groundtruth/ASR_WORDS.json): screen = clip start + word time on {asr}/26 panels; left: P14 time is a slot until its take exists"),
 'comic': (0.95, "26/26 panels restyled from their own frame (17 regenerated v2 + 2 new in-window, prompts in PROMPTS.md before each call) + grade_v2.py frame-driven pass (colour, rim, teal ink, felt, exact-content patches); small: P13 'anything' outline fades at right"),
 'collage': (0.85, "5 collage pages (collage_u02.py): Unit 1 standard - big key panel + 2 small + bottom row, alternating sides, number+beat+time strip in a clear corner, balloons by lettering.place with keep-outs, full uncropped 16:9 frames; not yet fresh-checked by another worker"),
 'noema': (0.3, "credited in desc_v2 merge_credit: her boundary position and her B015 arithmetic-line note (adopted as P14 slot, audio owed); her 6998 desc not on this machine and GitHub reads capped, so no line-by-line diff; her cross-check of this PDF still open"),
 'transcript': (1.0, "Hadi 19:19 EST: TRANSCRIPT_v1.md locked incl. B015 arithmetic line"),
 'approval': (0.0, "Hadi's last 1%")}
for it in C['items']: it['done'], it['evidence'] = E[it['id']]
C['score'] = round(sum(it['weight'] * it['done'] for it in C['items']), 1)
C['cover_note'] = f"Boundary agreed 18:59 · transcript LOCKED 19:19 · frames = our player · fresh check {c}/{t} · 80% visual checkpoint"
C['eta_final_est'] = "v3 after Hadi's visual stamp/feedback (est. under 1 h of work once feedback is in; est., not a commitment)"
C['eta_note'] = "open: B015 audio take (row 8954) then re-time P14; Noema cross-check; fresh check of collage pages; Hadi's 1%"
C['left'] = ["Hadi: stamp the visual layer or give feedback (80% checkpoint, 20:36 rule)",
 "Audio take for the locked B015 arithmetic line (row 8954), then re-time P14 from its own take",
 "Noema cross-check of this PDF + line-by-line diff of her 6998 desc once it can be read",
 "Felt clean-up on P5/P10/P12/P14/P23 (invented specks, dot band, glow; content already correct) + P5 galleon n, then recheck",
 "Fresh-worker check of the 5 collage pages", "P13 'anything' tag outline (small)", "Hadi's last 1%"]
json.dump(C, open(os.path.join(H, 'consolidation_v2.json'), 'w'), indent=1, ensure_ascii=False); print('score', C['score'])
