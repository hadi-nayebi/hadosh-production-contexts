# Verdict U1-UNIT-SR — PASS (merged + G6 captured; supersedes U1-UNIT-S5 FAIL)

- verdict_id: U1-UNIT-SR
- scope: unit container U01 (B001–B008) + U1-S4 hinge governance (B009 in JSON U02)
- reviewer: SR-U1U2 (independent non-maker Ravi worker; did not build beats, scene/unit nodes, or prior captures)
- reviewed_at: 2026-12-19 19:59 EST
- staging: root scenes[]/units[] merged muse/sz-next 1c28f7be29f, compartments 1a5f025aa03 (MERGE_REPORT.md); capture from local staging tree with scene+unit nodes active
- capture: 82 frames, capture2.py via vb_slice, rc 0, lock wait 1463 s; per beat start+0.3/mid/end-0.3 plus scene-boundary pairs (±0.07 s) and opening frame; evidence hidden_files/video_build/evidence/scene-review-u1u2/ (frames/, sheet-*.jpg, seams-*.jpg, sheet-phone360.jpg, plan.json, hashes.json)
- checker: build_gate.py unit-01.json and unit-02.json (registry plans/context/assets/registry.json) both PASS exit 0, 2026-12-19 evening
- asset kind: scene/unit nodes are path vignette/carry/dip overlays, no new assets, nothing duplicated; beat assets unchanged from PASS beat verdicts (workshop/tray/vessels Blender-sourced per asset tables; labels/tags flat image, correct kind)
- beat verdicts relied on: U1-B001-R1 … U1-B008-R1, U1-B009-R2, all PASS; scene verdict U1-SCENE-SR PASS
- references: U1 APPROVED v9 PDF sha256 3900601b…; locked transcript B001–B009

## Verdict: PASS

Unit wash/pool/dips are merged and captured: opening frame lit (no heavy stack), warm wash + desk pool never cover WORDS/NUMBERS/card/tray lettering at full or phone size, handover B008 end (cleared table, closed dictionary, tray centre = P13) → B009 start same wide workshop → overhead tray 2/4/8 = U2 P3, seam diffs 0.49 and 0.44/255. Container span correct (U01 nodes end at B008; hinge handled by U1-S4/U02 edge handles, dip pair matched).

## Lock remainder for U1 (not this verdict)
PDF approved; beats 9/9 PASS; scenes 4/4 + unit PASS (this review); assets table 597 rows, sign sha pins corrected in staging root/manifest (0ab4d775…/3fc4e45f… file bytes). Remaining before lock: Hadi lock approval + LOCK record (PDF/unit JSON/asset shas + verdict ids); seal files still say PENDING-SEAL-COMMIT (landing bookkeeping); live publish is a separate line. Asset non-maker review status in ASSET_NEEDS_U1.md rows still reads "awaiting non-maker review" — confirm/refresh that record before claiming assets 100% in the lock record.
