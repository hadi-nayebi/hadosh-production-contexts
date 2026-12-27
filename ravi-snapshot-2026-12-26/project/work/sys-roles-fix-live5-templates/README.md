# SYS-ROLES-FIX-LIVE5-TEMPLATES — evidence

Job: `roles/test_roles_fix.py` LIVE-5 failing — DO NOW templates in live
ops modules unclassified (daily chain fix, launch+daily, release through
jobsdb), stale held_reason entry. Classify at source, test green,
report-tier only. Boundary held: no chunk pins, manifests, draft frames
or delivery touched; no Blender; heavy steps under cpulock.

## Known-bad first

From OPS `python3 roles/test_roles_fix.py` (before.log): rc 1, 109/111.
LIVE-5: 3 unclassified + 1 stale (`write {}'s held_reason`), n=123.
Second failure, landed after registration: LIVE strip expectation stale
since SYS-UNDER-REVIEW-CAP added "Under review 0 (no cap set)" to the
strip (reviewed right way 06:34 EST Dec 26); expectation updated to the
live strip, production strip code untouched.

Probe (probe.py, probe-before.log): a ready daily beside 3 and 4
code-done builds awaiting review still earned "launch ... and send the
daily" — the launch order's emission did not pass the review gate, so
classing it 'gated' in the table alone would have been false. A
claim-blocked daily (video build + request, no claim_proof) was also
launch-ordered. Both are the same defect class LIVE-5 exists to catch.

## Change

`focus.py` `preview_state` ready branch: the launch order now passes
`gated_ready([job], awaiting_review_count(reg), reg)` — the one launch
permission (review column + claim-proof + type vocabulary). Full review
column -> reviews-first order (new template, classed review-launch);
claim-blocked -> the existing claim_proof order template (register-only,
already classified, reused verbatim). `gated_ready` docstring path list
updated. Diff vs pre/focus.py confined to those two hunks.

`roles/test_roles_fix.py` ORDER_GATE_TABLE:
- 'launch {} and send the daily' -> gated (now true at emission)
- 'fix the {} chain behind {}' -> no-launch (repair/send; any worker
  it needs launches gated)
- 'release {} through jobsdb, or re-hold it ...' -> register-only
- new reviews-before-daily template -> review-launch
- stale 'write {}'s held_reason' entry removed (template gone from
  live code)
- Templates that landed live from sibling jobs while this ran, also
  classified from their emission sites: SYS-DEAD-WORKER-HELD-STATE x3
  (rewrite workers.json / set status from worker's real state / write
  hold reason) -> no-launch, with the status template probed-listed in
  LIVE-6 _EXACT_STATE as zero-ok ("no running job names a finished
  worker"); wrangler draft conditions x5 -> slot-admission x3
  (assemble/send+admit, fix+redraw, resume/admit: already-pulled slot
  work) and no-launch x2 (manifest repair, hook rerun).
- LIVE-6 launch-nothing+no-launch count 61 -> 66 with accounting in
  the comment (+1 chain fix, +3 dead-worker, -1 stale held_reason,
  +2 wrangler repairs).
- LIVE strip expectation gains the under-review segment (above).

## Proof (heavy steps under cpulock)

- probe.py ALL PASS (probe-test.log, re-run final.log): awaiting
  0/2 -> launch order stands; 3/4 -> reviews-first order, no build
  launch; claim-blocked -> claim_proof order; hostile shapes (jobs not
  a list, depends_on not a list, awaiting unmeasurable) do not crash —
  broken chain named, unmeasurable awaiting reads as no gate, matching
  gated_ready's None contract.
- From OPS `python3 roles/test_roles_fix.py` (test.log, re-run
  final.log): 111/111 PASS; LIVE-5 unclassified=[] stale=[] n=124;
  LIVE-6 unlisted=[] stale=[].
- Consumers (consumers.log): test_dailies_trigger 350/350,
  test_auditor_dailies_rule 58/58, test_daily_feeds_constraint ALL
  PASS, test_focus ALL PASS; test_drift 22 rules/44 cases ALL PASS
  (test-drift.log).
- Live register (final.log): preview job DAILY-U3-C6 ready, awaiting 0,
  launch order stands — correct, its deps are done. From OPS
  `python3 jobsdb.py check`: OK 1295 jobs, only pre-existing residue.

## Named limits

- 'fix the chain' and wrangler assemble/send are classed by what the
  order itself starts (no named worker / already-pulled slot work);
  work Ravi registers from them still launches through gated paths.
  No live input in the register orders a build launch around the gate
  through these templates: the only launch verb among them is the
  daily launch, now gated at emission and probed at 0/2/3/4 awaiting.
  Disposition: dropped with reason — a new class would need Hadi's
  WIP rule changed, not this job.
- preview_state computes awaiting_review_count(reg) only in the ready
  branch; malformed register shapes keep their existing named states
  (probe hostile rows). Must-fix a/b/c absent: nothing Hadi sees in
  the film changes, no rule broken, no wrong data downstream — orders
  only get more honest at a full review column.
