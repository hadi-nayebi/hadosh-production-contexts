# REV-CRON-BODY-SYNC — review of CRON-BODY-SYNC

Dec 25, 2026, 04:07 EST. Reviewer: review worker 09c8aece.
Skills read first: worker_review, worker_ops.

## Verdict

| Job | Verdict | Status after review |
|---|---|---|
| CRON-BODY-SYNC | **right way** | done |

## What was checked (independently, not from the builder's proof)

1. **Live body read back myself** with `cron_view` on
   `section-zero-ops-dashboard`: enabled, interval every 20m,
   timezone America/New_York, timeout 1200 s, owner
   `goal:section-zero-blender-film`, delivery to the main chat,
   title unchanged. Schedule/settings preserved; the update was
   body-only.
2. **Byte-exact comparison** (one python run under
   `render-slot/cpu.lock`, nice 15): rebuilt the expected text
   from the current `roles/production-coordinator.md`
   (30,864 chars, mtime 04:04:10 EST) plus the CPU-lock line
   inserted after the missing-output paragraph (line 8), and
   compared with the projected cron file body
   (`crons/minutely/section-zero-ops-dashboard__interval@20m.md`,
   mtime 04:06:16 EST, the read-only copy of the saved body).
   Result: **exact match, 31,077 chars**, sha256 prefix
   `8aee3d7d1c4a6a6f` for both.
3. **Stale wording gone, new wording present** (counts in the
   live body): "25 min" 0, "25 minutes" 0,
   "under 10 min old" ×2,
   "at 3 awaiting review, reviews launch before any new build" ×2,
   per-stage line "In progress <a>/6 · Review <b>/3 ·
   Blender-waiting <c> · Ready <M>" ×1,
   "auditor is drift.json's only writer" ×1,
   CPU-lock line ×1 (present in body, absent from role file,
   as designed).

## Why right way

- Single source of truth with read-back verification: the role
  file is the coordinator prompt; the live body was synced
  verbatim from it (plus the one line that lives only in the
  cron body), through `cron_update` on the same job id with
  schedule/settings preserved, then read back with `cron_view`
  and byte-compared. That is exactly the documented cron-edit
  procedure (view → update same id with complete revised body,
  preserving what did not change → read back before confirming),
  and the worker_ops lesson (DASH-CONSTRAINT, Dec 25): "Cron
  bodies change only through cron_update; the crons/*.md file
  is a read-only copy."
- The builder caught that the prepared merge in
  `/tmp/coord-body.md` no longer matched the role file (role
  file updated 04:04 EST with the WIP boundary fix) and
  rebuilt from the current file instead of syncing stale text.
  Syncing the prepared file unchecked would have re-introduced
  the old "over 3" wording; measuring the source at sync time
  is the professional move.

## Flags (no verdict change)

- Nothing detects future drift: any later edit to
  `roles/production-coordinator.md` silently desyncs the live
  body again until someone re-runs this sync (the builder's
  note says the same). A drift rule comparing role file + CPU
  line against the projected cron body would close it; that is
  a new job if Ravi wants it, outside this job's scope.
- The role file itself still carries older single-cap phrasing
  in two places (ATOMIC JOBS (d) "never more than WIP cap 6
  open focus jobs"; the wake-up line "cap 6 open focus jobs")
  alongside the per-stage caps. The sync is faithful to the
  source; reconciling that wording is a role-file edit (then
  re-sync), not a defect of this job.
