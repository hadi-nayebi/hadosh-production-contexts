# REV-DASH-PROBLEM-STALE-2 — re-review of DASH-PROBLEM-STALE-2 (commit ece5e82)

Reviewer, Dec 25, 2026 ~03:57–04:05 EST. No Blender, ffmpeg, full CI or
dashboard image render; every test alone under
`flock render-slot/cpu.lock nice -n 15`.

## Verdict

| Job | Verdict | Status |
|---|---|---|
| DASH-PROBLEM-STALE-2 | **right way** | done |
| DASH-PROBLEM-STALE | shortcut (superseded) | superseded by DASH-PROBLEM-STALE-2 |

## Both holes from REV-DASH-PROBLEM-STALE closed

1. **Content age, not mtime.** `load_drift` now accepts the auditor result
   only when `0 <= now - res["t"] < DRIFT_FRESH_S` (600 s, half the 20-min
   auditor interval); mtime is never read. This is the origin-timestamp
   freshness contract (max age measured from when the value was generated,
   not when a copy landed — same source as the first review,
   https://design.babushkai.com/04-caching/02-cache-invalidation; HTTP's
   `Age`/`Date` model works the same way, RFC 9111 §4.2.3).
2. **Shape validated.** `drift_shape_ok` requires dict, numeric non-bool
   `t`/`rules`/`rules_clean`, `findings` a list of dicts with string
   `rule`/`severity`/`evidence`/`order` and numeric `repeat` when present —
   exactly the keys `drift_diag` and `drift_check.strip_lines` read
   (checked against the code). Wrong shape recomputes like corrupt syntax.
3. **Atomic producer write (my earlier flag).** `drift_check.write_result`:
   unique temp in the same directory, fsync, `os.replace`; used by the
   auditor and the CLI. Standard POSIX pattern (Python docs `os.replace`).
   No other writer of drift.json exists (grep, excluding old scratch copies).

## Evidence (re-run, each alone under cpu.lock)

- `test_dash_problem_stale.py` **30/30**.
- Previous reviewer probe `scratch/rev-dash-problem-stale/probe.py`: all
  six cases now recompute (hour-old content with fresh mtime, `{}`, `[]`,
  wrong findings types, future t).
- My own probe `scratch/rev-dash-problem-stale-2/probe2.py` **18/18**:
  good fresh → auditor; good content with hour-old mtime → auditor (content
  decides); t exactly 600 s → recompute, 599.9 s → auditor; NaN, ±Infinity,
  string epoch, ISO string, bool t → recompute; missing rules_clean,
  string repeat, None severity → recompute; empty file, truncated half
  write → recompute; 5 s future → recompute; empty findings list → auditor.
  Every auditor case also drew through `drift_diag` + `strip_lines` without
  raising; file mtime untouched in every case.
- Live drift.json `t` is a float epoch, keys match the shape check.
- `test_drift.py` all pass; `test_constraint.py` 22/22; `test_roles_fix.py`
  59/59 (no regression).

## Flags (no verdict change)

- `mkstemp` creates the temp 0600, so after `os.replace` drift.json is
  owner-only (live: `-rw-rw----` from the umask of the auditor run). Same
  user reads it; harmless here.
- Directory is not fsynced after replace: durability across a crash, not
  reader atomicity, which is what the job claimed. Not needed.
- Live coordinator cron body still says "25 min" — CRON-BODY-SYNC (Ravi,
  cron_update) still open.
