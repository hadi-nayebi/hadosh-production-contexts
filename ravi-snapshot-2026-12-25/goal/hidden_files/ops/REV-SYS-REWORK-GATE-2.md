# REV-SYS-REWORK-GATE-2 — 2026-12-25 04:25–04:26 EST

Verdict: **SYS-REWORK-GATE-2 = right way** (now done). SYS-REWORK-GATE stays
shortcut, superseded by the redo. Per-job `review_verdicts` recorded.

## What was reviewed

Commit `b54bfdc`: register threaded through `focus.gated_ready` /
`launch_plan` and every live caller (dashboard `jobs_diag` + `diagnose`
plan-block path, drift_check `r_wip`/`r_mix`, critpath `_may_start`), so
launch filtering, drift `r_hygiene` and `jobsdb.validate` evaluate
`claim_proof_problems(j, reg)` with one context; fail-closed default when
no register is passed; `job_kind` recursion passes the register
(cycle-guarded). Caller grep over live ops modules (excluding scratch/old
copies) confirms no unthreaded `gated_ready`/`launch_plan` caller remains.

## Independent research

- Agile Alliance, Definition of Ready: the team makes explicit and visible
  the criteria an item must meet before being accepted; the named benefit
  is avoiding work without clearly defined completion criteria, which
  "usually translates into costly back-and-forth discussion or rework"
  (https://agilealliance.org/glossary/definition-of-ready/?ref=hackernoon.com).
  The claim-proof entry gate is that practice, enforced in code at launch
  and at running/code-done, with scheduled registration left open so the
  entry can be completed before launch — not a stage-gate on registration.
- Hypothesis property-based testing: assert what should be true "for every
  case, not just the ones you happen to think of", over all data matching a
  specification. The mechanical enumeration over every dimension the
  classifier reads is that practice for a finite domain.

## Evidence (each test alone under cpu.lock, nice 15; no Blender/ffmpeg/full CI)

- Reviewer probe `scratch/rev-sys-rework-gate-2/probe.py`: **19,008
  combinations** — kind (absent/system/video/other) × type
  (absent/review/ops/build/[review,build]/[ops,review]) × request
  (absent/`request`/`requests` list) × id (REV-/SYS-/plain/REV-DASH-) ×
  unit (absent/U1) × reviews target (none/empty/system/video/mixed/
  review-of-system/review-of-video/cycle/missing/system+missing/string
  spelling) × proof (absent/complete/partial). With register:
  `gated_ready` inclusion == validate predicate, **0 mismatches**. Without
  register: **0** cases launch-ordered that validate would refuse
  (fail-closed direction holds over the whole class).
- Nested review-of-review-of-system without proof: filtered with and
  without register, validate refuses; with complete proof: launches.
  `launch_plan` same, both ways.
- Known-bad measured on the actual pre-fix code (`52cb99a:focus.py`):
  claim-less review-of-system included in `gated_ready`; post-fix excluded
  with and without register.
- `jobsdb.validate` itself: live register with SYS-REWORK-GATE-2's
  claim_proof stripped refused (code-done system job without complete
  claim_proof); running with complete proof accepted; scheduled without
  proof accepted (registration open, per boundary).
- Live shape: register validates (483 jobs); 0 gated-vs-validate
  mismatches over scheduled/running/code-done jobs.
- Builder suite re-run: `test_rework_gate.py` ALL PASS (incl. its
  3,780-combination enumeration); neighbours `test_focus.py` ALL PASS,
  `test_drift.py` ALL PASS (16 rules).

## Why right way

One predicate, one context at every enforcement point — the exact defect
REV-SYS-REWORK-GATE measured (42/4,320 mismatches, all review-of-system)
is closed over a wider enumeration than the builder's, including the
fail-closed no-register direction, nested review-of-review, mixed/missing/
string-spelling reviews targets and the `requests`-list spelling. The
stated boundary matches the enforced scope: video jobs, plan blocks with
no request/kind, scheduled registration and truth of the named proof are
out of scope, and each was probed in that state.

## Flags (no verdict change)

- Degenerate reviews graphs (self-review, mutual cycle) classify by unit
  (video with U1) at both enforcement points — consistent, no live
  instance; the claim is predicate agreement, and it holds.
- Generic "launch reviews for the code-done jobs" orders
  (constraint_panel/drift_check/method_panel) do not pass `gated_ready`,
  by the documented design; they name no specific review job, and
  `jobsdb.validate` still refuses a claim-less review-of-system job
  reading running, so the gate holds at the running boundary.
- Scheduled → done still bypasses the gate (flagged in
  REV-SYS-REWORK-GATE); outside the stated enforcement points.
