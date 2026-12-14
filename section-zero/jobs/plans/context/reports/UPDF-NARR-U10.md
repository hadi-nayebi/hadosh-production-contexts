# UPDF-NARR-U10 (row 28725) — producer report

Written before flipping row 28725 from running to done-unreviewed. The independent fresh check is left to a different worker.

## STATS
- context/units/unit-10/VISUAL_NARRATION_v3.md
  - VISUAL STORY: 1479 words (gate count). It has 7 beat-group sections and 25 '## P<n>' blocks, covering all 25 panel ids in desc_v2.
  - WHY IT WORKS: 283 words.
- context/units/unit-10/unit-10-storyboard-v3.pdf: 25 pages.
  - Page 1 is v2 page 1 plus a change line.
  - Pages 2–14 are v2, unchanged.
  - Pages 15–25 are the narration, with each panels_v2 thumbnail beside its description.
  - SHA-256 b27c7f8d68e72a53db008ed56cf18a6485bc9aaa6420f2b229807987b9671fa2. A copy is at your_files/section-zero/unit-10-storyboard-v3.pdf with the same SHA.
- visual_gate.py --narration unit-10-storyboard-v3.pdf 76 (page-1 score 76; capped at 79 until Hadi reviews): pass True, panels_described 25/25, exit 0.
- json_writes 0. No scene JSON, panel or balloon was edited, and no GitHub calls were made.

## CLAIMS
- Unit 10 has no picture layer, so every visual is TARGET. The clock is the ESTIMATED desc_v2 unit clock; real times come from the TX-U10-LOCK takes (row 11762).
- The P20 phantom-origin marker is cross-referenced to the Unit 5 marker, row 29852 UNOTE-U10-B088-3-MARKER, as TARGET.
- OWED: a different-worker fresh check, using brief FRESH_CHECK_BRIEF_narration_v3.md and writing fresh_check_v3_narration.md.
