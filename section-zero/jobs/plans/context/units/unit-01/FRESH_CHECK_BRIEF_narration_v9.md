# Fresh-check brief: Unit 1 narration appendix (row 28765 UPDF-NARR-U01)

**Who:** a DIFFERENT fresh worker, not the author (Ravi subagent 5fd866b5).
**Output:** plans/context/units/unit-01/fresh_check_v9_narration.md.

**What to check:** every paragraph of VISUAL_NARRATION_v9.md.
- Compare the 14 '## P<n>' blocks against comic_test/asp_v9/p01–p14.jpg, against the approved PDF unit-01-APPROVED-v9.pdf (SHA-256 3900601b…, untouched), and against groundtruth frames.
- Check every event time against desc_v4.json.
- Check WHY IT WORKS against the same sources and against TRANSCRIPT/CLOCK_TABLE.md.

**How to record it:** one table row per panel, in the form `| P<n> | CONFIRMED or OFF | note |`.

**Appendix PDF:** unit-01-APPROVED-v9-narration-appendix.pdf (SHA-256 25cde9e34d7ebe99d78fb1a77e997ae4aa157887bf3375b3c57bee3f68e55cb2, 9 pages). Check that each description sits beside its own thumbnail.

**Pass:** 0 OFF.
**Fix route:** edit the md, then rebuild with `NARR_IMG=<unit-01>/comic_test/asp_v9/p{n:02d}.jpg python3 ../narr_pages.py appendix unit-01-APPROVED-v9.pdf unit-01-APPROVED-v9-narration-appendix.pdf VISUAL_NARRATION_v9.md "<header>" "<cover line>"`.
