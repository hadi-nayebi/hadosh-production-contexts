#!/usr/bin/env python3
"""Unit 4 armature, lattice and metaball audit (read-only prep).

Rules (section_zero_standards): one production method film-wide;
GEN armature, lattice and metaball state is declared by object,
datablock and member, or zero by declaration, never carried
silently. Blender API (docs.blender.org Bone and Armature pages,
Object Type Items page, Lattice manual page, fetched Dec 26
2026): object types ARMATURE, LATTICE and META carry Armature,
Lattice and MetaBall datablocks (bpy.data.armatures, lattices,
metaballs); an Armature holds bones (name str, never None;
length float; parent bone or None; use_deform bool) and a
pose_position enum POSE/REST; a Lattice is a deformation cage
with points_u, points_v, points_w subdivision counts and an
interpolation type per axis (Linear, Cardinal, Catmull-Rom,
B-Spline, RNA KEY_LINEAR, KEY_CARDINAL, KEY_CATMULL_ROM,
KEY_BSPLINE); a MetaBall holds elements of type BALL,
CAPSULE, PLANE, ELLIPSOID or CUBE (Metaelem Type Items,
api/4.3; TUBE is the legacy pre-CAPSULE spelling and refuses
by name) with radius and stiffness,
under a threshold and resolution. Armature and Lattice
deformation also arrive as ARMATURE and LATTICE modifiers, so
the recorded modifier census is a second channel for presence,
and a bone parent would record parent_type BONE.

Judge, from the dumps only (no Blender):
- census universe = every object record in dump-v3; one row per
  object. Object type is recorded for every object, so presence
  on objects is measured, not blind: no ARMATURE, LATTICE or
  META object in Unit 4 or the locked Unit 3 source. Claimed
  kinds are the sixteen Blender object types (CURVES, not the
  legacy HAIR spelling, which refuses by name); a claimed kind
  outside the three families verdicts PASS-NONE, an unclaimed
  kind UNKNOWN-OWNER. Named unjudged = 0.
- datablock channel beside the rows: no armatures, lattices or
  metaballs family is recorded (no armature, bone, lattice,
  metaball or meta_ball key in dump/geom/sdna/extras, no such
  top-level or counts key), so an orphan datablock of any of
  the three families would be invisible. The extractor has no
  data branch for the three types and reads none of the family
  names, so bones, cage points and elements are unrecorded
  even where an object existed.
- modifier and parent channels: live modifiers are BEVEL and
  WEIGHTED_NORMAL only, armature and lattice modifiers 0;
  parent_type is OBJECT on every object, bone parents 0.
- recorded-member verdicts (plants; GEN check shape):
  NONFINITE (blank, whitespace, padded or duplicate bone name
  in one armature; blank datablock; datablock recorded on an
  object outside the three families; length, radius,
  stiffness, threshold or resolution wrong type or
  non-finite; use_deform not bool; points counts wrong type,
  bool or fractional) / UNKNOWN-OWNER / UNKNOWN-POSE,
  UNKNOWN-INTERP, UNKNOWN-TYPE (enum outside the claimed doc
  set, incl. lowercase, plural and legacy spellings) /
  FAIL-RANGE (bone length, radius, threshold or resolution at
  or below zero; stiffness below zero; points count below
  the cage minimum) / UNRECORDED (family object whose
  datablock the dump does not name) / PASS.
- named limits: bone names, parents, head/tail, roll, envelope
  and B-bone fields, pose bone state, cage point positions
  and shape keys, element positions, rotations, sizes and
  negative flags, and orphan datablocks are absent from every
  dump file and judged on plants only. The GEN check must
  read armatures, lattices and metaballs from the built
  scene. Locked Unit 3 source through the same judge.
Known-bad plants go through classify()+judge() together.
  audit.py --known-bad
  audit.py --u4
"""
import argparse, csv, json, math, os, re
from collections import Counter

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
OUT = os.path.dirname(os.path.abspath(__file__))
OBJECT_KINDS = {"MESH", "CURVE", "SURFACE", "META", "FONT",
                "CURVES", "POINTCLOUD", "VOLUME", "GREASEPENCIL",
                "ARMATURE", "LATTICE", "EMPTY", "LIGHT",
                "LIGHT_PROBE", "CAMERA", "SPEAKER"}
FAMILIES = {"ARMATURE", "LATTICE", "META"}
POSE_POSITIONS = {"POSE", "REST"}
INTERPS = {"KEY_LINEAR", "KEY_CARDINAL", "KEY_CATMULL_ROM",
           "KEY_BSPLINE"}
ELEMENT_TYPES = {"BALL", "CAPSULE", "PLANE", "ELLIPSOID",
                 "CUBE"}
RANK = ["NONFINITE", "UNKNOWN-OWNER", "UNKNOWN-POSE",
        "UNKNOWN-INTERP", "UNKNOWN-TYPE", "FAIL-RANGE",
        "UNRECORDED", "PASS-NONE", "PASS"]


def classify(rec):
    kind = rec.get("owner_kind")
    if not isinstance(kind, str) or kind not in OBJECT_KINDS:
        return "near-miss"
    return kind


def _num(v):
    return (not isinstance(v, bool) and isinstance(v, (int, float))
            and math.isfinite(v))


def _int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def _name(v):
    return isinstance(v, str) and bool(v.strip()) and v == v.strip()


def judge(rec, siblings=None):
    """rec: owner, owner_kind, datablock (name, None = none
    recorded), bone, length, use_deform, pose_position,
    points_u/v/w, interpolation, element_type, radius,
    stiffness, threshold, resolution."""
    if classify(rec) == "near-miss":
        return "UNKNOWN-OWNER"
    kind = rec["owner_kind"]
    if kind not in FAMILIES:
        if rec.get("datablock") is not None:
            return "NONFINITE"
        return "PASS-NONE"
    if rec.get("datablock") is None:
        return "UNRECORDED"
    if not _name(rec["datablock"]):
        return "NONFINITE"
    if kind == "ARMATURE":
        if not _name(rec.get("bone")):
            return "NONFINITE"
        if siblings is not None and siblings.count(rec["bone"]) > 1:
            return "NONFINITE"
        if not _num(rec.get("length")):
            return "NONFINITE"
        if not isinstance(rec.get("use_deform"), bool):
            return "NONFINITE"
        if not isinstance(rec.get("pose_position"), str) \
                or rec["pose_position"] not in POSE_POSITIONS:
            return "UNKNOWN-POSE"
        if rec["length"] <= 0:
            return "FAIL-RANGE"
    elif kind == "LATTICE":
        for axis in ("points_u", "points_v", "points_w"):
            if not _int(rec.get(axis)):
                return "NONFINITE"
        if not isinstance(rec.get("interpolation"), str) \
                or rec["interpolation"] not in INTERPS:
            return "UNKNOWN-INTERP"
        if min(rec["points_u"], rec["points_v"],
               rec["points_w"]) < 2:
            return "FAIL-RANGE"
    else:
        for field in ("radius", "stiffness", "threshold",
                      "resolution"):
            if not _num(rec.get(field)):
                return "NONFINITE"
        if not isinstance(rec.get("element_type"), str) \
                or rec["element_type"] not in ELEMENT_TYPES:
            return "UNKNOWN-TYPE"
        if rec["radius"] <= 0 or rec["stiffness"] < 0 \
                or rec["threshold"] <= 0 \
                or rec["resolution"] <= 0:
            return "FAIL-RANGE"
    return "PASS"


def load_rows(dump):
    rows = []
    for o in dump["objects"]:
        data = o.get("data") or {}
        fam = o.get("type") in FAMILIES
        rows.append(dict(
            owner=o["name"], owner_kind=o.get("type"),
            datablock=data.get("name") if fam else None,
            parent_type=o.get("parent_type"),
            modifiers=[m[0] for m in (o.get("modifiers") or [])]))
    return rows


def field_census(*docs):
    """Synonym census: dict keys naming the three families."""
    claimed, outside = Counter(), Counter()
    pat = re.compile(r"armature|bone|lattice|metaball|meta_ball",
                     re.I)
    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if isinstance(k, str) and pat.search(k):
                    (claimed if k in ("armatures", "lattices",
                                      "metaballs")
                     else outside)[k] += 1
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    for d in docs:
        walk(d)
    return claimed, outside


def run(label, dump, extra_docs=()):
    rows = load_rows(dump)
    for r in rows:
        r["verdict"] = judge(r)
    verdicts = Counter(r["verdict"] for r in rows)
    kinds = Counter(r["owner_kind"] for r in rows)
    mods = Counter(m for r in rows for m in r["modifiers"])
    parents = Counter(r["parent_type"] for r in rows)
    claimed, outside = field_census(dump, *extra_docs)
    print(f"{label} owner_kinds " + " ".join(
        f"{k} {kinds[k]}" for k in sorted(kinds, key=str))
        + f" count_outside {sum(n for k, n in kinds.items() if k not in OBJECT_KINDS)}")
    print(f"{label} field_synonyms claimed_armatures "
          f"{claimed['armatures']} claimed_lattices "
          f"{claimed['lattices']} claimed_metaballs "
          f"{claimed['metaballs']} "
          f"count_outside {sum(outside.values())} "
          + " ".join(f"{k}:{n}" for k, n in sorted(outside.items())))
    print(f"{label} top_level_keys {len(dump)} "
          + " ".join(sorted(dump)))
    print(f"{label} counts_keys {len(dump.get('counts') or {})} "
          + " ".join(sorted(dump.get('counts') or {})))
    print(f"{label} source {len(rows)} judged {len(rows)} "
          f"named_unjudged 0 difference {len(rows) - len(rows)}")
    print(f"{label} verdicts " + " ".join(
        f"{k} {verdicts[k]}" for k in RANK if verdicts[k]))
    print(f"{label} armature_objects {kinds['ARMATURE']} "
          f"lattice_objects {kinds['LATTICE']} "
          f"meta_objects {kinds['META']} "
          f"datablocks_recorded "
          f"{sum(r['datablock'] is not None for r in rows)}")
    print(f"{label} modifiers " + " ".join(
        f"{k} {mods[k]}" for k in sorted(mods))
        + f" armature_modifiers {mods['ARMATURE']} "
        + f"lattice_modifiers {mods['LATTICE']} "
        + f"objects_with_modifiers "
          f"{sum(bool(r['modifiers']) for r in rows)}")
    print(f"{label} parent_types " + " ".join(
        f"{k} {parents[k]}" for k in sorted(parents, key=str))
        + f" bone_parents {parents['BONE']}")
    return rows


def known_bad():
    arm = dict(owner="Plant rig", owner_kind="ARMATURE",
               datablock="Plant armature", bone="Root",
               length=1.0, use_deform=True, pose_position="POSE")
    lat = dict(owner="Plant cage", owner_kind="LATTICE",
               datablock="Plant lattice", points_u=2,
               points_v=2, points_w=2,
               interpolation="KEY_LINEAR")
    meta = dict(owner="Plant blob", owner_kind="META",
                datablock="Plant metaball", element_type="BALL",
                radius=1.0, stiffness=2.0, threshold=0.6,
                resolution=0.4)
    plants = [
        ("clean bone", arm, {}, "PASS"),
        ("rest pose", arm, dict(pose_position="REST"), "PASS"),
        ("clean lattice", lat, {}, "PASS"),
        ("bspline lattice", lat,
         dict(interpolation="KEY_BSPLINE"), "PASS"),
        ("clean element", meta, {}, "PASS"),
        ("capsule element", meta, dict(element_type="CAPSULE"),
         "PASS"),
        ("no data mesh", arm, dict(owner_kind="MESH",
                                   datablock=None), "PASS-NONE"),
        ("no data empty", lat, dict(owner_kind="EMPTY",
                                    datablock=None), "PASS-NONE"),
        ("datablock on mesh", arm, dict(owner_kind="MESH"),
         "NONFINITE"),
        ("armature unnamed", arm, dict(datablock=None),
         "UNRECORDED"),
        ("lattice unnamed", lat, dict(datablock=None),
         "UNRECORDED"),
        ("meta unnamed", meta, dict(datablock=None),
         "UNRECORDED"),
        ("duplicate bone", arm, dict(_sib=["Root", "Root"]),
         "NONFINITE"),
        ("blank bone", arm, dict(bone=""), "NONFINITE"),
        ("whitespace bone", arm, dict(bone="  "), "NONFINITE"),
        ("padded bone", arm, dict(bone=" Root"), "NONFINITE"),
        ("blank datablock", arm, dict(datablock=""),
         "NONFINITE"),
        ("nan length", arm, dict(length=float("nan")),
         "NONFINITE"),
        ("inf length", arm, dict(length=float("inf")),
         "NONFINITE"),
        ("bool length", arm, dict(length=True), "NONFINITE"),
        ("string length", arm, dict(length="1"), "NONFINITE"),
        ("use_deform int", arm, dict(use_deform=1),
         "NONFINITE"),
        ("lowercase pose", arm, dict(pose_position="pose"),
         "UNKNOWN-POSE"),
        ("plural pose", arm, dict(pose_position="POSES"),
         "UNKNOWN-POSE"),
        ("list pose", arm, dict(pose_position=["POSE"]),
         "UNKNOWN-POSE"),
        ("zero length", arm, dict(length=0.0), "FAIL-RANGE"),
        ("negative length", arm, dict(length=-1.0),
         "FAIL-RANGE"),
        ("bool points", lat, dict(points_u=True), "NONFINITE"),
        ("fractional points", lat, dict(points_v=2.5),
         "NONFINITE"),
        ("string points", lat, dict(points_w="2"),
         "NONFINITE"),
        ("lowercase interp", lat,
         dict(interpolation="key_linear"), "UNKNOWN-INTERP"),
        ("joined interp", lat, dict(interpolation="LINEAR"),
         "UNKNOWN-INTERP"),
        ("list interp", lat,
         dict(interpolation=["KEY_LINEAR"]), "UNKNOWN-INTERP"),
        ("points below cage minimum", lat, dict(points_u=1),
         "FAIL-RANGE"),
        ("nan radius", meta, dict(radius=float("nan")),
         "NONFINITE"),
        ("inf stiffness", meta, dict(stiffness=float("inf")),
         "NONFINITE"),
        ("bool threshold", meta, dict(threshold=True),
         "NONFINITE"),
        ("string resolution", meta, dict(resolution="0.4"),
         "NONFINITE"),
        ("lowercase element type", meta,
         dict(element_type="ball"), "UNKNOWN-TYPE"),
        ("legacy elipsoid spelling", meta,
         dict(element_type="ELIPSOID"), "UNKNOWN-TYPE"),
        ("legacy tube element type", meta,
         dict(element_type="TUBE"), "UNKNOWN-TYPE"),
        ("plural element type", meta, dict(element_type="BALLS"),
         "UNKNOWN-TYPE"),
        ("list element type", meta, dict(element_type=["BALL"]),
         "UNKNOWN-TYPE"),
        ("zero radius", meta, dict(radius=0.0), "FAIL-RANGE"),
        ("negative stiffness", meta, dict(stiffness=-1.0),
         "FAIL-RANGE"),
        ("zero threshold", meta, dict(threshold=0.0),
         "FAIL-RANGE"),
        ("negative resolution", meta, dict(resolution=-0.4),
         "FAIL-RANGE"),
        ("legacy hair kind", arm, dict(owner_kind="HAIR",
                                       datablock=None),
         "UNKNOWN-OWNER"),
        ("plural owner kind", arm, dict(owner_kind="ARMATURES"),
         "UNKNOWN-OWNER"),
        ("lowercase owner kind", lat, dict(owner_kind="lattice"),
         "UNKNOWN-OWNER"),
        ("joined owner kind", meta, dict(owner_kind="META_BALL"),
         "UNKNOWN-OWNER"),
        ("unhashable owner kind", arm,
         dict(owner_kind=["ARMATURE"]), "UNKNOWN-OWNER"),
        ("absent on unknown kind", arm, dict(datablock=None,
                                             owner_kind="WIDGET"),
         "UNKNOWN-OWNER"),
    ]
    bad = 0
    for label, base, over, want in plants:
        rec = dict(base, **over)
        got = judge(rec, rec.pop("_sib", [rec.get("bone")]))
        ok = got == want
        bad += not ok
        print(f"plant {label} class {classify(rec)} "
              f"verdict {got} want {want} ok {int(ok)}")
    print(f"KNOWN-BAD {'PASS' if bad == 0 else 'FAIL'} "
          f"plants {len(plants)} bad {bad}")
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--known-bad", action="store_true")
    ap.add_argument("--u4", action="store_true")
    a = ap.parse_args()
    if a.known_bad:
        raise SystemExit(1 if known_bad() else 0)
    dump = json.load(open(os.path.join(
        PROJ, "unit4-build/dump/dump-v3.json")))
    geom = json.load(open(os.path.join(
        PROJ, "unit4-build/dump/geom-v3.json")))
    sdna = json.load(open(os.path.join(
        PROJ, "unit4-build/dump/sdna-v3.json")))
    extras = json.load(open(os.path.join(
        PROJ, "unit4-build/dump/extras-v3.json")))
    rows = run("u4", dump, (geom, sdna, extras))
    src = open(os.path.join(
        PROJ, "unit1-inventory/inv_method/dump_build.py")).read()
    print(f"u4 extractor_armature_reads {src.count('armature')} "
          f"extractor_bone_reads {src.count('bone')} "
          f"extractor_lattice_reads {src.count('lattice')} "
          f"extractor_metaball_reads {src.count('metaball')} "
          f"extractor_ARMATURE_reads {src.count('ARMATURE')} "
          f"extractor_LATTICE_reads {src.count('LATTICE')} "
          f"extractor_META_reads {src.count('META')}")
    u3 = json.load(open(os.path.join(
        PROJ, "unit3-build/dump/dump-v9.json")))
    run("reference_u3_source", u3)
    with open(os.path.join(OUT, "armature-lattice.csv"), "w",
              newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["owner", "owner_kind", "datablock",
                    "parent_type", "modifiers", "verdict"])
        for r in rows:
            w.writerow([r["owner"], r["owner_kind"],
                        r["datablock"] or "", r["parent_type"],
                        "+".join(r["modifiers"]), r["verdict"]])
    print(f"armature_lattice_csv_rows {len(rows)}")


if __name__ == "__main__":
    main()
