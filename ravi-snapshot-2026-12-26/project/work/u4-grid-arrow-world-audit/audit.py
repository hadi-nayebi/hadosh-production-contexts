#!/usr/bin/env python3
"""Grid/arrow world-frame audit over the Unit 4 dump (read-only prep).

Hadi rejected Dec 24 Units 3-6 because grids did not share one world
frame with arrows: slanted, off the arrow hub, misaligned, jumping.
Standards (section_zero_standards): one Z, one XY plane; a grid sits
exactly on its arrows' hub, axes parallel to world axes, never tilts
or jumps; grids on screen together share one world transform.

Census: every dump key matching the broad grid/arrow/axis pattern is
classified by anchored patterns into grid / axis / arrow / leader /
origin, or named a near-miss with a reason; an unclassified match
refuses by name.  Drawn = pres>0 and max world basis norm > 1e-3
(the story-order audit's definition).

Per drawn frame, from the dump world matrix (origin + basis columns):
  slant    grid/axis/origin objects: angle of each basis axis to the
           nearest world axis (deg); flag > 0.5
  hub      grid reference origins vs the arrow hub (median drawn
           Vector origin): XY distance flag > 0.005 u (~1 px at the
           tray's ~186 px/u); Z offset reported separately (seat
           lift is legitimate, XY off-hub is not)
  arrow    shaft axis line distance to hub, arrowhead distance to
           the shaft line, shaft direction vs hub->head angle
  jump     origin second difference while drawn on consecutive
           frames; flag > 0.01 u/frame^2 (a one-frame offset or a
           landing snap; smooth ballistic/lift motion stays under)
  shared   co-drawn grid objects: basis deviation between them and
           origin Z spread per frame

  audit.py --known-bad  planted 2-degree slant, 0.05 u hub offset and
                        one-frame 0.05 u jump must each flag through
                        the same functions; the locked Unit 3 C1
                        grid/axis pair (dump-gen) must pass
  audit.py --u4         Unit 4 dump v3 f1-1962, census first
"""
import argparse, csv, json, math, os, re, sys
import numpy as np

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
SLANT_FLAG = 0.5        # deg
HUB_FLAG = 0.005        # world units XY
JUMP_FLAG = 0.01        # u/frame^2 second difference

CLASSES = [
    ("grid", re.compile(
        r"^(Grid • .*|B037 \| Parallel to (size|history)(\.\d+)?|"
        r"B037 \| Pivot|Principal measure(\.\d+)?|Spindle \| inlay|"
        r"(Size|History) division(\.\d+)?|Major axis(\.\d+)?)$")),
    ("axis", re.compile(
        r"^(Size axis|History axis|B036 \| Speed axis|"
        r"(Size|History|Speed) \| Arrow)$")),
    ("arrow", re.compile(
        r"^(Vector \| .*|Shaft \| .*|Arrowhead(\.\d+)?)$")),
    ("leader", re.compile(
        r"^(Leader \| .*|Leader thread \| .*|B039 \| Fine leader .*)$")),
    ("origin", re.compile(r"^(Origin|.* • origin)$")),
]
NEAR_MISS = [
    (re.compile(r"^Clear plate \| Leader thread \| .*$"),
     "clear plate, never drawn"),
    (re.compile(r"^(Direction \| head|Head \| .*)$"),
     "card head point, not an arrowhead"),
    (re.compile(r"^B036 \| Speed heading$"),
     "axis heading label, judged by label checks"),
    (re.compile(r"^(B035 \| Copper line|B036 \| Brass keyline|"
                r"B038 \| Plumb line|B046 \| FOURTH underline|"
                r"Models \| fine keyline|Corner \| Receding tick"
                r"(\.\d+)?)$"),
     "story line/tick, not grid or arrow"),
]
BROAD = re.compile(r"grid|arrow|axis|spindle|leader|vector|measure|"
                   r"parallel|pivot|origin|shaft|division|keyline|"
                   r"plumb|copper line|underline|tick|head", re.I)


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


def load_dump(dump_dir, label):
    meta = json.load(open(os.path.join(dump_dir, label + ".json")))
    nf, nk = meta["shapes"]["pres.u8"]
    mw = np.memmap(os.path.join(dump_dir, label + ".mw.f32"),
                   dtype="<f4", mode="r").reshape(nf, nk, 3, 4)
    pres = np.memmap(os.path.join(dump_dir, label + ".pres.u8"),
                     dtype="u1", mode="r").reshape(nf, nk)
    return meta, mw, pres


def drawn_frames(mw, pres, i):
    basis = np.asarray(mw[:, i, :, :3], dtype=np.float64)
    smax = np.linalg.norm(basis, axis=(1, 2))
    return np.where((pres[:, i] > 0) & (smax > 1e-3))[0]


def slant_deg(basis):
    """basis (...,3,3) columns = local axes in world.  Angle of each
    axis to its nearest world axis; returns max over axes (...,)."""
    n = np.linalg.norm(basis, axis=-2, keepdims=True)
    u = basis / np.where(n == 0, 1.0, n)
    cosang = np.abs(u).max(axis=-2)          # (...,3) per local axis
    ang = np.degrees(np.arccos(np.clip(cosang, -1, 1)))
    return ang.max(axis=-1)


def jump_series(origin, frames):
    """origin (n,3) at consecutive-ish frames.  Second difference on
    triples of consecutive frames; returns (values, centre frames)."""
    if len(frames) < 3:
        return np.zeros(0), np.zeros(0, dtype=int)
    consec = (frames[1:-1] == frames[:-2] + 1) & \
             (frames[2:] == frames[1:-1] + 1)
    d2 = np.linalg.norm(origin[2:] - 2 * origin[1:-1] + origin[:-2],
                        axis=1)
    return d2[consec], frames[1:-1][consec]


def hub_xy_distance(grid_origin, hub):
    return float(np.linalg.norm(
        np.asarray(grid_origin)[:2] - np.asarray(hub)[:2]))


def known_bad():
    ok = True
    # planted 2-degree slant about Y
    th = math.radians(2.0)
    rot = np.array([[math.cos(th), 0, math.sin(th)],
                    [0, 1, 0],
                    [-math.sin(th), 0, math.cos(th)]])
    s = float(slant_deg(rot))
    print("plant slant: %.4f deg (flag > %.1f) %s"
          % (s, SLANT_FLAG, "FLAGGED" if s > SLANT_FLAG else "MISSED"))
    ok &= s > SLANT_FLAG and abs(s - 2.0) < 1e-6
    # planted hub offset
    d = hub_xy_distance([0.15, -0.58, 0.12], [0.1, -0.58, 0.124])
    print("plant hub offset: %.4f u (flag > %.3f) %s"
          % (d, HUB_FLAG, "FLAGGED" if d > HUB_FLAG else "MISSED"))
    ok &= d > HUB_FLAG
    # planted one-frame jump
    frames = np.arange(10)
    origin = np.tile([0.1, -0.58, 0.12], (10, 1)).astype(float)
    origin[5, 0] += 0.05
    vals, at = jump_series(origin, frames)
    print("plant jump: max 2nd diff %.4f u at f%d (flag > %.2f) %s"
          % (vals.max(), at[vals.argmax()] + 1, JUMP_FLAG,
             "FLAGGED" if vals.max() > JUMP_FLAG else "MISSED"))
    ok &= vals.max() > JUMP_FLAG
    # smooth lift must not flag (ballistic-ish quadratic, small)
    origin2 = np.stack([np.full(60, 0.1), np.full(60, -0.58),
                        0.12 + 1.26 * (np.arange(60) / 59.0) ** 2],
                       axis=1)
    vals2, _ = jump_series(origin2, np.arange(60))
    print("smooth lift: max 2nd diff %.6f u %s"
          % (vals2.max(), "clear" if vals2.max() <= JUMP_FLAG
             else "FALSE FLAG"))
    ok &= vals2.max() <= JUMP_FLAG
    # locked Unit 3 C1 grid/axis pair must pass
    meta, mw, pres = load_dump(os.path.join(PROJ, "unit3-build",
                                            "dump-gen"), "gen")
    keys = meta["keys"]
    gi = keys.index("Origin grid | Grid • size and history")
    gf = drawn_frames(mw, pres, gi)
    g_origin = np.asarray(mw[gf, gi, :, 3], dtype=np.float64)
    g_slant = slant_deg(np.asarray(mw[gf, gi, :, :3], dtype=np.float64))
    worst_hub, worst_slant = 0.0, float(g_slant.max())
    for axis_name in ("Size axis", "History axis", "Origin"):
        ai = keys.index(axis_name)
        af = drawn_frames(mw, pres, ai)
        common = np.intersect1d(gf, af)
        a_origin = np.asarray(mw[common, ai, :, 3], dtype=np.float64)
        g_common = np.asarray(mw[common, gi, :, 3], dtype=np.float64)
        dxy = np.linalg.norm(g_common[:, :2] - a_origin[:, :2], axis=1)
        # axis empties may sit off-hub while entering; settled = last
        # 100 common frames
        settled = dxy[-100:].max()
        worst_hub = max(worst_hub, float(settled))
        a_slant = slant_deg(np.asarray(mw[af, ai, :, :3],
                                       dtype=np.float64))
        worst_slant = max(worst_slant, float(a_slant.max()))
        print("U3 C1 grid vs %s: settled hub XY max %.6f u, "
              "entry max %.4f u, slant max %.4f deg"
              % (axis_name, settled, dxy.max(), a_slant.max()))
    vals, _ = jump_series(g_origin, gf)
    print("U3 C1 grid: slant max %.4f deg, jump max %.6f u, "
          "settled hub XY %.6f u"
          % (g_slant.max(), vals.max() if len(vals) else 0.0,
             worst_hub))
    ok &= worst_slant <= SLANT_FLAG and worst_hub <= HUB_FLAG
    ok &= (vals.max() if len(vals) else 0.0) <= JUMP_FLAG
    print("KNOWN-BAD %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


def classify(keys):
    rows, near = [], []
    for k in keys:
        if not BROAD.search(k):
            continue
        for cls, pat in CLASSES:
            if pat.match(k):
                rows.append((cls, k)); break
        else:
            for pat, why in NEAR_MISS:
                if pat.match(k):
                    near.append((k, why)); break
            else:
                raise SystemExit(
                    "REFUSED by name: unclassified grid/arrow/axis "
                    "object %r" % k)
    return rows, near


def u4(csv_path):
    meta, mw, pres = load_dump(os.path.join(PROJ, "unit4-build",
                                            "dump"), "v3")
    keys, types = meta["keys"], meta["types"]
    census, near = classify(keys)
    from collections import Counter
    print("census: %d classified %s, %d near-miss named"
          % (len(census), dict(Counter(c for c, _ in census)),
             len(near)))
    for k, why in near:
        i = keys.index(k)
        print("  near-miss %s (%s, drawn %d frames): %s"
              % (k, types[k], len(drawn_frames(mw, pres, i)), why))

    data = {}   # name -> dict(frames, origin, basis)
    fidx = {}   # name -> {frame: row}
    out_rows = []
    for cls, name in census:
        i = keys.index(name)
        frames = drawn_frames(mw, pres, i)
        origin = np.asarray(mw[frames, i, :, 3], dtype=np.float64) \
            if len(frames) else np.zeros((0, 3))
        basis = np.asarray(mw[frames, i, :, :3], dtype=np.float64) \
            if len(frames) else np.zeros((0, 3, 3))
        if len(frames) and not (np.isfinite(origin).all()
                                and np.isfinite(basis).all()):
            raise SystemExit("REFUSED by name: %r non-finite "
                             "matrix on a drawn frame" % name)
        data[name] = dict(cls=cls, frames=frames, origin=origin,
                          basis=basis)
        fidx[name] = {int(f): i for i, f in enumerate(frames)}
        if cls in ("grid", "axis", "origin") and len(frames):
            sl = slant_deg(basis)
            worst_slant, slant_f = float(sl.max()), \
                int(frames[sl.argmax()]) + 1
        else:
            worst_slant, slant_f = "", ""
        vals, at = jump_series(origin, frames)
        if len(vals):
            worst_jump, jump_f = float(vals.max()), \
                int(at[vals.argmax()]) + 1
        else:
            worst_jump, jump_f = "", ""
        steps = np.linalg.norm(np.diff(origin, axis=0), axis=1) \
            if len(frames) > 1 else np.zeros(0)
        out_rows.append(dict(
            cls=cls, name=name, type=types[name],
            drawn=len(frames), spans=spans(frames + 1),
            worst_slant_deg=("%.4f" % worst_slant
                             if worst_slant != "" else ""),
            slant_frame=slant_f,
            worst_jump=("%.6f" % worst_jump if worst_jump != "" else ""),
            jump_frame=jump_f,
            max_step=("%.6f" % steps.max() if len(steps) else ""),
            origin_x=("%.4f..%.4f" % (origin[:, 0].min(),
                                       origin[:, 0].max())
                      if len(frames) else ""),
            origin_y=("%.4f..%.4f" % (origin[:, 1].min(),
                                       origin[:, 1].max())
                      if len(frames) else ""),
            origin_z=("%.4f..%.4f" % (origin[:, 2].min(),
                                       origin[:, 2].max())
                      if len(frames) else "")))
    with open(csv_path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out_rows[0]))
        w.writeheader(); w.writerows(out_rows)
    print("csv: %s (%d rows)" % (csv_path, len(out_rows)))

    # ---- slant / jump flags
    for r in out_rows:
        if r["worst_slant_deg"] and \
                float(r["worst_slant_deg"]) > SLANT_FLAG:
            print("SLANT FLAG %s %s deg at f%s"
                  % (r["name"], r["worst_slant_deg"], r["slant_frame"]))
        if r["worst_jump"] and float(r["worst_jump"]) > JUMP_FLAG:
            print("JUMP FLAG %s %s u/f^2 at f%s"
                  % (r["name"], r["worst_jump"], r["jump_frame"]))
    slants = [(float(r["worst_slant_deg"]), r["name"])
              for r in out_rows if r["worst_slant_deg"]]
    jumps = [(float(r["worst_jump"]), r["name"], r["jump_frame"])
             for r in out_rows if r["worst_jump"]]
    print("worst slant %.4f deg (%s); worst jump %.6f u/f^2 (%s f%s)"
          % (max(slants)[0], max(slants)[1], max(jumps)[0],
             max(jumps)[1], max(jumps)[2]))

    # ---- hub: median drawn Vector origin per frame
    vec_names = [n for c, n in census
                 if c == "arrow" and n.startswith("Vector | ")]
    nf = meta["shapes"]["pres.u8"][0]
    hub = np.full((nf, 3), np.nan)
    hub_spread = np.zeros(nf)
    for f in range(nf):
        pts = [data[n]["origin"][fidx[n][f]]
               for n in vec_names if f in fidx[n]]
        if pts:
            pts = np.array(pts)
            hub[f] = np.median(pts, axis=0)
            hub_spread[f] = np.linalg.norm(
                pts[:, :2] - hub[f, :2], axis=1).max()
    print("hub: Vector origins XY spread max %.6f u; hub xyz "
          "f1 %s f500 %s f1962 %s"
          % (hub_spread.max(), np.round(hub[0], 4),
             np.round(hub[499], 4), np.round(hub[-1], 4)))

    refs = ["Grid • size and history", "Grid • divisions",
            "Major axis", "Major axis.001", "Size axis",
            "History axis", "B037 | Pivot", "Principal measure",
            "Principal measure.001", "Spindle | inlay",
            "B036 | Speed axis", "Origin"]
    for name in refs:
        d = data[name]
        fr = [f for f in d["frames"] if np.isfinite(hub[f]).all()]
        if not fr:
            print("hub ref %s: no co-drawn hub frame" % name); continue
        idx = [fidx[name][f] for f in fr]
        org = d["origin"][idx]
        dxy = np.linalg.norm(org[:, :2] - hub[fr, :2], axis=1)
        dz = org[:, 2] - hub[fr, 2]
        settled = dxy[-100:].max()
        print("hub ref %-28s drawn %s XY max %.6f settled(last100) "
              "%.6f at f%d, Z offset %.4f..%.4f %s"
              % (name, spans(np.array(fr) + 1), dxy.max(), settled,
                 fr[dxy.argmax()] + 1, dz.min(), dz.max(),
                 "FLAG" if settled > HUB_FLAG else "ok"))

    # divisions / parallel lines: offset coords vs hub
    for prefix in ("Size division", "History division",
                   "B037 | Parallel to size",
                   "B037 | Parallel to history"):
        names = [n for c, n in census if n == prefix
                 or n.startswith(prefix + ".")]
        offs, cross = [], []
        for n in names:
            d = data[n]
            fr = [f for f in d["frames"] if np.isfinite(hub[f]).all()]
            if not fr:
                continue
            idx = [fidx[n][f] for f in fr]
            org = d["origin"][idx]
            rel = org - hub[fr]
            axis = 0 if "Size" in prefix or "history" in prefix else 1
            # parallel-to-size lines offset in Y; divisions offset
            # along their own axis
            off_axis = 1 if prefix == "B037 | Parallel to size" else \
                0 if prefix == "B037 | Parallel to history" else axis
            cross_axis = 1 - off_axis
            spread = np.abs(rel[:, off_axis])
            offs.append(rel[spread.argmax(), off_axis])
            cross.append(np.abs(rel[:, cross_axis]).max())
        if offs:
            offs = np.sort(np.array(offs))
            gaps = np.diff(offs)
            print("%s x%d: widest offsets %.4f..%.4f, spacing "
                  "%.4f..%.4f, cross-axis |offset| max %.6f"
                  % (prefix, len(offs), offs.min(), offs.max(),
                     gaps.min() if len(gaps) else 0,
                     gaps.max() if len(gaps) else 0, max(cross)))

    # ---- shared transform among co-drawn grid objects
    grid_names = [n for c, n in census if c == "grid"]
    worst_dev, worst_dev_f, worst_zspread, worst_z_f = 0.0, None, 0.0, None
    for f in range(nf):
        present = [(n, fidx[n][f]) for n in grid_names
                   if f in fidx[n]]
        if len(present) < 2:
            continue
        bases = []
        zs = []
        for n, idx in present:
            b = data[n]["basis"][idx]
            bases.append(b / np.linalg.norm(b, axis=0))
            if not n.startswith(("Principal measure", "Spindle")):
                zs.append(data[n]["origin"][idx, 2])
        bases = np.array(bases)
        # sign flips / axis permutation are parallel, not slanted:
        # compare absolute basis; slant above judges each object
        dev = np.abs(np.sort(np.abs(bases), axis=1)
                     - np.sort(np.abs(bases[0]), axis=0)).max()
        if dev > worst_dev:
            worst_dev, worst_dev_f = float(dev), f + 1
        zspread = (max(zs) - min(zs)) if len(zs) > 1 else 0.0
        if zspread > worst_zspread:
            worst_zspread, worst_z_f = float(zspread), f + 1
    print("shared grid: |basis| deviation max %.6f at f%s, plane "
          "origin Z spread max %.4f at f%s (vertical rods excluded)"
          % (worst_dev, worst_dev_f, worst_zspread, worst_z_f))

    # ---- arrows: shaft line to hub, head to shaft line
    shaft_names = [n for c, n in census if n.startswith("Shaft | ")]
    head_names = [n for c, n in census
                  if re.match(r"^Arrowhead\.\d+$", n)]
    for sname in shaft_names:
        d = data[sname]
        fr = [f for f in d["frames"] if np.isfinite(hub[f]).all()]
        if not fr:
            print("arrow %s: never co-drawn with hub" % sname); continue
        idx = [fidx[sname][f] for f in fr]
        org = d["origin"][idx]
        # shaft long axis = local Z column
        direction = d["basis"][idx][:, :, 2]
        direction = direction / np.linalg.norm(direction, axis=1,
                                               keepdims=True)
        rel = hub[fr] - org
        along = np.einsum("fi,fi->f", rel, direction)
        perp = rel - along[:, None] * direction
        line_dist = np.linalg.norm(perp, axis=1)
        # head pairing by key order: Arrowhead.002-.013 follow the
        # Vector boat order, cutter is Arrowhead.015; proven by the
        # head lying on the shaft line (perp distance ~0)
        boat = sname.split(" | ", 1)[1]
        order = [n.split(" | ", 1)[1] for n in vec_names]
        hname = "Arrowhead.%03d" % (order.index(boat) + 2) \
            if boat != "cutter" else "Arrowhead.015"
        hd = data[hname]
        common = [f for f in fr if f in fidx[hname]]
        perp_max = -1.0
        if common:
            ci = [fidx[sname][f] for f in common]
            hi = [fidx[hname][f] for f in common]
            rel_h = hd["origin"][hi] - d["origin"][ci]
            dir_c = d["basis"][ci][:, :, 2]
            dir_c = dir_c / np.linalg.norm(dir_c, axis=1,
                                           keepdims=True)
            along_h = np.einsum("fi,fi->f", rel_h, dir_c)
            perp = rel_h - along_h[:, None] * dir_c
            perp_max = float(np.linalg.norm(perp, axis=1).max())
        print("arrow %-22s shaft-line-to-hub max %.6f u at f%d, "
              "settled %.6f; head %s perp-to-shaft-line max %.6f u"
              % (sname, line_dist.max(), fr[line_dist.argmax()] + 1,
                 line_dist[-1], hname, perp_max))
    # vector elevation above grid plane
    for n in vec_names:
        d = data[n]
        if not len(d["frames"]):
            continue
        x = d["basis"][:, :, 0]
        x = x / np.linalg.norm(x, axis=1, keepdims=True)
        elev = np.degrees(np.arcsin(np.clip(np.abs(x[:, 2]), 0, 1)))
        print("vector %-22s elevation max %.3f deg at f%d, "
              "settled %.3f" % (n, elev.max(),
                                d["frames"][elev.argmax()] + 1,
                                elev[-1]))
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--known-bad", action="store_true")
    ap.add_argument("--u4", action="store_true")
    ap.add_argument("--csv", default=os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "objects.csv"))
    a = ap.parse_args()
    if a.known_bad:
        sys.exit(known_bad())
    if a.u4:
        sys.exit(u4(a.csv))
    ap.print_help(); sys.exit(2)
