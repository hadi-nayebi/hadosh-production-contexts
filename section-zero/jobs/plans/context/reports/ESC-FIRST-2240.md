# ESC-FIRST-2240 report (2026-12-13 23:06 EST)

## 1. Pusher front-matter merge (Noema n-1115..1118, row 30352)
Cause: 22:20 body union kept stamp lines, but front matter came whole from the newer-`updated`
side, so 8 rev2218 status flips reverted when a Ravi lane only bumped `updated`.
Fix: `plans/context/jobguard.py` `merge_fm()` — field-by-field vs base; only-changed side wins
each field; both changed: status by rank done > done-unreviewed > running > claimed > pending
(never regresses), `updated` = max, other fields newer side; no-base same rank/max rules.
Call sites unchanged (branchsync.reconcile x2, pusher.merge_moved) — all go through merge_row.
Test: `plans/context/tests/test_stamp_loss.py` case E (remote done flip 22:18 vs local
updated-bump 22:20): OLD code FAIL (status claimed, 4/5), NEW code PASS 5/5. Extra checks:
no-base verdict flip kept; deliberate requeue vs base still stands.
Pusher restarted via supervise (old pid 28717 → new pid 39639; supervise stale-check only
watches pusher.py, so killed first). Heartbeat 22:56 EST, batches landing.
Noema told: Drive HQ r-433 (kind order, no typed `at`), postgrep after 22:45, dl 20 min.

## 2. Unit 4 v7 → real 99
v15 fresh FAIL defects fixed: (a) P7 coracle ray green again — panels_v7 median (31,116,66)
vs frame (29,117,67); fix_tags_v7 stroke mask now requires b/g > 0.65 so the green ray is not
recoloured teal. (b) Page-1 header lines shortened/spaced, no collisions. (c) Subtitle
truthful at every score ("left: fresh check v7 + Hadi 1%" at 85; "all checks done · left:
Hadi 1%" only at 99). (d) consolidation_v7 fresh_check evidence updated from the new check.
New different fresh worker (v16, 22:57 EST): PASS page 1 / P7 green vs frame / P8 houseboat
whole / narration 18/18 + VISUAL STORY + WHY IT WORKS.
Rebuild: gate True, 29 pages, raw 99.0 score 99.0. SHA-256 2a67f95b…
Copied to ~/workspace/your_files/section-zero/unit-04-storyboard-v7.pdf. Left: Hadi's 1%.

## 3. Lesson
L-694 queue-the-lane-reads-not-the-queue-that-exists (Context's colliding L-694 renumbered
to L-695 by lesson_id.py). HQ lesson-L-694-esc-first-2240 appended (messages=1609).

## 4. ESC claim state (checked 23:06 EST, dispatcher LOG + row fm)
30672 done-unreviewed, 30392 done-unreviewed, 30432 claimed (dispatcher, running).
30472, 30512, 30552, 30592, 30632, 30839 still PENDING — deadlines 22:45–22:55 all missed.
30552 B066 music still unclaimed: the 23:00 live push slips. Dispatcher refills keep taking
3 SURGE reviews + 1 overflow; overflow slot reached 30672 (22:40), 30392 (22:43), 30432
(~22:56), then bounded-rows-only after run-age 20m starved the rest.

## STATS
- test_stamp_loss: old 4/5 (E FAIL), new 5/5
- pusher pid 39639, heartbeat 22:56 EST
- U04 v7 score 99.0, SHA-256 2a67f95b
## CLAIMS
- front-matter flips never regress (merge_fm rank + vs-base)
- Noema r-433; lesson L-694 + HQ lesson-L-694-esc-first-2240
- 30552 B066 pending 23:06 EST, live push slips
