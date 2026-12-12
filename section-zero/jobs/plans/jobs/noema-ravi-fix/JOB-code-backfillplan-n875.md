---
id: N-875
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

# N-875 CODE frontmatter backfill plan (plan only, no backfill)

Sources: `JOB-code-validatorrun-n864.md`, `JOB-review-validatorspec-n866.md`.

## Claims (3)
1. Baseline (N-864, read-only run): total=717, pass=87, fail=630.
   Dominant failures: missing claims 628, verified 626, wrong 626,
   duplicates 394, gaps_closed 394, kind 375, reviewer 372,
   plan_ready 251, owner 11, beat 4, id 3. Counts drift as jobs land;
   re-baseline immediately before any execution.
2. Spec is FAIL as a backfill/gate basis (N-866): no blind backfill
   until Ravi rules canonical kind/status enums (+ SKIP/BLOCKED
   mapping), claims=0 semantics, id uniqueness + filename↔id match,
   semantic consistency (plan_ready/status vs verified, beat range),
   and case-normalised owner/reviewer (owner≠reviewer). Validator
   also needs strict exit-code mode, shared-tree (recursive) scope,
   bounded duplicates/gaps_closed, and a persisted probe/test suite.
3. Backfill must be derived, never invented: numeric fields only from
   each file's own body/claims or 0-with-explicit-unreviewed status;
   kind/reviewer/owner/beat/id only from filename, body, or claim
   record. Anything not derivable goes to a manual/Ravi queue — no
   guessed verified/plan_ready (default verified:0, plan_ready:no).

## Plan
1. Gate 0 — Ravi ruling: enums, claims=0, (f)(g)(h) semantics above,
   strict-mode exit codes, recursive shared-tree scope. No edits before.
2. Harden validator + persist probes: duplicate keys, CRLF, inline
   comments, `+1`/`01`, duplicate ids, filename↔id, reversed/
   out-of-range beats, plan_ready:yes+verified:0, case variants.
   Acceptance: probe suite passes, exit≠0 on any fail in strict mode.
3. Dry-run inventory (read-only, `--json` persisted): classify 630
   fails into (a) auto-derivable, (b) body-derivable numeric,
   (c) manual/Ravi queue; report per-field counts vs N-864 baseline.
4. Backfill script (separate job): idempotent, frontmatter-only,
   preserves body byte-for-byte, `--dry-run` diff first, one batch
   (≤50 files) per ≤5min worker, reviewer≠owner per batch.
5. Verify each batch: validator strict pass on batch, body-hash
   unchanged, id-uniqueness across tree, spot-check 5 files by eye;
   recount total/pass/fail and publish delta. Rollback = revert batch.
6. Close-out: full shared-tree strict run, dashboard recount from
   frontmatter only, residual manual queue listed with owners;
   plan_ready stays no until Ravi reviews (verified remains 0 here).

Blocker: Ravi enum/semantics ruling + validator hardening (step 1-2).
No backfill performed in this job. verified:0 plan_ready:no.
