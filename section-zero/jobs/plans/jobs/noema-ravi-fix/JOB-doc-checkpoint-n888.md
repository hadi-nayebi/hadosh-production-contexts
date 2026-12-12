---
id: N-888
beat: ALL
kind: DOC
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

# N-888 DOC checkpoint spec (per N-879 claim 2)

Source: JOB-review-applyorder3-n879.md. N-870 suggested "name a
checkpoint before steps 3–4" with no artifact, owner, or rollback
test; N-879 flagged it unexecutable. This spec defines all three
for Ravi to ratify or drop. Spec only: no checkpoint taken, no
apply, no git. verified 0, gaps_closed 0, plan_ready no.

## Claim 1 — artifact

Before step 3 (after steps 0–2 staged, incl. amendment (a):
n743 + n762 ops1–2 staged, op3 held on Ravi's B007 ruling), the
integrator writes one checkpoint bundle in the shared job dir:
`checkpoint-pre34/` containing (i) `MANIFEST.json` — every file
steps 3–4 will touch, with path, byte size, and SHA-256;
(ii) byte copies of those files as they stand post-step-2;
(iii) the pre-step-3 strict-audit result (count + failing clip
ids) and validator output, verbatim. No manifest entry = file
not covered = steps 3–4 must not touch it. Artifact is complete
only when manifest hashes match the copies on disk.

## Claim 2 — owner

Owner is the integrator performing steps 3–4 (Ravi, per N-879:
next step is Ravi integration or a named blocker) — checkpoint
creation is part of that job, not a separate noema task, so the
snapshot cannot drift from the tree actually being modified.
Noema's role ends at this spec; reviewer of the checkpoint
bundle is the non-integrator (noema checks manifest-vs-copies
hashes and reports mismatch; noema does not apply or roll back).
If Ravi drops the checkpoint instead, that decision is recorded
in HQ and this spec is void — silence is not ratification.

## Claim 3 — rollback test

Rollback is tested before step 3 begins, not after a failure:
restore `checkpoint-pre34/` copies into a scratch tree, re-hash
every restored file against `MANIFEST.json` (all must match),
and re-run the strict audit + validator on the scratch tree —
results must equal the recorded pre-step-3 values exactly
(same count, same failing ids; per N-819/N-870 live is 3/41
strict, inherited unre-derived, so equality to recorded values
is the criterion, not the number itself). Any mismatch = STOP:
steps 3–4 do not start until the bundle is rebuilt and the test
passes. Actual rollback, if needed mid-3–4, is the same restore
into the live tree followed by the same hash + audit equality
check; a rollback that cannot reproduce the recorded audit is
reported as failed, never assumed. Projection ≠ PASS; zero
non-Ravi means zero.
