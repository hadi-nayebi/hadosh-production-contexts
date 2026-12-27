#!/usr/bin/env python3
"""Dashed/solid line audit over the Unit 4 dump (read-only prep).

Rule (Hadi Dec 24 23:02): dash/gap length constant on screen, more
dashes as the camera nears, no long breaks; a solid line never
renders thinner than ~1.5 px.  Kit reference: grid line 1.5 px,
principal 2.6 px full width (kit/origin_grid.py half widths
0.75/1.3 px, screen-constant GN).

Census universe is every dump key, not a keyword pattern: each key
is classified by anchored name pattern + type + geometry into
grid-line / leader-thread / drop-dash segment / named line /
curve-stroke / geometry line-like near-miss (named, furniture
families) / other.  An extra member of a judged family (suffix
variant the pattern does not anchor) refuses by name.

Width per drawn frame: cross dimension (middle bbox dim for mesh,
2*bevel_depth for curve) scaled by the world basis norm of that
axis, projected at the object origin through the dump camera:
width_px = cross_world * (lens/sensor*1280) / depth.  Settled =
basis scale >= 90% of the object's own max (grow-from-dot entrance
is legitimately thin).  FAIL-THIN: settled min width < 1.5 px.
Drop-dash groups (B039 | Drop <boat> segment objects = one baked
dashed line): per frame dash length and gap in px from projected
segment endpoints/centres; FAIL-DASH when dash px range ratio
> 1.5 over the drawn life (not screen-constant) or median gap
> 2x median dash (long break).
"""
import argparse, csv, json, math, os, re, sys
import numpy as np

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
W = 1280.0
FLOOR_PX = 1.5
DASH_RATIO_MAX = 1.5
GAP_RATIO_MAX = 2.0

PATTERNS = [
    ("grid-line", re.compile(
        r"^(B037 \| Parallel to (size|history)|"
        r"(Size|History) division|Principal measure|Major axis|"
        r"Spindle \| inlay)(\.\d+)?$", re.I)),
    ("leader-thread", re.compile(
        r"^(Clear plate \| )?Leader thread \| \w+$", re.I)),
    ("drop-dash", re.compile(r"^B039 \| Drop (\w+)(\.\d+)?$", re.I)),
    ("named-line", re.compile(
        r"^(B035 \| Copper line|(Clear plate \| )?Filament \| \w+|"
        r"B045 \| Highlight|History \| Depth cue|"
        r"Corner \| Receding tick|Corner extension|"
        r"Drop \| warm (core|edge))(\.\d+)?$", re.I)),
    ("line-rig", re.compile(
        r"^(B039 \| Fine leader \w+|Leader \| \w+|"
        r"Grid .+|B008 \| Tray . drop)$", re.I)),
]
# broad tokens: a key carrying one but matching no anchored pattern
# is an extra member -> refuse by name, never named-and-skipped
BROAD = re.compile(r"parallel|division|leader|thread|drop|filament|"
                   r"copper line|depth cue|receding tick", re.I)


def classify(name, typ, dims):
    for cls, pat in PATTERNS:
        if pat.match(name):
            return cls
    if BROAD.search(name):
        return "REFUSE-extra-member"
    if typ == "CURVE":
        return "curve-stroke"
    if typ == "MESH" and dims:
        d = sorted(dims, reverse=True)
        if d[0] > 0.02 and d[0] > 6 * max(d[1], 1e-9):
            return "near-miss-line-like"
    return "other"


def judge_width(settled_widths):
    if not len(settled_widths):
        return "UNJUDGED-never-drawn-at-scale"
    return "FAIL-THIN" if float(np.min(settled_widths)) < FLOOR_PX \
        else "PASS"


def judge_dash(dash_px, gap_px):
    if len(dash_px) < 3:
        return "UNJUDGED-few-frames"
    ratio = float(np.max(dash_px) / max(np.min(dash_px), 1e-9))
    gap_ratio = float(np.median(gap_px) /
                      max(np.median(dash_px), 1e-9)) if len(gap_px) \
        else 0.0
    if ratio > DASH_RATIO_MAX or gap_ratio > GAP_RATIO_MAX:
        return "FAIL-DASH"
    return "PASS"


def load_dump(dump_dir, label):
    meta = json.load(open(os.path.join(dump_dir, label + ".json")))
    nf, nk = meta["shapes"]["pres.u8"]
    mw = np.memmap(os.path.join(dump_dir, label + ".mw.f32"),
                   dtype="<f4", mode="r").reshape(nf, nk, 3, 4)
    pres = np.memmap(os.path.join(dump_dir, label + ".pres.u8"),
                     dtype="u1", mode="r").reshape(nf, nk)
    ch = np.memmap(os.path.join(dump_dir, label + ".ch.f32"),
                   dtype="<f4", mode="r").reshape(
                       tuple(meta["shapes"]["ch.f32"]))
    return meta, mw, pres, ch


def camera(meta, mw, ch):
    keys, chans = meta["keys"], meta["channels"]
    cam = np.asarray(mw[:, keys.index(meta["camera_key_exact"])],
                     dtype=np.float64)
    cam4 = np.concatenate(
        [cam, np.tile([0, 0, 0, 1.0], (len(cam), 1, 1))], axis=1)
    lens = np.asarray(ch[:, chans.index("camera|lens")], float)
    sensor = np.asarray(ch[:, chans.index("camera|sensor_width")],
                        float)
    return np.linalg.inv(cam4), lens / sensor * W


def project(cam_inv, fpx, world):
    """world (frames,3) -> px (frames,2), depth (frames,)"""
    rel = np.einsum("fij,fj->fi", cam_inv[:, :3, :3], world) \
        + cam_inv[:, :3, 3]
    depth = -rel[:, 2]
    with np.errstate(divide="ignore", invalid="ignore"):
        px = np.stack([W / 2 + fpx * rel[:, 0] / depth,
                       360.0 - fpx * rel[:, 1] / depth], axis=-1)
    return px, depth


def widths(meta, mw, pres, cam_inv, fpx, idx, cross, axis):
    """per drawn frame width px + settled mask for object idx.
    cross: local cross dimension; axis: local axis index or None
    (curve: mean basis norm)."""
    m = np.asarray(mw[:, idx], dtype=np.float64)
    norms = np.linalg.norm(m[:, :, :3], axis=1)      # (frames,3)
    scale = norms.mean(axis=1) if axis is None else norms[:, axis]
    drawn = (np.asarray(pres[:, idx]) > 0) & (norms.max(axis=1) > 1e-3)
    _, depth = project(cam_inv, fpx, m[:, :, 3])
    front = drawn & (depth > 0.1) & np.isfinite(depth)
    w = np.where(front, cross * scale * fpx / np.where(front, depth, 1),
                 np.nan)
    smax = scale[drawn].max() if drawn.any() else 0.0
    settled = front & (scale >= 0.9 * smax)
    return drawn, front, settled, w, depth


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


def known_bad():
    ok = True
    # plants through classify()+judge together
    plants = [
        ("B037 | Parallel to size#2", "MESH", [0.008, 4.7, 0],
         "REFUSE-extra-member"),
        ("Leader thread | speedboat.001", "MESH", [0.01, 0.01, 0.3],
         "REFUSE-extra-member"),
        ("b039 | drop canoe", "MESH", [0.01, 0.01, 0.04], "drop-dash"),
        ("Oiled floorboard", "MESH", [0.1, 2.0, 0.02],
         "near-miss-line-like"),
        ("Ray", "CURVE", None, "curve-stroke"),
    ]
    for name, typ, dims, want in plants:
        got = classify(name, typ, dims)
        print("plant classify %-34s %s (want %s)" % (name, got, want))
        ok = ok and got == want
    for label, ws, want in (
            ("planted thin solid 0.8px", np.array([0.8, 0.9]),
             "FAIL-THIN"),
            ("kit grid line 1.5px", np.array([1.5, 1.5]), "PASS"),
            ("kit principal 2.6px", np.array([2.6, 2.6]), "PASS")):
        got = judge_width(ws)
        print("%s: %s (want %s)" % (label, got, want))
        ok = ok and got == want
    for label, dash, gap, want in (
            ("planted stretched dash 10->30px",
             np.linspace(10, 30, 20), np.linspace(10, 30, 20),
             "FAIL-DASH"),
            ("planted long break gap 3x dash",
             np.full(20, 12.0), np.full(20, 36.0), "FAIL-DASH"),
            ("screen-constant dash 12px",
             np.full(20, 12.0), np.full(20, 12.0), "PASS")):
        got = judge_dash(dash, gap)
        print("%s: %s (want %s)" % (label, got, want))
        ok = ok and got == want
    # locked Unit 3 GEN reference lines, same width code path
    meta, mw, pres, ch = load_dump(
        os.path.join(PROJ, "unit3-build/dump"), "v6")
    cam_inv, fpx = camera(meta, mw, ch)
    geom = json.load(open(os.path.join(
        PROJ, "unit3-build/dump/geom-v6.json")))["meshes"]
    for name in ("Size division", "Leader thread | carrack",
                 "Major axis"):
        dims = geom[name]["evaluated"]["dims"]
        axis = int(np.argsort(dims)[1])
        drawn, front, settled, w, _ = widths(
            meta, mw, pres, cam_inv, fpx, meta["keys"].index(name),
            dims[axis], axis)
        sw = w[settled]
        print("U3 reference %-26s settled width min %.2f median %.2f "
              "px over %d frames verdict %s"
              % (name, np.min(sw), np.median(sw), len(sw),
                 judge_width(sw)))
    print("KNOWN-BAD", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def u4(csv_path):
    meta, mw, pres, ch = load_dump(
        os.path.join(PROJ, "unit4-build/dump"), "v3")
    keys, types = meta["keys"], meta["types"]
    cam_inv, fpx = camera(meta, mw, ch)
    geom = json.load(open(os.path.join(
        PROJ, "unit4-build/dump/geom-v3.json")))["meshes"]
    dump = json.load(open(os.path.join(
        PROJ, "unit4-build/dump/dump-v3.json")))
    bevel = {o["name"]: o["data"]["bevel_depth"]
             for o in dump["objects"] if o["type"] == "CURVE"}

    rows, refusals, drop_groups = [], [], {}
    from collections import Counter
    for i, k in enumerate(keys):
        dims = geom[k]["evaluated"]["dims"] if k in geom else None
        cls = classify(k, types[k], dims)
        if cls == "REFUSE-extra-member":
            refusals.append(k)
        drawn_any = bool((np.asarray(pres[:, i]) > 0).any())
        row = dict(object=k, type=types[k], **{"class": cls},
                   drawn=drawn_any, verdict="", settled_min_px="",
                   settled_median_px="", below_floor_span="",
                   drawn_span="")
        if cls in ("grid-line", "leader-thread", "named-line",
                   "drop-dash", "curve-stroke") and drawn_any:
            if cls == "curve-stroke":
                base = re.sub(r"#\d+$", "", k)
                cross, axis = 2 * bevel.get(base, 0.0), None
                if cross <= 0:
                    row["verdict"] = "UNJUDGED-no-bevel"
                    rows.append(row); continue
            else:
                if dims is None:
                    refusals.append(k + ": no geometry")
                    rows.append(row); continue
                axis = int(np.argsort(dims)[1])
                cross = dims[axis]
            drawn, front, settled, w, depth = widths(
                meta, mw, pres, cam_inv, fpx, i, cross, axis)
            frames = np.where(drawn)[0] + 1
            row["drawn_span"] = spans(frames)
            sw = w[settled]
            row["verdict"] = judge_width(sw)
            if len(sw):
                row["settled_min_px"] = round(float(np.min(sw)), 2)
                row["settled_median_px"] = round(
                    float(np.median(sw)), 2)
                below = np.where(settled & (w < FLOOR_PX))[0] + 1
                row["below_floor_span"] = spans(below) if len(below) \
                    else ""
            if cls == "drop-dash":
                boat = re.match(r"^B039 \| Drop (\w+)", k, re.I).group(1)
                drop_groups.setdefault(boat.lower(), []).append(i)
        rows.append(row)

    print("census keys %d rows %d difference %d"
          % (len(keys), len(rows), len(keys) - len(rows)))
    print("class:", dict(Counter(r["class"] for r in rows)))
    print("drawn by class:", dict(Counter(
        r["class"] for r in rows if r["drawn"])))
    judged = [r for r in rows if r["verdict"]]
    print("verdicts:", dict(Counter(r["verdict"] for r in judged)))
    nj = sum(1 for r in judged if not r["verdict"].startswith("UNJUDGED"))
    print("census judged_count %d named_unjudged_count %d"
          % (nj, len(rows) - nj))
    for cls in ("grid-line", "leader-thread", "named-line",
                "drop-dash", "curve-stroke"):
        sel = [r for r in judged if r["class"] == cls]
        if sel:
            print("%s judged %d verdicts %s settled-min range "
                  "%.2f..%.2f px"
                  % (cls, len(sel),
                     dict(Counter(r["verdict"] for r in sel)),
                     min(r["settled_min_px"] for r in sel
                         if r["settled_min_px"] != ""),
                     max(r["settled_min_px"] for r in sel
                         if r["settled_min_px"] != "")))
    thin = [r for r in judged if r["verdict"] == "FAIL-THIN"]
    fam = Counter(re.sub(r"(\.\d+|#\d+)$", "", r["object"])
                  for r in thin)
    print("FAIL-THIN families:", dict(fam))
    for r in sorted(thin, key=lambda r: r["settled_min_px"])[:15]:
        print("  thin %.2fpx median %.2f %s below %s"
              % (r["settled_min_px"], r["settled_median_px"],
                 r["object"], r["below_floor_span"]))
    near = Counter(re.sub(r"(\.\d+|#\d+)$", "", r["object"])
                   for r in rows if r["class"] == "near-miss-line-like")
    print("near-miss line-like families:", dict(near.most_common()))

    # drop-dash groups: dash/gap px per frame
    seg_max = {}
    for idxs in drop_groups.values():
        for i in idxs:
            m = np.asarray(mw[:, i], dtype=np.float64)
            ax0 = int(np.argmax(geom[keys[i]]["evaluated"]["dims"]))
            seg_max[i] = np.linalg.norm(
                m[:, :, :3], axis=1)[:, ax0].max()
    print("drop-dash groups:")
    for boat, idxs in sorted(drop_groups.items()):
        dash_all, gap_all, fr_all = [], [], []
        for f in range(len(pres)):
            centres, ends = [], []
            for i in idxs:
                m = np.asarray(mw[f, i], dtype=np.float64)
                norms = np.linalg.norm(m[:, :3], axis=0)
                if pres[f, i] == 0 or norms.max() <= 1e-3:
                    continue
                ax0 = int(np.argmax(
                    geom[keys[i]]["evaluated"]["dims"]))
                if norms[ax0] < 0.9 * seg_max[i]:
                    continue
                dims = geom[keys[i]]["evaluated"]["dims"]
                ax = int(np.argmax(dims))
                half = m[:, ax] * (dims[ax] / 2)
                centres.append(m[:, 3])
                ends.append((m[:, 3] - half, m[:, 3] + half))
            if len(centres) < 2:
                continue
            ci = cam_inv[f:f + 1].repeat(len(centres), axis=0)
            px, depth = project(ci, np.repeat(fpx[f], len(centres)),
                                np.array(centres))
            if (depth <= 0.1).any():
                continue
            order = np.argsort(px[:, 1])
            px = px[order]
            dash = []
            for a, b in ends:
                pa, _ = project(cam_inv[f:f + 1], fpx[f:f + 1],
                                a[None, :])
                pb, _ = project(cam_inv[f:f + 1], fpx[f:f + 1],
                                b[None, :])
                dash.append(float(np.linalg.norm(pa - pb)))
            centre_d = np.linalg.norm(np.diff(px, axis=0), axis=1)
            dash_all.append(float(np.median(dash)))
            gap_all.append(float(np.median(centre_d) -
                                 np.median(dash)))
            fr_all.append(f + 1)
        dash_all, gap_all = np.array(dash_all), np.array(gap_all)
        print("  %s segments %d frames %s dash px median %.1f "
              "range %.1f..%.1f ratio %.2f gap median %.1f "
              "verdict %s"
              % (boat, len(idxs),
                 spans(np.array(fr_all)) if fr_all else "never",
                 np.median(dash_all) if len(dash_all) else 0,
                 np.min(dash_all) if len(dash_all) else 0,
                 np.max(dash_all) if len(dash_all) else 0,
                 (np.max(dash_all) / np.min(dash_all))
                 if len(dash_all) else 0,
                 np.median(gap_all) if len(gap_all) else 0,
                 judge_dash(dash_all, gap_all)))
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
