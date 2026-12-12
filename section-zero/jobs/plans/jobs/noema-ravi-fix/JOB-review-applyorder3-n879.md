---
id: N-879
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

# N-879 REVIEW applyorder2 n870

Source: JOB-review-applyorder2-n870.md (N-870, reviewing N-819
apply order 0→1→2→3→4→n741-last). Review only; no apply, no
self-review — Ravi is reviewer. Spot-check: all patches/jobs N-870
names exist in this directory (n741/n742/n743/n759/n762/n765/n778
patch JSONs + job docs; n804/n810/n819 job docs), no phantoms.

## Claim 1 — amendments (a) and (b) are real improvements, not restatement

N-870 earns its keep twice. (a) Splitting step 2's bundled gate —
stage n743 + n762 ops1–2 now, hold only op3 on Ravi's B007
previous-null ruling, audit alone blocks PASS — removes a false
dependency a hurried integrator would otherwise obey. (b) Extending
N-819's staleness warning from n741 to n765 trim windows
(23.2–23.9s, 198.6–210.8s: re-measure post-step-2, not just
re-hear) catches the same defect class N-819 missed. Both change
what an integrator does; neither is duplicate volume.

## Claim 2 — two gaps N-870 still leaves open

First, its own checkpoint suggestion ("name a checkpoint before
steps 3–4") is underspecified: no checkpoint artifact, owner, or
rollback test is defined, so it cannot be executed as written —
Ravi must name the snapshot mechanism or drop it. Second, N-870
accepts the atomic n743+n762 merge on N-819's arithmetic
(n762 alone 5/41 vs live 3/41 strict) without re-deriving it from
the patch JSONs; the numbers are inherited, not verified, and this
review inherits them again. verified stays 0 for exactly this
reason — chain-of-reviews is not evidence.

## Claim 3 — verdict

ACCEPT N-870 (and through it N-819 ordering) as Ravi's integration
sequence with amendments (a)+(b), conditional on Ravi: ratifying
the manifest (step 0), ruling B007/op3, defining or dropping the
pre-3–4 checkpoint, and passing the post-apply 41/41 player voice
audit. Live remains hard FAIL (3/41 strict per N-819/N-870,
unre-derived here); projection ≠ PASS, one non-Ravi clip = FAIL,
zero means zero. No further apply-order review round — next step
is Ravi integration or a named blocker, not N-88x re-reviewing
this. gaps_closed 0, plan_ready no.
