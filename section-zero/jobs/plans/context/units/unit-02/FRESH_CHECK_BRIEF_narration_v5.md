# Fresh-check brief — Unit 2 visual narration appendix (row 28605 UPDF-NARR-U02)

For a DIFFERENT fresh worker (not the author, Ravi subagent 3a943d0c). Output file: plans/context/units/unit-02/fresh_check_v5_narration.md.

Check every paragraph of plans/context/units/unit-02/VISUAL_NARRATION_v5.md against the pictures:
- 26 '## P<n>' blocks (P7 = same image as P6) vs plans/context/units/unit-02/panels_v5/<img from desc_v5.json> and groundtruth/v1/contact_v1.jpg (raw player frames);
- the 13 VISUAL STORY beat paragraphs (B009–B021 s1) and 5 WHY IT WORKS paragraphs vs the same panels + desc_v5.json moves + beat-file camera rows (plans/context/B0NN.md, grep camera).
Per paragraph write CONFIRMED or OFF (+ what is wrong). Check specifically: camera claims (push/crane in B009 only, locked overhead afterwards), every asset name and position, TARGET labels on the twice token (P8–P14) and the B016 guide entry, beat/screen times vs desc_v5.json.
Rendered PDF: plans/context/units/unit-02-APPROVED-v5-narration-appendix.pdf (SHA-256 259e3ab6b4f6707eda0d2f7f77fe9b6fe6a2b127c7d0ec76004e1fb1135bf88d) — also check each description sits beside its own panel and no text overflows.
Pass = 0 OFF. Any OFF: fix the md, rebuild with build_appendix_u02_v5.py, re-run visual_gate.py --narration.
