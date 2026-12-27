# KIT-ARROW-SEAT-RECORD-SYNC — code-done evidence

## Cause (measured, known-bad first)

No live record carries 0.014. The 0.014 record was the test's own fixture:
`kit/test_arrow_logic.py` K6 live block built its seat/world records by copying the
synthetic `pair6('static')` records (SD6 shaft_d 0.014, L6 length 0.5, TR6 surface_z
0.086, static overlap x0.612) and renaming only the id to each live
`unit3-build/spec/arrows.json` history_axis entry. While the spec was a TODO_DUMP
skeleton the binding refused it as unfilled; once the spec was filled
(shaft_d 0.018, length 0.852, surface_z 0.083, clearance 0.0, overlap null for both
B023 EARLIER and B023 RECENT) the same fixture was refused field by field, first
named: `B023 EARLIER: arrow_seat record shaft_d differs from the spec entry
(0.014 vs spec 0.018; spec is the only source)`. K6 was right; the record was stale.
Film CI 08:12–08:25 EST Dec 26 confirmed arrow-logic FAIL 1 of 807
(`work/ops-ci-film-run/failures.log`).

Reproduction + derived-record proof, from PROJ `python3 work/kit-arrow-seat-record-sync/probe.py`
(log `probe.log`, rerun `probe-rerun.log`, diff empty): OLD synthetic-record problems
list every differing bound field for both entries; DERIVED problems `[]`; every seat
record field mutated (id, shaft_d, length, overlap, head_len, head_base_d, axis_z,
surface_z, clearance) and every world bound field (shaft_d, length, overlap) refused
by name; missing shaft_d/length/overlap/surface_z refused by name; clearance absent
passes only at the shared 0.0 default and refuses against a 0.01 spec clearance;
TODO_DUMP spec copy refused by name, one problem per entry. `PROBE PASS`.

## Change (diff vs `pre/` confined to `kit/test_arrow_logic.py`, live block only)

Records are now derived from each spec entry at its source, the same shape
`kit/arrow_layer.gate_records` / `unit3-build/test_hub_height.py` seat_rec/world_rec
use: bound fields (shaft_d, length, overlap) and surface_z/clearance read from the
entry, head_len/head_base_d/axis_z from `arrow_seat.plan_arrow(entry)`, world dims
from `arrow_seat.expected_head(...)`. No hand-copied values, no spec value changed,
K6 tolerance untouched. Added checks: derived live records pass; each seat field and
each world bound field mutated stale is refused naming it (9 + 3 checks); the
TODO_DUMP refusal is kept on a TODO copy of the live entries. Net +13 checks
(807 -> 820).

## Proof

- Import-level checks (no catalogue), from PROJ `python3 -c "import sys; sys.path.insert(0,'kit'); import test_arrow_logic as T; print('checks', T.N[0], 'fails', len(T.FAILS))"`
  (log `import-check.log`): checks 814 fails 0.
- Full film-tier test under cpulock, from PROJ `python3 kit/test_arrow_logic.py`
  (log `after.log`): `ALL PASS 820 checks`, rc 0, wall 2m44s including cpulock queue
  behind sibling jobs (CI measured 583.8s for this check beside siblings at 08:12).
- Skill-commands judge, from OPS `python3 skills-audit/run_skill_commands.py judge`
  (log `judge.log`): rc 1 on pre-existing problems in other commands; no PROBLEM
  line names `python3 kit/test_arrow_logic.py` (its stored film-run rc 1 is covered
  by the `commands-owners.json` entry naming this job).

## Named limits

- `commands-owners.json` still maps `python3 kit/test_arrow_logic.py` to this job;
  it goes stale when this job closes and the next film CI run records rc 0 — flagged
  for Ravi at close (same shape as the KIT-SELFTEST-INFO-STANDIN owner entry the
  judge already flags). Removing it now would make the judge report the stored
  film-run rc 1 as ownerless, so it stays until that run. No a/b/c: report-tier
  skills tooling, no film/data effect. Disposition: Ravi at close.
- Derived world record assumes history_axis overlap is null/static (constant settled
  dims). Live census: both entries overlap null (probe.log first line). An episode
  overlap declared on a history axis would need a span-shaped world record and this
  check would fail loudly naming the settled head, not pass silently; no such entry
  exists today. Dropped with reason.
- Only history_axis is judged live here (as before); map_arrows entries are judged
  through arrow_layer/gate records in their own checks, unchanged. Out of this
  job's boundary (arrow_seat record vs spec for the failing check).

Boundary held: no Blender, no spec values, no pins/manifests/draft/delivery,
delivered files frozen. Heavy step (full test) under render-slot/cpulock; probes
sub-second direct at nice 15.
