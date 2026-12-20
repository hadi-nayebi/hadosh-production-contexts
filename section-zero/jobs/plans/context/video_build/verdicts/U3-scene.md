# Verdict U3-SCENE-SR — FAIL (5/6 scenes PASS, U3-S3 FAIL on B027)

- verdict_id: U3-SCENE-SR
- scope: scenes U3-S1 (B022–B023), U3-S2 (B024–B026), U3-S3 (B027–B030), U3-S4 (B031–B033), U3-S5 (B034–B035.1), U3-S6 (B036 hinge)
- reviewer: SR-U3U4 (independent non-maker Ravi worker, session 23c4dd51; did not build beats, scene/unit nodes, or prior captures)
- reviewed_at: 2026-12-19 21:28 EST
- staging: local staging tree, root scenes[]/units[] merged, capture from staging player with scene+unit nodes active (vb_slice + capture2.py --only, rc 0, capture lock wait 335 s)
- capture: 89 frames B021z–B049a, per beat start+0.3/mid/end-0.3 plus B027/B044/B048 openings (+0.07 s); evidence hidden_files/video_build/evidence/scene-review-u3u4/ (sheet-U3-S1..S6.jpg, sheet-seams.jpg, sheet-fails.jpg, plan.json, hashes.json; frame PNGs ~/workspace/scratch/scene-review-u3u4/frames/)
- checker: build_gate.py unit-03.json (registry plans/context/assets/registry.json) PASS exit 0
- asset kind: scene/unit nodes are wash/vignette/glow overlays, no new assets, nothing duplicated; beat assets unchanged from beat verdicts
- references: U3 APPROVED v5 PDF sha256 550d38bd… (panels P1–P31); locked transcript B022–B036

## Verdict: FAIL (one scene)

## Per scene (frames looked at, all 3/beat)
- U3-S1 PASS: B022 line of canoe/yacht/galleon, galleon isolated, Size axis; B023 galleon rises into longer-history half, [8, −5] card, both history labels land. Handover B021z→B022a continuous (same tray/boats, readout fades).
- U3-S2 PASS: yacht slides to modern side level with galleon (B024), runabout joins small/modern (B025), plane comparison holds (B026). Labels legible, seams ≤1.85/255 over 0.6 s.
- U3-S3 FAIL — B027: at mid-frame f5476 (film 182.53 s, the P12 moment) the three arrows to galleon/yacht/runabout have still not drawn; only a centre→yacht line. Arrows complete only by end-0.3 f5652. Same fault as review-line BEAT-B027 FAIL 18:00, still present on fresh frames; the line naming the arrows is spoken over a near-empty plane. B028/B029/B030 themselves read correctly (canoe/kayak arrive, near-parallel arrows, yacht diverges, loop circles the pair).
- U3-S4 PASS: twelve-tag fan builds (B031), canoe/hovercraft near-opposite highlighted (B032), keepsake thumbnail kept top-left (B033). Tag lettering legible.
- U3-S5 PASS: houseboat/speedboat pair highlighted (B034), speedboat slide attempted on tray (B035), fan held home (B035.1; frozen legacy clock caveat from U3-B035.1-R9 stands, not a scene defect).
- U3-S6 PASS: fan clears, camera tilts to tray plane, [6, 2, …] → [6, 2, 0], speed grid plane above tray, hinge into U4 continuous (B036z→B037a same grid/boats).

## Required fix
- B027: draw the three arrows on the P12 line so they are complete by film 182.49 s; re-capture and re-review B027, then U3-S3.
