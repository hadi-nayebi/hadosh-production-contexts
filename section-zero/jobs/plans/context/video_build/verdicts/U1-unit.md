# Verdict U1-UNIT-S5 — FAIL (pending merge + G6 capture; container design sound, handover picture proven)

- verdict_id: U1-UNIT-S5
- scope: unit container U01 (beats B001–B008) in `hidden_files/video_build/scene_nodes/U1.json` `unit.visual.nodes` (maker S1); merge target root `units[id=U01].visual.nodes`. PDF-U1's last beat B009 nests in JSON U02 (hinge), so this container deliberately ends at B008.
- reviewer: S5 (independent non-maker Ravi worker; did not build scene_nodes, beats, or captures)
- reviewed_at: 2026-12-19 17:16 EST
- job record: jobs/UNIT-U1.json status `built_awaiting_g6`, commit null; draft review_queue/UNIT-U1.md capture PENDING
- beat verdicts relied on: U1-B001-R1 … U1-B008-R1 all PASS
- B009 dependency: **no non-maker beat verdict for B009 exists yet** (verdicts/ B001–B008 only; BEAT-B009.RAVI-FAIL.md superseded on anchors/gate but not yet re-verdicted). The unit handover edge (B008→B009 push) therefore cannot be signed off at unit level until B009 passes review on its current frame shas.

## Verdict: FAIL

Same root as U1-SCENE-S5: the container is **not merged and not captured**, so its wash/pool/dips have never been seen on a frame. PASS would flip unit_refined on arithmetic alone.

## Evidence

### Blocking
- [major] Not in the film: staging root `system/scenes/section-zero-b001-035.final.json` contains no `u1-s1`/`u01-` nodes (grep 0); UNIT-U1 evidence is scratch `/tmp/s1_validate/` resolve only (merged_nodes=44, unresolved_anchors=[] — structure resolves, picture unproven). All B001–B008 evidence frames show legacy only. Fix: coordinator merges scene_nodes/U1.json unit+scenes, G6 capture at least B001 (opening stack), a mid beat (wash+pool at peak), B008 end (handover dip), then re-review.
- [major] B009 verdict missing (above) — the handover this container exists to frame is unreviewed at beat level.

### Container checks (static)
- Span correct: u01-vignette + u01-desk-pool run 0/B001 → B008 beat_end, anchors inside U01 only; no node reaches into B009/U02. Hinge governance (PDF U1 ≠ JSON U01) is explicit in the record and draft, with the handover as an edge handle inside U01 — right compartment shape.
- Background: warm wash rgb(52,36,20) stroke vignette peak 0.06 + desk-pool glow peak 0.05 dimming to 0.015 through B008 as the table clears — low enough not to fight the approved legacy grade, no opaque plate, no duplicated room/table asset, new_assets []. Directionally right; exact read unproven without capture.
- [minor] Opening stack is heavy vs the approved first frame: u01-open-fade 0.18 + u1-s1-fade-in 0.35 stack to ~0.47 darkening at t=0, still ~0.25 at B001 +0.3 s (frame 00009 currently shows the lit workshop, closed book, dark CRT = P1). The approved P1 panel is a player frame without this dip; a half-second fade-from-black at film open may be wanted, but it is a picture change from the stamped PDF and must be judged on merged frames, not assumed.
- [minor] Handover dip arithmetic: u01-handover-dip peaks 0.05 at B008 end stacking with u1-s3-fade-out 0.08 (~0.126 total), then B009 starts at u02-in-dip 0.05 + u1-s4-fade-in 0.06 (~0.107) — a ~0.02 step across a continuous push (see U1-SCENE-S5). Unit side is matched (0.05 = 0.05); the step is the scene pair's 0.08 vs 0.06.
- [minor] Warm wash ends at B008 end while the warm workshop remains on screen for B009's first ~3 s (evidence/B009/01204.png wide shot, empty tray); combined with U1-S4's cool vignette ramping in at B009 start, the tint family switches ~3 s before the camera arrives overhead. Judge on merged B008/B009 seam frames; likely move the tint switch to push arrival.
- Carry: one desk pool for the whole unit under the scene pools (unit<scene, peaks kept low so the stack stays subtle) — correct hierarchy use; pool ellipse (180–1100 × 360–680) covers the tabletop where WORDS/NUMBERS/card/tray land in B001–B008 frames.

### Handover to U2 (legacy picture, proven on frames)
- B008 end-0.3: cleared table, closed red dictionary, dark screen, pale tray with teal rim centre (evidence/B008/review-3.jpg) = U1 v9 P13.
- B009 +0.3: same wide workshop, empty tray, push beginning (01204.png sha 83c1e398…) = P14; mid overhead tray + number line, no sticker (01308.png); end-0.3 canoe/yacht/galleon with cream labels over 2/4/8 (01412.png sha ad0203f2…) = U2 v5 P3.
- B009 end frame sha ad0203f2… is byte-identical to B010 start frame 01430.png — the U1→U2 picture handover has no jump; only the (unmerged) dip handles and the missing B009 verdict stand between this and sign-off.

## To pass
1. Merge unit+scene nodes into staging root; G6 frames for B001 opening, one mid beat, B008/B009 seam, B009/B010 seam.
2. Opening stack (~0.47) judged against approved P1 on those frames; reduce if it reads as a fade the PDF never asked for.
3. Non-maker B009 beat verdict PASS.
Then re-review as U1-UNIT-S5b (or next id).
