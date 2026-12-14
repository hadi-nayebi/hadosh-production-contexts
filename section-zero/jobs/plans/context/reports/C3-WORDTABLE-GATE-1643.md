# C3-WORDTABLE-GATE-1643 — C26/C27 word-table gate

Row 55411, lane learning. Added C26 (word t1>t0) and C27 (normalized word tokens == normalized transcript tokens: lowercase, punctuation stripped, hyphens split) to plans/core/compartments/compartments_core.py CHECKS + beat_audio; planted tests (zero-duration, misspelt, duplicated) + hyphen-pass case in selftest_synthetic.py; README C01–C27. Unit JSON word tables not edited — findings are the deliverable.

Selftest: OK checks 27 (covered 27), planted tests 46/46 refused with right check id, hyphen/case/punctuation normalization PASSED, exit 0.

consumer-check: python3 plans/core/compartments/check_all.py --config plans/context/compartments.config.json --summary
{"summary": {"video": "section-zero", "findings": 5, "by_check": {"C26": 1, "C27": 4}, "by_unit": {"unit-01": 1, "unit-03": 1, "unit-05": 3}, "checked_units": ["unit-01", "unit-03", "unit-05"], "missing_units": ["unit-02", "unit-04", "unit-06", "unit-07", "unit-08", "unit-09", "unit-10", "unit-11", "unit-12", "unit-13", "unit-14"], "not_compartments3": []}}

Findings (exactly the census defects, exit 1):
- C26 unit-01 B009 B009.w15 yacht t0==t1==5.4257
- C27 unit-03 B022 gallion vs transcript galleon
- C27 unit-05 B049 boatward vs boat word
- C27 unit-05 B052 and vs in (room for it ___ here)
- C27 unit-05 B055 duplicate back
B053.1 three-dimensional hyphen case passes (no finding).
