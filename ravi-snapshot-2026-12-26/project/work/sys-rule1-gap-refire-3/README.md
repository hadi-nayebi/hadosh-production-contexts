# SYS-RULE1-GAP-REFIRE-3 — code-done

Redo of SYS-RULE1-GAP-REFIRE-2 (REV-SYS-RULE1-GAP-REFIRE-2 shortcut,
1 must-fix group). Cause: round 2's census put dimension tokens in
its residual 'other tokens' bucket and never inspected them, so
dimension 1280x720 extracted nothing and entered code-done unbound,
slash-unit 0.74s/f bound on the 0.74s duration fragment, and
strengthening validated new derived entries only, so a silent-PASS
or wrong-shape hostile entry appended to an already-invalid record
was accepted.

Census residual inspected this round, every distinct residual token
printed with its count: from PROJ
`python3 work/sys-rule1-gap-refire-3/census.py`
census.log: derived claims 269; dimension tokens 4 (1280x720, in
DAILY-U3-C3/C4/C5 and DAILY-U3-C6-CHUNK), slash-unit tokens 1
(0.74s/f), number/word tokens 2 (352/chunk), dotdot-range tokens 2
(0..5) — the last two also fragment/endpoint-bound and fixed in the
same grammar; residual distinct 121 tokens 147, inspected line by
line (slash lists and compounds whose every component extracts;
hashes, identifiers, paths and job ids whose digits are names;
word/number and name=value whose number extracts; no version,
comma-thousands, hex, leading-dot or underscore token live);
derived entries 269 unbound claim numbers 126 under the stricter
grammar (123 before it; history never re-judged).

Fix (OPS `jobsdb.py`): dimension, slash-unit, number/word and
dotdot-range are ONE token in `_claim_numbers` and the same log
boundary, so 1280x720, 0.74s/f, 352/chunk and 0..5 bind only on that
printed form, never on fragments (1280 + 720, 0.74s, 352) or one
endpoint (0). Hash-slash-hash (b31cc73c/e3131006), identifier
digits (f490, C1, B0..B3) and step3/40%/samples1 (40% extracts)
behave as before. Strengthening now validates new entries of EVERY
kind as a record of their own, whatever state the recorded record
is in: silent-PASS, wrong-shape, missing-field or duplicate silent
hostile entries refuse by name, a changed record/container that is
not an object/list refuses by name, and a valid hostile or bound
derived repair on an invalid (or string) record still passes.
worker_build gate section states the grammar and the either-kind
rule where builders read it. Baseline recorded same job in
`review-method/gap-baselines.json` (worker_build rule 1 total 14,
0 since source fix, count_at_fix 14 census-bound at the baseline
time).

Known-bad first: reviewer plants before.log PLANTS FAIL 4 failures.
After: after.log PLANTS PASS 0 failures, plants-rerun.log
diff-empty. From PROJ
`python3 work/rev-sys-rule1-gap-refire-2/plants.py`
Round-1 plants and round-2 probe also re-run green
(plants-r1.log PLANTS PASS 0, probe-r2.log PROBE PASS 0,
diff-empty vs round 2).

Builder probe beyond the plants (dimension unicode/unit/larger-
number forms, slash-unit respelling, number/word and dotdot
fragments, compound components, hostile strengthening shapes,
container/record wrong shape, string-record repair):
from PROJ `python3 work/sys-rule1-gap-refire-3/probe.py`
probe.log PROBE PASS 0 failures, rerun.log diff-empty.

Consumers: from OPS `python3 test_code_done_evidence.py`
test-evidence.log FAILURES: none (dimension/slash/dotdot and
hostile-strengthening cases added). From OPS
`python3 test_code_done_review_entry.py` test-review-entry.log
ALL PASS. jobsdb check OK, only pre-existing residue named.
Catalogue: from PROJ `python3 work/sys-rule1-gap-refire/catalogue.py`
catalogue.log CATALOGUE PASS mutants 125 allowed survivors 31.
Archive: from OPS `python3 review-method/archive_report.py --check`
archive-check.log rc 0; worker_build rule 1 total 14, 0 since
source fix.

Diff vs pre/ confined to jobsdb.py (grammar + strengthening +
comment), test_code_done_evidence.py (binding cases),
gap-baselines.json (rule 1 baseline), worker_build SKILL.md (gate
sentence). No film, pins, manifests, draft, delivery, Blender.

Named limits (rule 12 form):
- Token presence is binding, not proof (round 1 limit, unchanged):
  reviewer re-run is the proof. Dropped with that reason.
- Identifier-joined counts (PASS1130, EARLY134, UNPLACED54 in one
  live claim) and identifier/frame ranges (f76-128, frames1-2748,
  LIVE-5, 150-cell) extract nothing or only the bare endpoint:
  census residual inspected above; the digits are names, windows or
  labels, grammatically indistinguishable from G11/B036/C1, which
  the task keeps unextracted, and the counts beside them bind
  separately. No must-fix a/b/c shown live. Dropped.
- Shapes the grammar still does not extract as one token: version
  (4.3.2 binds on 4.3), comma thousands (1,479 on 1 and 479), time
  (06:27 on both fragments), leading-dot decimal, underscore
  digits, word numbers, hex. Census: version, comma-thousands,
  hex, leading-dot and underscore 0 live tokens; time fragments
  both print (adjacency is the accepted token-presence limit);
  reviewer archived version/comma/time with that census. Dropped.
- Sign-blind: -24.6px extracts 24.6px; a log printing 24.6px binds
  a negative claim. Reviewer archived this shape with census;
  unchanged. Dropped.
- Add-record-to-code-done/done-no-record route still passes
  unbound: census 0 code-done-no-record at round 2, owner
  SYS-CODEDONE-ADD-RECORD-BIND depends LOCK-U3. Not this redo's
  scope.
- Respelled forms (1280×720 vs 1280x720, 0.74s/f vs 0.74s/frame)
  bind only on the printed form: stricten only, quote the log.
  Dropped.
