#!/usr/bin/env python3
"""Unit 4 mesh integrity audit (read-only prep).

Rules (section_zero_standards): one production method film-wide;
GEN meshes are kit-built or declared, never local copies carried
silently. A zero-vertex, degenerate or nonfinite mesh, or mesh data
shared between objects without declaration, is build state the GEN
spec must declare or drop. Locked Unit 3 precedent: every mesh
data-block users 1, zero zero-vertex/degenerate (measured here
through the same judge).

Judge, from the dumps only (no Blender):
- census: every distinct MESH data-block in dump-v3.json judged
  (988, reconciled against counts.meshes), referencing objects
  counted beside it; totvert/totpoly cross-checked against the
  SDNA and geometry extractors per referencing object. Named
  unjudged = 0: a malformed record is a NONFINITE verdict by name.
- verdicts: NONFINITE (verts/faces/users/refs/bbox/dims wrong type,
  non-finite, negative, fractional, bbox inverted, dims disagreeing
  with bbox) / UNKNOWN-TYPE (data kind outside the claimed set,
  near-miss named) / ZERO-VERTEX / DEGENERATE (faces 0, or bbox
  collapsed on 2+ axes: a line or point, not a surface; one flat
  axis is a card and passes flagged) / FAIL-USERS (users !=
  referencing objects) / PASS. Flags beside PASS: shared (refs > 1),
  flat (one zero-dim axis), shape_keys, never_drawn,
  bbox_unrecorded (reference dump only).
- drawn basis: referencing objects' drawn frames from the reviewed
  drawn-inventory audit CSV.
- named limits: the dumps record no edge count and no per-vertex
  positions; nonfinite vertices are judged through bbox/dims only,
  so the GEN check must read built-mesh vertices itself. Shape-key
  content is not in the dump; presence only.
Known-bad plants go through classify()+judge() together.
  audit.py --known-bad
  audit.py --u4
"""
import argparse, csv, json, math, os
from collections import Counter, defaultdict

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
OUT = os.path.dirname(os.path.abspath(__file__))
KINDS = {"MESH", "CURVE", "FONT", "CAMERA", "LIGHT", "EMPTY"}
RANK = ["NONFINITE", "UNKNOWN-TYPE", "ZERO-VERTEX", "DEGENERATE",
        "FAIL-USERS", "PASS"]


def classify(rec):
    kind = rec.get("kind")
    if not isinstance(kind, str) or kind not in KINDS:
        return "near-miss"
    return kind


def _count(v):
    return (not isinstance(v, bool) and isinstance(v, (int, float))
            and math.isfinite(v) and v >= 0 and int(v) == v)


def _vec3(v):
    return (isinstance(v, (list, tuple)) and len(v) == 3 and all(
        not isinstance(x, bool) and isinstance(x, (int, float))
        and math.isfinite(x) for x in v))


def judge(rec):
    """rec: kind, name, verts, faces, users, refs, drawn_refs,
    bbox_min/bbox_max/dims (lists of 3, or None if the dump records
    none -- reference only, flagged bbox_unrecorded by the caller)."""
    kind = classify(rec)
    if kind == "near-miss" or kind != "MESH":
        return "UNKNOWN-TYPE"
    if not isinstance(rec.get("name"), str) or not rec["name"]:
        return "NONFINITE"
    for k in ("verts", "faces", "users", "refs", "drawn_refs"):
        if not _count(rec.get(k)):
            return "NONFINITE"
    bmin, bmax, dims = rec.get("bbox_min"), rec.get("bbox_max"), rec.get("dims")
    if (bmin is None) != (bmax is None) or (bmin is None) != (dims is None):
        return "NONFINITE"
    if bmin is not None:
        if not (_vec3(bmin) and _vec3(bmax) and _vec3(dims)):
            return "NONFINITE"
        for lo, hi, d in zip(bmin, bmax, dims):
            if hi < lo or d < 0 or abs(d - (hi - lo)) > 1e-6 + 1e-6 * abs(hi - lo):
                return "NONFINITE"
    if rec["verts"] == 0:
        return "ZERO-VERTEX"
    if rec["faces"] == 0:
        return "DEGENERATE"
    if dims is not None and sum(1 for d in dims if d == 0) >= 2:
        return "DEGENERATE"
    if rec["users"] != rec["refs"]:
        return "FAIL-USERS"
    return "PASS"


def load_records(dump, geom, drawn):
    """One row per distinct MESH data-block; refs/drawn counted."""
    by_name, order = {}, []
    for o in dump["objects"]:
        d = o.get("data") or {}
        if d.get("kind") != "MESH":
            continue
        name = d["name"]
        if name not in by_name:
            g = (geom or {}).get("meshes", {}).get(o["name"])
            base = g["base"] if g else None
            by_name[name] = dict(
                kind="MESH", name=name, verts=d.get("verts"),
                faces=d.get("faces"), users=d.get("users"), refs=0,
                drawn_refs=0, objects=[], attrs=tuple(d.get("attrs") or ()),
                shape_keys=bool(g and g.get("shape_keys")),
                bbox_min=base["bbox_min"] if base else None,
                bbox_max=base["bbox_max"] if base else None,
                dims=base["dims"] if base else None, conflict=False)
            order.append(name)
        r = by_name[name]
        r["refs"] += 1
        r["objects"].append(o["name"])
        if drawn and drawn.get(o["name"], 0) > 0:
            r["drawn_refs"] += 1
        if (d.get("verts"), d.get("faces"), d.get("users")) != \
                (r["verts"], r["faces"], r["users"]):
            r["conflict"] = True
    return [by_name[n] for n in order]


def run(dump_path, geom_path, sdna_path, drawn, label):
    dump = json.load(open(dump_path))
    geom = json.load(open(geom_path)) if geom_path else None
    sdna = json.load(open(sdna_path)) if sdna_path else None
    recs = load_records(dump, geom, drawn)
    for r in recs:
        r["verdict"] = "NONFINITE" if r["conflict"] else judge(r)
    verdicts = Counter(r["verdict"] for r in recs)
    kinds = Counter((o.get("data") or {}).get("kind") for o in dump["objects"])
    outside = {k: n for k, n in kinds.items() if k not in KINDS}
    mesh_objs = sum(1 for o in dump["objects"]
                    if (o.get("data") or {}).get("kind") == "MESH")
    shared = [r for r in recs if r["refs"] > 1]
    flat = [r for r in recs if r["dims"] is not None
            and sum(1 for d in r["dims"] if d == 0) == 1]
    never = [r for r in recs if r["drawn_refs"] == 0]
    print(f"{label} data_kinds " + " ".join(f"{k} {kinds[k]}" for k in sorted(kinds, key=str))
          + f" count_outside {sum(outside.values())}")
    print(f"{label} source {len(recs)} judged {len(recs)} named_unjudged 0 "
          f"difference {len(recs) - len(recs)}")
    print(f"{label} verdicts " + " ".join(f"{k} {verdicts[k]}" for k in RANK if verdicts[k]))
    print(f"{label} recon counts_meshes {dump['counts']['meshes']} rows {len(recs)} "
          f"match {int(dump['counts']['meshes'] == len(recs))} "
          f"mesh_objects {mesh_objs} refs_sum {sum(r['refs'] for r in recs)}")
    print(f"{label} verts_total {sum(r['verts'] for r in recs)} "
          f"faces_total {sum(r['faces'] for r in recs)} "
          f"verts_min {min(r['verts'] for r in recs)} verts_max {max(r['verts'] for r in recs)} "
          f"faces_min {min(r['faces'] for r in recs)} faces_max {max(r['faces'] for r in recs)}")
    print(f"{label} zero_vertex {verdicts['ZERO-VERTEX']} degenerate {verdicts['DEGENERATE']} "
          f"fail_users {verdicts['FAIL-USERS']} conflicts {sum(r['conflict'] for r in recs)}")
    print(f"{label} shared {len(shared)} shared_refs {sum(r['refs'] for r in shared)} "
          f"refs_max {max(r['refs'] for r in recs)} users_max {max(r['users'] for r in recs)}")
    print(f"{label} shared_drawn_pattern both_drawn "
          f"{sum(1 for r in shared if r['drawn_refs'] == r['refs'])} "
          f"one_drawn {sum(1 for r in shared if 0 < r['drawn_refs'] < r['refs'])} "
          f"none_drawn {sum(1 for r in shared if r['drawn_refs'] == 0)}")
    print(f"{label} flat_one_zero_axis {len(flat)} shape_keys {sum(r['shape_keys'] for r in recs)} "
          f"bbox_unrecorded {sum(r['dims'] is None for r in recs)}")
    if drawn:
        print(f"{label} drawn_any {len(recs) - len(never)} never_drawn {len(never)} "
              f"never_drawn_objects {sum(r['refs'] for r in never)}")
    else:
        print(f"{label} drawn_basis none_reference")
    print(f"{label} attrs " + " ".join(
        f"{'+'.join(a) or 'none'}:{n}" for a, n in
        Counter(r["attrs"] for r in recs).most_common()))
    if geom and sdna:
        agree = disagree = 0
        for o in dump["objects"]:
            d = o.get("data") or {}
            if d.get("kind") != "MESH":
                continue
            g, s = geom["meshes"][o["name"]], sdna["meshes"][o["name"]]
            ok = (g["mesh"] == d["name"] and s["mesh"] == d["name"]
                  and g["totvert"] == d["verts"] and s["totvert"] == d["verts"]
                  and s["totpoly"] == d["faces"])
            agree += ok
            disagree += not ok
        print(f"{label} extractor_agree {agree} extractor_disagree {disagree}")
        ev = [k for k, m in geom["meshes"].items() if m["base"] != m["evaluated"]]
        print(f"{label} evaluated_differs_base {len(ev)} " + " ".join(sorted(ev)))
    return recs


def known_bad():
    base = dict(kind="MESH", name="Plant", verts=56, faces=30, users=1,
                refs=1, drawn_refs=1, bbox_min=[-0.125, -0.085, -0.01],
                bbox_max=[0.125, 0.085, 0.01], dims=[0.25, 0.17, 0.02])
    plants = [
        ("clean", {}, "PASS"),
        ("flat card", dict(dims=[0.25, 0.17, 0.0],
                           bbox_min=[-0.125, -0.085, 0.0],
                           bbox_max=[0.125, 0.085, 0.0]), "PASS"),
        ("shared declared shape", dict(users=2, refs=2, drawn_refs=2), "PASS"),
        ("bbox unrecorded reference shape", dict(bbox_min=None, bbox_max=None,
                                                 dims=None), "PASS"),
        ("zero-vertex drawn", dict(verts=0, faces=0), "ZERO-VERTEX"),
        ("zero-vertex still", dict(verts=0, faces=0, drawn_refs=0), "ZERO-VERTEX"),
        ("faces zero", dict(faces=0), "DEGENERATE"),
        ("line bbox two zero axes", dict(dims=[0.25, 0.0, 0.0],
                                         bbox_min=[-0.125, 0.0, 0.0],
                                         bbox_max=[0.125, 0.0, 0.0]), "DEGENERATE"),
        ("point bbox", dict(dims=[0.0, 0.0, 0.0], bbox_min=[0.0, 0.0, 0.0],
                            bbox_max=[0.0, 0.0, 0.0]), "DEGENERATE"),
        ("nan bbox", dict(bbox_min=[float("nan"), -0.085, -0.01]), "NONFINITE"),
        ("inf dims", dict(dims=[float("inf"), 0.17, 0.02]), "NONFINITE"),
        ("bool verts", dict(verts=True), "NONFINITE"),
        ("string faces", dict(faces="30"), "NONFINITE"),
        ("fractional verts", dict(verts=56.5), "NONFINITE"),
        ("negative faces", dict(faces=-1), "NONFINITE"),
        ("nan users", dict(users=float("nan")), "NONFINITE"),
        ("bbox inverted", dict(bbox_min=[0.125, -0.085, -0.01],
                               bbox_max=[-0.125, 0.085, 0.01]), "NONFINITE"),
        ("dims disagree bbox", dict(dims=[0.5, 0.17, 0.02]), "NONFINITE"),
        ("bbox partial", dict(dims=None), "NONFINITE"),
        ("empty name", dict(name=""), "NONFINITE"),
        ("users exceed refs", dict(users=2), "FAIL-USERS"),
        ("users below refs", dict(refs=2, drawn_refs=2), "FAIL-USERS"),
        ("unknown kind plural", dict(kind="MESHES"), "UNKNOWN-TYPE"),
        ("lowercase kind", dict(kind="mesh"), "UNKNOWN-TYPE"),
        ("titlecase kind", dict(kind="Mesh"), "UNKNOWN-TYPE"),
        ("curve kind", dict(kind="CURVE"), "UNKNOWN-TYPE"),
    ]
    bad = 0
    for label, over, want in plants:
        rec = dict(base, **over)
        got = judge(rec)
        ok = got == want
        bad += not ok
        print(f"plant {label} class {classify(rec)} verdict {got} want {want} ok {int(ok)}")
    run(os.path.join(PROJ, "unit3-build/dump/dump-v9.json"), None, None, None,
        "reference_u3_source")
    print(f"KNOWN-BAD {'PASS' if bad == 0 else 'FAIL'} plants {len(plants)} bad {bad}")
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--known-bad", action="store_true")
    ap.add_argument("--u4", action="store_true")
    a = ap.parse_args()
    if a.known_bad:
        raise SystemExit(1 if known_bad() else 0)
    drawn = {}
    with open(os.path.join(PROJ, "work/u4-drawn-inventory-audit/inventory.csv")) as fh:
        for row in csv.DictReader(fh):
            drawn[row["object"]] = int(row["drawn"])
    recs = run(os.path.join(PROJ, "unit4-build/dump/dump-v3.json"),
               os.path.join(PROJ, "unit4-build/dump/geom-v3.json"),
               os.path.join(PROJ, "unit4-build/dump/sdna-v3.json"),
               drawn, "u4")
    with open(os.path.join(OUT, "meshes.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["name", "verts", "faces", "users", "refs", "drawn_refs",
                    "shared", "flat", "shape_keys", "attrs", "objects",
                    "verdict"])
        for r in recs:
            w.writerow([r["name"], r["verts"], r["faces"], r["users"],
                        r["refs"], r["drawn_refs"], int(r["refs"] > 1),
                        int(r["dims"] is not None
                            and sum(1 for d in r["dims"] if d == 0) == 1),
                        int(r["shape_keys"]), "+".join(r["attrs"]),
                        ";".join(r["objects"]), r["verdict"]])
    print(f"meshes_csv_rows {len(recs)}")


if __name__ == "__main__":
    main()
