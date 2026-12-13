# Unit 4 v3 fidelity review — REV-0053 2026-12-13 00:53 EST (independent, queue a)
Verdict: yes, corrected. Score recomputed from consolidation_v3.json = 76.5/100 (weights sum 100; fresh_check 0, noema 0, approval 0).
- desc_v3.json: 18 panels, balloons <=2 all 18, moves 18/18, keepout 18/18; transcript_check unit-04 exit0 (22 sentences/18 panels/0 defects vs TRANSCRIPT_LOCKED).
- panels_v3: 18 images, 18 distinct md5 (v2 duplicate panels fixed); visual frame p01-p10, new p11-p18.
- DEFECT: build_v3.log 'no clear balloon spot' for panel 17 B047 (2 balloons, occ_frame 14) - balloon may cover picture; fix row 10514.
- DEFECT stale evidence: consolidation_v3 description evidence cites desc_v1.json while desc_v3.json is newest; fresh_check evidence PENDING v6. Fix row 10514.
- Curiosity/PROPOSED: B047 perpendicular reveal is the unit hinge; hold the room one beat longer before the arrow search so 'no direction left' lands (ARC step in desc proposed field; source desc_v3 panel17 moves).
playbook fix: build log balloon-spot failures must fail the build, not log-and-ship (row 10514).
