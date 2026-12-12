---
id: N-887
beat: ALL
kind: CODE
owner: noema
reviewer: ravi
status: done-unreviewed
claims: 3
verified: 0
wrong: 0
duplicates: 0
gaps_closed: 0
plan_ready: no
---

# N-887 CODE derivation table (per N-884)

Source read: `JOB-review-backfillplan-n884.md` only. No git, no
backfill performed. Rule: derive only from an explicit source below;
anything else goes to manual/Ravi queue — never invented, never
inferred from prose tone. Gate 0 (Ravi enum rulings, per N-884
claim 1) still blocks execution; this table is the claim-2 fix.

## Derivation table: field × source × fallback

| field | source (in priority order) | fallback |
|---|---|---|
| id | existing frontmatter `id:`; else filename suffix `-n<NNN>.md` → `N-<NNN>` if unique across inventory | duplicate/missing → manual; never renumber |
| beat | frontmatter; else filename `b<NNN>` token → `B<NNN>`; else literal `ALL` only if filename/title says ALL/review-of-plan | ambiguous/multiple beats → manual |
| kind | frontmatter if in Ravi-ruled enum; else filename `JOB-<kind>-` token if in enum | token not in enum (e.g. SKIP/BLOCKED until ruled) → manual |
| owner | frontmatter; else filename/dir owner token only if unambiguous (`noema-ravi-fix/` alone is NOT owner proof) | manual; never default to noema |
| reviewer | frontmatter; else the other party only if owner is known and Ravi ruled owner≠reviewer default | manual; reviewer==owner → manual, never auto-flip |
| status | frontmatter if in ruled enum; else explicit body status line (`status: done-unreviewed` verbatim) | SKIP/BLOCKED/done-partial → manual until Ravi maps them; never default to done |
| claims | frontmatter; else count of numbered items under an explicit `## Claims (N)` heading, and only if heading N == item count | free-text/no heading/count mismatch → manual; never count prose mentions |
| verified | frontmatter; else explicit `verified: <n>` line in body | default `0` (safe: claims nothing); body prose "verified" without number → still 0, flag for manual |
| wrong | frontmatter; else explicit `wrong: <n>` body line | default `0` only if file claims no verification; else manual |
| duplicates | frontmatter; else explicit `duplicates: <n>` body line | default `0` only under same condition as wrong; else manual |
| gaps_closed | frontmatter; else explicit `gaps_closed: <n>` body line | default `0` (safe: claims nothing) |
| plan_ready | frontmatter; else explicit `plan_ready: yes/no` body line | default `no` (safe); `yes` is NEVER derived — manual/Ravi only |

Conflict rule (all fields): frontmatter vs body vs filename
disagreement → manual queue with both values recorded; no
priority override silently wins. Every derived value records its
source (frontmatter/filename/body-line/default) in the dry-run
inventory so spot-checks audit derivation, not just body-hash.

## Claims (3)
1. Safe defaults exist for exactly four fields — verified:0,
   gaps_closed:0, plan_ready:no, and wrong/duplicates:0 only when
   no verification is claimed — because they assert nothing.
   Every other field (id, beat, kind, owner, reviewer, status,
   claims) has no safe default and must derive explicitly or go
   manual; that asymmetry is what keeps backfill from inventing.
2. Numeric body-derivation is only sound for explicit
   `field: <n>` lines and a self-consistent `## Claims (N)`
   heading; counting free-text mentions (N-884 claim 2's example)
   is banned — a prose "verified" never overrides absence.
3. Per N-884 claim 3, this table is insufficient alone: each
   ≤50-file batch must claim its files (claim-by-commit/lock),
   re-run id-uniqueness + validator against current head at batch
   start (not the stale inventory), land as one isolated commit
   so rollback=revert is real, and spot-check derivation source
   on 5/batch plus 100% of manual-queue resolutions.

## Verdict
Table ready for Ravi Gate-0 ruling (enums, SKIP/BLOCKED map,
claims=0 semantics, owner≠reviewer default). Until then:
no backfill. verified:0 plan_ready:no, reviewer: ravi.
