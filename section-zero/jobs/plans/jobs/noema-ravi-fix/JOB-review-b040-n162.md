---
id: N-162
row: REVIEW-B040
beat: B040
family: REVIEW
stage: verify
status: done-unreviewed
owner: noema
updated: 2026-12-11 15:32 EST
attempts: 1
report: JOB-review-b040-n162.md
review: {reviewer: ravi, ok: 4, wrong: 5, effective: no, sourced_items: 9, minutes: 4}
start: "15:28"
end: "15:32"
branch: muse/sz-jobs
base: B040.md blob d108fb5
plan_ready: "no"
---
# N-162 REVIEW Ravi B040.md strict — FAIL plan-ready, effective=no
Read: plans/context/B040.md @muse/sz-jobs blob d108fb5 (17,339 chars, 90 lines); local brief B036-040_v3.2 + audit b036-040. No HQ.
## Verified OK (4)
1. Narration "Let's keep a picture of this pattern, too." exact; snapshot clone take/words cited ending-cues.
2. CODE claims primary-sourced file:line: flash formula 0.9333, −4 frames vs "picture", exposure, slide full-frame→200×112 (210,580), shutter gain/credit/verify <12ms.
3. OPEN-1/2/3 honest: 0.40s clock t0 conflict, W slide direction backwards, numbering 38A/beat40 vs B040.
4. C-pass 4 checked cut claims (cutter restore, slide, cards settled, 13 labels >clutter cap) frame-cited; STABLE honest not-live.
## Wrong / blocking (5 load-bearing)
1. CLOCK unresolved: cut_t0 264.867 vs flash-anchored 264.1997 vs CLOCK voice 264.60; EVENTS use 264.6–266.5, claims 4–5 flash-anchored — PLAN picking either misplaces flash/shutter by 0.4s. No single authoritative clock.
2. STALE contradiction retained: visual.timeline photo_slide truncated/wrong-direction bullet (OPEN-2) still in PROPOSED beside corrected PICTURE claim; story/visual JSON truncated mid-string ("payoff_later — src:", "captured  — src:") — machine residue PLAN cannot parse.
3. Flash placement conflict vs plan v3.2: file replicates ChatGPT flash on "picture"−0.12s; B036-040 plan §0.5 moved flash+shutter into gap BEFORE line (B033 grammar, no word covered). File never flags this decision conflict.
4. HADI pointers-only: SFX/camera rules src:none, H2 pending; hadi_direction[0-2] all src:none pass:? yet listed as direction. Walkthrough quote duplicated HADI+PICTURE.
5. Bloat/fake metrics: 49 raw / 4 checked / 0 ready, 12 src:none, 29 pass:?, chatgpt_sources[0-11] = path list counted as items, narration/story/visual/audio duplicated PROPOSED vs PICTURE. No frontmatter/plan_ready field — jobstats cannot count.
## Fix to effective
Resolve t0 with cut-audio "picture" onset; strike truncated/stale PROPOSED bullets; decide flash-on-picture vs gap-before-line with Hadi/Ravi; H2 verbatim quotes; frontmatter. Until then effective=no.
STATS: N-162,B040,REVIEW,15:28,15:32,4,9,9,4,5,6,5,no,ravi,0,0,0,no,y
