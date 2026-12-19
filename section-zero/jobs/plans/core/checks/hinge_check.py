#!/usr/bin/env python3
"""hinge_check — seam (hinge) beats must have a named owner in BOTH neighbouring unit files.

Agreed with Noema n-3043 (2026-12-18): deterministic checker over HANDOVER pairs,
scorer line only as backup. Root cause it gates: split-governance hinge beats
(B009 sentences 2-3, B021 tilt/readout) fell between unit files because neither
neighbour named an owner, so the visual half owned by the next unit never landed.

Data: plans/context/compartments/unit-NN.json. The HANDOVER pair at a seam is
unit N `unit.visual.carry_out` vs unit N+1 `unit.visual.carry_in`. The seam beat
is the last beat of unit N.

Owner convention asserted (no file carries it yet — that is the finding):
  unit.visual.seam_owner: [{"beat": "B009", "owner": "unit-01"}, ...]
Both neighbouring files must carry an entry for the seam beat, naming the
same owner. Which side owns it is a story decision; this checker only asserts
both sides name the same one.

Checks (one JSON finding per line on stdout):
  H1 seam-no-owner        neither neighbour names an owner for the seam beat
  H2 seam-owner-one-side  only one neighbour names an owner
  H3 seam-owner-disagree  both name an owner, different owners
  H4 carry-pair-mismatch  carry_out != carry_in (incl. one side absent)
  H5 seam-uncheckable     a neighbouring compartment file is missing / beats malformed
  H6 seam-owner-invalid   owner named in both files but null/empty/not a neighbour
                          (value-validation fix, Noema n-3049: agreement on a
                          bogus owner previously passed exit 0)

Usage:
  python3 plans/core/checks/hinge_check.py [--plans DIR] [--units 1-14]
  python3 plans/core/checks/hinge_check.py --selftest   # planted failures

Exit: 0 no findings · 1 findings · 2 usage/unreadable data.
Summary JSON on stderr.
"""
import argparse
import json
import os
import re
import sys
import tempfile

PLANS = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

def _no_dup_keys(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise ValueError("duplicate JSON key: %r" % k)
        obj[k] = v
    return obj


def _reject_constant(name):
    # NaN/Infinity/-Infinity are Python json extensions, not strict JSON:
    # a compartment file carrying one fails JSON.parse in the player even
    # when both neighbours agree on the value (round-6 planted hole).
    raise ValueError("non-strict JSON constant: %s" % name)


def _reject_float(text):
    # 1e999 overflows to inf in Python json, bypassing parse_constant
    # (round-7 planted hole): non-finite numbers are not strict JSON.
    import math
    value = float(text)
    if not math.isfinite(value):
        raise ValueError("non-finite JSON number: %s" % text)
    return value


def _reject_int(text):
    # 10^400 is a Python int but Infinity in JS / OverflowError in float
    # math (round-11 planted hole): bound to JS safe-integer range.
    value = int(text)
    if abs(value) > 2**53 - 1:
        raise ValueError("JSON integer outside JS safe range: %s" % text[:40])
    return value


def _strict_load(fh):
    return json.load(fh, object_pairs_hook=_no_dup_keys,
                     parse_constant=_reject_constant, parse_float=_reject_float,
                     parse_int=_reject_int)



def load_unit(plans, n):
    path = os.path.join(plans, "context", "compartments", "unit-%02d.json" % n)
    if not os.path.isfile(path):
        return None, path
    with open(path, encoding="utf-8") as fh:
        doc = _strict_load(fh)
    # r-2401 ruling 3: schema identity verified before interpretation.
    if not isinstance(doc, dict) or doc.get("schema") != "compartments/3":
        raise ValueError("schema=%r, want 'compartments/3'"
                         % (doc.get("schema") if isinstance(doc, dict) else type(doc).__name__,))
    return doc["unit"], path


def _strict_eq(x, y):
    # Type-sensitive equality: 1 == True and 1 == 1.0 in Python, but a carry
    # pair disagreeing on type is a real disagreement (round-7 planted hole).
    if type(x) is not type(y):
        return False
    if isinstance(x, dict):
        return x.keys() == y.keys() and all(_strict_eq(x[k], y[k]) for k in x)
    if isinstance(x, list):
        return len(x) == len(y) and all(_strict_eq(a, b) for a, b in zip(x, y))
    return x == y



# Round-12: confusable skeleton — Cyrillic/Greek lookalikes fold to Latin
# before marker/kind/node comparisons (homoglyph NOT/DRАFT/TАRGET evaded).
_SKELETON = str.maketrans({
    "\u0410": "A", "\u0412": "B", "\u0415": "E", "\u041a": "K",
    "\u041c": "M", "\u041d": "H", "\u041e": "O", "\u0420": "P",
    "\u0421": "C", "\u0422": "T", "\u0425": "X", "\u0430": "a",
    "\u0435": "e", "\u043e": "o", "\u0440": "p", "\u0441": "c",
    "\u0445": "x", "\u0443": "y", "\u0391": "A", "\u0392": "B",
    "\u0395": "E", "\u0397": "H", "\u0399": "I", "\u039a": "K",
    "\u039c": "M", "\u039d": "N", "\u039f": "O", "\u03a1": "P",
    "\u03a4": "T", "\u03a7": "X", "\u03bf": "o", "\u03c1": "p",
    "\u03c5": "u", "\u03c7": "x"})


def _beat_fold(bid):
    # Round-16: B001/b001, B001/B01 and B001/B001. are the same beat under
    # case/padding/trailing-punct drift; exact-string dup checks passed them.
    bid = re.sub(r"[._-]+$", "", bid.casefold())
    return re.sub(r"\d+$", lambda m: str(int(m.group())), bid)

def _fold(s):
    return s.translate(_SKELETON).casefold()


def _fold_node(s):
    # Round-13: duplicate-node check used raw fold, so " tray ", ZW-split
    # and fullwidth node names evaded it while naming the same node.
    import unicodedata
    s = unicodedata.normalize("NFKD", s)
    # Round-14: combining marks / variation selectors (Mn, Me) and
    # separator/punctuation variants evaded dup detection while naming
    # the same node (tra\u0301y, tray\ufe0f, gold-arrow, tray.).
    s = "".join(c for c in s
                if unicodedata.category(c) not in ("Cf", "Mn", "Me"))
    return " ".join(re.sub(r"[^a-z0-9]+", " ", _fold(s)).split())


def _stub(v):
    # Deep stub: {"node": {"x": None}} carries nothing, same as [{}].
    # Round-12: ZW-only strings are stubs too (format chars strip first).
    if isinstance(v, str):
        v = "".join(c for c in v if __import__("unicodedata").category(c) != "Cf")
    if v is None or (isinstance(v, str) and not v.strip()):
        return True
    if isinstance(v, dict):
        return not v or all(_stub(x) for x in v.values())
    if isinstance(v, list):
        return not v or all(_stub(x) for x in v)
    return False


def seam_owners(unit, beat):
    """Owners named for `beat` in this unit file's seam_owner list."""
    out = []
    visual = unit.get("visual")
    if not isinstance(visual, dict):
        return out
    for entry in visual.get("seam_owner") or []:
        if isinstance(entry, dict) and entry.get("beat") == beat:
            out.append(entry.get("owner"))
    return out


def check(plans, lo, hi):
    findings = []
    seams = 0
    for n in range(lo, hi):
        seam0 = "unit-%02d->unit-%02d" % (n, n + 1)
        try:
            a, pa = load_unit(plans, n)
            b, pb = load_unit(plans, n + 1)
        except (ValueError, KeyError, TypeError, OSError, RecursionError) as exc:
            findings.append({"seam": seam0, "check": "H5 seam-uncheckable",
                             "value": "unreadable compartment: %s" % exc,
                             "expected": "strict JSON, no duplicate keys"})
            continue
        seam = "unit-%02d->unit-%02d" % (n, n + 1)
        if a is None or b is None:
            missing = pa if a is None else pb
            findings.append({"seam": seam, "check": "H5 seam-uncheckable",
                             "value": "missing " + os.path.relpath(missing, plans),
                             "expected": "both neighbouring compartment files present"})
            continue
        beats = a.get("beats") if isinstance(a, dict) else None
        def beats_bad(u):
            bs = u.get("beats") if isinstance(u, dict) else None
            # Round-16: ZW/homoglyph beat ids passed hinge (only strip was
            # checked); same ASCII shape as compartments/target, folded dup.
            return (not isinstance(bs, list) or not bs
                    or any(not isinstance(x, dict)
                           or not isinstance(x.get("id"), str)
                           or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", x["id"])
                           for x in bs)
                    or len({_beat_fold(x["id"]) for x in bs}) != len(bs)
                    or [x["id"] for x in bs] != sorted(x["id"] for x in bs))
        if (not isinstance(a, dict) or not isinstance(b, dict)
                or a.get("id") != "unit-%02d" % n or b.get("id") != "unit-%02d" % (n + 1)
                or beats_bad(a) or beats_bad(b)):
            findings.append({"seam": seam, "check": "H5 seam-uncheckable",
                             "value": "unit-%02d beats empty/malformed" % n,
                             "expected": "non-empty beats list of dicts with id"})
            continue
        seams += 1
        beat = beats[-1]["id"]
        dup = sorted({_beat_fold(x["id"]) for x in a["beats"]}
                     & {_beat_fold(x["id"]) for x in b["beats"]})
        if dup:
            findings.append({"seam": seam, "beat": beat,
                             "check": "H7 beat-in-both-units", "value": dup,
                             "expected": "beat ids unique across neighbouring units"})
        oa, ob = seam_owners(a, beat), seam_owners(b, beat)
        # seam_owner entry shape (planted 2026-12-19, exit 0 before):
        # extra keys, junk entries mixed with a good one, and entries
        # missing beat/owner all passed silently. Shape is checked for
        # every entry; owner validity stays seam-scoped (other seams'
        # entries legitimately live in the same file).
        def _so_bad(u):
            visual = u.get("visual") if isinstance(u, dict) else None
            if not isinstance(visual, dict) or "seam_owner" not in visual:
                return False
            so = visual["seam_owner"]
            return (not isinstance(so, list) or any(
                not isinstance(e, dict)
                or set(e) - {"beat", "owner"}
                or not isinstance(e.get("beat"), str) or not e["beat"].strip()
                or "owner" not in e for e in so))
        if _so_bad(a) or _so_bad(b):
            findings.append({"seam": seam, "beat": beat,
                             "check": "H6 seam-owner-invalid",
                             "value": "seam_owner entry shape malformed",
                             "expected": "list of {beat, owner} entries only"})
        base = {"seam": seam, "beat": beat}
        if not oa and not ob:
            findings.append({**base, "check": "H1 seam-no-owner",
                             "value": "seam_owner absent in both files",
                             "expected": "both files name same owner for %s" % beat})
        elif not oa or not ob:
            findings.append({**base, "check": "H2 seam-owner-one-side",
                             "value": {"unit-%02d" % n: oa, "unit-%02d" % (n + 1): ob},
                             "expected": "both files name same owner for %s" % beat})
        if oa and ob and len(oa) == 1 and len(ob) == 1 and oa == ob:
            owner = oa[0]  # unhashable owner (list/dict) is H6, not exit 2 (round-8)
            if owner not in ("unit-%02d" % n, "unit-%02d" % (n + 1)):
                findings.append({**base, "check": "H6 seam-owner-invalid",
                                 "value": {"unit-%02d" % n: oa, "unit-%02d" % (n + 1): ob},
                                 "expected": "owner is one of the two neighbour unit ids"})
        elif oa and ob:
            findings.append({**base, "check": "H3 seam-owner-disagree",
                             "value": {"unit-%02d" % n: oa, "unit-%02d" % (n + 1): ob},
                             "expected": "one identical owner in both files"})
        # Absent key and [] both say "nothing crosses"; only real disagreement fires.
        va = a.get("visual") if isinstance(a.get("visual"), dict) else {}
        vb = b.get("visual") if isinstance(b.get("visual"), dict) else {}
        ca = va.get("carry_out", [])
        cb = vb.get("carry_in", [])
        try:
            nodes = [_fold_node(x["node"]) for x in ca
                     if isinstance(x, dict) and isinstance(x.get("node"), str)] \
                if isinstance(ca, list) else []
            # Round-12: carry entry shape — non-empty string node and a
            # present non-stub state; extra keys must not rescue a stub.
            _PLACEHOLDER = {"tbd", "todo", "null", "none", "unknown",
                            "placeholder", "n/a", "?"}
            def _entry_bad(x):
                # Round-16: punctuation/combining-only node ("!!!") folds to
                # "" yet passed both sides; TBD/null placeholder node/state
                # agreed on both sides passed as a real carry.
                return (not isinstance(x, dict) or _stub(x)
                        or not isinstance(x.get("node"), str) or _stub(x["node"])
                        or x["node"] != x["node"].strip()
                        or not _fold_node(x["node"])
                        or x["node"].strip().casefold() in _PLACEHOLDER
                        or any(__import__("unicodedata").category(c) == "Cf"
                               for c in x["node"])
                        # r-2406 extra-key ruling: a carry entry may carry
                        # only {node,state,direction,colour,tag}; any other
                        # key refuses. Live scan 2026-12-19: 26 entries in
                        # 13 compartment files, keys exactly {node,state}.
                        or set(x) - {"node", "state", "direction",
                                     "colour", "tag"}
                        or "state" not in x or _stub(x["state"])
                        # Allowed keys present-but-stub/placeholder
                        # (direction: null, tag: "TBD") agreed on both
                        # sides passed as a real carry (planted
                        # 2026-12-19); type stays free (no ruling),
                        # emptiness does not.
                        or any(k in x and (_stub(x[k]) or (
                            isinstance(x[k], str)
                            and x[k].strip().casefold() in _PLACEHOLDER))
                            for k in ("direction", "colour", "tag"))
                        or (isinstance(x.get("state"), str)
                            and x["state"].strip().casefold() in _PLACEHOLDER))
            def _keyed(c):
                return {_fold_node(x["node"]): x for x in c
                        if isinstance(x, dict) and isinstance(x.get("node"), str)} \
                    if isinstance(c, list) else {}
            # r-2401 ruling: carry order-insensitive, keyed by node
            # (core C23 dict semantics); per-entry strict equality and
            # duplicate-node gate stay. Supersedes r-2396 strict order.
            _ka, _kb = _keyed(ca), _keyed(cb)
            carry_bad = (not isinstance(ca, list) or not isinstance(cb, list)
                or len(_ka) != len(ca) or len(_kb) != len(cb)
                or _ka.keys() != _kb.keys()
                or any(not _strict_eq(_ka[k], _kb[k]) for k in _ka)
                or any(_entry_bad(x) for x in ca)
                or any(_entry_bad(x) for x in cb)
                or len({json.dumps(x, sort_keys=True, default=str) for x in ca}) != len(ca)
                or len({json.dumps(x, sort_keys=True, default=str) for x in nodes}) != len(nodes))
        except RecursionError:
            carry_bad = True
        if carry_bad:
            findings.append({**base, "check": "H4 carry-pair-mismatch",
                             "value": {"carry_out": ca, "carry_in": cb},
                             "expected": "carry_out == carry_in across the seam"})
    return findings, seams


def _write_unit(root, n, beats, visual):
    d = os.path.join(root, "context", "compartments")
    os.makedirs(d, exist_ok=True)
    doc = {"schema": "compartments/3",
           "unit": {"id": "unit-%02d" % n, "visual": visual,
                    "beats": [{"id": b} for b in beats]}}
    with open(os.path.join(d, "unit-%02d.json" % n), "w") as fh:
        json.dump(doc, fh)


def selftest():
    carry = [{"node": "tray", "state": {"visible": True}}]
    cases = []

    def run(name, setup, expect_checks):
        with tempfile.TemporaryDirectory() as root:
            setup(root)
            findings, _ = check(root, 1, 2)
            got = sorted(f["check"].split()[0] for f in findings)
            ok = got == sorted(expect_checks)
            cases.append((name, ok, got, sorted(expect_checks)))

    def good(root):
        so = [{"beat": "B009", "owner": "unit-01"}]
        _write_unit(root, 1, ["B001", "B009"], {"carry_out": carry, "seam_owner": so})
        _write_unit(root, 2, ["B010"], {"carry_in": carry, "seam_owner": so})
    run("good seam passes", good, [])

    def no_owner(root):
        _write_unit(root, 1, ["B009"], {"carry_out": carry})
        _write_unit(root, 2, ["B010"], {"carry_in": carry})
    run("planted H1 no owner", no_owner, ["H1"])

    def one_side(root):
        _write_unit(root, 1, ["B009"], {"carry_out": carry,
                                        "seam_owner": [{"beat": "B009", "owner": "unit-01"}]})
        _write_unit(root, 2, ["B010"], {"carry_in": carry})
    run("planted H2 one side", one_side, ["H2"])

    def disagree(root):
        _write_unit(root, 1, ["B009"], {"carry_out": carry,
                                        "seam_owner": [{"beat": "B009", "owner": "unit-01"}]})
        _write_unit(root, 2, ["B010"], {"carry_in": carry,
                                        "seam_owner": [{"beat": "B009", "owner": "unit-02"}]})
    run("planted H3 disagree", disagree, ["H3"])

    def carry_bad(root):
        so = [{"beat": "B009", "owner": "unit-02"}]
        _write_unit(root, 1, ["B009"], {"carry_out": carry, "seam_owner": so})
        _write_unit(root, 2, ["B010"], {"carry_in": [], "seam_owner": so})
    run("planted H4 carry mismatch", carry_bad, ["H4"])

    def null_owner(root):
        so = [{"beat": "B009", "owner": None}]
        _write_unit(root, 1, ["B009"], {"carry_out": carry, "seam_owner": so})
        _write_unit(root, 2, ["B010"], {"carry_in": carry, "seam_owner": so})
    run("planted H6 null owner both sides", null_owner, ["H6"])

    def bogus_owner(root):
        so = [{"beat": "B009", "owner": "unit-99"}]
        _write_unit(root, 1, ["B009"], {"carry_out": carry, "seam_owner": so})
        _write_unit(root, 2, ["B010"], {"carry_in": carry, "seam_owner": so})
    run("planted H6 bogus owner both sides", bogus_owner, ["H6"])

    def empty_beats(root):
        _write_unit(root, 1, [], {"carry_out": carry})
        _write_unit(root, 2, ["B010"], {"carry_in": carry})
    run("planted H5 empty beats no crash", empty_beats, ["H5"])

    def carry_string(root):
        so = [{"beat": "B009", "owner": "unit-02"}]
        _write_unit(root, 1, ["B009"], {"carry_out": "sticker", "seam_owner": so})
        _write_unit(root, 2, ["B010"], {"carry_in": "sticker", "seam_owner": so})
    run("planted H4 carry string both sides", carry_string, ["H4"])
    def visual_string(root):
        so = [{"beat": "B009", "owner": "unit-02"}]
        _write_unit(root, 1, ["B009"], "oops")
        _write_unit(root, 2, ["B010"], {"carry_in": carry, "seam_owner": so})
    run("planted H2+H4 visual string no crash", visual_string, ["H2", "H4"])
    def carry_empty_string(root):
        so = [{"beat": "B009", "owner": "unit-02"}]
        _write_unit(root, 1, ["B009"], {"carry_out": "", "seam_owner": so})
        _write_unit(root, 2, ["B010"], {"carry_in": [], "seam_owner": so})
    run("planted H4 carry empty-string vs []", carry_empty_string, ["H4"])
    def wrong_unit_id(root):
        so = [{"beat": "B009", "owner": "unit-01"}]
        _write_unit(root, 1, ["B009"], {"carry_out": carry, "seam_owner": so})
        _write_unit(root, 2, ["B010"], {"carry_in": carry, "seam_owner": so})
        p = os.path.join(root, "context", "compartments", "unit-01.json")
        doc = json.load(open(p)); doc["unit"]["id"] = "unit-99"
        json.dump(doc, open(p, "w"))
    run("planted H5 wrong unit.id in file", wrong_unit_id, ["H5"])
    def next_beats_empty(root):
        so = [{"beat": "B009", "owner": "unit-01"}]
        _write_unit(root, 1, ["B009"], {"carry_out": carry, "seam_owner": so})
        _write_unit(root, 2, [], {"carry_in": carry, "seam_owner": so})
    run("planted H5 next-unit beats empty", next_beats_empty, ["H5"])
    def dup_owner_entries(root):
        _write_unit(root, 1, ["B009"], {"carry_out": carry, "seam_owner":
                    [{"beat": "B009", "owner": "unit-01"}] * 3})
        _write_unit(root, 2, ["B010"], {"carry_in": carry, "seam_owner":
                    [{"beat": "B009", "owner": "unit-01"}] * 2})
    run("planted H3 duplicate seam_owner entries", dup_owner_entries, ["H3"])
    def dup_beat_both(root):
        so = [{"beat": "B009", "owner": "unit-01"}]
        _write_unit(root, 1, ["B001", "B009"], {"carry_out": carry, "seam_owner": so})
        _write_unit(root, 2, ["B009", "B010"], {"carry_in": carry, "seam_owner": so})
    run("planted H7 seam beat in both units", dup_beat_both, ["H7"])
    def stub_carry(root):
        so = [{"beat": "B009", "owner": "unit-01"}]
        _write_unit(root, 1, ["B009"], {"carry_out": [{}], "seam_owner": so})
        _write_unit(root, 2, ["B010"], {"carry_in": [{}], "seam_owner": so})
    run("planted H4 stub carry [{}] both sides", stub_carry, ["H4"])
    def null_carry(root):
        so = [{"beat": "B009", "owner": "unit-01"}]
        c = [{"node": None, "state": None}]
        _write_unit(root, 1, ["B009"], {"carry_out": c, "seam_owner": so})
        _write_unit(root, 2, ["B010"], {"carry_in": c, "seam_owner": so})
    run("planted H4 null-valued carry both sides", null_carry, ["H4"])
    def dup_key(root):
        good(root)
        p = os.path.join(root, "context", "compartments", "unit-01.json")
        open(p, "w").write('{"unit": {"id": "unit-99", "beats": [{"id": "B009"}]}'
                           ', "unit": {"id": "unit-01", "beats": [{"id": "B009"}],'
                           ' "visual": {}}}')
    run("planted H5 duplicate JSON key", dup_key, ["H5"])
    def missing(root):
        _write_unit(root, 1, ["B009"], {"carry_out": carry})
    def nonstrict(root):
        c = [{"node": "tray", "at": float("inf")}]
        _write_unit(root, 1, ["B009"], {"carry_out": c, "seam_owner": [{"beat": "B009", "owner": "unit-01"}]})
        _write_unit(root, 2, ["B010"], {"carry_in": c, "seam_owner": [{"beat": "B009", "owner": "unit-01"}]})
    run("planted H5 non-strict Infinity carry both sides", nonstrict, ["H5"])
    run("planted H5 missing neighbour", missing, ["H5"])
    def carry_type_blind(root):
        so = [{"beat": "B009", "owner": "unit-01"}]
        _write_unit(root, 1, ["B009"], {"carry_out": [{"node": "tray", "n": 1}], "seam_owner": so})
        _write_unit(root, 2, ["B010"], {"carry_in": [{"node": "tray", "n": True}], "seam_owner": so})
    run("planted H4 carry 1 vs true type-blind", carry_type_blind, ["H4"])
    def carry_nested_stub(root):
        so = [{"beat": "B009", "owner": "unit-01"}]
        c = [{"node": {"x": None}, "state": [None, ""]}]
        _write_unit(root, 1, ["B009"], {"carry_out": c, "seam_owner": so})
        _write_unit(root, 2, ["B010"], {"carry_in": c, "seam_owner": so})
    run("planted H4 nested-stub carry both sides", carry_nested_stub, ["H4"])
    def unit_list(root):
        good(root)
        p = os.path.join(root, "context", "compartments", "unit-01.json")
        json.dump({"unit": []}, open(p, "w"))
    def unhashable_owner(root):
        so = [{"beat": "B009", "owner": ["unit-01"]}]
        _write_unit(root, 1, ["B009"], {"carry_out": carry, "seam_owner": so})
        _write_unit(root, 2, ["B010"], {"carry_in": carry, "seam_owner": so})
    run("planted H6 unhashable owner, not exit 2", unhashable_owner, ["H6"])
    run("planted H5 unit is a list, not exit 2", unit_list, ["H5"])
    def beats_reversed(root):
        so = [{"beat": "B008", "owner": "unit-01"}]
        _write_unit(root, 1, ["B009", "B008"], {"carry_out": carry, "seam_owner": so})
        _write_unit(root, 2, ["B010"], {"carry_in": carry, "seam_owner": so})
    run("planted H5 beats reversed, seam not last", beats_reversed, ["H5"])
    def carry_dup_node(root):
        so = [{"beat": "B009", "owner": "unit-01"}]
        c = [{"node": "house", "state": "gold"}, {"node": "house", "state": "dim"}]
        _write_unit(root, 1, ["B009"], {"carry_out": c, "seam_owner": so})
        _write_unit(root, 2, ["B010"], {"carry_in": c, "seam_owner": so})
    run("planted H4 carry duplicate node contradictory", carry_dup_node, ["H4"])
    def carry_deep(root):
        so = [{"beat": "B009", "owner": "unit-01"}]
        deep = cur = {}
        for _ in range(800):
            cur["x"] = {}; cur = cur["x"]
        c = [{"node": "house", "state": deep}]
        _write_unit(root, 1, ["B009"], {"carry_out": c, "seam_owner": so})
        _write_unit(root, 2, ["B010"], {"carry_in": c, "seam_owner": so})
    run("planted H4 deep carry no traceback", carry_deep, ["H4"])
    def carry_no_node(root):
        so = [{"beat": "B009", "owner": "unit-01"}]
        c = [{"state": "gold"}]
        _write_unit(root, 1, ["B009"], {"carry_out": c, "seam_owner": so})
        _write_unit(root, 2, ["B010"], {"carry_in": c, "seam_owner": so})
    run("planted H4 carry entry no node (round-12)", carry_no_node, ["H4"])
    def carry_null_state_extra(root):
        so = [{"beat": "B009", "owner": "unit-01"}]
        c = [{"node": "tray", "state": None, "extra": "x"}]
        _write_unit(root, 1, ["B009"], {"carry_out": c, "seam_owner": so})
        _write_unit(root, 2, ["B010"], {"carry_in": c, "seam_owner": so})
    run("planted H4 carry null state + extra (round-12)", carry_null_state_extra, ["H4"])
    def carry_homoglyph_dup(root):
        so = [{"beat": "B009", "owner": "unit-01"}]
        c = [{"node": "tray", "state": "gold"}, {"node": "tr\u0430y", "state": "dim"}]
        _write_unit(root, 1, ["B009"], {"carry_out": c, "seam_owner": so})
        _write_unit(root, 2, ["B010"], {"carry_in": c, "seam_owner": so})
    run("planted H4 carry homoglyph dup node (round-12)", carry_homoglyph_dup, ["H4"])

    def carry_reversed(root):
        # r-2396 ruling: carry order is strict; reversed pair must flag.
        so = [{"beat": "B009", "owner": "unit-01"}]
        c = [{"node": "tray", "state": "gold"}, {"node": "house", "state": "dim"}]
        _write_unit(root, 1, ["B009"], {"carry_out": c, "seam_owner": so})
        _write_unit(root, 2, ["B010"], {"carry_in": list(reversed(c)), "seam_owner": so})
    run("reversed carry passes keyed (r-2401 supersedes r-2396)", carry_reversed, [])
    def carry_dup_node_variants(root):
        so = [{"beat": "B009", "owner": "unit-01"}]
        c = [{"node": "tray", "state": "gold"}, {"node": " tr\u200bay ", "state": "dim"}]
        _write_unit(root, 1, ["B009"], {"carry_out": c, "seam_owner": so})
        _write_unit(root, 2, ["B010"], {"carry_in": c, "seam_owner": so})
    run("planted H4 carry dup node padded/ZW (round-13)", carry_dup_node_variants, ["H4"])
    def carry_dup_node_fullwidth(root):
        so = [{"beat": "B009", "owner": "unit-01"}]
        c = [{"node": "tray", "state": "gold"}, {"node": "\uff54ray", "state": "dim"}]
        _write_unit(root, 1, ["B009"], {"carry_out": c, "seam_owner": so})
        _write_unit(root, 2, ["B010"], {"carry_in": c, "seam_owner": so})
    run("planted H4 carry dup node fullwidth (round-13)", carry_dup_node_fullwidth, ["H4"])

    def carry_dup_node_marks(root):
        so = [{"beat": "B009", "owner": "unit-01"}]
        c = [{"node": "tray", "state": "gold"}, {"node": "tra\u0301y", "state": "dim"}]
        _write_unit(root, 1, ["B009"], {"carry_out": c, "seam_owner": so})
        _write_unit(root, 2, ["B010"], {"carry_in": c, "seam_owner": so})
    run("planted H4 carry dup node combining/VS (round-14)", carry_dup_node_marks, ["H4"])
    def carry_dup_node_separator(root):
        so = [{"beat": "B009", "owner": "unit-01"}]
        c = [{"node": "gold arrow", "state": "gold"}, {"node": "gold-arrow.", "state": "dim"}]
        _write_unit(root, 1, ["B009"], {"carry_out": c, "seam_owner": so})
        _write_unit(root, 2, ["B010"], {"carry_in": c, "seam_owner": so})
    run("planted H4 carry dup node separator/punct (round-14)", carry_dup_node_separator, ["H4"])

    def carry_reversed_state_mismatch(root):
        so = [{"beat": "B009", "owner": "unit-01"}]
        c = [{"node": "tray", "state": "gold"}, {"node": "house", "state": "dim"}]
        d = [{"node": "house", "state": "bright"}, {"node": "tray", "state": "gold"}]
        _write_unit(root, 1, ["B009"], {"carry_out": c, "seam_owner": so})
        _write_unit(root, 2, ["B010"], {"carry_in": d, "seam_owner": so})
    run("planted H4 reversed carry state mismatch (r-2401)", carry_reversed_state_mismatch, ["H4"])


    def schema_missing(root):
        so = [{"beat": "B009", "owner": "unit-01"}]
        _write_unit(root, 1, ["B009"], {"carry_out": carry, "seam_owner": so})
        _write_unit(root, 2, ["B010"], {"carry_in": carry, "seam_owner": so})
        p = os.path.join(root, "context", "compartments", "unit-01.json")
        doc = json.load(open(p)); del doc["schema"]; json.dump(doc, open(p, "w"))
    run("planted H5 schema missing (round-15, r-2401)", schema_missing, ["H5"])


    # Round-16 plants (all exit 0 before the fix).
    def _r16(c, beats1=("B009",), beats2=("B010",), beat="B009"):
        def setup(root):
            so = [{"beat": beat, "owner": "unit-01"}]
            _write_unit(root, 1, list(beats1), {"carry_out": c, "seam_owner": so})
            _write_unit(root, 2, list(beats2), {"carry_in": c, "seam_owner": so})
        return setup
    run("planted H4 punctuation-only node (round-16)",
        _r16([{"node": "!!!", "state": "lit"}]), ["H4"])
    run("planted H4 combining-only node (round-16)",
        _r16([{"node": "\u0301", "state": "lit"}]), ["H4"])
    run("planted H4 placeholder TBD node/state (round-16)",
        _r16([{"node": "TBD", "state": "TBD"}]), ["H4"])
    run("planted H4 placeholder null-string state (round-16)",
        _r16([{"node": "tray", "state": "null"}]), ["H4"])
    run("planted H5 ZW beat id seam (round-16)",
        _r16(carry, beats1=("B001", "B00\u200b2"), beat="B00\u200b2"), ["H5"])
    run("planted H5 homoglyph beat id seam (round-16)",
        _r16(carry, beats1=("B001", "\u0412002"), beat="\u0412002"), ["H5"])
    run("planted H7 beat case-dup across seam (round-16)",
        _r16(carry, beats1=("B001", "B002"), beats2=("b002",), beat="B002"), ["H7"])
    run("planted H7 beat padding-dup across seam (round-16)",
        _r16(carry, beats1=("B001", "B002"), beats2=("B02",), beat="B002"), ["H7"])

    # r-2406 extra-key plants: identical extra key both sides passed
    # strict equality before the ruling; now refuses. Allowed-set entry
    # passes; contradiction on an allowed key across the seam refuses.
    run("planted H4 carry extra key both sides (r-2406)",
        _r16([{"node": "tray", "state": "lit", "weight": 3}]), ["H4"])
    run("carry full allowed key set passes (r-2406)",
        _r16([{"node": "tray", "state": "lit", "direction": "up",
               "colour": "gold", "tag": "average"}]), [])
    def carry_direction_contradiction(root):
        so = [{"beat": "B009", "owner": "unit-01"}]
        _write_unit(root, 1, ["B009"], {"seam_owner": so, "carry_out":
            [{"node": "tray", "state": "lit", "direction": "up"}]})
        _write_unit(root, 2, ["B010"], {"seam_owner": so, "carry_in":
            [{"node": "tray", "state": "lit", "direction": "down"}]})
    run("planted H4 carry direction contradiction (r-2406)",
        carry_direction_contradiction, ["H4"])

    # Extra-key gate plants 2026-12-19 (exit 0 before the fix).
    run("planted H6 seam_owner entry extra key",
        lambda r: (_write_unit(r, 1, ["B009"], {"carry_out": carry, "seam_owner": [{"beat": "B009", "owner": "unit-01", "weight": 3}]}),
                   _write_unit(r, 2, ["B010"], {"carry_in": carry, "seam_owner": [{"beat": "B009", "owner": "unit-01", "weight": 3}]})),
        ["H6"])
    run("planted H6 seam_owner junk mixed with good",
        lambda r: (_write_unit(r, 1, ["B009"], {"carry_out": carry, "seam_owner": ["junk", {"beat": "B009", "owner": "unit-01"}]}),
                   _write_unit(r, 2, ["B010"], {"carry_in": carry, "seam_owner": [{"beat": "B009", "owner": "unit-01"}]})),
        ["H6"])
    run("planted H4 carry direction stub null",
        _r16([{"node": "tray", "state": "lit", "direction": None}]), ["H4"])
    run("planted H4 carry tag placeholder TBD",
        _r16([{"node": "tray", "state": "lit", "tag": "TBD"}]), ["H4"])

    failed = 0
    for name, ok, got, want in cases:
        print("%s %s (got %s, want %s)" % ("PASS" if ok else "FAIL", name, got, want))
        failed += 0 if ok else 1
    print("selftest: %d/%d passed" % (len(cases) - failed, len(cases)))
    return 1 if failed else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--plans", default=PLANS)
    ap.add_argument("--units", default="1-14", help="range LO-HI, seams LO..HI-1")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args(argv)
    if args.selftest:
        return selftest()
    try:
        lo, hi = (int(x) for x in args.units.split("-"))
        if lo < 1 or hi <= lo:
            raise ValueError("units range %s checks no seams" % args.units)
        findings, seams = check(args.plans, lo, hi)
    except (ValueError, KeyError, TypeError, IndexError, AttributeError, OSError, RecursionError, json.JSONDecodeError) as exc:
        print("hinge_check: unreadable data: %s" % exc, file=sys.stderr)
        return 2
    for f in findings:
        print(json.dumps(f))
    print(json.dumps({"summary": {"seams_checked": seams, "findings": len(findings)}}),
          file=sys.stderr)
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
