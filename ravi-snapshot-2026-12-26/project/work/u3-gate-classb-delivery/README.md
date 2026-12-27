# U3-GATE-CLASSB-DELIVERY: classified unit-gate FAIL delivers for Hadi's judgment

Problem: C4 unit-gate G11 FAIL (19 class B transient overlaps + 5 class C
clearance, zero class A, U3-CARD-CLEARANCE-C4 reviewed right way) blocked
film_gate delivery, so Hadi could not judge the fly-overs in the draft.

Mechanism (accident guard, same family as the compare pin; not forgery-proof):
- `unit3-build/gate_u3_gen.py --json` now carries structured `g11`
  {failing, flagged} pairs (card, point, settled/moving worst gap+frame).
  Thresholds and the human message unchanged (message truncation stays
  U3-GATE-G11-TRUNCATION's scope).
- `draft/film_gate.py classify UNIT CHUNK --by JOB --review JOB --pairs FILE`
  writes `draft/<unit>/<chunk>/gate-classification.json` beside
  film-checks.json, only after the delivery checks below pass.
- At `deliver`, a recorded unit-gate FAIL is admitted only when: the FAIL
  is bound to the current manifest; the classification record names this
  unit/chunk, judgment `pending-hadi`, classified_by/reviewed_by jobs;
  film_gate re-runs the recorded gate command (strict shape: gate script
  in unit<N>-build, range = chunk frames, manifest blend among --blend,
  dump header sealed to the manifest blend) and the gate FAILs with G11
  the only failing row; the record covers exactly the failing+flagged
  pairs the fresh run reports (missing/extra refuse by name); every pair
  class B/C (A/D refuse), flagged = C, pixel-overlap failing = B; gate
  script unchanged since classification. Any other extra-check FAIL, and
  any unclassified unit-gate FAIL, still refuses.
- Delivery report (stdout + film-gate-log `classified_fails`) carries:
  "unit-gate FAIL (G11) delivered for Hadi judgment: N class B + M class C
  pairs classified by X, reviewed by Y; judgment pending-hadi".

Live C4: pairs derived by `make_pairs.py` from the gate's structured output
(classes/reasons from the reviewed REPORT.md), classified by
U3-CARD-CLEARANCE-C4 / REV-U3-CARD-CLEARANCE-C4:
from PROJ `python3 draft/film_gate.py classify u3 c04 --by U3-CARD-CLEARANCE-C4 --review REV-U3-CARD-CLEARANCE-C4 --pairs work/u3-gate-classb-delivery/pairs-c04.json`
(log classify-c04.log: 19 class B + 5 class C). C4 delivery job can now
assemble C4 + joined through C4 through film_gate.

Proof:
- from PROJ `python3 draft/selftest_draft.py` ALL PASS 586/586 (was 575;
  +11 test_classified_gate: no record, missing pair, class A, flagged-as-B,
  invented pair, exact B/C admit + report/log, wrong chunk, other row FAIL,
  gate edited after classification) log selftest.log.
- from PROJ `python3 unit3-build/test_gate_u3_gen.py` SELFTEST PASS 40/40
  incl. structured v6 pairs 18 failing/5 flagged; log test-gate.log.
- from PROJ `python3 work/u3-gate-classb-delivery/probe.py` 27 hostile
  record shapes refused by name + known-bad catalogue 182 mutants,
  24 survivors allowed by name (identity exact-matched downstream /
  free-text provenance), 12 shapes not applicable; log probe.log.
- Pre-edit copies: film_gate.py.pre, gate_u3_gen.py.pre, selftest_draft.py.pre.

Limits: classification judgment itself is the clearance job's reviewed
call; film_gate verifies coverage/vocabulary/binding, not whether a B
should have been A. A hand-written record that passes every check is
indistinguishable from classify output (accident guard). Gate re-run at
delivery costs ~10 s on C4. Only unit-gate/G11-shaped FAILs classify;
other checks/units' gates need their own structured pairs.
