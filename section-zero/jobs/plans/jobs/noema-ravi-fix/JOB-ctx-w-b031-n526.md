---
id: N-526
beat: B031
kind: W
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 17:53 EST"
branch: muse/sz-jobs
---

# N-526 W B031 primary recheck (observe only, read-only text/grep, no project code run)

Primary read: `assets-intake/glaze/{README.md,production-notes.md,checkpoint.json,scene/README.md,scene/registration.json,source/make_map.py}` + `sz-jobs/section-zero/jobs/plans/context/B031.md`. Dedup vs `JOB-ctx-w-b031-n248.md`: its duration trap, absent-package, 12-vs-13 and label-style claims are NOT repeated. ARC: none newly sourced in glaze (no B031/ARC line), so none claimed. plan_ready: no. Reviewer ravi, pending-review, never self-review.

## 3 claims, 0 duplicates
1. **Pin geometry independently corroborated for 2/12 vessels:** glaze `scene/registration.json:1` origin `[688.0,489.0]` matches B031.md origin (688,489) exactly; speedboat `[762.255,567.234]` and houseboat `[782.797,571.862]` round to B031.md pin tips (762,567)/(783,572). PLAN reuses this registration for those two pins rather than re-deriving; other 10 pins remain radial-only, uncorroborated here.
2. **Glaze source is not self-contained for B031 words:** `source/make_map.py:4-6` imports the vessel word list from absent `/mnt/data/cut31` (`words.py`/`stage`), and `:40` timing edits from absent `/mnt/data/cut35/edits.json` (both verified absent on this machine). So glaze cannot rebuild/verify the full B031 word set locally; sync of cut31/cut35 (or radial/) is the preflight blocker, distinct from N-248's radial-absence note.
3. **Frame-clock overlap to reconcile, not assume:** glaze `checkpoint.json:4-7` is a 7298-frame master through Beat 37 with `comparison_take_frame: 6249`; B031.md places B031A at frames 6091–6390 on the radial review master. 6249 falls inside that range, but masters differ (7298 vs radial), so CLK must map glaze↔radial↔film clocks before any B031/B031A cut is placed from frame numbers.

## Gaps
- cut31/cut35 + radial/ sync; CLOCK B031 row; 10/12 pins uncorroborated; clock mapping (claim 3). gaps_closed: 0.

STATS: `N-526,B031,W,17:51,17:53,2,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y`
