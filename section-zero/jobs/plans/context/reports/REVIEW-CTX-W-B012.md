# REVIEW-CTX-W-B012 (REVIEW-CTX-0113, row 10709, 2026-12-13 01:21 EST)

- ok alignment onsets But 51.093/suppose 51.213/numbers. 52.393-52.833/What 53.493/tell 53.993/meanings 54.733/words? end 55.713 — alignment.json (parsed), bare-suppose timeline.json:315
- wrong cite shot_action: cited shot.json:13 (background) for action at :14 — fixed cite to shot.json:14; action/background text itself ok
- ok verification 50.3-55.9/168f/firstWord 50.46/lastWord 55.08/hold 0.82/asr 18/corr 0.999989/margin 21.1 — verification.json:2-13
- ok neighbours: lift-away shot.json:14 + nextSentence shot.json:35
- ok gap clock bases: shot cues 50.58/53.36 shot.json:16-33 vs timeline/alignment +0.6333, spec beat12 51.600-56.830 spec.json:58-61, final_clock 52.133-57.367 (parsed)
- counts: new_items 4, sourced 4, verified_ok 4, verified_wrong 1, duplicates 0, playbook_defects 0, gaps_closed 0 (gap opened, not closed by this job), events_added 0, maturity raw->checked x4 on verified PROPOSED rows, effective yes.
playbook fix: producer cites the exact line range containing every claimed value (range-end check: sed the last cited line) and writes context/reports/<JOB>.md before done-unreviewed.
