# Verdict U1-SCENE-R8 — PASS (post-merge capture; S5 blockers cleared)

- verdict_id: U1-SCENE-R8
- scope: scenes U1-S1 (B001–B004), U1-S2 (B005–B006), U1-S3 (B007–B008), U1-S4 (B009 hinge), scene_nodes/U1.json as merged into staging root (muse/sz-next f0808d1; root grep: all 18 u1-s* nodes present)
- reviewer: R8 (independent non-maker Ravi worker, session 51b7d952; did not build U1, scene nodes, or the merge)
- reviewed_at: 2026-12-19 20:08 EST
- supersedes: U1-SCENE-S5 FAIL (not merged / not captured; S3→S4 dip 0.08 vs 0.06; vignette breathing; cool tint early; B009 verdict missing) — all five cleared: merged, captured below, dip matched 0.08=0.08, vignette/carry hold across seams, warm holdover + cool crossfade at B009+2.4..3.4, B009 PASS U1-B009-R2.
- beat verdicts relied on: U1-B001-R1 … U1-B009-R2, all PASS (pre-merge frames; pixel delta of the merge measured below)

## Capture method (stated per brief)
Scene-boundary + gate-frame capture, not 9 sequential full gates: one capture2 run under capture.lock (lock wait 785 s) on a vb_slice of the merged staging root, 39 frames = open (1), start+0.3/mid/end−0.3 for B001–B010 (the exact gate frame ids of the pre-merge verdicts), and seam pairs ±0.07 s at B004/B005, B006/B007, B008/B009, B009/B010. Frames + sheets: hidden_files/video_build/evidence/U1-R8/ (plan.json maps frame→label). Static gate checks for B001 ran before the queue decision: G1–G5, G7 PASS (total errors 570 ≤ baseline 576, new []). gate.json files in evidence/B00N still describe pre-merge captures — coordinator owes a gate/seal refresh so seal shas match post-merge pixels; that is bookkeeping, not a scene defect.

## Verdict: PASS

## Evidence (post-merge frame sha256, pre-merge sha from beat verdicts, pixel delta)
- B001: 00009 `692a4a027660…` (pre `2f4023e25015…`, mean |Δ| 5.82, frame mean 66.5→60.8 — opening dip still partly in at +0.3 s), 00094 `f2637e495ac0…`, 00179 `1131bd2ed932…` (mean |Δ| 3.3, mean −1.2). Open frame 00001 `762e0391d952…`: lit workshop, closed book, dark CRT = approved v9 P1; the reduced opening stack (~0.164) reads as a gentle fade-in, not the ~0.47 half-black S5 flagged.
- B002–B004 (S1): 00197 `47c38eaccc87…`, 00253 `3a2c681d416b…`, 00310 `9cbdb2dab74e…`, 00328 `511f224007c0…`, 00390/00451/00470 all `7cecca0290a9…` (static hold preserved, B003 end = B004 start byte-identical post-merge as pre-merge), 00493 `954afafb6464…`, 00517 `b25f49979146…` (dip ramping in, mean |Δ| 6.05). Mid-scene delta is the designed vignette+desk-pool: edges darken (left-edge |Δ| 4.1), pool ring warms; WORDS/ENGLISH/NUMBERS/LLM lettering (P2–P6) fully legible, nothing covered.
- Seam S1→S2: 00523 `723cc4dc4c55…` mean 60.31 vs 00528 `06ee4b7d4b38…` mean 59.88; corners 29.38 vs 29.22 — matched 0.14 dip, no step, no breathing pulse.
- B005–B006 (S2): 00535 `abc8d889e95a…`, 00586 `63fe65ac65c7…`, 00638 `0cd9236e69a7…`, 00656 `3dbd68af520d…`, 00695 `3ae5da8b90bc…`, 00735 `d7e75249bf96…`; mid delta mean |Δ| 3.4, card + pencil + junction ring (P7–P8) unobscured.
- Seam S2→S3: 00742 `ad4495343b6a…` mean 59.82 vs 00747 `9e5809d1de78…` mean 60.28 — no step.
- B007–B008 (S3): 00753 `72dc34479b23…`, 00893 `0f53f2872ab4…`, 01033 `5102316ada19…`, 01051 `8059baf2b407…`, 01118 `a1d84cdb7f1f…`, 01186 `16f970acdde3…`; LANGUAGE MODELS sign + Google CRT (P10–P12) and cleared table + tray (P13) read clean; carry dims as the table clears as designed.
- Seam S3→S4: 01193 `dc2211528282…` mean 59.03 vs 01197 `c8721856de97…` mean 58.80, corners 29.97 vs 29.85 — the S5 dip mismatch is gone; warm look holds into B009's wide shot (01204 `1f3e5a79174b…`, tray centre = P14), cool vignette only after push arrival (01308 `96264f9d7a1b…` overhead tray + number line).
- B009 end / handover into B010: 01412 `fa35afb32846…` canoe/yacht/galleon over 2/4/8 = U2 v5 P3, labels legible. This is the merge's largest pixel change (mean |Δ| 9.27, 62% of pixels >8, frame mean 125.1→115.9: cool vignette + teal carry + fade-out dip stacked over the bright tray). It darkens but does not distort or cover; it matches the PDF picture. Seam pair 01419 `368013800a11…` mean 109.59 vs 01423 `41111f185c1d…` mean 109.66, corners identical 84.0 — handover has no luminance step. Note B009z and B010a (01430 `bbdcda9e621e…`) are no longer byte-identical as pre-merge (dip handles differ by design); continuity is proven by the seam pair instead.
- Continuity B001→B009: one workshop, warm vignette + desk pool held across every beat/scene cut (seam means within 0.5), single warm→cool handover timed to the camera push. No skeleton, caption, ghost, or double-drawn asset in any of the 39 frames; diff sheet (evidence/U1-R8/sheet_diff.jpg) shows only the designed vignette ring + pool ellipse + dip fields.

## Asset kind (Hadi 17:50 rule)
PASS. All 18 scene nodes are `path` overlays (vignette stroke, carry glow, dip fill); no image asset is introduced, and no camera-moving element is rendered as a flat image — the B009 push remains the legacy picture. Nothing to FAIL under the flat-only rule.

## Minors (not blocking)
- B009z/B010 darkening (−9.2/−8.6 frame mean) is the strongest grade change in U1; if Hadi wants the tray at approved-PDF brightness, lower u1-s4-vignette/carry peaks — a taste knob, single numbers, no restructure.
- Coordinator: refresh evidence gate.json + seals to post-merge frame shas (listed above) before citing beat PASSes against current pixels.
