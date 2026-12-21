# Verdict U7 second half B073 B075.1 B072 B078 B081 B082 B079 — FAIL 38/100 (2026-12-20 19:18 EST)

reviewer: independent non-maker build-review worker (session 2a781d12), review only, U6+ hold respected, nothing built/landed/published
subject: staging sz-next e10e83daf10 fragments b072-075a.json (blob a8e51c5fb224) + b076-080.json (blob 2dd516485ca8; live 06aeee5169f6 differs, extra skel-cap-b079.2/.3/.4)
reference: approved U7 PDF v17 final sha256 b9b91e981e420c1c3e021e1c129ce268b75adb7c58b014c8c4fda1f680420248 pp.11-18 (P105/P13-P23/P106/P108) + CHOREOGRAPHY.md move B + locked transcript lines 99-113. No HADI_DESCRIPTION.md for U7.
evidence: ~/workspace/scratch/build-review-u7-second/ (beat-nodes.txt, entry-sheet-evidence.jpg, pdf-p11-18.jpg, nodes-local.txt)
- `evidence/B073/16468.png` sha256 `c96fe42f514f5421919c966dfbb8b6682954198c33743d926263c84eb32b9a0c` (t=548.9s) P13 plate held, house/houseboat tags
- `evidence/B075.1/16610.png` sha256 `a3272fcf4b6a0dd4f58ce998aa0a5f52530b93bd2eef11f74d9da9c56261dbd0` (t=553.7s) doubled sport/patrol tags at entry dissolve
- `evidence/B072/16748.png` sha256 `bace568e1a364b4a92509e414d07ee9630b561be6b90cff2e483b6a2da820661` (t=558.3s) ghost boat spread right of P16 frame
- `evidence/B078/16900.png` sha256 `6558c9d68d7b121eae6adac951c04fbc559ce7ef64c569a7ea3d25c373b614f3` (t=563.3s) P17 plate, size/age/speed tags
- `evidence/B081/16970.png` sha256 `af5ac7ccc4ff9509df4e483787b17ec5d029fcc2d4e4719b26b4bfb989f69104` (t=565.7s) P18 entry, from-nature label
- `evidence/B082/17214.png` sha256 `d73c28f706ca15eba8f0e3eddc63f3e26af44db01b3ce45a61a90d3c1ad32621` (t=573.8s) doubled family labels at entry
- `evidence/B079/17429.png` sha256 `c02f41a7500def3b96844cac030418c62758cd083c65669af00c890ae14e3134` (t=581.0s) double arrow sets, no tags
- `evidence/B079/17531.png` sha256 `123b6b3a8f4443d7b673738529c25ab1863f88f032e7588c8cac30d094b4e3d8` (t=584.4s) P108 handover held ~0.8s

## Per-beat verdicts (all FAIL, structural)
- B073 FAIL — P12/P105-strip/P13/P14 full-frame plates cross-dissolved, scale 1.03->1.0; no arrow/step object, no camera.
- B075.1 FAIL — P14->P15 plates; entry frame shows two sport + two patrol tags (553.7s).
- B072 FAIL — P15->P16 plates; ghost spread at entry (558.3s); one-origin brightening is a dissolve, not arrows tracing back.
- B078 FAIL — P16/P107-strip/P17 plates; size/age/speed do not grow from origin, they fade in baked; legacy vector paths also in film layer.
- B081 FAIL — P17->P18->P19->P20 plates; directions never regroup/swing, family labels baked into plates.
- B082 FAIL — P20->P21 plates; doubled family labels at entry (573.8s).
- B079 FAIL — P21->P22->P23->P106-strip->P108 plates; double untagged arrow sets 581.0s (confirms U7-B079-R3); P108 lands 583.9s, held ~0.8s vs PDF P106 ~3s orbit; no orbit.

## Why (R-SYSTEM / R-MOTION-LEVEL / asset kind)
Every beat node is a 1280x720 plate+overlay group (assets/unit-07/lib/u07-pNN-plate.png + -overlay.png) with opacity dissolve 0.25-0.5s and linear scale 1.03/1.02->1.0. No arrow, step, tag or family label is its own asset; the 13 directions are baked into each panel picture. Move B (one pull-back + one-way orbit, never zoom in, P9-P23) is not built: scale-down on stills fakes pull-back, orbit absent, arrows jump between panel positions at each dissolve. Asset kind wrong: persistent arrows under moving camera = one Blender scene (u7-arrow-set design, frames parked 282/1238), tags 2D pinned to 3D anchors; plates are reference only. Extra animation: none added beyond dissolves/scale; nothing to remove. Transcript lines all present, order correct; held frames match PDF panels closely (hence 38 not lower, cf U6 audit FAIL 35 same pattern).
Motion plot: NOT obtained — capture lock queued 25 min behind first-half reviewer capture (501-552s, 720/1531 frames at check); killed own run rather than block. Doubles above are visible in gate evidence frames; a plot is still owed on rebuild, declared move u7-move-b-pullback in MOVES.json (subject empty).

## Ordered fix list (after Units 1-5 perfect, hold lifts)
1. Resume parked u7-arrow-set Blender scene (282/1238 frames) as ONE scene/camera for move B: pull-back then one-way orbit, arrows persistent objects, steps grow/travel, regroup by swinging directions.
2. Tags + family labels as 2D overlays pinned to 3D anchors, accumulating, never baked; delete legacy vector path layer in b076-080 film nodes.
3. P108 handover held ~3s orbit end, pixel-matched to U8 entry; seams B076->B073 and B079->B079.1 entry frames.
4. Declare subject in MOVES.json, motion_check whole move B + eye-check doubles, non-maker review, land one batch <=140 files/part JSON last.
Do not count any of these 7 beats. Census U7 0/13 stands.
