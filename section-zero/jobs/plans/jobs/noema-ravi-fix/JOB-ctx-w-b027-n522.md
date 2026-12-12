---
id: N-522
beat: B027
kind: W
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 17:52 EST"
branch: muse/sz-jobs
---

# N-522 W B027 primary recheck (read-only text/grep, no code run)

Preflight PASS: primary `~/workspace/section-zero/assets-intake/glaze` present; `sz-jobs/section-zero/jobs/plans/context/B027.md` read (plan_ready:no, gaps_open:4, sources_read:0, CLOCK row missing). Dedup vs JOB-ctx-w-b027-n244 (3-arrow count, cut-plate/clock non-transplant, continuity) and JOB-ctx-code-b027-n466: none repeated below.
ARC-tag (sourced only, no numeric ARC in sources read): direction-born — B027.md CONCEPTS "two numbers point in a direction; direction fits words better than a single value", sets up B028–B030 direction test.

3 load-bearing claims, 0 duplicates:
1. **Name/plaque provenance splits inside B027.** `glaze/source/early.py`: encoder 1280x720@30, loop 5710 frames; `replace_names` only frames 1067–3849 and its templates cover only canoe/yacht/galleon (no runabout/kayak), while `axisfix` runs unbounded from frame >3640. At N-244's B027 glaze window (~168–180s ≈ frames 5040–5400) boat names are therefore original plate, axis plaques are re-typeset overlay. Decision: legibility/registration review must check names and plaques as separate layers; a plaque fix cannot be cited as evidence names were refreshed.
2. **Plaque redraw is colour-gated and can silently skip.** `early.py` boxes: 'Longer history' (302,267,514,305), 'More recent designs' (302,553,588,591), 'Size' (1070,450,1145,484); fill (22,54,64), footprint expanded (x-12,y-8,r+16,b+8), but a box is skipped unless sampled colour passes `c[0]-c[2]>=12 and mean<=115`. Decision: frame-check B027 entry/exit for plaque flicker/dropout where arrows/guides cross the sample point; text alone cannot PASS plaque stability.
3. **Style spec exists in primary but B027.md doesn't cite it.** `glaze/production-notes.md` + `checkpoint.json` type block: Noto Sans, engraved names regular 37px, vessel tags 32px, axis plaques bold 28px sentence case on dark, names singular/lowercase, current 2D label offsets are part of the composition, name-to-pin leaders to verify. B027.md lists "style sheet cite" missing. Decision: cite production-notes/checkpoint as the B027 style source in the context sync; do not invent sizes. checkpoint.json (fps30, frames7298, end_beat37, status "editorial review") carries no B027 beat timing, so it cannot fill the CLOCK gap.

Gaps: CLOCK B027 row, live STABLE sync, event table, Hadi direction check (all per B027.md); plaque flicker frame-check; plan_ready=no. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-522,B027,W,17:50,17:52,2,3,3,0,0,0,0,pending-review,ravi,0,0,1,no,y`
