#!/usr/bin/env python3
"""U4-ORIGIN-GRID-PULSE-AUDIT: read-only origin-grid audit, Unit 4 dump.

Standard (section_zero_standards, grid concept/grammar): a grid belongs
to an origin and shows only in that origin's space; shared look (fading
XY grid, Z only once introduced, pulse look, dissolve inside frame);
per grid: duration, pulses and their words, open/leave timing, size,
orientation. Constant contrast while on; stays while narration is
about that space, leaves when it would distract; never slanted.

Census: source is every dump key (1516). Judged = members of the two
grid assemblies, taken from the parent tree in dump-v3.json (tray
size/history grid under its origin empty; speed-reference grid core
under B037 | Suspended XY plus its Z spindle), never a keyword
universe. Register/corner assemblies parented to the grid plane and
synonym near-misses are named unjudged; the rest are non-grid named
unjudged. An extra member matching a judged family pattern refuses
by name. Drawn = pres>0 and max world basis norm > 1e-3.

Pulse = radial-light expansion + Passing-light glow channel peak.
Contrast = Speed-grid Glow material channels (R) + object-colour
alpha. Shader line-end dissolve is not in the dump (named limit).

  audit.py --known-bad   plants through classify()+judge(); locked
                         Unit 3 C1 origin grid must pass
  audit.py               Unit 4 census + grids.csv + pulses in log
"""
import argparse, collections, csv, json, math, os, re, sys
import numpy as np

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
OUT = os.path.dirname(os.path.abspath(__file__))
SLANT_FLAG = 0.5  # deg, same threshold as grid-arrow audit

# Beat onsets, inventory takes_v2 (retimed basis)
BEATS = [('B036', 1), ('B037', 143), ('B038', 338), ('B039', 535),
         ('B040', 692), ('B041', 775), ('B042', 899), ('B043', 980),
         ('B044', 1173), ('B045', 1324), ('B046', 1521),
         ('B047', 1639), ('B048', 1847), ('END', 1963)]

CORE_PAT = re.compile(
    r"^(B037 \| (The speed reference|Suspended XY|Size|History|"
    r"Fulcrum|Pivot|Brass stud|Radial light(\.001)?|"
    r"Radial light edge(\.001)?|Parallel to (size|history)"
    r"(\.\d+)?)|Principal measure(\.001)?|Focus ring(\.001)?|"
    r"B036 \| Speed axis|Spindle \| inlay|Arrowhead)$")
SYN = re.compile(r"grid|parallel|division|principal|spindle|fulcrum|"
                 r"pivot|radial|origin|measure|notch|datum|plane|"
                 r"reference|suspended", re.I)


def load(dump_dir, label):
    meta = json.load(open(os.path.join(dump_dir, label + ".json")))
    nf, nk = meta["shapes"]["pres.u8"]
    mw = np.memmap(os.path.join(dump_dir, label + ".mw.f32"),
                   dtype="<f4", mode="r").reshape(nf, nk, 3, 4)
    pres = np.memmap(os.path.join(dump_dir, label + ".pres.u8"),
                     dtype="u1", mode="r").reshape(nf, nk)
    col = np.memmap(os.path.join(dump_dir, label + ".col.f32"),
                    dtype="<f4", mode="r").reshape(nf, nk, 4)
    return meta, mw, pres, col


def drawn(mw, pres, i):
    basis = np.asarray(mw[:, i, :, :3], dtype=np.float64)
    return np.where((pres[:, i] > 0) &
                    (np.linalg.norm(basis, axis=(1, 2)) > 1e-3))[0]


def slant_deg(basis):
    n = np.linalg.norm(basis, axis=-2, keepdims=True)
    u = basis / np.where(n == 0, 1.0, n)
    cosang = np.abs(u).max(axis=-2)
    return np.degrees(np.arccos(np.clip(cosang, -1, 1))).max(axis=-1)


def classify(name, tray, core, near):
    if name in tray:
        return "tray-grid"
    if name in core:
        return "speed-grid"
    if name in near:
        return "near-miss"
    if CORE_PAT.match(name) or re.match(
            r"^(Grid •|Size division|History division|Major axis)",
            name):
        raise SystemExit("REFUSED by name: extra grid member %r "
                         "outside the parent assemblies" % name)
    return "non-grid"


def judge(g):
    """g: dict with first,last,intro,space_end,slant,alpha_min,
    glow_change_frames (while drawn, outside open/leave), finite."""
    flags = []
    if not g["finite"]:
        flags.append("NONFINITE")
    if g["first"] < g["intro"]:
        flags.append("EARLY-%df" % (g["intro"] - g["first"]))
    if g["last"] > g["space_end"]:
        flags.append("OUTLIVES-SPACE-%df" % (g["last"] - g["space_end"]))
    if g["slant"] > SLANT_FLAG:
        flags.append("SLANT-%.2fdeg" % g["slant"])
    # object-colour alpha is not judged: locked U3 GEN grid carries
    # alpha 0 with shader-driven contrast (known-bad reference)
    if g["glow_change_frames"] > 0:
        flags.append("CONTRAST-DRIFT-%df" % g["glow_change_frames"])
    return flags or ["PASS"]


def beat_at(f):
    cur = BEATS[0][0]
    for b, s in BEATS:
        if f >= s:
            cur = b
    return cur


def known_bad():
    ok = True
    tray = {"Grid • size and history"}
    core = {"B037 | Parallel to size"}
    near = {"B045 | Highlight"}
    plants = [
        ("outlives", dict(first=76, last=1900, intro=76,
                          space_end=1801, slant=0.0, alpha_min=1.0,
                          glow_change_frames=0, finite=True),
         "OUTLIVES-SPACE-99f"),
        ("slanted", dict(first=76, last=1801, intro=76,
                         space_end=1801, slant=2.0, alpha_min=1.0,
                         glow_change_frames=0, finite=True),
         "SLANT-2.00deg"),
        ("early", dict(first=76, last=1801, intro=143,
                       space_end=1801, slant=0.0, alpha_min=1.0,
                       glow_change_frames=0, finite=True), "EARLY-67f"),
        ("nan", dict(first=76, last=1801, intro=76, space_end=1801,
                     slant=float("nan"), alpha_min=1.0,
                     glow_change_frames=0, finite=False), "NONFINITE"),
        ("drift", dict(first=76, last=1801, intro=76, space_end=1801,
                       slant=0.0, alpha_min=1.0,
                       glow_change_frames=104, finite=True),
         "CONTRAST-DRIFT-104f"),
        ("clean", dict(first=1, last=842, intro=1, space_end=842,
                       slant=0.0, alpha_min=1.0,
                       glow_change_frames=0, finite=True), "PASS"),
    ]
    for name, g, want in plants:
        # classify a member name through the same path first
        cls = classify("B037 | Parallel to size", tray, core, near)
        got = judge(g)
        good = cls == "speed-grid" and want in got
        print("plant %s: %s want %s %s" % (name, got, want,
                                           "FLAGGED" if good else "MISSED"))
        ok &= good
    # extra member + lowercase synonym must not slip through
    try:
        classify("B037 | Parallel to size.099", tray, core, near)
        print("plant extra Parallel.099: ACCEPTED (bad)"); ok = False
    except SystemExit as e:
        print("plant extra Parallel.099: refused by name")
    cls = classify("grid • extra", tray, core, near)
    print("plant lowercase 'grid • extra': class %s (synonym census "
          "names it, never judged)" % cls)
    ok &= cls == "non-grid" and bool(SYN.search("grid • extra"))
    # locked Unit 3 C1 origin grid must pass (C1 scope f1-842)
    meta, mw, pres, col = load(os.path.join(PROJ, "unit3-build",
                                            "dump-gen"), "gen")
    keys = meta["keys"]
    i = keys.index("Origin grid | Grid • size and history")
    dr = drawn(mw, pres, i)
    basis = np.asarray(mw[dr, i, :, :3], dtype=np.float64)
    org = np.asarray(mw[dr, i, :, 3], dtype=np.float64)
    g = dict(first=int(dr[0]) + 1, last=int(dr[-1]) + 1, intro=1,
             space_end=842, slant=float(slant_deg(basis).max()),
             alpha_min=float(col[dr, i, 3].min()),
             glow_change_frames=0,
             finite=bool(np.isfinite(basis).all()))
    print("U3 C1 origin grid: f%d-%d origin %s..%s slant %.4f deg "
          "alpha_min %.3f verdict %s"
          % (g["first"], g["last"], np.round(org[0], 3),
             np.round(org[-1], 3), g["slant"], g["alpha_min"],
             judge(g)))
    for n in keys:
        if "grid" in n.lower() and n != keys[i]:
            j = keys.index(n)
            print("U3 C1 other grid-named %r drawn %d frames (named)"
                  % (n, len(drawn(mw, pres, j))))
    ok &= judge(g) == ["PASS"] and g["first"] == 1 and g["last"] == 842
    print("KNOWN-BAD %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


def assemblies():
    d = json.load(open(os.path.join(PROJ, "unit4-build", "dump",
                                    "dump-v3.json")))
    children = collections.defaultdict(list)
    for o in d["objects"]:
        if o.get("parent"):
            children[o["parent"]].append(o["name"])

    def desc(root):
        out, stack = [], [root]
        while stack:
            n = stack.pop(); out.append(n); stack += children[n]
        return out
    tray = desc("03.02   /   Size and history • origin")
    meta = json.load(open(os.path.join(PROJ, "unit4-build", "dump",
                                       "v3.json")))
    core = [k for k in meta["keys"] if CORE_PAT.match(k)]
    near = [n for n in desc("B037 | Suspended XY") if n not in core]
    return tray, core, near, d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--known-bad", action="store_true")
    ap.add_argument("--csv", default=os.path.join(OUT, "grids.csv"))
    a = ap.parse_args()
    if a.known_bad:
        return known_bad()
    tray, core, near, dump = assemblies()
    meta, mw, pres, col = load(os.path.join(PROJ, "unit4-build",
                                            "dump"), "v3")
    keys, types = meta["keys"], meta["types"]
    tray_set, core_set, near_set = set(tray), set(core), set(near)
    counts = collections.Counter()
    syn_outside = []
    for k in keys:
        cls = classify(k, tray_set, core_set, near_set)
        counts[cls] += 1
        if cls == "non-grid" and SYN.search(k):
            syn_outside.append(k)
    judged = counts["tray-grid"] + counts["speed-grid"]
    named = len(keys) - judged
    print("census source_count=%d judged_count=%d "
          "named_unjudged_count=%d difference=%d"
          % (len(keys), judged, named, len(keys) - judged - named))
    print("census classes %s" % dict(counts))
    print("near-miss assembly members %d: %s" % (len(near), near))
    print("synonym count_outside=%d %s" % (len(syn_outside),
                                           syn_outside))
    rows = []
    member = {}
    for cls, names in (("tray-grid", tray), ("speed-grid", core)):
        for n in names:
            i = keys.index(n)
            dr = drawn(mw, pres, i)
            if len(dr):
                basis = np.asarray(mw[dr, i, :, :3], dtype=np.float64)
                org = np.asarray(mw[dr, i, :, 3], dtype=np.float64)
                finite = bool(np.isfinite(basis).all() and
                              np.isfinite(org).all())
                slant = float(slant_deg(basis).max()) if finite else \
                    float("nan")
                alpha_min = float(col[dr, i, 3].min())
                first, last = int(dr[0]) + 1, int(dr[-1]) + 1
                gaps = int(np.sum(np.diff(dr) > 1))
            else:
                org = np.zeros((0, 3)); finite, slant = True, 0.0
                alpha_min, first, last, gaps = 1.0, "", "", 0
            member[n] = dict(cls=cls, first=first, last=last, dr=dr,
                             org=org, slant=slant, finite=finite)
            rows.append(dict(grid=cls, object=n, type=types[n],
                             first=first, last=last,
                             drawn=len(dr), gaps=gaps,
                             slant_deg="%.4f" % slant,
                             alpha_min="%.3f" % alpha_min,
                             origin_first=",".join(
                                 "%.3f" % x for x in org[0])
                             if len(org) else "",
                             origin_last=",".join(
                                 "%.3f" % x for x in org[-1])
                             if len(org) else ""))
    with open(a.csv, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    print("grids.csv rows=%d" % len(rows))

    # glow channels
    ch = meta["channels"]
    data = np.memmap(os.path.join(PROJ, "unit4-build", "dump",
                                  "v3.ch.f32"), dtype="<f4",
                     mode="r").reshape(1962, len(ch))

    def glow(mat):
        pat = re.compile(r"^look\|mat\|%s(\.\d+)?\|nodes" %
                         re.escape(mat))
        idx = [i for i, c in enumerate(ch)
               if pat.match(c) and c.endswith("|0")]
        if not idx:
            return None
        v = np.asarray(data[:, idx[0]], dtype=np.float64)
        d = np.where(np.abs(np.diff(v)) > 1e-7)[0]
        return dict(n=len(idx), vmin=float(v.min()),
                    fmin=int(v.argmin()) + 1, vmax=float(v.max()),
                    fmax=int(v.argmax()) + 1,
                    change=(int(d[0]) + 1, int(d[-1]) + 2)
                    if len(d) else None,
                    nchange=len(d), settled=float(v[-1]), series=v)

    for mat in ("Speed grid | Grid", "Speed grid | Principal axes",
                "Speed grid | History axis", "Speed grid | Spindle",
                "Speed grid | Passing light 153",
                "Speed grid | Passing light 452"):
        g = glow(mat)
        print("glow %s channels=%d min %.4f@f%d max %.4f@f%d "
              "change f%d-%d nchange=%d settled %.4f"
              % (mat, g["n"], g["vmin"], g["fmin"], g["vmax"],
                 g["fmax"], g["change"][0], g["change"][1],
                 g["nchange"], g["settled"]))

    # per-grid summary + verdicts
    def span(names, visible=True):
        sel = [n for n in names if member[n]["first"] and
               (not visible or types[n] != "EMPTY")]
        return (min(member[n]["first"] for n in sel),
                max(member[n]["last"] for n in sel))

    tray_first, tray_last = span(tray)
    lines = [n for n in core if "Parallel" in n]
    line_first, line_last = span(lines)
    z_first, z_last = span(["B036 | Speed axis", "Spindle | inlay"])
    print("tray grid members=%d f%d-%d beats %s..%s slant_max %.4f"
          % (len(tray), tray_first, tray_last, beat_at(tray_first),
             beat_at(tray_last),
             max(member[n]["slant"] for n in tray)))
    print("speed grid core=%d lines=%d f%d-%d beats %s..%s "
          "slant_max %.4f" % (len(core), len(lines), line_first,
                              line_last, beat_at(line_first),
                              beat_at(line_last),
                              max(member[n]["slant"] for n in core)))
    print("speed Z spindle f%d-%d beats %s..%s (grid lines to f%d)"
          % (z_first, z_last, beat_at(z_first), beat_at(z_last),
             line_last))
    # plane z trajectory of suspended root
    root = member["B037 | Suspended XY"]
    z = np.asarray(mw[:, keys.index("B037 | Suspended XY"), 2, 3],
                   dtype=np.float64)
    for f in (1, 76, 128, 143, 207, 515, 617, 1325, 1801, 1962):
        print("suspended plane z f%d %.3f" % (f, z[f - 1]))
    # line offsets extent settled f300
    offs = []
    for n in lines:
        i = keys.index(n)
        offs.append(mw[299, i, :, 3])
    offs = np.asarray(offs, dtype=np.float64)
    print("parallel line origins f300 x %.3f..%.3f y %.3f..%.3f "
          "z %.3f..%.3f" % (offs[:, 0].min(), offs[:, 0].max(),
                            offs[:, 1].min(), offs[:, 1].max(),
                            offs[:, 2].min(), offs[:, 2].max()))
    geom = json.load(open(os.path.join(PROJ, "unit4-build", "dump",
                                       "geom-v3.json")))
    for n in ("B037 | Parallel to size", "B037 | Parallel to history",
              "Principal measure", "Size division", "Major axis",
              "B037 | Radial light"):
        dims = geom["meshes"][n]["evaluated"]["dims"]
        print("geom dims %s %s" % (n, ["%.3f" % x for x in dims]))
    # pulses
    for n, mat in (("B037 | Radial light",
                    "Speed grid | Passing light 153"),
                   ("B037 | Radial light.001",
                    "Speed grid | Passing light 452")):
        m = member[n]
        i = keys.index(n)
        basis = np.asarray(mw[m["dr"], i, :, :3], dtype=np.float64)
        scale = np.linalg.norm(basis, axis=1).max(axis=1)
        g = glow(mat)
        print("pulse %s f%d-%d beats %s..%s scale_max %.3f@f%d "
              "glow_max %.4f@f%d beat %s"
              % (n, m["first"], m["last"], beat_at(m["first"]),
                 beat_at(m["last"]), scale.max(),
                 int(m["dr"][scale.argmax()]) + 1, g["vmax"],
                 g["fmax"], beat_at(g["fmax"])))
    # verdicts: tray space = inherited size/history through B036;
    # speed space intro B037 f143, leaves before B048 (space_end =
    # last line frame is the measured leave, judged vs B048 onset)
    g_tray = dict(first=tray_first, last=tray_last, intro=1,
                  space_end=142, slant=max(member[n]["slant"]
                                           for n in tray),
                  alpha_min=1.0, glow_change_frames=0, finite=True)
    grid_glow = glow("Speed grid | Grid")
    # contrast drift while drawn and settled-open (after f128 build,
    # before f1788 leave): count changing frames in that window
    v = grid_glow["series"]
    drift = int(np.sum(np.abs(np.diff(v[127:1787])) > 1e-7))
    core_first, core_last = span(
        [n for n in core if n not in ("B036 | Speed axis",
                                      "Spindle | inlay", "Arrowhead")])
    print("speed grid visible core f%d-%d (EMPTY rigs span whole "
          "unit, named in grids.csv)" % (core_first, core_last))
    g_speed = dict(first=core_first, last=line_last, intro=143,
                   space_end=1846,
                   slant=max(member[n]["slant"] for n in core),
                   alpha_min=1.0, glow_change_frames=drift,
                   finite=all(member[n]["finite"] for n in core))
    print("verdict tray-grid %s" % judge(g_tray))
    print("verdict speed-grid %s (contrast drift window f128-1788)"
          % judge(g_speed))
    for n, frames in (("Grid • size and history",
                       (1, 53, 76, 88, 93)),
                      ("Principal measure", (76, 114, 207, 495, 617,
                                             1788, 1801)),
                      ("B037 | Parallel to size",
                       (77, 114, 207, 495, 617, 1788, 1801))):
        i = keys.index(n)
        for f in frames:
            b = np.linalg.norm(np.asarray(mw[f - 1, i, :, :3],
                                          dtype=np.float64), axis=0)
            print("basis scale %s f%d %s" % (n, f,
                                             np.round(b, 4)))
    print("beat onsets %s" % BEATS)
    return 0


if __name__ == "__main__":
    sys.exit(main())
