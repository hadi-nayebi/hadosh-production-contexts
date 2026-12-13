# REVIEW-CTX-W-B013 (REVIEW-CTX-0113, row 10709, 2026-12-13 01:21 EST)

- ok alignment Look 56.693/four 57.053/eight. 57.413/Eight 58.333/twice 58.713/galleon 61.003/yacht? 62.223-62.523 — alignment.json (parsed); fold cues timeline.json:332-341
- ok shot action + coords 330/658/986/419/82 — shot.json:5-12
- ok verification 55.9/7s/210f/firstWord 56.06/lastWord 61.89/finalHold 1.01/pauses 0.82,0.61/words 21 — verification.json:2-15; currentEdition 56.533-63.533 shot.json:15-18
- wrong cite voice/fabrication: 350x32 leaves at make_art.py:16 outside cited :1 — fixed cite to make_art.py:1-16; voice seed 6414/gain 0.779/silences voice-recipe.json:2-21 ok
- ok neighbours/gap: survivors keep canoe off shot.json:13, next shot.json:14; gap line B013.md:95 vs cut canoe 65.1 EVENTS — real, opened (no pass tag on gap line, counted in report not grep)
- counts: new_items 5, sourced 5, verified_ok 4, verified_wrong 1, duplicates 0, playbook_defects 0, gaps_closed 0 (gap opened, not closed by this job), events_added 0, maturity raw->checked x5 on verified PROPOSED rows, effective yes.
playbook fix: producer cites the exact line range containing every claimed value (range-end check: sed the last cited line) and writes context/reports/<JOB>.md before done-unreviewed.
