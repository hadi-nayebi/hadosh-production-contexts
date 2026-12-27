# REV-OPS-DASH-ADMIT-ORDER-REPEAT — verdict: right way

No must-fix. Critical list covered:

- Real product judged live: `focus.blender_admit_state` on the live
  register returns waiting_hadi / LOCK-U3 / since
  2026-12-26T07:33:00-05:00 / proven_ids [] — the next dashboard
  shows the no-action note instead of re-issuing the declined order.
- Diff vs `.before` copies is exactly the claimed change:
  `focus.blender_admit_state` added; `constraint_panel` diag branches
  sev-1 note vs unchanged sev-3 DO NOW wording; `_admit` failure
  returns None, which keeps the order. No dashboard structure, cron
  or hook body touched.
- Builder probe re-run under cpulock: PROBE PASS (scenarios A–G);
  before.log shows A and E ordering DO NOW on old code.
  `test_constraint.py` 27/27 ALL PASS re-run.
- Census re-derived: builder census.py source 7 judged 7
  named_unjudged 12 difference 0; my narrower pattern
  (census.py/census.log beside this file) source 6 judged 6
  named_unjudged 11 difference 0 count_outside 0 — same live
  emitters, pattern width only.
- Unseen plants (plant.py, in census.log): who="Hadi" case variant
  and status="Held" keep state open (order fires); proven session
  beside the wait flips open with proven_ids named; hostile proven
  fields (depends_on str, final_queue str) still open; since with Z
  suffix accepted as waiting_hadi; delivered with a ghost beside the
  real id keeps open. Fail direction is always toward the order,
  never toward silence.
- Named limits accepted on builder evidence: note covers dashboard
  constraint diagnosis only; wrangler and render-policy gates keep
  their own proven/released conditions (census above).

Archive: 2 rows appended, `archive_report.py --check` rc 0 —
proposed worker_ops skill wording not landed (Ravi owns landing with
judgment); except-Exception proven_ids=[] theoretical silence
(hostile plant did not raise, no live input produces it). Pre-existing
SKILL GAP lines still print (printed-dimension x25 etc.), owned
elsewhere.
