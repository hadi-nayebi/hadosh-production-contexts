# SYS-DAILY-FEEDS-CONSTRAINT — evidence

Cause: `focus.feeds_constraint` seeded only open `RENDER*` jobs, and drift
MIX/MIN3 named ready jobs in register order beside words saying
"constraint-feeding first". A ready chunk input feeding an open daily
(U3-CHUNKS-JSON, dep of DAILY-U3-C1, ready 4h20m at Dec 25 23:39) ranked
behind non-chain ready video (AUDIT-U3-METHOD-2 named first in drift MIX
23:28) while dailies aged.

Fix (report/order logic only; never blocks Blender, a draft, or a film
check — pipeline freeze):

- `ops/focus.py`: constraint chain = every open render/draft/daily
  delivery job plus its unfinished scheduled/waiting inputs,
  transitively. Seed identity is structural: `preview_delivery: true`,
  `render_kind: "draft"`, the existing `RENDER*` id convention, or the
  `DAILY-`/`DRAFT-` id convention with no contradicting `render_kind`
  (explicit `final`/`final_queue` wins over the id and never seeds as a
  daily). Held/done/superseded/unknown-status seeds rank nothing;
  traversal stops at running/code-done/held/done/superseded/unknown
  dependencies, so a done chain dep is never a member and never ordered.
  Malformed `depends_on` reads as no deps (fail closed, no crash).
  New `focus.constraint_first(ready, jobs)` is the one ordering;
  `ready_first` (with register) and `launch_plan` (deriving feeding
  from the register when no set is passed) apply the same set.
- `ops/drift_check.py`: MIX (video and system lanes) and MIN3 ready
  lists pass through `constraint_first` after `gated_ready`. Order
  template wording unchanged.
- `ops/dashboard.py`: diagnose ready list passes through
  `constraint_first`, so launch orders, the "also ready" remainder and
  the idle-CPU start order name chain inputs first. jobs_diag already
  ordered via `ready_first` + `launch_plan`, now chain-aware.
- `ops/test_daily_feeds_constraint.py` (new): mechanical enumeration
  identity (15) x seed status (9) x dep status (9) asserting seed/input/
  transitive membership for every cell, depends_on shapes, cycle,
  hostile containers, the Dec 25 reference case on constraint_first /
  ready_first / launch_plan / drift MIX / drift MIN3 / dashboard
  jobs_diag, and the live register shape.
- `ops/test_rules_0155.py`: feeds_constraint expectation updated to the
  new semantics (done deps not members; open daily chain members).
- `worker_ops` skill: one lesson line.

Boundary: focus.py constraint-chain identity + ready ordering in
launch-order emitters only. Out of scope: Blender admission, draft/film
checks, review gate, WIP caps, renaming jobs, critpath plan-block start
orders (plan blocks, not register jobs), order-template wording.

Proof (re-run right before code-done):

- Known-bad first: `before.log` — the new enumeration test against the
  pre-edit code fails (daily/draft chains unranked, done deps members,
  no constraint_first).
- From OPS `python3 test_daily_feeds_constraint.py` — 3682 checks,
  ALL PASS; live feeding members printed in the log (open DAILY-U3-C4/
  C5/C6 plus scheduled inputs U3-GEN-C6, U3-COMPARE-EPISODE-AXIS at
  proof time; live membership moves with the register).
- Consumer tests under cpulock: test_focus, test_rules_0155,
  test_dailies_trigger (350/350), test_drift (21 rules ALL PASS),
  test_constraint (22/22), test_ready_count (32/32),
  test_auditor_dailies_rule (58/58) — all rc0.
- `roles/test_roles_fix.py` 110/111: LIVE-5 fails on 3 unclassified
  DO NOW templates that exist verbatim in the pre-edit copies
  (pre/focus.py, pre/drift_check.py), not introduced here; owner
  SYS-ROLES-FIX-LIVE5-TEMPLATES is scheduled in the register.
- From OPS `python3 jobsdb.py check`.

Named limits: a held daily (even with a met trigger) does not seed the
chain — feeds_constraint takes no render evidence to judge a trigger,
matching the old held-RENDER exclusion; preview_state orders that daily
itself. Duplicate job ids: last entry wins in the chain map (register
validation owns uniqueness). known_bad_shapes assert_all_fail not
applied: this is an ordering predicate with no PASS/FAIL check surface;
the claim's named enumeration test is the proof.
