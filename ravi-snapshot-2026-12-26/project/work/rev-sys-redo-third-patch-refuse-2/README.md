# REV-SYS-REDO-THIRD-PATCH-REFUSE-2 — verdict: right way

No must-fix. Critical list covered on the real product (live register,
live `redo_chain.py`/`drift_check.py`, builder probe/census/tests re-run):

- Builder probe re-run diff-empty (`probe-rerun.log`): P1/P2/P3 silent,
  P4 capped + launch refused, guard unchanged on closed bases, hostile
  shapes still capped.
- Census re-run (`census-rerun.log`): chains 43, capped now 3 —
  CHUNK-MAP, RQ-FLAMENCO-TRIAL, SKILL-CHECKS-IN-SKILLS, the true three.
  Diff vs builder log is register/chains counts only (sibling
  registrations), capped list unchanged.
- Tests re-run under cpulock: `test_redo_chain.py` ALL PASS (229 PASS
  lines), `test_drift.py` 22 rules / 44 cases ALL PASS.
- Live callers: only `drift_check.r_redo_chain` reads `capped_chains`
  (register threaded); jobsdb guard reads `new_redo_problems` /
  `launch_problems`, which never consult closure. No other live
  `chain_state` caller can false-alarm on a closed chain.
- No closure decisions written onto chain entries (diff confined to
  `redo_chain.py`, `drift_check.py` docstring, `test_redo_chain.py`).

## Reviewer census + unseen plants

`census.py`/`census.log` over the live register (1431 jobs): closure-ish
keys outside the claimed set {superseded_by, redesign_of,
rescope_decision, redesign_decision} count_outside 63 (closed_by 35,
closed_note 9, closed_at 5, rescope markers 11, supersedes 1,
redo_closure 1, superseded_reason 1) — none on the latest round of a
2+ shortcut chain, so none is a missed closure. superseded_by shapes:
85 str / 5 list / 133 absent on 223 superseded jobs; list shapes are
single-shortcut DASH-* chains, fail closed. 5 dangling superseded_by,
none on a capped chain. No duplicate ids, no padded superseded_by,
status vocabulary exact. Every 2+ shortcut chain printed with its
closure reading; capped = the true three.

`plants.py`/`plants.log` (shapes builder probes do not contain): padded
`superseded_by " Y "`, capital status `Superseded`, capital successor
status `Done`, padded-short dict decision all still capped (fail
closed); successor verdict `Right Way` closes (bucketing matches
jobsdb); launch of held round 3 in a decision+superseded closed chain
refused. Accepted findings below.

## Archive (1 row, dropped)

- decision+superseded closure does not exclude a same-base or
  review-of-other successor (plants: superseded_by own earlier round X,
  and superseded_by REV-X, both close), unlike the successor-right-way
  branch. Why archive: the only live decision+superseded closure is
  SYS-DASH-DEBT-UNION -> SYS-DASH-PANELS-AGREE, a real successor; no
  live input produces the bad shape, and the register/launch guard
  still refuses any new patch, so no wrong data reaches a consumer
  (a/b/c absent). Lesson folded into worker_ops SYS-REDO line.
- Unrelated done right-way successor with no back-pointer closes on the
  structured superseded_by link alone: that is the round-1 redo scope
  as specified (structured link is the evidence), accepted, not
  archived. Builder named limits accepted on their evidence.

SKILL GAP lines still print (NaN-judge x7, census near-miss x7,
unseen-spellings x4 since 09:36 baseline), owned elsewhere.
