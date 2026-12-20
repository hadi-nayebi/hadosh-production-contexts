# Verdict U1-SCENE-SR — PASS (merged + G6 captured; supersedes U1-SCENE-S5 FAIL)

- verdict_id: U1-SCENE-SR
- scope: scenes U1-S1 (B001–B004), U1-S2 (B005–B006), U1-S3 (B007–B008), U1-S4 (B009 hinge)
- reviewer: SR-U1U2 (independent non-maker Ravi worker; did not build beats, scene/unit nodes, or prior captures)
- reviewed_at: 2026-12-19 19:59 EST
- staging: root scenes[]/units[] merged muse/sz-next 1c28f7be29f, compartments 1a5f025aa03 (MERGE_REPORT.md); capture from local staging tree with scene+unit nodes active
- capture: 82 frames, capture2.py via vb_slice, rc 0, lock wait 1463 s; per beat start+0.3/mid/end-0.3 plus scene-boundary pairs (±0.07 s) and opening frame; evidence hidden_files/video_build/evidence/scene-review-u1u2/ (frames/, sheet-*.jpg, seams-*.jpg, sheet-phone360.jpg, plan.json, hashes.json)
- checker: build_gate.py unit-01.json and unit-02.json (registry plans/context/assets/registry.json) both PASS exit 0, 2026-12-19 evening
- asset kind: scene/unit nodes are path vignette/carry/dip overlays, no new assets, nothing duplicated; beat assets unchanged from PASS beat verdicts (workshop/tray/vessels Blender-sourced per asset tables; labels/tags flat image, correct kind)
- beat verdicts relied on: U1-B001-R1 … U1-B008-R1, U1-B009-R2, all PASS
- references: U1 APPROVED v9 PDF sha256 3900601b… (panels P1–P14); locked transcript B001–B009

## Verdict: PASS

S5's blockers are closed: nodes are merged in the staging root and now captured; B009 has a non-maker PASS; the S3→S4 dip pair is matched 0.08 = 0.08 (u1-s3-fade-out / u1-s4-fade-in), vignette/carry hold across seams (end peak = next start peak), opening stack reduced (u01-open-fade 0.05 + u1-s1-fade-in 0.12; frame 1 762e0391d952eca5… is the lit workshop, closed book, dark CRT = P1, no fade-from-black), and the warm→cool tint switch now crossfades over B009 +2.4–3.4 s (u1-s4-warm-* out, u1-s4-vignette/carry in) instead of switching at beat start.

## Evidence (frames looked at, all 3/beat + seams)
- U1-S1: WORDS/NUMBERS/ENGLISH/LLM lettering clear at full and 360-px phone size; card appears B004, route line drawn. B002 start NUMBERS is mid-fade (beat transition, already PASS at beat level), readable by mid.
- U1-S2: fork card + CRT diagram land on "stop where it runs into trouble" / "next move"; no skeleton/caption/stray element.
- U1-S3: Google sign + LANGUAGE MODELS sign readable (B007 end), table clears, book closes, tray lands B008 end = P13.
- U1-S4: wide workshop → overhead tray, canoe/yacht/galleon over 2/4/8 (frame 1412 fa35afb328460063…) = U2 v5 P3; seam B009→B010 mean abs diff 0.44/255, no picture jump.
- Seams B004→B005 and B006→B007 mean abs diff 1.07/255 (dip handles), B008→B009 0.49/255; visually continuous, no brightness step, lettering never covered by vignette/carry.
- Visuals complement transcript at every sampled keyframe; one continuous workshop camera, second half as rich as first.

## Minors (not blocking)
- Scene vignette/carry are subtle by design; continuity read is mostly the dip handles. Acceptable, peaks are single numbers if Hadi wants more.
