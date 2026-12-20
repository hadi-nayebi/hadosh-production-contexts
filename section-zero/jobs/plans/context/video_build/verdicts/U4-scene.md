# Verdict U4-SCENE-SR — FAIL (4/5 scenes PASS, U4-S3 FAIL on B043/B044/B045)

- verdict_id: U4-SCENE-SR
- scope: scenes U4-S1 (B037–B038), U4-S2 (B039–B041), U4-S3 (B042–B045), U4-S4 (B046–B047), U4-S5 (B048 hinge)
- reviewer: SR-U3U4 (independent non-maker Ravi worker, session 23c4dd51; did not build beats, scene/unit nodes, or prior captures)
- reviewed_at: 2026-12-19 21:28 EST
- staging: local staging tree, root scenes[]/units[] merged, capture from staging player with scene+unit nodes active (vb_slice + capture2.py --only, rc 0, capture lock wait 335 s)
- capture: 89 frames B021z–B049a, per beat start+0.3/mid/end-0.3 plus B027/B044/B048 openings (+0.07 s); evidence hidden_files/video_build/evidence/scene-review-u3u4/ (sheet-U4-S1..S5.jpg, sheet-seams.jpg, sheet-fails.jpg, plan.json, hashes.json; frame PNGs ~/workspace/scratch/scene-review-u3u4/frames/)
- checker: build_gate.py unit-04.json (registry plans/context/assets/registry.json) PASS exit 0
- asset kind: scene/unit nodes are wash/vignette/glow overlays, no new assets; houseboat/cutter are Blender-sourced main characters, tags/plates flat image, correct kind
- references: U4 APPROVED v7 PDF sha256 f9f8d28d… (panels P1–P18); locked transcript B037–B048

## Verdict: FAIL (one scene)

## Per scene (frames looked at, all 3/beat)
- U4-S1 PASS: [6, 2, 0] → [6, 2, 3], speedboat above reference grid, houseboat below (B037); rise with tray mark held (B038). Handover from B036 continuous.
- U4-S2 PASS: 13-ray flower with all tags legible (B039), keepsake snapshot taken and parked right (B040), houseboat/cutter pair singled out by dimming (B041).
- U4-S3 FAIL:
  - B043: descended arrow pair is two very thick green shafts ending in glow dots right of the cutter plate, not two P12 arrowheads above the houseboat toy; dashed drop runs diagonally to the houseboat. Improved since U4-B043-R7 (tips clear of plates, houseboat now teal) but the P12 keyframe still is not there.
  - B044: opening frame f9096 (+0.07 s) tray is empty — both toys blink out across B043→B044 and return by +0.3 s f9103, exactly the review-line BEAT-B044 FAIL 19:52, still present.
  - B045: mid-frame f9332 Size ghost still floats off the tray's right side beside the History label, detached from the slide path end (U4-B045-R7 fault stands); lift end-frame correct.
  - B042 itself reads correctly (flower dims to houseboat/cutter).
- U4-S4 PASS: three axes at houseboat corner, bracket gains orange "?" fourth slot (B046); dashed trial lines appear and fade, bracket back to three names (B047).
- U4-S5 PASS: B048 opening f9696/f9703 is one opaque plate, single carrack/galleon tags, computer entering right — the old double-exposure FAIL is resolved (U4-B048-R10 PASS confirmed on fresh frames); mid = P18, end dot-on-black hinge, B049a continues the void/dot.

## Required fixes
- B043: two distinct P12-weight arrowheads + glow directly above the houseboat toy, short dashed drop.
- B044: hold both toys at opacity 1 across both seams (crossfade plain→home in place, no dip through zero, no end fade).
- B045: seat the Size ghost on the tray at the slide-path end.
- Re-capture and re-review B043/B044/B045, then U4-S3.
