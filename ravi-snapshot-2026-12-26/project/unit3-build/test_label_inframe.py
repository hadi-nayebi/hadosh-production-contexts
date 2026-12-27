"""Self-test for check_label_inframe round 2 (G7, U3-LABEL-INFRAME-2).

References that must PASS:
  R1 perfect cards of every facing type (screen / point / axial world-Z /
     none) at centre, the four edges and the four corners of the
     graphics-safe area, camera at 30 deg elevation, 35 mm lens / 36 mm
     sensor (the reviewer's construction, REV-U3-LABEL-INFRAME).
  R2 the same four types built perfectly on every frame of a 40 deg
     camera orbit at 30 deg elevation, world location fixed.
  R3 the R1 scene at the 512x288 draft resolution (margins scale with res).
  R4 approved Unit 2 GEN eval dump: all 16 "Ink | ..." labels (facing none,
     they lie on the tray), rects derived from the font files (glyph
     bounds x advance widths, calibrated by the Blender-measured cap
     ratios in kit/labels.py), checked at the 5% graphics-safe default,
     with full-size frames reported per label.
Known-bads that must FAIL by name: rotation frozen during the orbit (each
type), label half out of frame, location following the camera, upside-
down card (each type), a card declared with the wrong facing type at the
frame edge, axial axis reversed, per-axis margin (50 px from the right
fails, 50 px from the top passes, 30 px from the top fails), a U2 label
pushed out of frame on its full-size frames only, and malformed
tables/dumps. Then the known-bad catalogue (ops/known_bad_shapes.
assert_all_fail) over the R2 table. Projection is re-proven equal to
kit/spec_eval.project on the U2 camera. Run under cpu.lock (reads Unit 2
dump columns).
"""
import copy
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(PROJ, "kit"))
sys.path.insert(0, os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
from check_label_inframe import check_label_inframe, load_dump  # noqa: E402

fails = []
W, H = 1280, 720
LENS, SENSOR = 35.0, 36.0
FPX = LENS / SENSOR * W


def expect(name, table, dump, want_ok, needle=None):
    ok, problems, stats = check_label_inframe(table, dump)
    good = ok == want_ok and (needle is None
                              or any(needle in p for p in problems))
    print(f"{'PASS' if good else 'FAIL'} {name}"
          + ("" if good else f"  ok={ok} problems={problems[:4]}"))
    if not good:
        fails.append(name)
    return ok, problems, stats


def look_at(pos, target):
    """Blender camera matrix: -Z toward target, +Y up."""
    pos = np.asarray(pos, float)
    fwd = np.asarray(target, float) - pos
    fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, [0, 0, 1.0])
    right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    m = np.zeros((3, 4))
    m[:, 0], m[:, 1], m[:, 2], m[:, 3] = right, up, -fwd, pos
    return m


def frame_from(z, y, pos, scale=1.0):
    """Card matrix with face normal z and up y (y made square to z)."""
    z = np.asarray(z, float) / np.linalg.norm(z)
    y = np.asarray(y, float) - z * np.dot(y, z)
    y /= np.linalg.norm(y)
    x = np.cross(y, z)
    m = np.zeros((3, 4))
    m[:, 0], m[:, 1], m[:, 2], m[:, 3] = x * scale, y * scale, z * scale, pos
    return m


def perfect(kind, pos, cam, axis=(0, 0, 1.0)):
    """The card a correct constraint builds for this facing type."""
    cam_pos, cam_up, cam_back = cam[:, 3], cam[:, 1], cam[:, 2]
    if kind == "screen":            # Copy Rotation of the camera
        return frame_from(cam_back, cam_up, pos)
    to_cam = cam_pos - np.asarray(pos, float)
    if kind == "point":             # Damped Track to camera, up = cam up
        return frame_from(to_cam, cam_up, pos)
    if kind == "axial":             # Locked Track about axis
        a = np.asarray(axis, float) / np.linalg.norm(axis)
        h = to_cam - a * np.dot(to_cam, a)
        return frame_from(h, a, pos)
    # none: lies flat on the tray, faces world +Z
    return frame_from([0, 0, 1.0], [0, 1.0, 0], pos)


def make_dump(cams, cards, names, res=(W, H)):
    F = len(cams)
    mw = np.stack([np.stack([c] + [cd[f] for cd in cards])
                   for f, c in enumerate(cams)])
    return {"keys": ["Camera"] + names,
            "types": dict({"Camera": "CAMERA"}, **{n: "MESH" for n in names}),
            "camera_key_exact": "Camera", "res": [float(res[0]),
                                                  float(res[1])],
            "frames": [1, F], "n_frames": F,
            "channels": ["camera|lens", "camera|sensor_width",
                         "camera|shift_x", "camera|shift_y"],
            "mw": mw, "pres": np.ones((F, len(names) + 1), np.uint8),
            "ch": np.tile([LENS, SENSOR, 0.0, 0.0], (F, 1))}


RECT = [-0.05, -0.02, 0.05, 0.02]          # ~27 x 11 px at depth 4.62
TYPES = ("screen", "point", "axial", "none")


def row(name, kind, fixed, **kw):
    r = {"object": name, "rect": list(RECT), "facing": kind}
    if kind == "axial":
        r["axis"] = [0, 0, 1]
    if kind != "none" or fixed:
        r["fixed_frames"] = list(fixed)
    r.update(kw)
    return r


# ---- R1: perfect cards at centre / edges / corners, static camera ------
CAMPOS = np.array([0, -4.0, 4.0 * math.tan(math.radians(30))])
CAM = look_at(CAMPOS, [0, 0, 0])            # 30 deg elevation
DEPTH = 4.62
mxp, myp = 0.05 * W, 0.05 * H
INSET = 30.0                                # px inside the safe edge
xs = {"l": mxp + INSET, "c": W / 2, "r": W - mxp - INSET}
ys = {"t": myp + INSET, "c": H / 2, "b": H - myp - INSET}


def at_pixel(px, py, depth=DEPTH, cam=CAM):
    R, U, B = cam[:, 0], cam[:, 1], -cam[:, 2]
    return (cam[:, 3] + B * depth + R * (px - W / 2) / FPX * depth
            + U * (H / 2 - py) / FPX * depth)


names, cards, rows = [], [], []
for yk, py in ys.items():
    for xk, px in xs.items():
        pos = at_pixel(px, py)
        for kind in TYPES:
            n = f"{kind}@{yk}{xk}"
            m = perfect(kind, pos, CAM)
            names.append(n)
            cards.append([m, m])
            rows.append(row(n, kind, [1, 2]))
R1_DUMP = make_dump([CAM, CAM], cards, names)
R1 = {"location_tol_u": 0.002, "label_count": len(rows), "labels": rows}
ok, _, st = expect("R1 perfect screen/point/axial/none cards at centre, "
                   "4 edges, 4 corners (30 deg elev, 35/36 mm) pass",
                   R1, R1_DUMP, True)
if ok:
    worst = {k: max(v.get(f"max_{a}", 0) for v in st.values()
                    if v["facing"] == k for a in ("normal_deg", "roll_deg",
                                                  "axis_deg"))
             for k in TYPES[:3]}
    print(f"  R1 max facing error per type (deg): {worst}; closest corner "
          f"{min(v['worst_slack_px'] for v in st.values()):.1f} px inside")
    for k, v in worst.items():
        if v > 1e-4:
            fails.append(f"R1 {k} perfect card measured {v} deg, not 0")


def retype(base, obj, **kw):
    t = copy.deepcopy(base)
    for r in t["labels"]:
        if r["object"] == obj:
            r.update(kw)
    return t


expect("known-bad: screen-built card at right edge declared point fails",
       retype(R1, "screen@cr", facing="point"), R1_DUMP, False,
       "point-facing normal error")
expect("known-bad: point-built card at top edge declared screen fails",
       retype(R1, "point@tc", facing="screen"), R1_DUMP, False,
       "screen-facing normal error")
t = retype(R1, "axial@cc", facing="screen")
for r in t["labels"]:
    if r["object"] == "axial@cc":
        r.pop("axis")
expect("known-bad: upright axial card declared screen fails at 30 deg "
       "elevation", t, R1_DUMP, False, "screen-facing")
expect("known-bad: axial card with reversed axis (upside down) fails",
       retype(R1, "axial@cc", axis=[0, 0, -1]), R1_DUMP, False,
       "axial-facing axis error")

# ---- R3: same scene at draft resolution ---------------------------------
R3_DUMP = dict(R1_DUMP, res=[512.0, 288.0])
_, _, st3 = expect("R3 R1 scene at 512x288 draft res passes (margins "
                   "scale)", R1, R3_DUMP, True)
if st3 and st:
    ratio = (st3["screen@cr"]["worst_slack_px"]
             / st["screen@cr"]["worst_slack_px"])
    print(f"  R3 slack ratio draft/full {ratio:.6f} (expect 0.4)")
    if abs(ratio - 0.4) > 1e-6:
        fails.append("R3 slack did not scale with resolution")

# ---- per-axis margins ---------------------------------------------------
half_px = 0.05 / DEPTH * FPX                # card half-width in px
half_py = 0.02 / DEPTH * FPX


def one_card(px, py, kind="screen"):
    m = perfect(kind, at_pixel(px, py), CAM)
    d = make_dump([CAM, CAM], [[m, m]], ["Card"])
    return {"location_tol_u": 0.002, "label_count": 1,
            "labels": [row("Card", kind, [1, 2])]}, d


t, d = one_card(W - 50 - half_px, H / 2)
expect("known-bad: card 50 px from right edge (inside 64 px safe) fails",
       t, d, False, "right safe edge")
t, d = one_card(W / 2, 50 + half_py)
expect("card 50 px from top edge (outside 36 px safe) passes: margins "
       "are per axis", t, d, True)
t, d = one_card(W / 2, 30 + half_py)
expect("known-bad: card 30 px from top edge fails", t, d, False,
       "top safe edge")
t, d = one_card(W + 0.0, H / 2)
expect("known-bad: label half out of frame (static) fails", t, d, False,
       "right safe edge")

# ---- R2: 40 deg orbit, perfect cards each frame --------------------------
F = 61
ELEV = math.tan(math.radians(30))
orbit = []
for i in range(F):
    a = math.radians(-20 + 40 * i / (F - 1))
    p = np.array([6 * math.sin(a), -6 * math.cos(a), 6 * ELEV])
    orbit.append(look_at(p, [0, 0, 0]))
SPOTS = {"screen": [0.0, 0.0, 0.0], "point": [0.35, 0.2, 0.15],
         "axial": [-0.35, 0.1, 0.0], "none": [0.0, 0.4, 0.0]}
R2_NAMES = [f"Card | {k}" for k in TYPES]
R2_CARDS = [[perfect(k, SPOTS[k], c) for c in orbit] for k in TYPES]
R2_DUMP = make_dump(orbit, R2_CARDS, R2_NAMES)
R2 = {"location_tol_u": 0.002, "label_count": 4,
      "labels": [row(f"Card | {k}", k, [1, F]) for k in TYPES]}
_, _, st2 = expect("R2 perfect cards of each type over a 40 deg orbit "
                   "pass", R2, R2_DUMP, True)
print("  R2 stats:", {k: {a: round(b, 4) if isinstance(b, float) else b
                          for a, b in v.items()} for k, v in st2.items()})


def mut_dump(base, fn):
    d = dict(base)
    d["mw"] = base["mw"].copy()
    d["pres"] = base["pres"].copy()
    d["ch"] = base["ch"].copy()
    fn(d)
    return d


for col, k in enumerate(TYPES, start=1):
    if k == "none":
        continue
    expect(f"known-bad: {k} card rotation frozen while camera orbits "
           f"40 deg fails",
           R2, mut_dump(R2_DUMP, lambda d, c=col: d["mw"].__setitem__(
               (slice(None), c, slice(None), slice(0, 3)),
               np.tile(R2_DUMP["mw"][0, c, :, :3], (F, 1, 1)))),
           False, f"{k}-facing")
    expect(f"known-bad: {k} card upside down (rotated 180 about normal) "
           f"fails",
           R2, mut_dump(R2_DUMP, lambda d, c=col: d["mw"].__setitem__(
               (slice(None), c, slice(None), slice(0, 2)),
               -R2_DUMP["mw"][:, c, :, 0:2])), False, f"{k}-facing")
    expect(f"known-bad: {k} card facing away (rotated 180 about up) fails",
           R2, mut_dump(R2_DUMP, lambda d, c=col: (
               d["mw"].__setitem__((slice(None), c, slice(None), 0),
                                   -R2_DUMP["mw"][:, c, :, 0]),
               d["mw"].__setitem__((slice(None), c, slice(None), 2),
                                   -R2_DUMP["mw"][:, c, :, 2]))),
           False, f"{k}-facing normal error")
expect("none card frozen during orbit passes (not built to face)",
       R2, R2_DUMP, True)
expect("known-bad: location follows the camera fails",
       R2, mut_dump(R2_DUMP, lambda d: d["mw"].__setitem__(
           (slice(None), 1, slice(None), 3),
           R2_DUMP["mw"][:, 0, :, 3] * 0.1)), False, "location moves")
expect("known-bad: label pushed half out of frame during orbit fails",
       R2, mut_dump(R2_DUMP, lambda d: d["mw"].__setitem__(
           (slice(None), 1, slice(None), 3),
           R2_DUMP["mw"][:, 1, :, 3] + [3.7, 0, 0])), False, "safe edge")
expect("known-bad: card behind camera fails",
       R2, mut_dump(R2_DUMP, lambda d: d["mw"].__setitem__(
           (slice(None), 1, slice(None), 3), [0, -9, 1.5])), False,
       "behind")
expect("known-bad: reflection matrix (det -1) fails",
       R2, mut_dump(R2_DUMP, lambda d: d["mw"].__setitem__(
           (slice(None), 1, slice(None), 0), -R2_DUMP["mw"][:, 1, :, 0])),
       False, "improper")
expect("known-bad: NaN matrix on present frame fails",
       R2, mut_dump(R2_DUMP, lambda d: d["mw"].__setitem__((10, 1, 0, 0),
                                                           np.nan)),
       False, "non-finite")
expect("known-bad: pres value 7 fails", R2,
       mut_dump(R2_DUMP, lambda d: d["pres"].__setitem__((5, 1), 7)),
       False, "pres values")
expect("known-bad: label never drawn fails", R2,
       mut_dump(R2_DUMP, lambda d: d["pres"].__setitem__((slice(None), 1),
                                                         0)),
       False, "never drawn")
expect("known-bad: nonzero camera shift refused", R2,
       mut_dump(R2_DUMP, lambda d: d["ch"].__setitem__((slice(None), 2),
                                                       0.1)),
       False, "shift_x")
expect("known-bad: lens channel missing", R2,
       mut_dump(R2_DUMP, lambda d: d.update(
           channels=["camera|sensor_width", "x", "y", "z"])),
       False, "camera|lens")
expect("known-bad: duplicate dump keys", R2,
       mut_dump(R2_DUMP, lambda d: d.update(
           keys=["Camera"] + R2_NAMES[:-1] + [R2_NAMES[0]])),
       False, "duplicates")
expect("known-bad: bool pres dtype refused", R2,
       mut_dump(R2_DUMP, lambda d: d.update(pres=d["pres"].astype(bool))),
       False, "dtype")
# axial with the camera on the axis: facing undefined, refused by name
top = look_at([0, -1e-7, 6], [0, 0, 0])
m = perfect("screen", [0, 0, 0], top)
d = make_dump([top, top], [[m, m]], ["Card"])
expect("known-bad: axial card with camera straight down its axis refused "
       "(undefined)", {"location_tol_u": 0.002, "label_count": 1,
                       "labels": [row("Card", "axial", [1, 2])]},
       d, False, "camera lies on the card's axis")


def mut_table(fn, base=R2):
    t = copy.deepcopy(base)
    fn(t)
    return t


expect("unknown facing type refused by name",
       mut_table(lambda t: t["labels"][0].update(facing="billboard")),
       R2_DUMP, False, "facing 'billboard' is not one of")
expect("missing facing refused",
       mut_table(lambda t: t["labels"][0].pop("facing")),
       R2_DUMP, False, "missing 'facing'")
expect("facing wrong case refused",
       mut_table(lambda t: t["labels"][0].update(facing="Screen")),
       R2_DUMP, False, "is not one of")
expect("axial without axis refused",
       mut_table(lambda t: t["labels"][2].pop("axis")),
       R2_DUMP, False, "axial facing needs axis")
expect("axial zero axis refused",
       mut_table(lambda t: t["labels"][2].update(axis=[0, 0, 0])),
       R2_DUMP, False, "axial facing needs axis")
expect("axis on non-axial row refused",
       mut_table(lambda t: t["labels"][0].update(axis=[0, 0, 1])),
       R2_DUMP, False, "axis applies to axial only")
expect("facing card without fixed_frames refused",
       mut_table(lambda t: t["labels"][1].pop("fixed_frames")),
       R2_DUMP, False, "must declare fixed_frames")
expect("round-1 half_extents key refused by name",
       mut_table(lambda t: t["labels"][0].update(half_extents=[0.1, 0.1])),
       R2_DUMP, False, "round-1 field")
expect("round-1 margin_px key refused by name",
       mut_table(lambda t: t.update(margin_px=8)), R2_DUMP, False,
       "round-1 margin_px")
expect("margin_frac wrong length refused",
       mut_table(lambda t: t.update(margin_frac=[0.05])), R2_DUMP, False,
       "margin_frac")
expect("margin_frac bool refused",
       mut_table(lambda t: t.update(margin_frac=[True, 0.05])), R2_DUMP,
       False, "margin_frac")
expect("margin_frac 0.5 refused",
       mut_table(lambda t: t.update(margin_frac=[0.5, 0.05])), R2_DUMP,
       False, "margin_frac")
expect("facing_limits unknown type refused",
       mut_table(lambda t: t.update(facing_limits={"billboard": {}})),
       R2_DUMP, False, "unknown facing type")
expect("facing_limits unknown key refused",
       mut_table(lambda t: t.update(
           facing_limits={"screen": {"normal": 5}})),
       R2_DUMP, False, "unknown key 'normal'")
expect("facing_limits NaN refused",
       mut_table(lambda t: t.update(
           facing_limits={"axial": {"axis_deg": float("nan")}})),
       R2_DUMP, False, "axis_deg")
expect("facing_limits not an object refused",
       mut_table(lambda t: t.update(facing_limits=5)),
       R2_DUMP, False, "facing_limits 5")
expect("perfect cards measure ~0: 0.001 deg limits still pass",
       mut_table(lambda t: t.update(facing_limits={
           "screen": {"normal_deg": 0.001, "roll_deg": 0.001},
           "point": {"normal_deg": 0.001, "roll_deg": 0.001},
           "axial": {"axis_deg": 0.001, "normal_deg": 0.001}})),
       R2_DUMP, True)
expect("rect min > max refused",
       mut_table(lambda t: t["labels"][0].update(rect=[0.05, -0.02, -0.05,
                                                       0.02])),
       R2_DUMP, False, "rect")
expect("rect bool refused",
       mut_table(lambda t: t["labels"][0].update(rect=[True, -0.02, 0.05,
                                                       0.02])),
       R2_DUMP, False, "rect")
expect("duplicate label row refused",
       mut_table(lambda t: t["labels"].append(dict(t["labels"][0]))),
       R2_DUMP, False, "duplicate")
expect("dropped row fails on label_count",
       mut_table(lambda t: t["labels"].pop()), R2_DUMP, False,
       "label_count")
expect("declared object absent from dump fails",
       mut_table(lambda t: t["labels"][0].update(object="Card | ghost")),
       R2_DUMP, False, "not in dump keys")
expect("subject span outside dump fails",
       mut_table(lambda t: t["labels"][0].update(subject_frames=[1, 999])),
       R2_DUMP, False, "subject_frames")
expect("empty labels fails",
       mut_table(lambda t: t.update(labels=[], label_count=0)),
       R2_DUMP, False, "empty")
expect("non-dict table fails", [1, 2], R2_DUMP, False, "not an object")
expect("bool location_tol fails",
       mut_table(lambda t: t.update(location_tol_u=True)), R2_DUMP, False,
       "location_tol_u")

# ---- R4: approved Unit 2 GEN reference ----------------------------------
from fontTools.ttLib import TTFont  # noqa: E402
import labels as kit_labels  # noqa: E402

U2DIR = os.path.join(PROJ, "unit2-build", "dump")
FONTS = os.path.join(PROJ, "unit2-ravi-v1", "work", "project", "unit-01",
                     "fonts")
# Blender-measured cap height as a fraction of the font size, per font
# (kit/labels.py CAP_RATIO + its comment: Oswald 0.484, Lora 0.479,
# DM Mono 0.566). Glyph units -> Blender units = cap_ratio / (OS/2
# capHeight / unitsPerEm).
CAP = {"Lora Bold": (kit_labels.CAP_RATIO["book"], "Lora_700Bold.ttf"),
       "Oswald Bold": (kit_labels.CAP_RATIO["label"], "Oswald_700Bold.ttf"),
       "DM Mono Regular": (kit_labels.CAP_RATIO["mono"],
                           "DMMono_400Regular.ttf")}


def font_rect(body, font):
    """Local rect of a size-1, align_x CENTER text object from glyph bounds
    and advances. align_y is not recorded in the dump: take the union of
    TOP_BASELINE (baseline at origin) and CENTER, and pad x 5% for unknown
    kerning/letter spacing -- a larger rect is the stricter check."""
    cap_ratio, fname = CAP[font]
    f = TTFont(os.path.join(FONTS, fname))
    upm = f["head"].unitsPerEm
    k = cap_ratio / (f["OS/2"].sCapHeight / upm) / upm
    cmap, hmtx, glyf = f.getBestCmap(), f["hmtx"], f["glyf"]
    adv, ymin, ymax = 0.0, 0.0, 0.0
    for ch in body:
        g = cmap[ord(ch)]
        adv += hmtx[g][0]
        gl = glyf[g]
        if getattr(gl, "numberOfContours", 0):
            ymin, ymax = min(ymin, gl.yMin), max(ymax, gl.yMax)
    hx = adv * k / 2 * 1.05
    hgt = (ymax - ymin) * k
    return [-hx, min(ymin * k, -hgt / 2), hx, max(ymax * k, hgt / 2)]


meta = json.load(open(os.path.join(U2DIR, "dump-FIX1.json")))
ink = {o["name"]: o["data"] for o in meta["objects"]
       if o["name"].startswith("Ink | ") and o["type"] == "FONT"}
u2 = load_dump(U2DIR, "gen")
u2_rows = [{"object": n, "rect": font_rect(dd["body"], dd["font"]),
            "facing": "none"} for n, dd in sorted(ink.items())]
u2_table = {"location_tol_u": 0.002, "label_count": len(u2_rows),
            "labels": u2_rows}
ok, probs, st4 = expect(f"R4 approved Unit 2 GEN: {len(u2_rows)} Ink labels "
                        f"in 5% graphics-safe area", u2_table, u2, True)
for n, s in sorted(st4.items()):
    print(f"  U2 {n:20s} frames {s['frames_checked']:5d} full "
          f"{s['full_size_frames']:5d}  closest "
          f"{s.get('worst_slack_px', float('nan')):7.1f} px "
          f"({s.get('worst_edge')}, f{s.get('worst_frame')})  full-size "
          f"{s.get('worst_slack_full_px', float('nan')):7.1f} px "
          f"({s.get('worst_full_edge')}, f{s.get('worst_full_frame')})")
    if s["full_size_frames"] < 10:
        fails.append(f"R4 {n}: only {s['full_size_frames']} full-size "
                     f"frames exercised")
if len(st4) != len(u2_rows) or len(u2_rows) != 16:
    fails.append(f"R4: {len(st4)} stats for {len(u2_rows)} rows (want 16)")
expect("R4 reference bites: margin 15% per edge fails",
       dict(u2_table, margin_frac=[0.15, 0.15]), u2, False, "safe edge")
# full-size known-bad on real data: push yacht.002 right, settled frames only
cam_j = u2["keys"].index(u2["camera_key_exact"])
j = u2["keys"].index("Ink | yacht.002")
fr_full = st4["Ink | yacht.002"]["worst_full_frame"]
mwb = np.array(u2["mw"][:, [cam_j, j]], dtype=np.float32)
mwb[fr_full - 1:, 1, :, 3] += mwb[fr_full - 1:, 0, :, 0] * 3.0  # 3 u right
keys_b = [u2["camera_key_exact"], "Ink | yacht.002"]
u2_bad = dict(u2, keys=keys_b, mw=mwb,
              pres=np.array(u2["pres"][:, [cam_j, j]]),
              types={k: u2["types"][k] for k in keys_b})
row_y = [r for r in u2_rows if r["object"] == "Ink | yacht.002"][0]
expect(f"known-bad: U2 yacht.002 pushed right of frame from full-size "
       f"f{fr_full} on fails", {"location_tol_u": 0.002, "label_count": 1,
                                 "labels": [row_y]}, u2_bad, False,
       "safe edge")

# projection equals kit/spec_eval.project on the U2 camera
import spec_eval  # noqa: E402
cam_u2 = np.asarray(u2["mw"][:, cam_j], float)
chan = {c: i for i, c in enumerate(u2["channels"])}
chv = np.asarray(u2["ch"], float)
maxd, n_pts = 0.0, 0
for f in range(0, 2748, 7):
    lens, sens = chv[f, chan["camera|lens"]], chv[f, chan["camera|sensor_width"]]
    M = np.vstack([cam_u2[f], [0, 0, 0, 1]])
    for n in ("Ink | canoe.002", "Ink | yacht", "Ink | c. 1600"):
        p = np.asarray(u2["mw"][f, u2["keys"].index(n)][:, 3], float)
        a = spec_eval.project(M, p, lens=lens, sensor=sens)
        rel = np.linalg.inv(cam_u2[f][:, :3]) @ (p - cam_u2[f][:, 3])
        fp = lens / sens * W
        b = np.array([W / 2 + fp * rel[0] / -rel[2],
                      H / 2 - fp * rel[1] / -rel[2]])
        if a is not None:
            n_pts += 1
            maxd = max(maxd, float(np.abs(np.asarray(a) - b).max()))
good = maxd < 1e-6 and n_pts > 100
print(f"{'PASS' if good else 'FAIL'} projection equals kit/spec_eval."
      f"project on U2 camera: {n_pts} points, max diff {maxd:.2e} px")
if not good:
    fails.append("projection")

# readable-vs-dot: a growing label is gated once it is half its full size
def scaled(kind, px, sc):
    m = perfect(kind, at_pixel(px, H / 2), CAM)
    m[:, :3] *= sc
    return m


grow_t = {"location_tol_u": 0.002, "label_count": 1,
          "labels": [{"object": "Card", "rect": list(RECT),
                      "facing": "none"}]}
expect("entrance dot (3% scale) past the left safe edge passes, then "
       "settles inside", grow_t,
       make_dump([CAM] * 3, [[scaled("none", 20.0, 0.03),
                              scaled("none", W / 2, 1.0),
                              scaled("none", W / 2, 1.0)]], ["Card"]), True)
expect("known-bad: label at 60% size past the left safe edge fails",
       grow_t,
       make_dump([CAM] * 2, [[scaled("none", 20.0, 0.6),
                              scaled("none", W / 2, 1.0)]], ["Card"]),
       False, "60% drawn opacity")

# Drawn opacity (KIT-DRAWN-OPACITY): a label dissolved via sz_fade is
# not drawn, so its off-frame full-size pose is not gated; the same
# pose solid fails. Missing control channel fails by name.
import drawn_opacity as DO  # noqa: E402
fade_spec = {"groups": [{"id": "F", "control": "Card",
                         "members": ["Card"], "kind": "exit",
                         "first": 1, "last": 2}]}
off = scaled("none", 20.0, 1.0)
on = scaled("none", W / 2, 1.0)
d_faded = make_dump([CAM] * 2, [[off, on]], ["Card"])
d_faded["channels"] = d_faded["channels"] + [DO.channel_name("Card")]
d_faded["ch"] = np.column_stack([d_faded["ch"], [1.0, 0.0]])
expect("label dissolved via sz_fade off-frame passes, then settles in",
       dict(grow_t, fades=fade_spec), d_faded, True)
d_solid = make_dump([CAM] * 2, [[off, on]], ["Card"])
d_solid["channels"] = d_solid["channels"] + [DO.channel_name("Card")]
d_solid["ch"] = np.column_stack([d_solid["ch"], [0.0, 0.0]])
expect("known-bad: same off-frame pose solid (sz_fade 0) fails",
       dict(grow_t, fades=fade_spec), d_solid, False, "safe edge")
expect("known-bad: fade group, control channel missing fails by name",
       dict(grow_t, fades=fade_spec),
       make_dump([CAM] * 2, [[on, on]], ["Card"]), False, "no channel")
expect("known-bad: sz_fade channel with no fades spec fails by name",
       grow_t, d_solid, False, "no fade group")
expect("known-bad: drawn_epsilon declares away check",
       dict(grow_t, drawn_epsilon=0.9),
       make_dump([CAM] * 2, [[on, on]], ["Card"]), False,
       "drawn_epsilon")

# ---- known-bad catalogue over the R2 table -------------------------------
from known_bad_shapes import assert_all_fail  # noqa: E402
# Survivors allowed as equivalent mutants, each with its reason:
EQ_OPT = "optional for a facing 'none' row (fixed-location is required " \
         "for screen/point/axial rows, tested above)"
EQ_AXIS = "axis is normalised: scaling [0, 0, 1] keeps the same direction"
EQ_HEAD = "numeric perturbation inside measured headroom (cards >= 30 px " \
          "inside the safe area, location move 0.0 u vs 0.002)"
ALLOW = [("missing_vs_empty", "labels.3.fixed_frames deleted", EQ_OPT),
         ("declared_evidence_skipped", "labels.3.fixed_frames evidence "
          "deleted", EQ_OPT),
         ("set_equality_both_ways", "labels.3.fixed_frames container/entry "
          "deleted", EQ_OPT),
         ("bool_fraction_as_int", "labels.2.axis.2 int -> +0.5", EQ_AXIS),
         ("proof_not_content_bound", "labels.2.axis.2 data mutated, proof "
          "untouched", EQ_AXIS)]
for _x in ("x(1+0.0005)", "x(1+0.004)"):
    ALLOW.append(("tolerance_perturbation", f"labels.2.axis.2 value {_x}",
                  EQ_AXIS))
    ALLOW.append(("tolerance_perturbation", f"location_tol_u value {_x}",
                  EQ_HEAD))
    for _i in range(4):
        for _c in range(4):
            ALLOW.append(("tolerance_perturbation",
                          f"labels.{_i}.rect.{_c} value {_x}", EQ_HEAD))
ALLOW.append(("proof_not_content_bound", "location_tol_u data mutated, "
              "proof untouched", EQ_HEAD))
for _i in range(4):
    for _c in (2, 3):
        ALLOW.append(("proof_not_content_bound", f"labels.{_i}.rect.{_c} "
                      f"data mutated, proof untouched", EQ_HEAD))
# Not applicable, with reasons: duplicate_keep_last (no name-keyed dict;
# duplicate rows and dump keys tested above), identity_swap_count_preserving
# (rows carry different facing types; a swapped name reads another card and
# fails its facing rule -- mis-declared-type known-bads above),
# boundary_and_span (no limits in the R2 table: defaults apply; limits are
# exercised by the 0.001 deg pass and the frozen/upside-down fails),
# timestamp_value (integer frames only), matrix_improper (no matrices in the
# table; dump reflection tested above), extent_vs_origin (rect IS the
# extent; corner projection and full-size known-bad on U2 tested above).
NA = ["duplicate_keep_last", "identity_swap_count_preserving",
      "boundary_and_span", "timestamp_value", "matrix_improper",
      "extent_vs_origin"]
try:
    report = assert_all_fail(
        lambda t: check_label_inframe(t, R2_DUMP)[0], R2,
        allow_surviving=ALLOW, allow_not_applicable=NA)
    print(f"PASS known-bad catalogue: {report}")
except Exception as exc:  # noqa: BLE001
    print(f"FAIL known-bad catalogue: {exc}")
    fails.append("catalogue")

print("ALL PASS" if not fails else f"FAILURES: {fails}")
sys.exit(1 if fails else 0)
