# SYS-ESTIMATE-REBASE-REPEAT — evidence

Cause (process review Dec 26 07:44, job evidence): repeat-task
estimates never learned from the first actual. U3-REBIND-C01..C05-BEAD
est 15/15/30/30/30, actual 37.4/33.2/57.1/52.0/51.7 min (111.4 excess
video min); 18 overruns / 234.1 excess min in 05:39–07:39.

Known-bad first (`before_probe.py`, `before.log`): on the pre-change
code, launching U3-REBIND-C03-BEAD at est 30 after C01 actual 37.4
(2.5x its est 15) was ACCEPTED. Note est 30 is over half of 37.4, so a
half-actual threshold (the aim's floor) would not have caught the live
case; the gate implements the task text — rebase to the measured
actual or record why this sibling measurably differs.

Live census (`census.py`, `census.log`, from OPS
`python3 ~/workspace/projects/section-zero-blender/work/sys-estimate-rebase-repeat/census.py`):
1302 jobs, 72 id families with 2+ members, 0 open (scheduled/held/
running) stale siblings under the gate definition — the gate blocks
nothing live and `jobsdb check` names none.

## Change

`hidden_files/ops/jobsdb.py` only (diff vs `pre/jobsdb.py` confined to
the estimate-rebase section + two wiring lines in `update()`/`check`),
plus the new test classified in `kit/ci.py` CHECKS+TIERS and
`kit/CI-TIERS.md` (report tier, like long-job-split).

- Family: id with chunk token `-C<1-2 digits>` (before `-` or end)
  replaced by `-C#`, then trailing round `-<1-99, no leading zero>`
  replaced by `-#`; a bare base keys as round 1 of its family. Unit
  and `REV-` prefixes stay in the key (build/review and U3/U4 never
  share actuals). `OPS-RULES-0155`, `U1-ARC-123`, `X-C123-Y` keep
  their numbers.
- Last actual: most recently finished done sibling whose actual
  (finish − start; `finished_at/finished/closed_at`,
  `started_at/started`, throughput precedence) and est_min are both
  readable. Gate arms only when that sibling finished over 1.5x its
  own est_min; a last sibling within ratio means the family learned
  and nothing is stale.
- Stale: candidate est_min under that measured actual with no
  `est_rebase_reason` (string, ≥12 stripped chars). Refusal names the
  sibling, its actual, and both remedies (rebase — over 25 also needs
  long_reason/split_into — or record the reason).
- Transition-based like the long-job gate: registering a stale
  sibling (new id, any open status), launching one (entering
  scheduled/running/waiting_blender_admission), or weakening one by
  its own edit (est lowered into staleness, reason removed, est
  lowered further while stale) refuses by name. A sibling finishing
  in the same edit never blocks closing it; pre-existing stale
  scheduled/held siblings pass unrelated edits and are named by
  `jobsdb check` (report only). Done/superseded never refused.
- Unreadable candidate est_min is the long-job gate's refusal, not
  this one's (no double naming).

## Proof

From OPS `python3 test_estimate_rebase.py` — ALL PASS (102 checks):
enumeration family size {1,2,3} × actual/est ratio {<1, 1–1.5, =1.5,
>1.5} × candidate est {stale-half, stale, rebased, reason} = 48 cells
asserting accept/refuse-by-name on registration; transitions above;
family spellings; hostile est/reason/timestamp shapes (bool/NaN/inf/
string/zero/negative/huge est, list/short/dict/blank reason, garbage/
bool/reversed/missing sibling times, epoch + epoch-string times still
trigger, non-dict rows); check naming scheduled+held only; live
register validates; known-bad shape catalogue over the predicate
(17 shapes, survivors/not-applicable named with reasons in the test).

Consumer suites under cpulock: see `consumers.log`.

## Named limits

- Parallel siblings launched before any sibling finishes cannot be
  gated on an actual that does not exist yet (C03 launched 06:21,
  C01/C02 finished 06:35/06:31). Consumer: the write edge only;
  must-fix (a) Hadi sees it wrong — no, register logic; (b) breaks a
  rule — the 2x/overrun rules still fire on the running job; (c)
  feeds wrong data downstream — the stale estimate is named by
  `jobsdb check` once the sibling finishes, and any later launch/
  re-registration is refused. Disposition: dropped with reason; no
  mechanism can rebase from an unmeasured actual.
- No drift rule added: naming surface is `jobsdb check`
  (estimate_rebase_issues), the long-job gate's precedent. A drift
  finding would change the auditor rule count (22) and dashboard
  expectations for a state with 0 live instances. Disposition:
  dropped with reason; register a between-units job if a stale
  sibling ever sits scheduled unseen.
- Renaming a job to a new id family evades the gate by definition
  (same boundary as the redo-chain cap). Disposition: dropped with
  reason.
- `est_basis` does not exempt: C03–C05 carried a measured est_basis
  and still launched under the actual. Only the explicit
  `est_rebase_reason` (why this sibling differs) exempts.
