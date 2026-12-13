# Unit 6 v1 rebuild fidelity review — REV-0113 2026-12-13 01:25 EST (independent, queue a)
Verdict: yes, corrected (duplicate panel image; score 74.95 recomputed, not 80%-showable yet).
- desc_v1.json (rebuilt 01:13): 21 panels, balloons <=2 all, moves 21/21, keepout 21/21, every balloon verbatim in TRANSCRIPT_LOCKED.md (0 missing); audio_owed panels 8/9/10 (B059.1/B060) named.
- panels_v1: 21 images (was 8 at REV-0053 — unit_panel_image_gap now 0) but only 20 distinct md5: p14.jpg = p15.jpg duplicate-copy defect.
- consolidation_v1.json recomputed: 74.95/100 (frames15 words10 comic15 transcript5; fresh_check 0/14, noema 0/5, collage 7/10, description 13.95/15, clock 9/10). Comic done=1.0 overclaims while p14=p15.
- PROPOSED: B059.1 slot-machine panel should land its three axes one per reel-stop on the words, not all at once — src: plans/context/units/unit-06/TRANSCRIPT_LOCKED.md (B059.1 line) — ARC-8 — pass: REV-0113 — maturity: raw
playbook fix: duplicate panel images counted by md5 distinctness, not file count (unit_panel_image_gap counts files only).
