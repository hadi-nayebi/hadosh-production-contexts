#!/usr/bin/env python3
"""Unit 4 physics state audit (read-only prep).

Rules (section_zero_standards): one production method film-wide;
GEN physics state is declared by owner and kind, or zero by
declaration, never carried silently. Blender API
(docs.blender.org RigidBodyObject page, fetched Dec 26 2026):
Object.rigid_body carries type enum ACTIVE/PASSIVE, mass float
in [0.001, inf], enabled boolean, plus collision_shape,
friction, restitution, damping and margin fields this audit
names unjudged rather than claiming a vocabulary it did not
diff. Scene.rigid_body_world holds the world settings.
Cloth, soft body, fluid, collision and dynamic paint live as
modifiers (CLOTH, SOFT_BODY, FLUID, COLLISION, DYNAMIC_PAINT),
so the recorded modifier census is a second channel for their
presence; rigid bodies and force fields leave no modifier.

Judge, from the dumps only (no Blender):
- census universe = every object record in dump-v3; one row per
  object. No extractor records rigid_body, rigid_body_world,
  rigid_body_constraint or force-field state (verified: no
  rigid, cloth, soft, fluid, collision, physics, force_field,
  dynamic_paint, ocean, smoke or bake key in dump/geom/sdna/
  extras, and dump_build.py reads none of those names), so
  every live row is rigid_body=None: UNRECORDED for every
  claimed Blender object type (all sixteen claimed, so no type
  reads clean by omission), UNKNOWN-OWNER otherwise. Named
  unjudged = 0: absence is a verdict by name.
- modifier channel beside the rows: live modifiers are BEVEL
  and WEIGHTED_NORMAL only, physics modifiers 0, so no recorded
  stack carries cloth/soft/fluid/collision/dynamic-paint even
  though the physics fields themselves are blind. Rigid bodies
  and force fields have no such channel: presence unmeasured.
- scene channel: rigid_body_world and gravity keys recorded 0.
- recorded-body verdicts (plants; GEN check shape): NONFINITE
  (blank, whitespace, padded or duplicate owner record; mass
  wrong type, bool or non-finite; enabled not boolean) /
  UNKNOWN-OWNER / UNKNOWN-TYPE (type outside ACTIVE/PASSIVE,
  incl. lowercase and plural spellings) / FAIL-RANGE (mass
  below the doc floor) / PASS.
- named limits: rigid-body type, mass and enabled values,
  collision_shape, friction, restitution, damping, margin,
  kinematic and deactivation fields, rigid_body_world settings,
  rigid-body constraints, force-field type and strength, cloth/
  soft/fluid/collision/dynamic-paint settings and point caches
  are absent from every dump file and judged on plants only or
  named unjudged. The GEN check must read rigid_body,
  rigid_body_world and field state from the built scene.
  Locked Unit 3 source through the same judge.
Known-bad plants go through classify()+judge() together.
  audit.py --known-bad
  audit.py --u4
"""
import argparse, csv, json, math, os, re
from collections import Counter

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
OUT = os.path.dirname(os.path.abspath(__file__))
OBJECT_KINDS = {"MESH", "CURVE", "SURFACE", "META", "FONT", "HAIR",
                "POINTCLOUD", "VOLUME", "GPENCIL", "ARMATURE",
                "LATTICE", "EMPTY", "LIGHT", "LIGHT_PROBE",
                "CAMERA", "SPEAKER"}
BODY_TYPES = {"ACTIVE", "PASSIVE"}
PHYSICS_MODIFIERS = {"CLOTH", "SOFT_BODY", "FLUID", "COLLISION",
                     "DYNAMIC_PAINT"}
RANK = ["NONFINITE", "UNKNOWN-OWNER", "UNKNOWN-TYPE",
        "FAIL-RANGE", "UNRECORDED", "PASS"]


def classify(rec):
    kind = rec.get("owner_kind")
    if not isinstance(kind, str) or kind not in OBJECT_KINDS:
        return "near-miss"
    return kind


def _num(v):
    return (not isinstance(v, bool) and isinstance(v, (int, float))
            and math.isfinite(v))


def _name(v):
    return isinstance(v, str) and bool(v.strip()) and v == v.strip()


def judge(rec, siblings=None):
    """rec: owner, owner_kind, rigid_body (dict or None = field
    absent) with type, mass, enabled."""
    if classify(rec) == "near-miss":
        return "UNKNOWN-OWNER"
    if rec.get("rigid_body") is None:
        return "UNRECORDED"
    if not _name(rec.get("owner")):
        return "NONFINITE"
    if siblings is not None and siblings.count(rec["owner"]) > 1:
        return "NONFINITE"
    body = rec["rigid_body"]
    if not isinstance(body, dict):
        return "NONFINITE"
    if not _num(body.get("mass")):
        return "NONFINITE"
    if not isinstance(body.get("enabled"), bool):
        return "NONFINITE"
    if not isinstance(body.get("type"), str) \
            or body["type"] not in BODY_TYPES:
        return "UNKNOWN-TYPE"
    if body["mass"] < 0.001:
        return "FAIL-RANGE"
    return "PASS"


def load_rows(dump):
    rows = []
    for o in dump["objects"]:
        rows.append(dict(owner=o["name"], owner_kind=o.get("type"),
                         rigid_body=o.get("rigid_body"),
                         modifiers=[m[0] for m in
                                    (o.get("modifiers") or [])]))
    return rows


def field_census(*docs):
    """Synonym census: dict keys naming physics state."""
    claimed, outside = Counter(), Counter()
    pat = re.compile(r"rigid|cloth|soft|fluid|collision|physics"
                     r"|force_field|dynamic_paint|ocean|smoke|bake",
                     re.I)
    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if isinstance(k, str) and pat.search(k):
                    (claimed if k in ("rigid_body",
                                      "rigid_body_world")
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
    claimed, outside = field_census(dump, *extra_docs)
    scene = dump.get("scene") or {}
    print(f"{label} owner_kinds " + " ".join(
        f"{k} {kinds[k]}" for k in sorted(kinds, key=str))
        + f" count_outside {sum(n for k, n in kinds.items() if k not in OBJECT_KINDS)}")
    print(f"{label} field_synonyms claimed_rigid_body "
          f"{claimed['rigid_body']} claimed_rigid_body_world "
          f"{claimed['rigid_body_world']} "
          f"count_outside {sum(outside.values())} "
          + " ".join(f"{k}:{n}" for k, n in sorted(outside.items())))
    print(f"{label} scene_keys {len(scene)} "
          + " ".join(sorted(scene)))
    print(f"{label} source {len(rows)} judged {len(rows)} "
          f"named_unjudged 0 difference {len(rows) - len(rows)}")
    print(f"{label} verdicts " + " ".join(
        f"{k} {verdicts[k]}" for k in RANK if verdicts[k]))
    print(f"{label} bodies_recorded "
          f"{sum(r['rigid_body'] is not None for r in rows)} "
          f"owners_unrecorded {verdicts['UNRECORDED']}")
    print(f"{label} modifiers " + " ".join(
        f"{k} {mods[k]}" for k in sorted(mods))
        + f" physics_modifiers "
          f"{sum(mods[m] for m in PHYSICS_MODIFIERS)}"
        + f" objects_with_modifiers "
          f"{sum(bool(r['modifiers']) for r in rows)}")
    return rows


def known_bad():
    base = dict(owner="Plant owner", owner_kind="MESH",
                rigid_body=dict(type="ACTIVE", mass=1.0,
                                enabled=True))
    sib = ["Plant owner"]
    def body(**kw):
        b = dict(type="ACTIVE", mass=1.0, enabled=True)
        b.update(kw)
        return dict(rigid_body=b)
    plants = [
        ("clean active", {}, "PASS"),
        ("clean passive", body(type="PASSIVE"), "PASS"),
        ("mass at floor", body(mass=0.001), "PASS"),
        ("disabled body", body(enabled=False), "PASS"),
        ("field absent mesh", dict(rigid_body=None),
         "UNRECORDED"),
        ("field absent empty", dict(rigid_body=None,
                                    owner_kind="EMPTY"),
         "UNRECORDED"),
        ("field absent camera", dict(rigid_body=None,
                                     owner_kind="CAMERA"),
         "UNRECORDED"),
        ("duplicate owner record",
         dict(_sib=["Plant owner", "Plant owner"]), "NONFINITE"),
        ("blank owner", dict(owner=""), "NONFINITE"),
        ("whitespace owner", dict(owner="  "), "NONFINITE"),
        ("padded owner", dict(owner=" Plant owner"),
         "NONFINITE"),
        ("body not dict", dict(rigid_body="ACTIVE"),
         "NONFINITE"),
        ("nan mass", body(mass=float("nan")), "NONFINITE"),
        ("inf mass", body(mass=float("inf")), "NONFINITE"),
        ("bool mass", body(mass=True), "NONFINITE"),
        ("string mass", body(mass="1.0"), "NONFINITE"),
        ("none mass", body(mass=None), "NONFINITE"),
        ("enabled int", body(enabled=1), "NONFINITE"),
        ("enabled none", body(enabled=None), "NONFINITE"),
        ("mass below floor", body(mass=0.0005), "FAIL-RANGE"),
        ("mass zero", body(mass=0), "FAIL-RANGE"),
        ("mass negative", body(mass=-1.0), "FAIL-RANGE"),
        ("lowercase type", body(type="active"), "UNKNOWN-TYPE"),
        ("plural type", body(type="ACTIVES"), "UNKNOWN-TYPE"),
        ("joined type", body(type="ACTIVE_PASSIVE"),
         "UNKNOWN-TYPE"),
        ("list type", body(type=["ACTIVE"]), "UNKNOWN-TYPE"),
        ("none type", body(type=None), "UNKNOWN-TYPE"),
        ("plural owner kind", dict(owner_kind="MESHES"),
         "UNKNOWN-OWNER"),
        ("lowercase owner kind", dict(owner_kind="mesh"),
         "UNKNOWN-OWNER"),
        ("joined owner kind", dict(owner_kind="MESH_OBJECT"),
         "UNKNOWN-OWNER"),
        ("unhashable owner kind", dict(owner_kind=["MESH"]),
         "UNKNOWN-OWNER"),
        ("absent on unknown kind", dict(rigid_body=None,
                                        owner_kind="WIDGET"),
         "UNKNOWN-OWNER"),
    ]
    bad = 0
    for label, over, want in plants:
        rec = dict(base, **over)
        got = judge(rec, rec.pop("_sib", sib))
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
    for t in ("rigid_body", "cloth", "soft_body", "fluid",
              "collision", "force_field", "dynamic_paint",
              "physics"):
        print(f"u4 extractor_{t}_reads {src.count(t)}")
    u3 = json.load(open(os.path.join(
        PROJ, "unit3-build/dump/dump-v9.json")))
    run("reference_u3_source", u3)
    with open(os.path.join(OUT, "physics.csv"), "w",
              newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["owner", "owner_kind", "modifiers", "verdict"])
        for r in rows:
            w.writerow([r["owner"], r["owner_kind"],
                        "+".join(r["modifiers"]), r["verdict"]])
    print(f"physics_csv_rows {len(rows)}")


if __name__ == "__main__":
    main()
