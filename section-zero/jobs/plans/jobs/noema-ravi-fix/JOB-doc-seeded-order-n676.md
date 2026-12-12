---
id: N-676
beat: ALL
kind: DOC
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 18:17 EST"
branch: muse/sz-jobs
---
# N-676 DOC audit: seeded-defect execution order packet

Read-only grep of 573 `JOB*.md` in ravi-fix/ only; no project code run, validator not executed. ARC-tag: cross-cutting verification gate. Operationalizes N-657 packet + N-661 priority/evidence template without restating their blind-spot claims: this is sequence, isolation, and stop rules. Never self-review; reviewer ravi pending-review.

## CLAIMS (3, 0 duplicates)
1. **8 rows = 16 isolated subcases, 0/16 evidenced run.** Expanding compound rows in N-657: T1×1, T2×2 (missing `voices.ravi`; nonexistent asset), T3×1, T4×1, T5×4 (silent; clipped TP>-1 dBTP; -30 LUFS; 44.1kHz), T6×3 (duplicate clip id; duplicate job id; wrong-type frontmatter), T7×2 (zero-size parent; absent on-screen token), T8×2 (non-Ravi root fallback; stale base) = 16. `seeded` now in 8/573 files (later audits referencing the packet, incl. N-661/N-663–N-666), still no recorded run outcome. One mutation per scratch copy; a compound seed that FAILs proves only that *something* was caught, not each subcase — compound execution would overclaim coverage.
2. **Execution order (harness sanity → identity blockers → rest), with stop rules.** Step 0: clean-tree baseline on recorded base commit must PASS, else abort packet (seeded FAILs on a red baseline prove nothing). Step 1: T6a duplicate job id + T2a missing `voices.ravi` (fast, deterministic; proves harness reports beat/id + exit≠0 before audio/geometry work). Step 2: identity blockers T1, T8a, T8b, T2b — any subcase that PASSes (defect not caught) stops all RAVI ONLY PASS claims immediately; remaining steps may continue for diagnosis only, labelled as such. Step 3: T3, T4, T7a, T7b. Step 4: T5a–d (needs crafted audio fixtures, slowest to seed). Step 5: T6b, T6c. Step 6: restore scratch, re-run clean tree, must PASS again (proves seeds did not leak into base).
3. **Ledger + completion gate.** One ledger row per subcase (16 rows): subcase id, base commit, exact seeded diff, command, exit code, verbatim FAIL naming beat/clip/id, restore confirmation. Missing field = not run. Packet complete only at 16/16 seeded FAILs + clean PASS before and after; any subcase not caught = named blind spot stays open, plan_ready=no, never conditional pass. Executor ≠ reviewer: Ravi reviews ledger; Noema does not self-certify.

## ORDER TABLE
| Step | Subcases | Gate |
|---|---|---|
| 0 | clean baseline | must PASS or abort |
| 1 | T6a, T2a | harness sanity |
| 2 | T1, T8a, T8b, T2b | identity: miss = stop RAVI ONLY claims |
| 3 | T3, T4, T7a, T7b | timing/text/geometry |
| 4 | T5a, T5b, T5c, T5d | audio fixtures |
| 5 | T6b, T6c | referential remainder |
| 6 | clean re-run | must PASS, seeds restored |

gaps_closed=0, duplicates=0, plan_ready=no, effective=pending-review.

STATS: `N-676,ALL,DOC,18:17,18:18,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
