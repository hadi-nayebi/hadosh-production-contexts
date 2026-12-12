---
id: N-568
beat: B075
kind: W
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 17:59 EST"
branch: muse/sz-jobs
---

# N-568 W B075 primary recheck

Preflight: primary present (`~/workspace/section-zero/assets-intake/computer/`), context present at `sz-jobs/section-zero/jobs/plans/context/B075.md`; text/grep only, no project code run. Dedup vs `JOB-ctx-w-b075-n272.md` (numbering 65a, purpose groups/cruise-ship, flight/hold): none repeated below.
ARC (sourced only): ladder — smaller directions sort kinds inside a family, e.g. sport/transport, home/patrol — src: B075.md `hadi_direction[3]` LADDER.

3 load-bearing claims, 0 duplicates:
1. **B075 animates one exemplar per named kind, already mid-transfer at entry.** Scene time for 65a runs pose 167.6→176.8 (`shot_clock.py` poses), i.e. `q=t-121.4` = 46.2→55.4 in `purpose_return.py`. Its q≥38 transfer table (L205-209) is patrol/cutter start 39.2 dur 6.8 (done before B075), sport/speedboat 41.65+7.3=48.95 factor 2.30, transport/galleon 44.1+7.45=51.55 factor 2.15; label cues sport q49.0, transport q51.6 (L236) land just after each transfer completes. PLAN must not restart sport/transport from the fan at B075 entry, nor animate every sport/transport vessel: the other boats stay as fan tips while speedboat/galleon exemplars carry the kind direction (comment L203-204: translation + positive scaling preserve direction), then each opens a spread (`house_plane[::2]`, ×0.65, L219-224) that fades over ~4.1 scene-seconds.
2. **Primary B075 exit dissolves the kinds back into the mean — it is not a settled kinds tableau.** `concept_only=ease(q,49.0,55.4)` (L119) blends every individual arrow tip toward `bmean` (L122) across the second half of the beat, and final callouts house (730,72) / boatness (1100,478) fade in q52.3-53.3 (L231-233). So any inserted B075a kinds hold must be placed before ~q49 or explicitly restore the fan; taking the primary exit frame as B075a's tableau would show collapsed arrows, contradicting a kinds-sorting line. This sharpens, not repeats, N-272's hold warning.
3. **B075.md grounded_* block does not describe B075 — do not import its timing.** Context `grounded_line` is "A vessel made to travel on water. What word did you just think of?" with 6.8s / voice 0.68-4.14s (B075.md grounded_* bullets, src grounded story-timeline/timing), while primary computer 65a line is "The other boats give us steps of their own. Some point toward sport, others toward transport." (`review-word-timing.json` beat 65a, start 193.71, sport 196.43-197.01, transport 197.56-198.22; `voice65a.wav` present), matching B075.md's own narration bullet. The grounded block is a different beat's mapping (context itself flags it OPEN); using 6.8s for B075 would mistime it vs the 5.27s review-clock 65a duration.

Gaps: grounded mapping unresolved (needs C pass per B075.md), B075a hold placement vs q49 collapse unratified, placed Ravi onsets unmeasured, plan_ready=no, json_writes=0, reviewer ravi pending-review (no self-review).

STATS: `N-568,B075,W,17:58,17:59,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
