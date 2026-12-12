---
id: N-857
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
# N-857 REVIEW validator n848 spec check

Reviewed: `JOB-code-validator-n848.md` + `validate-frontmatter-n848.py`
(same dir). Method: reran validator `--json`; unit-probed `validate()`
directly (valid, owner==reviewer, verified+wrong>claims, claims=0,
beat variants, extra field, missing+bogus, negative, float, R-id).
No validator/JOB files edited.

## Claims (3)
1. REPRODUCED: rerun now total=756 pass=126 fail=630 (N-848 reported
   753/123/630; +3 concurrent passing jobs, fail count unchanged).
   Missing-field reasons identical to N-848: claims 628, verified 626,
   wrong 626, duplicates 394, gaps_closed 394, kind 375, reviewer 372,
   plan_ready 251, owner 11, beat 4, id 3. Zero bad-value errors.
   Dashboard still covers only 126/756 JOB docs — backfill, not
   loosening, is the fix. Agree with N-848 claim 3.
2. SPEC==CODE, with holes Ravi must rule on: (a) claims=0 bypass —
   `claims:0 verified:1` PASSES (`claims>0` guard), inflating verified;
   (b) duplicates/gaps_closed unbounded vs claims; (c) exit 0 always,
   so it cannot gate CI/dashboard — needs `--strict` nonzero mode
   before anyone wires it as a gate; (d) id pattern `[A-Z]+-\d+`
   admits non-N/R ids; kind/status enums are Noema-invented, not
   checked against Ravi's authoritative branch schema; (e) missing-
   field short-circuit masks bad values (disclosed in N-848, counts
   are lower bounds) — backfill will surface a second failure wave.
   Correctly rejects: owner==reviewer, verified+wrong>claims,
   negative/float numerics, lowercase beat. Allows extra fields,
   B046-B050 and B046-050 ranges.
3. VERDICT: PASS as dry-run reporter, FAIL as gate until (a)+(c) fixed
   and enums ratified by Ravi. Do not backfill blindly to satisfy it
   before enum ruling — 630 files rewritten to a wrong enum = churn.
   Next: Ravi rules enums + claims=0; then strict mode; then backfill
   job(s) owner-assigned, reviewer != owner.

Blocker: Ravi review/enum ruling; shared GitHub/HQ push by parent
(local-only = FAIL). verified:0 plan_ready:no — not effective until
reviewed+shared.
