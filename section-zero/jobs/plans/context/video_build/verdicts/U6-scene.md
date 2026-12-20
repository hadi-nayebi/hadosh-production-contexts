# Verdict U6-SCENE-SR — PASS (4/4 scenes)

- verdict_id: U6-SCENE-SR
- scope: scenes U6-S1 (B057–B059), U6-S2 (B059.1–B061), U6-S3 (B062–B064), U6-S4 (B065)
- reviewer: SR-U6 (independent non-maker Ravi worker; did not build beats, scene/unit nodes, or prior captures)
- reviewed_at: 2026-12-19 21:47 EST
- staging: local staging tree, unit-06.json scenes[] merged (U6-S1..S4, beat scene_id exact), capture from staging player with scene+unit nodes active (vb_slice + capture2.py --only, rc 0, capture lock wait 29 s)
- capture: 15 fresh boundary/defect frames (entry B056z→B057a, B057 +0.89/+1.09 s, S1→S2, B059.1 +0.56 s, B060 opening, S2→S3, S3→S4, exit B065z→B066a) plus the 30 sha-bound beat frames B057–B065 (start+0.3/mid/end-0.3); evidence hidden_files/video_build/evidence/scene-review-u6/ (sheet-U6-S1..S4.jpg, sheet-seams.jpg, plan.json, hashes.json; frame PNGs ~/workspace/scratch/scene-review-u6/frames/)
- checker: build_gate.py staging unit-06.json (registry plans/context/assets/registry.json) PASS exit 0
- beat freshness: all 30 frame shas cited by plans verdicts U6-B057..U6-B065 (21:33 EST) recomputed and match current evidence; fresh boundary capture reproduces the cited frames byte-identically where they overlap (f13026, f13594, f13612, f14186, f14204, f14852, f14870, f15061), so the counted PASSes are current, not stale. B061/B064/B065 stale-frame concern closed by the 21:27 recapture + 21:33 verdicts.
- asset kind: approved-PDF plate/overlay layers (first build); camera-angle steps are registered fades/warps, not one Blender arrow asset — structural note for asset line, not a scene-picture fail under current precedent (beat verdicts same basis). No sphere on any tip.
- references: U6 v16 PDF sha256 c7d725b74b41d4bbfcaa3c75454fad1f7f10cee22ad261cb6072acdc65815c55 (Hadi accepted final 2026-12-19 13:31), panels P1–P24; locked transcript B057–B065

## Verdict: PASS

## Per scene (frames looked at, 3/beat + boundaries)
- U6-S1 PASS: entry f13008→f13026 same 13-arrow fan (mean abs diff 2.22/255 over 0.6 s, ghost print fading per P1 frame 2 "same pixels, same camera; only the ghost print fades into the void"); B057 defect window f13044/f13050 shows that intended ghost fade, no second diagram; houseboat/cutter singled out on size/age/speed (B057), home vs patrol (B058), all 13 tags return (B059). Labels legible.
- U6-S2 PASS: S1→S2 f13594→f13612 same fan (0.34/255); slot machine in, reels roll (B059.1, defect frame f13620 single fan, no doubled diagram/labels); price/carry/time-aboard bundles settle (B060, opening f13722/f13726 single diagram); goods/sport/patrol/staying-aboard bundles lit in turn, cruise+houseboat at tips (B061).
- U6-S3 PASS: S2→S3 is the PDF's one planned cut (P16→P17, f14186→f14204, 13.54/255 by design, houseboat/boatness bundle); little step from boatness tip (B062), copy back to origin growing same direction (B063), step toward house idea (B064). Dashed step visible, labels legible.
- U6-S4 PASS: S3→S4 f14852→f14870 continuous (0.58/255); push along gold house arrow, ten kinds fan round the average (B065 P23–P24); exit f15061→f15079 same cluster into B066 (0.97/255), handover picture matches.

## Notes
- Prior FAILs rechecked at their defect windows on fresh frames: B057 entry (intended ghost fade, above), B059.1/B060 doubled diagram (gone, single fan/diagram). FIX-U6-B0591-B060-DOUBLED and FIX-U6-B061-B064-B065-RECAPTURE closed on this evidence; no duplicate fix work spawned.
- B053/B056 (U5) already PASS 21:33 EST with sha-bound frames; not re-reviewed here.
