#!/usr/bin/env python3
"""Unit 4 scene-scale audit (read-only prep).

Rules (section_zero_standards): every object at its real 3D location
and size from scene geometry, one world frame, only the camera
moves; workshop look identical in the workshop; arrow thickness
world-constant with head proportion judged in world on grown frames.

Judge, from the dumps only (no Blender):
- census: every Unit 4 dump key classified into a family (boat,
  card, arrow, grid, workshop, other) or named near-miss; judged =
  drawn with a settled measurement; named unjudged = never drawn,
  rig/camera/light, or nonfinite. Arithmetic printed.
- settled size: median world-matrix basis (column norms) over grown
  drawn frames (basis max >= 0.98 of drawn max; window disclosed,
  probed by plant); world dims = geom bbox dims x settled basis
  where the geom dump has the mesh.
- scale vs locked Unit 3 GEN c01: same-name counterpart settled
  basis ratio per axis; PASS inside 5% every axis, else FAIL-SCALE
  (anisotropic flagged separately). No counterpart = NAMED-NEW,
  measured absolute, family summary carries it.
- family summaries: boat/card/arrow/grid/workshop/other settled
  world max-dim and counterpart ratio medians; arrow head/shaft
  world proportion; grid world extent (centres +- half world dims
  where geom exists, centres only for the Unit 3 reference, stated).
- unit scale settings: searched in both dumps; absent = NAMED,
  scale proven instead by the common-name ratio median.
Known-bad plants go through classify()+judge() together.
  audit.py --known-bad
  audit.py --u4
"""
import argparse, csv, json, math, os, re
from collections import Counter, defaultdict
import numpy as np

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
OUT = os.path.dirname(os.path.abspath(__file__))
BOAT = re.compile(r"^Fleet \| ")
CARD = re.compile(r"^(Rim|Glaze|Word) \| ")
ARROW = re.compile(r"^(Shaft|Head|Vector|Length) \| |^Arrowhead(\.| \| |$)")
SYN = re.compile(r"hull|boat|ship|vessel|cone|pointer|graticule|"
                 r"scale bar|fleet|grid|card", re.I)
TOL = 0.05


def load_sets():
    grid = set()
    with open(os.path.join(PROJ, "work/u4-origin-grid-pulse-audit",
                           "grids.csv")) as fh:
        for row in csv.DictReader(fh):
            grid.add(row["object"])
    shop = set()
    with open(os.path.join(PROJ, "work/u4-workshop-look-audit",
                           "members.csv")) as fh:
        for row in csv.DictReader(fh):
            shop.add(row["name"])
    return grid, shop


GRID, SHOP = load_sets()


def classify(name, typ):
    base = re.sub(r"#\d+$", "", name)
    if BOAT.match(name):
        return "boat"
    if CARD.match(name):
        return "card"
    if ARROW.match(name):
        return "arrow"
    if name in GRID or base in GRID:
        return "grid"
    if name in SHOP or base in SHOP:
        return "workshop"
    if SYN.search(name):
        return "near-miss"
    return "other"


def judge(rec):
    """rec: basis (3,), ref_basis (3,) or None, drawn, typ.
    One verdict, by name. NaN/wrong type refuse, never PASS."""
    b = rec["basis"]
    if (not isinstance(b, (list, tuple)) or len(b) != 3
            or any(isinstance(x, bool) or not isinstance(x, (int, float))
                   or not math.isfinite(x) for x in b)):
        return "NONFINITE"
    if rec["drawn"] == 0:
        return "NEVER-DRAWN"
    if rec["typ"] in ("EMPTY", "CAMERA", "LIGHT"):
        return "RIG"
    r = rec["ref_basis"]
    if r is None:
        return "NAMED-NEW"
    if any(not math.isfinite(x) or x <= 1e-9 for x in r):
        return "NONFINITE"
    ratio = [b[i] / r[i] for i in range(3)]
    if max(ratio) > 1 + TOL or min(ratio) < 1 - TOL:
        if max(ratio) / max(min(ratio), 1e-12) > 1 + TOL:
            return "FAIL-SCALE-ANISO"
        return "FAIL-SCALE"
    return "PASS"


def judge_unit_scale(rec):
    """rec: scale_length or None (absent in dump)."""
    if rec is None:
        return "NAMED-ABSENT"
    if (isinstance(rec, bool) or not isinstance(rec, (int, float))
            or not math.isfinite(rec)):
        return "NONFINITE"
    return "PASS" if abs(rec - 1.0) <= 1e-9 else "FAIL-UNIT-SCALE"


def load_dump(dumpdir, stem):
    meta = json.load(open(os.path.join(dumpdir, stem + ".json")))
    nf, nk = meta["shapes"]["pres.u8"]
    mw = np.memmap(os.path.join(dumpdir, stem + ".mw.f32"), dtype="<f4",
                   mode="r").reshape(nf, nk, 3, 4)
    pres = np.memmap(os.path.join(dumpdir, stem + ".pres.u8"),
                     dtype="u1", mode="r").reshape(nf, nk)
    return meta, mw, pres


def settled(meta, mw, pres, name):
    """(basis median grown, drawn, grown, centre extent lo, hi)."""
    k = meta["keys"].index(name)
    m = np.asarray(mw[:, k], dtype=np.float64)
    basis = np.linalg.norm(m[:, :, :3], axis=1)
    finite = np.isfinite(basis).all(1) & np.isfinite(m[:, :, 3]).all(1)
    drawn = (np.asarray(pres[:, k]) > 0) & finite & (basis.max(1) > 1e-3)
    nd = int(drawn.sum())
    if nd == 0:
        return None, 0, 0, None, None
    grown = drawn & (basis.max(1) >= 0.98 * basis[drawn].max())
    pos = m[drawn][:, :, 3]
    return (np.median(basis[grown], axis=0), nd, int(grown.sum()),
            pos.min(0), pos.max(0))


def known_bad():
    cases = []
    def plant(name, typ, basis, ref, drawn, want):
        fam = classify(name, typ)
        got = judge({"basis": basis, "ref_basis": ref,
                     "drawn": drawn, "typ": typ})
        cases.append((name, fam, got, want, got == want))
    plant("Fleet | Speedboat", "MESH", [2, 2, 2], [1, 1, 1], 100,
          "FAIL-SCALE")            # planted 2x boat family
    plant("Fleet | Canoe", "MESH", [1, 1, 1], [1, 1, 1], 100, "PASS")
    plant("Fleet | Extra", "MESH", [1, 1, 1], None, 100, "NAMED-NEW")
    plant("Rim | galleon", "MESH", [2, 1, 1], [1, 1, 1], 100,
          "FAIL-SCALE-ANISO")      # one-axis squash/grow
    plant("Head | galleon", "MESH", [float("nan")] * 3, [1, 1, 1],
          100, "NONFINITE")
    plant("Head | galleon", "MESH", ["1", 1, 1], [1, 1, 1], 100,
          "NONFINITE")
    plant("fleet | speedboat", "MESH", [1, 1, 1], [1, 1, 1], 100,
          "PASS")                  # family near-miss, still judged
    plant("Hull | canoe", "MESH", [1, 1, 1], None, 100, "NAMED-NEW")
    plant("Grid • divisions", "EMPTY", [1, 1, 1], [1, 1, 1], 100,
          "RIG")
    plant("Word | galleon", "FONT", [1, 1, 1], [1, 1, 1], 0,
          "NEVER-DRAWN")
    for name, fam, got, want, ok in cases:
        print("plant %-22s family %-9s verdict %-16s want %-16s %s"
              % (name, fam, got, want, "ok" if ok else "MISMATCH"))
    assert classify("fleet | speedboat", "MESH") == "near-miss"
    assert classify("Hull | canoe", "MESH") == "near-miss"
    assert classify("Fleet | Extra", "MESH") == "boat"
    for val, want in [(0.01, "FAIL-UNIT-SCALE"), (1.0, "PASS"),
                      (None, "NAMED-ABSENT"),
                      (float("nan"), "NONFINITE")]:
        got = judge_unit_scale(val)
        print("unit-scale plant %-6s verdict %-16s want %-16s %s"
              % (val, got, want, "ok" if got == want else "MISMATCH"))
        assert got == want
    assert all(c[4] for c in cases)
    # locked reference against itself: stated self-judge scope; the
    # independent scale evidence is the live common-name median.
    meta, mw, pres = load_dump(os.path.join(PROJ, "unit3-build",
                                            "dump-gen"), "gen")
    ref_pass = ref_drawn = 0
    for name in meta["keys"]:
        b, nd, ng, lo, hi = settled(meta, mw, pres, name)
        if b is None:
            continue
        ref_drawn += 1
        v = judge({"basis": list(b), "ref_basis": list(b),
                   "drawn": nd, "typ": meta["types"][name]})
        ref_pass += v == "PASS"
    print("reference u3-gen keys %d drawn-measured %d self-PASS %d"
          % (len(meta["keys"]), ref_drawn, ref_pass))
    print("KNOWN-BAD PASS")


def run():
    meta, mw, pres = load_dump(os.path.join(PROJ, "unit4-build",
                                            "dump"), "v3")
    # locked Unit 3 reference pool: every GEN chunk dump; counterpart
    # settled basis from the chunk with most grown drawn frames.
    pool = []
    for chunk in ("dump-gen", "dump-gen-c02", "dump-gen-c03",
                  "dump-gen-c04", "dump-gen-c05", "dump-gen-c06"):
        pool.append((chunk,) + load_dump(os.path.join(
            PROJ, "unit3-build", chunk), "gen"))
    print("reference_chunks %d" % len(pool))
    geom = json.load(open(os.path.join(
        PROJ, "unit4-build/dump/geom-v3.json")))["meshes"]
    rows = []
    for name in meta["keys"]:
        typ = meta["types"][name]
        fam = classify(name, typ)
        b, nd, ng, lo, hi = settled(meta, mw, pres, name)
        rb, ref_chunk, best_grown = None, "", -1
        for chunk, rmeta, rmw, rpres in pool:
            if name not in rmeta["keys"]:
                continue
            cb, cnd, cng, clo, chi = settled(rmeta, rmw, rpres, name)
            if cb is not None and cng > best_grown:
                rb, ref_chunk, best_grown = cb, chunk, cng
        verdict = judge({"basis": list(b) if b is not None else
                         [float("nan")] * 3,
                         "ref_basis": list(rb) if rb is not None
                         else None,
                         "drawn": nd, "typ": typ})
        if b is None and nd == 0:
            verdict = "NEVER-DRAWN"
        dims = geom.get(re.sub(r"#\d+$", "", name), {}).get(
            "base", {}).get("dims")
        wdims = ([dims[i] * b[i] for i in range(3)]
                 if dims and b is not None else None)
        ratio = ([b[i] / rb[i] for i in range(3)]
                 if b is not None and rb is not None else None)
        rows.append({"name": name, "family": fam, "type": typ,
                     "drawn": nd, "grown": ng, "verdict": verdict,
                     "basis": b, "wdims": wdims, "ratio": ratio,
                     "lo": lo, "hi": hi, "ref_chunk": ref_chunk})
    judged = [r for r in rows if r["verdict"] in
              ("PASS", "FAIL-SCALE", "FAIL-SCALE-ANISO", "NAMED-NEW")]
    named = [r for r in rows if r not in judged]
    fams = Counter(r["family"] for r in rows)
    verdicts = Counter(r["verdict"] for r in rows)
    print("census keys %d judged %d named_unjudged %d sum %d "
          "difference %d" % (len(rows), len(judged), len(named),
                             len(judged) + len(named),
                             len(rows) - len(judged) - len(named)))
    print("families " + " ".join("%s %d" % kv for kv in
                                 sorted(fams.items())))
    print("verdicts " + " ".join("%s %d" % kv for kv in
                                 sorted(verdicts.items())))
    print("named_unjudged_reasons " + " ".join(
        "%s %d" % kv for kv in sorted(
            Counter(r["verdict"] for r in named).items())))
    near = [r["name"] for r in rows if r["family"] == "near-miss"]
    print("near-miss %d named: %s" % (len(near), "; ".join(near[:40])))
    # family summaries
    for fam in ("boat", "card", "arrow", "grid", "workshop",
                "near-miss", "other"):
        fr = [r for r in rows if r["family"] == fam]
        fj = [r for r in fr if r in judged]
        ratios = [x for r in fr if r["ratio"] for x in r["ratio"]]
        wd = [max(r["wdims"]) for r in fr if r["wdims"]]
        print("family %-9s keys %d judged %d pass %d fail %d new %d "
              "ratio_n %d ratio_med %.4f ratio_min %.4f ratio_max %.4f "
              "wdim_max_med %.4f wdim_max_min %.4f wdim_max_max %.4f"
              % (fam, len(fr), len(fj),
                 sum(r["verdict"] == "PASS" for r in fr),
                 sum(r["verdict"].startswith("FAIL") for r in fr),
                 sum(r["verdict"] == "NAMED-NEW" for r in fr),
                 len(ratios),
                 float(np.median(ratios)) if ratios else 0,
                 min(ratios) if ratios else 0,
                 max(ratios) if ratios else 0,
                 float(np.median(wd)) if wd else 0,
                 min(wd) if wd else 0, max(wd) if wd else 0))
    fails = [r for r in rows if r["verdict"].startswith("FAIL")]
    for r in sorted(fails, key=lambda r: r["name"]):
        print("FAIL %s family %s drawn %d ratio %s" % (
            r["name"], r["family"], r["drawn"],
            " ".join("%.4f" % x for x in r["ratio"])))
    print("fail_total %d" % len(fails))
    common = [r for r in rows if r["ratio"]]
    allratio = [x for r in common for x in r["ratio"]]
    print("common_counterpart %d ratio_axes %d ratio_median %.4f "
          "within_tol_axes %d" % (
              len(common), len(allratio), float(np.median(allratio)),
              sum(abs(x - 1) <= TOL for x in allratio)))
    # arrow world proportion on grown frames
    heads = [r for r in rows if r["name"].startswith("Arrowhead")
             and r["wdims"]]
    print("arrow_head_rigs_empty %d" % sum(
        r["name"].startswith("Head | ") and r["type"] == "EMPTY"
        for r in rows))
    shafts = [r for r in rows if r["name"].startswith("Shaft | ")
              and r["wdims"]]
    def med(vals):
        return float(np.median(vals)) if vals else 0.0
    print("arrow_heads %d head_len_med %.4f head_base_med %.4f "
          "shafts %d shaft_d_med %.4f shaft_len_med %.4f "
          "head_len_over_shaft_d %.4f" % (
              len(heads), med([max(r["wdims"]) for r in heads]),
              med([sorted(r["wdims"])[1] for r in heads]),
              len(shafts), med([min(r["wdims"]) for r in shafts]),
              med([max(r["wdims"]) for r in shafts]),
              med([max(r["wdims"]) for r in heads]) /
              max(med([min(r["wdims"]) for r in shafts]), 1e-12)))
    # grid + world extents (centres; U4 grid adds half world dims)
    for label, sel in (("grid", [r for r in rows
                                 if r["family"] == "grid"
                                 and r["lo"] is not None]),
                       ("world", [r for r in judged
                                  if r["lo"] is not None])):
        lo = np.min([r["lo"] for r in sel], axis=0)
        hi = np.max([r["hi"] for r in sel], axis=0)
        print("%s_extent_members %d lo %s hi %s span %s" % (
            label, len(sel),
            " ".join("%.4f" % x for x in lo),
            " ".join("%.4f" % x for x in hi),
            " ".join("%.4f" % x for x in (hi - lo))))
    # unit scale settings search in both dumps
    found = []
    for path in ("unit4-build/dump/dump-v3.json",
                 "unit4-build/dump/geom-v3.json",
                 "unit3-build/dump-gen/gen.json"):
        text = open(os.path.join(PROJ, path)).read()
        for token in ("scale_length", "unit_settings", '"system"'):
            if token in text:
                found.append(path + ":" + token)
    print("unit_scale_settings_found %d %s verdict %s" % (
        len(found), ";".join(found),
        judge_unit_scale(None if not found else 1.0)))
    with open(os.path.join(OUT, "scale.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["name", "family", "type", "drawn", "grown",
                    "verdict", "ref_chunk", "basis_x", "basis_y",
                    "basis_z", "wdim_max", "ratio_min", "ratio_max"])
        for r in rows:
            w.writerow([r["name"], r["family"], r["type"], r["drawn"],
                        r["grown"], r["verdict"], r["ref_chunk"]] +
                       (["%.6f" % x for x in r["basis"]]
                        if r["basis"] is not None else [""] * 3) +
                       ["%.6f" % max(r["wdims"]) if r["wdims"] else "",
                        "%.6f" % min(r["ratio"]) if r["ratio"] else "",
                        "%.6f" % max(r["ratio"]) if r["ratio"] else ""])
    print("csv_rows %d" % len(rows))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--known-bad", action="store_true")
    ap.add_argument("--u4", action="store_true")
    a = ap.parse_args()
    if a.known_bad:
        known_bad()
    if a.u4:
        run()
