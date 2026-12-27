#!/usr/bin/env python3
"""Unit 4 parent-structure audit (read-only prep).

Rules (section_zero_standards): objects live in the world, only the
camera moves; no camera-derived placement/size/rotation (text cards
rotation-only facing; a deliberate camera-relative moment is the one
declared exception). The Unit 3 bead defect shape: a reparent baked
a 1e-5 pop scale into matrix_parent_inverse, so inverse norms are
judged per row. Locked Unit 3 precedent: parent inverses identity,
camera parenting only the photo rig roots (B033, Flash in the GEN
spec layout), everything else world-parented.

Judge, from the dumps only (no Blender):
- census: every object in dump-v3.json (1376); judged = chain walked
  to a root with parent_type, parent-inverse norms/determinant/
  orthogonality and ancestor types measured; named unjudged = 0
  (a missing parent, cycle or malformed inverse is a FAIL verdict
  by name, never skipped). Arithmetic printed.
- verdicts: PASS / CAMERA-PARENT (direct child of a CAMERA) /
  CAMERA-ANCESTOR (camera higher in chain) / FAIL-INV-NORM /
  FAIL-INV-SHEAR / FAIL-CYCLE / FAIL-MISSING-PARENT /
  FAIL-PARENT-TYPE (bone/vertex/armature) / NONFINITE.
  Inverse tolerance 1e-6 on row norms, determinant and row dot
  products (live inverses are exact identity, so any tolerance
  under the bead defect 1e-5 separates them).
- flags beside verdict: DELTA-LOC / DELTA-SCALE / DELTA-ROT
  (non-identity delta transforms = placement hidden outside the
  loc/scale channels), CONSTRAINT (placement by constraint).
- families: camera-subtree / near-miss synonym names / other;
  synonym census printed (cam/viewfinder/flash/photo/shutter names
  outside the camera subtree).
Known-bad plants go through classify()+judge() together.
  audit.py --known-bad
  audit.py --u4
"""
import argparse, csv, json, math, os, re
from collections import Counter

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
OUT = os.path.dirname(os.path.abspath(__file__))
SYN = re.compile(r"cam|viewfinder|flash|photo|shutter", re.I)
TOL = 1e-6
IDENT4 = [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0],
          [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]]


def classify(rec):
    if rec["camera_ancestor"]:
        return "camera-subtree"
    if SYN.search(rec["name"]):
        return "near-miss"
    return "other"


def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) \
        and math.isfinite(x)


def judge(rec):
    """One verdict by name; malformed shapes refuse, never PASS."""
    inv = rec["parentinv"]
    if not (isinstance(inv, (list, tuple)) and len(inv) == 4 and all(
            isinstance(r, (list, tuple)) and len(r) == 4
            and all(_num(x) for x in r) for r in inv)):
        return "NONFINITE"
    if rec["parent"] is not None and not isinstance(rec["parent"], str):
        return "NONFINITE"
    if rec["cycle"]:
        return "FAIL-CYCLE"
    if rec["parent"] is not None and rec["parent_missing"]:
        return "FAIL-MISSING-PARENT"
    if rec["parent"] is not None and rec["parent_type"] != "OBJECT":
        return "FAIL-PARENT-TYPE"
    rows = [r[:3] for r in inv[:3]]
    norms = [math.sqrt(sum(x * x for x in r)) for r in rows]
    if any(abs(n - 1.0) > TOL for n in norms):
        return "FAIL-INV-NORM"
    dots = [abs(sum(rows[i][k] * rows[j][k] for k in range(3)))
            for i, j in ((0, 1), (0, 2), (1, 2))]
    det = (rows[0][0] * (rows[1][1] * rows[2][2] - rows[1][2] * rows[2][1])
           - rows[0][1] * (rows[1][0] * rows[2][2] - rows[1][2] * rows[2][0])
           + rows[0][2] * (rows[1][0] * rows[2][1] - rows[1][1] * rows[2][0]))
    if any(d > TOL for d in dots) or abs(abs(det) - 1.0) > TOL:
        return "FAIL-INV-SHEAR"
    if rec["parent_type_of_parent"] == "CAMERA":
        return "CAMERA-PARENT"
    if rec["camera_ancestor"]:
        return "CAMERA-ANCESTOR"
    return "PASS"


def build_records(objs, geom, sdna):
    bynam = {}
    for o in objs:
        bynam.setdefault(o["name"], o)
    recs = []
    for o in objs:
        chain, seen, cycle, missing = [], {o["name"]}, False, False
        cur = o
        while cur["parent"] is not None:
            pname = cur["parent"]
            if pname in seen:
                cycle = True
                break
            if pname not in bynam:
                missing = True
                break
            seen.add(pname)
            cur = bynam[pname]
            chain.append(cur)
        g = geom.get(o["name"], {})
        s = sdna.get(o["name"], {})
        flags = []
        if s.get("dloc", [0, 0, 0]) != [0, 0, 0]:
            flags.append("DELTA-LOC")
        if s.get("dscale", [1, 1, 1]) != [1, 1, 1]:
            flags.append("DELTA-SCALE")
        if s.get("drot", [0, 0, 0]) != [0, 0, 0] or \
                s.get("drot_angle", 0) != 0:
            flags.append("DELTA-ROT")
        if o.get("constraints"):
            flags.append("CONSTRAINT")
        recs.append({
            "name": o["name"], "type": o["type"],
            "parent": o["parent"], "parent_type": o["parent_type"],
            "parentinv": g.get("parentinv"),
            "depth": len(chain), "cycle": cycle,
            "parent_missing": missing,
            "parent_type_of_parent":
                bynam[o["parent"]]["type"]
                if o["parent"] in bynam else None,
            "camera_ancestor":
                any(a["type"] == "CAMERA" for a in chain),
            "root": chain[-1]["name"] if chain and not cycle
                    and not missing else o["name"],
            "flags": flags,
        })
    return recs


def load_u4():
    dump = json.load(open(os.path.join(
        PROJ, "unit4-build/dump/dump-v3.json")))
    geom = json.load(open(os.path.join(
        PROJ, "unit4-build/dump/geom-v3.json")))["objects"]
    sdna = json.load(open(os.path.join(
        PROJ, "unit4-build/dump/sdna-v3.json")))["objects"]
    return dump["objects"], geom, sdna


def load_u3_ref():
    dump = json.load(open(os.path.join(
        PROJ, "unit3-build/dump/dump-v9.json")))
    geom = json.load(open(os.path.join(
        PROJ, "unit3-build/dump/geom-v6.json")))["objects"]
    return dump["objects"], geom, {}


def summarise(tag, recs):
    verdicts = Counter(judge(r) for r in recs)
    families = Counter(classify(r) for r in recs)
    depths = Counter(r["depth"] for r in recs)
    flags = Counter(f for r in recs for f in r["flags"])
    print(f"{tag} source {len(recs)} judged {len(recs)} "
          f"named_unjudged 0 difference 0")
    print(f"{tag} verdicts " + " ".join(
        f"{k} {verdicts[k]}" for k in sorted(verdicts)))
    print(f"{tag} families " + " ".join(
        f"{k} {families[k]}" for k in sorted(families)))
    print(f"{tag} depth " + " ".join(
        f"d{k} {depths[k]}" for k in sorted(depths))
        + f" depth_max {max(depths)} roots {depths[0]}")
    print(f"{tag} flags " + (" ".join(
        f"{k} {flags[k]}" for k in sorted(flags)) or "none"))
    return verdicts, families, depths, flags


def known_bad():
    base = {"name": "Plant | card", "type": "FONT", "parent": "Rig",
            "parent_type": "OBJECT", "parentinv": IDENT4, "depth": 1,
            "cycle": False, "parent_missing": False,
            "parent_type_of_parent": "EMPTY", "camera_ancestor": False,
            "root": "Rig", "flags": []}
    def plant(**kw):
        r = dict(base); r.update(kw); return r
    inv_bead = [[1e-5, 0, 0, 0], [0, 1e-5, 0, 0], [0, 0, 1e-5, 0],
                [0, 0, 0, 1]]
    inv_aniso = [[2.0, 0, 0, 0], [0, 0.5, 0, 0], [0, 0, 1.0, 0],
                 [0, 0, 0, 1]]
    inv_shear = [[1.0, 0, 0, 0], [0.5, math.sqrt(0.75), 0, 0],
                 [0, 0, 1.0, 0], [0, 0, 0, 1]]
    inv_nan = [[float("nan"), 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0],
               [0, 0, 0, 1]]
    cases = [
        ("bead-inverse", plant(parentinv=inv_bead), "FAIL-INV-NORM"),
        ("aniso-inverse", plant(parentinv=inv_aniso), "FAIL-INV-NORM"),
        ("shear-inverse", plant(parentinv=inv_shear), "FAIL-INV-SHEAR"),
        ("camera-card", plant(parent="Camera | Wide",
                              parent_type_of_parent="CAMERA",
                              camera_ancestor=True), "CAMERA-PARENT"),
        ("camera-grandchild", plant(camera_ancestor=True),
         "CAMERA-ANCESTOR"),
        ("cycle", plant(cycle=True), "FAIL-CYCLE"),
        ("missing-parent", plant(parent_missing=True),
         "FAIL-MISSING-PARENT"),
        ("bone-parent", plant(parent_type="BONE"), "FAIL-PARENT-TYPE"),
        ("vertex-parent", plant(parent_type="VERTEX"),
         "FAIL-PARENT-TYPE"),
        ("nan-inverse", plant(parentinv=inv_nan), "NONFINITE"),
        ("string-inverse", plant(parentinv="identity"), "NONFINITE"),
        ("bool-inverse", plant(parentinv=[[True, 0, 0, 0], [0, 1, 0, 0],
                                          [0, 0, 1, 0], [0, 0, 0, 1]]),
         "NONFINITE"),
        ("none-inverse", plant(parentinv=None), "NONFINITE"),
        ("clean", plant(), "PASS"),
        ("root", plant(parent=None, depth=0), "PASS"),
        ("extra-member", plant(name="Plant | card.099"), "PASS"),
    ]
    ok = True
    for name, rec, want in cases:
        fam, got = classify(rec), judge(rec)
        good = got == want
        ok &= good
        print(f"plant {name} family {fam} verdict {got} "
              f"want {want} {'ok' if good else 'MISMATCH'}")
    syn = plant(name="Cam | Wide rig")
    print(f"plant synonym-cam family {classify(syn)} "
          f"verdict {judge(syn)} want near-miss PASS")
    ok &= classify(syn) == "near-miss" and judge(syn) == "PASS"
    objs, geom, sdna = load_u3_ref()
    recs = build_records(objs, geom, sdna)
    verdicts, _, _, _ = summarise("reference_u3_source", recs)
    cam = sorted(r["name"] for r in recs
                 if judge(r) == "CAMERA-PARENT")
    print("reference_u3_source camera_parent " + ",".join(cam))
    noinv = sorted(r["name"] for r in recs if judge(r) == "NONFINITE")
    print(f"reference_u3_source no_inverse_in_geom {len(noinv)} "
          + ",".join(noinv))
    layout = json.load(open(os.path.join(
        PROJ, "unit3-build/spec/layout.json")))
    gen_cam = sorted(n for n, v in layout["objects"].items()
                     if isinstance(v, dict)
                     and v.get("parent") == "Camera | Wide → Tray")
    print(f"reference_u3_gen_spec camera_parent {len(gen_cam)} "
          + ",".join(gen_cam))
    print("KNOWN-BAD " + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


def run_u4():
    objs, geom, sdna = load_u4()
    recs = build_records(objs, geom, sdna)
    verdicts, families, depths, flags = summarise("u4", recs)
    print("u4 parent_type " + " ".join(
        f"{k} {v}" for k, v in sorted(
            Counter(o["parent_type"] for o in objs).items())))
    print("u4 types " + " ".join(
        f"{k} {v}" for k, v in sorted(
            Counter(o["type"] for o in objs).items())))
    print(f"u4 has_parent {sum(1 for o in objs if o['parent'])}")
    ident = sum(1 for r in recs if r["parentinv"] == IDENT4)
    print(f"u4 parentinv_identity {ident} of {len(recs)}")
    agree = sum(1 for o in objs
                if sdna[o["name"]]["parentinv"] == geom[o["name"]]["parentinv"]
                and sdna[o["name"]]["parent"] == o["parent"])
    print(f"u4 sdna_geom_dump_agree {agree} of {len(objs)}")
    for verdict in ("CAMERA-PARENT", "CAMERA-ANCESTOR"):
        names = sorted(r["name"] for r in recs if judge(r) == verdict)
        print(f"u4 {verdict.lower()} {len(names)} " + ",".join(names))
    for flag in sorted(flags):
        names = sorted(r["name"] for r in recs if flag in r["flags"])
        print(f"u4 flag {flag} {len(names)} " + ",".join(names))
    near = sorted(r["name"] for r in recs
                  if classify(r) == "near-miss")
    print(f"u4 near_miss {len(near)} " + ",".join(near))
    roots = sorted(r["name"] for r in recs if r["depth"] == 0)
    print(f"u4 roots {len(roots)} " + ",".join(roots))
    with open(os.path.join(OUT, "chains.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["name", "type", "parent", "parent_type", "depth",
                    "root", "family", "verdict", "flags",
                    "inv_norms"])
        for r in sorted(recs, key=lambda x: x["name"]):
            norms = [round(math.sqrt(sum(x * x for x in row[:3])), 6)
                     for row in r["parentinv"][:3]]
            w.writerow([r["name"], r["type"], r["parent"] or "",
                        r["parent_type"], r["depth"], r["root"],
                        classify(r), judge(r), ";".join(r["flags"]),
                        " ".join(str(n) for n in norms)])
    print(f"u4 chains_csv_rows {len(recs)}")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--known-bad", action="store_true")
    ap.add_argument("--u4", action="store_true")
    a = ap.parse_args()
    raise SystemExit(known_bad() if a.known_bad else run_u4())
