# Verdict U1-SCENE-S5 — FAIL (pending merge + G6 capture; static design mostly sound)

- verdict_id: U1-SCENE-S5
- scope: scenes U1-S1 (B001–B004), U1-S2 (B005–B006), U1-S3 (B007–B008), U1-S4 (B009 hinge) in `hidden_files/video_build/scene_nodes/U1.json` (maker S1)
- reviewer: S5 (independent non-maker Ravi worker; did not build scene_nodes, beats, or captures)
- reviewed_at: 2026-12-19 17:16 EST
- job record: jobs/SCENE-U1.json status `built_awaiting_g6`, commit null; draft review_queue/SCENE-U1.md capture PENDING
- beat verdicts relied on: U1-B001-R1 … U1-B008-R1 all PASS (plans/context/video_build/verdicts/U1-B001.md … U1-B008.md)
- B009 dependency: **no non-maker beat verdict for B009 exists yet** (verdicts/ has B001–B008 only). review_queue/BEAT-B009.RAVI-FAIL.md (RV-B1b) is superseded on its two majors — landing anchors corrected and gate.json now pass=true (jobs/BEAT-B009.json frame_verdict, L1) — but until a non-maker B009 verdict lands, U1-S4 and the U2 handover cannot be signed off at scene level.

## Verdict: FAIL

Not a design rejection: the scene layer is **not merged and not captured**, so its one job — continuity that reads on frames without covering the approved legacy picture — is unproven. A PASS here would mark scenes refined (vb_status scenes_refined) on arithmetic alone.

## Evidence

### Blocking
- [major] Nodes are not in the film yet: `grep -c u1-s1` on staging root `system/scenes/section-zero-b001-035.final.json` = 0; SCENE-U1 record says coordinator merges, root untouched, evidence is scratch `/tmp/s1_validate/` only. Every evidence frame B001–B009 therefore shows the legacy picture **without** vignette/carry/dips; placement and peak opacities (0.12/0.13 vignette, 0.08–0.10 carry) are unverified against the approved panels. Fix: merge scene_nodes/U1.json (+U2 for the hinge seam), rerun G6 on seam beats (at least B004/B005, B006/B007, B008/B009, B009/B010), then re-review frames.
- [major] B009 beat verdict missing (above): U1-S4 covers exactly the hinge beat whose record was FAILed at 16:53 EST; scene sign-off must wait for its non-maker verdict on the corrected anchors + current frame shas (01204 83c1e398…, 01308 07a659d1…, 01412 ad0203f2…).

### Seams (static arithmetic, from scene_nodes/U1.json + U2.json)
- S1→S2 dip matched 0.14 = 0.14; S2→S3 matched 0.14 = 0.14; S4→U2-S1 matched 0.08 = 0.08. Good.
- [minor] S3→S4 dip **mismatched**: u1-s3-fade-out peaks 0.08 at B008 end, u1-s4-fade-in starts 0.06 at B009 start; with unit dips stacked (u01-handover-dip 0.05 out, u02-in-dip 0.05 in) total darkening steps ~0.126 → ~0.107 across the seam instead of holding. On a continuous camera push this is the one seam that must not step. Fix: make S4 fade-in 0.08 (or S3 fade-out 0.06) so the pair matches like every other seam.
- [minor] Vignette/carry breathe at every scene seam: each scene vignette ramps peak→0 in its last 0.45 s and the next ramps 0→peak, carry likewise (S3 carry ends 0.03, S4 starts 0). Only the unit wash (0.06, B001–B008) floors S1–S3; at the B008/B009 seam even that ends. The look therefore dips to near-zero at each cut and rebuilds — a pulse, not a held continuity. Verify on merged G6 frames; if visible, hold vignette/carry across seams (ramp only at unit edges).
- [minor] Cool tint starts early: u1-s4-vignette rgb(24,34,38) + teal carry rgb(70,140,110) ramp in over B009 +0–0.45 s, but B009's first ~3 s are still the warm wide workshop (evidence/B009/01204.png, tray centre, push just starting; overhead tray only by mid frame). Tint switch should follow the push arrival, not the beat start. Same for the warm unit wash ending at B008 end while the workshop is still on screen into B009.

### Continuity / background / carry (what is right)
- Background approach is correct: scene layer draws over the legacy root, so no opaque plate and no duplicated room/table asset (a copy would ghost/double-darken); background continuity stays with the approved legacy frames, scene nodes are edge vignette + carry glow + dip handles only. assets_checked/reuse recorded, new_assets [].
- Carry spans cover their scenes' beats with word/beat anchors inside the scene (S1 B001–B004 desk pool, S2 B005–B006 card pool, S3 B007–B008 dimming 0.09→0.03 as the table clears, S4 B009 tray pool); fade-out offsets are duration-derived (1.717/2.815/4.65/7.084) and noted as retime-sensitive in the record — acceptable, flagged.
- Handover picture (legacy layer, pre-merge): B008 end-0.3 tray landed on cleared table (evidence/B008/review-3.jpg) → B009 +0.3 same wide workshop, empty tray centre (01204.png) → B009 end-0.3 overhead tray, canoe/yacht/galleon over 2/4/8 (01412.png, sha ad0203f2…) = U2 v5 P3, and that sha is byte-identical to B010 start frame 01430.png (review_queue/BEAT-B010.md) — B009 end hands to U2 with no picture jump. The scene dip pair S4-out/U2-S1-in (0.08 = 0.08) is the right shallow handle for it, once captured.
- Beat layer under the scenes is solid: B001–B008 PASS verdicts bind to current frame shas; no skeleton/caption/stray element in any sampled frame.

## To pass
1. Merge scene_nodes/U1.json (+ U2 hinge nodes) into staging root; G6 capture seam beats; frames show vignette/carry/dips at the stated peaks without covering lettering or the tray line.
2. Fix S3→S4 dip mismatch (0.08 vs 0.06).
3. Non-maker B009 beat verdict PASS on current shas.
Then re-review as U1-SCENE-S5b (or next id) on the merged frames.
