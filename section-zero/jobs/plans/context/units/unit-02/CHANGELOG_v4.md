# Unit 2 storyboard — changelog v3 → v4 (UPDF-99-U02-1600, 2026-12-13 ~16:30 EST)

Clock: live v97 (12f52f4b), mixed mode, plus a beat-local offset for every line (offset = time minus the beat's live start, beats[].start). Ravi-mode voice times are not used.

1. Re-timed all 26 spoken lines from the takes live v97 plays. Source: groundtruth/ASR_WORDS_LIVE.json, built by asr_live_u02.py; B015 and B019 were transcribed fresh because their files changed. B009–B015 keep their times, B016–B018 move +6.00 s, B019 is timed from the new ravi-b019 take, B020–B021 move +8.28 s.
2. P14 (B015 arithmetic line) is timed from its own take: 83.02–86.90 s, beat-local +8.07 s. Caption pace went from 29.9 to 11.8 chars/s. The worst panel is now P15 at 18.7, under the cap of 20. No balloon split was needed.
3. P23 (B019 "by one property") is timed from its own take: 115.77–121.71 s.
4. One-copy rule: the v3 P6 and P7 images were pixel-identical, and visual_gate refused the pair. They are now one panel, P6–P7, carrying both B012 balloons. The second balloon sits on the empty felt above the line (low_band 0.28–0.56). No art changed. The collage was re-laid as 5 pages of 5 panels.
5. Frame times are shown on the live clock using the same beat-local offset as the player the frames came from. The moves text was converted the same way: P15, P20, P22, P23 and STRENGTHS_WEAKNESSES.md.
6. Noema's cross-check (NOEMA_XCHECK_U02.md) is credited. Her two citation slips are fixed: weakness 5 now cites P24–P26 (it said P23–P25), and Appendix §1 now cites P26 (it said P25).
7. Weakness 7 is rewritten. The arithmetic line is live in Ravi's voice, and the Hadi clone is still owed.
8. Film items now get their own section (Appendix 6) instead of being folded into the PDF score: the clones for B015 and B019, ASR mismatches on B010 and B020, and the live visual-cue drift from about 1:24. There are 0 narration overlaps in Unit 2.
9. The noema and fresh_check items are read from noema_status.json and fresh_status.json, so a single command rebuilds after Ravi fills them.
10. (16:45 EST, after fresh_check_v4.md P23 OFF) P23 re-lettered by code only: keep-clear [0.15,0.56,0.88,0.78] added over the guide + order register, balloon 2 moved to the felt/rim strip below the guide (low_band 0.79–0.985), tag strip at the panel's bottom edge; register (three teal keys + brass keeper) fully visible. No art change.
