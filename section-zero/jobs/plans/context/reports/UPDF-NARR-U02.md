# UPDF-NARR-U02 (row 28605) — producer report

Written before flipping row 28605 pending -> done-unreviewed. Review / fresh check left to a different worker.

## STATS
- Plan change 21:50 (Hadi 21:48 approved Unit 2 v5 at 100%, unit-02/APPROVED.md): no v6; separate appendix PDF, approval/panels/balloons/transcript untouched.
- context/units/unit-02/VISUAL_NARRATION_v5.md: 3,535 words total; VISUAL STORY 13 beat paragraphs (gate count 1385 words), WHY IT WORKS 5 paragraphs (gate count 356), PANEL BY PANEL 26 '## P<n>' blocks (45–62 words each, 25/25 desc_v5 panel ids + P7 shown-in-P6 note).
- context/units/unit-02/build_appendix_u02_v5.py -> context/units/unit-02-APPROVED-v5-narration-appendix.pdf, 13 pages (cover, 9 panel pages with panels_v5 image + description beside it, VISUAL STORY, WHY IT WORKS), 8,605,275 bytes, SHA-256 259e3ab6b4f6707eda0d2f7f77fe9b6fe6a2b127c7d0ec76004e1fb1135bf88d; copy your_files/section-zero/unit-02-APPROVED-v5-narration-appendix.pdf, same SHA. PDF not in the text commit.
- visual_gate.py --narration unit-02-APPROVED-v5.pdf 100: pass True, score_out 100, panels_described 25/25, exit 0; same on the appendix PDF. gate(desc_v5, panels_v5, fresh=fresh_check_v5.md) True, 0 fails. --panel-test and --narration-test pass.
- json_writes 0; no scene JSON, beat file or approved PDF edited; no GitHub API calls.

## CLAIMS
- Camera: push+crane only in B009 (lens leads crane, overhead ~41.1 s), locked overhead to B021 s1 — from B009.md camera row and B010–B021 "no camera move" rows.
- Every TARGET item labelled: quoted "twice" token, pulses, 4→8 link (P8–P14) and the on-cue B016 guide entry (ALLOC-1840).
- Noema NOEMA_XCHECK_U02_v5.md (21:48) folded: defect 2 (P9 unpulsed spoken 'twice') and defect 3 (P14 frame beat +7.66 s precedes its line at +8.07 s; rule-leave not shown) written into the P9/P14 blocks. Her file is an evidence audit, not a pixel verdict.
- Live caveat stated: from ~1:24 live visuals run 2–8 s ahead of the voice; narration gives the beat-local order.
- OWED: different-worker fresh check, brief context/units/unit-02/FRESH_CHECK_BRIEF_narration_v5.md -> fresh_check_v5_narration.md, pass = 0 OFF.
