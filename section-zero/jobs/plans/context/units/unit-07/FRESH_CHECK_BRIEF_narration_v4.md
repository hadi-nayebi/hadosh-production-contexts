# Fresh-check brief — Unit 7 visual narration v4 (row 28645 UPDF-NARR-U07)

For a DIFFERENT fresh worker (not the author, Ravi subagent 5fd866b5). Output file: plans/context/units/unit-07/fresh_check_v4_narration.md.

Check every paragraph of plans/context/units/unit-07/VISUAL_NARRATION_v4.md against the pictures:
- 20 '### P<n>' blocks vs plans/context/units/unit-07/out/lettered/p01–p20.jpg (= the panel pages of unit-07-storyboard-v4.pdf pp2–16);
- the 13 beat intro lines and WHY IT WORKS vs the same panels + desc_v3.json (moves, proposed, proposed_src) + TRANSCRIPT_LOCKED.md visual notes + appendix_v1.json.
Per panel write a table row `| P<n> | CONFIRMED or OFF | note |`. Check specifically: every asset name, label and frame position; that motion and camera claims a still cannot show are labelled TARGET/PROPOSED; FILM TODAY claims (flat 2D fan at P1/P2/P6 moments only); times vs desc_v3.json/CLOCK_TABLE.md.
Rendered PDF: plans/context/units/unit-07/unit-07-storyboard-v4.pdf (SHA-256 5659a9d61e0ada899b36eda8e815ad1854f91db7791509d507e06ade2f3634bb), narration pp17–27: check each description sits beside its own thumbnail and no text overflows.
Pass = 0 OFF. Any OFF: fix the md, rebuild with `NARR_IMG=<unit-07>/out/lettered/p{n:02d}.jpg python3 ../narr_pages.py rebuild unit-07-storyboard-v3.pdf unit-07-storyboard-v4.pdf VISUAL_NARRATION_v4.md "Section Zero · Unit 7 · v4" "<change line>"`, re-run visual_gate.py --narration.
Author self-check (not independent): selfcheck_v4_narration.md, 20/20 after 3 corrections.
