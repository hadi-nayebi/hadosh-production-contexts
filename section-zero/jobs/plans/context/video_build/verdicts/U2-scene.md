# Verdict U2-SCENE-SR — PASS (merged + G6 captured)

- verdict_id: U2-SCENE-SR
- scope: scenes U2-S1 (B010–B011), U2-S2 (B012–B015), U2-S3 (B016–B018), U2-S4 (B019–B020), U2-S5 (B021 hinge)
- reviewer: SR-U1U2 (independent non-maker Ravi worker; did not build beats, scene/unit nodes, or prior captures)
- reviewed_at: 2026-12-19 19:59 EST
- staging: root scenes[]/units[] merged muse/sz-next 1c28f7be29f, compartments 1a5f025aa03 (MERGE_REPORT.md); capture from local staging tree with scene+unit nodes active
- capture: 82 frames, capture2.py via vb_slice, rc 0, lock wait 1463 s; per beat start+0.3/mid/end-0.3 plus scene-boundary pairs (±0.07 s) and opening frame; evidence hidden_files/video_build/evidence/scene-review-u1u2/ (frames/, sheet-*.jpg, seams-*.jpg, sheet-phone360.jpg, plan.json, hashes.json)
- checker: build_gate.py unit-01.json and unit-02.json (registry plans/context/assets/registry.json) both PASS exit 0, 2026-12-19 evening
- asset kind: scene/unit nodes are path vignette/carry/dip overlays, no new assets, nothing duplicated; beat assets unchanged from PASS beat verdicts (workshop/tray/vessels Blender-sourced per asset tables; labels/tags flat image, correct kind)
- beat verdicts relied on: U2-B010-R3 … U2-B021-R3, all PASS
- references: U2 APPROVED v5 PDF sha256 b07e4a91… (panels P1–P26); locked transcript B010–B021

## Verdict: PASS

## Evidence (frames looked at, all 3/beat + seams)
- U2-S1: lookup lands yacht=4, green name-tag highlight, tag token travels to label; lettering clear at phone size.
- U2-S2: words removed, numbers only (B012 mid); "twice" ruler + token (B013), labels traded galleon↔canoe positions (B014), twice arc 4→8 with vessels gone (B015 end) — picture says exactly "twice belongs to the numbers".
- U2-S3: size order canoe<yacht<galleon, size arrow, c. 1600 era tag lands B017, left/right size moves B018; c. 1600 readable at 360 px.
- U2-S4: register keys fill, leaf/key cards enter left (B020 mid), [8] card B020 end.
- U2-S5/B021: start frame 3991 5322fbeb1606dbe6… matches approved P26 (panels_v5/p25.jpg) element for element — leaf/key cards open left, canoe/yacht/galleon + labels, register with keeper latched, c. 1600 tag with ribbon, [8] card; mid 4101 641d3f10ef49ae69… [8, −5]; end 4211 aab755021660e9ef… tilted plane, vessels on grid, [8, −5] — hinge into U3, seam B021→B022 diff 1.99/255 (readout fading), continuous.
- Seams B011→B012 0.45, B015→B016 0.50, B018→B019 0.55/255, visually continuous; dip pairs matched 0.12/0.12, 0.12/0.12, 0.12/0.12, S4→S5 0.08/0.08. No skeleton/caption/placeholder anywhere; vignette/carry never cover labels.

## Minors (not blocking)
- B020→B021 seam mean abs diff 4.55/255, all at frame edges: S4/unit vignette+pool end at B020 while S5 vignette ramps in, so corners brighten a step across the seam; centre picture (cards, vessels, [8]) is identical and leaf/key do not drop. Build line may hold vignette across this seam; not a scene FAIL.
- U2 scene vignette/carry ramp to 0 at each scene end (U1 holds peak); the matched fade dips cover it on frames — no visible pulse at sampled seams.

## Seam note FIX-U2-AB45 (2026-12-19 23:20 EST)
- The minor 'B020→B021 corners brighten a step' above is fixed in staging 5bbf4966d15: S4 vignette held 0.12 into S5, S5 fade-in 0.1168 matches the combined out-dip, S5 carry starts 0.03. Re-review U2-AB45-R1 PASS (seals/evidence/FIX-U2-AB45/REVIEW.md). Seam pair is now S4→S5 0.1168/0.1168. Live publish of this fix comes later as a reviewed batch.
