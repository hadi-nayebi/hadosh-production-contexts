"""Known-bad shape catalogue (SYS-KNOWN-BAD-CATALOGUE, Dec 25 2026).

Cause: 20+ shortcut verdicts on check code in one day, almost all the same
few hole shapes the builder never probed. Each round costs ~10 min on the
render path. Fix: mutation testing (seed a fault, the check must kill the
mutant -- DeMillo, Lipton & Sayward, 1978) with the fault shapes taken from
the day's own review_verdicts instead of invented per job.

Use before code-done (worker_build self-probe):

    from known_bad_shapes import probe, assert_all_fail
    report = probe(my_check, base_input)   # check(x) truthy = PASS
    assert_all_fail(my_check, base_input)  # raises naming surviving mutants

Every generator site is probed: there is no silent cap (round 1 capped at
16 mutants per shape, so a hole at the 20th field passed unreported --
REV-SYS-KNOWN-BAD-CATALOGUE). A caller may pass max_per_shape=N for a huge
input; the unprobed sites are then reported by name in the report, and
assert_all_fail raises on them unless allow_unprobed names the shape.
A mutant that still PASSes is a hole in the check, unless it is an
equivalent mutant (optional field deleted, free-text changed, a limit
moved inside its bound): allow it only by named (shape, label) + reason
via allow_surviving -- a stale allow (no such mutant, mutant actually
killed, empty reason) raises, so the triage cannot rot. A crashed mutant
is a FAILURE, never a pass: assert_all_fail raises naming it (an unnamed
crash is its own defect), and the base input itself must PASS first, so
an always-crashing or always-failing check cannot pass vacuously. A
shape with no mutant for this input is reported not_applicable -- name
it in the job evidence with the reason (allow_not_applicable), never
silently skip it; a stale not-applicable allow raises too. Reviewers
probe beyond this list; it is the floor, not the ceiling.

Mutant labels are UNIQUE per (shape, mutant): path parts are encoded
unambiguously (a plain identifier key stays plain; any other key is
repr-quoted, so {'a.b': ..} and {'a': {'b': ..}} label differently --
round 2 joined parts with '.' and one allow_surviving for the optional
dotted key silently covered the required nested field), and _finish
disambiguates any residual label collision by site number, so one
allow can never cover a second mutant. Malformed allow containers
(allow_surviving / allow_unprobed / allow_not_applicable of the wrong
shape, unhashable or non-string entries) refuse by name, never an
unnamed TypeError. Returned mutants are independent of the base and
of each other: mutating one cannot corrupt the base (round 2's
duplicate_keep_last mutant shared entry dicts with it).

Boundary: shapes from shortcut verdicts finished 2026-12-25 05:00-12:30 EST
(VERDICT_MAP / UNMAPPED below, enumerated mechanically in
test_known_bad_shapes.py against the live register). Out of scope: the kit
checks themselves, AST/dataflow spelling enumeration (listed UNMAPPED with
reasons), and verdicts after the cutoff -- run
`python3 known_bad_shapes.py --unmapped-live` to see what a catalogue
update owes. Generators mutate JSON-like inputs (dict/list/str/num/bool/
None) and never mutate the base.
"""
import copy
import datetime
import math
import re
from collections import namedtuple

Shape = namedtuple("Shape", "id title rule examples")

SHAPES = (
    Shape("missing_vs_empty", "Missing vs empty",
          "A declared field that is absent, None, [] , {} or '' fails by "
          "name; no default fallback, no fewer checks.",
          ("U2-SELFTEST-GEN", "U2-BUILDER-VERIFY-GEN", "GATE-U2-GEN")),
    Shape("declared_evidence_skipped", "Declared evidence silently skipped",
          "Evidence the check claims to read (proof/measured/required/"
          "frames) deleted, emptied or truncated to one row fails by name.",
          ("GATE-U2-GEN", "INV-U2-RECHECK", "U2-BUILDER-STATIC-PLACE")),
    Shape("duplicate_keep_last", "Duplicate names, dict keeps last",
          "A duplicated named entry (wrong copy first or last) fails by "
          "name; a name-map must not silently drop a copy.",
          ("U2-COMPARE-CAMERA-FILTER-2", "SYS-GEN-LAYER-PREFLIGHT-3")),
    Shape("bool_fraction_as_int", "Bool/fraction accepted as int",
          "True is not 1 and 1280.5 is not a pixel count: integral fields "
          "refuse bool and non-integral numbers by name.",
          ("U2-COMPARE-CAMERA-FILTER", "U2-COMPARE-CAMERA-FILTER-2",
           "SYS-FOCUS-ADVANCE")),
    Shape("nonfinite_value", "NaN/inf fails open",
          "abs(nan - want) > tol is False: every numeric bound checks "
          "math.isfinite and refuses bool, by name.",
          ("U2-COMPARE-DUP-INSTANCE", "U2-FADE-DRIVER-INVALID",
           "SYS-REVIEW-TIMESTAMP-WINDOW")),
    Shape("one_side_only", "Only one side judged",
          "Paired inputs (GEN vs reference, predicate vs consumer, field "
          "precedence) are judged on BOTH sides; no fallback to the other "
          "side's value when one side is missing or wrong.",
          ("U2-COMPARE-CAMERA-FILTER", "U2-COMPARE-SET-INSTANCE",
           "U2-COMPARE-DUP-INSTANCE")),
    Shape("proof_not_content_bound", "Proof not bound to its evidence",
          "Mutating a data cell while leaving the proof/verdict untouched "
          "fails: the proof carries a content hash or the check recomputes; "
          "truncated rows and absurd stats fail the proof contract.",
          ("GATE-U2-GEN", "U-PREVIEW-MODE", "U-PREVIEW-MODE-2")),
    Shape("enum_and_spelling", "Enum values and alternate spellings",
          "Enum fields validate VALUES against the vocabulary ('FOO', case "
          "and padding variants, composites refuse); a renamed/typo'd "
          "declaration key is detected as unconsumed, not ignored.",
          ("SYS-GEN-LAYER-PREFLIGHT-2", "SYS-VIDEO-CLAIM-GATE",
           "SYS-REDO-CHAIN-CAP", "SYS-FOCUS-ADVANCE")),
    Shape("set_equality_both_ways", "Completeness is set equality both ways",
          "Deleting a whole container, dropping one entry, or inventing an "
          "extra container/entry all fail; iterating what is present "
          "proves nothing about what is missing.",
          ("U2-SPEC-2", "INV-U2-RECHECK-3", "GATE-U2-GEN")),
    Shape("identity_swap_count_preserving", "Identity, not aggregate counts",
          "Swapping two entries' values, renaming one entry onto another, "
          "or pointing a reference at a nonexistent name fails even though "
          "every count still matches.",
          ("INV-U2-RECHECK", "INV-U2-2", "SYS-REDO-CHAIN-REVIEW-TYPE")),
    Shape("boundary_and_span", "Boundaries and spans",
          "Probe N-1/N/N+1 at every cap, and spans at negative/zero/huge, "
          "end<=start, and shifted far outside the window (+500); a span "
          "is bounded, not only typed.",
          ("U2-COMPARE-FLIGHT-SUBTREE", "INV-U2-RECHECK-4", "U2-SPEC")),
    Shape("malformed_mixed_entries", "Malformed entries in a list",
          "['OTHER', 42, None] and padded ' OTHER ' refuse: malformed "
          "entries are named problems, never dropped to make the rest fit.",
          ("SYS-REDO-CHAIN-REVIEW-TYPE", "U2-FADE-DRIVER-INVALID")),
    Shape("timestamp_value", "Timestamp values, not presence",
          "Epoch fields refuse -1/0/inf/nan/bool/garbage, with the same "
          "field precedence as the consumer; an unwindowable verdict is "
          "named, never silently dropped.",
          ("SYS-REVIEW-TIMESTAMP-WINDOW", "SYS-BUILDER-SELFPROBE")),
    Shape("matrix_improper", "Reflection, shear, anisotropic squash",
          "A matrix/pose assert proves orthonormal + det>0 and per-axis "
          "norms: reflection per axis, shear and diag(0.5,1,1) squash fail, "
          "not only rotations and non-finite values.",
          ("U2-VERIFY-CAM-ROT", "U2-COMPARE-SET-INSTANCE")),
    Shape("tolerance_perturbation", "Perturb near the tolerance boundary",
          "A factor wrong by 5e-4 relative must fail a gate protecting a "
          "2e-5 verify: perturb values just inside a loose tolerance, "
          "not only x1.1.",
          ("U2-BUILDER-LABEL-PLACE", "U2-BUILDER-STATIC-PLACE")),
    Shape("wrong_container", "Right name, wrong container",
          "An entry moved or duplicated into a sibling container/library "
          "fails: existence somewhere is not membership where consumed.",
          ("SYS-DRYRUN-CENSUS", "SYS-DRYRUN-CENSUS-2",
           "U2-COMPARE-FLIGHT-SUBTREE")),
    Shape("extent_vs_origin", "Measure the element, not the origin",
          "Shrinking the extent/head/offset while the origin stays exact "
          "fails; companions stay rigid (offset = rest x grow).",
          ("U2-FLIGHT-APEX", "U2-FLIGHT-APEX-2")),
)
SHAPE_IDS = tuple(s.id for s in SHAPES)
# No site cap: every generator site is probed (REV-SYS-KNOWN-BAD-
# CATALOGUE). probe(max_per_shape=N) is the only cap, and it reports
# every unprobed site by name.


# -- generic JSON-like walking ---------------------------------------------
def _walk(node, path=()):
    yield path, node
    if isinstance(node, dict):
        for k, v in node.items():
            yield from _walk(v, path + (k,))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from _walk(v, path + (i,))


def _set(base, path, value):
    if not path:  # root replacement (root-list / root-dict inputs)
        return copy.deepcopy(value)
    out = copy.deepcopy(base)
    node = out
    for p in path[:-1]:
        node = node[p]
    # deepcopy the value too: generators build values from base slices
    # ([bad] + node, node[:1], v2 + [entry]), and inserting one as-is
    # shares entry dicts with the base, so mutating the returned
    # mutant would corrupt the base (REV-SYS-KNOWN-BAD-CATALOGUE-2).
    node[path[-1]] = copy.deepcopy(value)
    return out


def _del(base, path):
    out = copy.deepcopy(base)
    node = out
    for p in path[:-1]:
        node = node[p]
    del node[path[-1]]
    return out


def _path_part(part):
    """One path element, encoded so distinct paths label distinctly.

    A plain identifier string stays plain (labels stay readable and
    stable: 'proof.worst_px'); every other string is repr-quoted
    ('a.b', 'a b', '0', ''), an int index stays bare digits (res.0 --
    the string key '0' is quoted, so they cannot collide), and any
    other key type (bool/None/float/tuple) is repr'd, with the string
    spellings 'True'/'False'/'None'/'inf'/'nan' quoted so they cannot
    collide with the values they spell.
    """
    if isinstance(part, str):
        if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_-]*", part) and part not in (
                "True", "False", "None", "inf", "nan"):
            return part
        return repr(part)
    if isinstance(part, int) and not isinstance(part, bool):
        return str(part)
    return repr(part)


def _label(path, what):
    return "%s %s" % (".".join(_path_part(p) for p in path) or "<root>",
                      what)


def _fingerprint(node):
    """Hashable canonical form of a JSON-like value (nan/inf/bool safe),
    so dedupe stays linear when every site is probed, uncapped."""
    if isinstance(node, dict):
        return ("dict", tuple(sorted(
            ((_fingerprint(k), _fingerprint(v)) for k, v in node.items()),
            key=repr)))
    if isinstance(node, list):
        return ("list", tuple(_fingerprint(v) for v in node))
    if isinstance(node, bool):
        return ("bool", node)
    if isinstance(node, float):
        if math.isnan(node):
            return ("float", "nan")
        if math.isinf(node):
            return ("float", "inf" if node > 0 else "-inf")
        return ("float", node)
    return (type(node).__name__, node)


def _finish(base, mutants):
    """Dedupe identical mutants (first label wins), drop no-ops, and
    make labels UNIQUE: a distinct mutant whose label collides with an
    earlier one gets a ' [site N]' suffix, so an allow_surviving keyed
    by (shape, label) can never cover a second mutant, whatever the
    input keys spell. NO cap: every site a generator enumerates is
    returned and probed."""
    seen = {_fingerprint(base)}
    used = set()
    out = []
    for label, m in mutants:
        fp = _fingerprint(m)
        if fp in seen:
            continue
        seen.add(fp)
        unique, n = label, 2
        while unique in used:
            unique = "%s [site %d]" % (label, n)
            n += 1
        used.add(unique)
        out.append((unique, m))
    return out


def _is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


# -- generators: base -> [(label, mutated)] ---------------------------------
def _g_missing_vs_empty(base):
    out = []
    for path, node in _walk(base):
        if isinstance(node, dict):
            for k in node:
                out.append((_label(path + (k,), "deleted"), _del(base, path + (k,))))
                for empty in (None, [], {}, ""):
                    out.append((_label(path + (k,), "set %r" % (empty,)),
                                _set(base, path + (k,), empty)))
    return _finish(base, out)


_EVIDENCE_WORDS = ("proof", "evidence", "measured", "required", "frames",
                   "alpha", "rows", "entries", "items", "channels")


def _g_declared_evidence_skipped(base):
    out = []
    for path, node in _walk(base):
        key = str(path[-1]).lower() if path else ""
        if any(w in key for w in _EVIDENCE_WORDS):
            out.append((_label(path, "evidence deleted"), _del(base, path)))
            if isinstance(node, list) and len(node) > 1:
                out.append((_label(path, "evidence truncated to 1"),
                            _set(base, path, node[:1])))
                out.append((_label(path, "evidence emptied"),
                            _set(base, path, [])))
            if isinstance(node, dict) and node:
                out.append((_label(path, "evidence emptied"),
                            _set(base, path, {})))
                if len(node) > 1:
                    first = next(iter(node))
                    out.append((_label(path, "evidence truncated to 1"),
                                _set(base, path, {first: node[first]})))
    return _finish(base, out)


def _named_lists(base):
    for path, node in _walk(base):
        if (isinstance(node, list) and len(node) >= 1
                and all(isinstance(e, dict) for e in node)
                and any(("name" in e or "id" in e) for e in node)):
            yield path, node


def _corrupt(entry):
    bad = copy.deepcopy(entry)
    for k, v in bad.items():
        if k in ("name", "id"):
            continue
        if _is_num(v):
            bad[k] = v + 999
        elif isinstance(v, bool):
            bad[k] = not v
        elif isinstance(v, str):
            bad[k] = v + "-WRONG"
        else:
            bad[k] = None
        return bad
    bad["value"] = 999
    return bad


def _g_duplicate_keep_last(base):
    out = []
    for path, node in _named_lists(base):
        for i, entry in enumerate(node):  # every entry, not only [0]
            bad = _corrupt(entry)
            out.append((_label(path, "duplicate wrong-first entry %d" % i),
                        _set(base, path, [bad] + node)))
            out.append((_label(path, "duplicate wrong-last entry %d" % i),
                        _set(base, path, node + [bad])))
    return _finish(base, out)


def _g_bool_fraction_as_int(base):
    out = []
    for path, node in _walk(base):
        if isinstance(node, int) and not isinstance(node, bool):
            out.append((_label(path, "int -> True"), _set(base, path, True)))
            out.append((_label(path, "int -> +0.5"),
                        _set(base, path, node + 0.5)))
    return _finish(base, out)


def _g_nonfinite_value(base):
    out = []
    for path, node in _walk(base):
        if _is_num(node):
            for bad in (float("nan"), float("inf"), float("-inf")):
                out.append((_label(path, "-> %r" % bad), _set(base, path, bad)))
    return _finish(base, out)


_PAIR_WORDS = (("gen", "ref"), ("new", "old"), ("a", "b"), ("left", "right"),
               ("first", "second"), ("candidate", "reference"),
               ("expected", "actual"), ("want", "got"),
               ("declared", "measured"), ("before", "after"),
               ("source", "target"), ("spec", "dump"))


def _g_one_side_only(base):
    out = []
    for path, node in _walk(base):
        if isinstance(node, dict):
            for x, y in _PAIR_WORDS:
                if x in node and y in node:
                    for side in (x, y):
                        out.append((_label(path + (side,), "side deleted"),
                                    _del(base, path + (side,))))
                        # every leaf of the side, not only direct children
                        for sub, v in _walk(node[side]):
                            if sub and _is_num(v):
                                out.append((_label(path + (side,) + sub,
                                                    "side value wrong"),
                                            _set(base, path + (side,) + sub,
                                                 v + 999)))
                            elif sub and isinstance(v, str):
                                out.append((_label(path + (side,) + sub,
                                                    "side value wrong"),
                                            _set(base, path + (side,) + sub,
                                                 v + "-WRONG")))
                        if _is_num(node[side]):
                            out.append((_label(path + (side,),
                                                "side value wrong"),
                                        _set(base, path + (side,),
                                             node[side] + 999)))
        if isinstance(node, list) and len(node) == 2:
            for i in (0, 1):  # both elements, root pair included
                bad = list(node)
                bad[i] = _corrupt(node[i]) if isinstance(node[i], dict) \
                    else None
                out.append((_label(path, "%s of pair corrupted"
                                    % ("first" if i == 0 else "second")),
                            _set(base, path, bad)))
    return _finish(base, out)


def _g_proof_not_content_bound(base):
    out = []
    # mutate a data leaf, leave every verdict/proof field untouched
    for path, node in _walk(base):
        key = str(path[-1]).lower() if path else ""
        if _is_num(node) and path and not any(
                w in key for w in ("proof", "verdict", "worst", "count")):
            out.append((_label(path, "data mutated, proof untouched"),
                        _set(base, path, node + 0.5)))
        if isinstance(node, str) and path and not any(
                w in key for w in ("proof", "verdict")):
            out.append((_label(path, "data mutated, proof untouched"),
                        _set(base, path, node + "-MUTATED")))
    for path, node in _walk(base):
        key = str(path[-1]).lower() if path else ""
        if "worst" in key and _is_num(node):
            out.append((_label(path, "absurd stat 99"), _set(base, path, 99)))
        if key in ("object_frames", "count", "total") and _is_num(node):
            out.append((_label(path, "stat zeroed"), _set(base, path, 0)))
    return _finish(base, out)


def _g_enum_and_spelling(base):
    values, renames = [], []
    for path, node in _walk(base):
        if isinstance(node, str) and path:
            for bad in ("FOO", node.upper(), " %s " % node, node + "+x"):
                values.append((_label(path, "string -> %r" % bad),
                               _set(base, path, bad)))
            if node and node[-1].isdigit():  # non-ASCII digit suffix
                values.append((_label(path, "non-ASCII digit suffix"),
                               _set(base, path, node[:-1] + "٢")))
        if isinstance(node, dict):
            for k in list(node):
                if isinstance(k, str):
                    renamed = copy.deepcopy(node)
                    renamed[k + "_typo"] = renamed.pop(k)
                    renames.append((_label(path + (k,), "key renamed (typo)"),
                                    _set(base, path, renamed) if path
                                    else renamed))
    return _finish(base, values + renames)


def _g_set_equality_both_ways(base):
    out = []
    for path, node in _walk(base):
        if isinstance(node, dict):
            extra = copy.deepcopy(node)
            extra["__invented__"] = {"name": "__invented__", "value": 1}
            out.append((_label(path, "extra entry invented"),
                        _set(base, path, extra)))
            for k in node:
                out.append((_label(path + (k,), "container/entry deleted"),
                            _del(base, path + (k,))))
        if isinstance(node, list):  # root list and empty list included
            for i in range(len(node)):  # every entry dropped in turn
                out.append((_label(path, "entry %d dropped" % i),
                            _set(base, path, node[:i] + node[i + 1:])))
            invented = {"name": "__invented__"} \
                if node and isinstance(node[0], dict) else "__invented__"
            out.append((_label(path, "extra entry invented"),
                        _set(base, path, node + [invented])))
    return _finish(base, out)


def _g_identity_swap_count_preserving(base):
    out = []
    for path, node in _named_lists(base):
        for i in range(len(node)):  # every pair, not only the first two
            for j in range(i + 1, len(node)):
                swapped = copy.deepcopy(node)
                swapped[i], swapped[j] = swapped[j], swapped[i]
                out.append((_label(path, "entries %d/%d swapped" % (i, j)),
                            _set(base, path, swapped)))
                renamed = copy.deepcopy(node)
                key = "name" if "name" in renamed[i] else "id"
                renamed[i][key] = renamed[j].get(key)
                out.append((_label(path, "entry %d renamed onto %d" % (i, j)),
                            _set(base, path, renamed)))
    for path, node in _walk(base):  # dangling reference, every position
        if isinstance(node, list) and node and all(
                isinstance(e, str) for e in node):
            for i in range(len(node)):
                out.append((_label(path, "reference %d -> NOPE" % i),
                            _set(base, path,
                                 node[:i] + ["NOPE"] + node[i + 1:])))
    return _finish(base, out)


_SPAN_PAIRS = (("launch", "land"), ("start", "end"), ("first", "last"),
               ("begin", "finish"), ("from", "to"))
_LIMIT_WORDS = ("limit", "cap", "max", "budget")


def _g_boundary_and_span(base):
    out = []
    for path, node in _walk(base):
        if isinstance(node, dict):
            for a, b in _SPAN_PAIRS:
                if a in node and b in node and _is_num(node[a]) and _is_num(node[b]):
                    for label, val in (("span start -1", -1), ("span start 0", 0),
                                       ("span end huge", 99999),
                                       ("span end<=start", node[a]),
                                       ("span start shifted +500",
                                        node[a] + 500),
                                       ("span end shifted +500",
                                        node[b] + 500)):
                        key = a if "start" in label else b
                        out.append((_label(path + (key,), label),
                                    _set(base, path + (key,), val)))
        key = str(path[-1]).lower() if path else ""
        if _is_num(node) and any(w in key for w in _LIMIT_WORDS):
            for delta in (-1, 1):
                out.append((_label(path, "limit %+d" % delta),
                            _set(base, path, node + delta)))
    return _finish(base, out)


def _g_malformed_mixed_entries(base):
    out = []
    for path, node in _walk(base):  # root list included
        if isinstance(node, list) and node:
            out.append((_label(path, "malformed entries appended"),
                        _set(base, path, node + [42, None])))
            for i, entry in enumerate(node):
                if isinstance(entry, str):
                    out.append((_label(path, "padded string entry %d" % i),
                                _set(base, path, node[:i]
                                     + [" %s " % entry] + node[i + 1:])))
            out.append((_label(path, "list -> dict"),
                        _set(base, path, {"0": node[0]})))
    return _finish(base, out)


_TIME_WORDS = ("finished_at", "started_at", "closed_at", "timestamp",
               "epoch", "_at", "time")


def _g_timestamp_value(base):
    out = []
    for path, node in _walk(base):
        key = str(path[-1]).lower() if path else ""
        if path and any(w in key for w in _TIME_WORDS):
            for bad in (-1, 0, float("inf"), float("nan"), True, "garbage"):
                out.append((_label(path, "timestamp -> %r" % (bad,)),
                            _set(base, path, bad)))
    return _finish(base, out)


def _is_matrix(node):
    return (isinstance(node, list) and len(node) in (3, 4) and all(
        isinstance(r, list) and len(r) == len(node)
        and all(_is_num(v) for v in r) for r in node))


def _g_matrix_improper(base):
    out = []
    for path, node in _walk(base):
        if _is_matrix(node):
            n = len(node)
            for axis in range(3):
                refl = copy.deepcopy(node)
                for r in range(n):
                    refl[r][axis] = -refl[r][axis]
                out.append((_label(path, "reflection axis %d" % axis),
                            _set(base, path, refl)))
                squash = copy.deepcopy(node)
                for r in range(n):
                    squash[r][axis] *= 0.5
                out.append((_label(path, "squash axis %d" % axis),
                            _set(base, path, squash)))
            for r in range(n):  # shear at every off-diagonal
                for c in range(n):
                    if r != c:
                        shear = copy.deepcopy(node)
                        shear[r][c] += 0.5
                        out.append((_label(path, "shear %d%d" % (r, c)),
                                    _set(base, path, shear)))
    return _finish(base, out)


def _g_tolerance_perturbation(base):
    out = []
    sites = [(p, n) for p, n in _walk(base) if _is_num(n) and n != 0]
    sites.sort(key=lambda pn: not any(
        w in str(pn[0][-1] if pn[0] else "").lower()
        for w in ("tolerance", "factor", "scale")))
    for path, node in sites:
        if _is_num(node) and node != 0:
            for rel in (5e-4, 4e-3):
                out.append((_label(path, "value x(1+%g)" % rel),
                            _set(base, path, node * (1 + rel))))
    return _finish(base, out)


def _g_wrong_container(base):
    out = []
    for path, node in _walk(base):
        if isinstance(node, dict):
            lists = [(k, v) for k, v in node.items()
                     if isinstance(v, list) and v]
            for k1, v1 in lists:  # every ordered pair, every entry
                for k2, v2 in lists:
                    if k1 == k2:
                        continue
                    for i, entry in enumerate(v1):
                        moved = copy.deepcopy(node)
                        moved[k2] = v2 + [entry]
                        moved[k1] = v1[:i] + v1[i + 1:]
                        out.append((_label(
                            path, "entry %d moved %r -> %r" % (i, k1, k2)),
                            _set(base, path, moved)))
                        dup = copy.deepcopy(node)
                        dup[k2] = v2 + [entry]
                        out.append((_label(
                            path, "entry %d duplicated %r -> %r"
                            % (i, k1, k2)),
                            _set(base, path, dup)))
    return _finish(base, out)


_EXTENT_WORDS = ("extent", "head", "top", "offset", "height", "radius",
                 "size", "scale")


def _g_extent_vs_origin(base):
    out = []
    for path, node in _walk(base):
        key = str(path[-1]).lower() if path else ""
        if _is_num(node) and path and any(w in key for w in _EXTENT_WORDS):
            out.append((_label(path, "extent halved, origin exact"),
                        _set(base, path, node * 0.5)))
            out.append((_label(path, "extent zeroed, origin exact"),
                        _set(base, path, 0)))
    return _finish(base, out)


GENERATORS = {
    "missing_vs_empty": _g_missing_vs_empty,
    "declared_evidence_skipped": _g_declared_evidence_skipped,
    "duplicate_keep_last": _g_duplicate_keep_last,
    "bool_fraction_as_int": _g_bool_fraction_as_int,
    "nonfinite_value": _g_nonfinite_value,
    "one_side_only": _g_one_side_only,
    "proof_not_content_bound": _g_proof_not_content_bound,
    "enum_and_spelling": _g_enum_and_spelling,
    "set_equality_both_ways": _g_set_equality_both_ways,
    "identity_swap_count_preserving": _g_identity_swap_count_preserving,
    "boundary_and_span": _g_boundary_and_span,
    "malformed_mixed_entries": _g_malformed_mixed_entries,
    "timestamp_value": _g_timestamp_value,
    "matrix_improper": _g_matrix_improper,
    "tolerance_perturbation": _g_tolerance_perturbation,
    "wrong_container": _g_wrong_container,
    "extent_vs_origin": _g_extent_vs_origin,
}
assert tuple(GENERATORS) == SHAPE_IDS, "every shape has exactly one generator"


def _shape_list(shapes):
    """Validated shape ids: unknown or malformed names refuse by name,
    never KeyError/TypeError (shapes=123, shapes=[['x']] crashed
    unnamed in round 2 -- the malformed-entries shape at the wired
    entry point)."""
    if shapes is None:
        return list(SHAPE_IDS)
    if isinstance(shapes, str):
        shapes = [shapes]
    elif isinstance(shapes, (dict, bytes)) or not hasattr(shapes, "__iter__"):
        raise ValueError("known-bad catalogue: shapes must be a shape id "
                         "or a list of shape ids, got %r" % (shapes,))
    out = []
    for sid in shapes:
        if not isinstance(sid, str) or sid not in GENERATORS:
            raise ValueError("known-bad catalogue: unknown shape %r "
                             "(known: %s)" % (sid, ", ".join(SHAPE_IDS)))
        if sid in out:
            raise ValueError("known-bad catalogue: shape %s named twice"
                             % sid)
        out.append(sid)
    if not out:
        raise ValueError("known-bad catalogue: no shapes named -- an empty "
                         "probe proves nothing")
    return out


def _allow_shape_set(value, name):
    """Normalise allow_not_applicable / allow_unprobed to a set of
    shape ids, refusing malformed containers by name: a non-iterable
    (123), a dict, bytes, or a non-string/unhashable entry is a named
    ValueError, never an unnamed TypeError."""
    if value is None:
        return set()
    if isinstance(value, str):
        value = [value]
    elif isinstance(value, (dict, bytes)) or not hasattr(value, "__iter__"):
        raise ValueError("known-bad catalogue: %s must be a shape id or "
                         "a list of shape ids, got %r" % (name, value))
    out = set()
    for sid in value:
        if not isinstance(sid, str):
            raise ValueError("known-bad catalogue: %s entry %r is not a "
                             "shape id" % (name, sid))
        if sid in out:
            raise ValueError("known-bad catalogue: %s names shape %s "
                             "twice" % (name, sid))
        out.add(sid)
    return out


def mutations(base, shapes=None, max_per_shape=None):
    """[(shape_id, label, mutated)] for the named shapes (default: all).

    Uncapped by default: every generator site. max_per_shape truncates
    per shape; probe() reports the unprobed sites by name.
    """
    if max_per_shape is not None and (
            not isinstance(max_per_shape, int)
            or isinstance(max_per_shape, bool) or max_per_shape < 1):
        raise ValueError("known-bad catalogue: max_per_shape must be a "
                         "positive int or None, got %r" % (max_per_shape,))
    out = []
    for sid in _shape_list(shapes):
        mutants = GENERATORS[sid](base)
        if max_per_shape is not None:
            mutants = mutants[:max_per_shape]
        for label, mutant in mutants:
            out.append((sid, label, mutant))
    return out


def probe(check, base, shapes=None, max_per_shape=None):
    """Run check(mutant) over every mutant. Truthy = PASS (mutant survived).

    Returns {shape_id: {"mutants": probed, "sites": total generated,
    "passed_wrong": [labels], "crashed": [labels],
    "crashed_detail": {label: "Type: message"}, "unprobed": [labels],
    "not_applicable": bool}}. Uncapped unless max_per_shape is given, in
    which case every unprobed site is named in "unprobed" -- never a
    silent truncation. A crash is recorded with its exception; whether
    it fails the probe is assert_all_fail's call (it does).
    """
    if max_per_shape is not None and (
            not isinstance(max_per_shape, int)
            or isinstance(max_per_shape, bool) or max_per_shape < 1):
        raise ValueError("known-bad catalogue: max_per_shape must be a "
                         "positive int or None, got %r" % (max_per_shape,))
    report = {}
    for sid in _shape_list(shapes):
        mutants = GENERATORS[sid](base)
        probed = mutants if max_per_shape is None \
            else mutants[:max_per_shape]
        unprobed = [label for label, _ in mutants[len(probed):]]
        passed, crashed, detail = [], [], {}
        for label, mutant in probed:
            try:
                if check(copy.deepcopy(mutant)):
                    passed.append(label)
            except Exception as exc:  # crash = named failure downstream
                crashed.append(label)
                detail[label] = "%s: %s" % (type(exc).__name__, exc)
        report[sid] = {"mutants": len(probed), "sites": len(mutants),
                       "passed_wrong": passed, "crashed": crashed,
                       "crashed_detail": detail, "unprobed": unprobed,
                       "not_applicable": not mutants}
    return report


def _allow_surviving_map(allow_surviving):
    """Normalise allow_surviving to {(shape, label): reason}, refusing
    malformed entries and empty reasons by name. Accepted spellings:
    {(shape, label): reason}, {"shape|label": reason},
    [(shape, label, reason)], [{"shape":..,"label":..,"reason":..}]."""
    out = {}
    if allow_surviving is None:
        return out
    if isinstance(allow_surviving, (str, bytes)) or not hasattr(
            allow_surviving, "__iter__"):
        raise ValueError(
            "known-bad catalogue: allow_surviving must be a dict or a "
            "list of (shape, label, reason) entries, got %r"
            % (allow_surviving,))
    items = []
    if isinstance(allow_surviving, dict):
        for key, reason in allow_surviving.items():
            if isinstance(key, tuple) and len(key) == 2:
                items.append((key[0], key[1], reason))
            elif isinstance(key, str) and "|" in key:
                shape, label = key.split("|", 1)
                items.append((shape.strip(), label.strip(), reason))
            else:
                raise ValueError(
                    "known-bad catalogue: allow_surviving key %r is not "
                    "(shape, label) or 'shape|label'" % (key,))
    else:
        for entry in allow_surviving:
            if isinstance(entry, dict):
                if set(entry) != {"shape", "label", "reason"}:
                    raise ValueError(
                        "known-bad catalogue: allow_surviving entry %r "
                        "must carry exactly shape/label/reason" % (entry,))
                items.append((entry.get("shape"), entry.get("label"),
                              entry.get("reason")))
            elif isinstance(entry, (tuple, list)) and len(entry) == 3:
                items.append(tuple(entry))
            else:
                raise ValueError(
                    "known-bad catalogue: allow_surviving entry %r is not "
                    "(shape, label, reason)" % (entry,))
    for shape, label, reason in items:
        if not isinstance(shape, str) or shape not in GENERATORS:
            raise ValueError("known-bad catalogue: allow_surviving names "
                             "unknown shape %r" % (shape,))
        if not isinstance(label, str) or not label:
            raise ValueError("known-bad catalogue: allow_surviving for %s "
                             "has no label" % shape)
        if not isinstance(reason, str) or not reason.strip():
            raise ValueError("known-bad catalogue: allow_surviving %s|%s "
                             "has no reason -- an equivalent mutant is "
                             "allowed by name + reason, never bare"
                             % (shape, label))
        if (shape, label) in out:
            raise ValueError("known-bad catalogue: allow_surviving %s|%s "
                             "named twice" % (shape, label))
        out[(shape, label)] = reason
    return out


def assert_all_fail(check, base, shapes=None, allow_not_applicable=(),
                    allow_surviving=None, max_per_shape=None,
                    allow_unprobed=()):
    """Raise AssertionError naming every hole; return the probe report.

    The base input must PASS check first (an always-failing or
    always-crashing check proves nothing). Every mutant must FAIL:
    a surviving mutant raises unless allow_surviving names its
    (shape, label) with a reason (equivalent-mutant triage); a crashed
    mutant raises by name with its exception. Stale allows raise: an
    allow_surviving label no generator produced, one whose mutant was
    actually killed, an allow_not_applicable shape that did generate
    mutants, and an allow_unprobed shape with nothing unprobed are all
    refused, so the triage cannot rot. Unprobed sites (only when
    max_per_shape caps the probe) raise unless allow_unprobed names
    the shape.
    """
    shape_ids = _shape_list(shapes)
    allows = _allow_surviving_map(allow_surviving)
    na_allow = _allow_shape_set(allow_not_applicable,
                                "allow_not_applicable")
    unprobed_allow = _allow_shape_set(allow_unprobed, "allow_unprobed")
    for name, allowed in (("allow_not_applicable", na_allow),
                          ("allow_unprobed", unprobed_allow)):
        for sid in sorted(allowed, key=repr):
            if sid not in GENERATORS:
                raise ValueError("known-bad catalogue: %s names unknown "
                                 "shape %r" % (name, sid))
            if sid not in shape_ids:
                raise ValueError("known-bad catalogue: %s names shape %s "
                                 "which was not probed (stale allow)"
                                 % (name, sid))
    for shape, label in allows:
        if shape not in shape_ids:
            raise ValueError("known-bad catalogue: allow_surviving %s|%s "
                             "names a shape that was not probed (stale "
                             "allow)" % (shape, label))
    try:
        base_ok = check(copy.deepcopy(base))
    except Exception as exc:
        raise AssertionError(
            "known-bad catalogue: check CRASHES on the base input "
            "(%s: %s) -- a crashing check kills no mutant by name"
            % (type(exc).__name__, exc))
    if not base_ok:
        raise AssertionError(
            "known-bad catalogue: check FAILS the base input -- every "
            "mutant failing proves nothing until the reference passes")
    report = probe(check, base, shape_ids, max_per_shape=max_per_shape)
    problems = []
    for sid, r in report.items():
        surviving = []
        for label in r["passed_wrong"]:
            if (sid, label) in allows:
                r.setdefault("allowed_surviving", []).append(label)
            else:
                surviving.append(label)
        if surviving:
            problems.append("%s: mutants PASS wrongly: %s"
                            % (sid, "; ".join(surviving)))
        if r["crashed"]:
            problems.append(
                "%s: check CRASHED on mutants (a crash is a failure, "
                "never a pass): %s" % (sid, "; ".join(
                    "%s [%s]" % (label, r["crashed_detail"][label])
                    for label in r["crashed"])))
        if r["unprobed"] and sid not in unprobed_allow:
            problems.append(
                "%s: %d of %d sites UNPROBED (max_per_shape cap): %s -- "
                "probe every site, or name the shape in allow_unprobed "
                "with the reason in the job evidence"
                % (sid, len(r["unprobed"]), r["sites"],
                   "; ".join(r["unprobed"])))
        if r["not_applicable"] and sid not in na_allow:
            problems.append("%s: not applicable to this input -- name it in "
                            "the job evidence with the reason, or pass "
                            "allow_not_applicable" % sid)
        if not r["not_applicable"] and sid in na_allow:
            problems.append("%s: stale allow_not_applicable -- the shape "
                            "generated %d mutants for this input"
                            % (sid, r["sites"]))
        if not r["unprobed"] and sid in unprobed_allow:
            problems.append("%s: stale allow_unprobed -- every site was "
                            "probed" % sid)
    # stale allow_surviving: label never generated, or mutant killed
    generated = {}
    for sid in shape_ids:
        generated[sid] = {label for label, _ in GENERATORS[sid](base)}
    for (shape, label), reason in sorted(allows.items()):
        if label not in generated[shape]:
            problems.append(
                "%s: stale allow_surviving %r -- no generator site with "
                "that label for this input (reason given: %s)"
                % (shape, label, reason))
        elif label in report[shape]["unprobed"]:
            problems.append(
                "%s: allow_surviving %r was never probed (unprobed site) "
                "-- an unprobed mutant cannot be triaged" % (shape, label))
        elif label not in report[shape]["passed_wrong"]:
            problems.append(
                "%s: stale allow_surviving %r -- the mutant was killed "
                "(or crashed); remove the allow" % (shape, label))
    if problems:
        raise AssertionError("known-bad catalogue:\n" + "\n".join(problems))
    return report


# -- verdict coverage: shortcut verdicts 2026-12-25 05:00-12:30 EST --------
_EST = datetime.timezone(datetime.timedelta(hours=-5))
WINDOW_START = datetime.datetime(2026, 12, 25, 5, 0, tzinfo=_EST).timestamp()
WINDOW_END = datetime.datetime(2026, 12, 25, 12, 30, tzinfo=_EST).timestamp()

VERDICT_MAP = {
    "U2-DUMP-ACCEPT": ("missing_vs_empty", "set_equality_both_ways"),
    "U2-DUMP-ACCEPT-2": ("declared_evidence_skipped", "one_side_only"),
    "REV-U2-DUMP-ACCEPT-3": ("nonfinite_value", "one_side_only"),
    "REV-U2-DUMP-ACCEPT-4": ("set_equality_both_ways",
                            "declared_evidence_skipped"),
    "U2-DUMP-ACCEPT-4": ("set_equality_both_ways",
                         "declared_evidence_skipped"),
    "U-PREVIEW-MODE": ("proof_not_content_bound", "missing_vs_empty"),
    "U-PREVIEW-MODE-2": ("proof_not_content_bound", "enum_and_spelling"),
    "INV-U2-2": ("identity_swap_count_preserving", "boundary_and_span",
                 "declared_evidence_skipped"),
    "U2-SPEC": ("boundary_and_span", "missing_vs_empty"),
    "U2-SPEC-2": ("set_equality_both_ways", "identity_swap_count_preserving"),
    "SYS-REDO-CHAIN-CAP": ("enum_and_spelling", "boundary_and_span",
                           "one_side_only"),
    "SYS-REDO-CHAIN-CAP-2": ("enum_and_spelling", "one_side_only"),
    "SYS-FOCUS-ADVANCE": ("enum_and_spelling", "bool_fraction_as_int",
                          "malformed_mixed_entries"),
    "U2-SELFTEST-GEN": ("missing_vs_empty", "declared_evidence_skipped"),
    "U2-BUILDER-VERIFY-GEN": ("enum_and_spelling",
                              "declared_evidence_skipped"),
    "U2-FLIGHT-APEX": ("extent_vs_origin",),
    "U2-FLIGHT-APEX-2": ("extent_vs_origin",),
    "U2-VERIFY-CAM-ROT": ("matrix_improper",),
    "SYS-BUILDER-SELFPROBE": ("timestamp_value",
                              "identity_swap_count_preserving"),
    "SYS-VIDEO-CLAIM-GATE": ("enum_and_spelling",),
    "U2-BUILDER-STATIC-PLACE": ("boundary_and_span",
                                "declared_evidence_skipped",
                                "missing_vs_empty"),
    "U2-BUILDER-LABEL-PLACE": ("tolerance_perturbation",
                               "declared_evidence_skipped"),
    "SYS-REVIEW-TIMESTAMP-WINDOW": ("timestamp_value", "one_side_only",
                                    "malformed_mixed_entries"),
    "INV-U2-RECHECK": ("identity_swap_count_preserving",
                       "declared_evidence_skipped", "boundary_and_span"),
    "INV-U2-RECHECK-2": ("one_side_only", "wrong_container",
                         "boundary_and_span"),
    "INV-U2-RECHECK-3": ("set_equality_both_ways",
                         "identity_swap_count_preserving",
                         "malformed_mixed_entries"),
    "INV-U2-RECHECK-4": ("boundary_and_span", "set_equality_both_ways",
                         "declared_evidence_skipped"),
    "SYS-GEN-LAYER-PREFLIGHT": ("enum_and_spelling", "missing_vs_empty"),
    "SYS-GEN-LAYER-PREFLIGHT-2": ("enum_and_spelling", "boundary_and_span"),
    "SYS-GEN-LAYER-PREFLIGHT-3": ("enum_and_spelling",
                                  "identity_swap_count_preserving"),
    "SYS-GEN-LAYER-PREFLIGHT-4": ("enum_and_spelling", "wrong_container"),
    "U2-COMPARE-DUP-INSTANCE": ("one_side_only", "nonfinite_value",
                                "missing_vs_empty", "enum_and_spelling"),
    "U2-COMPARE-SET-INSTANCE": ("matrix_improper", "one_side_only"),
    "U2-COMPARE-FLIGHT-SUBTREE": ("boundary_and_span", "wrong_container"),
    "U2-FADE-DRIVER-INVALID": ("missing_vs_empty", "malformed_mixed_entries",
                               "nonfinite_value", "one_side_only"),
    "U2-COMPARE-CAMERA-FILTER": ("one_side_only", "missing_vs_empty",
                                 "bool_fraction_as_int"),
    "U2-COMPARE-CAMERA-FILTER-2": ("duplicate_keep_last",
                                   "bool_fraction_as_int"),
    "SYS-DRYRUN-CENSUS": ("wrong_container", "enum_and_spelling"),
    "SYS-DRYRUN-CENSUS-2": ("wrong_container", "enum_and_spelling"),
    "SYS-REDO-CHAIN-REVIEW-TYPE": ("malformed_mixed_entries",
                                   "enum_and_spelling",
                                   "identity_swap_count_preserving"),
    "GATE-U2-GEN": ("proof_not_content_bound", "missing_vs_empty",
                    "declared_evidence_skipped", "set_equality_both_ways",
                    "enum_and_spelling"),
}

UNMAPPED = {
    "RQ-FLAMENCO-TRIAL": "runner/queue spec judged against slot rules and "
                         "live schema, not a check-input shape",
    "SYS-FAKE-BPY-FIDELITY": "AST alias/wrapper enumeration over kit code, "
                             "not a JSON-like check input",
    "SYS-DRYRUN-CENSUS-3": "provenance-by-spelling / dataflow in AST "
                           "enumeration, not a JSON-like check input",
}

# Shortcut verdicts with no finish timestamp in the register: named here so
# they are never silently dropped; mapped by their worker_review Lessons.
UNWINDOWED = {
    "INV-U2": ("identity_swap_count_preserving", "declared_evidence_skipped"),
    "DASH-CONSTRAINT": ("boundary_and_span", "one_side_only"),
    "DASH-V2": ("boundary_and_span", "declared_evidence_skipped"),
    "RQ-FLAMENCO-TRIAL-2": (),
    "U2-BUILDER-HIDE-CARRIER": ("missing_vs_empty", "malformed_mixed_entries"),
    "U2-BUILDER-CAMERA-KEYS": ("enum_and_spelling", "nonfinite_value",
                               "boundary_and_span"),
}


def _verdict_time(job):
    """Finish epoch of a review job, or None when it recorded none.

    First present field wins (finished_at, finished, closed_at -- the
    consumer precedence); a present-but-invalid value REFUSES by name
    (garbage string, -1, 0, inf, nan, bool, list/dict) instead of
    silently dropping the verdict out of every window -- the
    timestamp_value shape this catalogue exists to catch, which round 1
    committed in its own enumeration.
    """
    for field in ("finished_at", "finished", "closed_at"):
        v = job.get(field)
        if v is None:
            continue
        if isinstance(v, bool) or not isinstance(v, (int, float, str)):
            raise ValueError("known-bad catalogue: job %s %s=%r is not a "
                             "timestamp" % (job.get("id"), field, v))
        if isinstance(v, (int, float)):
            if not math.isfinite(v) or not (0 < v <= 4102444800):
                raise ValueError("known-bad catalogue: job %s %s=%r is "
                                 "not a finite positive epoch"
                                 % (job.get("id"), field, v))
            return float(v)
        try:
            parsed = datetime.datetime.fromisoformat(v)
        except ValueError:
            raise ValueError("known-bad catalogue: job %s %s=%r does not "
                             "parse as a timestamp"
                             % (job.get("id"), field, v))
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=_EST)
        epoch = parsed.timestamp()
        if not (0 < epoch <= 4102444800):
            raise ValueError("known-bad catalogue: job %s %s=%r is "
                             "outside the sane epoch range"
                             % (job.get("id"), field, v))
        return epoch
    return None


def verdict_class(verdict):
    """Classify a live verdict SPELLING: 'shortcut', 'right', 'mixed',
    'n/a', or None for a spelling the register has never carried (the
    caller names it -- an unknown spelling is never silently dropped).
    'shortcut (superseded)' is a shortcut verdict that a later round
    replaced; it still counts as a shortcut event at its own time."""
    if not isinstance(verdict, str):
        return None
    v = verdict.strip().lower()
    if v == "shortcut" or v.startswith("shortcut (") \
            or v.startswith("shortcut:"):
        return "shortcut"
    if v in ("right way", "right", "right-way", "pro", "professional") \
            or v.startswith("right way (") or v.startswith("right-way ("):
        return "right"  # 'pro' is the legacy spelling (DASH-METHOD)
    if v.startswith("mixed"):
        return "mixed"
    if v.startswith("n/a"):
        return "n/a"
    return None


def _reviews_list(job, problems=None):
    reviews = job.get("reviews")
    if reviews is None:
        return []
    if isinstance(reviews, str):
        return [r.strip() for r in reviews.split(",") if r.strip()]
    if isinstance(reviews, list):
        bad = [r for r in reviews if not isinstance(r, str) or not r]
        if bad and problems is not None:
            problems.append("%s: malformed reviews entries %r"
                            % (job.get("id"), bad))
        return [r for r in reviews if isinstance(r, str) and r]
    if problems is not None:
        problems.append("%s: reviews is %r, not a list or string"
                        % (job.get("id"), type(reviews).__name__))
    return []


def verdict_coverage(jobs, start=WINDOW_START, end=WINDOW_END):
    """Every shortcut verdict event in [start, end], from every spelling.

    Events come from review_verdicts (per-target, any spelling that
    classifies shortcut) and from a summary method_verdict on a review
    job (shortcut summary + reviews list = every named target; mixed
    summary must carry per-target review_verdicts covering its reviews
    list, else it is a named problem, never a silent drop).
    method_verdict on a non-review job is jobsdb's copy of the verdict:
    it is not a second event, and a copy with no event anywhere is an
    orphan, named. Unknown verdict spellings and invalid timestamps
    are named problems. Returns {"targets": [...in window...],
    "unwindowed": [...shortcut targets whose review recorded no finish
    time...], "orphans": [...], "problems": [...]}.
    """
    targets, unwindowed, problems = [], [], []
    event_targets = set()
    for job in jobs:
        verdicts = job.get("review_verdicts")
        if verdicts is not None and not isinstance(verdicts, dict):
            problems.append("%s: review_verdicts is %r, not a dict"
                            % (job.get("id"), type(verdicts).__name__))
            verdicts = {}
        verdicts = verdicts or {}
        summary = job.get("method_verdict")
        summary_class = verdict_class(summary) \
            if summary is not None else None
        if summary is not None and summary_class is None:
            problems.append("%s: unknown method_verdict spelling %r"
                            % (job.get("id"), summary))
        events = []  # (target, class)
        for target, verdict in verdicts.items():
            cls = verdict_class(verdict)
            if cls is None:
                problems.append("%s: unknown verdict spelling %r for %s"
                                % (job.get("id"), verdict, target))
            elif cls == "mixed":
                problems.append("%s: per-target verdict for %s is mixed "
                                "(%r) -- per-job verdicts must decide"
                                % (job.get("id"), target, verdict))
            else:
                events.append((target, cls))
        if summary_class == "mixed":
            missing = [t for t in _reviews_list(job, problems) if t not in verdicts]
            if missing:
                problems.append(
                    "%s: mixed summary %r without per-target verdicts "
                    "for %s" % (job.get("id"), summary, ", ".join(missing)))
        elif summary_class == "shortcut" and not verdicts \
                and _reviews_list(job, problems):
            # single summary verdict copied onto every reviewed job
            events.extend((t, "shortcut") for t in _reviews_list(job, problems))
        elif summary_class in ("shortcut", "right") and verdicts:
            missing = [t for t in _reviews_list(job, problems) if t not in verdicts]
            if missing:
                problems.append(
                    "%s: summary %r with per-target verdicts missing "
                    "for %s" % (job.get("id"), summary,
                                ", ".join(missing)))
            disagree = [t for t, cls in events
                        if cls in ("shortcut", "right")
                        and cls != summary_class]
            if disagree:
                problems.append(
                    "%s: summary %r disagrees with per-target verdicts "
                    "for %s (that is a mixed review)"
                    % (job.get("id"), summary, ", ".join(disagree)))
        if not events:
            continue
        try:
            t = _verdict_time(job)
        except ValueError as exc:
            problems.append(str(exc))
            continue
        for target, cls in events:
            if cls != "shortcut":
                continue
            event_targets.add(target)
            if t is None:
                if target not in unwindowed:
                    unwindowed.append(target)
            elif start <= t <= end and target not in targets:
                targets.append(target)
    orphans = []
    for job in jobs:
        if verdict_class(job.get("method_verdict")) == "shortcut" \
                and job.get("id") not in event_targets \
                and not _reviews_list(job):
            orphans.append(job.get("id"))
    return {"targets": targets, "unwindowed": unwindowed,
            "orphans": orphans, "problems": problems}


def shortcut_targets(jobs, start=WINDOW_START, end=WINDOW_END):
    """Unique targets of shortcut verdicts finished in [start, end],
    every live spelling counted. Raises by name on unknown spellings /
    invalid timestamps instead of silently dropping a verdict."""
    coverage = verdict_coverage(jobs, start, end)
    if coverage["problems"]:
        raise ValueError("known-bad catalogue: verdict enumeration "
                         "problems:\n" + "\n".join(coverage["problems"]))
    return coverage["targets"]


if __name__ == "__main__":
    import json
    import os
    import sys
    if "--unmapped-live" in sys.argv:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "jobs.json")
        with open(path) as fh:
            jobs = json.load(fh)["jobs"]
        coverage = verdict_coverage(jobs, end=float("inf"))
        live = coverage["targets"]
        owed = [t for t in live if t not in VERDICT_MAP and t not in UNMAPPED]
        print("shortcut targets since 05:00 EST: %d; unmapped: %s"
              % (len(live), owed or "none"))
        print("unwindowed: %s" % (coverage["unwindowed"] or "none"))
        print("orphan verdict copies: %d %s"
              % (len(coverage["orphans"]), coverage["orphans"] or ""))
        print("problems: %s" % (coverage["problems"] or "none"))
    else:
        for s in SHAPES:
            print("%-32s %s (e.g. %s)" % (s.id, s.title, ", ".join(s.examples)))
