"""G9 film check (U3-SCREEN-FLOORS): measured ON-SCREEN minimum sizes of arrowheads
and thin lines (shafts, rods, leaders, threads, tethers, rays).

Why (SCREENSHOT-TRACE G9, screenshots #29/#30): nothing measured a head or a line on
screen. kit/arrows.MIN_HEAD_PX is only an input to the old camera-sizing code and the
overlap-shrink floor; kit/world_sizing.py:6 says readability "is MEASURED (head px vs
kit MIN_HEAD_PX)" but no code measured it. This file is that measurement. World-space
rule (Hadi Dec 24 15:18): arrows keep a fixed world size and perspective alone changes
their screen size, so readability is VERIFIED per frame, never forced per frame.

Floors (final 1280x720; scaled by W/1280 for a draft, e.g. x0.4 at 512x288):
  flat head length >= 14 px, base width >= 11 px   (kit/arrows.MIN_HEAD_PX = (14, 11),
      read from the kit, one source; standards: "head base at least about 11 px")
  3D cone head (ring base, detected from the base-point geometry): base width
      >= 11 px plus a direction check -- projected length (tip offset from base
      centre) >= max(2 px, 0.2 x base), scaled by W/1280 -- and length is
      REPORTED, not floored at 14 px (U6-HEAD-FLOOR, measured REV-U6-C1-FIXES:
      GEN cone world length equals the reference, bases wider; the 8 fleet
      heads under 14 px projected length have min bases 13.6-32.3 px, length
      is foreshortening of a cone pointing partly at camera, and forcing
      14 px on longship (4.203 px, base 14.11 px) needs ~3.3x scale and a
      ~47 px base, breaking the ~30 px ceiling). A cone seen truly end-on
      still fails: tip offset ~0 reads as a ball (screenshot #29).
  line width  >= 1.5 px                             (kit/grid_asset.FLOOR_PX = 1.5,
      Hadi Dec 24 23:02: a solid line never renders thinner than ~1.5 px -- thin solid
      lines break into fake dashes, screenshot #30)

Measurement (projection = kit/spec_eval.project: horizontal fit, fpx = lens/sensor *
max(W, H), near limit -z > 0.1; per-frame lens/sensor from the dump channels):
  head  rows: tip, base_center, base_points (local). length = |P(tip) - P(base_center)|;
        base = extent of the projected base points across the projected axis (the cone's
        silhouette width; a flat dart's barb span). A cone seen end-on has a short
        length and fails: that is screenshot #29 ("heads end-on read as balls").
  line  rows: path (local centreline polyline, >= 2 points) + section (local offset
        vectors around the centreline: a round tube's ring, a bar's 4 corners) or radius
        (a bevelled curve: circle in the plane square to the local tangent). Width at a
        sample = extent of the projected section across the projected centreline
        direction; end-on (direction < 1e-6 px) = the section's largest projected span.
        Samples: every path vertex plus `line_samples` evenly along each segment.
  Only samples projecting inside the picture (0..W, 0..H) are judged; a head is judged
  when its tip or base centre is in the picture and every point projects.

Drawn frames (what the viewer sees): pres == 1 AND alpha > ALPHA_EPS (object colour
alpha, col.f32) AND open_frac >= DRAWN_SCALE_EPS, where open_frac = smallest ratio of an
axis's world scale to that axis's maximum over present frames (lines use the section
axes only, so a draw-on shaft at full width is still judged; curves use all three).
A collapsed object (old scenes hide by ~1e-5 scale) is not drawn, including one
collapsed on every frame (absolute scale reference ABS_SCALE_REF, not only relative).
Entrance/exit transit is judged as a whole RAMP, never by a size cut-off
(U3-SCREEN-FLOORS-2 after REV-U3-SCREEN-FLOORS, Dec 25 2026: a "<50%" cut-off, the label
rule, failed every element whose rest size is under 2x the floor on its 1-2 mid-ramp
frames -- all 9 failures in approved Unit 2 GEN + Unit 3 v6 were frames inside 5-13 frame
uniform grows at 50-58% scale). A ramp frame is a drawn frame whose open_frac differs
(by more than RAMP_EPS) from BOTH drawn neighbours (a non-drawn neighbour counts as
different): the object is mid-grow/shrink. At most MAX_TRANSIT_FRAMES (30 frames = 1 s)
of each ramp are exempt: a ramp of <= 30 frames whole; a longer grow its first 30, a
longer shrink its last 30; every other ramp frame (a slow story shrink past its first
second, the middle of a long ramp) is judged. A held frame (equal to a drawn neighbour) is settled or PARKED
and always judged, at any size: a head parked at 45% fails, the landing frame of a grow
is judged at full size.

Table (built by table_from_geometry from the .blend geometry, never hand-typed):
  {"res_ref": [1280, 720], "element_count": N, "line_samples": 8,
   "sources": [{"path": blend, "sha256": ...}], "elements_sha256": sha256({elements, sources}),
   "elements": [{"object": "<exact eval-dump key>", "kind": "head",
                 "tip": [x,y,z], "base_center": [x,y,z], "base_points": [[x,y,z], ...]},
                {"object": ..., "kind": "line", "path": [[x,y,z], ...],
                 "section": [[dx,dy,dz], ...]  |  "radius": r,
                 "section_axes": [i, j] | "all"}, ...]}

Fail-closed: unknown/missing keys, bool/NaN/inf, duplicate rows, element_count
mismatch, objects absent from the dump, pres outside {0, 1}, improper/scaled camera,
missing lens/sensor channel, nonzero shift, non-16:9 res, degenerate geometry, an
element drawn on no frame (nothing measured) -- each refused by name.

Not covered: occlusion (a head hidden behind another object is still measured);
material/node fades (only object alpha and scale are read; a node-faded line at alpha 0
is still measured -- stricter, may flag); modifiers (bevel/weld) applied after the base
mesh (Direction | head 'Roundover' shrinks it ~3%: measured on base verts); NURBS curves
by control polygon (none in Units 2/3); line taper; Grease Pencil strokes; anti-aliased
coverage (1.5 px is geometric width).

CLI: python3 check_screen_floors.py <table.json> <dump_dir> <prefix> [--range A-B] [--json OUT]
"""
import json
import math
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(os.path.dirname(HERE), "kit")
if KIT not in sys.path:
    sys.path.append(KIT)
import arrows as _ARROWS        # noqa: E402  MIN_HEAD_PX (length, base) -- one source
import grid_asset as _GRID      # noqa: E402  FLOOR_PX -- one source

HEAD_LEN_PX, HEAD_BASE_PX = (float(v) for v in _ARROWS.MIN_HEAD_PX)
LINE_PX = float(_GRID.FLOOR_PX)
RES_REF = (1280.0, 720.0)
ALPHA_EPS = 0.05          # same declared epsilon as check_text_overlap (drawn)
DRAWN_SCALE_EPS = 0.01    # below the ~3% entrance dot: a collapsed (hidden) object
ABS_SCALE_REF = 0.03      # absence-by-scale is 1e-5..1e-4 absolute (measured v6); an object that never
                          # exceeds this on a judged axis is hidden carry-over, not
                          # "full size" (relative-to-max alone called it frac=1: the
                          # Unit 3 v6 census flagged 34 such B004/B005/B016 objects)
RAMP_EPS = 1e-4           # open_frac change per frame that counts as moving (float32 noise ~1e-7)
MAX_TRANSIT_FRAMES = 30   # 1 s at 30 fps: entrances/exits are ~5-16 frames
NEAR = 0.1                # kit/spec_eval.project near limit

TOP_KEYS = {"res_ref", "element_count", "line_samples", "elements", "sources",
            "elements_sha256"}
HEAD_KEYS = {"object", "kind", "tip", "base_center", "base_points"}
LINE_REQ = {"object", "kind", "path", "section_axes"}
LINE_OPT = {"section", "radius"}


class FloorError(ValueError):
    pass


def elements_digest(elements, sources=None):
    """sha256 of the canonical element JSON: the table is GENERATED from the .blend by
    table_from_geometry (sources = blend sha256s), never hand-edited; any edit after
    generation (a nudged coordinate, a dropped axis) no longer matches and is refused."""
    import hashlib
    blob = json.dumps({"elements": elements, "sources": sources}, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(blob.encode()).hexdigest()


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def _int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def _vec3(v):
    return isinstance(v, list) and len(v) == 3 and all(_num(x) for x in v)


def floors_for(width):
    """Floors in px at a render width (16:9). Final 1280 -> (14, 11, 1.5)."""
    k = width / RES_REF[0]
    return HEAD_LEN_PX * k, HEAD_BASE_PX * k, LINE_PX * k


CONE_DIRECTION_MIN_PX = 2.0     # tip offset floor at 1280 wide (scaled)
CONE_DIRECTION_BASE_FRAC = 0.2  # ... or this fraction of the base width


def is_cone_head(row):
    """3D cone vs flat dart, from the base-point geometry alone: a cone's
    base points form a ring around base_center (spread in both directions
    square to the axis, singular values comparable); a flat dart's base
    points lie on a segment (second singular value ~0)."""
    bp = np.asarray(row["base_points"], float)
    if len(bp) < 6:
        return False
    rel = bp - np.asarray(row["base_center"], float)
    sv = np.linalg.svd(rel, compute_uv=False)
    return bool(sv[0] > 0 and sv[1] > 0.3 * sv[0])


# ---------------------------------------------------------------- dump ----
def load_dump(dump_dir, prefix, names):
    """Read the camera + named columns of an eval dump (gen_proof_dump format), in
    sequential frame chunks (column slicing a frame-major memmap thrashes)."""
    with open(os.path.join(dump_dir, prefix + ".json")) as fh:
        meta = json.load(fh)
    keys = meta["keys"]
    if len(set(keys)) != len(keys):
        raise FloorError("dump keys contain duplicates: a row could read the wrong copy")
    idx = {k: i for i, k in enumerate(keys)}
    cam_key = meta.get("camera_key_exact")
    if cam_key not in idx:
        raise FloorError(f"dump camera_key_exact {cam_key!r} not in dump keys")
    if meta.get("types", {}).get(cam_key) != "CAMERA":
        raise FloorError(f"camera key {cam_key!r} is not type CAMERA")
    missing = [n for n in names if n not in idx]
    if missing:
        raise FloorError(f"objects not in dump keys (declared but absent): {missing}")
    shapes = meta["shapes"]
    F, N = shapes["pres.u8"]
    arr = {}
    for suf, dt, per in (("mw.f32", "<f4", 12), ("col.f32", "<f4", 4), ("pres.u8", "u1", 1),
                         ("ch.f32", "<f4", None)):
        path = os.path.join(dump_dir, f"{prefix}.{suf}")
        shp = tuple(shapes[suf])
        if os.path.getsize(path) != int(np.prod(shp)) * np.dtype(dt).itemsize:
            raise FloorError(f"{path} size does not match shapes {shp}")
        arr[suf] = np.memmap(path, dtype=dt, mode="r", shape=shp)
    want = sorted({idx[cam_key]} | {idx[n] for n in names})
    mw = np.empty((F, len(want), 12))
    col = np.empty((F, len(want), 4))
    pres = np.empty((F, len(want)), np.uint8)
    # only the camera channels are read (the full ch table is ~1600 channels)
    chan_names = [c for c in ("camera|lens", "camera|sensor_width",
                              "camera|shift_x", "camera|shift_y") if c in meta["channels"]]
    chan_idx = [meta["channels"].index(c) for c in chan_names]
    ch = np.empty((F, len(chan_idx)))
    for s in range(0, F, 256):
        e = min(F, s + 256)
        mw[s:e] = arr["mw.f32"][s:e][:, want]
        col[s:e] = arr["col.f32"][s:e][:, want]
        pres[s:e] = arr["pres.u8"][s:e][:, want]
        if chan_idx:
            ch[s:e] = arr["ch.f32"][s:e][:, chan_idx]
    pos = {k: want.index(idx[k]) for k in [cam_key] + list(names)}
    return {"meta": meta, "cam_key": cam_key, "pos": pos, "mw": mw.reshape(F, len(want), 3, 4),
            "col": col, "pres": pres, "ch": ch,
            "channels": chan_names, "frames": meta["frames"], "res": meta["res"]}


# ---------------------------------------------------------- projection ----
def _camera(d):
    chan = {c: i for i, c in enumerate(d["channels"])}
    for n in ("camera|lens", "camera|sensor_width"):
        if n not in chan:
            raise FloorError(f"dump channels missing {n!r}: refusing to assume a lens")
    lens = d["ch"][:, chan["camera|lens"]]
    sensor = d["ch"][:, chan["camera|sensor_width"]]
    if not (np.all(np.isfinite(lens)) and np.all(lens > 0) and np.all(np.isfinite(sensor))
            and np.all(sensor > 0)):
        raise FloorError("camera lens/sensor_width not finite and positive on every frame")
    for n in ("camera|shift_x", "camera|shift_y"):
        if n in chan and np.max(np.abs(d["ch"][:, chan[n]])) > 1e-6:
            raise FloorError(f"{n} is not 0: shifted projection not implemented")
    cam = d["mw"][:, d["pos"][d["cam_key"]]]
    if not np.all(np.isfinite(cam)):
        raise FloorError("camera matrix has non-finite values")
    det = np.linalg.det(cam[:, :, :3])
    norms = np.linalg.norm(cam[:, :, :3], axis=1)
    if np.min(det) <= 0 or np.max(np.abs(norms - 1)) > 1e-3:
        raise FloorError("camera matrix is improper or scaled")
    m4 = np.zeros((len(cam), 4, 4))
    m4[:, :3] = cam
    m4[:, 3, 3] = 1
    return np.linalg.inv(m4), lens / sensor


def project(inv, fpx_unit, pts, W, H):
    """pts (F,P,3) world -> (F,P,2) px and valid (F,P). Same maths as spec_eval.project."""
    rel = np.einsum("fij,fpj->fpi", inv[:, :3, :3], pts) + inv[:, None, :3, 3]
    z = -rel[..., 2]
    ok = z > NEAR
    zs = np.where(ok, z, 1.0)
    fpx = (fpx_unit * max(W, H))[:, None]
    px = np.stack([W / 2 + fpx * rel[..., 0] / zs, H / 2 - fpx * rel[..., 1] / zs], -1)
    return px, ok


def _world(m, local):
    """m (F,3,4), local (P,3) -> (F,P,3)."""
    return np.einsum("fij,pj->fpi", m[:, :, :3], np.asarray(local, float)) + m[:, None, :, 3]


def _inframe(px, W, H):
    return (px[..., 0] >= 0) & (px[..., 0] <= W) & (px[..., 1] >= 0) & (px[..., 1] <= H)


def _across(points, a, b):
    """Extent of points (F,K,2) across direction b-a (F,2); end-on -> largest span."""
    d = b - a
    n = np.linalg.norm(d, axis=-1)
    perp = np.stack([-d[:, 1], d[:, 0]], -1) / np.where(n > 1e-6, n, 1.0)[:, None]
    proj = np.einsum("fkc,fc->fk", points, perp)
    width = proj.max(1) - proj.min(1)
    end_on = ~(n > 1e-6)
    if end_on.any():
        p = points[end_on]
        width[end_on] = np.max(np.linalg.norm(p[:, :, None] - p[:, None], axis=-1), axis=(1, 2))
    return width


# ------------------------------------------------------------- drawn ------
def open_fraction(m, pres, axes):
    """Smallest per-axis world scale / its max over present frames (F,)."""
    s = np.linalg.norm(m[:, :, :3], axis=1)[:, axes]         # (F, k) column norms
    p = pres == 1
    if not p.any():
        return np.zeros(len(m))
    mx = np.maximum(s[p].max(0), ABS_SCALE_REF)
    return (s / mx).min(1)


def ramp_frames(drawn, frac):
    """Drawn frames whose open_frac differs from both drawn neighbours (mid grow/shrink)."""
    n = len(frac)
    prev_diff = np.ones(n, bool)
    next_diff = np.ones(n, bool)
    if n > 1:
        d = np.abs(np.diff(frac)) > RAMP_EPS
        both = drawn[1:] & drawn[:-1]
        prev_diff[1:] = ~both | d
        next_diff[:-1] = ~both | d
    return drawn & prev_diff & next_diff


def transit_exempt(drawn, frac):
    """Ramp frames exempt for at most MAX_TRANSIT_FRAMES of motion per ramp: a ramp run of
    <= MAX_TRANSIT_FRAMES is exempt whole; a longer run is exempt only for its first
    MAX_TRANSIT_FRAMES frames when it is a grow (frac rising at its start) and its last
    MAX_TRANSIT_FRAMES when it is a shrink (frac falling at its end); its other frames are
    judged. One second of scale motion is the entrance/exit; after that the viewer sees the
    element at its current size (approved Unit 2 GEN B016 grows dot -> 40% in 8 frames then
    to full over 39 more: its first second is exempt, frames 31-47 are judged and pass)."""
    small = ramp_frames(drawn, frac)
    ex = np.zeros_like(small)
    T = MAX_TRANSIT_FRAMES
    f = 0
    n = len(small)
    while f < n:
        if small[f]:
            g = f
            while g < n and small[g]:
                g += 1
            if g - f <= T:
                ex[f:g] = True
            else:
                if f + 1 < g and frac[f + 1] > frac[f]:
                    ex[f:f + T] = True
                if g - 2 >= f and frac[g - 1] < frac[g - 2]:
                    ex[g - T:g] = True
            f = g
        else:
            f += 1
    return ex


def _spans(mask, f0):
    out, f, n = [], 0, len(mask)
    while f < n:
        if mask[f]:
            g = f
            while g < n and mask[g]:
                g += 1
            out.append([f0 + f, f0 + g - 1])
            f = g
        else:
            f += 1
    return out


# ------------------------------------------------------------- check ------
def _validate_row(i, row, problems):
    where = f"elements[{i}]"
    if not isinstance(row, dict):
        problems.append(f"{where} is not an object")
        return None
    name = row.get("object")
    if isinstance(name, str) and name:
        where = f"elements[{i}] {name!r}"
    else:
        problems.append(f"{where}: object {name!r} is not a non-empty string")
        return None
    kind = row.get("kind")
    if kind == "head":
        allowed, req = HEAD_KEYS, HEAD_KEYS
    elif kind == "line":
        allowed, req = LINE_REQ | LINE_OPT, LINE_REQ
    else:
        problems.append(f"{where}: kind {kind!r} is not 'head' or 'line'")
        return None
    bad = False
    for k in sorted(set(row) - allowed):
        problems.append(f"{where}: unknown key {k!r} (misspelling?)")
        bad = True
    for k in sorted(req - set(row)):
        problems.append(f"{where}: missing {k!r} -- element not checked")
        bad = True
    if bad:
        return None
    if kind == "head":
        bp = row["base_points"]
        if not (_vec3(row["tip"]) and _vec3(row["base_center"]) and isinstance(bp, list)
                and len(bp) >= 2 and all(_vec3(p) for p in bp)):
            problems.append(f"{where}: tip/base_center/base_points are not finite [x,y,z] "
                            f"(base_points >= 2)")
            return None
        L = np.linalg.norm(np.subtract(row["tip"], row["base_center"]))
        span = max(np.linalg.norm(np.subtract(a, b)) for a in bp for b in bp)
        if L <= 1e-9 or span <= 1e-9:
            problems.append(f"{where}: degenerate head (length {L:.3g}, base span {span:.3g})")
            return None
        return where
    path = row["path"]
    if not (isinstance(path, list) and len(path) >= 2 and all(_vec3(p) for p in path)):
        problems.append(f"{where}: path is not >= 2 finite [x,y,z] points")
        return None
    if np.sum(np.linalg.norm(np.diff(np.asarray(path, float), axis=0), axis=1)) <= 1e-9:
        problems.append(f"{where}: path has zero length")
        return None
    if np.any(np.linalg.norm(np.diff(np.asarray(path, float), axis=0), axis=1) <= 1e-12):
        problems.append(f"{where}: path has a zero-length segment (duplicate point)")
        return None
    has_s, has_r = "section" in row, "radius" in row
    if has_s == has_r:
        problems.append(f"{where}: give exactly one of section / radius")
        return None
    if has_s:
        sec = row["section"]
        if not (isinstance(sec, list) and len(sec) >= 2 and all(_vec3(p) for p in sec)):
            problems.append(f"{where}: section is not >= 2 finite [x,y,z] offsets")
            return None
        if max(np.linalg.norm(p) for p in sec) <= 1e-9:
            problems.append(f"{where}: section has zero size")
            return None
        d = np.subtract(path[-1], path[0])
        ax_ = int(np.argmax(np.abs(d)))
        if len(path) != 2 or np.linalg.norm(np.delete(d, ax_)) > 1e-6 * abs(d[ax_]):
            problems.append(f"{where}: mesh line path is not one straight local-axis segment")
            return None
        if any(abs(p[ax_]) > 1e-6 * abs(d[ax_]) for p in sec):
            problems.append(f"{where}: section offsets not square to the path (axis {ax_})")
            return None
        want = [i for i in range(3) if i != ax_]
        sa = row["section_axes"]
        if not (isinstance(sa, list) and all(_int(a) for a in sa)) or sa != want:
            problems.append(f"{where}: section_axes {row['section_axes']!r} != {want} "
                            f"(the axes square to the path)")
            return None
        return where
    elif not (_num(row["radius"]) and row["radius"] > 0):
        problems.append(f"{where}: radius {row['radius']!r} is not a positive number")
        return None
    if row["section_axes"] != "all":
        problems.append(f"{where}: a bevelled-curve line needs section_axes 'all'")
        return None
    ax = row["section_axes"]
    if not (ax == "all" or (isinstance(ax, list) and 1 <= len(ax) <= 3
                            and all(_int(a) and 0 <= a <= 2 for a in ax)
                            and len(set(ax)) == len(ax))):
        problems.append(f"{where}: section_axes {ax!r} is not 'all' or distinct axis indices")
        return None
    return where


def _circle(radius, tangent, k=16):
    t = tangent / np.linalg.norm(tangent)
    a = np.cross(t, [0, 0, 1.0])
    if np.linalg.norm(a) < 1e-6:
        a = np.cross(t, [1.0, 0, 0])
    a /= np.linalg.norm(a)
    b = np.cross(t, a)
    ang = np.linspace(0, 2 * np.pi, k, endpoint=False)
    return radius * (np.cos(ang)[:, None] * a + np.sin(ang)[:, None] * b)


def measure_element(row, m, pres, alpha, inv, fpx_unit, W, H, line_samples, frame_step=1, in_range=None):
    """Per-frame measurements of one element. Returns dict of arrays.

    Projection is done only on judged frames (drawn and not transit-exempt): the
    verdict and stats never read a measurement from any other frame, and projecting
    every frame of every curve held cpu.lock for minutes on the Unit 3 census."""
    F = len(m)
    if row["kind"] == "head":
        axes = [0, 1, 2]
    else:
        axes = [0, 1, 2] if row["section_axes"] == "all" else row["section_axes"]
    frac = open_fraction(m, pres, axes)
    drawn = (pres == 1) & (alpha > ALPHA_EPS) & (frac >= DRAWN_SCALE_EPS)
    exempt = transit_exempt(drawn, frac)
    if in_range is not None:     # chunk: ramps found on the whole timeline, judged in range only
        drawn = drawn & in_range
        exempt = exempt & in_range
    judged = drawn & ~exempt
    out = {"frac": frac, "drawn": drawn, "exempt": exempt}
    idx = np.flatnonzero(judged)
    if frame_step > 1:   # sampled census: draft grid (every Nth frame), stated in stats
        idx = idx[idx % frame_step == 0]
    if row["kind"] == "head":
        length = np.full(F, np.nan)
        base = np.full(F, np.nan)
        vis = np.zeros(F, bool)
        if len(idx):
            local = [row["tip"], row["base_center"]] + row["base_points"]
            px, ok = project(inv[idx], fpx_unit[idx], _world(m[idx], local), W, H)
            v = (_inframe(px[:, 0], W, H) | _inframe(px[:, 1], W, H)) & ok.all(1)
            length[idx] = np.where(v, np.linalg.norm(px[:, 0] - px[:, 1], axis=-1), np.nan)
            base[idx] = np.where(v, _across(px[:, 2:], px[:, 1], px[:, 0]), np.nan)
            vis[idx] = v
        out.update(length=length, base=base, judged=judged & vis)
        return out
    width = np.full(F, np.nan)
    seen = np.zeros(F, bool)
    if len(idx):
        path = np.asarray(row["path"], float)
        fixed_sec = np.asarray(row["section"], float) if "section" in row else None
        samples, tangents, secs = [], [], []
        for a, b in zip(path[:-1], path[1:]):
            tn = (b - a) / np.linalg.norm(b - a)
            sec = fixed_sec if fixed_sec is not None else _circle(row["radius"], tn)
            for t in np.linspace(0, 1, line_samples + 1, endpoint=False):
                samples.append(a + t * (b - a))
                tangents.append(tn)
                secs.append(sec)
        tn = (path[-1] - path[-2]) / np.linalg.norm(path[-1] - path[-2])
        samples.append(path[-1])
        tangents.append(tn)
        secs.append(fixed_sec if fixed_sec is not None else _circle(row["radius"], tn))
        eps = 1e-4 * max(1e-6, float(np.max(np.linalg.norm(np.diff(path, axis=0), axis=1))))
        samples = np.asarray(samples)
        tangents = np.asarray(tangents)
        secs = np.asarray(secs)                                     # (S, K, 3)
        S, K = secs.shape[:2]
        # Pass 1 projects only centre + axis points (3/sample); pass 2 projects the
        # section only for (frame, sample) pairs whose centre is in the picture.
        # Same widths as projecting everything; off-picture curve samples (Unit 1
        # carry-over graphics in a tray close-up) cost 3 points, not 3 + K.
        axis_local = np.concatenate(
            [samples[:, None], samples[:, None] - eps * tangents[:, None],
             samples[:, None] + eps * tangents[:, None]], axis=1)   # (S, 3, 3)
        w_min = np.full(len(idx), np.inf)
        seen_idx = np.zeros(len(idx), bool)
        chunk = max(1, min(S, 2_000_000 // max(1, len(idx) * 3)))
        for s0 in range(0, S, chunk):
            blk = axis_local[s0:s0 + chunk]
            n = len(blk)
            px, ok = project(inv[idx], fpx_unit[idx],
                             _world(m[idx], blk.reshape(n * 3, 3)), W, H)
            px = px.reshape(len(idx), n, 3, 2)
            ok = ok.reshape(len(idx), n, 3)
            v = ok.all(2) & _inframe(px[:, :, 0], W, H)             # (F, n)
            pf, ps = np.nonzero(v)
            if not len(pf):
                continue
            a_px, b_px = px[pf, ps, 1], px[pf, ps, 2]
            for p0 in range(0, len(pf), max(1, 2_000_000 // K)):
                f_ = pf[p0:p0 + max(1, 2_000_000 // K)]
                s_ = ps[p0:p0 + max(1, 2_000_000 // K)]
                local = samples[s0 + s_][:, None] + secs[s0 + s_]   # (P, K, 3)
                world = np.einsum("pij,pkj->pki", m[idx[f_]][:, :, :3], local) \
                    + m[idx[f_]][:, None, :, 3]
                spx, sok = project(inv[idx[f_]], fpx_unit[idx[f_]], world, W, H)
                w = _across(spx, a_px[p0:p0 + len(f_)], b_px[p0:p0 + len(f_)])
                w = np.where(sok.all(1), w, np.inf)
                seen_idx[f_[sok.all(1)]] = True
                np.minimum.at(w_min, f_, w)
        width[idx] = np.where(seen_idx, w_min, np.nan)
        seen[idx] = seen_idx
    out.update(width=width, judged=judged & seen)
    return out


def check_screen_floors(table, dump, frame_step=1, frame_range=None):
    """Return (ok, problems, stats). Pure on loaded data; never raises on bad input.
    frame_range (a, b), inclusive scene frames: judge only those frames (a draft chunk);
    ramps are still found on the whole timeline so a grow crossing the boundary is exempt."""
    problems, stats = [], {}
    if not (_int(frame_step) and frame_step >= 1):
        return False, [f"frame_step {frame_step!r} is not a positive integer"], stats
    if frame_range is not None and not (
            isinstance(frame_range, (tuple, list)) and len(frame_range) == 2
            and all(_int(x) for x in frame_range) and 1 <= frame_range[0] <= frame_range[1]):
        return False, [f"frame_range {frame_range!r} is not (first, last) scene frames"], stats
    if not isinstance(table, dict):
        return False, ["table is not an object"], stats
    for k in sorted(set(table) - TOP_KEYS):
        problems.append(f"unknown top-level key {k!r}")
    for k in sorted(TOP_KEYS - set(table)):
        problems.append(f"missing top-level key {k!r}")
    if problems:
        return False, problems, stats
    if table["res_ref"] != [1280, 720]:
        problems.append(f"res_ref {table['res_ref']!r} is not [1280, 720]: floors are "
                        f"defined at the final picture")
    ls = table["line_samples"]
    if not (_int(ls) and 1 <= ls <= 64):
        problems.append(f"line_samples {ls!r} is not an integer 1..64")
    rows = table["elements"]
    if not (isinstance(rows, list) and rows):
        return False, problems + ["elements is missing or empty: nothing was checked"], stats
    cnt = table["element_count"]
    if not (_int(cnt) and cnt == len(rows)):
        problems.append(f"element_count {cnt!r} != {len(rows)} rows: a row was dropped "
                        f"or invented")
    if not (isinstance(table["sources"], list) and table["sources"] and all(
            isinstance(x, dict) and set(x) == {"path", "sha256"}
            and isinstance(x["path"], str) and x["path"].strip() == x["path"] != ""
            and isinstance(x["sha256"], str) and re.fullmatch(r"[0-9a-f]{64}", x["sha256"])
            for x in table["sources"])):
        problems.append("sources is not a non-empty list of {path, sha256} (which .blend "
                        "the geometry came from)")
    try:
        dig = elements_digest(rows, table["sources"])
    except (TypeError, ValueError):
        dig = None
    if dig is None or table["elements_sha256"] != dig:
        problems.append("elements_sha256 does not match the elements: table edited after "
                        "generation (regenerate with table_from_geometry)")
    good, seen = [], set()
    for i, row in enumerate(rows):
        w = _validate_row(i, row, problems)
        if w is None:
            continue
        if row["object"] in seen:
            problems.append(f"{w}: duplicate row")
            continue
        seen.add(row["object"])
        good.append(row)
    if problems:
        return False, problems, stats
    try:
        W, H = (float(v) for v in dump["res"])
        if abs(W * 720 - H * 1280) > 1e-6:
            raise FloorError(f"dump res {dump['res']} is not 16:9: floor scaling undefined")
        inv, fpx_unit = _camera(dump)
    except (FloorError, KeyError, TypeError, ValueError) as exc:
        return False, [f"dump unusable: {exc}"], stats
    f0 = dump["frames"][0]
    in_range = None
    if frame_range is not None:
        fr = np.arange(len(dump["mw"])) + f0
        if frame_range[0] < fr[0] or frame_range[1] > fr[-1]:
            return False, [f"frame_range {list(frame_range)} outside the dump's frames "
                           f"{int(fr[0])}-{int(fr[-1])}"], stats
        in_range = (fr >= frame_range[0]) & (fr <= frame_range[1])
    fl, fb, fw = floors_for(W)
    cache = {}   # instance copies (#2) share geometry + matrices: measure once, exactly
    for row in good:
        name = row["object"]
        if name not in dump["pos"]:
            problems.append(f"{name!r}: not loaded from the dump")
            continue
        j = dump["pos"][name]
        pres = dump["pres"][:, j]
        if not set(np.unique(pres).tolist()) <= {0, 1}:
            problems.append(f"{name!r}: pres values {sorted(set(np.unique(pres).tolist()))} "
                            f"outside {{0, 1}}")
            continue
        m = dump["mw"][:, j]
        if not np.all(np.isfinite(m)):
            problems.append(f"{name!r}: world matrix has non-finite values")
            continue
        dets = np.linalg.det(m[:, :, :3])
        if np.any((pres == 1) & (dets < 0)):
            problems.append(f"{name!r}: mirrored (det < 0) world matrix on a present frame")
            continue
        alpha = dump["col"][:, j, 3]
        key = (json.dumps({k: v for k, v in row.items() if k != "object"}, sort_keys=True),
               m.tobytes(), pres.tobytes(), alpha.tobytes())
        r = cache.get(key)
        if r is None:
            r = measure_element(row, m, pres, alpha, inv, fpx_unit, W, H,
                                table["line_samples"], frame_step, in_range)
            cache[key] = r
        st = {"kind": row["kind"], "frame_step": frame_step,
              "frame_range": list(frame_range) if frame_range else None, "frames_drawn": int(r["drawn"].sum()),
              "frames_exempt_transit": int(r["exempt"].sum()),
              "frames_judged": int(r["judged"].sum())}
        if row["kind"] == "head":
            cone = is_cone_head(row)
            st["head_kind"] = "cone" if cone else "flat"
            if cone:
                # base floor + direction (tip offset), length reported
                direction_floor = np.maximum(
                    CONE_DIRECTION_MIN_PX * (W / RES_REF[0]),
                    CONE_DIRECTION_BASE_FRAC * r["base"])
                bad = r["judged"] & ((r["base"] < fb - 1e-9)
                                     | (r["length"] < direction_floor - 1e-9))
            else:
                bad = r["judged"] & ((r["length"] < fl - 1e-9) | (r["base"] < fb - 1e-9))
            for key in ("length", "base"):
                v = np.where(r["judged"], r[key], np.nan)
                if np.all(np.isnan(v)):
                    st[f"min_{key}_px"] = None
                else:
                    k = int(np.nanargmin(v))
                    st[f"min_{key}_px"] = round(float(v[k]), 3)
                    st[f"min_{key}_frame"] = f0 + k
        else:
            bad = r["judged"] & (r["width"] < fw - 1e-9)
            v = np.where(r["judged"], r["width"], np.nan)
            if np.all(np.isnan(v)):
                st["min_width_px"] = None
            else:
                k = int(np.nanargmin(v))
                st["min_width_px"] = round(float(v[k]), 3)
                st["min_width_frame"] = f0 + k
        st["frames_below"] = int(bad.sum())
        st["spans_below"] = _spans(bad, f0)
        stats[name] = st
        if st["frames_drawn"] and not st["frames_judged"] and not st["frames_exempt_transit"]:
            st["note"] = "drawn but never in picture"
        if bad.any():
            sp = st["spans_below"]
            if row["kind"] == "head" and st.get("head_kind") == "cone":
                what = (f"cone head below base {fb:.1f} px / direction floor: "
                        f"min length {st['min_length_px']} px "
                        f"f{st.get('min_length_frame')} (reported, not floored), "
                        f"min base {st['min_base_px']} px "
                        f"f{st.get('min_base_frame')}")
            elif row["kind"] == "head":
                what = (f"head below {fl:.1f} x {fb:.1f} px: min length "
                        f"{st['min_length_px']} px f{st.get('min_length_frame')}, min base "
                        f"{st['min_base_px']} px f{st.get('min_base_frame')}")
            else:
                what = (f"line below {fw:.2f} px: min width {st['min_width_px']} px "
                        f"f{st.get('min_width_frame')}")
            problems.append(f"{name!r}: {what}; {st['frames_below']} frames in "
                            f"{len(sp)} spans, first {sp[:3]}")
    if not any(s["frames_judged"] for s in stats.values()):
        if frame_range is not None and stats and not any(s["frames_drawn"] for s in stats.values()):
            pass   # chunk with no head/line drawn in range: nothing to judge, stated in stats
        else:
            problems.append("no element was judged on any frame: nothing was measured")
    return not problems, problems, stats


# ------------------------------------------------------- table builder ----
HEAD_PATTERNS = [r"^Arrowhead(\.\d+)?$", r"^Arrowhead \| ", r"^B016 \| arrowhead(\.\d+)?$", r"^Direction \| head$",
                 r"^Head \| ",   # kit arrow heads, Unit 6 naming (U6-SCREEN-FLOORS-CLASSIFY)
                 r"^Mean \u2022 head$"]   # Unit 5 mean arrow head (U5-ARCS-DASHES-2)
LINE_PATTERNS = [r"^Shaft \| ", r"^Rod \| ", r"^B016 \| shaft(\.\d+)?$", r"^Leader \| ", r"^Leader thread \| ",
                 r"^Arc \| arc-\d+$", r"^Mean \u2022 shaft( edge)?$", r"^Common run$",
                 r"^Glow run \| (canoe|carrack|coracle|cutter|galleon|houseboat|hovercraft|kayak|longship|runabout|speedboat|trireme|yacht|step original|house mean)$",
                 r"^Order \| leader(\.\d+)?$", r"^Thread \| (twist|shadow)(\.\d+)?$",
                 r"^B035 \| Copper line$", r"^Major axis(\.\d+)?$",
                 r"^Line \| (Datum|Inlaid ink)(\.\d+)?$", r"^Ray(\.\d+)?$",
                 r"^Echo \| ", r"^From words to numbers$", r"^B004 \| ", r"^B005 \| ",
                 r"^Viewfinder corner(\.\d+)?$"]
# Objects the broad scan finds that are NOT on-screen graphics lines/heads, with reason.
EXCLUDED = {
    r"^Walnut \| stringing(\.\d+)?$": "furniture inlay (set dressing), not a graphic line",
    r"^Models \| fine keyline$": "model outline inside the set, not a graphic line",
    r"^B008 \| Tray": "the tray itself",
    r"^(Carriage|Key) \| stem": "typewriter prop parts",
    r"^Iron shaft$": "composing-stick prop part (B015)",
    r"^Reader \| needle(\.\d+)?$": "gauge prop needle",
    r"^Keyboard \| cord$": "set dressing cable",
    r"^Ivy runners(\.\d+)?$": "set dressing plant",
    r"^Focus ring(\.\d+)?$": "camera prop part",
    r"^Keeper \| yoke(\.\d+)?$": "camera prop part",
    r"^Camera rig \| ": "camera rig rail (not rendered)",
    r"^GridAsset \| lines$": "master grid asset (kit/grid_asset.py); grid lines have their own "
                              "floor (grid_asset FLOOR_PX through the GN width group), out of scope here",
    r"^Axis dash \| ": "axis GN screen-dash line: radius driver holds width screen-constant at "
                              "max(width_px, 1.5 px floor) (kit/arrow_layer.py build_axis_dashes); "
                              "the base mesh has no position layer to measure (was LINE until the "
                              "first census on it crashed geometry extraction, U6 C1)",
    r"^Origin grid \| .* \| z[+-] ruler$": "origin-grid Z ruler: GN screen-dash line whose radius "
                              "driver holds it 1.8 px wide on screen (kit/grid_asset.py ZAXIS_HALF_PX); "
                              "the base mesh has no position layer to measure, grid floor is the grid "
                              "asset's own (as GridAsset | lines)",
    r"^Home \d+ \| (detail|gold|line|rim)$": "house drawing line-art parts (illustration strokes), "
                              "not graphic arrow lines",
    r"^(carrack|cutter|houseboat|kayak|liner) \| (detail|gold|line|rim)$":
                              "boat drawing line-art parts (illustration strokes), not graphic arrow lines",
    r"^Dash \| (canoe|carrack|coracle|cutter|galleon|houseboat|hovercraft|kayak|longship|runabout|speedboat|trireme|yacht)$": "Unit 5 straight GN screen-dash line: radius driver holds width "
                              "screen-constant at max(width_px, 1.5 px floor), width_px 2 declared "
                              "and floor-refused at plan (kit/arrow_layer.py build_dashes); the base "
                              "mesh has no position layer to measure (U5-ARCS-DASHES-2)",
    r"^Arc \| (canoe|carrack|coracle|cutter|galleon|houseboat|hovercraft|kayak|longship|runabout|speedboat|trireme|yacht)$": "Unit 5 bend GN arc tube: radius is the tip shaft radius "
                              "(kit/arrow_layer.py build_bend), judged as Shaft | <boat>; the base "
                              "mesh has no position layer to measure (U5-ARCS-DASHES-2)",
}
SCAN = re.compile(r"(?i)arrow|head|shaft|leader|thread|tether|copper|axis|rod|ray|line|stem|"
                  r"string|ruler|tick|pointer|needle|spoke|dash|stroke|wire|cord|"
                  r"glow run|common run|arc \||mean \u2022 (shaft|head)")


def base_name(key):
    return re.sub(r"#\d+$", "", key)


def classify(key):
    b = base_name(key)
    if any(re.search(p, b) for p in HEAD_PATTERNS):
        return "head"
    if any(re.search(p, b) for p in LINE_PATTERNS):
        return "line"
    for p, why in EXCLUDED.items():
        if re.search(p, b):
            return "excluded:" + why
    return None


def scope(meta):
    """Census of candidate keys: every MESH/CURVE key the broad scan or curve type
    finds is classified (head/line) or excluded with a reason; anything else refuses."""
    types = meta["types"]
    rows, excluded, unclassified = [], {}, []
    for k in meta["keys"]:
        if types.get(k) not in ("MESH", "CURVE"):
            continue
        if not (SCAN.search(k) or types[k] == "CURVE"):
            continue
        c = classify(k)
        if c is None:
            unclassified.append(k)
        elif c.startswith("excluded:"):
            excluded[k] = c[9:]
        else:
            rows.append((k, c))
    if unclassified:
        raise FloorError(f"unclassified candidate objects (add to a pattern or EXCLUDED "
                         f"with a reason): {unclassified}")
    return rows, excluded


def head_from_verts(verts, label):
    """Tip / base from vertices: the axis direction (+-X/Y/Z) with a point-like apex set
    (spread < 25% of the base span) at its max and a wide base set at its min. Exactly
    one direction must qualify."""
    v = np.asarray(verts, float)
    if len(v) < 3:
        raise FloorError(f"{label}: head mesh has {len(v)} vertices")
    cands = []
    for ax in range(3):
        for sgn in (1, -1):
            c = sgn * v[:, ax]
            L = c.max() - c.min()
            if L <= 1e-9:
                continue
            tol = 1e-4 * L + 1e-7
            ap, bs = v[c >= c.max() - tol], v[c <= c.min() + tol]
            if len(bs) < 2:
                continue
            perp = [a for a in range(3) if a != ax]
            spread = lambda s: max(np.linalg.norm(p[perp] - q[perp]) for p in s for q in s)
            bspan = spread(bs)
            if bspan > 0.3 * L and spread(ap) < 0.25 * bspan:
                cands.append((ax, sgn, ap, bs))
    if len(cands) != 1:
        raise FloorError(f"{label}: head axis ambiguous ({len(cands)} candidate directions)")
    ax, sgn, ap, bs = cands[0]
    tip = ap.mean(0)
    base_c = bs.mean(0)
    base_c[ax] = bs[0][ax]
    tip_c = tip.copy()
    return {"tip": tip_c.tolist(), "base_center": base_c.tolist(),
            "base_points": [p.tolist() for p in bs]}


def line_from_mesh(verts, label):
    """Straight tube/bar along its longest local bbox axis: path = the two end centres,
    section = the vertices at one end relative to the axis (ring or corners)."""
    v = np.asarray(verts, float)
    lo, hi = v.min(0), v.max(0)
    d = hi - lo
    ax = int(np.argmax(d))
    if d[ax] <= 1e-9:
        raise FloorError(f"{label}: zero-length line mesh")
    c = (lo + hi) / 2
    a, b = c.copy(), c.copy()
    a[ax], b[ax] = lo[ax], hi[ax]
    end = v[v[:, ax] <= lo[ax] + 1e-4 * d[ax] + 1e-7]
    sec = end - end.mean(0)
    sec[:, ax] = 0
    if len(sec) < 2 or np.max(np.linalg.norm(sec, axis=1)) <= 1e-9:
        raise FloorError(f"{label}: line mesh end has no section")
    axes = [i for i in range(3) if i != ax]
    return {"path": [a.tolist(), b.tolist()], "section": sec.tolist(), "section_axes": axes}


def finish_table(elements, sources, line_samples=8):
    return {"res_ref": [1280, 720], "element_count": len(elements),
            "line_samples": line_samples, "sources": sources, "elements": elements,
            "elements_sha256": elements_digest(elements, sources)}


def table_from_geometry(meta, geom, sources, line_samples=8):
    """geom: {object base name: screen_floors_geom record}; sources: [{path, sha256}]
    of the blends read. Returns (table, excluded)."""
    rows, excluded = scope(meta)
    elements = []
    for key, kind in rows:
        g = geom.get(base_name(key))
        if g is None:
            raise FloorError(f"{key!r}: no geometry record for {base_name(key)!r}")
        if kind == "head":
            if g["code"] != "ME":
                raise FloorError(f"{key!r}: head is not a mesh")
            elements.append(dict(object=key, kind="head", **head_from_verts(g["verts"], key)))
        elif g["code"] == "ME":
            elements.append(dict(object=key, kind="line", **line_from_mesh(g["verts"], key)))
        else:
            if not (g["bevel_depth"] > 0):
                raise FloorError(f"{key!r}: curve bevel_depth {g['bevel_depth']} renders no "
                                 f"line (extrude/bevel object not read)")
            if len(g["splines"]) != 1:
                raise FloorError(f"{key!r}: {len(g['splines'])} splines (one expected)")
            pts = g["splines"][0]["points"]
            if g["splines"][0]["cyclic"]:
                pts = pts + [pts[0]]
            elements.append({"object": key, "kind": "line", "path": pts,
                             "radius": g["bevel_depth"], "section_axes": "all"})
    return finish_table(elements, sources, line_samples), excluded


def main(argv):
    if len(argv) < 4:
        print("usage: check_screen_floors.py <table.json> <dump_dir> <prefix> [--range A-B] [--json OUT]",
              file=sys.stderr)
        return 2
    try:
        table = json.load(open(argv[1]))
        names = [r["object"] for r in table["elements"]]
        dump = load_dump(argv[2], argv[3], names)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"FAIL: cannot load inputs: {exc}")
        return 1
    rng = None
    if "--range" in argv:
        try:
            a_, b_ = argv[argv.index("--range") + 1].split("-")
            rng = (int(a_), int(b_))
        except (IndexError, ValueError):
            print("FAIL: --range must be FIRST-LAST scene frames")
            return 2
    ok, problems, stats = check_screen_floors(table, dump, frame_range=rng)
    for p in problems:
        print(f"FAIL: {p}")
    if "--json" in argv:
        json.dump({"ok": ok, "problems": problems, "stats": stats},
                  open(argv[argv.index("--json") + 1], "w"), indent=1)
    if ok:
        fl, fb, fw = floors_for(float(dump["res"][0]))
        print(f"PASS: {len(stats)} elements at or above flat heads {fl:.1f}x{fb:.1f} px, "
              f"cone heads base {fb:.1f} px + direction, lines "
              f"{fw:.2f} px on every judged frame")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
