---
id: N-901
beat: ALL
kind: REVIEW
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

# N-901 REVIEW checkpoint spec N-888 testability

Reviewed only `JOB-doc-checkpoint-n888.md`. Spec review only: no
checkpoint taken, no apply, no git. verified 0, gaps_closed 0,
plan_ready no.

## Claim 1 — artifact: FAIL

Present: `checkpoint-pre34/` bundle, `MANIFEST.json` with path /
byte size / SHA-256, byte copies post-step-2, verbatim pre-step-3
strict-audit + validator output, and "no manifest entry = steps
3-4 must not touch it."

Exact gaps making completeness untestable:

- Coverage is circular: "manifest hashes match the copies on disk"
  proves bundle self-consistency only. Nothing requires hashing
  the live post-step-2 tree at creation and matching it to the
  manifest, so a stale/wrong copy passes its own test.
- No source of truth for "every file steps 3-4 will touch": no
  step 3-4 file list, diff, or command named against which a
  reviewer can check manifest coverage before step 3 starts.
- `checkpoint-pre34/` location is only "the shared job dir" — no
  exact path; no filenames given for the audit/validator records;
  no `MANIFEST.json` schema, tree/commit identifier, or timestamp,
  so two bundles are indistinguishable.
- Files created or deleted by steps 3-4 are unhandled: a new file
  has no pre-image to copy, and a deleted file's absence is not
  representable in the manifest as specified.

## Claim 2 — owner: PASS

Owner is unambiguous and testable: the integrator performing
steps 3-4 (Ravi per N-879) creates the checkpoint as part of that
job; noema is non-integrator reviewer checking manifest-vs-copies
hashes, does not apply or roll back; dropping the checkpoint must
be recorded in HQ, silence is not ratification. Minor gap, not
blocking alone: no named fallback if the integrator changes, and
no specified sign-off record/location or deadline for noema's
hash check relative to step 3 starting.

## Claim 3 — rollback test: FAIL

Present: pre-step-3 scratch restore, re-hash all files against
manifest, re-run strict audit + validator, exact equality to
recorded pre-step-3 values (count + failing ids; inherited 3/41
correctly not itself the criterion), mismatch = STOP, actual
rollback repeats the same restore + equality check.

Exact gaps making the test non-reproducible as written:

- Scratch tree path, restore procedure/tool, and who runs/declares
  the test are unspecified; no pass/fail record artifact is named.
- Validator equality is undefined: audit equality is pinned to
  count + failing ids, but validator output compared "exactly"
  will differ on any timestamp/path/order variation — no
  normalization or field-level criterion given. The exact audit
  and validator commands/versions/inputs are also unnamed, so a
  re-run is not guaranteed to be the same test.
- Restore cannot undo additions: files steps 3-4 create are
  outside the bundle, and the spec gives no delete-list, so a
  "successful" rollback can leave step 3-4 files in the live tree
  while hashes and audit still match.
- Because Claim 1 never binds copies to the live tree, the scratch
  test can pass on a bundle that never represented the live
  post-step-2 state; equality to recorded values inherits that
  hole.

## Verdict: BLOCKED

Not PASS-as-spec. Owner element passes; artifact and rollback
elements fail testability on coverage-binding and additions.
Minimum fixes for Ravi to ratify or drop: (1) hash live
post-step-2 files at creation and require live = manifest =
copies; (2) name the step 3-4 file-list source, exact bundle
path, manifest schema, and audit/validator filenames + commands;
(3) define validator equality fields/normalization; (4) add a
created-file delete-list (or post-rollback tree listing diff) to
both the test and actual rollback; (5) name the test sign-off
record. Until then steps 3-4 must not treat N-888 as an
executable checkpoint gate. Projection ≠ PASS; zero non-Ravi
means zero.
