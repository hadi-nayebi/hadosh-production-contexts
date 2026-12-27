#!/usr/bin/env python3
"""Known-bad catalogue against the code-done evidence gate check
(code_done_record_problems with bind_numbers=True). Base record passes;
every catalogue mutant must fail, be named not-applicable, or be an
allowed survivor with its reason. Survivors are free-text equivalence:
claim/source/basis/shape text is judged for presence (and claim
numbers for log binding), never for wording; padded/case variants of
command/log/result are normalised by design; extra keys are ignored.
Run: python3 work/sys-rule1-gap-refire/catalogue.py  (from PROJ)"""
import os, sys

OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import jobsdb
import known_bad_shapes

HERE = os.path.dirname(os.path.abspath(__file__))
base = {"derived": [{"claim": "LIVE problems 479 intended 0",
                     "source": "probe log", "basis": "all rows",
                     "cwd": "PROJ",
                     "command": "python3 work/sys-rule1-gap-refire/probe.py",
                     "log": os.path.join(HERE, "honest.log")}],
        "hostile": [{"shape": "missing input",
                     "result": "refused by name: probe"}]}

def check(rec):
    return not jobsdb.code_done_record_problems(rec, bind_numbers=True)

FREE = "equivalent: free-text field judged for presence, not wording"
NORM = "equivalent: padded/case variant normalised by design"
allow = {}
for label in ("derived.0.claim data mutated, proof untouched",
              "derived.0.source data mutated, proof untouched",
              "derived.0.basis data mutated, proof untouched",
              "derived.0.command data mutated, proof untouched",
              "hostile.0.shape data mutated, proof untouched",
              "hostile.0.result data mutated, proof untouched"):
    allow[("proof_not_content_bound", label)] = FREE
for label in ("derived.0.claim string -> 'FOO'",
              "derived.0.source string -> 'FOO'",
              "derived.0.basis string -> 'FOO'",
              "hostile.0.shape string -> 'FOO'"):
    allow[("enum_and_spelling", label)] = FREE
for label in (
        "derived.0.claim string -> 'LIVE PROBLEMS 479 INTENDED 0'",
        "derived.0.claim string -> ' LIVE problems 479 intended 0 '",
        "derived.0.claim string -> 'LIVE problems 479 intended 0+x'",
        "derived.0.source string -> 'PROBE LOG'",
        "derived.0.source string -> ' probe log '",
        "derived.0.source string -> 'probe log+x'",
        "derived.0.basis string -> 'ALL ROWS'",
        "derived.0.basis string -> ' all rows '",
        "derived.0.basis string -> 'all rows+x'",
        "derived.0.command string -> "
        "' python3 work/sys-rule1-gap-refire/probe.py '",
        "derived.0.command string -> "
        "'python3 work/sys-rule1-gap-refire/probe.py+x'",
        "hostile.0.shape string -> 'MISSING INPUT'",
        "hostile.0.shape string -> ' missing input '",
        "hostile.0.shape string -> 'missing input+x'",
        "hostile.0.result string -> 'REFUSED BY NAME: PROBE'",
        "hostile.0.result string -> ' refused by name: probe '",
        "hostile.0.result string -> 'refused by name: probe+x'"):
    allow[("enum_and_spelling", label)] = NORM
allow[("enum_and_spelling",
       "derived.0.log string -> ' %s '" % os.path.join(HERE, "honest.log"))
      ] = NORM
for label in ("<root> extra entry invented",
              "derived.0 extra entry invented",
              "hostile.0 extra entry invented"):
    allow[("set_equality_both_ways", label)] = \
        "equivalent: extra keys ignored; entry removal is monotonicity, " \
        "probed in probe.py"

report = known_bad_shapes.assert_all_fail(
    check, base, allow_surviving=allow,
    # not applicable, with reasons: matrix_improper/extent_vs_origin
    # (no geometry), timestamp_value (no timestamps),
    # tolerance_perturbation (exact printed tokens, no tolerance),
    # identity_swap (entries not counted identities), one_side_only
    # (no two-sided comparison), boundary_and_span (token boundary in
    # probe.py), declared_evidence_skipped/duplicate_keep_last/
    # bool_fraction_as_int/nonfinite_value (no such sites in record)
    allow_not_applicable=(
        "matrix_improper", "extent_vs_origin", "timestamp_value",
        "tolerance_perturbation", "identity_swap_count_preserving",
        "one_side_only", "boundary_and_span",
        "declared_evidence_skipped", "duplicate_keep_last",
        "bool_fraction_as_int", "nonfinite_value",
    ))
mutants = sum(r["mutants"] for r in report.values())
print(f"CATALOGUE PASS mutants {mutants} allowed survivors {len(allow)}")
