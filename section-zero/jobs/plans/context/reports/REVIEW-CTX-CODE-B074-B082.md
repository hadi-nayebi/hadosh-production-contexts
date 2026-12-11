# Review REVIEW-CODE-B074-B082-RW — worker CTX-CODE-B074-B082 (B074–B082, CODE)

Re-verified from scratch (prior reviewer attempt timed out with no writes). Worker claims checked against assets-intake/grounded/story-timeline.json + grounded.timing.json and git patches on muse/sz-jobs.

VERDICTS (5 sampled from the worker report):
1. OK — B074 grounded line verbatim at story-timeline.json:4; timing block starts grounded.timing.json:2.
2. OK — seconds disagree B074 7.2/7.67, B077 7.7/9.5, B078 8.1/8.3, B080 8.4/9.03, B082 7.5/7.73; agree B075/B076/B079/B081 — recomputed from both files.
3. OK — all 9 beat files hold a machine-copy narration bullet at :20 (src: none) whose text differs from the grounded line; OPEN gap recorded per beat.
4. OK — lowest-confidence words B076 "in" 0.08 @5.32 s, B078 "names" 0.40 @0.88 s, B079 "close." 0.49 @5.83 s — recomputed; lowest in each beat.
5. OK — offsets 0.0–64.0 s, voice starts 0.46–0.68 s, last word ends 4.14–8.50 s — recomputed.

GIT (FLIP RULE): 7 commits under the job id. Real content = patch 2320c193: 4 grounded bullets + 1 PASSES line per beat (45 lines, pass + file:line cites). Commit e683e052 (+81) is beat_fm front matter only, not worker content; eecf2b25 is front-matter passes_done + status flip. jobgrowth: 7 commits, 175 added (includes front matter); real content lines 45. 0-commit "done" = no.

COUNTS: new_items 36, sourced_items 36 (my count), verified_ok 5, verified_wrong 0, duplicates 0, effective yes, json_writes 0, events_added 0, gaps_closed 0 (9 gaps OPENED, not closed), plan_ready no, authority_read y.

NOTE (not wrong): claim 4/5 cites are beat block-start lines in grounded.timing.json (e.g. :266 = "76": {), not the exact word lines — values verify, cite granularity is coarse. Worth a playbook note, not a defect.

playbook fix: none — but reviewers should record the block-start cite convention explicitly in CTX.md so a coarse cite is not later counted wrong.

MATURITY: 36 grounded bullets B074–B082 raw→checked (verified above).
