# Fresh-check brief — Unit 9 visual narration v4 (row 28685 UPDF-NARR-U09)

This check is for a DIFFERENT fresh worker, not the author (Ravi subagent 5fd866b5). Write the output to plans/context/units/unit-09/fresh_check_v4_narration.md.

**What to check.** Check every paragraph of plans/context/units/unit-09/VISUAL_NARRATION_v4.md against:
- the 15 '## P<n>' blocks, compared with plans/context/units/unit-09/panels_v3/p01–p15.jpg;
- the beat intro lines and WHY IT WORKS, compared with desc_v3.json, appendix_v3.json and TRANSCRIPT_LOCKED.md.

**Output format.** Write one table row per panel: `| P<n> | CONFIRMED or OFF | note |`.

**Check specifically:**
- every tag, colour and frame position;
- that every visual claim is labelled TARGET (the film has audio only);
- times against desc_v3.json t0/t1;
- that no 'transformer' word appears.

**Rendered PDF.** plans/context/units/unit-09/unit-09-storyboard-v4.pdf (SHA-256 af2eada32a4b389621d3c8970ddc6ef72d609b80d6fd1bf142483819743ba7c7). Narration starts on p12. Check that each description sits beside its own thumbnail and that no text overflows.

**Pass and fix.** Pass = 0 OFF. If any panel is OFF:
1. Fix the md.
2. Rebuild with `NARR_IMG=<unit-09>/panels_v3/p{n:02d}.jpg python3 ../narr_pages.py rebuild unit-09-storyboard-v3.pdf unit-09-storyboard-v4.pdf VISUAL_NARRATION_v4.md "Section Zero · Unit 9 · v4" "<change line>"`.
3. Re-run visual_gate.py --narration.
