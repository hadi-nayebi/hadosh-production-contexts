"""Self-test for check_label_inframe (G7): reference passes, known-bads fail.

Reference 1 (synthetic, exact): camera arcs 40 deg around a card at the
origin; the card turns to face it (rotation only, location fixed).
Reference 2 (approved data): Unit 2 GEN eval dump, three Ink labels
declared in-frame (face_camera false: Unit 2 ink lies on the tray at
~25 deg to the camera, measured; facing is a Unit 3 text-card rule).
Declared half_extents [1.2, 0.5] local font units at scale ~0.17 is a
generous card (~80 px wide projected), wider than the glyph ink; the
measured centre margins were >= 95 px, so the pass is not extent-tuned.
Known-bads: screenshot 13 shapes -- label pushed half out of frame,
rotation frozen while the camera moves, location following the camera --
plus upside-down facing, behind-camera, reflection, and malformed
tables/dumps. Run under cpu.lock (loads the Unit 2 dump slices).
"""
import copy
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
from check_label_inframe import check_label_inframe, load_dump  # noqa: E402

fails = []


def expect(name, table, dump, want_ok, needle=None):
    ok, problems, stats = check_label_inframe(table, dump)
    good = ok == want_ok and (needle is None
                              or any(needle in p for p in problems))
    print(f"{'PASS' if good else 'FAIL'} {name}"
          + ("" if good else f"  ok={ok} problems={problems}"))
    if not good:
        fails.append(name)
    return stats


def look_at(pos, target):
    """Blender camera matrix: -Z toward target, Y up-ish."""
    fwd = np.asarray(target, float) - np.asarray(pos, float)
    fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, [0, 0, 1.0])
    right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    m = np.zeros((3, 4))
    m[:, 0], m[:, 1], m[:, 2], m[:, 3] = right, up, -fwd, pos
    return m


def card(pos, normal, up_hint=(0, 0, 1.0), scale=1.0):
    z = np.asarray(normal, float)
    z /= np.linalg.norm(z)
    x = np.cross(up_hint, z)
    x /= np.linalg.norm(x)
    y = np.cross(z, x)
    m = np.zeros((3, 4))
    m[:, 0], m[:, 1], m[:, 2] = x * scale, y * scale, z * scale
    m[:, 3] = pos
    return m


F = 61
cam_mw, card_mw, flat_mw = [], [], []
for i in range(F):
    a = math.radians(-20 + 40 * i / (F - 1))     # camera arcs 40 deg
    campos = [6 * math.sin(a), -6 * math.cos(a), 1.5]
    cam_mw.append(look_at(campos, [0, 0, 0]))
    card_mw.append(card([0, 0, 0], np.asarray(campos) - [0, 0, 0]))
    flat_mw.append(card([0.8, 0.5, 0], [0, 0, 1], up_hint=(0, 1, 0)))   # lies flat, no facing
DUMP = {
    "keys": ["Camera", "Card | word", "Ink | flat"],
    "types": {"Camera": "CAMERA", "Card | word": "EMPTY",
              "Ink | flat": "FONT"},
    "camera_key_exact": "Camera", "res": [1280, 720],
    "frames": [1, F], "n_frames": F,
    "channels": ["camera|lens", "camera|sensor_width",
                 "camera|shift_x", "camera|shift_y"],
    "mw": np.stack([cam_mw, card_mw, flat_mw], axis=1),
    "pres": np.ones((F, 3), dtype=np.uint8),
    "ch": np.tile([35.0, 36.0, 0.0, 0.0], (F, 1)),
}
TABLE = {
    "margin_px": 8, "max_face_angle_deg": 5, "max_roll_deg": 10,
    "location_tol_u": 0.002, "label_count": 2,
    "labels": [
        {"object": "Card | word", "half_extents": [0.35, 0.12],
         "face_camera": True, "fixed_frames": [1, F]},
        {"object": "Ink | flat", "half_extents": [0.3, 0.1],
         "face_camera": False},
    ],
}
stats = expect("reference synthetic: facing card + flat ink pass",
               TABLE, DUMP, True)
print("  stats:", stats)


def mut_table(fn):
    t = copy.deepcopy(TABLE)
    fn(t)
    return t


def mut_dump(fn):
    d = dict(DUMP)
    d["mw"] = DUMP["mw"].copy()
    d["pres"] = DUMP["pres"].copy()
    d["ch"] = DUMP["ch"].copy()
    fn(d)
    return d


# screenshot 13 shapes
expect("known-bad: label pushed half out of frame",
       TABLE, mut_dump(lambda d: d["mw"].__setitem__(
           (slice(None), 1, slice(None), 3),
           d["mw"][:, 1, :, 3] + [2.6, 0, 0])), False, "margin")
expect("known-bad: rotation frozen while camera arcs 40 deg",
       TABLE, mut_dump(lambda d: d["mw"].__setitem__(
           (slice(None), 1), np.tile(DUMP["mw"][0, 1], (F, 1, 1)))),
       False, "faces")
expect("known-bad: location follows the camera",
       TABLE, mut_dump(lambda d: d["mw"].__setitem__(
           (slice(None), 1, slice(None), 3),
           DUMP["mw"][:, 0, :, 3] * 0.1)), False, "location moves")
expect("known-bad: facing but upside down",
       TABLE, mut_dump(lambda d: d["mw"].__setitem__(
           (slice(None), 1, slice(None), slice(0, 2)),
           -DUMP["mw"][:, 1, :, 0:2])), False, "rolled")
expect("known-bad: card behind camera",
       TABLE, mut_dump(lambda d: d["mw"].__setitem__(
           (slice(None), 1, slice(None), 3), [0, -9, 1.5])),
       False, "behind")
expect("known-bad: reflection matrix (det -1)",
       TABLE, mut_dump(lambda d: d["mw"].__setitem__(
           (slice(None), 1, slice(None), 0), -DUMP["mw"][:, 1, :, 0])),
       False, "improper")
expect("known-bad: NaN matrix on present frame",
       TABLE, mut_dump(lambda d: d["mw"].__setitem__((10, 1, 0, 0), np.nan)),
       False, "non-finite")
expect("known-bad: pres value 7",
       TABLE, mut_dump(lambda d: d["pres"].__setitem__((5, 1), 7)),
       False, "pres values")
expect("known-bad: label never present",
       TABLE, mut_dump(lambda d: d["pres"].__setitem__((slice(None), 1), 0)),
       False, "never present")
expect("known-bad: nonzero camera shift refused, not misprojected",
       TABLE, mut_dump(lambda d: d["ch"].__setitem__((slice(None), 2), 0.1)),
       False, "shift_x")
expect("known-bad: lens channel missing",
       TABLE, mut_dump(lambda d: d.update(
           channels=["camera|sensor_width", "x", "y", "z"])),
       False, "camera|lens")
expect("known-bad: duplicate dump keys",
       TABLE, mut_dump(lambda d: d.update(
           keys=["Camera", "Card | word", "Card | word"])),
       False, "duplicates")
# malformed tables
expect("duplicate label row fails",
       mut_table(lambda t: t["labels"].append(dict(t["labels"][0]))),
       DUMP, False, "duplicate")
expect("dropped row fails on label_count",
       mut_table(lambda t: t["labels"].pop()), DUMP, False, "label_count")
expect("declared object absent from dump fails",
       mut_table(lambda t: t["labels"][0].update(object="Card | ghost")),
       DUMP, False, "not in dump keys")
expect("unknown key fails (misspelling)",
       mut_table(lambda t: t["labels"][0].update(half_extent=[0.3, 0.1])),
       DUMP, False, "unknown key")
expect("bool margin fails",
       mut_table(lambda t: t.update(margin_px=True)), DUMP, False, "margin_px")
expect("bool half_extent fails",
       mut_table(lambda t: t["labels"][0].update(half_extents=[True, 0.1])),
       DUMP, False, "half_extents")
expect("NaN angle limit fails",
       mut_table(lambda t: t.update(max_face_angle_deg=float("nan"))),
       DUMP, False, "max_face_angle_deg")
expect("face_camera not bool fails",
       mut_table(lambda t: t["labels"][0].update(face_camera="yes")),
       DUMP, False, "face_camera")
expect("subject span outside dump fails",
       mut_table(lambda t: t["labels"][0].update(subject_frames=[1, 999])),
       DUMP, False, "subject_frames")
expect("empty labels fails",
       mut_table(lambda t: t.update(labels=[], label_count=0)),
       DUMP, False, "empty")
expect("non-dict table fails", [1, 2], DUMP, False, "not an object")
# margin actually bites: reference worst margin is finite; demand more
expect("margin larger than worst corner margin fails",
       mut_table(lambda t: t.update(margin_px=600)), DUMP, False, "margin")

# approved Unit 2 GEN reference
u2 = load_dump(os.path.expanduser(
    "~/workspace/projects/section-zero-blender/unit2-build/dump"), "gen")
u2_table = {
    "margin_px": 8, "max_face_angle_deg": 5, "max_roll_deg": 10,
    "location_tol_u": 0.002, "label_count": 3,
    "labels": [
        {"object": "Ink | canoe.002", "half_extents": [1.2, 0.5],
         "face_camera": False, "subject_frames": [1519, 2748],
         "fixed_frames": [2000, 2748]},
        {"object": "Ink | yacht", "half_extents": [1.2, 0.5],
         "face_camera": False, "subject_frames": [78, 436]},
        {"object": "Ink | c. 1600", "half_extents": [1.2, 0.5],
         "face_camera": False, "subject_frames": [1755, 2748]},
    ],
}
stats = expect("reference Unit 2 GEN ink labels in frame, location fixed",
               u2_table, u2, True)
print("  U2 stats:", stats)

# known-bad catalogue over the table (dump held fixed). Survivors are
# equivalent mutants, allowed by exact (shape, label) + reason: deleting
# the OPTIONAL fixed_frames (location check is opt-in per label; the
# camera-following known-bad above proves it when declared), fractional
# limits (margin/angles are numbers, not pixel counts), and limit/extent
# perturbations that stay inside the reference's measured headroom
# (worst margin 320 px vs 8 px limit; face angle 0.0 vs 5 deg).
from known_bad_shapes import assert_all_fail  # noqa: E402
_allow = [
    ("missing_vs_empty", "labels.0.fixed_frames deleted",
     "optional field; fixed-location check opt-in per label"),
    ("declared_evidence_skipped", "labels.0.fixed_frames evidence deleted",
     "optional field; see above"),
    ("set_equality_both_ways", "labels.0.fixed_frames container/entry deleted",
     "optional field; see above"),
]
for _f in ("margin_px", "max_face_angle_deg", "max_roll_deg"):
    _allow.append(("bool_fraction_as_int", f"{_f} int -> +0.5",
                   "limit is a number, fractional values are valid"))
for _f in ("max_face_angle_deg", "max_roll_deg"):
    for _d in ("-1", "+1"):
        _allow.append(("boundary_and_span", f"{_f} limit {_d}",
                       "reference angle 0.0 deg, limit move stays inside bound"))
for _f in ("margin_px", "max_face_angle_deg", "max_roll_deg",
           "location_tol_u", "labels.0.half_extents.0",
           "labels.0.half_extents.1", "labels.1.half_extents.0",
           "labels.1.half_extents.1"):
    _allow.append(("proof_not_content_bound",
                   f"{_f} data mutated, proof untouched",
                   "numeric limit/extent; small mutation inside headroom"))
    for _x in ("x(1+0.0005)", "x(1+0.004)"):
        _allow.append(("tolerance_perturbation", f"{_f} value {_x}",
                       "perturbation inside measured headroom"))
try:
    report = assert_all_fail(
        lambda t: check_label_inframe(t, DUMP)[0], TABLE,
        allow_surviving=_allow,
        # Not applicable, with reasons: duplicate_keep_last (no name-keyed
        # dict in the table; duplicate rows and dump keys tested above),
        # identity_swap_count_preserving (object names key into the dump;
        # a swapped name reads the wrong object and fails facing/margin),
        # matrix_improper (no matrices in the table; dump reflection
        # tested above), extent_vs_origin (half_extents ARE the extent;
        # corner projection tested above), timestamp_value (integer
        # frames, no timestamps).
        allow_not_applicable=["duplicate_keep_last",
                              "identity_swap_count_preserving",
                              "matrix_improper", "extent_vs_origin",
                              "timestamp_value"])
    print(f"PASS known-bad catalogue: {report}")
except Exception as exc:  # noqa: BLE001
    print(f"FAIL known-bad catalogue: {exc}")
    fails.append("catalogue")

print("ALL PASS" if not fails else f"FAILURES: {fails}")
sys.exit(1 if fails else 0)
