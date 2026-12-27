#!/usr/bin/env python3
"""Camera-framing audit over the Unit 4 dump (read-only prep).

Every drawn object is censused (drawn = pres>0 and max world basis
norm > 1e-3, the story-order audit's definition).  Drawn non-EMPTY
objects with stored geometry are judged per drawn frame: the 8
local bbox corners (MESH: geom-v3 evaluated bbox; CURVE: spline
points from the blend via screen_floors_geom, bbox expanded by
bevel_depth) are transformed by the dump world matrix and projected
through the dump camera (lens/sensor from dump channels, shift
refused if nonzero, depth<=0.1 = behind the camera plane, the
spec_eval.project rule).  margin_px = min(xmin, W-xmax, ymin,
H-ymax) of the projected corner rect at 1280x720.
  OUT     margin < 0 (extent crosses a frame edge)
  TIGHT   inside frame but inside the 5% graphics-safe area
          (64 px x / 36 px y, SMPTE ST 2046-1 / EBU R95, the G7
          label-inframe margin) on some edge
  PARTIAL some bbox corners behind the camera plane, some in front
          (extent crosses the plane; margin undefined that frame)
  BEHIND  all corners behind the plane (named, not judged)
FONT objects are named unjudged: Blender generates text geometry
from body/font and the dump stores no splines or bbox for them
(extract refuses 'curve has no splines'); their origin margin is
reported as a signal only, never as extent proof.  EMPTY rigs,
CAMERA and LIGHT are named unjudged.  A drawn object with missing
or non-finite geometry/matrix refuses by name.

  audit.py --known-bad  Unit 3 boats_map points f1376-4084 through
                        the v6 camera must reproduce the prep worst
                        margin 208.2 px (trireme f1376), plus a
                        planted off-frame bbox flagged OUT and a
                        planted centred bbox clear, same code path
  audit.py --u4         Unit 4 dump v3 f1-1962, census first
"""
import argparse, csv, json, math, os, re, sys, tempfile
import numpy as np

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0, os.path.join(PROJ, "unit3-build"))
W, H = 1280.0, 720.0
SAFE_X, SAFE_Y = 0.05 * W, 0.05 * H     # 64 x 36 px graphics-safe
DEPTH_MIN = 0.1                          # spec_eval.project rule


def spans(frames):
    if not len(frames):
        return "never"
    out, s, p = [], frames[0], frames[0]
    for f in frames[1:]:
        if f == p + 1:
            p = f
        else:
            out.append((s, p)); s = p = f
    out.append((s, p))
    return ",".join("f%d" % a if a == b else "f%d-%d" % (a, b)
                    for a, b in out)


def project_points(cam_inv, world, lens, sensor):
    """world (...,3) -> px (...,2), depth (...). cam_inv (...,4,4)
    broadcast against world leading dims."""
    if world.ndim == 3:            # (frames, corners, 3)
        rel = np.einsum("fij,fcj->fci", cam_inv[:, :3, :3], world) \
            + cam_inv[:, None, :3, 3]
    else:                          # (frames, 3) points
        rel = np.einsum("fij,fj->fi", cam_inv[:, :3, :3], world) \
            + cam_inv[:, :3, 3]
    depth = -rel[..., 2]
    fpx = lens / sensor * W
    with np.errstate(divide="ignore", invalid="ignore"):
        px = np.stack([W / 2 + fpx * rel[..., 0] / depth,
                       H / 2 - fpx * rel[..., 1] / depth], axis=-1)
    return px, depth


def margin_of(px):
    """px (...,8,2) corner rect -> margin, xmin, ymin, xmax, ymax."""
    xmin, ymin = px[..., 0].min(axis=-1), px[..., 1].min(axis=-1)
    xmax, ymax = px[..., 0].max(axis=-1), px[..., 1].max(axis=-1)
    return (np.minimum(np.minimum(xmin, W - xmax),
                       np.minimum(ymin, H - ymax)),
            xmin, ymin, xmax, ymax)


def load_dump(dump_dir, label):
    meta = json.load(open(os.path.join(dump_dir, label + ".json")))
    nf, nk = meta["shapes"]["pres.u8"]
    mw = np.memmap(os.path.join(dump_dir, label + ".mw.f32"),
                   dtype="<f4", mode="r").reshape(nf, nk, 3, 4)
    pres = np.memmap(os.path.join(dump_dir, label + ".pres.u8"),
                     dtype="u1", mode="r").reshape(nf, nk)
    col = np.memmap(os.path.join(dump_dir, label + ".col.f32"),
                    dtype="<f4", mode="r").reshape(nf, nk, 4)
    ch = np.memmap(os.path.join(dump_dir, label + ".ch.f32"),
                   dtype="<f4", mode="r").reshape(
                       tuple(meta["shapes"]["ch.f32"]))
    return meta, mw, pres, col, ch


def camera(meta, mw, ch):
    keys, chans = meta["keys"], meta["channels"]
    cam = np.asarray(mw[:, keys.index(meta["camera_key_exact"])],
                     dtype=np.float64)
    cam4 = np.concatenate(
        [cam, np.tile([0, 0, 0, 1.0], (len(cam), 1, 1))], axis=1)
    vals = {}
    for c in ("lens", "sensor_width", "shift_x", "shift_y"):
        a = np.asarray(ch[:, chans.index("camera|" + c)],
                       dtype=np.float64)
        if not np.isfinite(a).all():
            raise SystemExit("REFUSED by name: camera %s non-finite" % c)
        vals[c] = a
    if (vals["shift_x"] != 0).any() or (vals["shift_y"] != 0).any():
        raise SystemExit("REFUSED by name: nonzero camera shift, "
                         "projection would be wrong")
    return np.linalg.inv(cam4), vals["lens"], vals["sensor_width"]


def drawn_mask(mw, pres):
    smax = np.linalg.norm(np.asarray(mw[:, :, :, :3], dtype=np.float64),
                          axis=2).max(axis=2)
    return (np.asarray(pres) > 0) & (smax > 1e-3)


def judge_bbox(bbox, mw_obj, drawn_idx, cam_inv, lens, sensor):
    """Per drawn frame: class + margin. Returns dict of arrays over
    drawn_idx positions."""
    lo, hi = [np.array(v, dtype=np.float64) for v in bbox]
    corners = np.array([[x, y, z] for x in (lo[0], hi[0])
                        for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
    m = np.asarray(mw_obj[drawn_idx], dtype=np.float64)
    world = np.einsum("cj,fij->fci", corners, m[:, :, :3]) + m[:, None, :, 3]
    px, depth = project_points(cam_inv[drawn_idx], world[:, :, :],
                               lens[drawn_idx][:, None],
                               sensor[drawn_idx][:, None])
    front = depth > DEPTH_MIN
    nfront = front.sum(axis=1)
    margin, xmin, ymin, xmax, ymax = margin_of(px)
    cls = np.full(len(drawn_idx), "clear", dtype=object)
    cls[nfront == 0] = "behind"
    cls[(nfront > 0) & (nfront < 8)] = "partial"
    full = nfront == 8
    tight = full & (margin >= 0) & ((xmin < SAFE_X) | (W - xmax < SAFE_X)
                                    | (ymin < SAFE_Y) | (H - ymax < SAFE_Y))
    cls[tight] = "tight"
    cls[full & (margin < 0)] = "out"
    margin = np.where(full, margin, np.nan)
    return cls, margin


def known_bad():
    meta, mw, pres, col, ch = load_dump(
        os.path.join(PROJ, "unit3-build/dump"), "v6")
    cam_inv, lens, sensor = camera(meta, mw, ch)
    boats = json.load(open(os.path.join(
        PROJ, "unit3-build/spec/boats_map.json")))["boats"]
    hub = np.array([0.1, -0.58, 0.1442])
    worst = (1e18, None)
    for b in boats:
        a = math.radians(b["angle_deg"])
        p = hub + np.array([b["length"] * math.cos(a),
                            b["length"] * math.sin(a), 0.0])
        idx = np.arange(1375, 4084)          # frames 1376-4084
        px, depth = project_points(
            cam_inv[idx], np.tile(p, (len(idx), 1)),
            lens[idx], sensor[idx])
        m = np.minimum(np.minimum(px[:, 0], W - px[:, 0]),
                       np.minimum(px[:, 1], H - px[:, 1]))
        m = np.where(depth > DEPTH_MIN, m, np.inf)
        i = int(np.argmin(m))
        if m[i] < worst[0]:
            worst = (float(m[i]), (int(idx[i]) + 1, b["boat"],
                                   round(float(px[i, 0]), 1),
                                   round(float(px[i, 1]), 1)))
    print("known-bad Unit 3 boats_map points f1376-4084 worst margin "
          "%.4f px at f%d %s (%.1f, %.1f); expect 208.1919 trireme "
          "f1376 (707.5, 208.2)" % (worst[0], worst[1][0], worst[1][1],
                                    worst[1][2], worst[1][3]))
    ok = abs(worst[0] - 208.1918950741249) < 0.01 \
        and worst[1][0] == 1376 and worst[1][1] == "trireme"
    # planted bboxes through judge_bbox on the Unit 4 camera frame 1
    meta4, mw4, pres4, col4, ch4 = load_dump(
        os.path.join(PROJ, "unit4-build/dump"), "v3")
    ci4, lens4, sensor4 = camera(meta4, mw4, ch4)
    cam_mw = np.asarray(
        mw4[0, meta4["keys"].index(meta4["camera_key_exact"])],
        dtype=np.float64)
    # identity-basis object 5 units in front of camera, offset +x far
    # (camera looks down -Z local): world = cam_mw applied to local
    def plant(local_centre):
        c = cam_mw[:, :3] @ np.array(local_centre) + cam_mw[:, 3]
        m = np.eye(3, 4); m[:, 3] = c
        return m[None, :, :]
    for name, centre, want in (
            ("planted off-frame", [10.0, 0.0, -5.0], "out"),
            ("planted centred", [0.0, 0.0, -5.0], "clear"),
            ("planted behind", [0.0, 0.0, 5.0], "behind")):
        cls, margin = judge_bbox(([-0.1] * 3, [0.1] * 3), plant(centre),
                                 np.array([0]), ci4, lens4, sensor4)
        print("%s: class %s margin %s (want %s)"
              % (name, cls[0],
                 "%.1f" % margin[0] if np.isfinite(margin[0]) else "nan",
                 want))
        ok = ok and cls[0] == want
    print("KNOWN-BAD", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def u4(csv_path):
    meta, mw, pres, col, ch = load_dump(
        os.path.join(PROJ, "unit4-build/dump"), "v3")
    keys, types = meta["keys"], meta["types"]
    if meta.get("eval_mode") != "depsgraph":
        print("REFUSED by name: eval_mode %r" % meta.get("eval_mode"))
        return 2
    cam_inv, lens, sensor = camera(meta, mw, ch)
    drawn = drawn_mask(mw, pres)
    alpha = np.asarray(col[:, :, 3], dtype=np.float64)
    print("census: keys %d, drawn keys %d, drawn frames %d, "
          "drawn frames with colour alpha<=0.05 %d"
          % (len(keys), int(drawn.any(axis=0).sum()), int(drawn.sum()),
             int((drawn & (alpha <= 0.05)).sum())))
    geom = json.load(open(os.path.join(
        PROJ, "unit4-build/dump/geom-v3.json")))
    inv = json.load(open(os.path.join(
        PROJ, "work/u4-spec-fill-inventory/inventory.json")))
    beats = sorted((t["v2_frame"], t["id"]) for t in inv["takes_v2"])

    def beat_of(frame):
        b = beats[0][1]
        for f0, bid in beats:
            if frame >= f0:
                b = bid
        return b

    # CURVE geometry from the blend (base name for #2 instances)
    import screen_floors_geom as G
    curve_names = sorted({re.sub(r"#\d+$", "", k) for i, k in
                          enumerate(keys)
                          if types[k] == "CURVE" and drawn[:, i].any()})
    blend = os.path.join(
        PROJ, "unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v3.blend")
    curve_bbox = {}
    with tempfile.TemporaryDirectory(prefix="u4-framing-") as scratch:
        for n in curve_names:
            g = G.extract(blend, scratch, [n])[n]
            pts = np.array([p for s in g["splines"] for p in s["points"]],
                           dtype=np.float64)
            if not np.isfinite(pts).all():
                print("REFUSED by name: %s spline points non-finite" % n)
                return 2
            bev = float(g.get("bevel_depth") or 0.0)
            curve_bbox[n] = ((pts.min(axis=0) - bev).tolist(),
                             (pts.max(axis=0) + bev).tolist())
    print("census: curve geometry extracted for %d base objects"
          % len(curve_bbox))

    rows, refusals = [], []
    for i, k in enumerate(keys):
        if not drawn[:, i].any():
            continue
        idx = np.where(drawn[:, i])[0]
        frames = idx + 1
        row = dict(object=k, type=types[k], status="", drawn_frames=len(idx),
                   drawn_span=spans(frames), judged_frames=0,
                   worst_margin_px="", worst_frame="", worst_beat="",
                   out_frames="", tight_frames="", partial_frames="",
                   behind_frames="", origin_worst_margin_px="")
        if types[k] == "EMPTY":
            row["status"] = "unjudged-rig"
        elif types[k] in ("CAMERA", "LIGHT"):
            row["status"] = "unjudged-" + types[k].lower()
        elif types[k] == "FONT":
            row["status"] = "unjudged-font-no-stored-geometry"
            org = np.asarray(mw[idx, i, :, 3], dtype=np.float64)
            if not np.isfinite(org).all():
                refusals.append("%s non-finite origin" % k)
            else:
                px, depth = project_points(
                    cam_inv[idx], org, lens[idx], sensor[idx])
                m = np.minimum(np.minimum(px[:, 0], W - px[:, 0]),
                               np.minimum(px[:, 1], H - px[:, 1]))
                m = np.where(depth > DEPTH_MIN, m, np.nan)
                if np.isfinite(m).any():
                    row["origin_worst_margin_px"] = round(
                        float(np.nanmin(m)), 1)
                row["behind_frames"] = spans(frames[depth <= DEPTH_MIN]) \
                    if (depth <= DEPTH_MIN).any() else ""
        elif types[k] in ("MESH", "CURVE"):
            if types[k] == "MESH":
                g = geom["meshes"].get(k)
                bbox = (g["evaluated"]["bbox_min"],
                        g["evaluated"]["bbox_max"]) if g else None
            else:
                bbox = curve_bbox.get(re.sub(r"#\d+$", "", k))
            if bbox is None or not np.isfinite(
                    np.array(bbox, dtype=np.float64)).all():
                refusals.append("%s: no finite stored geometry" % k)
                row["status"] = "refused-no-geometry"
            elif not np.isfinite(np.asarray(mw[idx, i],
                                            dtype=np.float64)).all():
                refusals.append("%s non-finite world matrix" % k)
                row["status"] = "refused-nonfinite"
            else:
                cls, margin = judge_bbox(bbox, mw[:, i], idx,
                                         cam_inv, lens, sensor)
                row["status"] = "judged"
                row["judged_frames"] = int(np.isfinite(margin).sum())
                for cname, field in (("out", "out_frames"),
                                     ("tight", "tight_frames"),
                                     ("partial", "partial_frames"),
                                     ("behind", "behind_frames")):
                    sel = frames[cls == cname]
                    row[field] = spans(sel) if len(sel) else ""
                if np.isfinite(margin).any():
                    j = int(np.nanargmin(margin))
                    row["worst_margin_px"] = round(float(margin[j]), 1)
                    row["worst_frame"] = int(frames[j])
                    row["worst_beat"] = beat_of(int(frames[j]))
        else:
            refusals.append("%s: unknown type %r" % (k, types[k]))
            row["status"] = "refused-unknown-type"
        rows.append(row)

    from collections import Counter
    print("census rows %d (drawn keys %d, difference %d)"
          % (len(rows), int(drawn.any(axis=0).sum()),
             int(drawn.any(axis=0).sum()) - len(rows)))
    print("status:", dict(Counter(r["status"] for r in rows)))
    judged = [r for r in rows if r["status"] == "judged"]
    for cname, field in (("OUT", "out_frames"), ("TIGHT", "tight_frames"),
                         ("PARTIAL", "partial_frames"),
                         ("BEHIND", "behind_frames")):
        sel = [r for r in judged if r[field]]
        print("%s objects %d" % (cname, len(sel)))
    # flagged objects grouped by beat of worst frame
    flagged = [r for r in judged if r["out_frames"] or r["partial_frames"]]
    by_beat = Counter(r["worst_beat"] for r in flagged)
    print("out/partial objects by worst-frame beat:",
          dict(sorted(by_beat.items())))
    fonts = [r for r in rows if r["status"].startswith("unjudged-font")]
    f_out = [r for r in fonts
             if isinstance(r["origin_worst_margin_px"], float)
             and r["origin_worst_margin_px"] < 0]
    print("FONT unjudged %d, origin outside frame at worst %d, "
          "origin behind camera %d"
          % (len(fonts), len(f_out),
             sum(1 for r in fonts if r["behind_frames"])))
    worst = sorted((r for r in judged if r["worst_margin_px"] != ""),
                   key=lambda r: r["worst_margin_px"])[:30]
    print("worst 30 judged margins:")
    for r in worst:
        print("  %.1f px f%d %s %s out %s partial %s behind %s"
              % (r["worst_margin_px"], r["worst_frame"], r["worst_beat"],
                 r["object"], r["out_frames"] or "-",
                 r["partial_frames"] or "-", r["behind_frames"] or "-"))
    for r in refusals:
        print("REFUSED by name:", r)
    if csv_path:
        with open(csv_path, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]))
            w.writeheader(); w.writerows(rows)
        print("csv rows", len(rows), csv_path)
    return 2 if refusals else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--known-bad", action="store_true")
    ap.add_argument("--u4", action="store_true")
    ap.add_argument("--csv")
    a = ap.parse_args()
    if a.known_bad:
        return known_bad()
    if a.u4:
        return u4(a.csv)
    ap.error("one of --known-bad/--u4 required")


if __name__ == "__main__":
    sys.exit(main())
