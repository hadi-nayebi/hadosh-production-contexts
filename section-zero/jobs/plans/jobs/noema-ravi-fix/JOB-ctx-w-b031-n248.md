---
id: N-248
row: "0031"
beat: B031
family: W
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:05 EST"
attempts: 1
report: JOB-ctx-w-b031-n248.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 1}
start: "17:04 EST"
end: "17:05 EST"
branch: muse/sz-jobs
---

# N-248 W B031 primary (observe only, json_writes=0)

ARC-3 (2D tilt/lift) + ARC-13ARROW build. plan_ready: no. Reviewer ravi, never self-review.

## Primary read
- final_script.json B030/B031/B032 (sz-jobs P062-full-video)
- plans/context/B031.md (CODE pass, radial/ citations)
- assets-intake/glaze/production-notes.md, source/make_map.py; oned/ listing (beat-pdfs end B020)

## 3 load-bearing claims, 0 duplicates vs B031.md CODE pass
1. **Duration trap (decision-changing):** B031 narration is one short line, "Let's add a few more vessel words." — speech 1.8s, dur 2.77s, start 210.31, src cut (final_script). But radial picture cited in B031.md is frames 5858–6090 = 7.77s re-tracing 12 pins. Picture is ~5s longer than voice: PLAN must either hold/extend beat (time insert, Ravi) or compress re-trace into 2.77s (12 traces × 0.155 stagger + 0.55 ease ≈ 2.26s — fits barely, no settle). Do not assume 7.77s slot exists in film clock.
2. **Primary package absent locally:** oned/ ends B020 (beat-pdfs 09–20), glaze/ has no B031 line (grep vessel-words = 0); radial/ package cited by CODE pass is NOT in assets-intake on this machine (only computer/Radial-*-snapshot.png). W primary for B031 = radial/ — preflight FAILS until Ravi syncs it; claims above rest on final_script + CODE citations, not radial read. gaps_closed=0, do not count effective.
3. **13-arrow count conflict:** re-trace lists 12 vessels (canoe…runabout, B031.md pin order) — ARC-13ARROW says local space always 13. Either 13th arrow (which vessel? cruise joins later B060/61) or B031 is pre-13 build step. OPEN ruling, not worker-resolved. Label style primary: Noto Sans, vessel tags regular 32px, names singular lower case (glaze production-notes:9) — cap <34 target, legibility check owed.

## Gaps
- radial/ sync (owner Ravi); CLOCK B031 row unmeasured; placed Ravi take onsets unmeasured; 12-vs-13 ruling; B031A numbering (CODE gap stands).

STATS: `N-248,B031,W,17:04,17:05,1,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y`
