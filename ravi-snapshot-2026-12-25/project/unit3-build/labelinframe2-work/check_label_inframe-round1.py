"""G7 check (U3-LABEL-INFRAME): labels stay in frame and face the camera.

Screenshot 13 (Dec 24): Unit 4 labels were pushed off frame by a camera
move and their rotation stayed frozen to the old camera. Root cause
(SCREENSHOT-TRACE G7): nothing checked a label rect against the frame, or
its facing against the LIVE camera, per frame. Hadi's world rule
(Dec 24 15:18): text cards may turn to face the camera (rotation only);
their world location and size stay fixed.

Rule, per declared label, on every frame it is present (pres == 1) inside
its subject span:
  in-frame   all four projected card corners lie inside the frame minus
             margin_px (8 px at 1280 wide: the G4 clearance floor; still
             ~3 px at 512-wide draft, so a touching label reads touching)
  facing     if face_camera: the card normal (+Z column) points at the
             live camera within max_face_angle_deg (5 deg allows keyed
             follow_lens lag; a frozen rotation drifts far past it in a
             camera move), and card up (+Y column) stays within
             max_roll_deg of camera up (facing but upside down fails)
  fixed      if fixed_frames declared: world location moves at most
             location_tol_u over that span (rotation-only facing; a card
             whose location follows the camera fails)

Inputs:
  table (JSON, declared by the gate spec -- the census of subject labels;
  set text like the LANGUAGE MODELS sign is legitimately off-frame and
  not declared):
    {"margin_px": 8, "max_face_angle_deg": 5, "max_roll_deg": 10,
     "location_tol_u": 0.002, "label_count": 2,
     "labels": [{"object": "<exact eval-dump key>",
                 "half_extents": [hx, hy],   # local units, card face XY
                 "face_camera": true,
                 "subject_frames": [start, end],   # optional
                 "fixed_frames": [start, end]}, ...]}  # optional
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
{0,1,255}, and shape mismatches all fail by name -- a label the check
cannot read is never silently skipped.

Not covered: alpha-faded labels (pres is hide_render presence; a label at
alpha 0 is still checked, which is stricter), glyph ink extent beyond
the declared card half_extents (the gate spec owns those numbers), and
labels the gate does not declare.

CLI: python3 check_label_inframe.py <table.json> <dump_dir> <prefix>
"""
import json
import math
import os
import sys

import numpy as np

TOP_KEYS = {"margin_px", "max_face_angle_deg", "max_roll_deg",
            "location_tol_u", "label_count", "labels"}
ROW_REQUIRED = {"object", "half_extents", "face_camera"}
ROW_OPTIONAL = {"subject_frames", "fixed_frames"}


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


def _angle_deg(a, b):
    """Angle between unit-vector rows a, b (...,3) -> degrees (...,)."""
    dot = np.clip(np.einsum("...i,...i->...", a, b), -1.0, 1.0)
    return np.degrees(np.arccos(dot))


def check_label_inframe(table, dump):
    """Return (ok, problems, stats). Pure; never raises on bad input.
    stats maps object -> {frames_checked, worst_margin_px,
    max_face_angle_deg, max_roll_deg, max_location_move_u}."""
    problems, stats = [], {}
    if not isinstance(table, dict):
        return False, [f"table is {type(table).__name__}, not an object"], stats
    if not isinstance(dump, dict):
        return False, [f"dump is {type(dump).__name__}, not an object"], stats
    for k in sorted(set(table) - TOP_KEYS):
        problems.append(f"unknown top-level key {k!r} (misspelling?)")
    for k in sorted(TOP_KEYS - set(table)):
        problems.append(f"missing top-level key {k!r}")
    margin = table.get("margin_px")
    if not _num(margin) or margin < 0:
        problems.append(f"margin_px {margin!r} is not a non-negative number")
    max_face = table.get("max_face_angle_deg")
    if not _num(max_face) or not 0 < max_face < 90:
        problems.append(f"max_face_angle_deg {max_face!r} is not in (0, 90)")
    max_roll = table.get("max_roll_deg")
    if not _num(max_roll) or not 0 < max_roll < 90:
        problems.append(f"max_roll_deg {max_roll!r} is not in (0, 90)")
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
    if _num(margin) and margin >= min(width, height) / 2:
        problems.append(f"margin_px {margin} leaves no frame at res {res}")
    try:
        mw = np.asarray(dump.get("mw"), dtype=np.float64)
        pres = np.asarray(dump.get("pres"))
        ch = np.asarray(dump.get("ch"), dtype=np.float64)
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
    for need in ("camera|lens", "camera|sensor_width"):
        if need not in chan:
            problems.append(f"dump channels missing {need!r}: cannot "
                            f"project, refusing to assume a lens")
    if problems and any("camera|" in p for p in problems):
        return False, problems, stats
    lens = ch[:, chan["camera|lens"]]
    sensor = ch[:, chan["camera|sensor_width"]]
    if not (np.all(np.isfinite(lens)) and np.all(lens > 0)
            and np.all(np.isfinite(sensor)) and np.all(sensor > 0)):
        return False, problems + ["camera lens/sensor_width channel has "
                                  "non-finite or non-positive values"], stats
    for axis in ("camera|shift_x", "camera|shift_y"):
        if axis in chan:
            vals = ch[:, chan[axis]]
            if not np.all(np.isfinite(vals)) or np.max(np.abs(vals)) > 1e-6:
                problems.append(f"{axis} is not 0 (max "
                                f"{np.nanmax(np.abs(vals)) if len(vals) else '?'}): "
                                f"shifted projection not implemented, "
                                f"refusing to project wrongly")
    cam_key = dump.get("camera_key_exact")
    if cam_key not in keys:
        return False, problems + [f"dump camera_key_exact {cam_key!r} is "
                                  f"not in dump keys"], stats
    types = dump.get("types")
    if isinstance(types, dict) and types.get(cam_key) != "CAMERA":
        problems.append(f"dump camera_key_exact {cam_key!r} has type "
                        f"{types.get(cam_key)!r}, not CAMERA")
    cam = mw[:, keys.index(cam_key)]            # (F,3,4)
    if not np.all(np.isfinite(cam)):
        return False, problems + ["camera matrix has non-finite values"], stats
    cam_det = np.linalg.det(cam[:, :, :3])
    cam_scale = np.linalg.norm(cam[:, :, :3], axis=1)   # (F,3) col norms
    if np.min(cam_det) <= 0 or np.max(np.abs(cam_scale - 1.0)) > 1e-3:
        return False, problems + ["camera matrix is improper or scaled "
                                  f"(det min {np.min(cam_det):.4g}, column "
                                  f"norms {cam_scale.min():.4g}.."
                                  f"{cam_scale.max():.4g})"], stats
    cam_pos = cam[:, :, 3]
    cam_up = cam[:, :, 1] / cam_scale[:, 1:2]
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
            problems.append(f"{where}: unknown key {k!r} (misspelling?)")
        for k in sorted(ROW_REQUIRED - set(row)):
            problems.append(f"{where}: missing {k!r} -- label not checked")
        if not (isinstance(name, str) and name.strip()):
            problems.append(f"{where}: object {name!r} is not a non-empty "
                            f"string")
            continue
        if name in seen:
            problems.append(f"{where}: duplicate row for {name!r}")
        seen.add(name)
        half = row.get("half_extents")
        if not (isinstance(half, list) and len(half) == 2
                and all(_num(h) and h > 0 for h in half)):
            problems.append(f"{where}: half_extents {half!r} is not "
                            f"[hx, hy] positive numbers")
            continue
        face = row.get("face_camera")
        if not isinstance(face, bool):
            problems.append(f"{where}: face_camera {face!r} is not a boolean")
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
        m = mw[:, j]                            # (F,3,4)
        p = pres[:, j]
        if not set(np.unique(p).tolist()) <= {0, 1, 255}:
            problems.append(f"{where}: pres values "
                            f"{sorted(set(np.unique(p).tolist()))} outside "
                            f"{{0, 1, 255}}")
            continue
        lo, hi = spans.get("subject_frames", [f0, f1])
        sel = np.zeros(n_frames, dtype=bool)
        sel[lo - f0:hi - f0 + 1] = True
        vis = sel & (p == 1)
        if not vis.any():
            problems.append(f"{where}: never present in subject span "
                            f"[{lo}, {hi}] -- nothing was checked")
            continue
        if not np.all(np.isfinite(m[vis])):
            problems.append(f"{where}: matrix has non-finite values on "
                            f"present frames")
            continue
        det = np.linalg.det(m[vis][:, :, :3])
        if np.min(det) <= 0:
            problems.append(f"{where}: improper (reflection/degenerate) "
                            f"matrix on present frames, det min "
                            f"{np.min(det):.4g}")
            continue
        idx = np.where(vis)[0]
        pos = m[idx][:, :, 3]
        colx, coly, colz = (m[idx][:, :, c] for c in range(3))
        # projected corners
        worst_margin, worst_frame = None, None
        behind = []
        for sx in (-1, 1):
            for sy in (-1, 1):
                corner = pos + sx * half[0] * colx + sy * half[1] * coly
                rel = np.einsum("fij,fj->fi", cam_rinv[idx],
                                corner - cam_pos[idx])
                depth = -rel[:, 2]
                if np.any(depth <= 0):
                    behind.append(int(idx[np.argmax(depth <= 0)]) + f0)
                    continue
                px = width / 2 + fpx[idx] * rel[:, 0] / depth
                py = height / 2 - fpx[idx] * rel[:, 1] / depth
                marg = np.minimum(np.minimum(px, width - px),
                                  np.minimum(py, height - py))
                k = int(np.argmin(marg))
                if worst_margin is None or marg[k] < worst_margin:
                    worst_margin, worst_frame = float(marg[k]), int(idx[k]) + f0
        entry = {"frames_checked": int(vis.sum()),
                 "worst_margin_px": worst_margin,
                 "worst_margin_frame": worst_frame}
        stats[name] = entry
        if behind:
            problems.append(f"{where}: card corner behind the camera at "
                            f"f{min(behind)}")
        elif _num(margin) and worst_margin is not None \
                and worst_margin < margin:
            problems.append(f"{where}: card corner {worst_margin:.1f} px "
                            f"from frame edge at f{worst_frame}, inside "
                            f"the {margin:g} px margin (off-frame or "
                            f"touching)")
        if face:
            zn = np.linalg.norm(colz, axis=1)
            yn = np.linalg.norm(coly, axis=1)
            if np.min(zn) <= 0 or np.min(yn) <= 0:
                problems.append(f"{where}: degenerate card axes on present "
                                f"frames")
            else:
                normal = colz / zn[:, None]
                up = coly / yn[:, None]
                to_cam = cam_pos[idx] - pos
                dist = np.linalg.norm(to_cam, axis=1)
                if np.min(dist) <= 0:
                    problems.append(f"{where}: card at the camera position")
                else:
                    ang = _angle_deg(normal, to_cam / dist[:, None])
                    roll = _angle_deg(up, cam_up[idx])
                    entry["max_face_angle_deg"] = float(np.max(ang))
                    entry["max_roll_deg"] = float(np.max(roll))
                    if _num(max_face) and np.max(ang) > max_face:
                        k = int(np.argmax(ang))
                        problems.append(
                            f"{where}: card faces {ang[k]:.1f} deg away "
                            f"from the live camera at f{int(idx[k]) + f0}, "
                            f"limit {max_face:g} deg (rotation frozen to "
                            f"an old camera?)")
                    if _num(max_roll) and np.max(roll) > max_roll:
                        k = int(np.argmax(roll))
                        problems.append(
                            f"{where}: card up is {roll[k]:.1f} deg from "
                            f"camera up at f{int(idx[k]) + f0}, limit "
                            f"{max_roll:g} deg (facing but rolled)")
        if "fixed_frames" in spans:
            flo, fhi = spans["fixed_frames"]
            fsel = np.zeros(n_frames, dtype=bool)
            fsel[flo - f0:fhi - f0 + 1] = True
            fvis = fsel & (p == 1)
            if fvis.sum() < 2:
                problems.append(f"{where}: fixed_frames [{flo}, {fhi}] has "
                                f"{int(fvis.sum())} present frames, cannot "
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
    if ok:
        for name, s in stats.items():
            print(f"PASS {name}: {s['frames_checked']} frames, worst "
                  f"margin {s['worst_margin_px']:.1f} px at "
                  f"f{s['worst_margin_frame']}"
                  + (f", max face {s['max_face_angle_deg']:.2f} deg"
                     if "max_face_angle_deg" in s else "")
                  + (f", max move {s['max_location_move_u']:.5f} u"
                     if "max_location_move_u" in s else ""))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
