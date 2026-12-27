#!/usr/bin/env python3
"""Unit 4 occlusion/depth-order audit (read-only prep).

Rule: nothing the narration names may sit hidden behind boats, grids
or other cards. Card-card fly-overs are already audited
(U4-CARD-CLEARANCE-AUDIT) and out of scope here; occluders are boat
shapes (Fleet | <Boat>) and grid members (Parallel/Principal/
division/Major axis/notch/Spindle/Radial mesh). Targets with stored
geometry are judged by projected bbox rect: boat cards (Rim | <boat>,
incl. #n instance duplicates) and leader threads. FONT labels and
leader rigs store no geometry in the dump, so they are judged at
their origin point only (origin inside a nearer occluder rect),
named as origin-judged, never extent proof. Drawn = pres>0, max
world basis norm >1e-3, object-colour alpha>0.05. Occlusion frame:
rects overlap with positive area (or origin inside) AND occluder
mean corner depth < target mean depth (nearer camera). Cover
fraction = overlap area / target rect area. Episodes are maximal
consecutive occlusion runs per target-occluder pair; SUSTAINED =
run >=30 frames (1 s, the card-clearance sustained threshold),
FULL = cover >=0.9, PARTIAL = cover >=0.25. Non-finite depth/rect
refuses by name. Census universe: every key in the dump; judged
targets/occluders row-counted, everything else named unjudged with
reason (near-miss card/leader/tag names counted apart).
  audit.py --known-bad  synthetic plants through classify()+judge()
                        + locked Unit 3 C4 cards vs Fleet shapes
  audit.py --u4         Unit 4 dump v3 f1-1962, census + episodes.csv
"""
import argparse, csv, json, math, os, re, sys
from collections import Counter
import numpy as np

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0, os.path.join(PROJ, "unit3-build"))
W, H = 1280.0, 720.0
DEPTH_MIN = 0.1
SUSTAINED = 30
BOATS = {"canoe", "carrack", "coracle", "cutter", "galleon",
         "hovercraft", "houseboat", "kayak", "longship", "runabout",
         "speedboat", "trireme", "yacht"}
GRID_PAT = re.compile(
    r"^(B037 \| Parallel to (size|history)(\.\d+)?|Principal measure"
    r"(\.\d+)?|(Size|History) division(\.\d+)?|Major axis(\.\d+)?|"
    r"(Scale|Time) notch(\.\d+)?|Spindle \| inlay|"
    r"B037 \| Radial light( edge)?(\.\d+)?)$")


def classify(name, typ):
    """(role, reason). Anchored, case-insensitive where names vary."""
    base = re.sub(r"#\d+$", "", name)
    m = re.match(r"^Rim \| ([A-Za-z]+)$", base, re.I)
    if m and m.group(1).lower() in BOATS:
        return "target-card", m.group(1).lower()
    if re.match(r"^Leader thread \| ([A-Za-z]+)$", base, re.I):
        return "target-leader", ""
    if typ == "FONT" and re.match(
            r"^(Ink \| .+|Clear plate \| Ink \| .+)$", base):
        return "target-label-origin", "axis/boat/readout label"
    if typ == "FONT":
        return "near-miss", "prop/title/sign/terminal lettering, not a label"
    if re.match(r"^(B039 \| Fine leader [A-Za-z]+|Leader \| "
                r"[A-Za-z]+)$", base, re.I):
        return "target-leader-origin", "rig, no stored geometry"
    m = re.match(r"^Fleet \| ([A-Za-z]+)(\.\d+)?$", base, re.I)
    if m and m.group(1).lower() in BOATS:
        return "occluder-boat", m.group(1).lower()
    if GRID_PAT.match(base) and typ == "MESH":
        return "occluder-grid", ""
    low = base.lower()
    if any(t in low for t in ("rim", "leader", "card", "tag |",
                              "clear plate", "fleet", "model |",
                              "grid", "parallel", "principal")):
        return "near-miss", "card/leader/grid-like name, not judged"
    return "other", "not a card/label/leader target or boat/grid occluder"


def judge_frame(trect, tdepth, orect, odepth):
    """One frame. trect None = origin target (tdepth, point in trect
    as (x,y,x,y)). Returns (verdict, cover_fraction)."""
    vals = list(trect) + list(orect) + [tdepth, odepth]
    if not all(math.isfinite(v) for v in vals):
        return "NONFINITE", float("nan")
    ix = min(trect[2], orect[2]) - max(trect[0], orect[0])
    iy = min(trect[3], orect[3]) - max(trect[1], orect[1])
    if ix <= 0 or iy <= 0:
        return "CLEAR", 0.0
    if odepth >= tdepth:
        return "BEHIND-TARGET", 0.0
    tarea = max((trect[2] - trect[0]) * (trect[3] - trect[1]), 0.0)
    cover = (ix * iy / tarea) if tarea > 0 else 1.0
    return ("FULL" if cover >= 0.9 else
            "PARTIAL" if cover >= 0.25 else "TOUCH"), cover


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
        raise SystemExit("REFUSED by name: nonzero camera shift")
    return np.linalg.inv(cam4), vals["lens"], vals["sensor_width"]


def drawn_mask(mw, pres, col):
    smax = np.linalg.norm(np.asarray(mw[:, :, :, :3], dtype=np.float64),
                          axis=2).max(axis=2)
    return ((np.asarray(pres) > 0) & (smax > 1e-3)
            & (np.asarray(col[:, :, 3], dtype=np.float64) > 0.05))


def rects_depths(bbox, mw_obj, idx, cam_inv, lens, sensor):
    """Per frame in idx: rect (n,4), mean depth (n,), all-front mask."""
    lo, hi = [np.array(v, dtype=np.float64) for v in bbox]
    corners = np.array([[x, y, z] for x in (lo[0], hi[0])
                        for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
    m = np.asarray(mw_obj[idx], dtype=np.float64)
    world = np.einsum("cj,fij->fci", corners, m[:, :, :3]) + m[:, None, :, 3]
    ci = cam_inv[idx]
    rel = np.einsum("fij,fcj->fci", ci[:, :3, :3], world) + ci[:, None, :3, 3]
    depth = -rel[..., 2]
    fpx = (lens[idx] / sensor[idx] * W)[:, None]
    with np.errstate(divide="ignore", invalid="ignore"):
        px = np.stack([W / 2 + fpx * rel[..., 0] / depth,
                       H / 2 - fpx * rel[..., 1] / depth], axis=-1)
    rect = np.stack([px[..., 0].min(1), px[..., 1].min(1),
                     px[..., 0].max(1), px[..., 1].max(1)], axis=1)
    return rect, depth.mean(1), (depth > DEPTH_MIN).all(1), px


def origin_px(mw_obj, idx, cam_inv, lens, sensor):
    org = np.asarray(mw_obj[idx, :, 3], dtype=np.float64)
    ci = cam_inv[idx]
    rel = np.einsum("fij,fj->fi", ci[:, :3, :3], org) + ci[:, :3, 3]
    depth = -rel[:, 2]
    fpx = lens[idx] / sensor[idx] * W
    with np.errstate(divide="ignore", invalid="ignore"):
        px = np.stack([W / 2 + fpx * rel[:, 0] / depth,
                       H / 2 - fpx * rel[:, 1] / depth], axis=1)
    return px, depth


def hull(pts):
    pts = sorted(set(map(tuple, np.round(pts, 6))))
    if len(pts) <= 2:
        return pts
    def cross(o, a, b):
        return (a[0]-o[0])*(b[1]-o[1]) - (a[1]-o[1])*(b[0]-o[0])
    lower = []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def clip_area(poly, rect):
    """Area of convex poly clipped to rect (Sutherland-Hodgman)."""
    def clip(poly, inside, inter):
        out = []
        for i, cur in enumerate(poly):
            prev = poly[i-1]
            if inside(cur):
                if not inside(prev):
                    out.append(inter(prev, cur))
                out.append(cur)
            elif inside(prev):
                out.append(inter(prev, cur))
        return out
    x0, y0, x1, y1 = rect
    for inside, inter in (
            (lambda p: p[0] >= x0,
             lambda a, b: (x0, a[1] + (b[1]-a[1]) * (x0-a[0]) / (b[0]-a[0]))),
            (lambda p: p[0] <= x1,
             lambda a, b: (x1, a[1] + (b[1]-a[1]) * (x1-a[0]) / (b[0]-a[0]))),
            (lambda p: p[1] >= y0,
             lambda a, b: (a[0] + (b[0]-a[0]) * (y0-a[1]) / (b[1]-a[1]), y0)),
            (lambda p: p[1] <= y1,
             lambda a, b: (a[0] + (b[0]-a[0]) * (y1-a[1]) / (b[1]-a[1]), y1))):
        poly = clip(poly, inside, inter)
        if not poly:
            return 0.0
    return abs(sum(poly[i][0]*poly[i-1][1] - poly[i-1][0]*poly[i][1]
                   for i in range(len(poly)))) / 2.0


def episodes_for(tname, tkind, trect, tdepth, tfront, tdrawn,
                 oname, okind, orect, odepth, ofront, odrawn, f0,
                 opx=None):
    """Vectorised pair judge; returns episode rows + refusal or None."""
    both = tdrawn & odrawn & tfront & ofront
    idx = np.where(both)[0]
    if not len(idx):
        return [], None
    tr, td = trect[idx], tdepth[idx]
    orr, od = orect[idx], odepth[idx]
    if not (np.isfinite(tr).all() and np.isfinite(orr).all()
            and np.isfinite(td).all() and np.isfinite(od).all()):
        return [], "%s vs %s non-finite rect/depth" % (tname, oname)
    ix = np.minimum(tr[:, 2], orr[:, 2]) - np.maximum(tr[:, 0], orr[:, 0])
    iy = np.minimum(tr[:, 3], orr[:, 3]) - np.maximum(tr[:, 1], orr[:, 1])
    tarea = np.maximum((tr[:, 2] - tr[:, 0]) * (tr[:, 3] - tr[:, 1]), 0)
    cover = np.where(tarea > 0, np.maximum(ix, 0) * np.maximum(iy, 0)
                     / np.where(tarea > 0, tarea, 1), 1.0)
    occ = (ix > 0) & (iy > 0) & (od < td)
    if opx is not None:  # polygon-true cover, bbox rect overstates
        for n in np.where(occ)[0]:
            area = clip_area(hull(opx[idx[n]]), tr[n])
            cover[n] = area / tarea[n] if tarea[n] > 0 else (
                1.0 if area > 0 else 0.0)
            if cover[n] <= 0:
                occ[n] = False
    rows, i = [], 0
    frames = idx + f0
    while i < len(idx):
        if not occ[i]:
            i += 1
            continue
        j = i
        while j + 1 < len(idx) and occ[j + 1] and frames[j + 1] == frames[j] + 1:
            j += 1
        seg = slice(i, j + 1)
        mc = float(cover[seg].max())
        rows.append(dict(
            target=tname, target_kind=tkind, occluder=oname,
            occluder_kind=okind, first=int(frames[i]),
            last=int(frames[j]), frames=int(j - i + 1),
            sustained=int(j - i + 1 >= SUSTAINED),
            max_cover=round(mc, 3),
            mean_cover=round(float(cover[seg].mean()), 3),
            verdict=("FULL" if mc >= 0.9 else
                     "PARTIAL" if mc >= 0.25 else "TOUCH")))
        i = j + 1
    return rows, None


def run_dump(dump_dir, label, bboxes, f_lo=None, f_hi=None):
    """bboxes: name -> (lo,hi) for rect targets/occluders.
    Returns (census dict, episode rows, refusals, pair count)."""
    meta, mw, pres, col, ch = load_dump(dump_dir, label)
    keys, types = meta["keys"], meta["types"]
    f0 = meta["frames"][0]
    cam_inv, lens, sensor = camera(meta, mw, ch)
    drawn = drawn_mask(mw, pres, col)
    if f_lo is not None:
        keep = np.zeros(len(drawn), bool)
        keep[f_lo - f0:f_hi - f0 + 1] = True
        drawn = drawn & keep[:, None]
    roles = {k: classify(k, types[k]) for k in keys}
    census = Counter(r for r, _ in roles.values())
    refusals, rect_cache = [], {}

    def rect_of(k):
        if k in rect_cache:
            return rect_cache[k]
        if k not in bboxes:
            refusals.append("%s: no stored geometry" % k)
            rect_cache[k] = None
            return None
        idx = np.arange(len(drawn))
        r, d, front, px = rects_depths(bboxes[k], mw[:, keys.index(k)],
                                   idx, cam_inv, lens, sensor)
        rect_cache[k] = (r, d, front, px)
        return rect_cache[k]

    occluders = [k for k in keys if roles[k][0].startswith("occluder")
                 and drawn[:, keys.index(k)].any()]
    occ_data = {}
    for k in occluders:
        got = rect_of(k)
        if got:
            occ_data[k] = (roles[k][0],) + got + (drawn[:, keys.index(k)],)
    rows, pairs = [], 0
    targets = [k for k in keys if roles[k][0].startswith("target")
               and drawn[:, keys.index(k)].any()]
    for t in targets:
        role = roles[t][0]
        ti = keys.index(t)
        if role in ("target-card", "target-leader"):
            got = rect_of(t)
            if not got:
                continue
            trect, tdepth, tfront, _px = got
        else:  # origin target: degenerate rect at origin px
            px, tdepth = origin_px(mw[:, ti], np.arange(len(drawn)),
                                   cam_inv, lens, sensor)
            trect = np.stack([px[:, 0], px[:, 1], px[:, 0] + 1e-6,
                              px[:, 1] + 1e-6], axis=1)
            tfront = tdepth > DEPTH_MIN
        for o, (okind, orect, odepth, ofront, opx, odrawn) in occ_data.items():
            if o == t:
                continue
            pairs += 1
            r, ref = episodes_for(t, role, trect, tdepth, tfront,
                                  drawn[:, ti], o, okind, orect,
                                  odepth, ofront, odrawn, f0, opx)
            rows += r
            if ref:
                refusals.append(ref)
    return census, rows, refusals, pairs, roles, drawn, keys


def summarise(tag, census, rows, refusals, pairs):
    print("== %s ==" % tag)
    print("census:", dict(sorted(census.items())),
          "sum", sum(census.values()))
    judged = sum(v for k, v in census.items()
                 if k.startswith(("target", "occluder")))
    print("judged targets+occluders %d, named unjudged %d, sum %d"
          % (judged, sum(census.values()) - judged,
             sum(census.values())))
    print("pairs judged %d, episodes %d" % (pairs, len(rows)))
    sus = [r for r in rows if r["sustained"]]
    print("sustained episodes %d (FULL %d PARTIAL %d TOUCH %d)"
          % (len(sus),
             sum(r["verdict"] == "FULL" for r in sus),
             sum(r["verdict"] == "PARTIAL" for r in sus),
             sum(r["verdict"] == "TOUCH" for r in sus)))
    by = Counter((r["target_kind"], r["occluder_kind"], r["verdict"])
                 for r in sus)
    for k in sorted(by):
        print("sustained", k, by[k])
    top = sorted(rows, key=lambda r: (-r["frames"], -r["max_cover"]))[:25]
    for r in top:
        print("episode %s %s <- %s f%d-%d (%d f) max_cover %.3f "
              "mean %.3f sustained %d"
              % (r["verdict"], r["target"], r["occluder"], r["first"],
                 r["last"], r["frames"], r["max_cover"],
                 r["mean_cover"], r["sustained"]))
    for r in refusals:
        print("REFUSED by name:", r)


def known_bad():
    ok = True
    plants = [
        # name, type, trect, tdepth, orect, odepth, want
        ("Rim | canoe", "MESH", (100, 100, 200, 160), 5.0,
         (90, 90, 210, 170), 3.0, "FULL"),          # nearer boat covers
        ("Rim | canoe", "MESH", (100, 100, 200, 160), 3.0,
         (90, 90, 210, 170), 5.0, "BEHIND-TARGET"),  # card in front
        ("Rim | yacht", "MESH", (100, 100, 200, 160), 5.0,
         (150, 100, 260, 160), 3.0, "PARTIAL"),
        ("Rim | kayak", "MESH", (100, 100, 200, 160), float("nan"),
         (90, 90, 210, 170), 3.0, "NONFINITE"),
        ("Ink | canoe", "FONT", (150, 130, 150.000001, 130.000001), 5.0,
         (90, 90, 210, 170), 3.0, "FULL"),           # label origin covered
    ]
    for name, typ, tr, td, orr, od, want in plants:
        role, _ = classify(name, typ)
        got, cover = judge_frame(tr, td, orr, od)
        print("plant %s role %s verdict %s cover %.3f want %s"
              % (name, role, got, cover, want))
        ok = ok and got == want and role.startswith("target")
    for name, typ, want in (
            ("Rim | slip", "MESH", "near-miss"),
            ("Card | canoe", "MESH", "near-miss"),
            ("Leader | canoe", "EMPTY", "target-leader-origin"),
            ("B039 | Fine leader canoe", "EMPTY", "target-leader-origin"),
            ("Fleet | Canoe", "MESH", "occluder-boat"),
            ("B037 | Parallel to size.099", "MESH", "occluder-grid"),
            ("Rim | canoe#2", "MESH", "target-card"),
            ("Clear plate | Rim | canoe", "MESH", "near-miss")):
        role, _ = classify(name, typ)
        print("classify %s -> %s want %s" % (name, role, want))
        ok = ok and role == want
    # locked Unit 3 C4 reference: cards vs Fleet shapes, episodes named
    import gate_u3_gen as G
    meta = json.load(open(os.path.join(
        PROJ, "unit3-build/dump-gen-c04/gen.json")))
    names = [k for k in meta["keys"]
             if classify(k, meta["types"][k])[0]
             in ("target-card", "target-leader", "occluder-boat",
                 "occluder-grid")]
    bboxes = G.bboxes_from_blends(
        [os.path.join(PROJ, "unit3-build/Picture-03-GEN-c04.blend"),
         os.path.join(PROJ, "unit3-build/assets/u3_props.blend")], names)
    census, rows, refusals, pairs, *_ = run_dump(
        os.path.join(PROJ, "unit3-build/dump-gen-c04"), "gen",
        bboxes, 2189, 2948)
    summarise("reference locked Unit 3 C4 GEN f2189-2948 cards vs "
              "Fleet (classified cover episodes named, cf. "
              "card-clearance A 0 B 19 C 5 reverse direction)",
              census, rows, refusals, pairs)
    print("KNOWN-BAD", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def u4(csv_path):
    meta = json.load(open(os.path.join(PROJ, "unit4-build/dump/v3.json")))
    keys, types = meta["keys"], meta["types"]
    if meta.get("eval_mode") != "depsgraph":
        print("REFUSED by name: eval_mode %r" % meta.get("eval_mode"))
        return 2
    geom = json.load(open(os.path.join(
        PROJ, "unit4-build/dump/geom-v3.json")))
    bboxes, missing = {}, []
    for k in keys:
        role = classify(k, types[k])[0]
        if role in ("target-card", "target-leader",
                    "occluder-boat", "occluder-grid"):
            g = geom["meshes"].get(re.sub(r"#\d+$", "", k))
            if g and np.isfinite(np.array(
                    g["evaluated"]["bbox_min"] + g["evaluated"]["bbox_max"],
                    dtype=np.float64)).all():
                bboxes[k] = (g["evaluated"]["bbox_min"],
                             g["evaluated"]["bbox_max"])
            else:
                missing.append(k)
    print("geometry: rect targets/occluders with bbox %d, missing %s"
          % (len(bboxes), missing))
    census, rows, refusals, pairs, roles, drawn, _ = run_dump(
        os.path.join(PROJ, "unit4-build/dump"), "v3", bboxes)
    summarise("Unit 4 dump v3 f1-1962", census, rows, refusals, pairs)
    # per-target sustained summary for the consumer
    sus = [r for r in rows if r["sustained"]
           and r["verdict"] in ("FULL", "PARTIAL")]
    print("sustained FULL/PARTIAL targets %d"
          % len({r["target"] for r in sus}))
    for r in sorted(sus, key=lambda r: (-r["max_cover"], -r["frames"])):
        print("SUSTAINED %s %s <- %s f%d-%d (%d f) max_cover %.3f"
              % (r["verdict"], r["target"], r["occluder"], r["first"],
                 r["last"], r["frames"], r["max_cover"]))
    if csv_path:
        with open(csv_path, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]) if rows
                               else ["target"])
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
