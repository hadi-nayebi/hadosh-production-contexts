"""Tests for check_text_overlap.py (U3-TEXT-OVERLAP-CHECK-2, gap G6).

Reference: approved Unit 2 GEN evaluated dump (unit2-build/dump/gen.*,
locked Dec 25 2026) -- every Ink FONT label (no '#' instance copies) with
its plaque parent as card, derived through table_from_eval_dump.
half_extents are declared from the FONT body in unit2-build/spec/
layout.json (hx = 0.30*len(body)+0.1 local units, hy = 0.38: generous,
~25 px/char at the settled size; the eval dump records no bound_box, so
extents are a declared input -- see check docstring). full_scale is
derived settled (modal present-frame scale per axis, kit/drawn_opacity)
for cards and texts alike -- never the pulse peak (B013 Twice pulses
to 1.042; REV-U3-TEXT-OVERLAP-CHECK-2 flag). Open fractions come from
kit/drawn_opacity with the Unit 2 fades spec. Measured on this data:
no text pair overlaps (generous
boxes), text presence == card presence, drawn fractions track the card.

Known-bad, constructed from the same Unit 2 table per the brief:
  * 'Ink | canoe' shifted 30 frames earlier -> present before its card
    (ordering must fail, naming it);
  * 'Ink | yacht' boxes moved onto 'Ink | canoe' boxes on co-present
    frames -> overlap must fail, naming the pair.
Plus synthetic ordering/overlap cases (screenshot 11 shape: bracket at
full size while its card is 0.4 open; round-2: alpha-0 ghost overlapping
a drawn text passes, text 0.89 with card 0.0 fails the tracking rule,
same-slot crossfade fails by stated policy), malformed-input refusals,
builder
refusals, a projection cross-check against kit/spec_eval.project, and
the known-bad shape catalogue (ops/known_bad_shapes.assert_all_fail).
"""
import copy
import json

import numpy as np
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
from check_text_overlap import (check_text_overlap, load_eval_dump,
                                table_from_eval_dump)

fails = []


def expect(name, table, ok, needle=None):
    got, problems = check_text_overlap(table)
    good = got == ok and (needle is None
                          or any(needle in p for p in problems))
    print(("PASS " if good else "FAIL ") + name +
          ("" if good else f"  ok={got} problems={problems[:4]}"))
    if not good:
        fails.append(name)


def row(name, kind, card, pres, box, opn):
    return {"name": name, "kind": kind, "card": card,
            "pres": pres, "box": box, "open": opn,
            "full_scale": [1.0, 1.0]}


# Synthetic: 20 frames. Card opens f1-10 (0.1..1.0); its bracket child
# grows with it (drawn fraction tracks); a second text sits clear.
N = 20
card_open = [min(1.0, (j + 1) / 10) for j in range(N)]
SYNTH = {
    "res": [1280, 720], "frame_start": 1, "frame_end": N,
    "drawn_epsilon": 0.05, "track_tol": 0.02, "overlap_tol_px": 1.0, "element_count": 3,
    "elements": [
        row("Card | [6, 2]", "card", None, [1] * N,
            [[100, 100, 300, 160]] * N, card_open),
        row("Bracket | [6, 2]", "bracket", "Card | [6, 2]", [1] * N,
            [[120, 115, 280, 145]] * N, list(card_open)),
        row("Ink | canoe", "text", None, [0] * 5 + [1] * 15,
            [None] * 5 + [[500, 300, 620, 330]] * 15,
            [0.0] * 5 + [1.0] * 15),
    ],
}
expect("synthetic reference passes", SYNTH, True)

t = copy.deepcopy(SYNTH)
t["elements"][1]["open"] = [1.0] * N  # bracket full size, card still opening
expect("screenshot 11 shape: bracket ahead of card fails", t, False,
       "Bracket | [6, 2]")

t = copy.deepcopy(SYNTH)
t["elements"][1]["pres"] = [1] * N
t["elements"][0]["pres"] = [0] * 3 + [1] * (N - 3)
t["elements"][0]["open"] = [0.0] * 3 + t["elements"][0]["open"][3:]
t["elements"][0]["box"] = [None] * 3 + [[100, 100, 300, 160]] * (N - 3)
expect("text present while card absent fails", t, False, "absent")

t = copy.deepcopy(SYNTH)
t["elements"][2]["box"] = [None] * 5 + [[200, 120, 320, 150]] * 15
expect("overlapping texts fail", t, False, "overlaps")

t = copy.deepcopy(SYNTH)
# Touching within tolerance (0.5 px) is not an overlap.
t["elements"][2]["box"] = [None] * 5 + [[279.5, 115, 400, 145]] * 15
expect("touching within tolerance passes", t, True)

# Round 2 (REV-U3-TEXT-OVERLAP-CHECK): drawn visibility, tracking rule.
t = copy.deepcopy(SYNTH)
# Ghost: canoe full-size box on top of the bracket, alpha/scale 0.
t["elements"][2]["pres"] = [1] * N
t["elements"][2]["box"] = [[120, 115, 280, 145]] * N
t["elements"][2]["open"] = [0.0] * N
expect("ghost (open 0) overlapping drawn text passes", t, True)

t = copy.deepcopy(SYNTH)
t["elements"][2]["pres"] = [1] * N
t["elements"][2]["box"] = [[120, 115, 280, 145]] * N
t["elements"][2]["open"] = [0.05] * N  # at epsilon: not drawn
expect("at drawn_epsilon boundary passes", t, True)
t["elements"][2]["open"] = [0.051] * N  # just drawn, overlapping
expect("just above drawn_epsilon overlapping fails", t, False, "overlaps")

t = copy.deepcopy(SYNTH)
# Ghost text whose card is absent: invisible, ordering does not judge it.
t["elements"][1]["open"] = [0.0] * N
t["elements"][0]["pres"] = [0] * N
t["elements"][0]["box"] = [None] * N
t["elements"][0]["open"] = [0.0] * N
expect("ghost text with absent card passes", t, True)

t = copy.deepcopy(SYNTH)
# The round-1 hole: text drawn 0.89, card 0.0 open -- passed the old
# 0.9 threshold, fails tracking.
t["elements"][1]["open"] = [0.89] * N
t["elements"][0]["open"] = [0.0] * N
expect("text 0.89 with card 0.0 fails tracking", t, False,
       "Bracket | [6, 2]")

t = copy.deepcopy(SYNTH)
# Within track_tol of the card passes; beyond it fails.
t["elements"][1]["open"] = [min(1.0, c + 0.02) for c in card_open]
expect("text ahead by exactly track_tol passes", t, True)
t["elements"][1]["open"] = [min(1.0, c + 0.021) for c in card_open]
expect("text ahead beyond track_tol fails", t, False, "ahead of its card")

t = copy.deepcopy(SYNTH)
# Same-slot crossfade: both texts half-drawn on the same box. Policy:
# no exemption -- superimposed words are illegible.
t["elements"][1]["open"] = [0.5] * N
t["elements"][0]["open"] = [1.0] * N
t["elements"][2]["pres"] = [1] * N
t["elements"][2]["box"] = [[120, 115, 280, 145]] * N
t["elements"][2]["open"] = [0.5] * N
expect("same-slot crossfade fails (stated policy)", t, False, "overlaps")

t = copy.deepcopy(SYNTH)
# Drawn text, card present but itself a ghost (open 0): tracking fails.
t["elements"][1]["open"] = [0.5] * N
t["elements"][0]["open"] = [0.0] * N
expect("drawn text over ghost card fails", t, False, "ahead of its card")

# Malformed inputs fail by name, never silently skip.
for name, mut, needle in [
    ("missing top key", lambda t: t.pop("elements"), "missing"),
    ("unknown top key", lambda t: t.update(elemnts=[]), "unknown"),
    ("empty elements", lambda t: t.update(elements=[], element_count=0),
     "nothing was checked"),
    ("count mismatch", lambda t: t.update(element_count=2), "dropped"),
    ("duplicate name",
     lambda t: t["elements"].append(copy.deepcopy(t["elements"][2])),
     "duplicate"),
    ("kind spelling", lambda t: t["elements"][1].update(kind="Bracket"),
     "kind"),
    ("card ref missing",
     lambda t: t["elements"][1].update(card="Card | nope"), "not in elements"),
    ("card ref not a card",
     lambda t: t["elements"][1].update(card="Ink | canoe"), "not 'card'"),
    ("bool pres", lambda t: t["elements"][1]["pres"].__setitem__(0, True),
     "pres"),
    ("pres 255 absent",
     lambda t: t["elements"][1]["pres"].__setitem__(0, 255), "pres"),
    ("NaN box",
     lambda t: t["elements"][1]["box"].__setitem__(
         0, [0, 0, float("nan"), 10]), "box"),
    ("drawn no box",
     lambda t: (t["elements"][1].update(open=[1.0] * N),
                t["elements"][1]["box"].__setitem__(0, None)), "box"),
    ("stale box hidden",
     lambda t: t["elements"][2]["box"].__setitem__(0, [0, 0, 10, 10]),
     "stale"),
    ("NaN open",
     lambda t: t["elements"][0]["open"].__setitem__(0, float("nan")), "open"),
    ("short pres list",
     lambda t: t["elements"][1].update(pres=[1] * (N - 1)), "entries"),
    ("epsilon negative", lambda t: t.update(drawn_epsilon=-0.1),
     "drawn_epsilon"),
    ("epsilon declares away check", lambda t: t.update(drawn_epsilon=0.9),
     "drawn_epsilon"),
    ("track_tol declares away check", lambda t: t.update(track_tol=0.9),
     "track_tol"),
    ("overlap_tol declares away check",
     lambda t: t.update(overlap_tol_px=10000), "overlap_tol_px"),
    ("hidden but open",
     lambda t: t["elements"][2]["open"].__setitem__(0, 1.0), "hidden"),
    ("full_scale one axis",
     lambda t: t["elements"][0].update(full_scale=[1.0]), "full_scale"),
    ("bool track_tol", lambda t: t.update(track_tol=True), "track_tol"),
    ("single text checks nothing",
     lambda t: t.update(elements=t["elements"][:2], element_count=2),
     "overlap rule checks nothing"),
]:
    t = copy.deepcopy(SYNTH)
    mut(t)
    if name == "duplicate name":
        t["element_count"] = 4
    expect(f"malformed: {name}", t, False, needle)

# Known-bad shape catalogue on a 2-frame base (same shape, fewer sites).
# Survivors allowed only where the mutant is equivalent by construction,
# each named (shape, label) with its reason; a stale allow raises.
from known_bad_shapes import assert_all_fail
CAT = {
    "res": [1280, 720], "frame_start": 1, "frame_end": 2,
    "drawn_epsilon": 0.05, "track_tol": 0.02, "overlap_tol_px": 1.0, "element_count": 3,
    "elements": [
        row("Card | [6, 2]", "card", None, [1, 1],
            [[100, 100, 300, 160]] * 2, [1.0, 1.0]),
        row("Bracket | [6, 2]", "bracket", "Card | [6, 2]", [1, 1],
            [[120, 115, 280, 145]] * 2, [1.0, 1.0]),
        row("Ink | canoe", "text", None, [1, 1],
            [[500, 300, 620, 330]] * 2, [1.0, 1.0]),
    ],
}
_allow = []
for _i in range(3):
    for _j in (0,):  # catalogue probes the first identical box row
        for _c in range(4):
            _lab = f"elements.{_i}.box.{_j}.{_c}"
            _allow.append(("bool_fraction_as_int", f"{_lab} int -> +0.5",
                           "box coords are float px; fractional is valid"))
            _allow.append(("proof_not_content_bound",
                           f"{_lab} data mutated, proof untouched",
                           "no proof field; the geometry is the claim and "
                           "the mutated box still satisfies both rules"))
            for _x in ("x(1+0.0005)", "x(1+0.004)"):
                _allow.append(("tolerance_perturbation",
                               f"{_lab} value {_x}",
                               "perturbation inside the overlap tolerance"))
    for _j in range(2):
        _lab = f"elements.{_i}.open.{_j}"
        if _i != 1:  # bracket open mutation is killed by tracking now
            _allow.append(("proof_not_content_bound",
                           f"{_lab} data mutated, proof untouched",
                           "mutated fraction stays drawn; rules hold"))
        for _x in ("x(1+0.0005)", "x(1+0.004)"):
            _allow.append(("tolerance_perturbation", f"{_lab} value {_x}",
                           "perturbation inside the track_tol margin"))
for _i, _name in ((1, "Bracket | [6, 2]"), (2, "Ink | canoe")):
    _allow.append(("proof_not_content_bound",
                   f"elements.{_i}.name data mutated, proof untouched",
                   "text name is a label; card reference is by the card "
                   "field, geometry carries the claim"))
    for _v in ("'FOO'", f"'{_name.upper()}'", f"' {_name} '",
               f"'{_name}+x'"):
        _allow.append(("enum_and_spelling",
                       f"elements.{_i}.name string -> {_v}",
                       "text name is a label, no vocabulary"))
_allow.append(("proof_not_content_bound",
               "overlap_tol_px data mutated, proof untouched",
               "mutated tolerance still below every box gap"))
for _i in range(3):
    for _c in range(2):
        _lab = f"elements.{_i}.full_scale.{_c}"
        _allow.append(("proof_not_content_bound",
                       f"{_lab} data mutated, proof untouched",
                       "full_scale is recorded settled evidence; the "
                       "open fractions carry the claim"))
        for _x in ("x(1+0.0005)", "x(1+0.004)"):
            _allow.append(("tolerance_perturbation",
                           f"{_lab} value {_x}",
                           "perturbation inside the track_tol margin"))
for _f in ("drawn_epsilon", "track_tol", "overlap_tol_px"):
    for _x in ("x(1+0.0005)", "x(1+0.004)"):
        _allow.append(("tolerance_perturbation", f"{_f} value {_x}",
                       "perturbation inside the rule margin"))
for _a, _b in ((0, 1), (0, 2), (1, 2)):
    _allow.append(("identity_swap_count_preserving",
                   f"elements entries {_a}/{_b} swapped",
                   "element order carries no meaning; references are "
                   "by name"))
try:
    report = assert_all_fail(
        lambda tb: check_text_overlap(tb)[0], CAT,
        allow_surviving=_allow,
        # Not applicable, with reasons: declared_evidence_skipped (no
        # proof/evidence field; element_count census tested directly),
        # boundary_and_span (frame span tested directly), timestamp_value
        # (integer frames), matrix_improper (no matrices in the table;
        # builder projection cross-checked), extent_vs_origin (boxes are
        # extents, not origins).
        allow_not_applicable=["declared_evidence_skipped",
                              "boundary_and_span", "timestamp_value",
                              "matrix_improper", "extent_vs_origin"])
    print(f"PASS known-bad catalogue ({report})")
except AssertionError as exc:
    print(f"FAIL known-bad catalogue: {exc}")
    fails.append("known-bad catalogue")

# ---- Reference: approved Unit 2 GEN eval dump ---------------------------
header, arrays = load_eval_dump(os.path.join(ROOT, "unit2-build/dump"),
                                "gen")
layout = json.load(open(os.path.join(ROOT, "unit2-build/spec/layout.json")))
objs = layout["objects"]
texts = [k for k in header["keys"] if k.startswith("Ink |")
         and header["types"][k] == "FONT" and "#" not in k]
cards = sorted({objs[t]["parent"] for t in texts})

declared = ([{"name": c, "kind": "card", "card": None,
              "half_extents": [1.0, 0.5]} for c in cards]
            + [{"name": t, "kind": "text", "card": objs[t]["parent"],
                "half_extents": [0.30 * len(objs[t]["data"]["body"]) + 0.1,
                                 0.38]} for t in texts])
u2_fades = json.load(open(os.path.join(ROOT, "unit2-build/spec/fades.json")))
table = table_from_eval_dump(header, arrays, declared,
                             fades_spec=u2_fades)
print(f"Unit 2 GEN reference: {len(texts)} texts, {len(cards)} cards, "
      f"f{table['frame_start']}-{table['frame_end']}")
expect("Unit 2 GEN reference passes", table, True)

# Measured basis for the declared defaults (re-derived here, not copied):
_by = {r["name"]: r for r in table["elements"]}
_maxdiff = max(r["open"][j] - _by[r["card"]]["open"][j]
               for r in table["elements"] if r["kind"] == "text"
               for j in range(len(r["pres"])) if r["pres"][j] == 1)
_ghosts = sum(1 for r in table["elements"] if r["kind"] == "text"
              for j in range(len(r["pres"]))
              if r["pres"][j] == 1 and r["open"][j] < 0.05)
print(f"Unit 2 measured: max text-card open diff {_maxdiff:.3g}, "
      f"ghost text frames (pres=1, open<0.05) {_ghosts}")
good = _maxdiff <= 0.001 and _ghosts == 31
print(("PASS " if good else "FAIL ") +
      "track_tol/epsilon basis measured on Unit 2")
if not good:
    fails.append("measured basis")

# Known-bad 1: canoe drawn at full size 30 frames before its card
# appears (card pres starts f41 in the dump; shift its entrance earlier).
t = copy.deepcopy(table)
canoe = next(r for r in t["elements"] if r["name"] == "Ink | canoe")
first = canoe["pres"].index(1)
assert first == 40, f"canoe first present index {first}, expected 40 (f41)"
for j in range(first - 30, first):
    canoe["pres"][j] = 1
    canoe["box"][j] = list(canoe["box"][first + 30])
    canoe["open"][j] = 1.0
expect("known-bad: canoe drawn before its card (U2 shifted)", t, False,
       "Ink | canoe")

# Known-bad 2: move yacht boxes onto canoe boxes where both present.
t = copy.deepcopy(table)
canoe = next(r for r in t["elements"] if r["name"] == "Ink | canoe")
yacht = next(r for r in t["elements"] if r["name"] == "Ink | yacht")
both = [j for j in range(len(canoe["pres"]))
        if canoe["pres"][j] == 1 and yacht["pres"][j] == 1]
assert both, "canoe/yacht never co-present in Unit 2 GEN"
for j in both:
    yacht["box"][j] = list(canoe["box"][j])
expect("known-bad: yacht moved onto canoe (U2)", t, False, "overlaps")

# Builder refusals.
for name, hdr, decl, needle in [
    ("declared element missing", header,
     declared + [{"name": "Ink | nope", "kind": "text", "card": None,
                  "half_extents": [1, 1]}], "not in dump"),
    ("eval_mode not depsgraph", dict(header, eval_mode="fcurve"),
     declared, "depsgraph"),
    ("camera channel missing",
     dict(header, channels=["camera|lensX" if c == "camera|lens" else c
                            for c in header["channels"]]),
     declared, "camera|lens"),
]:
    try:
        table_from_eval_dump(hdr, arrays, decl)
        print(f"FAIL builder refusal: {name} (no error)")
        fails.append(name)
    except ValueError as exc:
        good = needle in str(exc)
        print(("PASS " if good else "FAIL ") +
              f"builder refusal: {name}" + ("" if good else f"  {exc}"))
        if not good:
            fails.append(name)

# Projection cross-check against kit/spec_eval.project.
sys.path.insert(0, os.path.join(ROOT, "kit"))
from spec_eval import project as kit_project
from check_text_overlap import _project
cam_mw = np.eye(4)
cam_mw[:3, 3] = [0.5, -2.0, 1.5]
p = [0.2, 0.3, 0.9]
a = _project(np.linalg.inv(cam_mw), p, 35.0, 36.0, 1280, 720)
b = kit_project(cam_mw, np.array(p))
good = a is not None and b is not None and \
    abs(a[0] - b[0]) < 1e-9 and abs(a[1] - b[1]) < 1e-9
print(("PASS " if good else "FAIL ") + "projection matches kit/spec_eval")
if not good:
    fails.append("projection cross-check")

# Builder on a synthetic dump: sz_fade gates the open fraction (colour
# alpha does not), pres=255 (key absent) refuses by name, and a fade
# group whose control channel is missing refuses by name.
sys.path.insert(0, os.path.join(ROOT, "kit"))
import drawn_opacity as DO
hdr = {"eval_mode": "depsgraph", "keys": ["Cam", "Card", "Ink"],
       "types": {"Cam": "CAMERA", "Card": "EMPTY", "Ink": "FONT"},
       "camera_key_exact": "Cam", "res": [1280, 720], "frames": [1, 2],
       "channels": ["camera|lens", "camera|sensor_width",
                    DO.channel_name("Card")],
       "shapes": {"pres.u8": [2, 3], "mw.f32": [2, 3, 12],
                  "col.f32": [2, 3, 4], "ch.f32": [2, 3]}}
arr = {"pres": np.ones((2, 3), np.uint8),
       "mw": np.zeros((2, 3, 12)), "col": np.ones((2, 3, 4)),
       "ch": np.array([[35.0, 36.0, 0.8], [35.0, 36.0, 0.0]])}
for _i, _x in ((0, 0.0), (1, 0.0), (2, 0.5)):
    arr["mw"][:, _i] = [1, 0, 0, _x, 0, 1, 0, 0, 0, 0, 1, -5]
arr["mw"][:, 0, 11] = 0.0  # camera at origin
arr["col"][0, 1, 3] = 0.0  # colour alpha 0 must NOT gate GEN opacity
fade_spec = {"groups": [{"id": "F", "control": "Card",
                         "members": ["Card"], "kind": "enter",
                         "first": 1, "last": 2}]}
decl = [{"name": "Card", "kind": "card", "card": None,
         "half_extents": [1, 0.5]},
        {"name": "Ink", "kind": "text", "card": "Card",
         "half_extents": [0.5, 0.3]},
        {"name": "Ink2", "kind": "text", "card": None,
         "half_extents": [0.5, 0.3]}]
try:
    table_from_eval_dump(hdr, arr, decl, fades_spec=fade_spec)
    print("FAIL builder refusal: Ink2 missing (no error)")
    fails.append("synthetic builder missing")
except ValueError:
    print("PASS builder refusal: synthetic missing element")
# Check sz_fade directly on the card row of a 2-element build.
tb = table_from_eval_dump(hdr, arr, decl[:2], fades_spec=fade_spec)
good = abs(tb["elements"][0]["open"][0] - 0.2) < 1e-9 and tb["elements"][0]["open"][1] == 1.0
print(("PASS " if good else "FAIL ") +
      f"sz_fade gates card open fraction {tb['elements'][0]['open']}")
if not good:
    fails.append("sz_fade gates open")
# Faded card under visible text: card dissolved (sz_fade 1) while the
# text is drawn -- ordering must fail, not read the card open.
arr_faded = dict(arr, ch=np.array([[35.0, 36.0, 1.0],
                                   [35.0, 36.0, 1.0]]))
tb = table_from_eval_dump(hdr, arr_faded, decl[:2], fades_spec=fade_spec)
expect("faded card under visible text fails ordering",
       dict(tb, element_count=3, elements=tb["elements"] + [
           row("Ink | other", "text", None, [1, 1],
               [[900, 100, 1000, 130]] * 2, [1.0, 1.0])]),
       False, "ahead of its card")
# Missing control channel refuses by name.
hdr_nochan = dict(hdr, channels=["camera|lens", "camera|sensor_width"],
                  shapes=dict(hdr["shapes"], **{"ch.f32": [2, 2]}))
arr_nochan = dict(arr, ch=arr["ch"][:, :2])
try:
    table_from_eval_dump(hdr_nochan, arr_nochan, decl[:2],
                         fades_spec=fade_spec)
    print("FAIL builder refusal: missing control channel (no error)")
    fails.append("missing control channel")
except ValueError as exc:
    good = "no channel" in str(exc)
    print(("PASS " if good else "FAIL ") +
          "builder refusal: missing control channel")
    if not good:
        fails.append("missing control channel")
arr["pres"][1, 2] = 255
try:
    table_from_eval_dump(hdr, arr, decl[:2], fades_spec=fade_spec)
    print("FAIL builder refusal: pres 255 (no error)")
    fails.append("pres 255")
except ValueError as exc:
    good = "255" in str(exc)
    print(("PASS " if good else "FAIL ") + "builder refusal: pres 255")
    if not good:
        fails.append("pres 255")


print(f"\n{'ALL PASS' if not fails else 'FAILURES: ' + ', '.join(fails)}")
sys.exit(1 if fails else 0)
