#!/usr/bin/env python3
"""Unit 4 volume audit (read-only prep).

Rules (section_zero_standards): one production method film-wide;
GEN volume, pointcloud, curves and light-probe state is declared
by object, datablock and settings, or zero by declaration, never
carried silently. Blender API (docs.blender.org Volume and
LightProbe pages, api/4.3, fetched Dec 26 2026): a VOLUME
object's data is a Volume datablock (filepath string never None,
is_sequence bool, sequence_mode enum CLIP/EXTEND/REPEAT/
PING_PONG, frame_start int in [-1048574, 1048574], frame_duration
int in [0, 1048574], velocity_scale float in [0, inf], display
density float, grids collection); POINTCLOUD and CURVES objects
carry PointCloud/Curves datablocks with point/curve counts; a
LIGHT_PROBE object's data is a LightProbe datablock whose type
enum is SPHERE/PLANE/VOLUME with clip_start float in [1e-06, inf]
and influence_distance float in [0, inf]. The four datablock
families live in BlendData.volumes / pointclouds / curves /
lightprobes, so an orphan datablock with no object is possible.

Judge, from the dumps only (no Blender):
- census universe = every object record in dump-v3; one row per
  object. Object type is recorded for every object, so presence
  on objects is measured, not blind: no VOLUME, POINTCLOUD,
  CURVES or LIGHT_PROBE object in Unit 4 or the locked Unit 3
  source. Claimed kinds are the seventeen Blender 4.3 object
  types; a claimed non-target kind verdicts PASS-NONE, an
  unclaimed kind UNKNOWN-OWNER. Named unjudged = 0.
- datablock channel beside the rows: no volumes, pointclouds or
  lightprobes family is recorded (no such key in
  dump/geom/sdna/extras, no such top-level or counts key; the
  counts curves key counts legacy Curve datablocks, the CURVE
  kind, not CURVES), so an orphan datablock of any of the four
  families would be invisible. The extractor has no data_info
  branch for the four kinds (dump_build.py branches MESH, FONT,
  CURVE, CAMERA, LIGHT, GPENCIL/GREASEPENCIL only), so a target
  object would record only datablock name, lib, users and anim,
  never filepath, grids, density, counts or probe settings.
- modifier channel: live modifiers are BEVEL and
  WEIGHTED_NORMAL only; no volume-displace or curves modifier.
- recorded-datablock verdicts (plants; GEN check shape):
  NONFINITE (blank, whitespace, padded or duplicate datablock
  name in one family; density, velocity_scale, clip_start or
  influence wrong type, bool or non-finite; frame_start or
  frame_duration wrong type, bool or fractional; count wrong
  type, bool, fractional or negative; filepath or grid name
  blank, padded or wrong type; is_sequence not bool) /
  UNKNOWN-OWNER / UNKNOWN-MODE (sequence_mode outside the
  claimed doc set) / UNKNOWN-PROBE (probe type outside the
  claimed doc set) / FAIL-RANGE (density, velocity_scale or
  influence below zero, clip_start below the doc floor,
  frame_start or frame_duration outside the doc range) /
  UNRECORDED (target object whose datablock the dump does not
  name) / PASS.
- named limits: filepath, grids, density, point/curve counts,
  probe settings and orphan datablocks are absent from every
  dump file and judged on plants only; volume display/render
  sub-settings, pointcloud and curves attributes and probe
  visibility collections are unjudged here. The GEN check must
  read the four datablock families from the built scene.
  Locked Unit 3 source through the same judge.
Known-bad plants go through classify()+judge() together.
  audit.py --known-bad
  audit.py --u4
"""
import argparse, csv, json, math, os, re
from collections import Counter

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
OUT = os.path.dirname(os.path.abspath(__file__))
OBJECT_KINDS = {"MESH", "CURVE", "SURFACE", "META", "FONT", "CURVES",
                "POINTCLOUD", "VOLUME", "GPENCIL", "GREASEPENCIL", "ARMATURE",
                "LATTICE", "EMPTY", "LIGHT", "LIGHT_PROBE",
                "CAMERA", "SPEAKER"}
TARGET_KINDS = {"VOLUME", "POINTCLOUD", "CURVES", "LIGHT_PROBE"}
SEQUENCE_MODES = {"CLIP", "EXTEND", "REPEAT", "PING_PONG"}
PROBE_TYPES = {"SPHERE", "PLANE", "VOLUME"}
FRAME_MIN, FRAME_MAX = -1048574, 1048574
RANK = ["NONFINITE", "UNKNOWN-OWNER", "UNKNOWN-MODE",
        "UNKNOWN-PROBE", "FAIL-RANGE", "UNRECORDED",
        "PASS-NONE", "PASS"]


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
    """rec: owner, owner_kind, datablock (name, None = no target
    data recorded), density, velocity_scale, sequence_mode,
    frame_start, frame_duration, filepath, grid, is_sequence,
    count, probe_type, clip_start, influence."""
    if classify(rec) == "near-miss":
        return "UNKNOWN-OWNER"
    if rec.get("datablock") is None:
        if rec["owner_kind"] in TARGET_KINDS:
            return "UNRECORDED"
        return "PASS-NONE"
    if not _name(rec["datablock"]):
        return "NONFINITE"
    if siblings is not None and siblings.count(rec["datablock"]) > 1:
        return "NONFINITE"
    kind = rec["owner_kind"]
    if kind == "VOLUME":
        for f in ("density", "velocity_scale"):
            if not _num(rec.get(f)):
                return "NONFINITE"
        for f in ("frame_start", "frame_duration"):
            if not _int(rec.get(f)):
                return "NONFINITE"
        if not _name(rec.get("filepath")) or not _name(rec.get("grid")):
            return "NONFINITE"
        if not isinstance(rec.get("is_sequence"), bool):
            return "NONFINITE"
        if not isinstance(rec.get("sequence_mode"), str) \
                or rec["sequence_mode"] not in SEQUENCE_MODES:
            return "UNKNOWN-MODE"
        if rec["density"] < 0 or rec["velocity_scale"] < 0:
            return "FAIL-RANGE"
        if not FRAME_MIN <= rec["frame_start"] <= FRAME_MAX:
            return "FAIL-RANGE"
        if not 0 <= rec["frame_duration"] <= FRAME_MAX:
            return "FAIL-RANGE"
    elif kind in ("POINTCLOUD", "CURVES"):
        if not _int(rec.get("count")) or rec["count"] < 0:
            return "NONFINITE"
    elif kind == "LIGHT_PROBE":
        for f in ("clip_start", "influence"):
            if not _num(rec.get(f)):
                return "NONFINITE"
        if not isinstance(rec.get("probe_type"), str) \
                or rec["probe_type"] not in PROBE_TYPES:
            return "UNKNOWN-PROBE"
        if rec["clip_start"] < 1e-06 or rec["influence"] < 0:
            return "FAIL-RANGE"
    return "PASS"


def load_rows(dump):
    rows = []
    for o in dump["objects"]:
        data = o.get("data") or {}
        tgt = o.get("type") in TARGET_KINDS
        rows.append(dict(
            owner=o["name"], owner_kind=o.get("type"),
            datablock=data.get("name") if tgt else None,
            modifiers=[m[0] for m in (o.get("modifiers") or [])]))
    return rows


def field_census(*docs):
    """Synonym census: dict keys naming the four families."""
    claimed, outside = Counter(), Counter()
    pat = re.compile(r"volume|pointcloud|point_cloud|lightprobe"
                     r"|light_probe|openvdb|density|grids", re.I)
    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if isinstance(k, str) and pat.search(k):
                    (claimed if k in ("volumes", "pointclouds",
                                      "lightprobes")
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
    print(f"{label} field_synonyms claimed_volumes "
          f"{claimed['volumes']} claimed_pointclouds "
          f"{claimed['pointclouds']} claimed_lightprobes "
          f"{claimed['lightprobes']} "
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
    print(f"{label} target_objects "
          + " ".join(f"{k} {kinds[k]}" for k in sorted(TARGET_KINDS))
          + f" datablocks_recorded "
          f"{sum(r['datablock'] is not None for r in rows)}")
    print(f"{label} modifiers " + " ".join(
        f"{k} {mods[k]}" for k in sorted(mods))
        + f" volume_modifiers "
          f"{sum(n for k, n in mods.items() if 'VOLUME' in k)}"
        + f" objects_with_modifiers "
          f"{sum(bool(r['modifiers']) for r in rows)}")
    return rows


def known_bad():
    base = dict(owner="Plant owner", owner_kind="VOLUME",
                datablock="Plant fog", density=1.0,
                velocity_scale=1.0, sequence_mode="CLIP",
                frame_start=1, frame_duration=0,
                filepath="//fog.vdb", grid="density",
                is_sequence=False, count=0, probe_type="SPHERE",
                clip_start=0.8, influence=2.5)
    sib = ["Plant fog"]
    plants = [
        ("clean volume", {}, "PASS"),
        ("density zero", dict(density=0.0), "PASS"),
        ("frame at doc floor", dict(frame_start=FRAME_MIN),
         "PASS"),
        ("clean pointcloud", dict(owner_kind="POINTCLOUD",
                                  count=10), "PASS"),
        ("clean curves", dict(owner_kind="CURVES", count=3),
         "PASS"),
        ("clean light probe", dict(owner_kind="LIGHT_PROBE"),
         "PASS"),
        ("no data mesh", dict(owner_kind="MESH", datablock=None),
         "PASS-NONE"),
        ("no data empty", dict(owner_kind="EMPTY", datablock=None),
         "PASS-NONE"),
        ("volume datablock unnamed", dict(datablock=None),
         "UNRECORDED"),
        ("probe datablock unnamed", dict(owner_kind="LIGHT_PROBE",
                                         datablock=None),
         "UNRECORDED"),
        ("duplicate datablock", dict(_sib=["Plant fog",
                                           "Plant fog"]),
         "NONFINITE"),
        ("blank datablock", dict(datablock=""), "NONFINITE"),
        ("whitespace datablock", dict(datablock="  "),
         "NONFINITE"),
        ("padded datablock", dict(datablock=" Plant fog"),
         "NONFINITE"),
        ("nan density", dict(density=float("nan")), "NONFINITE"),
        ("inf density", dict(density=float("inf")), "NONFINITE"),
        ("bool density", dict(density=True), "NONFINITE"),
        ("string density", dict(density="1"), "NONFINITE"),
        ("nan velocity scale", dict(velocity_scale=float("nan")),
         "NONFINITE"),
        ("bool frame start", dict(frame_start=True), "NONFINITE"),
        ("fractional frame start", dict(frame_start=1.5),
         "NONFINITE"),
        ("string frame duration", dict(frame_duration="0"),
         "NONFINITE"),
        ("blank filepath", dict(filepath=""), "NONFINITE"),
        ("list filepath", dict(filepath=["//fog.vdb"]),
         "NONFINITE"),
        ("blank grid", dict(grid=""), "NONFINITE"),
        ("is sequence int", dict(is_sequence=0), "NONFINITE"),
        ("negative count", dict(owner_kind="POINTCLOUD",
                                count=-1), "NONFINITE"),
        ("bool count", dict(owner_kind="CURVES", count=True),
         "NONFINITE"),
        ("nan clip start", dict(owner_kind="LIGHT_PROBE",
                                clip_start=float("nan")),
         "NONFINITE"),
        ("string influence", dict(owner_kind="LIGHT_PROBE",
                                  influence="2.5"), "NONFINITE"),
        ("lowercase mode", dict(sequence_mode="clip"),
         "UNKNOWN-MODE"),
        ("plural mode", dict(sequence_mode="CLIPS"),
         "UNKNOWN-MODE"),
        ("joined mode", dict(sequence_mode="PINGPONG"),
         "UNKNOWN-MODE"),
        ("list mode", dict(sequence_mode=["CLIP"]),
         "UNKNOWN-MODE"),
        ("lowercase probe type", dict(owner_kind="LIGHT_PROBE",
                                      probe_type="sphere"),
         "UNKNOWN-PROBE"),
        ("plural probe type", dict(owner_kind="LIGHT_PROBE",
                                   probe_type="SPHERES"),
         "UNKNOWN-PROBE"),
        ("legacy probe type", dict(owner_kind="LIGHT_PROBE",
                                   probe_type="CUBEMAP"),
         "UNKNOWN-PROBE"),
        ("density below zero", dict(density=-0.1), "FAIL-RANGE"),
        ("velocity below zero", dict(velocity_scale=-1.0),
         "FAIL-RANGE"),
        ("frame start past ceiling",
         dict(frame_start=FRAME_MAX + 1), "FAIL-RANGE"),
        ("frame duration below zero", dict(frame_duration=-1),
         "FAIL-RANGE"),
        ("clip start below floor", dict(owner_kind="LIGHT_PROBE",
                                        clip_start=0.0),
         "FAIL-RANGE"),
        ("influence below zero", dict(owner_kind="LIGHT_PROBE",
                                      influence=-1.0),
         "FAIL-RANGE"),
        ("plural owner kind", dict(owner_kind="VOLUMES"),
         "UNKNOWN-OWNER"),
        ("lowercase owner kind", dict(owner_kind="volume"),
         "UNKNOWN-OWNER"),
        ("joined owner kind", dict(owner_kind="LIGHTPROBE"),
         "UNKNOWN-OWNER"),
        ("unhashable owner kind", dict(owner_kind=["VOLUME"]),
         "UNKNOWN-OWNER"),
        ("absent on unknown kind", dict(datablock=None,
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
    print(f"u4 extractor_volume_reads {src.count('volume')} "
          f"extractor_pointcloud_reads {src.count('pointcloud')} "
          f"extractor_lightprobe_reads {src.count('lightprobe')} "
          f"extractor_VOLUME_reads {src.count('VOLUME')}")
    u3 = json.load(open(os.path.join(
        PROJ, "unit3-build/dump/dump-v9.json")))
    run("reference_u3_source", u3)
    with open(os.path.join(OUT, "volume.csv"), "w",
              newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["owner", "owner_kind", "datablock",
                    "modifiers", "verdict"])
        for r in rows:
            w.writerow([r["owner"], r["owner_kind"],
                        r["datablock"] or "",
                        "+".join(r["modifiers"]), r["verdict"]])
    print(f"volume_csv_rows {len(rows)}")


if __name__ == "__main__":
    main()
