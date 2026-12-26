# REV-SYS-REDO-CHAIN-CAP-2 — verdict: shortcut (narrow)

Review 2026-12-25 ~05:55–06:00 EST. No Blender. Test run under
flock cpu.lock nice 15; probes unlocked reads.

## What holds (reran / probed)

- test_redo_chain.py ALL PASS (69 checks): boundary 2/3, closure,
  same-edit, live register (536 jobs) validates, capped none.
- Defect 1 fixed: registering X, X-1, X-4, X-9 into a 3-shortcut
  suffix-only chain all refused; X-0/X-04 remain name suffixes
  (stated boundary).
- Defect 2 fixed: one is_review (type review OR REV- prefix) in
  chains() and both guards; mis-typed REV-X-9 neither caps in drift
  nor is refused, type-review X-9 same.
- Defect 4 fixed: note dict valid if decision OR text >= 12 chars
  (short+long both ways pass; both short / 11-char string still cap).
- Defect 3 partly: scheduled/held -> running/code-done refused,
  same-edit third verdict + launch refused, already-running untouched,
  validate() history-safe.

## Defect (probed, inside the claimed scope)

**Launch guard enumerates only 4 of the 7 register statuses.**
launch_problems refuses only prev in (scheduled, held). Probed:
`waiting_blender_admission -> running`, `done -> running` and
`superseded -> running` (and -> code-done) into a capped chain are
all allowed. waiting_blender_admission is a live pre-launch state
(RD-KIT-GRID sits in it now; admission flips it to running), so
scheduled -> waiting_blender_admission -> running evades the cap in
two allowed steps, against the rule "re-scope before any further
redo launches" and the claim boundary "launch transition guarded".
The claim_proof enumeration named only scheduled/held/running/
code-done before-states; jobsdb STATUSES has seven.

Not defects: code-done -> running (already launched, history),
scheduled -> done (not a launch), X-0/X-04/lowercase names
(stated renaming boundary).

## Redo

SYS-REDO-CHAIN-CAP-3: refuse any transition into running/code-done
from a prev status other than running/code-done (i.e. scheduled,
held, waiting_blender_admission, done, superseded) for a non-review
job in a capped chain without a valid rescope_decision, in
jobsdb.update only; validate() stays history-safe. Enumerate all
7 prev statuses x running/code-done in test_redo_chain.py; boundary
2/3, note, same-edit and live-shape tests stay green.
