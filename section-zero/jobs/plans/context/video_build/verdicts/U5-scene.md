# Verdict U5-SCENE-SR — PASS (6/6 scenes)

- verdict_id: U5-SCENE-SR
- scope: scenes U5-S1 (B049–B049.1), U5-S2 (B050), U5-S3 (B051–B052), U5-S4 (B052.1–B053.1), U5-S5 (B054–B055), U5-S6 (B056)
- reviewer: SR-U5 (independent non-maker Ravi worker, session 0a0f4b74; did not build beats, scene/unit nodes, or prior captures)
- reviewed_at: 2026-12-19 21:59 EST
- staging: local staging tree, root scenes[]/units[] merged, capture from staging player with scene+unit nodes active (vb_slice + capture2.py --only, rc 0, capture lock wait 573 s)
- capture: 47 frames B048z–B057a, per beat opening (+0.07 s)/start+0.3/mid/end-0.3; evidence hidden_files/video_build/evidence/scene-review-u5/ (sheet-U5-S1..S6.jpg, sheet-seams.jpg, plan.json, hashes.json; frame PNGs ~/workspace/scratch/scene-review-u5/frames/)
- freshness: all 33 beat a/m/z frames byte-identical (sha256) to the evidence frames cited by the U5-B049…U5-B056 PASS verdicts (21:33 EST), so those sha-bound beat verdicts still count (vb_status: U5 beats passed 11/11)
- checker: build_gate.py unit-05.json (registry plans/context/assets/registry.json) PASS exit 0
- asset kind: scene/unit nodes are computer-void underlay + registered carry stills of existing approved-PDF plates, no new assets; lettering baked into TARGET stills
- references: U5 APPROVED v7 PDF sha256 cb3f9141… (storyboard 5/27–27/27); locked transcript B049–B056

## Verdict: PASS

## Per scene (frames looked at, opening + 3/beat)
- U5-S1 PASS: void dot continuous from B048 hinge (f9806→f9817), photograph/tray fan with all tags legible (B049m), print dimmed at end, arrows lift out tagged oblique (B049.1z). Seam B049z→B049.1open registered, mean diff 3.39/255.
- U5-S2 PASS: same oblique fan opens B050, speed axis rises single labelled (B050m), ends on speed-print view (B050z). Minor: B050a warp squash, chunky arrowheads (already minor in beat verdict).
- U5-S3 PASS: fan pose continuous into B051, tags fade in on their tips, orbit to three axes size/history/speed (B051z), head-on landing (B052m), tilted plane end (B052z). Minors: print→void plate cut at B050z→B051open (mean diff 23.17/255, largest seam; fan pose/tags continuous, PDF P121 f1 is the void view, but P121 text says camera never cuts — print fade would soften it); "history" axis label clipped at right edge B051m/z and B052open/a.
- U5-S4 PASS: B052z→B052.1open near-identical (mean diff 0.027/255), tips held, pull-back to distant origin, side bundle runs together (B053m), straight-vs-local-origin contrast, far straight bundle end (B053.1z).
- U5-S5 PASS: bundle continuous from B053.1z, tray ghost behind tips (B054m), far side bundle, boatness average arrow + "a made-up word" (B055m), boatness tag end clean (B055z). Minors: speedboat/hovercraft tags overlap and cutter tag clipped at bottom edge in B055z.
- U5-S6 PASS: boatness carry-in identical pose (B056open), shafts line up, photograph pattern returns (B056z), handover to B057 registered (mean diff 1.62/255, same fan/print).

## Required fixes
- None blocking. Minors for asset/A-B line: soften B050→B051 print cut, unclip "history" label (B051/B052), separate speedboat/hovercraft tags and lift cutter tag (B055 end).
