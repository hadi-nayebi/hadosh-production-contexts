# PROPOSAL (not active) — job template CTX-GAPCLOSE
Pipeline/stage: Unit PDF · 2 consolidation
Status: draft for Hadi's consent (2026-12-14 18:07). Not wired into any cron, lane or queue.

## Purpose
Close one named context gap line for one beat from a full outside source.

## Inputs / requirements
- beat file plans/context/beats/<B>.md
- gap line id
- canonical source path (ls-checked)

## Steps
1. ls the canonical source path; absent = exact error, not a guess.
2. Write the closing line citing the outside source (never the beat file itself).
3. Re-read the beat file after write: anchor lines intact.
4. Flip the row only when the gap marker is gone in the landed file.

## Done-check
Gap marker absent at fresh head; citation resolves to an existing outside file; anchor lines unchanged.

## Commit signature
`cd plans && timeout 600 python3 context/jobcommit.py CTX-GAPCLOSE-<U|B id>-<HHMM> "<one line>" --author <lane: context|learning|reviews|dispatcher|noema|ravi> --files jobs/ctx/<row>.md <target files>`
One row file + its targets per commit. No GitHub calls from the worker.

## Measured size (PIPELINES_PROPOSAL.md § sizes)
- Atomic jobs per deliverable: 98–209 per unit (U1–U5), median 127
- Duration per job: n=855 reported 0–100, med 3; cycle med 27 (GAPCLOSE)
- Rework: redo 7.5% · review-failed 2% · effective-no 8%

## Lessons baked in
- L-782 absent source: ls the canonical path
- L-791 a governing-status bullet is not a gap
- L-801 ref freshness = source version, not mtime
- L-834 anchor-line loss on beat-file rewrite
- L-838 a queued write is not landed
- -R cause (3 rows): wrong source vs primary source
- -R cause (3 rows): worker read only the context file and missed the existing one
