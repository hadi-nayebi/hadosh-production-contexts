---
id: N-573
beat: B080
kind: W
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 18:02 EST"
branch: muse/sz-jobs
---

# N-573 W B080 primary recheck

Primary present, read text/grep only, no project code run: `~/workspace/section-zero/assets-intake/computer/` (`Direction-section-transcript.txt:65`, `notes.py:59-77`, `review-clock.json`, `review-word-timing.json` beat 67b, `frame_review.py:18-19`, `revision-review.md` Training-text callback) + `sz-jobs/section-zero/jobs/plans/context/B080.md`. Dedup vs JOB-ctx-w-b080-n277 (67b numbering, hold/no-camera, few-examples, defer mechanism, sphere order conflict — not repeated). ARC: none newly sourced in this recheck; no ARC tag asserted. OPEN gaps in B080.md (grounded vessel/container line vs narration, 8.4 vs 9.03s, C frames unkeyed) left OPEN, not resolved.

3 claims, 0 duplicates vs N-277:
1. **Timing anatomy: no internal visual cue point.** review-clock slot 67b = 8.6s; word span 225.763–234.003 (8.24s, 28 words); only inter-word gap >0.25s is `express. -> A` 0.32s. So the training-text sentence runs continuously into "Later, we'll see how" with no pause to hang a picture change on — any PLAN visual change must be timed to a word, not a breath. (B080.md proposed narration drops sentence 3; if kept dropped, slot shrinks below 8.6s and hold length must be re-derived, not inherited.)
2. **"Labels settle" has a specific referent: the two 67a tip windows.** notes.py 67a: boat view scrolled size/history/speed→purpose, house view material→location retaining floor area+age, rest of map in place, faceted surfaces change with local samples. B080's hold therefore freezes purpose (boat) + location/floor-area/age (house) as the final local state before B081 regrouping — PLAN must not reset tips to earlier groupings during/after the sphere drop-back, or the settle reads as a jump.
3. **No 67b frame checkpoint exists.** frame_review.py 'Local property windows' checks 67a at .09/.37/.75 then jumps to 68 .48; 'Concept regions' starts 68 .31. The B080 hold itself has no named visual verification frame in primary — C/verify pass must add one (settled labels legible, no regrouping started) rather than assume 67a/68 frames cover it.

Gaps: as above OPEN; placed Ravi onsets unmeasured; plan_ready=no, json_writes=0, reviewer ravi pending-review, never self-reviewed.

STATS: `N-573,B080,W,18:00,18:02,2,3,3,0,0,0,0,pending-review,ravi,0,0,1,no,y`
