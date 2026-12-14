# UPDF-NARR-U01 (row 28765) — producer report

Written before flipping row 28765 from running to done-unreviewed. Approval is unchanged: the approved PDF was not edited.

## STATS
- context/units/unit-01/VISUAL_NARRATION_v9.md. Gate counts: VISUAL STORY 985 words, with 9 beat sections and 14 '## P<n>' blocks (14 of 14 desc_v4 ids, each block ≥25 words). WHY IT WORKS 259 words.
- context/units/unit-01/unit-01-APPROVED-v9-narration-appendix.pdf, 9 pages:
  - a cover page stating "APPROVED — unchanged", with the base sha256 3900601ba7b6d3c8253f286332244753ce9d2b51b32db0f2bba6cb902ee13d98;
  - narration pages, each placing an asp_v9 panel thumbnail beside its description.
  - Built with narr_pages.py appendix. sha256 25cde9e34d7ebe99d78fb1a77e997ae4aa157887bf3375b3c57bee3f68e55cb2. Copied to your_files/section-zero/ with the same SHA.
- Ran visual_gate.py --narration unit-01-APPROVED-v9-narration-appendix.pdf 100: pass True, 14/14 panels, exit 0.
- json_writes 0. No GitHub calls.

## CLAIMS
- Every block describes the film as it plays, using the measured event times from desc_v4.json. Nothing is marked TARGET. B007's voice is listed as a placeholder in desc_v4; the narration does not describe audio.
- OWED: an independent check by a different worker, per FRESH_CHECK_BRIEF_narration_v9.md.
