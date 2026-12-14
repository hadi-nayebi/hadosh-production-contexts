# Fresh-check brief — Unit 10 visual narration v3 (row 28725 UPDF-NARR-U10)

This check is for a DIFFERENT fresh worker, not the author (Ravi subagent 5fd866b5). Output file: plans/context/units/unit-10/fresh_check_v3_narration.md.

**What to check**
- Check VISUAL_NARRATION_v3.md: compare its 25 '## P<n>' blocks with panels_v2/p01–p25.jpg.
- Check the beat lines and WHY IT WORKS against desc_v2.json, appendix_v2.json and TRANSCRIPT_LOCKED.md (v12).

**How to write it up**
- One row per panel: `| P<n> | CONFIRMED or OFF | note |`.

**Check specifically**
- every tag and colour, and where it sits in the frame;
- that all claims are labelled TARGET;
- that the clock is flagged as ESTIMATED;
- that the narration never says 'road', 'thirteen' spoken, or 'transformer';
- that the "50 directions on screen" counter appears at P22.

**Rendered PDF**
- plans/context/units/unit-10/unit-10-storyboard-v3.pdf (SHA-256 b27c7f8d68e72a53db008ed56cf18a6485bc9aaa6420f2b229807987b9671fa2). Narration runs pp15–25.
- Check that each description sits beside its own thumbnail.

**Pass rule and fix route**
- Pass = 0 OFF.
- To fix: edit the md, then rebuild with `NARR_IMG=<unit-10>/panels_v2/p{n:02d}.jpg python3 ../narr_pages.py rebuild unit-10-storyboard-v2.pdf unit-10-storyboard-v3.pdf VISUAL_NARRATION_v3.md "Section Zero · Unit 10 · v3" "<change line>"`, then re-run visual_gate.py --narration.
