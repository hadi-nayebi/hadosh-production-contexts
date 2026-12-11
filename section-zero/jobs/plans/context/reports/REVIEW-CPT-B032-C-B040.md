# REVIEW-CPT-B032-C-B040 — review of CPT-B032-B035 + CTX-C-B040

- Reviewer: CLOSE-1337 (closer). Start 13:48:43 EST, end ~13:53 EST. OBSERVE only. json_writes=0.
- Method: verified each claim myself from the cited source. NOT copied from the timed-out 13:37 reviewer's summary (never written to a file).

## CPT-B032-B035 (B032–B035, concepts) — EFFECTIVE no

Verdicts (5 claims, checked against final_script.json + beat files):
1. OK — B032 narration verbatim in final_script.json id B032: "Their arrows point almost opposite ways. Yet both are boats." Concept C032-035-1 tagged in B032.md line 7 (TEACHES/RELIES ON/SETS UP).
2. OK — B033 narration verbatim (id B033): "Let's keep that picture for later. Now, back to the tray." C032-035-2 tagged in B033.md line 7.
3. OK — B034 narration verbatim (id B034): "Which one would you expect to move faster?" C032-035-3 tagged in B034.md line 7.
4. OK — B035 narration verbatim (id B035): "Where could we show that difference on this map? Slide the speedboat across the tray." C032-035-4 tagged in B035.md line 7.
5. OK — numberless entries: hovercraft, houseboat, speedboat do NOT appear in any B001–B031 narration (grep of final_script.json); kayak first B028/B030, runabout B025. Flag correctly recorded for CPT-MERGE.
- Duplicates: 0. Sourced (reviewer count): 4 = the 4 TEACHES lines in B032–B035.md carrying pass CPT-B032-B035 (PASSES lines are bookkeeping, not counted).
- Events added: 0. Gaps closed: 0 (report lists 4 gaps, all still open).
- authority_read: n — report states live fragment b031-035.json NOT opened (gh.py invocation error), authority package NOT opened, Doc/chat NOT read. No part file in plans/knowledge/concepts/ — concepts live only in beat files + report.
- Effective NO: CPT rule needs reviewer 5/5 ok + live fragment actually read; fragment was not read. Claims are all correct — this is a scope/authority failure, not a quality failure.
- CSV row: CPT-B032-B035,B032-B035,CPT,13:35:34,13:38:00,2.5,4,4,5,0,0,0,no,REVIEW-CPT-B032-C-B040,0,0,0,no,n

## CTX-C-B040 (B040, pass C) — EFFECTIVE yes

Verdicts (5 claims, checked against cut frames in plans/jobs/CTX-C-B040/ + live fragment):
1. OK — "cutter" label ghosted/faint at cut 264.6, full opacity at 265.1: verified visually — crop x440–700/y200–620 shows the label translucent grey at 264.6, solid cream/black at 265.1; pixel diff concentrated in that tile (mean abs diff 9.7 in tile x480–640/y480–600 vs ~0.1 elsewhere).
2. OK — photo inset large, white-bordered, mid-slide at 265.6, flash decayed: visible in cut@265.6.png (large framed inset over centre); 265.1→265.6 mean abs diff 34.7 (flash + slide).
3. OK — both cards settled bottom-left by 266.5: visible in cut@266.5.png — two small cards (2D radial left, 3D photo right) at bottom-left, full 3D radial still above.
4. OK — B040 not in live fragment: beats list in /tmp/b036-040.json (fetched from muse/section-zero-polish) is [B036, B037, B038, B039]; "B040" appears only in comments incl. F-MERGE3 "B039/B040 come back as BEAT-ADD".
5. OK — 13 boat labels at cut 264.6, counted on the full frame: speedboat, runabout, kayak, canoe, coracle, houseboat, cutter (ghosted), yacht, hovercraft, longship, trireme, galleon, carrack.
- Duplicates: 0. Sourced (reviewer count): 9 = 5 EVENTS rows + 4 PROPOSED bullets in B040.md carrying pass CTX-C-B040 (worker claimed 5; the 4 PROPOSED bullets were added by the R2 closer and also carry the pass id).
- Events added: 5. Gaps closed: 2 (0.5 s coverage; card settle ≤266.5).
- authority_read: y — live fragment b036-040.json fetched 200 (sha d36ccde9... per report, re-confirmed by beats list above); cut frames all 5 viewed.
- Effective YES: sourced 9 ≥ 3, events 5, wrong 0, json_writes 0, authority y.
- Maturity: the 4 PROPOSED bullets in B040.md (cut_cutter_label_restore, cut_photo_slide, cut_cards_settled, clutter_labels_13) flipped raw → checked by this review.
- CSV row: CTX-C-B040,B040,C,13:29:52,13:31:40,1.8,5,9,5,0,0,0,yes,REVIEW-CPT-B032-C-B040,0,5,2,no,y

## Playbook fix
- None. Note for the next loop run: H-B036/H-B037 were dispatched as legacy single-beat H rows although H for B036–B040 was already done via range row 1482 (P147). A range row covering a beat should block its single-beat H row — the dispatcher must check BLOCKERS/range coverage before re-sending legacy H rows (this is the same duplicate-dispatch defect as C-B040-R2 at 13:34).
