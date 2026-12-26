"""SYS-KNOWN-BAD-CATALOGUE proof.

1. Catalogue integrity: unique shape ids, one generator each, examples named.
2. Every generator produces mutants on a rich fixture, mutants differ from
   the base, and the base is never mutated.
3. A strict semantic check kills every mutant (assert_all_fail).
4. Each shape's mutant survives a naive check MODELLING the pre-fix hole
   at the labelled site. The naive checks are models written for this
   test, not the actual pre-fix reviewed code (round 1 claimed the
   latter; REV-SYS-KNOWN-BAD-CATALOGUE called it a tautology risk).
   The round-2 known-bads below do reproduce the actual round-1
   behaviours the reviewer measured: the silent 16-mutant cap and
   crashes ignored by assert_all_fail.
5. Round-2 known-bads: hole beyond the old cap (field f19), explicit
   cap reporting unprobed sites by name, always-crashing / always-
   failing checks, equivalent-mutant triage (allow_surviving by label
   + reason, stale allows refused), root-list and expected/actual
   generators, verdict spellings (shortcut (superseded), mixed
   summary, summary-only, orphan copy, unknown spelling) and
   _verdict_time refusing garbage/-1/0/inf/nan/bool by name.
6. Round-3 known-bads (REV-SYS-KNOWN-BAD-CATALOGUE-2): mutant labels
   unique per shape on dotted/spaced/quoted/int-vs-string key fixtures,
   so one allow_surviving can never cover a second mutant; malformed
   allow containers (allow_surviving / allow_unprobed /
   allow_not_applicable non-iterable, dict, bytes, unhashable or
   non-string entries) refuse by name as ValueError, never TypeError;
   mutations() mutants independent of the base and of each other for
   every generator (mutating a returned mutant corrupts neither).
7. Enumeration: every shortcut verdict finished 2026-12-25 05:00-12:30 EST
   in the live register, every spelling counted, maps to a catalogue
   class or is listed UNMAPPED with a reason; no stale map keys;
   unwindowed verdicts and orphan copies named; no problems.
"""
import copy
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import known_bad_shapes as kb

HERE = os.path.dirname(os.path.abspath(__file__))
FAILS = []


def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ((" " + detail) if detail else ""))
    if not cond:
        FAILS.append(name)


FIXTURE = {
    "lens": 35, "res": [1280, 720], "name": "unit2", "look": "Standard",
    "track": "TRACK_TO", "type": "review",
    "span": {"launch": 10, "land": 26}, "limit": 3, "count": 2,
    "gen": {"lens": 35, "res": [1280, 720]},
    "ref": {"lens": 35, "res": [1280, 720]},
    "channels": [{"name": "camera|lens", "value": 35},
                 {"name": "camera|sensor", "value": 36}],
    "members": [{"name": "sign", "scale": 1.041},
                {"name": "panel", "scale": 1.0}],
    "proof": {"verdict": "PASS",
              "required": [{"id": "a", "ok": True}, {"id": "b", "ok": True}],
              "worst_px": 0.01, "object_frames": 1000,
              "measured_alpha": [0.0, 0.5, 1.0]},
    "matrix": [[1, 0, 0], [0, 1, 0], [0, 0, 1]],
    "extent": {"origin": [0, 0], "head_px": 120, "offset": 5},
    "groups": {"assets": ["a", "b"], "sets": ["c"]},
    "reviews": ["OTHER"],
    "started_at": 1798210000, "finished_at": 1798210600,
    "not_evaluated": [], "tolerance_value": 1.0,
}


def _finite(node):
    if isinstance(node, float):
        return math.isfinite(node)
    if isinstance(node, dict):
        return all(_finite(v) for v in node.values())
    if isinstance(node, list):
        return all(_finite(v) for v in node)
    return True


def _integral(v):
    return isinstance(v, int) and not isinstance(v, bool)


def _is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def strict(x):
    """Semantic validator for the fixture: schema, types, both sides,
    uniqueness, proof contract, orthonormal matrix, exact declared values."""
    try:
        if not _finite(x):
            return False
        if set(x) != set(FIXTURE):
            return False
        if x["lens"] != 35 or isinstance(x["lens"], bool):
            return False
        if x["res"] != [1280, 720] or not all(_integral(v) for v in x["res"]):
            return False
        if (x["name"], x["look"], x["track"], x["type"]) != \
                ("unit2", "Standard", "TRACK_TO", "review"):
            return False
        if set(x["span"]) != {"launch", "land"}:
            return False
        if not (1 <= x["span"]["launch"] < x["span"]["land"] <= 2748):
            return False
        if (x["span"]["launch"], x["span"]["land"]) != (10, 26):
            return False
        if x["limit"] != 3 or not _integral(x["limit"]) or x["count"] != 2:
            return False
        if x["gen"] != x["ref"] or x["gen"] != {"lens": 35, "res": [1280, 720]}:
            return False
        for entries, key in ((x["channels"], "name"), (x["members"], "name"),
                             (x["proof"]["required"], "id")):
            names = [e[key] for e in entries]
            if len(names) != len(set(names)):
                return False
        if x["channels"] != FIXTURE["channels"]:
            return False
        if x["members"] != FIXTURE["members"]:
            return False
        p = x["proof"]
        if set(p) != set(FIXTURE["proof"]) or p["verdict"] != "PASS":
            return False
        if [r["id"] for r in p["required"]] != ["a", "b"] or \
                not all(r["ok"] is True for r in p["required"]) or \
                not all(set(r) == {"id", "ok"} for r in p["required"]):
            return False
        if p["worst_px"] != 0.01 or p["object_frames"] != 1000:
            return False
        if p["measured_alpha"] != [0.0, 0.5, 1.0]:
            return False
        m = x["matrix"]
        if len(m) != 3 or any(len(r) != 3 for r in m):
            return False
        if not all(_is_num(v) for r in m for v in r):
            return False
        cols = [[m[r][c] for r in range(3)] for c in range(3)]
        for c in cols:
            if abs(math.sqrt(sum(v * v for v in c)) - 1) > 1e-6:
                return False
        for i in range(3):
            for j in range(i + 1, 3):
                if abs(sum(cols[i][r] * cols[j][r] for r in range(3))) > 1e-6:
                    return False
        det = (m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
               - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
               + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]))
        if det <= 0:
            return False
        if x["extent"] != FIXTURE["extent"]:
            return False
        if x["groups"] != FIXTURE["groups"]:
            return False
        if x["reviews"] != ["OTHER"]:
            return False
        for t in (x["started_at"], x["finished_at"]):
            if not _integral(t) or not (946684800 <= t <= 4102444800):
                return False
        if x["started_at"] >= x["finished_at"]:
            return False
        if x["not_evaluated"] != [] or x["tolerance_value"] != 1.0:
            return False
        return True
    except Exception:
        return False


# naive checks embodying each pre-fix hole: (check, label substring that
# must survive it)
NAIVE = {
    "missing_vs_empty": (lambda x: x.get("lens", 35) == 35, "lens deleted"),
    "declared_evidence_skipped": (
        lambda x: x["proof"].get("verdict") == "PASS", "evidence deleted"),
    "duplicate_keep_last": (
        lambda x: {c["name"]: c["value"]
                   for c in x["channels"]}["camera|lens"] == 35,
        "channels duplicate wrong-first"),
    "bool_fraction_as_int": (
        lambda x: all(isinstance(v, (int, float)) and v > 0 for v in x["res"]),
        "res.0 int -> True"),
    "nonfinite_value": (
        lambda x: not (abs(x["lens"] - 35) > 1e-6), "lens -> nan"),
    "one_side_only": (lambda x: x["ref"]["lens"] == 35, "gen side deleted"),
    "proof_not_content_bound": (
        lambda x: x["proof"]["verdict"] == "PASS", "data mutated"),
    "enum_and_spelling": (
        lambda x: isinstance(x.get("look"), str) and x["look"] != "",
        "look string"),
    "set_equality_both_ways": (
        lambda x: all(k in x for k in ("lens", "res")), "extra entry invented"),
    "identity_swap_count_preserving": (
        lambda x: sorted(m["scale"] for m in x["members"]) == [1.0, 1.041],
        "members entries 0/1 swapped"),
    "boundary_and_span": (
        lambda x: isinstance(x["span"]["launch"], int), "span start -1"),
    "malformed_mixed_entries": (
        lambda x: any(isinstance(r, str) for r in x["reviews"]),
        "reviews malformed entries appended"),
    "timestamp_value": (
        lambda x: x.get("finished_at") is not None, "finished_at timestamp"),
    "matrix_improper": (
        lambda x: abs(sum(x["matrix"][i][i] for i in range(3)) - 3) < 0.6,
        "shear"),
    "tolerance_perturbation": (
        lambda x: abs(x["tolerance_value"] - 1.0) < 1e-3,
        "tolerance_value value x(1+0.0005)"),
    "wrong_container": (
        lambda x: sorted(sum(x["groups"].values(), [])) == ["a", "b", "c"],
        "groups entry 0 moved"),
    "extent_vs_origin": (
        lambda x: x["extent"]["origin"] == [0, 0], "extent.head_px"),
}


def main():
    check("shape ids unique", len(set(kb.SHAPE_IDS)) == len(kb.SHAPE_IDS))
    check("one generator per shape", tuple(kb.GENERATORS) == kb.SHAPE_IDS)
    check("every shape names examples",
          all(s.examples and s.rule for s in kb.SHAPES))
    check("naive table covers every shape", set(NAIVE) == set(kb.SHAPE_IDS))

    base = copy.deepcopy(FIXTURE)
    check("strict passes fixture", strict(base))
    report = kb.probe(strict, base)
    for sid, r in report.items():
        check("%s: mutants generated" % sid, r["mutants"] > 0,
              "n=%d" % r["mutants"])
        check("%s: strict kills every mutant" % sid, not r["passed_wrong"],
              "; ".join(r["passed_wrong"]))
    check("base never mutated", base == FIXTURE)
    try:
        kb.assert_all_fail(strict, base)
        check("assert_all_fail(strict) passes", True)
    except AssertionError as e:
        check("assert_all_fail(strict) passes", False, str(e))

    for sid, (naive, needle) in NAIVE.items():
        check("%s: naive passes base" % sid, bool(naive(copy.deepcopy(base))))
        survivors = [label for label, mutant in kb.GENERATORS[sid](base)
                     if needle in label and _safe(naive, mutant)]
        check("%s: labelled mutant survives naive hole" % sid,
              bool(survivors), needle)
    try:
        kb.assert_all_fail(lambda x: True, base)
        check("assert_all_fail(always-pass) raises", False)
    except AssertionError as e:
        check("assert_all_fail(always-pass) raises",
              "missing_vs_empty" in str(e))
    small = kb.probe(strict, {"a": 1})
    check("not-applicable shapes reported, not skipped",
          small["matrix_improper"]["not_applicable"]
          and small["duplicate_keep_last"]["not_applicable"])

    # -- round 2: no silent cap, crash = failure, equivalent triage ----
    def raises(name, fn, needle):
        try:
            fn()
            check(name, False, "no raise")
        except (AssertionError, ValueError) as e:
            check(name, needle in str(e), str(e)[:160])

    # every site probed: rich fixture counts exceed the old cap of 16,
    # and late sites (past the first keys) are generated and probed
    check("missing_vs_empty uncapped (>16 sites)",
          report["missing_vs_empty"]["sites"] > 16,
          str(report["missing_vs_empty"]["sites"]))
    check("missing_vs_empty probed == sites, none unprobed",
          report["missing_vs_empty"]["mutants"]
          == report["missing_vs_empty"]["sites"]
          and not report["missing_vs_empty"]["unprobed"])
    late = [label for label, _ in kb.GENERATORS["missing_vs_empty"](base)
            if label.startswith("finished_at")]
    check("late field sites generated", len(late) == 5, str(late))
    dup_labels = [label for sid in kb.SHAPE_IDS
                  for label, _ in kb.GENERATORS[sid](base)]
    per_shape = {sid: [label for label, _ in kb.GENERATORS[sid](base)]
                 for sid in kb.SHAPE_IDS}
    check("labels unique within each shape (allow-by-label is exact)",
          all(len(v) == len(set(v)) for v in per_shape.values()))

    # hole beyond the old cap: check ignores f19, the 20th field
    wide = {"f%02d" % i: 1 for i in range(20)}
    hole = lambda x: all(x.get("f%02d" % i) == 1 for i in range(19))
    check("hole-at-f19 check passes base", hole(copy.deepcopy(wide)))
    raises("hole beyond old cap raises, naming f19",
           lambda: kb.assert_all_fail(hole, wide,
                                      shapes=["missing_vs_empty"]),
           "f19 deleted")
    capped = kb.probe(hole, wide, shapes=["missing_vs_empty"],
                      max_per_shape=4)
    check("explicit cap reports unprobed sites by name",
          capped["missing_vs_empty"]["mutants"] == 4
          and any("f19" in u
                  for u in capped["missing_vs_empty"]["unprobed"]),
          str(capped["missing_vs_empty"]["unprobed"][:3]))
    raises("capped assert raises on unprobed sites",
           lambda: kb.assert_all_fail(lambda x: True, wide,
                                      shapes=["missing_vs_empty"],
                                      max_per_shape=4),
           "UNPROBED")
    # round-1 behaviour model: cap 16 + ignore crashes passed both
    def round1_assert(check_fn, base_in, shapes=None):
        rep = kb.probe(check_fn, base_in, shapes=shapes, max_per_shape=16)
        bad = [sid for sid, r in rep.items() if r["passed_wrong"]]
        if bad:
            raise AssertionError(bad)
        return rep  # crashed and unprobed ignored, as round 1 did
    try:
        round1_assert(hole, wide, ["missing_vs_empty"])
        check("round-1 model passes hole-at-f19 (known-bad reproduced)",
              True)
    except AssertionError:
        check("round-1 model passes hole-at-f19 (known-bad reproduced)",
              False)

    def crash(x):
        raise RuntimeError("boom")
    raises("always-crashing check raises (base crash named)",
           lambda: kb.assert_all_fail(crash, base), "CRASHES on the base")
    raises("always-failing check raises (base must pass)",
           lambda: kb.assert_all_fail(lambda x: False, base),
           "FAILS the base")
    def crash_on_mutant(x):
        if x.get("lens") != 35:
            raise KeyError("lens")
        return x == FIXTURE
    raises("crash on a mutant raises by name, never a pass",
           lambda: kb.assert_all_fail(crash_on_mutant, base,
                                      shapes=["missing_vs_empty"]),
           "CRASHED on mutants")
    try:
        round1_assert(crash, {"a": 1})
        check("round-1 model passes always-crashing (known-bad)", True)
    except AssertionError:
        check("round-1 model passes always-crashing (known-bad)", False)

    # equivalent-mutant triage: optional field, free text, limit inside
    opt_base = {"required": 1, "optional": 2, "note": "hi", "limit": 3}
    def opt_check(x):
        limit = x.get("limit")
        return x.get("required") == 1 and _integral(limit) and limit <= 3
    opt_shapes = ["missing_vs_empty", "enum_and_spelling",
                  "boundary_and_span"]
    survivors = [(sid, label) for sid, r in
                 kb.probe(opt_check, opt_base, opt_shapes).items()
                 for label in r["passed_wrong"]]
    check("equivalent mutants survive a correct check",
          len(survivors) >= 3, str(survivors))
    allows = {(sid, label): "equivalent: optional/free-text/inside bound"
              for sid, label in survivors}
    try:
        kb.assert_all_fail(opt_check, opt_base, shapes=opt_shapes,
                           allow_surviving=allows)
        check("allow_surviving by label+reason passes", True)
    except AssertionError as e:
        check("allow_surviving by label+reason passes", False, str(e))
    raises("allow_surviving without reason refused",
           lambda: kb.assert_all_fail(
               opt_check, opt_base, shapes=opt_shapes,
               allow_surviving={survivors[0]: "  "}), "has no reason")
    raises("stale allow_surviving (no such site) refused",
           lambda: kb.assert_all_fail(
               opt_check, opt_base, shapes=opt_shapes,
               allow_surviving={**allows,
                                ("missing_vs_empty", "nope deleted"):
                                "stale"}),
           "stale allow_surviving")
    killed = ("missing_vs_empty", "required deleted")
    raises("stale allow_surviving (mutant killed) refused",
           lambda: kb.assert_all_fail(
               opt_check, opt_base, shapes=opt_shapes,
               allow_surviving={**allows, killed: "stale"}),
           "stale allow_surviving")
    raises("stale allow_not_applicable refused",
           lambda: kb.assert_all_fail(strict, base,
                                      shapes=["missing_vs_empty"],
                                      allow_not_applicable=
                                      ["missing_vs_empty"]),
           "stale allow_not_applicable")
    raises("unknown shape refused by name",
           lambda: kb.probe(strict, base, shapes=["nope"]), "unknown shape")

    # root list + expected/actual generators
    root_list = [{"name": "a", "value": 1}, {"name": "b", "value": 2}]
    for sid in ("set_equality_both_ways", "malformed_mixed_entries",
                "duplicate_keep_last", "identity_swap_count_preserving",
                "one_side_only"):
        check("root list: %s generates mutants" % sid,
              len(kb.GENERATORS[sid](root_list)) > 0)
    ea = {"expected": {"lens": 35}, "actual": {"lens": 35}}
    ea_labels = [label for label, _ in kb.GENERATORS["one_side_only"](ea)]
    check("expected/actual both sides generated",
          any(l.startswith("expected") for l in ea_labels)
          and any(l.startswith("actual") for l in ea_labels),
          str(ea_labels))
    raises("one-side (expected-only) check caught on actual",
           lambda: kb.assert_all_fail(
               lambda x: x["expected"]["lens"] == 35, ea,
               shapes=["one_side_only"]), "actual")

    # verdict spellings + timestamp refusal
    check("verdict_class spellings",
          kb.verdict_class("shortcut") == "shortcut"
          and kb.verdict_class("shortcut (superseded)") == "shortcut"
          and kb.verdict_class("mixed: 1 right way, 1 shortcut") == "mixed"
          and kb.verdict_class("right way (REV-X)") == "right"
          and kb.verdict_class("pro") == "right"
          and kb.verdict_class("banana") is None
          and kb.verdict_class(42) is None)
    for bad in ("garbage", -1, 0, float("inf"), float("nan"), True, [1]):
        raises("_verdict_time refuses %r by name" % (bad,),
               lambda bad=bad: kb._verdict_time(
                   {"id": "REV-X", "finished_at": bad}), "REV-X")
    raises("_verdict_time garbage first field, no fall-through",
           lambda: kb._verdict_time({"id": "REV-X",
                                     "finished_at": "garbage",
                                     "finished": "2026-12-25T06:00:00-05:00"}),
           "REV-X")
    check("_verdict_time absent fields = None (unwindowed, named)",
          kb._verdict_time({"id": "REV-X"}) is None)
    synth = [
        {"id": "REV-A", "type": "review",
         "review_verdicts": {"A": "shortcut (superseded)"},
         "finished_at": "2026-12-25T06:00:00-05:00"},
        {"id": "REV-B", "type": "review", "method_verdict": "shortcut",
         "reviews": ["B", "C"],
         "finished_at": "2026-12-25T06:00:00-05:00"},
        {"id": "REV-D", "type": "review",
         "method_verdict": "mixed: 1 right way, 1 shortcut",
         "reviews": ["D", "E"],
         "review_verdicts": {"D": "right way", "E": "shortcut"},
         "finished_at": "2026-12-25T06:00:00-05:00"},
        {"id": "REV-F", "type": "review",
         "method_verdict": "mixed: 1 shortcut", "reviews": ["F"],
         "finished_at": "2026-12-25T06:00:00-05:00"},
        {"id": "G", "type": "build", "method_verdict": "shortcut"},
        {"id": "REV-H", "type": "review",
         "review_verdicts": {"H": "banana"},
         "finished_at": "2026-12-25T06:00:00-05:00"},
        {"id": "REV-I", "type": "review",
         "review_verdicts": {"I": "shortcut"}},
    ]
    cov = kb.verdict_coverage(synth)
    check("coverage counts every spelling in window",
          cov["targets"] == ["A", "B", "C", "E"], str(cov["targets"]))
    check("coverage names mixed-without-per-target + unknown spelling",
          any("REV-F" in p for p in cov["problems"])
          and any("banana" in p for p in cov["problems"]),
          str(cov["problems"]))
    check("coverage names orphan copy + unwindowed",
          cov["orphans"] == ["G"] and cov["unwindowed"] == ["I"],
          str(cov))
    cov2 = kb.verdict_coverage([
        {"id": "REV-J", "type": "review", "method_verdict": "shortcut",
         "reviews": ["J", 42],
         "finished_at": "2026-12-25T06:00:00-05:00"},
        {"id": "REV-K", "type": "review", "method_verdict": "right way",
         "reviews": ["K"], "review_verdicts": {"K": "shortcut"},
         "finished_at": "2026-12-25T06:00:00-05:00"}])
    check("coverage names malformed reviews + summary disagreement",
          any("malformed reviews" in p for p in cov2["problems"])
          and any("disagrees" in p for p in cov2["problems"]),
          str(cov2["problems"]))
    for bad_cap in (0, -1, True, "4", 2.5):
        raises("max_per_shape=%r refused" % (bad_cap,),
               lambda bad_cap=bad_cap: kb.probe(
                   strict, base, max_per_shape=bad_cap), "max_per_shape")

    # -- round 3: unique labels, malformed allows, independence -------
    # dotted key vs nested path: round 2 labelled both 'a.b set None'
    # and one allow for the optional dotted key covered the required
    # nested field too (reviewer's exact shape).
    dotted = {"a.b": "opt", "a": {"b": "req"}}
    d_labels = [label for label, _ in kb.GENERATORS["missing_vs_empty"](dotted)]
    check("dotted vs nested labels distinct",
          "'a.b' set None" in d_labels and "a.b set None" in d_labels
          and len(d_labels) == len(set(d_labels)), str(d_labels))
    raises("one allow cannot cover the second same-spelling mutant",
           lambda: kb.assert_all_fail(
               lambda x: True, dotted, shapes=["missing_vs_empty"],
               allow_surviving={("missing_vs_empty", "'a.b' set None"):
                                "optional dotted key"}),
           "; a.b set None")
    # label uniqueness enumeration over adversarial key spellings,
    # every shape: dotted, spaced, quoted, empty, int-vs-string,
    # bool/None/float/tuple keys, arrow keys (wrong_container labels),
    # and a key spelling the disambiguator itself.
    adversarial = [
        dotted,
        {"a b.c": 1, "a b": {"c": 2}, "a": {"b.c": 3}, "a b c": 4},
        {"": 1, "<root>": 2, "True": 3, "None": 4, "inf": 5, "0": 6,
         "x'y": 7, 'x"y': 8, "x|y": 9, "a\\.b": 10},
        {1: "int key", "1": "string key", None: "none key",
         1.5: "float key", "1.5": "string float", (1, 2): "tuple key"},
        {"a -> b": ["x"], "c": ["y"], "a": ["z"], "b -> c": ["w"]},
        {"k [site 2]": 1, "k": {"x": 2}},
        [{"name": "a.b", "value": 1}, {"name": "a", "value": 2}],
    ]
    for fi, fixture in enumerate(adversarial):
        for sid in kb.SHAPE_IDS:
            labels = [label for label, _ in kb.GENERATORS[sid](
                copy.deepcopy(fixture))]
            check("labels unique: fixture %d %s" % (fi, sid),
                  len(labels) == len(set(labels)),
                  str([l for l in labels if labels.count(l) > 1]))
    # malformed allow containers refuse by name (ValueError, not the
    # unnamed TypeError round 2 raised at the wired entry point)
    def refuses_named(name, fn, needle):
        try:
            fn()
            check(name, False, "no raise")
        except ValueError as e:
            check(name, needle in str(e), str(e)[:140])
        except Exception as e:
            check(name, False, "wrong exception %s: %s"
                  % (type(e).__name__, e))
    one = ["missing_vs_empty"]
    for bad in (123, 0, False, "", b"x", "missing_vs_empty|a deleted",
                [123], [(["s"], "l", "r")], [("missing_vs_empty", 123, "r")],
                [("missing_vs_empty", "l", 123)],
                [("missing_vs_empty", "l")],
                [{"shape": "missing_vs_empty", "label": "l"}],
                [{"shape": "missing_vs_empty", "label": "l",
                  "reason": "r", "extra": 1}],
                {"missing_vs_empty": "r"}, {(123, "l"): "r"},
                {("missing_vs_empty", "l", "x"): "r"}):
        refuses_named("allow_surviving=%r refused by name" % (bad,),
                      lambda bad=bad: kb.assert_all_fail(
                          lambda x: True, {"a": 1}, shapes=one,
                          allow_surviving=bad), "allow_surviving")
    for param in ("allow_unprobed", "allow_not_applicable"):
        for bad in (123, 0, False, b"x", {"missing_vs_empty": 1},
                    [123], [None], [["missing_vs_empty"]],
                    ["missing_vs_empty", "missing_vs_empty"]):
            refuses_named("%s=%r refused by name" % (param, bad),
                          lambda bad=bad, param=param: kb.assert_all_fail(
                              lambda x: True, {"a": 1}, shapes=one,
                              **{param: bad}), param)
    for bad in (123, 0, {"missing_vs_empty": 1}, [123], [["x"]],
                ["missing_vs_empty", "missing_vs_empty"], []):
        refuses_named("shapes=%r refused by name" % (bad,),
                      lambda bad=bad: kb.probe(lambda x: True, {"a": 1},
                                               shapes=bad), "shape")
    # legitimate allow spellings still work (tuple/set/generator/list)
    check("allow spellings accepted (empty containers)",
          kb.assert_all_fail(strict, base, shapes=one,
                             allow_surviving=[], allow_unprobed=(),
                             allow_not_applicable=set()) is not None)
    # mutant/base independence, every generator: deep-corrupt every
    # returned mutant; the base and sibling mutants must not move.
    def corrupt_deep(node):
        if isinstance(node, dict):
            for k in list(node):
                corrupt_deep(node[k])
                node[k] = "__corrupted__"
            node["__corrupted__"] = True
        elif isinstance(node, list):
            for v in node:
                corrupt_deep(v)
            node.append("__corrupted__")
    for sid in kb.SHAPE_IDS:
        mut_base = copy.deepcopy(FIXTURE)
        mutants = kb.mutations(mut_base, [sid])
        if len(mutants) > 1:
            sibling_before = copy.deepcopy(mutants[1][2])
            corrupt_deep(mutants[0][2])
            check("mutants independent of siblings: %s" % sid,
                  mutants[1][2] == sibling_before)
        for _sid, _label, mutant in mutants:
            corrupt_deep(mutant)
        check("mutants independent of base: %s" % sid,
              mut_base == FIXTURE)
    # reviewer's exact aliasing shape: duplicate_keep_last entry
    dup_base = {"channels": [{"name": "a", "value": 1}]}
    dup_mutant = kb.mutations(dup_base, ["duplicate_keep_last"])[0][2]
    dup_mutant["channels"][1]["value"] = 999
    check("duplicate mutant cannot corrupt base entry",
          dup_base == {"channels": [{"name": "a", "value": 1}]},
          str(dup_base))

    with open(os.path.join(HERE, "jobs.json")) as fh:
        jobs = json.load(fh)["jobs"]
    coverage = kb.verdict_coverage(jobs)
    live = coverage["targets"]
    check("live verdict enumeration has no problems (every spelling "
          "classified, every timestamp valid)",
          not coverage["problems"], "; ".join(coverage["problems"]))
    check("shortcut targets in window found", len(live) >= 40, str(len(live)))
    unmapped = [t for t in live if t not in kb.VERDICT_MAP
                and t not in kb.UNMAPPED]
    check("every in-window shortcut verdict mapped or listed unmapped",
          not unmapped, ", ".join(unmapped))
    stale = [t for t in list(kb.VERDICT_MAP) + list(kb.UNMAPPED)
              if t not in live]
    check("no stale map keys", not stale, ", ".join(stale))
    bad_shapes = [t for t, shapes in kb.VERDICT_MAP.items()
                  if not shapes or any(s not in kb.SHAPE_IDS for s in shapes)]
    check("map values are catalogue shapes", not bad_shapes,
          ", ".join(bad_shapes))
    check("unmapped carry reasons", all(kb.UNMAPPED.values()))
    # unwindowed shortcut verdicts are named, never silently dropped
    check("unwindowed shortcut verdicts named",
          set(coverage["unwindowed"]) <= set(kb.UNWINDOWED),
          ", ".join(sorted(set(coverage["unwindowed"])
                           - set(kb.UNWINDOWED))))
    check("orphan verdict copies named (count reported, not dropped)",
          isinstance(coverage["orphans"], list),
          "%d orphans" % len(coverage["orphans"]))

    print("ALL PASS" if not FAILS else "FAILURES: %s" % FAILS)
    return 1 if FAILS else 0


def _safe(fn, x):
    try:
        return bool(fn(x))
    except Exception:
        return False


if __name__ == "__main__":
    sys.exit(main())
