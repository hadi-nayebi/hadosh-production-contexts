# REV-SYS-DASH-DIAGNOSIS-CODEDONE-COUNT — verdict: right way

No must-fix. Critical list covered:

- Builder probe re-run diff-empty (`probe-rerun.log`): 6 passed 0 failed —
  code-done-only silent, finished-worker shape silent with 4 dead-worker
  lines naming them, truly running with no live worker flags "3 jobs
  running", reference clean, hostile entries silent. Probe-before log
  shows the 10:27 false line and the AttributeError crash.
- Diff vs `pre/dashboard.py` confined to `jobs_diag` count + malformed-entry
  filtering in `request_rows`/`jobs_diag`; order text byte-identical,
  picture structure untouched. Count excludes code-done (never counted)
  and finished-worker status-running jobs via the one
  `focus.dead_worker_jobs` predicate, computed once, reused for the
  named lines. Nothing new in front of Blender/delivery.
- Tests re-run: `test_dead_worker_held_state.py` 89 checks ALL PASS
  (only the live-count line moved, running 4→5, sibling launches);
  `test_dash_panels_agree.py` ALL PASS. Live census: count_lines 0,
  dead_lines 0, dead_worker_jobs 0.
- Unseen-spelling census (`census_plants.py`, `census-plants.log`):
  live job statuses exactly the 7 register spellings, worker statuses
  exactly done/running — count_outside 0 both. Plants the builder did
  not contain: worker status finished/completed/failed excluded+named
  (dead 4, no count line); duplicate worker entries running+done →
  running wins, no dead line; boundary nrun=nw+1 silent, nw+2 flags;
  jobs/workers as dicts and unhashable/int worker fields no crash,
  truly-running shapes still flag; ravi-slot with slot not live counts.

Archive (2 rows, archive check rc 0):
1. Worker status "Running" (capital) reads as finished in
   dead_worker_jobs (any non-"running" string), so 5 such workers
   exclude their jobs and raise dead lines. Dropped: live census
   count_outside 0, workers.json vocabulary is dashboard-written
   done/running only; no real input holds the spelling.
2. `jobs_diag` crashes TypeError when reg["jobs"] is None — in
   `focus.ready_jobs`, pre-existing, outside this job's count boundary.
   Dropped: jobs.json is written only through jobsdb, jobs is always
   a list; builder's hostile claim covered entries, and entry shapes
   pass.

Named limits accepted on builder evidence (absent worker still counts;
+1 coordinator slack unchanged). Lesson already folded into worker_ops
same hour by the builder.
