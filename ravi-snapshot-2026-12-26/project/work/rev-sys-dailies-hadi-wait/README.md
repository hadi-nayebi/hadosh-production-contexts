# REV-SYS-DAILIES-HADI-WAIT — verdict: right way

No must-fix. Evidence beside this file: probe-rerun.log,
test-rerun.log, test-drift-rerun.log, census-rerun.log,
census_plants.py + census-plants.log.

## Critical list covered

- Known-bad first, re-run: builder probe diff-empty (12 passed,
  0 failed; probe-before 10/2 — the delivered-and-waiting shape
  earned the resend order before the fix, every undelivered/
  malformed shape already fired and still fires).
- Tests re-run under cpulock: test_auditor_dailies_rule.py 73/73
  PASS diff-empty vs builder log (15 waiting_hadi cells incl.
  constraint-panel sev1 agreement); test_drift.py 22 rules,
  44 cases, ALL PASS.
- Live census re-run: source jobs 1445 (builder 1434; sibling
  registrations only), judged 1, named unjudged 1444; waiting_on
  carriers 1 (LOCK-U3 held, well-formed), live preview jobs 0,
  open constraint seeds 0; preview_state waiting_hadi naming
  LOCK-U3 since 2026-12-26T07:33-05:00 with its 7 delivered
  dailies; live DAILIES severity note, order "No action required".
- Panels agree: one focus.preview_state read by drift_check
  r_dailies and constraint_panel diag (grep: no other live
  consumer; rest scratch/sync copies); waiting_hadi is note/sev1
  in both, proven by the panel test cell.
- Undelivered shapes still order (builder probe + test cells):
  ready daily, open DRAFT/RENDER/DAILY seeds, prose/empty/future
  waiting_on, delivered not a delivery job / missing / superseded,
  unfinished or missing lock dependency, malformed depends_on,
  waiting job not held.
- Diff confined to focus.py (hadi_wait_state + preview_state
  branch), drift_check.py and constraint_panel.py severity lists,
  test cells; lesson in worker_ops. No Blender/film/pins/delivery,
  no film resent, nothing in front of Blender.

## Unseen-spelling census + plants (census_plants.py)

- Live census: open preview/daily/render-named jobs outside the
  seed set count_outside 1 (SYS-DAILY-PICTURES-FROM-REGISTER,
  scheduled system job depending on LOCK-U3, not a delivery);
  preview_delivery values only True x9; render_kind only
  'final'/'draft'; duplicate ids none; waiting_on carriers 1.
- Plants the builder did not contain: delivered
  preview_delivery "true" (string) and superseded lock dependency
  fail closed (absent/drift, order fires); held undelivered DAILY
  with marker fires drift; second good carrier after a malformed
  first still notes. Seed-spelling escapes (open PREVIEW-U4-C1,
  U4-DRAFT-C1, render_kind "Draft", DRAFTU4C1, render_kind final)
  and a scheduled DRAFT seed carrying a hold field read as
  waiting_hadi/note — archive below.

## Archive (2 rows, archive_report.py --check rc 0)

1. Seed-spelling escapes do not block the note. Archive: live
   census count_outside 1 and it is not a delivery; register
   conventions (preview_delivery: true on every delivery,
   render_kind draft|final, misspelled render_kind named by
   drift) are the structural guard; a/b/c absent on live data.
   Disposition lesson, folded into worker_ops SYS-DAILIES-HADI-WAIT
   line same hour.
2. Scheduled DRAFT seed with a hold field reads parked
   (focus.held) and does not block the note. Archive: builder's
   named held-draft limit family; on release it becomes an open
   seed and DAILIES orders again. Disposition dropped.

Named limits accepted on builder evidence: held draft/render does
not block the note; a changed stretch with no job registered is
invisible to register rules; since not bound to delivered finish
times (delivered ids must be done preview_delivery jobs, stronger
than the STALEHOLD predicate); age still shows as a note.
