# REV-ROLE-WIP-WORDING — review of ROLE-WIP-WORDING

Reviewer run 2026-12-25 ~04:21–04:22 EST. Commit reviewed: `a634c14`
(role file + jobs.json only, 2 files).

## Verdict

**ROLE-WIP-WORDING = right way**, now done. Per-job `review_verdicts`
recorded on REV-ROLE-WIP-WORDING.

## Evidence (independent, each test alone under cpu.lock, nice 15)

- **Live cron read myself** (`cron_view section-zero-ops-dashboard`):
  enabled, interval 20m, America/New_York, timeout 1200, owner
  `goal:section-zero-blender-film`, delivery/title preserved — body-only
  update. Live body carries per-stage caps at every WIP site and the
  CPU-lock line after the missing-output paragraph.
- **Byte compare:** role file verbatim + CPU-lock line inserted after the
  missing-output anchor = 31,590 chars, sha256 prefix `055becefd8eeca14`;
  projected cron body byte-equal modulo the trailing newline. Matches the
  builder's claimed hash.
- **Whole-class grep enumeration** (every WIP/cap mention in the role file
  listed and read, lines 15/30/31/32/36/59): single-cap patterns
  (`WIP cap 6`, `cap 6 open`, `≤ cap 6`, `never more than WIP cap`,
  `capped at the WIP cap`, `open focus-unit jobs ≤ cap`, bare `WIP cap`)
  = **0** in both role file and live body. Per-stage wording present:
  "at 3 awaiting review, reviews launch before any new build" ×4,
  in-progress-6 forms ×7, review-3 forms ×7, Blender-waiting-separate ×5.
- **Known-bad control:** the pre-fix role file (`a634c14^`) fails the same
  grep — `WIP cap 6` ×3, `cap 6 open` ×4, `≤ cap 6` ×1 — so the check
  bites on the old wording and passes on the new.
- **Matches enforcement:** `focus.py` `STAGE_LIMITS_APPROVED = True`
  (Hadi's yes Dec 25 03:51), `IN_PROGRESS_CAP = 6`, `REVIEW_CAP = 3`,
  review gate binds at ≥3; `drift_check.r_wip` warns/orders only over
  either cap (>6 in progress, >3 awaiting review) and its MIN3 order
  names reviews only at a full review column. The role wording ("at most
  6 in progress, at most 3 awaiting review, at 3 reviews before any new
  build, over 3 is the over-cap warning, Blender-waiting shown
  separately") says exactly that, and matches what Hadi approved.

## Why right way

Single source of truth: the role file is the source, the live cron body is
synced verbatim via `cron_update` on the same id with schedule/settings
preserved, then read back and byte-compared — the documented cron-edit
procedure and the worker_ops lesson that cron bodies change only through
cron_update (crons/*.md is a read-only copy). The builder reconciled all
five single-cap sites, not only the two flagged, and its byte compare
caught and fixed a one-word transcription error before finishing.
Independent Kanban sources confirm per-column limits with stop-starting at
a full column (resources.rework.com WIP limits; notarus.ai glossary;
qodflow.com) — the wording states that policy faithfully.

## Flags (no verdict change)

- Three sites repeat "per-stage WIP caps (Hadi's yes, Dec 25, 2026 03:51)"
  twice in one sentence (once from the old text, once inserted).
  Redundant, unambiguous; tidy on a future source edit + re-sync.
- `drift_check.r_wip`'s docstring still says "never above WIP cap"
  (single-cap phrasing in code, out of this job's stated boundary; the
  code enforces per-stage). Worth a one-line docstring fix with the next
  drift_check edit.
- Still nothing detects future role-file/cron-body drift (flagged in
  REV-CRON-BODY-SYNC); unchanged by this job.
