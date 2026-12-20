# Verdict U2-UNIT-SR — PASS (merged + G6 captured)

- verdict_id: U2-UNIT-SR
- scope: unit container U02 (B009–B020 in JSON; PDF U2 = B010–B021, B021 hinge in U03)
- reviewer: SR-U1U2 (independent non-maker Ravi worker; did not build beats, scene/unit nodes, or prior captures)
- reviewed_at: 2026-12-19 19:59 EST
- staging: root scenes[]/units[] merged muse/sz-next 1c28f7be29f, compartments 1a5f025aa03 (MERGE_REPORT.md); capture from local staging tree with scene+unit nodes active
- capture: 82 frames, capture2.py via vb_slice, rc 0, lock wait 1463 s; per beat start+0.3/mid/end-0.3 plus scene-boundary pairs (±0.07 s) and opening frame; evidence hidden_files/video_build/evidence/scene-review-u1u2/ (frames/, sheet-*.jpg, seams-*.jpg, sheet-phone360.jpg, plan.json, hashes.json)
- checker: build_gate.py unit-01.json and unit-02.json (registry plans/context/assets/registry.json) both PASS exit 0, 2026-12-19 evening
- asset kind: scene/unit nodes are path vignette/carry/dip overlays, no new assets, nothing duplicated; beat assets unchanged from PASS beat verdicts (workshop/tray/vessels Blender-sourced per asset tables; labels/tags flat image, correct kind)
- beat verdicts relied on: U2-B010-R3 … U2-B021-R3, all PASS; scene verdict U2-SCENE-SR PASS
- references: U2 APPROVED v5 PDF sha256 b07e4a91…; locked transcript B010–B021

## Verdict: PASS

Unit wash/line-pool/in-dip/handover-dip merged and captured across B009–B021: tray picture continuous from U1 handover (seam diff 0.44/255) through name-tag, twice, size/era, recap, to P26 frame and the plane hinge; lettering (labels, 2/4/8, "twice", c. 1600, [8], [8, −5]) readable at full and 360-px phone size; no skeleton/placeholder; overlays never cover the tray line.

## Lock remainder for U2 (not this verdict)
PDF approved; beats 12/12 PASS; scenes 5/5 + unit PASS (this review); assets 769/769 first-needed review-pass, twice-token + manifest landed. Remaining before lock: U1 locks first (story order), then Hadi lock approval + LOCK record; seal files still say PENDING-SEAL-COMMIT (landing bookkeeping, B021 seal updated with scene-merge capture hashes); B020→B021 edge-brightness minor above is build-line polish, not a lock blocker unless Hadi says so.
