# UPDF-NARR-U09 (row 28685) — producer report

Written before flipping row 28685 running -> done-unreviewed. The independent fresh check is left to a different worker.

## STATS
- context/units/unit-09/VISUAL_NARRATION_v4.md: VISUAL STORY 1151 words (gate count), covering 11 beat sections and 15 '## P<n>' blocks (15/15 desc_v3 ids, each ≥25 words). WHY IT WORKS: 243 words.
- context/units/unit-09/unit-09-storyboard-v4.pdf: 20 pages.
  - Page 1 = v3 page 1 plus a change line.
  - Pages 2–11 = v3 pages, unchanged (split and joined with pdfseparate/pdfunite, no re-render).
  - Pages 12–20 = narration, with each panels_v3 thumbnail beside its description.
  - Built with narr_pages.py rebuild. SHA-256 af2eada32a4b389621d3c8970ddc6ef72d609b80d6fd1bf142483819743ba7c7. Copy at your_files/section-zero/unit-09-storyboard-v4.pdf, same SHA.
- visual_gate.py --narration unit-09-storyboard-v4.pdf 91: pass True, score_out 91, panels_described 15/15, exit 0.
- json_writes 0. No scene JSON, panel or balloon was edited, and no GitHub calls were made.

## CLAIMS
- Unit 9 has audio only on film (film 676.0–755.0 s, Ravi TTS), so every visual is labelled TARGET. Times are taken from the desc_v3 unit clock (film = 676.0 + t).
- Panel facts were re-read from panels_v3 by the author; see selfcheck_v4_narration.md (15/15, not independent).
- OWED: a fresh check by a different worker. Brief: FRESH_CHECK_BRIEF_narration_v4.md; output fresh_check_v4_narration.md; pass = 0 OFF.
