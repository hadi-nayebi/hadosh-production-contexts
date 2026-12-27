"""G7 check (U3-LABEL-INFRAME-2): labels stay in frame and face the camera
the way each one is BUILT to face it.

Screenshot 13 (Dec 24): Unit 4 labels were pushed off frame by a camera
move and their rotation stayed frozen to the old camera. Root cause
(SCREENSHOT-TRACE G7): nothing checked a label rect against the frame, or
its facing against the LIVE camera, per frame. Hadi's world rule
(Dec 24 15:18): text cards may turn to face the camera (rotation only);
their world location and size stay fixed.

Round 1 judged every facing card as one kind (normal points at the camera
position, up near camera up) and so failed correct film (REV-U3-LABEL-
INFRAME, Dec 25): a screen-aligned card 24.8 deg near the right edge, a
perfect point-at card on its roll limit near the top, an upright axial
card 30 deg at 30 deg camera elevation. Billboards come in three
professional kinds (Akenine-Moller et al., Real-Time Rendering, 4th ed.,
sec. 13.6 / 3rd ed. sec. 10.6): screen-aligned (the usual one for text),
viewpoint-oriented, and axial. The facing mode is a construction choice
in the unit spec, so each row DECLARES it and is judged by that rule:

  screen  Copy Rotation of the camera: card face normal || camera +Z
          (toward the viewer), card up || camera +Y.
            normal_deg  angle(face normal, camera +Z)
            roll_deg    angle(card up, camera up)
  point   Damped Track to the camera: face normal -> camera position;
          up = camera up made square to the normal; roll is measured
          ABOUT the face normal (both ups projected onto the card plane),
          so a tilted-but-unrolled card near the frame top is not "rolled".
            normal_deg  angle(face normal, direction to camera)
            roll_deg    angle about the normal between card up and camera up
  axial   Locked Track about a declared world axis (row "axis"): card up
          || +axis; face normal toward the camera as far as the axis
          allows (the camera direction with its axis component removed).
            axis_deg    angle(card up, +axis)
            normal_deg  angle(face normal, camera direction perpendicular
                        to the axis)
  none    not turned to the camera (e.g. ink lying on the tray): no
          facing rule; in-frame and fixed-location rules still apply.

The face normal is cross(card X, card Y) of the evaluated matrix (the
plane the rect lies in), so shear or non-uniform scale cannot fake it.
Limits per type default to DEFAULT_LIMITS (table "facing_limits" may
override, every key checked); unknown/missing facing is refused by name.

In frame: on every READABLE frame (drawn opacity >= 50% -- the shared
kit/drawn_opacity.py model: presence x both-axes scale fraction against
the settled modal full scale x (1 - clamp(sz_fade)) resolved member ->
control -> dump channel from the table's declared fades spec,
KIT-DRAWN-OPACITY; an entrance dot flying in from an off-frame origin
such as the book is measured and reported but not gated -- approved
Unit 2 does this), all
four projected rect corners lie inside the graphics/text-safe area, margin_frac [fx, fy] of the picture per edge, default 5%
(SMPTE ST 2046-1 / EBU R95 graphics-safe: 64 px x 36 px at 1280x720),
scaled with the dump resolution, per axis. Stats report the closest
corner over all drawn frames (opacity > drawn_epsilon, default 0.05)
AND over full-size frames only (opacity >= 95%), so an entrance dot
cannot stand in for the settled card. A label dissolved via sz_fade
is not drawn: its facing, safe area and fixed location are judged on
drawn frames only.

Fixed location: a facing card (screen/point/axial) MUST declare
fixed_frames (its settled span); world location moves at most
location_tol_u there (rotation-only facing; a card whose location follows
the camera fails). For "none" rows fixed_frames is optional.

Inputs:
  table (JSON, declared by the gate spec -- the census of subject labels;
  set text like the LANGUAGE MODELS sign is legitimately off-frame and
  not declared):
    {"location_tol_u": 0.002, "label_count": 2,
     "margin_frac": [0.05, 0.05],                     # optional
     "drawn_epsilon": 0.05,                           # optional, <= 0.25
     "fades": {<spec/fades.json dict>},               # optional; required
                                  # when a label is in a fade group or
                                  # carries an sz_fade channel
     "parents": {"<object>": "<parent>"},             # optional; expands
                                  # children_recursive fade groups
     "facing_limits": {"screen": {"normal_deg": 5, "roll_deg": 5}},  # opt.
     "labels": [{"object": "<exact eval-dump key>",
                 "rect": [xmin, ymin, xmax, ymax],   # local units, card XY
                 "facing": "screen" | "point" | "axial" | "none",
                 "axis": [0, 0, 1],                  # axial only
                 "subject_frames": [start, end],     # optional
                 "fixed_frames": [start, end]}, ...]}
  rect is the card's local bound box (Blender Object.bound_box min/max X/Y
  of the evaluated card), so it is derived, not hand-typed, by the gate.
  dump: the eval-dump format (gen_proof_dump.py): <prefix>.json metadata
  (keys, types, camera_key_exact, res, frames, channels, shapes) plus
  <prefix>.mw.f32 (F,N,3,4), <prefix>.pres.u8 (F,N), <prefix>.ch.f32
  (F,C) with camera|lens / camera|sensor_width / camera|shift_x|y.
  Projection matches kit/spec_eval.project: horizontal sensor fit,
  fpx = lens/sensor_width * W. The dump records no sensor_fit and the
  spec camera is 35 mm / 36 mm / shift 0, so a portrait res or a nonzero
  shift fails by name instead of projecting wrongly.

Fail-closed: unknown/misspelled keys, missing fields, bool/NaN/inf
numbers, duplicate label rows, a declared object absent from (or twice
in) the dump keys, a label never present in its subject span, improper
(reflection, det <= 0) or degenerate matrices, pres values outside
{0,1,255}, an undefined facing reference (camera on the axis; camera up
along the card normal), and shape mismatches all fail by name -- a label
the check cannot read is never silently skipped.

Not covered: colour-alpha fades (the GEN renderer fades through
sz_fade, kit/fades.py; a FIX1-style dump is not judged here), compositor
fades, glyph ink beyond the declared rect, labels the gate does not
declare, sensor_fit (horizontal assumed, portrait refused), and facing
drift smaller than the limit during a slow camera move (invisible anyway).

CLI: python3 check_label_inframe.py <table.json> <dump_dir> <prefix>
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                '..', 'kit'))
import drawn_opacity as DO  # noqa: E402

TOP_REQUIRED = {"location_tol_u", "label_count", "labels"}
TOP_OPTIONAL = {"margin_frac", "facing_limits", "drawn_epsilon",
                "fades", "parents"}
ROW_REQUIRED = {"object", "rect", "facing"}
ROW_OPTIONAL = {"subject_frames", "fixed_frames", "axis"}
FACING_TYPES = ("screen", "point", "axial", "none")
# Per-type limits (degrees). A card built with the matching constraint
# (Copy Rotation of the camera / Damped Track to the camera / Locked Track
# about the axis) measures 0.0; 5 deg admits keyed follow lag, while a
# rotation frozen to an old camera drifts by the camera's turn (a 40 deg
# arc gives ~40 deg). Axial up is construction-exact (Locked Track keeps
# it on the axis), so 2 deg.
LIMIT_KEYS = {"screen": ("normal_deg", "roll_deg"),
              "point": ("normal_deg", "roll_deg"),
              "axial": ("axis_deg", "normal_deg")}
DEFAULT_LIMITS = {"screen": {"normal_deg": 5.0, "roll_deg": 5.0},
                  "point": {"normal_deg": 5.0, "roll_deg": 5.0},
                  "axial": {"axis_deg": 2.0, "normal_deg": 5.0}}
# Graphics/text-safe area: 5% of picture width and height per edge
# (SMPTE ST 2046-1 graphics-safe 90%; EBU R95 graphics-safe), per axis:
# 64 px x 36 px at 1280x720, scaled with the dump resolution.
DEFAULT_MARGIN_FRAC = [0.05, 0.05]
FULL_SIZE_FRAC = 0.95   # "full size": drawn opacity >= 95%
# The safe-area rule applies to READABLE text: frames where drawn opacity
# is at least half. An entrance dot (Hadi's grammar: grow from a ~3%
# dot) may fly in from an off-frame origin such as the book; approved
# Unit 2 GEN does exactly that (yacht f76, c. 1600 f1751: dots at 3% scale
# past the left safe edge). Dot frames are still measured and reported.
READABLE_FRAC = 0.5


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) \
        and math.isfinite(v)


def _int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def _span(v):
    return isinstance(v, list) and len(v) == 2 and all(_int(x) for x in v) \
        and v[0] <= v[1]


def load_dump(dump_dir, prefix):
    """Load an eval dump (metadata + memmapped arrays). Raises ValueError
    naming the problem; never returns a partial dump."""
    meta_path = os.path.join(dump_dir, prefix + ".json")
    try:
        with open(meta_path) as fh:
            meta = json.load(fh)
    except (OSError, ValueError) as exc:
        raise ValueError(f"cannot read dump metadata {meta_path!r}: {exc}")
    if not isinstance(meta, dict):
        raise ValueError(f"dump metadata {meta_path!r} is not an object")
    shapes = meta.get("shapes")
    if not isinstance(shapes, dict):
        raise ValueError("dump metadata has no shapes object")
    arrays = {}
    for suffix, dtype in (("mw.f32", "<f4"), ("pres.u8", np.uint8),
                          ("ch.f32", "<f4")):
        shape = shapes.get(suffix)
        if not (isinstance(shape, list) and shape
                and all(_int(s) and s > 0 for s in shape)):
            raise ValueError(f"dump shapes[{suffix!r}] {shape!r} is not a "
                             f"positive shape")
        path = os.path.join(dump_dir, f"{prefix}.{suffix}")
        if suffix == "mw.f32" and len(shape) == 3 and shape[2] == 12:
            shape = [shape[0], shape[1], 3, 4]   # dump stores 3x4 flattened
        try:
            arrays[suffix] = np.memmap(path, dtype=dtype,
                                       mode="r").reshape(shape)
        except (OSError, ValueError) as exc:
            raise ValueError(f"cannot load dump array {path!r} as "
                             f"{shape}: {exc}")
    dump = dict(meta)
    dump["mw"] = arrays["mw.f32"]
    dump["pres"] = arrays["pres.u8"]
    dump["ch"] = arrays["ch.f32"]
    return dump




def _unit(v):
    n = np.linalg.norm(v, axis=-1, keepdims=True)
    return v / np.where(n > 0, n, 1.0), n[..., 0]


def _angle_deg(a, b):
    """Angle between unit-vector rows a, b (...,3) -> degrees (...,)."""
    dot = np.clip(np.einsum("...i,...i->...", a, b), -1.0, 1.0)
    return np.degrees(np.arccos(dot))


def _reject(v, n):
    """Component of rows v perpendicular to unit rows n."""
    return v - n * np.einsum("...i,...i->...", v, n)[..., None]


def _limits(table, problems):
    """Merge facing_limits over DEFAULT_LIMITS; every key checked."""
    lim = {t: dict(v) for t, v in DEFAULT_LIMITS.items()}
    if "facing_limits" not in table:
        return lim
    given = table["facing_limits"]
    if not isinstance(given, dict):
        problems.append(f"facing_limits {given!r} is not an object")
        return lim
    for t in sorted(set(given) - set(LIMIT_KEYS)):
        problems.append(f"facing_limits: unknown facing type {t!r} "
                        f"(types with limits: {sorted(LIMIT_KEYS)})")
    for t, row in given.items():
        if t not in LIMIT_KEYS:
            continue
        if not isinstance(row, dict) or not row:
            problems.append(f"facing_limits[{t!r}] {row!r} is not a "
                            f"non-empty object")
            continue
        for k in sorted(set(row) - set(LIMIT_KEYS[t])):
            problems.append(f"facing_limits[{t!r}]: unknown key {k!r} "
                            f"(keys: {list(LIMIT_KEYS[t])})")
        for k in LIMIT_KEYS[t]:
            if k in row:
                v = row[k]
                if not _num(v) or not 0 < v < 90:
                    problems.append(f"facing_limits[{t!r}][{k!r}] {v!r} is "
                                    f"not in (0, 90)")
                else:
                    lim[t][k] = float(v)
    return lim


def _facing_errors(kind, axis, normal, up, pos, cam_pos, cam_up, cam_back):
    """Measured angles (deg arrays) for one facing kind, or (None, why)."""
    if kind == "screen":
        return {"normal_deg": _angle_deg(normal, cam_back),
                "roll_deg": _angle_deg(up, cam_up)}, None
    to_cam, dist = _unit(cam_pos - pos)
    if np.min(dist) <= 1e-9:
        return None, "card at the camera position"
    if kind == "point":
        ref_up, rn = _unit(_reject(cam_up, normal))
        card_up, cn = _unit(_reject(up, normal))
        if np.min(rn) < 1e-3 or np.min(cn) < 1e-3:
            return None, ("roll undefined: camera up (or card up) lies "
                          "along the card normal")
        return {"normal_deg": _angle_deg(normal, to_cam),
                "roll_deg": _angle_deg(card_up, ref_up)}, None
    # axial
    a = np.broadcast_to(axis, to_cam.shape)
    want, wn = _unit(_reject(to_cam, a))
    if np.min(wn) < 1e-3:
        return None, ("facing undefined: camera lies on the card's axis "
                      "(looking straight along it)")
    return {"axis_deg": _angle_deg(up, a),
            "normal_deg": _angle_deg(normal, want)}, None


def check_label_inframe(table, dump):
    """Return (ok, problems, stats). Pure; never raises on bad input.
    stats maps object -> {frames_checked, worst_slack_px, worst_edge,
    worst_frame, full_size_frames, worst_slack_full_px, worst_full_frame,
    facing, <per-type max angles>, max_location_move_u}. slack is the
    distance of the closest corner INSIDE the safe area (negative =
    outside it)."""
    problems, stats = [], {}
    if not isinstance(table, dict):
        return False, [f"table is {type(table).__name__}, not an object"], stats
    if not isinstance(dump, dict):
        return False, [f"dump is {type(dump).__name__}, not an object"], stats
    for k in sorted(set(table) - TOP_REQUIRED - TOP_OPTIONAL):
        hint = (" (round-1 margin_px/max_*_deg replaced by margin_frac and "
                "facing_limits)" if k in ("margin_px", "max_face_angle_deg",
                                          "max_roll_deg") else
                " (misspelling?)")
        problems.append(f"unknown top-level key {k!r}{hint}")
    for k in sorted(TOP_REQUIRED - set(table)):
        problems.append(f"missing top-level key {k!r}")
    mfrac = table.get("margin_frac", DEFAULT_MARGIN_FRAC)
    if not (isinstance(mfrac, list) and len(mfrac) == 2
            and all(_num(v) and 0 <= v < 0.5 for v in mfrac)):
        problems.append(f"margin_frac {mfrac!r} is not [fx, fy] in [0, 0.5)")
        mfrac = None
    limits = _limits(table, problems)
    eps = table.get("drawn_epsilon", 0.05)
    if not (_num(eps) and 0 <= eps <= 0.25):
        problems.append(f"drawn_epsilon {eps!r} is not a number in "
                        f"[0, 0.25] (a larger value declares away the "
                        f"check)")
        eps = 0.05
    tol = table.get("location_tol_u")
    if not _num(tol) or tol <= 0:
        problems.append(f"location_tol_u {tol!r} is not a positive number")
    labels = table.get("labels")
    count = table.get("label_count")
    if not _int(count) or count <= 0:
        problems.append(f"label_count {count!r} is not a positive integer "
                        f"(declared census; a dropped row must fail)")
    if not isinstance(labels, list) or not labels:
        problems.append("labels is missing or empty: nothing was checked")
        return False, problems, stats
    if _int(count) and len(labels) != count:
        problems.append(f"labels has {len(labels)} rows, label_count "
                        f"declares {count}: a row was dropped or invented")

    # ---- dump structure -------------------------------------------------
    keys = dump.get("keys")
    if not (isinstance(keys, list) and keys
            and all(isinstance(k, str) and k for k in keys)):
        return False, problems + ["dump keys is not a non-empty list of "
                                  "names"], stats
    if len(set(keys)) != len(keys):
        dup = sorted({k for k in keys if keys.count(k) > 1})
        problems.append(f"dump keys contain duplicates {dup}: a label row "
                        f"could read the wrong copy")
    frames = dump.get("frames")
    if not _span(frames):
        return False, problems + [f"dump frames {frames!r} is not "
                                  f"[start, end]"], stats
    f0, f1 = frames
    n_frames = f1 - f0 + 1
    if dump.get("n_frames") != n_frames:
        problems.append(f"dump n_frames {dump.get('n_frames')!r} != "
                        f"frames span {n_frames}")
    res = dump.get("res")
    if not (isinstance(res, list) and len(res) == 2
            and all(_num(r) and r > 0 for r in res)):
        return False, problems + [f"dump res {res!r} is not [W, H]"], stats
    width, height = float(res[0]), float(res[1])
    if width < height:
        problems.append(f"dump res {res} is portrait: horizontal sensor "
                        f"fit assumption does not hold, refusing to guess")
    mx = my = None
    if mfrac is not None:
        mx, my = mfrac[0] * width, mfrac[1] * height
    try:
        # memmapped arrays stay lazy: only the camera and declared label
        # columns are read (a whole Unit 2 mw in float64 is ~350 MB)
        mw = dump.get("mw")
        if not isinstance(mw, np.ndarray):
            mw = np.asarray(mw, dtype=np.float64)
        pres = dump.get("pres")
        if not isinstance(pres, np.ndarray):
            pres = np.asarray(pres)
        ch = np.asarray(dump.get("ch"), dtype=np.float64)
        if mw.dtype.kind != "f" or pres.dtype.kind not in "ui":
            raise ValueError(f"mw dtype {mw.dtype} / pres dtype {pres.dtype}")
    except (ValueError, TypeError) as exc:
        return False, problems + [f"dump arrays unreadable: {exc}"], stats
    if mw.shape != (n_frames, len(keys), 3, 4):
        return False, problems + [f"dump mw shape {mw.shape} != "
                                  f"({n_frames}, {len(keys)}, 3, 4)"], stats
    if pres.shape != (n_frames, len(keys)):
        return False, problems + [f"dump pres shape {pres.shape} != "
                                  f"({n_frames}, {len(keys)})"], stats
    channels = dump.get("channels")
    if not (isinstance(channels, list)
            and all(isinstance(c, str) for c in channels)):
        return False, problems + ["dump channels is not a list of names"], stats
    if len(set(channels)) != len(channels):
        problems.append("dump channels contain duplicates")
    if ch.shape != (n_frames, len(channels)):
        return False, problems + [f"dump ch shape {ch.shape} != "
                                  f"({n_frames}, {len(channels)})"], stats
    chan = {c: i for i, c in enumerate(channels)}
    missing = [n for n in ("camera|lens", "camera|sensor_width")
               if n not in chan]
    if missing:
        return False, problems + [f"dump channels missing {n!r}: cannot "
                                  f"project, refusing to assume a lens"
                                  for n in missing], stats
    lens = ch[:, chan["camera|lens"]]
    sensor = ch[:, chan["camera|sensor_width"]]
    if not (np.all(np.isfinite(lens)) and np.all(lens > 0)
            and np.all(np.isfinite(sensor)) and np.all(sensor > 0)):
        return False, problems + ["camera lens/sensor_width channel has "
                                  "non-finite or non-positive values"], stats
    for axis_ch in ("camera|shift_x", "camera|shift_y"):
        if axis_ch in chan:
            vals = ch[:, chan[axis_ch]]
            if not np.all(np.isfinite(vals)) or np.max(np.abs(vals)) > 1e-6:
                problems.append(f"{axis_ch} is not 0: shifted projection "
                                f"not implemented, refusing to project "
                                f"wrongly")
    cam_key = dump.get("camera_key_exact")
    if cam_key not in keys:
        return False, problems + [f"dump camera_key_exact {cam_key!r} is "
                                  f"not in dump keys"], stats
    types = dump.get("types")
    if isinstance(types, dict) and types.get(cam_key) != "CAMERA":
        problems.append(f"dump camera_key_exact {cam_key!r} has type "
                        f"{types.get(cam_key)!r}, not CAMERA")
    cam = np.asarray(mw[:, keys.index(cam_key)], dtype=np.float64)  # (F,3,4)
    if not np.all(np.isfinite(cam)):
        return False, problems + ["camera matrix has non-finite values"], stats
    cam_det = np.linalg.det(cam[:, :, :3])
    cam_scale = np.linalg.norm(cam[:, :, :3], axis=1)   # (F,3) col norms
    if np.min(cam_det) <= 0 or np.max(np.abs(cam_scale - 1.0)) > 1e-3:
        return False, problems + ["camera matrix is improper or scaled "
                                  f"(det min {np.min(cam_det):.4g}, column "
                                  f"norms {cam_scale.min():.4g}.."
                                  f"{cam_scale.max():.4g})"], stats
    try:
        opacity_src = DO.DumpOpacity(dump, fades_spec=table.get("fades"),
                                     parents=table.get("parents"))
    except DO.DrawnOpacityError as exc:
        return False, problems + [f"drawn opacity: {exc}"], stats
    cam_pos = cam[:, :, 3]
    cam_up = cam[:, :, 1] / cam_scale[:, 1:2]
    cam_back = cam[:, :, 2] / cam_scale[:, 2:3]
    cam_rinv = np.linalg.inv(cam[:, :, :3])
    fpx = lens / sensor * width

    # ---- per label ------------------------------------------------------
    seen = set()
    for i, row in enumerate(labels):
        where = f"labels[{i}]"
        if not isinstance(row, dict):
            problems.append(f"{where} is {type(row).__name__}, not an object")
            continue
        name = row.get("object")
        if isinstance(name, str) and name.strip():
            where = f"labels[{i}] {name!r}"
        for k in sorted(set(row) - ROW_REQUIRED - ROW_OPTIONAL):
            hint = (" (round-1 field; use rect [xmin, ymin, xmax, ymax] / "
                    "facing)" if k in ("half_extents", "face_camera")
                    else " (misspelling?)")
            problems.append(f"{where}: unknown key {k!r}{hint}")
        miss = sorted(ROW_REQUIRED - set(row))
        for k in miss:
            problems.append(f"{where}: missing {k!r} -- label not checked")
        if miss:
            continue
        if not (isinstance(name, str) and name.strip()):
            problems.append(f"{where}: object {name!r} is not a non-empty "
                            f"string")
            continue
        if name in seen:
            problems.append(f"{where}: duplicate row for {name!r}")
            continue
        seen.add(name)
        rect = row.get("rect")
        if not (isinstance(rect, list) and len(rect) == 4
                and all(_num(v) for v in rect)
                and rect[0] < rect[2] and rect[1] < rect[3]):
            problems.append(f"{where}: rect {rect!r} is not [xmin, ymin, "
                            f"xmax, ymax] numbers with min < max")
            continue
        kind = row.get("facing")
        if not (isinstance(kind, str) and kind in FACING_TYPES):
            problems.append(f"{where}: facing {kind!r} is not one of "
                            f"{list(FACING_TYPES)} -- refusing to guess how "
                            f"the card is built to face the camera")
            continue
        axis = None
        if kind == "axial":
            ax = row.get("axis")
            if not (isinstance(ax, list) and len(ax) == 3
                    and all(_num(v) for v in ax)
                    and math.hypot(*ax) > 1e-9):
                problems.append(f"{where}: axial facing needs axis [x, y, z] "
                                f"(non-zero numbers), got {ax!r}")
                continue
            axis = np.asarray(ax, float) / math.hypot(*ax)
        elif "axis" in row:
            problems.append(f"{where}: axis given but facing is {kind!r} "
                            f"(axis applies to axial only)")
            continue
        if kind != "none" and "fixed_frames" not in row:
            problems.append(f"{where}: facing {kind!r} card must declare "
                            f"fixed_frames (its settled span) so rotation-"
                            f"only facing is proven -- location-follows-"
                            f"camera would otherwise go unseen")
            continue
        spans = {}
        bad_span = False
        for field in ("subject_frames", "fixed_frames"):
            if field in row:
                if not _span(row[field]) or not (f0 <= row[field][0]
                                                 and row[field][1] <= f1):
                    problems.append(f"{where}: {field} {row[field]!r} is "
                                    f"not a span inside dump frames "
                                    f"[{f0}, {f1}]")
                    bad_span = True
                else:
                    spans[field] = row[field]
        if bad_span:
            continue
        if name not in keys:
            problems.append(f"{where}: object not in dump keys -- declared "
                            f"label missing from the scene dump")
            continue
        j = keys.index(name)
        m = np.asarray(mw[:, j], dtype=np.float64)   # (F,3,4)
        p = np.asarray(pres[:, j])
        if not set(np.unique(p).tolist()) <= {0, 1, 255}:
            problems.append(f"{where}: pres values "
                            f"{sorted(set(np.unique(p).tolist()))} outside "
                            f"{{0, 1, 255}}")
            continue
        lo, hi = spans.get("subject_frames", [f0, f1])
        sel = np.zeros(n_frames, dtype=bool)
        sel[lo - f0:hi - f0 + 1] = True
        try:
            opacity, settled_full, _pres = opacity_src.series(name)
        except DO.DrawnOpacityError as exc:
            problems.append(f"{where}: {exc}")
            continue
        opacity = np.asarray(opacity, dtype=np.float64)
        vis = sel & (p == 1) & (opacity > eps)
        if not vis.any():
            problems.append(f"{where}: never drawn in subject span "
                            f"[{lo}, {hi}] (present frames "
                            f"{int((sel & (p == 1)).sum())}, max drawn "
                            f"opacity {float(opacity[sel].max()) if sel.any() else 0:.3f}) "
                            f"-- nothing was checked")
            continue
        if not np.all(np.isfinite(m[vis])):
            problems.append(f"{where}: matrix has non-finite values on "
                            f"drawn frames")
            continue
        det = np.linalg.det(m[vis][:, :, :3])
        if np.min(det) <= 0:
            problems.append(f"{where}: improper (reflection/degenerate) "
                            f"matrix on drawn frames, det min "
                            f"{np.min(det):.4g}")
            continue
        idx = np.where(vis)[0]
        pos = m[idx][:, :, 3]
        colx, coly = m[idx][:, :, 0], m[idx][:, :, 1]
        op = opacity[idx]
        full = op >= FULL_SIZE_FRAC
        readable = op >= READABLE_FRAC
        # projected corners: slack = distance inside the safe area
        slack = np.full(len(idx), np.inf)
        edge = np.empty(len(idx), dtype=object)
        behind = []
        for cx in (rect[0], rect[2]):
            for cy in (rect[1], rect[3]):
                corner = pos + cx * colx + cy * coly
                rel = np.einsum("fij,fj->fi", cam_rinv[idx],
                                corner - cam_pos[idx])
                depth = -rel[:, 2]
                if np.any(depth <= 0):
                    behind.append(int(idx[np.argmax(depth <= 0)]) + f0)
                    continue
                px = width / 2 + fpx[idx] * rel[:, 0] / depth
                py = height / 2 - fpx[idx] * rel[:, 1] / depth
                if mx is None:
                    continue
                cand = np.stack([px - mx, width - mx - px,
                                 py - my, height - my - py], axis=1)
                k = np.argmin(cand, axis=1)
                v = cand[np.arange(len(idx)), k]
                better = v < slack
                slack = np.where(better, v, slack)
                edge[better] = np.asarray(["left", "right", "top",
                                           "bottom"], dtype=object)[k[better]]
        entry = {"facing": kind, "frames_checked": int(vis.sum()),
                 "full_size_frames": int(full.sum()),
                 "settled_full_scale": [float(settled_full[0]),
                                        float(settled_full[1])],
                 "max_drawn_opacity": float(op.max())}
        stats[name] = entry
        if behind:
            problems.append(f"{where}: card corner behind the camera at "
                            f"f{min(behind)}")
        elif mx is not None:
            k = int(np.argmin(slack))
            entry.update(worst_slack_px=float(slack[k]),
                         worst_edge=str(edge[k]),
                         worst_frame=int(idx[k]) + f0)
            kf = int(np.argmin(np.where(full, slack, np.inf)))
            entry.update(worst_slack_full_px=float(slack[kf]),
                         worst_full_edge=str(edge[kf]),
                         worst_full_frame=int(idx[kf]) + f0)
            kr = int(np.argmin(np.where(readable, slack, np.inf)))
            entry.update(readable_frames=int(readable.sum()),
                         worst_slack_readable_px=float(slack[kr]),
                         worst_readable_frame=int(idx[kr]) + f0)
            if slack[kr] < 0:
                problems.append(
                    f"{where}: card corner {-slack[kr]:.1f} px past the "
                    f"{edge[kr]} safe edge at f{int(idx[kr]) + f0}, label "
                    f"at {op[kr]:.0%} drawn opacity (safe "
                    f"margin {mx:.0f} x {my:.0f} px; off-frame or touching)")
        if kind != "none":
            normal, nn = _unit(np.cross(colx, coly))
            up, un = _unit(coly)
            if np.min(nn) <= 1e-12 or np.min(un) <= 1e-12:
                problems.append(f"{where}: degenerate card axes on drawn "
                                f"frames")
            else:
                errs, why = _facing_errors(kind, axis, normal, up, pos,
                                           cam_pos[idx], cam_up[idx],
                                           cam_back[idx])
                if errs is None:
                    problems.append(f"{where}: {why} -- {kind} facing "
                                    f"cannot be judged")
                else:
                    for lk, ang in errs.items():
                        entry[f"max_{lk}"] = float(np.max(ang))
                        lim = limits[kind][lk]
                        if np.max(ang) > lim:
                            k = int(np.argmax(ang))
                            problems.append(
                                f"{where}: {kind}-facing {lk[:-4]} error "
                                f"{ang[k]:.1f} deg at f{int(idx[k]) + f0}, "
                                f"limit {lim:g} deg (rotation frozen to an "
                                f"old camera, wrong facing type declared, "
                                f"or rolled)")
        if "fixed_frames" in spans:
            flo, fhi = spans["fixed_frames"]
            fsel = np.zeros(n_frames, dtype=bool)
            fsel[flo - f0:fhi - f0 + 1] = True
            fvis = fsel & (p == 1) & (opacity > eps)
            if fvis.sum() < 2:
                problems.append(f"{where}: fixed_frames [{flo}, {fhi}] has "
                                f"{int(fvis.sum())} drawn frames, cannot "
                                f"prove location fixed")
            elif not np.all(np.isfinite(m[fvis])):
                problems.append(f"{where}: non-finite matrix in fixed span")
            else:
                fpos = m[fvis][:, :, 3]
                move = float(np.max(np.linalg.norm(fpos - fpos[0], axis=1)))
                entry["max_location_move_u"] = move
                if _num(tol) and move > tol:
                    problems.append(
                        f"{where}: world location moves {move:.4f} u over "
                        f"fixed span [{flo}, {fhi}], limit {tol:g} u "
                        f"(location derived from the camera?)")
    return not problems, problems, stats


def main(argv):
    if len(argv) != 4:
        print("usage: check_label_inframe.py <table.json> <dump_dir> "
              "<prefix>", file=sys.stderr)
        return 2
    try:
        with open(argv[1]) as fh:
            table = json.load(fh)
        dump = load_dump(argv[2], argv[3])
    except (OSError, ValueError) as exc:
        print(f"FAIL: {exc}")
        return 1
    ok, problems, stats = check_label_inframe(table, dump)
    for p in problems:
        print(f"FAIL: {p}")
    for name, s in stats.items():
        print(f"{'PASS' if ok else 'INFO'} {name} [{s['facing']}]: "
              f"{s['frames_checked']} frames ({s['full_size_frames']} full "
              f"size), closest corner {s.get('worst_slack_px', float('nan')):.1f}"
              f" px inside safe at f{s.get('worst_frame')}, full size "
              f"{s.get('worst_slack_full_px', float('nan')):.1f} px at "
              f"f{s.get('worst_full_frame')}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
