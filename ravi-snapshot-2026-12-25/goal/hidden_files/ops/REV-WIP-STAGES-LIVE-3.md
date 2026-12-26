# REV-WIP-STAGES-LIVE-3 — review of WIP-STAGES-LIVE-3 (commit 6b2d94f)

Reviewer, Dec 25, 2026 ~04:09 EST. Skills: worker_review, worker_ops.
CPU rule kept: no Blender/ffmpeg/full CI; each test alone under
`flock render-slot/cpu.lock nice -n 15`.

## Verdicts (per job)

- WIP-STAGES-LIVE-3: **shortcut** (narrow; stays code-done)
- WIP-STAGES-LIVE-2: shortcut (unchanged)
- WIP-STAGES-LIVE: shortcut (unchanged)

## What is right, measured

The two defect classes from REV-WIP-STAGES-LIVE-2 are closed. My own probe
(`scratch/rev-wip-stages-live-3/probe.py`, synthetic registers at the exact
boundary) passed 6/7:

- drift_check MIN3/MIX at 3 and at 4 awaiting review: no build launch order
  (note "review column full" instead; at 4 the reviews-first order fires);
  at 2 the build launch order stands.
- dashboard jobs_diag request-debt order at 3: define-and-schedule wording,
  no launch-or-schedule, no build-worker launch order.
- dashboard diagnose ledger-DEBT order at 3: register-and-schedule, no
  "launch a worker for …".
- Builder suite re-run serially: roles/test_roles_fix.py 72/72, including
  known-bad 299c9d1 ordering builds at exactly 3 and critpath gate checks.
- gated_ready's docstring now makes a finite claim: gated paths enumerated,
  exclusions named (review launches, launch-nothing, Blender-slot admission
  of already-queued work). That matches what Hadi was told ("when 3 are
  waiting, I review before starting any new build") for every listed path.

Independent research agrees with the gate semantics: a Kanban column at its
WIP limit is full, upstream stops pulling new work and helps clear the
downstream review queue instead (ask-codey.com/lessons/kanban-wip-limits:
"Ready for Review has 2 of 2 cards … Developers do not start new Build
tickets; they step in to review waiting PRs";
learnmasterypath.com/agile-mastery-path/level-1/05-kanban-basics/: a full
column means nobody pulls a new item in, they help unblock Review).

## Why shortcut: one launch-order path still ungated

I enumerated launch-order paths myself by order text across the live ops
code (dashboard.py, drift_check.py, critpath.py, constraint_panel.py,
method_panel.py, skills_panel.py, roles/render_wrangler.py,
roles/standards_auditor.py, throughput.py), including done-when phrasings
("worker is running", "workers run"), not only launch/start verbs.

One path orders new non-review work at a full review column and is neither
in gated_ready's gated list nor in its by-design exclusions:

- dashboard.py diagnose, question-block rule (~line 602):
  "DO NOW: Ravi give it a research worker. Done when that worker is running."
  Measured in my probe at exactly 3 awaiting review: the order fires
  unchanged (probe FAIL line). A research job finishes into the same review
  column as a build, so launching it at 3/3 breaches the limit by design —
  the same defect class as REV-WIP-STAGES-LIVE-2, missed because the order
  carries no launch/start verb.

Everything else enumerated is gated, a review launch, launch-nothing, slot
admission of queued work, or register-only (method_panel redo registration,
skills_panel job/skills orders, critpath split/stop/send orders).

## Right way (written into worker_ops skill)

Enumerate launch-order paths by done-when as well as verbs; gate the
research-worker order through review_gate_binds (at >=3 awaiting review it
orders register-and-schedule / reviews first, like the debt orders); name
the path in gated_ready's finite list. Known-good/known-bad at exactly 3.

Redo registered: WIP-STAGES-LIVE-4 (est 6, scheduled behind this review) +
REV-WIP-STAGES-LIVE-4.

## Flags (no verdict change)

- Live awaiting-review count and cron-body wording remain other jobs' scope
  (ROLE-WIP-WORDING depends on this review).
