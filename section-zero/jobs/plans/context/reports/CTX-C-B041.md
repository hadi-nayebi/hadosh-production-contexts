# CTX-C-B041 — C pass (cut frames every 0.5 s), B041

Job CTX-C-B041, row 0289, beat B041, family C, stage observe. Cut range (CLOCK.md, CLK-R corrected): 267.66–270.24 (2.58 s). Cut: review-cut-2e35928.mp4. Frames grabbed @267.66, 268.16, 268.66, 269.16, 269.66, 270.16 (0.5 s grid) + boundaries 267.56, 270.34, pixel-diffed (PIL, PNG grabs). Note: an earlier draft of this report already existed (same conclusions, JPEG grabs); this run re-grabbed and re-measured every claim independently and confirms it.

Finding: B041 is a pure still hold. All 6 in-beat frames noise-identical (pairwise mean abs diff 0.011–0.025/255, max 4–6 grey levels, 0 px >10). No camera move, no sweep/glint, no fade, no new element. 13 labels incl. cutter present from 267.66. No pair-highlight tip rings in B041. Thumbnails stay opaque to 270.16. Boundaries identical (267.56 pre-beat, 270.34 post-beat, mean ≤0.034 vs in-beat).

STATS new_items=6 sourced_items=6 events_added=0 gaps_closed=2 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no

CLAIMS:
1. Cut frames @267.66–270.16 (0.5 s grid) are a noise-identical still: pairwise mean abs diff 0.011–0.025/255, max 4–6, 0 px >10 — src: review-cut-2e35928.mp4 frames + PIL diff.
2. All 13 vessel labels incl. cutter present at 267.66, so cutter appears before B041 — src: cut frame @267.66.
3. No pair-highlight tip rings appear anywhere in B041; pair.py rings (code 6.2/7.35 s) fall outside the 2.58 s cut beat — src: cut frames @267.66–270.16; flower/pair.py L8-14.
4. Two photo thumbnails bottom-left stay opaque through 270.16; the W-pass fade @271.5 belongs to B042 — src: cut frame @270.16.
5. No visual change at either boundary: 267.56 (pre-beat) and 270.34 (post-beat) noise-identical to in-beat frames (mean ≤0.034) — src: cut frames @267.56, @270.34; PIL diff.
