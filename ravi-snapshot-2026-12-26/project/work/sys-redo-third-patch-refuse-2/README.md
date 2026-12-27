# SYS-REDO-THIRD-PATCH-REFUSE-2 — drift closure reads the whole register

Redo for the one must-fix group in REV-SYS-REDO-THIRD-PATCH-REFUSE.
The register/launch guard is unchanged. No closure decisions were
written onto chain entries.

## Known-bad first

`probe.py` (reviewer plants P1-P4 plus hostile shapes), run before the
fix (`probe-before.log`): P1/P2/P3 capped — the false alarms — while P4
capped with launch refused and every hostile shape capped. Live census
before (`census-before.log`): capped now 6.

## Fix

`redo_chain._closure(items, jobs)`, read by `chain_state(items, jobs)`
and `capped_chains(jobs)` (drift only; `new_redo_problems` /
`launch_problems` count shortcuts directly and never consult closure).
A chain with 2+ shortcuts is closed for drift when: the latest round
is right-way; or the latest round is superseded and its
`superseded_by` successor exists, is done right-way, is not a review
of another job and not a numeric round of the same base (same-family
`-REDESIGN` suffix and new-base `redesign_of` back-pointer both close
this way; `redesign_of` alone never closes); or a valid decision is
recorded on the chain and the latest round is superseded by a named
existing successor. Dangling/non-string `superseded_by`, successor not
done or not right-way without a recorded decision, latest round merely
held/done with `superseded_by` set, same-base or review-of-other
successor: still capped, fail closed. Closure never licences a new
patch — registering/launching a further entry into any 2-shortcut
chain without its own decision still refuses (probe P1/P2/P3 guard
cells). Boundary stated in the `redo_chain.py` docstring;
`drift_check.r_redo_chain` docstring updated to match. Closure cases
folded into `test_redo_chain.py`; its live-register read passes the
register into `chain_state`.

## Proof

- `probe.log`: ALL PASS — P1/P2/P3 silent, P4 capped + launch refused,
  guard unchanged on closed bases, hostile shapes still capped.
  Re-run diff-empty.
- `test-redo-chain.log`: ALL PASS; live drift subjects
  exactly the capped bases.
- `test-drift.log`: 22 rules, 44 cases, ALL PASS.
- `census.log`: chains with 3+ rounds or 2+ shortcuts 43; capped now 3
  — CHUNK-MAP, RQ-FLAMENCO-TRIAL, SKILL-CHECKS-IN-SKILLS, the true
  three. SYS-CI-RENDER-DETECT and U3-TEXT-OVERLAP-CHECK closed
  successor-right-way, SYS-DASH-DEBT-UNION closed decision+superseded. Re-run: register/chains counts moved by sibling
  registrations only, capped list unchanged.
- `test-roles-fix.log`: 110/111 PASS, the one failure the sibling
  voice-outages order template named in round 1, unchanged.
- `jobsdb.py check` OK, only pre-existing residue.
- Diff confined to `redo_chain.py`, `drift_check.py` docstring,
  `test_redo_chain.py` (`diff.log`; `pre/` holds before copies).
  No Blender, film, pins or delivery touched.

## Named limits

- Closure evidence is the structured `superseded_by` link; a redesign
  recorded only as `redesign_of` free text with no supersession still
  flags (fail closed, by design).
- Decision+superseded closes whatever the successor's verdict: the
  decision was recorded and the latest round replaced; the successor
  is judged in its own chain.
- Free-text decision content, rename-to-new-base evasion: unchanged
  from round 1.
