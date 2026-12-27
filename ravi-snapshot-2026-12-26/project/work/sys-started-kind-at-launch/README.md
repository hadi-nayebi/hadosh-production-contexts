# SYS-STARTED-KIND-AT-LAUNCH — code-done

## Cause (measured, process review window 01:39–03:39 Dec 26)
26/55 done jobs had no `started_at`, 42/55 no `kind`, all 5 running jobs
had neither: throughput `lead_med_min` 5.1 rested on a partial sample,
`system_job_min` collapsed 271.5 → 26.9, drift `r_overrun` read 0 beside
a 42.5 min job at est 20 (it skips jobs with no parseable start).
Consumers enumerated: `throughput.t_start` and `drift_check.r_overrun`
read `started_at|started` (first truthy wins); `throughput` /
`focus.job_kind` read `kind`, honouring only `video`/`system` and
silently inferring otherwise.

## Known-bad first (`reproduce.py`, `reproduce-before.log`)
Pre-fix, all ACCEPTED: scheduled→running, running→code-done,
code-done→done, scheduled→done with no `started_at`/no `kind`;
garbage `kind="banana"`; garbage `started_at` already in the file.
Live census then: running 5/5 no started_at, code-done 1/1, done
191 no started_at / 375 no kind (of 881).

## Fix (OPS `jobsdb.py` only; register logic, never a Blender gate)
- `KINDS = ("video", "system")`; `validate()` refuses a present kind
  outside the pair (closed vocabulary, like `type`). Absent kind stays
  valid on scheduled/held history.
- `started_kind_problems(before, d)` in `update()`, transition-based
  like the entry/code-done gates: entering `running`/`code-done`/`done`
  (new id or any status change into one, incl. running→code-done and
  code-done→done) requires a valid `started_at` and kind in KINDS,
  refused by name with the fix in the message. A legacy unstamped job
  stamps explicitly at its next transition, never silently rewritten.
- Weakening refused: a gated job may not lose a valid started_at/kind.
  Unrelated edits on legacy unstamped rows (verdict copies, notes) pass.
- `started_at` judged with the consumer's precedence (first truthy of
  `started_at`/`started`) and `_finish_time`'s sane bounds; bool/0/
  negative/NaN/inf/huge-int/list/dict/pre-2000/far-future refuse by
  name, never crash (`_stamp_epoch` huge-int OverflowError now raises
  ValueError — it crashed the future-stamp gate unnamed before).
- `jobsdb check` names pre-existing gated rows missing either field
  (`started_kind_issues`, report-only, check still OK): at proof time
  572 rows (running 3 without started_at / 1 without kind, done 192 /
  376; see `check.log`), history never rewritten.
- scheduled/held/waiting/superseded registration without either field
  stays open, so entries complete before launch.

## Fixture sweep (same change, OPS-CI-FAIL-0454 lesson)
Tests transitioning fixtures into gated statuses now stamp them, each
commented with the gate name: `test_code_done_evidence.py` (80 PASS),
`test_timestamp_order_gate.py` (111 PASS), `test_redo_chain.py`
(`_entry_ready` stamps only the job the edit moves; 153 PASS),
`test_rules_0155.py` (59 PASS), `test_verdict_per_job.py` /
`test_verdict_rereview.py` (wrapper stamps; 114 PASS / 18 PASS).
Unchanged and passing: future-timestamp, rework-gate, dailies-trigger
(350/350), debt-duplicate, drift, focus, throughput (1014 checks),
throughput-first-round, roles (248/248).

## Proof (re-run right before code-done)
- from OPS `python3 ~/workspace/projects/section-zero-blender/work/sys-started-kind-at-launch/reproduce.py`
  → all six known-bads REFUSED by name (`reproduce-after.log`).
- from OPS `python3 test_started_kind_gate.py` → **165 PASS, ALL PASS**
  (`test.log`): status×started×kind enumeration (7×3×4), new-job
  registration, spelling precedence, value shapes, kind spellings,
  weakening, legacy rows, live recount, known-bad catalogue
  `assert_all_fail` (2 equivalent survivors named: padded ISO parses
  identically; extra job fields are other gates' reads; 12 shapes
  not-applicable, three scalar fields).
- from OPS `python3 jobsdb.py check` → OK 1217 jobs (`check.log`).

## Named limits / pre-existing failures (owners registered)
- `test_redo_chain.py` claim enumeration (build+review REV- cells)
  fails identically on pre-edit code → `SYS-REDO-CHAIN-CLAIM-ENUM`.
- `test_claim_dims.py` E4 fails identically pre-edit → `SYS-CLAIM-DIMS-E4`.
- `test_verdict_per_job.py` 2 precedence cases fail identically
  pre-edit → `SYS-VERDICT-PRECEDENCE-FUTURE-GATE`.
- `roles/test_roles_fix.py` LIVE-5 unclassified templates (110/111)
  → `SYS-ROLES-FIX-LIVE5-TEMPLATES`.
- A started_at up to 1 day in the future passes this gate if already
  in the file (mirrors `_finish_time` skew; setting it is refused by
  the future-stamp gate, and `check` names it).
- Currently-running legacy jobs (e.g. U3-GEN-C5) must stamp
  started_at+kind in their code-done edit; the refusal message says
  exactly that. This job stamps its own (spawn 03:52:33 EST).
