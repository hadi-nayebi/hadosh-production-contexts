# REV-SYS-ROLES-FIX-LIVE5-TEMPLATES — verdict: right way

No must-fix. Critical list covered:
- Derived re-runs under cpulock identical: roles/test_roles_fix.py
  111/111 PASS, LIVE-5 unclassified=[] stale=[] n=124, LIVE-6
  unlisted=[] stale=[] (test-rerun.log). Builder probe ALL PASS
  (awaiting 0/2 launch stands, 3/4 reviews-first, claim-blocked
  claim_proof order, hostile shapes no crash). Consumers identical:
  dailies_trigger 350/350, auditor_dailies 58/58,
  daily_feeds_constraint ALL PASS, focus ALL PASS, drift 22 rules/44
  cases ALL PASS; jobsdb check rc 0, only pre-existing residue
  (consumers-rerun.log).
- Diff vs builder pre/ confined to focus.py preview_state ready branch
  + gated_ready docstring, and roles/test_roles_fix.py table/strip
  expectation. 'launch {} and send the daily' classed gated is true at
  emission: preview_state passes gated_ready([job], awaiting, reg);
  full column -> reviews-first (review-launch), claim-blocked ->
  existing claim_proof template verbatim (register-only, already
  classified). Stale held_reason entry removed; sibling templates
  (dead-worker x3, wrangler x5, chain-fix, release) classified from
  emission sites; LIVE-6 count 61->66 accounting in comment, test
  green. Known-bad first stands (before.log 109/111, probe-before.log
  launch ordered at awaiting 3/4 and claim-blocked).
- Own plants ALL PASS (plants.py/plants.log): review-type daily at
  awaiting=3 still launch-ordered (reviews always allowed);
  claim-blocked+full column no build launch; malformed claim_proof
  (str/list/scope-dict/boundary-int) refused by name in evidence, no
  launch; type list/dict/None no launch, type absent launches
  (validate-consistent); live register preview_state names
  DAILY-U3-C6, awaiting 1.
- Boundary held: report-tier ops only, no pins/manifests/draft/
  delivery, no Blender, heavy steps under cpulock.

Archive (2 dropped, in review-archive.jsonl):
- Vocab-outside daily type (build+review/list/None, claim complete):
  gated_ready excludes it but preview_state falls to the claim_proof
  order with empty evidence reasons. No live input reaches it:
  jobsdb.validate refuses types outside TYPES at every status, live
  census open types are build/review/research/ops only, all 9
  preview-marked jobs type build/ops. Dropped.
- Code-done daily still earns "launch ... and send the daily"
  (pre-existing ready branch included code-done before this job;
  live DAILY-U3-C6 code-done under review). Outside this job's
  boundary (template classification + launch gating); sending remains
  Ravi's act after the delivery review, order done-when is dailies
  age. Dropped.
Builder named limits accepted on rule-12 evidence, not re-archived.
