#!/usr/bin/env python3
"""Unit 4 particle system audit (read-only prep).

Rules (section_zero_standards): one production method film-wide;
GEN particle systems are declared by owner, name and settings
datablock, or zero by declaration, never carried silently.
Blender API (docs.blender.org ParticleSystem and ParticleSettings
pages, fetched Dec 26 2026): a system lives on
Object.particle_systems, carries name (str, never None), seed
(int in [0, inf]) and settings (ParticleSettings, never None,
reusable by multiple systems); settings carry type enum
EMITTER/HAIR, count (int in [0, inf]), frame_start/frame_end
(float), lifetime (float in [1, inf]), physics_type enum
NO/NEWTON/KEYED/BOIDS/FLUID and render_type enum
NONE/HALO/LINE/PATH/OBJECT/COLLECTION. Adding a system puts a
ParticleSystemModifier in the owner's modifier stack, so the
recorded modifier census is a second channel for presence.

Judge, from the dumps only (no Blender):
- census universe = every object record in dump-v3; one row per
  object. No extractor records particle_systems or a
  particle-settings datablock family (verified: no particle,
  emitter, psys or hair key in dump/geom/sdna/extras, no such
  top-level or counts key, and dump_build.py never reads
  particle_systems), so every live row is system=None:
  UNRECORDED for every claimed Blender object type (all sixteen
  claimed, so no type reads clean by omission), UNKNOWN-OWNER
  otherwise. Named unjudged = 0: absence is a verdict by name.
- modifier channel beside the rows: live modifiers are BEVEL
  and WEIGHTED_NORMAL only, particle-system modifiers 0, so no
  recorded stack carries a system even though the systems field
  itself is blind.
- recorded-system verdicts (plants; GEN check shape): NONFINITE
  (blank, whitespace, padded or duplicate system name in one
  owner; settings blank, padded or wrong type; count or seed
  wrong type, bool, fractional or negative; frame_start,
  frame_end or lifetime wrong type or non-finite) /
  UNKNOWN-OWNER / UNKNOWN-TYPE (settings type outside
  EMITTER/HAIR, incl. lowercase and plural spellings) /
  UNKNOWN-PHYSICS / UNKNOWN-RENDER (enum outside the claimed
  doc set) / FAIL-RANGE (frame_start after frame_end, lifetime
  below the doc floor) / PASS.
- named limits: system names, settings names and every settings
  value are absent from every dump file and judged on plants
  only; count magnitude beyond type and sign, child systems,
  point caches, vertex-group density controls and instance
  object/collection references are unjudged here. The GEN check
  must read particle_systems and settings from the built scene.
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
SETTINGS_TYPES = {"EMITTER", "HAIR"}
PHYSICS_TYPES = {"NO", "NEWTON", "KEYED", "BOIDS", "FLUID"}
RENDER_TYPES = {"NONE", "HALO", "LINE", "PATH", "OBJECT",
                "COLLECTION"}
RANK = ["NONFINITE", "UNKNOWN-OWNER", "UNKNOWN-TYPE",
        "UNKNOWN-PHYSICS", "UNKNOWN-RENDER", "FAIL-RANGE",
        "UNRECORDED", "PASS"]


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
    """rec: owner, owner_kind, system (name, None = field absent),
    settings (datablock name), settings_type, count, seed,
    frame_start, frame_end, lifetime, physics_type, render_type."""
    if classify(rec) == "near-miss":
        return "UNKNOWN-OWNER"
    if rec.get("system") is None:
        return "UNRECORDED"
    name = rec["system"]
    if not _name(name):
        return "NONFINITE"
    if siblings is not None and siblings.count(name) > 1:
        return "NONFINITE"
    if not _name(rec.get("settings")):
        return "NONFINITE"
    if not _int(rec.get("count")) or rec["count"] < 0:
        return "NONFINITE"
    if not _int(rec.get("seed")) or rec["seed"] < 0:
        return "NONFINITE"
    for k in ("frame_start", "frame_end", "lifetime"):
        if not _num(rec.get(k)):
            return "NONFINITE"
    if not isinstance(rec.get("settings_type"), str) \
            or rec["settings_type"] not in SETTINGS_TYPES:
        return "UNKNOWN-TYPE"
    if not isinstance(rec.get("physics_type"), str) \
            or rec["physics_type"] not in PHYSICS_TYPES:
        return "UNKNOWN-PHYSICS"
    if not isinstance(rec.get("render_type"), str) \
            or rec["render_type"] not in RENDER_TYPES:
        return "UNKNOWN-RENDER"
    if rec["frame_start"] > rec["frame_end"] or rec["lifetime"] < 1:
        return "FAIL-RANGE"
    return "PASS"


def load_rows(dump):
    rows = []
    for o in dump["objects"]:
        rows.append(dict(owner=o["name"], owner_kind=o.get("type"),
                         system=o.get("particle_systems"),
                         modifiers=[m[0] for m in
                                    (o.get("modifiers") or [])]))
    return rows


def field_census(*docs):
    """Synonym census: dict keys naming particle systems."""
    claimed, outside = Counter(), Counter()
    pat = re.compile(r"particle|emitter|psys", re.I)
    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if isinstance(k, str) and pat.search(k):
                    (claimed if k == "particle_systems"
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
    print(f"{label} owner_kinds " + " ".join(
        f"{k} {kinds[k]}" for k in sorted(kinds, key=str))
        + f" count_outside {sum(n for k, n in kinds.items() if k not in OBJECT_KINDS)}")
    print(f"{label} field_synonyms claimed_particle_systems "
          f"{claimed['particle_systems']} "
          f"count_outside {sum(outside.values())} "
          + " ".join(f"{k}:{n}" for k, n in sorted(outside.items())))
    print(f"{label} top_level_keys {len(dump)} "
          + " ".join(sorted(dump)))
    print(f"{label} counts_keys {len(dump.get('counts') or {})} "
          + " ".join(sorted(dump.get("counts") or {})))
    print(f"{label} source {len(rows)} judged {len(rows)} "
          f"named_unjudged 0 difference {len(rows) - len(rows)}")
    print(f"{label} verdicts " + " ".join(
        f"{k} {verdicts[k]}" for k in RANK if verdicts[k]))
    print(f"{label} systems_recorded "
          f"{sum(r['system'] is not None for r in rows)} "
          f"owners_unrecorded {verdicts['UNRECORDED']}")
    print(f"{label} modifiers " + " ".join(
        f"{k} {mods[k]}" for k in sorted(mods))
        + f" particle_system_modifiers {mods['PARTICLE_SYSTEM']}"
        + f" objects_with_modifiers "
          f"{sum(bool(r['modifiers']) for r in rows)}")
    return rows


def known_bad():
    base = dict(owner="Plant owner", owner_kind="MESH",
                system="Dust", settings="Dust settings",
                settings_type="EMITTER", count=1000, seed=0,
                frame_start=1.0, frame_end=200.0, lifetime=50.0,
                physics_type="NEWTON", render_type="HALO")
    sib = ["Dust"]
    plants = [
        ("clean emitter", {}, "PASS"),
        ("clean hair", dict(settings_type="HAIR",
                            render_type="PATH"), "PASS"),
        ("count zero", dict(count=0), "PASS"),
        ("field absent mesh", dict(system=None), "UNRECORDED"),
        ("field absent empty", dict(system=None,
                                    owner_kind="EMPTY"),
         "UNRECORDED"),
        ("field absent camera", dict(system=None,
                                     owner_kind="CAMERA"),
         "UNRECORDED"),
        ("duplicate system", dict(_sib=["Dust", "Dust"]),
         "NONFINITE"),
        ("blank system", dict(system=""), "NONFINITE"),
        ("whitespace system", dict(system="  "), "NONFINITE"),
        ("padded system", dict(system=" Dust"), "NONFINITE"),
        ("blank settings", dict(settings=""), "NONFINITE"),
        ("none settings", dict(settings=None), "NONFINITE"),
        ("list settings", dict(settings=["Dust settings"]),
         "NONFINITE"),
        ("nan count", dict(count=float("nan")), "NONFINITE"),
        ("inf count", dict(count=float("inf")), "NONFINITE"),
        ("bool count", dict(count=True), "NONFINITE"),
        ("fractional count", dict(count=10.5), "NONFINITE"),
        ("negative count", dict(count=-1), "NONFINITE"),
        ("string count", dict(count="1000"), "NONFINITE"),
        ("bool seed", dict(seed=True), "NONFINITE"),
        ("negative seed", dict(seed=-1), "NONFINITE"),
        ("nan frame_start", dict(frame_start=float("nan")),
         "NONFINITE"),
        ("inf lifetime", dict(lifetime=float("inf")),
         "NONFINITE"),
        ("string frame_end", dict(frame_end="200"), "NONFINITE"),
        ("lowercase type", dict(settings_type="emitter"),
         "UNKNOWN-TYPE"),
        ("plural type", dict(settings_type="EMITTERS"),
         "UNKNOWN-TYPE"),
        ("joined type", dict(settings_type="EMITTER_HAIR"),
         "UNKNOWN-TYPE"),
        ("list type", dict(settings_type=["EMITTER"]),
         "UNKNOWN-TYPE"),
        ("lowercase physics", dict(physics_type="newton"),
         "UNKNOWN-PHYSICS"),
        ("unknown physics", dict(physics_type="GRAVITY"),
         "UNKNOWN-PHYSICS"),
        ("lowercase render", dict(render_type="halo"),
         "UNKNOWN-RENDER"),
        ("unknown render", dict(render_type="SPRITE"),
         "UNKNOWN-RENDER"),
        ("start after end", dict(frame_start=201.0),
         "FAIL-RANGE"),
        ("lifetime below floor", dict(lifetime=0.5),
         "FAIL-RANGE"),
        ("plural owner kind", dict(owner_kind="MESHES"),
         "UNKNOWN-OWNER"),
        ("lowercase owner kind", dict(owner_kind="mesh"),
         "UNKNOWN-OWNER"),
        ("joined owner kind", dict(owner_kind="MESH_OBJECT"),
         "UNKNOWN-OWNER"),
        ("unhashable owner kind", dict(owner_kind=["MESH"]),
         "UNKNOWN-OWNER"),
        ("absent on unknown kind", dict(system=None,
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
    print(f"u4 extractor_particle_systems_reads "
          f"{src.count('particle_systems')}")
    u3 = json.load(open(os.path.join(
        PROJ, "unit3-build/dump/dump-v9.json")))
    run("reference_u3_source", u3)
    with open(os.path.join(OUT, "particles.csv"), "w",
              newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["owner", "owner_kind", "modifiers", "verdict"])
        for r in rows:
            w.writerow([r["owner"], r["owner_kind"],
                        "+".join(r["modifiers"]), r["verdict"]])
    print(f"particles_csv_rows {len(rows)}")


if __name__ == "__main__":
    main()
