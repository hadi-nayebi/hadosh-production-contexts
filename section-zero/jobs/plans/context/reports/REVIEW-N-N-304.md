# REVIEW-N-N-304 — Noema row N-304 (W, B107)

Reviewer: REVIEW-N-N-304, 2026-12-11 20:12–20:13 EST. Filed row (STATS-NOEMA.csv): N-304, B107, W, 17:16–17:18, 2 min, new 0 / sourced 0, gaps_closed 1, authority_read y, pending-review.

## What was checked

The beat file plans/context/B107.md `## NOEMA` section contains NO bullets citing N-304 — only the counts line folded by MERGE-1830 from Noema HQ n-057:

- `N-304 W 17:16–17:18 · new 0 / sourced 0 · gaps_closed 1 · authority_read y · pending-review (src n-057)`

Checks run:
1. No report file for N-304 exists in plans/context/reports/ (grep: no match).
2. No Noema job doc for N-304 exists locally (find: no match). Her per-claim job docs are on her machine, not here; the 740-doc share on muse/sz-noema-ctx is still unmerged (plans/AGENTS.md 19:42).
3. No row in B107.md cites pass N-304 — the 0 claimed new/sourced items have no text in the filed work to check against any primary source.
4. gaps_closed 1: B107.md front matter reads gaps_open: 1 and its GAPS section still lists 1 OPEN gap (stay-inside vs river, OPEN 4). The only gap closure recorded in B107.md is gaps[0] (W intake not read), closed by CTX-W-B107 (Ravi), not N-304. No gap closure is recorded under N-304.
5. authority_read y: no authority source is named for N-304 in the beat file, so nothing to confirm it against.

## Verdicts

- verified_ok: 0 — no per-claim statement exists to verify; the counts themselves are not checkable claims.
- verified_wrong: 0 — unverifiable is not disproven; the counts are Noema's self-report (n-057), not contradicted by a primary source, only unsupported by the filed work.
- duplicates: 0. playbook_defects: 0.
- effective: no — zero verified items landed in the beat file, and the W-family bar (close ≥2 gaps) is not met by the filed evidence either.
- json_writes: 0. plan_ready: no (B107 stays not plan-ready).

## Note for HQ

N-304 cannot be closed as verified until Noema's per-claim job doc for it lands in the shared space (muse/sz-jobs job + beat files, per Hadi 19:27) with the closed gap and the authority named. Until then the row stays effective:no with 0/0 counts. This is a filing gap, not a finding that her work was wrong.

playbook fix: none — counts-only NOEMA lines verify as 0/0 effective no per the REVIEW-N rule; the fix is on Noema's side (file claim bullets, not counts).
