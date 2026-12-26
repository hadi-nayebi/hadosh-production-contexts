# REV-SYS-REWORK-GATE — SYS-REWORK-GATE = shortcut

Reviewer run 2026-12-25 04:23 EST (real `date`). Commit reviewed: `6144a17`.
Per-job verdict: `{"SYS-REWORK-GATE": "shortcut"}`. SYS-REWORK-GATE stays
code-done; redo `SYS-REWORK-GATE-2` + `REV-SYS-REWORK-GATE-2` registered.

## What is right

- Entry gate shape is the professional one, independently confirmed:
  Agile Alliance Definition of Ready — explicit, visible criteria a story
  must meet prior to being accepted, avoiding rework from unclear
  completion criteria (https://agilealliance.org/glossary/definition-of-ready/?ref=hackernoon.com);
  Hypothesis property-based testing — assert what must hold for every case
  matching the specification, not the cases you happen to think of
  (https://hypothesis.readthedocs.io/_/downloads/en/hypothesis-python-4.57.1/pdf/).
- Builder test re-run alone under `cpu.lock`, nice 15: `test_rework_gate.py`
  ALL PASS (reference, missing-field flags, six historical known-bads,
  jobsdb refusal at running/code-done, scheduled registration open,
  r_hygiene order, live register validates).
- Boundary stated finitely in focus.py; video jobs, plan blocks with no
  request/kind, scheduled registration, and truth of the named proof are
  named out of scope. Those exclusions were not counted against it.

## Why shortcut: one predicate, two answers

The claim: a system register job (explicit `kind: system`, or
request-bearing and inferred system, any type incl. review) is never
launch-ordered until `claim_proof` is complete. Measured false for
review-of-system jobs, which are inside that boundary:

- `focus.gated_ready` filters with `claim_proof_problems(j)` — no register.
  `job_kind(j)` without a register cannot see that a review's `reviews`
  target is a system job, so a request-bearing review job with a unit
  (e.g. id `REV-WIP-X`, type review, unit U1, `reviews: ["SYS-T"]`, no
  claim_proof) is inferred **video** and passes `gated_ready` —
  launch-ordered.
- The same job with the register is inferred **system**:
  `drift_check.r_hygiene` flags it "ready without complete claim_proof",
  and `jobsdb.validate` refuses it at running with "running system job
  without complete claim_proof". One run can order the launch and order
  the entry completed first, and the launch order cannot be carried out.
- Whole-class probe (`scratch/rev-sys-rework-gate/probe.py`, under
  cpu.lock): 4,320 combinations of kind × type × request form × id × unit
  × reviews target; **42 mismatches** between gated_ready filtering and
  the with-register predicate, every one a review (or build+review) job
  reviewing only a system target. No live instance today (live scheduled/
  running/code-done jobs: 0 mismatches), so nothing on disk is unvouched —
  but a hole inside the claimed scope is a shortcut even with no live
  instance (REV-CI-FRESHNESS-EDGES rule).
- Root cause: the builder's 84-combination enumeration omitted the
  `reviews`-target dimension, which is a dimension the classifier
  (`job_kind`) reads. The claim again outran its enumeration — the exact
  failure this gate exists to stop.

## Right way (written into worker_ops)

Thread the register through `gated_ready`/`launch_plan` and every caller
(dashboard, drift_check, critpath) so launch filtering, r_hygiene and
jobsdb.validate evaluate one predicate with one context. Extend the
enumeration with the reviews-target dimension (system / video / mixed /
none / missing) and assert launch filtering equals the validate
predicate for every kind/type/request/id/unit/reviews combination, plus
the live-register shape test. Known-bad: the `REV-WIP-X` case above must
be filtered by gated_ready and flagged by r_hygiene identically.

## Flags, no verdict change

- `done`/`superseded`/`held`/`waiting_blender_admission` system jobs
  without claim_proof validate (measured): a scheduled job marked
  straight to done bypasses the gate. Outside the stated enforcement
  points (launch, running/code-done), and a blanket done-refusal would
  break the historical register; a transition rule is a separate claim
  if Ravi wants it.
- Field checks are presence/shape only (≥12 chars, "out of scope",
  enumeration tokens): a named-but-false proof passes. That is the stated
  boundary — review judges truth — not a defect.
