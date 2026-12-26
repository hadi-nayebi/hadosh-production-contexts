# REV-DASH-PROBLEM-STALE — review of DASH-PROBLEM-STALE (commit 1631e91)

Reviewer, Dec 25, 2026 ~03:49–03:55 EST. No Blender, ffmpeg, full CI or
dashboard image render; every test alone under
`flock render-slot/cpu.lock nice -n 15`.

## Verdict

| Job | Verdict | Status |
|---|---|---|
| DASH-PROBLEM-STALE | **shortcut** | stays code-done; redo DASH-PROBLEM-STALE-2 + re-review REV-DASH-PROBLEM-STALE-2 registered |

The core design is the right way. Two holes sit inside the job's own
claimed scope, so the claim as written is not yet true — the same test
that made CI-CHECKS-COMPLETE a shortcut.

## What is right (measured)

- **One snapshot per picture.** `load_drift()` loads once in `render()`;
  the same object feeds `drift_diag()` (Problem panel) and
  `drift_check.strip_lines()` (Drift strip), passed through all three
  `_render` call sites including the measure-only ladder. This is the
  repeatable-read pattern: all reads that must agree share one snapshot,
  later writes stay outside it (MySQL InnoDB consistent reads,
  https://dev.mysql.com/doc/refman/9.7/en/innodb-consistent-read.html).
- **Single writer.** `dashboard.py` no longer writes `drift.json`; the
  write-back that refreshed mtime and could clobber the auditor is gone.
  One owning writer per file, everyone else read-only
  (https://engineers-musings.dev/blog/duckdb/16-concurrency-and-single-writer/).
  `drift_check.py` main still writes the file when run by hand — that is
  the auditor's own tool, not a second role; noted, not a defect.
- **Bounded staleness, half the producer interval** (10 min on a 20 min
  auditor), recompute read-only beyond it (`drift_check.run` annotates
  repeats from state, never advances it; only `commit_state` writes
  state, auditor-only). Missing/corrupt/future-mtime all recompute.
- Evidence re-run: `test_dash_problem_stale.py` **14/14** (03:09 case,
  boundary, mid-draw write cannot split panels, file untouched both
  paths, source guards); `test_strip_counter.py` **19/19**; test
  registered in `kit/ci.py` CHECKS. Role file updated to match.

## The two holes (reviewer probe: scratch/rev-dash-problem-stale/probe.py)

1. **Freshness is measured on the file's mtime, not the result's own
   timestamp.** The comment claims "no panel is more than 10 min behind
   the live constraint strip". Probe: content `t` one hour old, mtime
   30 s old → returned as `"auditor"`, shown as fresh. Content `t` an
   hour in the future also passes. This is not exotic here: `drift.json`
   is **tracked in the ops git repo**, so a checkout, stash pop or copy
   refreshes mtime on old content. The result already carries `t`
   (generated-at); professional freshness contracts age from the origin
   timestamp, not from when a copy landed
   (https://design.babushkai.com/04-caching/02-cache-invalidation —
   "Maximum age: never serve a value generated more than Δ ago; origin
   timestamp plus hard fresh/stale deadlines"; a cache entry exposes
   generated_at, "time enforces age").
2. **Shape-invalid fresh JSON is not treated as unreadable.** The
   docstring promises missing/unreadable auditor output recomputes, but
   only `OSError`/`ValueError` (unparseable) recompute. Probe: fresh
   `{}`, `[]`, `{"findings": "nope"}`, `{"findings": [{"rule": "WIP"}]}`
   all return as `"auditor"`, then `drift_diag` raises
   KeyError/TypeError. In `render()` that is caught, so both panels show
   "Drift check failed" instead of the recompute that would have worked —
   a needless faulty dashboard from a file the loader could have
   rejected. Same class as corrupt; the test pinned corrupt syntax, not
   corrupt shape.

## Redo (DASH-PROBLEM-STALE-2, est 6 min)

In `load_drift`: accept the auditor result only when it is a dict with a
`findings` list (each finding carrying rule/severity/evidence/order) and
numeric `rules`/`rules_clean`, **and** its content age `now - res["t"]`
is in `[0, DRIFT_FRESH_S)` (keep the mtime check too, or replace it —
content age is the bound that matters; both is safest). Anything else
recomputes. Add probe cases 1–3 above to `test_dash_problem_stale.py`
as known-bad checks. Nothing else changes: single load, single writer,
half-interval bound all stand.

## Flags (no verdict change)

- Live coordinator cron body still says "25 min" (builder flagged;
  role file already updated). Ravi: cron_update to match
  `roles/production-coordinator.md`. Not the builder's to change.
- Auditor writes `drift.json` non-atomically (truncate + dump). A
  dashboard read mid-write gets partial JSON → recompute. Safe outcome,
  one wasted recompute; atomic tmp+replace (as `commit_state` already
  does for drift-state.json) would remove it. Fold into the redo only
  if free; otherwise its own small job.
- Half-interval freshness means roughly half of dashboards recompute
  drift themselves (auditor and coordinator both 20 min, unsynced).
  Measured cost is seconds and the bound is the point; noted so the
  recompute rate is not later read as a fault.
