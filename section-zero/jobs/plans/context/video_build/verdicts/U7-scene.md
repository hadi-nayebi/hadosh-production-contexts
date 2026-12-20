# Verdict U7-SCENE-SR — FAIL (4/5 scenes PASS, U7-S5 FAIL on B079)

- verdict_id: U7-SCENE-SR
- scope: scenes U7-S1 (B066-B067), U7-S2 (B068-B068.1), U7-S3 (B071,B076), U7-S4 (B073,B075.1,B072), U7-S5 (B078,B081,B082,B079)
- reviewer: SR-U7 (independent non-maker Ravi worker, session 78ac97c6; did not build beats, scene/unit nodes, or prior captures)
- reviewed_at: 2026-12-19 21:51 EST
- staging: local staging tree = muse/sz-next fragments b066-071/b072-075a/b076-080/b081-082d byte-identical to remote (sha256 checked); root scenes U7-S1..S5 (23 nodes) + unit-u7-grade-a/b already merged in remote root, so no root merge owed
- capture: 42 frames B065z-B079.1a, per beat start+0.3/mid/end-0.3 plus B079 end-0.05, staging player scene+unit nodes active (vb_slice + capture2.py --only rc 0, capture lock wait 145 s); evidence hidden_files/video_build/evidence/scene-review-u7/ (sheet-U7-S1..S5.jpg, sheet-seams.jpg, plan.json, hashes.json; frame PNGs ~/workspace/scratch/scene-review-u7/frames/); all 39 beat frames byte-identical to evidence/<beat>/ G6 frames
- checker: build_gate.py staging unit-07.json (registry plans/context/assets/registry.json) PASS exit 0 (5 scenes, 13 beats exact coverage). Note plans/context/compartments/unit-07.json is stale (no scenes[], gate REFUSED 27 faults) — staging compartment is the merged one.
- asset kind: scene/unit nodes are void/carry/grade overlays reusing existing assets, no new/duplicated assets; beat picture is accepted-PDF panel stills (flat picture, known gap vs Blender main-character rule, recorded in beat seals)
- references: U7 v17 accepted PDF sha256 b9b91e98… panels P100-P23/P102-P108; locked transcript B066-B079

## Verdict: FAIL (one scene)

## Per scene (frames looked at, all 3/beat)
- U7-S1 PASS: B066 U6 handover (B065z=B066a composition) -> fan -> floor area/age axes; B067 cabin/cottage close, tagged, others dimmed. Seam continuous.
- U7-S2 PASS: B068 material axis + wood/brick/stone; B068.1 pull apart into brick/stone/wood bundles. Start dissolve ghost only.
- U7-S3 PASS: B071 pull-back, shared house direction, boats separate; B076 material steps, wood/brick/stone from origin.
- U7-S4 PASS: B073 boat steps (houseboat->house, cutter->patrol/sport/transport); B075.1 kinds sorted; B072 boats+house one origin.
- U7-S5 FAIL — B079: B078 size/age/speed, B081 families, B082 things people do all land; B079 P22/P23 land but held P108 tagged handover is not held: end-0.3 f17456 untagged ghosted arrows, tagged frame only at end-0.05 f17464. Same major as review-line BEAT-B079 FAIL 18:37, confirmed fresh.

## Required fix
- Land FIX-B079-ORBIT (designed: pause_after_s 0.35->2.85, retime P106 orbit + P108 hold 0.49 s, music_fill same commit, U8 boundary ack), re-capture B079, re-review B079 then U7-S5/unit.
