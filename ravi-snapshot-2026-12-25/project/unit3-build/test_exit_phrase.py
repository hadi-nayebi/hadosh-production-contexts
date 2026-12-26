"""Tests for check_exit_phrase.py (U3-EXIT-PHRASE-CHECK, gap G5).

Reference case from the Unit 3 inventory (unit3-inventory/logs/
inventory_u3.json, pre-retime frames): U3-63 houseboat/speedboat models
shrink away f3671-3690; the last phrase naming them is U3-62 "the
speedboat is faster." (faster. onset F3603). Fixture phrase_end_frame
3615 = onset + 12f word duration; the exit passes for any phrase end
<= 3641, so the fixture bound is not load-bearing.

Known-bad: Unit 2 screenshot 4. "larger." onset F1680 (unit2 inventory
U2-68), shrink starts f1681, next line f1695 (FRAME-AUDIT row 4).
phrase_end_frame 1695 is the next-line start, an upper bound on the
phrase end; the exit fails for any phrase end > 1651.
"""
import copy
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
from check_exit_phrase import check_exit_phrase

REFERENCE = {
    "fps": 30, "hold_frames": 30, "exit_count": 2,
    "exits": [
        {"object": "houseboat/speedboat models (U3-63)",
         "exit_start_frame": 3671,
         "phrase_words": "the speedboat is faster.",
         "phrase_end_frame": 3615},
        # Replacement excuses the hold: next subject arrives as it leaves.
        {"object": "canoe/yacht (U3-12 shape)",
         "exit_start_frame": 210,
         "phrase_words": "place every word at a point on a plane.",
         "phrase_end_frame": 200,
         "replaced_by": "galleon", "replacement_frame": 204},
    ],
}

KNOWN_BAD_U2 = {
    "fps": 30, "hold_frames": 30, "exit_count": 1,
    "exits": [{"object": "B016 | Right means larger",
               "exit_start_frame": 1681,
               "phrase_words": "farther right means larger.",
               "phrase_end_frame": 1695,
               "replaced_by": "galleon line", "replacement_frame": 1695}],
}

fails = []


def expect(name, table, ok, needle=None):
    got, problems = check_exit_phrase(table)
    good = got == ok and (needle is None or any(needle in p for p in problems))
    print(("PASS " if good else "FAIL ") + name +
          ("" if good else f"  ok={got} problems={problems}"))
    if not good:
        fails.append(name)


def mutated(fn):
    t = copy.deepcopy(REFERENCE)
    fn(t)
    return t


expect("reference inventory case passes", REFERENCE, True)
expect("known-bad U2 screenshot 4 fails", KNOWN_BAD_U2, False, "Right means larger")
# Planted early exits around the boundary.
expect("exit at phrase end+hold passes",
       mutated(lambda t: t["exits"][0].update(exit_start_frame=3645)), True)
expect("exit 1f inside hold fails",
       mutated(lambda t: t["exits"][0].update(exit_start_frame=3644)), False, "hold is 30")
expect("exit mid-phrase fails even with replacement",
       mutated(lambda t: t["exits"][1].update(exit_start_frame=199)), False, "before its phrase")
expect("replacement after exit does not excuse hold",
       mutated(lambda t: t["exits"][1].update(replacement_frame=211)), False, "no replacement")
expect("replacement before phrase end does not excuse hold",
       mutated(lambda t: t["exits"][1].update(replacement_frame=199)), False, "no replacement")
# Missing / misspelled declarations fail by name, never skip the row.
expect("missing phrase_end_frame fails by name",
       mutated(lambda t: t["exits"][0].pop("phrase_end_frame")), False, "phrase_end_frame")
expect("misspelled phrase_end_fram fails by name",
       mutated(lambda t: t["exits"][0].update(
           phrase_end_fram=t["exits"][0].pop("phrase_end_frame"))), False, "phrase_end_fram")
expect("misspelled exit_start fails by name",
       mutated(lambda t: t["exits"][0].update(
           exit_start=t["exits"][0].pop("exit_start_frame"))), False, "exit_start")
expect("unknown top-level key fails",
       mutated(lambda t: t.update(hold_frame=30)), False, "hold_frame")
expect("empty exits fails", {"fps": 30, "hold_frames": 30, "exit_count": 2, "exits": []}, False, "empty")
expect("missing exits fails", {"fps": 30, "hold_frames": 30, "exit_count": 1}, False, "exits")
expect("bool frame fails",
       mutated(lambda t: t["exits"][0].update(exit_start_frame=True)), False, "exit_start_frame")
expect("string frame fails",
       mutated(lambda t: t["exits"][0].update(phrase_end_frame="3615")), False, "phrase_end_frame")
expect("float frame fails",
       mutated(lambda t: t["exits"][0].update(exit_start_frame=3671.0)), False, "exit_start_frame")
expect("negative frame fails",
       mutated(lambda t: t["exits"][0].update(phrase_end_frame=-1)), False, "phrase_end_frame")
expect("duplicate row fails",
       mutated(lambda t: t["exits"].append(dict(t["exits"][0]))), False, "duplicate")
expect("half a replacement fails",
       mutated(lambda t: t["exits"][1].pop("replaced_by")), False, "together")
expect("blank object fails",
       mutated(lambda t: t["exits"][0].update(object="  ")), False, "object")
expect("non-dict row fails",
       mutated(lambda t: t["exits"].append("canoe")), False, "not an object")
expect("non-dict table fails", [1, 2], False, "not an object")
expect("None phrase_end_frame fails by name",
       mutated(lambda t: t["exits"][0].update(phrase_end_frame=None)), False, "phrase_end_frame")
expect("dropped exit row fails on exit_count",
       mutated(lambda t: t["exits"].pop()), False, "exit_count")
expect("invented exit row fails on exit_count",
       mutated(lambda t: t["exits"].append(
           {"object": "extra", "exit_start_frame": 9000,
            "phrase_words": "x", "phrase_end_frame": 8000})), False, "exit_count")

# Known-bad catalogue (worker_build self-probe): every mutant must fail,
# except label-only equivalents allowed by exact (shape, label) + reason:
# object/phrase/replacement names are labels; the claim is frame timing.
from known_bad_shapes import assert_all_fail
_LABEL_FIELDS = [("exits.0.object", "houseboat/speedboat models (U3-63)"),
                 ("exits.0.phrase_words", "the speedboat is faster."),
                 ("exits.1.object", "canoe/yacht (U3-12 shape)"),
                 ("exits.1.phrase_words", "place every word at a point on a plane."),
                 ("exits.1.replaced_by", "galleon")]
_allow = []
for _field, _val in _LABEL_FIELDS:
    _allow.append(("proof_not_content_bound", f"{_field} data mutated, proof untouched",
                   "label text; frames carry the claim"))
    for _variant in ("'FOO'", f"'{_val.upper()}'", f"' {_val} '", f"'{_val}+x'"):
        _allow.append(("enum_and_spelling", f"{_field} string -> {_variant}",
                       "label text, no vocabulary; frames carry the claim"))
_allow += [("one_side_only", "exits first of pair corrupted",
            "corrupts the object label string; timing still judged"),
           ("one_side_only", "exits second of pair corrupted",
            "corrupts the object label string; timing still judged")]
try:
    report = assert_all_fail(
        lambda t: check_exit_phrase(t)[0], REFERENCE,
        allow_surviving=_allow,
        # Not applicable, with reasons: duplicate_keep_last (no name-keyed
        # dict; duplicate rows tested directly), identity_swap (no
        # reference-by-name fields), boundary_and_span (no span pair;
        # boundary frames tested directly), timestamp_value (integer
        # frames), matrix_improper (no matrices), wrong_container (only
        # the exits list), extent_vs_origin (no geometry).
        allow_not_applicable=["duplicate_keep_last",
                              "identity_swap_count_preserving",
                              "boundary_and_span", "timestamp_value",
                              "matrix_improper", "wrong_container",
                              "extent_vs_origin"])
    print(f"PASS known-bad catalogue: {report}")
except Exception as exc:  # noqa: BLE001 - report, then fail the suite
    print(f"FAIL known-bad catalogue: {exc}")
    fails.append("catalogue")

print("ALL PASS" if not fails else f"FAILURES: {fails}")
sys.exit(1 if fails else 0)
