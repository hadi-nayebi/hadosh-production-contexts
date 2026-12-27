# SYS-CODEDONE-REVIEW-ENTRY — code-done review-coverage gate

Build worker, system lane, report-tier. Pipeline freeze held: register
logic only, nothing in front of Blender, a draft or delivery; chunk
pins/manifests/delivery files untouched; no Blender session. Heavy
steps under `render-slot/cpulock --job SYS-CODEDONE-REVIEW-ENTRY`.

## Known-bad first (`before.py` / `before.log`, pre-fix jobsdb)

Temp registers only. All five bad shapes ACCEPTED pre-fix: build and
research entering code-done with no review at all, review naming a
different job, `reviews` as a string naming it, malformed entry beside
the name. References accepted: same-batch scheduled review listing it,
review job and ops job entering code-done with no own review. No check
naming existed (`code_done_review_issues` absent).

## Change

`hidden_files/ops/jobsdb.py` only (plus new test, consumer fixture
fixes, CI classification, one `worker_ops` lesson):

- `code_done_review_problems(before_jobs, d)`, run first in `update()`
  after `normalize()` (so malformed rows refuse by name before any
  later gate can crash on them; `normalize`/`_review_order`/
  `_copy_review_verdicts` also skip non-object/unusable-id rows
  instead of crashing — they previously raised AttributeError/
  TypeError on such rows).
- A build/research job (`research+build` included; type read from
  before OR after, re-typing cannot evade) ENTERING code-done — new
  id or any status change into it, or becoming build/research while
  code-done — refuses by name unless a scheduled/running review lists
  it in `reviews` or a non-empty string `method_verdict` is recorded.
  Same-batch review registration passes (gate judges the after state;
  proven via both `update` and `add_json`).
- Coverage is the canonical shape only: exact type `review`, status
  scheduled/running, `reviews` a list of exact non-empty strings
  naming the job, not itself. Near misses are named in the refusal:
  string/comma-string `reviews`, malformed/padded entry, `review_of`,
  `REV-<id>` id with no list, done/held/superseded review, non-review
  listing. (Verdict copying still parses legacy string `reviews`, so a
  done review's verdict lands on the target and covers it that way —
  proven: review finishes with verdict passes.)
- History-safe: pre-existing uncovered code-done rows pass unrelated
  edits; `jobsdb check` names them via `code_done_review_issues`
  (report only, rc 0, never rewritten).
- Coverage monotonic while code-done: deleting/finishing (without
  verdict)/superseding/holding the review, dropping the name,
  string-ifying or malforming the list, re-typing + deleting the
  review, or deleting the code-done job itself all refuse by name.
  Replacement review, verdict landing, scheduled->running, and
  closing to done pass.
- Malformed register shapes refuse by name, never crash: jobs not a
  list, non-object entry, missing/non-string/unhashable/duplicate id.
- Review/ops/publish/typeless jobs need no coverage of their own.

Consumer fixtures updated so each suite judges its own gate alone
(scheduled review rides along): `test_code_done_evidence.py`,
`test_started_kind_gate.py`. New test classified same job
(worker_build lesson): `kit/ci.py` CHECKS `code-done-review-entry`
report tier + TIERS + `kit/CI-TIERS.md` row.

## Proof

From OPS `python3 test_code_done_review_entry.py` (`probe.log`,
re-run right before code-done): **330 PASS, ALL PASS**. Enumeration
280 cells = type {build, research, review, ops, research+build} x
coverage {scheduled review, running review, done review, verdict
recorded, none, wrong target, malformed reviews} x transition
{scheduled, running, held, waiting_blender_admission, done,
superseded, new, already code-done}. Plus same-batch (update +
add-json), 13 near-miss shapes, verdict shapes (empty/blank/None/int/
list do not cover; recorded shortcut does), re-type evasion both ways,
8 weakening shapes + replacement/verdict/close passing, deletion and
malformed-register refusals, legacy uncovered passing, check naming
scope exact, live register recount == independent recount
(`live named: []` at run time — no code-done jobs live then; earlier
that hour the three code-done builds each had a scheduled/running
review, one with string `reviews`, which this gate names as a near
miss rather than coverage), live register validates.

Known-bad catalogue over the predicate (`assert_all_fail`, base =
covered entering register): all mutants fail except named equivalents
(covered target's type spelling — subject-ness also read from before
job, type vocabulary is validate()'s; non-code-done status spelling —
status vocabulary is validate()'s; review id renaming — coverage reads
type/status/reviews; extra fields/entries — other gates' reads;
register order swap; review listing an extra job) and one named limit
(deleting a *running* job is outside this gate; deleting a code-done
subject refuses, explicit tests). Not-applicable shapes named in the
test (no evidence/numeric/span/timestamp/matrix/geometry field in the
base; wrong-container = `review_of`, probed explicitly).

Consumers (`consumers.log`, `consumers2.log`), from OPS:
`test_code_done_evidence.py` rc 0, `test_long_job_split.py` ALL PASS,
`test_started_kind_gate.py` ALL PASS (165), `test_rework_gate.py`
ALL PASS, `test_verdict_rereview.py` ALL PASS; from PROJ
`python3 kit/test_ci_tiers.py` ALL PASS. From OPS
`python3 jobsdb.py check` rc 0 (only pre-existing residue named; no
review-coverage naming, none uncovered live).

## Named limits

- `test_verdict_per_job.py` FAILED 2 and `test_redo_chain.py` FAIL are
  pre-existing: identical failures running against the pre-fix
  `jobsdb.py` in a scratch copy (future-timestamp gate vs verdict
  precedence fixture; long-job gate vs redo fixture registering jobs
  with no `est_min`). Owners already scheduled:
  `SYS-VERDICT-PRECEDENCE-FUTURE-GATE`, `SYS-REDO-CHAIN-CLAIM-ENUM`.
  Not this job's diff; not weakened to pass.
- Closing code-done -> done without a verdict is not judged here
  (Ravi's reviewed close; code-done evidence gate exempts it by
  design). Review quality/verdict truth and WIP counting are out of
  boundary per claim_proof.
- A scheduled review whose `reviews` is the legacy string shape does
  not cover; the refusal names it so the builder fixes it to a list
  in the same batch. Focus WIP counting still counts comma-string
  coverage — the two reads differ deliberately at the write edge
  (canonical shape enforced for new code-done entries; history named,
  not rewritten).

Files: `pre/` copies of jobsdb.py, test_code_done_evidence.py,
kit/ci.py, kit/CI-TIERS.md, worker_ops SKILL.md; `before.py/log`,
`probe.log`, `consumers.log`, `consumers2.log` beside this README.
