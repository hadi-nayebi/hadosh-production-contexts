# SYS-RULE1-GAP-REFIRE-2 — code-done

Redo of SYS-RULE1-GAP-REFIRE (REV-SYS-RULE1-GAP-REFIRE shortcut,
3 must-fix groups). Cause: round 1's extractor enumerated only the
incident shapes. Integer+unit claims (842f, 2x) extracted nothing and
entered code-done unbound; decimal+unit (775.7s, -24.6px) and
e-notation (2e-6, 5.83e-05) bound on integer/tail fragments printed
for other reasons; and the strengthening bind silently skipped a
new entry whose log was missing when the recorded record was already
invalid.

Spellings enumerated from the live claim census, not the incident:
from PROJ `python3 work/sys-rule1-gap-refire-2/census.py`
census.log: derived claims 257; shapes integer 457, identifier 153,
fraction/ratio 65, range 41, decimal 31, decimal+unit 20,
e-notation 12, integer+unit 11, percent in unit suffixes (s, px, x,
f, h, u, %); derived entries 257 unbound claim numbers 123 under
the new grammar (round 1 counted 102 under the fragment grammar;
history never re-judged, the stricter grammar binds fewer recorded
claims).

Fix (OPS `jobsdb.py`): one token grammar in `_claim_numbers` —
integer/decimal, optional e-notation, optional unit suffix (letters
or %) — and the same boundary in the log search, so 842f, 775.7s,
40%, 2e-6, 5.83e-05 bind only on that printed form. Hash fragments
(9e23b4b5, 21ca62df, 8774e1c8aa: digit/letter runs with no token
boundary) and identifier digits (f490, C1) still extract nothing.
New derived entries added to a recorded record now validate as a
record of their own (`code_done_record_problems(..., bind_numbers=
True)` on the new entries), whatever state the recorded record is
in: missing/wrong-shape log, wrong-shape entry, placeholder command
all refuse by name; a bound new entry on an invalid record passes
(repair path). worker_build gate section states the grammar where
builders read it. Baseline recorded same job in
`review-method/gap-baselines.json` (worker build rule 1 total 13,
0 since source fix SYS-RULE1-GAP-REFIRE-2, count_at_fix 13
census-bound at the baseline time).

Known-bad first: reviewer plants before.log PLANTS FAIL 8 failures.
After: after.log PLANTS PASS 0 failures, plants-rerun.log diff-empty.
From PROJ `python3 work/rev-sys-rule1-gap-refire/plants.py`

Builder probe beyond the plants (honest live claim with hash
fragments, plain-vs-unit both ways, percent/ordinal/range/fraction,
strengthening wrong shapes, string-record repair):
from PROJ `python3 work/sys-rule1-gap-refire-2/probe.py`
probe.log PROBE PASS 0 failures, rerun.log diff-empty.

Consumers: from OPS `python3 test_code_done_evidence.py`
test-evidence.log FAILURES: none (unit/e-notation/percent/hash and
strengthening cases added). From OPS
`python3 test_code_done_review_entry.py` test-review-entry.log
ALL PASS. jobsdb check OK, only pre-existing residue named.
Catalogue: from PROJ `python3 work/sys-rule1-gap-refire/catalogue.py`
catalogue.log CATALOGUE PASS mutants 125 allowed survivors 31.
Archive: from OPS `python3 review-method/archive_report.py --check`
archive-check.log rc 0; worker_build rule 1 total 13, 0 since
source fix. Unseen-spellings SKILL GAP line remains, owner
SYS-UNSEEN-SPELLINGS-GAP already registered, not this job;
fail-closed baseline at 2 since its fix, named not mine.

Diff vs pre/ confined to jobsdb.py (grammar + strengthening +
comment), test_code_done_evidence.py (binding cases),
gap-baselines.json (rule 1 baseline), worker_build SKILL.md (gate
sentence). No film, pins, manifests, draft, delivery, Blender.

Named limits (rule 12 form):
- Token presence is binding, not proof (round 1 limit, unchanged):
  reviewer re-run is the proof. Dropped with that reason.
- Shapes the grammar still does not extract: leading-dot decimal
  (.74), underscore digits (1_479), word numbers, hex (0x1F).
  Census: .74 and underscore 0 live claims, word numbers 2
  (reviewer census), hex 0 in census shapes; each strictens or is
  absent live, none loosens a printed count. Dropped.
- Sign-blind: -24.6px extracts 24.6px; a log printing 24.6px binds
  a negative claim. Reviewer archived this shape with census
  (needs the positive twin printed); unchanged. Dropped.
- Add-record-to-code-done/done-no-record route still passes unbound
  (plants INFO line): census 0 code-done-no-record, owner
  SYS-CODEDONE-ADD-RECORD-BIND depends LOCK-U3, registered by the
  review. Not this redo's scope.
- Ordinal/respelled forms (3rd, 1E5 vs 1e5, 2e-06 vs 2e-6) bind
  only on the printed form: stricten only, quote the log. Dropped.
