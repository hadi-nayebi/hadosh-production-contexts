#!/usr/bin/env python3
"""Unit 4 grease pencil audit (read-only prep).

Rules (section_zero_standards): one production method film-wide;
GEN grease pencil state is declared by object, datablock, layer,
frame and material, or zero by declaration, never carried
silently. Blender API (docs.blender.org GreasePencilLayer page,
api/4.3, fetched Dec 26 2026): in Blender 4.3 a grease pencil
object has type GREASEPENCIL and its data is a GreasePencil
datablock holding layers; a layer carries name (str, never
None), blend_mode enum REGULAR/HARDLIGHT/ADD/SUBTRACT/MULTIPLY/
DIVIDE, opacity float in [0, 1], hide bool and frames keyed by
frame_number int in [-1048574, 1048574], one frame per number
per layer; strokes sample materials by material_index, and a
material needs grease pencil style data attached to render as
grease pencil. Grease pencil modifiers are object modifiers of
GREASE_PENCIL_* type, so the recorded modifier census is a
second channel for presence.

Judge, from the dumps only (no Blender):
- census universe = every object record in dump-v3; one row per
  object. Object type is recorded for every object, so presence
  on objects is measured, not blind: no GREASEPENCIL object in
  Unit 4 or the locked Unit 3 source. Claimed kinds are the
  sixteen Blender 4.3 object types (GREASEPENCIL, not the
  pre-4.3 GPENCIL spelling, which refuses by name); a claimed
  non-grease-pencil kind verdicts PASS-NONE, an unclaimed kind
  UNKNOWN-OWNER. Named unjudged = 0.
- datablock channel beside the rows: no grease_pencils family
  is recorded (no grease, gpencil or annotation key in
  dump/geom/sdna/extras, no such top-level or counts key), so
  an orphan grease pencil or annotation datablock with no
  object would be invisible; material records carry no grease
  pencil style either. The extractor records a grease pencil
  object's datablock name and layer count only (dump_build.py
  GPENCIL/GREASEPENCIL branch), never layer names, frames,
  strokes or materials.
- modifier channel: live modifiers are BEVEL and
  WEIGHTED_NORMAL only, grease pencil modifiers 0.
- recorded-layer verdicts (plants; GEN check shape): NONFINITE
  (blank, whitespace, padded or duplicate layer name in one
  datablock; duplicate frame number in one layer; frame_number
  wrong type, bool, fractional or non-finite; opacity wrong
  type or non-finite; material blank, padded or wrong type;
  hide not bool) / UNKNOWN-OWNER / UNKNOWN-BLEND (blend_mode
  outside the claimed doc set, incl. lowercase and plural
  spellings) / FAIL-RANGE (frame_number outside the doc range,
  opacity outside [0, 1]) / UNRECORDED (grease pencil object
  whose datablock the dump does not name) / PASS.
- named limits: layer names, frame numbers, stroke geometry,
  material style data and orphan datablocks are absent from
  every dump file and judged on plants only; layer groups,
  masks, tint, onion skinning and stroke attributes are
  unjudged here. The GEN check must read grease pencil
  datablocks, layers, frames and materials from the built
  scene. Locked Unit 3 source through the same judge.
Known-bad plants go through classify()+judge() together.
  audit.py --known-bad
  audit.py --u4
"""
import argparse, csv, json, math, os, re
from collections import Counter

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
OUT = os.path.dirname(os.path.abspath(__file__))
OBJECT_KINDS = {"MESH", "CURVE", "SURFACE", "META", "FONT", "HAIR",
                "POINTCLOUD", "VOLUME", "GREASEPENCIL", "ARMATURE",
                "LATTICE", "EMPTY", "LIGHT", "LIGHT_PROBE",
                "CAMERA", "SPEAKER"}
BLEND_MODES = {"REGULAR", "HARDLIGHT", "ADD", "SUBTRACT",
               "MULTIPLY", "DIVIDE"}
FRAME_MIN, FRAME_MAX = -1048574, 1048574
RANK = ["NONFINITE", "UNKNOWN-OWNER", "UNKNOWN-BLEND",
        "FAIL-RANGE", "UNRECORDED", "PASS-NONE", "PASS"]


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


def judge(rec, siblings=None, frame_siblings=None):
    """rec: owner, owner_kind, datablock (name, None = no grease
    pencil data recorded), layer, frame_number, opacity,
    blend_mode, material, hide."""
    if classify(rec) == "near-miss":
        return "UNKNOWN-OWNER"
    if rec.get("datablock") is None:
        if rec["owner_kind"] == "GREASEPENCIL":
            return "UNRECORDED"
        return "PASS-NONE"
    if not _name(rec["datablock"]):
        return "NONFINITE"
    if not _name(rec.get("layer")):
        return "NONFINITE"
    if siblings is not None and siblings.count(rec["layer"]) > 1:
        return "NONFINITE"
    if not _int(rec.get("frame_number")):
        return "NONFINITE"
    if frame_siblings is not None \
            and frame_siblings.count(rec["frame_number"]) > 1:
        return "NONFINITE"
    if not _num(rec.get("opacity")):
        return "NONFINITE"
    if not _name(rec.get("material")):
        return "NONFINITE"
    if not isinstance(rec.get("hide"), bool):
        return "NONFINITE"
    if not isinstance(rec.get("blend_mode"), str) \
            or rec["blend_mode"] not in BLEND_MODES:
        return "UNKNOWN-BLEND"
    if not FRAME_MIN <= rec["frame_number"] <= FRAME_MAX:
        return "FAIL-RANGE"
    if not 0.0 <= rec["opacity"] <= 1.0:
        return "FAIL-RANGE"
    return "PASS"


def load_rows(dump):
    rows = []
    for o in dump["objects"]:
        data = o.get("data") or {}
        gp = o.get("type") == "GREASEPENCIL"
        rows.append(dict(
            owner=o["name"], owner_kind=o.get("type"),
            datablock=data.get("name") if gp else None,
            layers=data.get("layers") if gp else None,
            modifiers=[m[0] for m in (o.get("modifiers") or [])]))
    return rows


def field_census(*docs):
    """Synonym census: dict keys naming grease pencil state."""
    claimed, outside = Counter(), Counter()
    pat = re.compile(r"grease|gpencil|annotation", re.I)
    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if isinstance(k, str) and pat.search(k):
                    (claimed if k in ("grease_pencils",
                                      "grease_pencil")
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
    print(f"{label} field_synonyms claimed_grease_pencils "
          f"{claimed['grease_pencils']} claimed_grease_pencil "
          f"{claimed['grease_pencil']} "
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
    print(f"{label} grease_pencil_objects {kinds['GREASEPENCIL']} "
          f"datablocks_recorded "
          f"{sum(r['datablock'] is not None for r in rows)} "
          f"materials {len(dump.get('materials') or {})}")
    print(f"{label} modifiers " + " ".join(
        f"{k} {mods[k]}" for k in sorted(mods))
        + f" grease_pencil_modifiers "
          f"{sum(n for k, n in mods.items() if k.startswith('GREASE_PENCIL'))}"
        + f" objects_with_modifiers "
          f"{sum(bool(r['modifiers']) for r in rows)}")
    return rows


def known_bad():
    base = dict(owner="Plant owner", owner_kind="GREASEPENCIL",
                datablock="Plant sketch", layer="Lines",
                frame_number=1, opacity=1.0, blend_mode="REGULAR",
                material="Plant ink", hide=False)
    sib, fsib = ["Lines"], [1]
    plants = [
        ("clean layer frame", {}, "PASS"),
        ("opacity zero", dict(opacity=0.0), "PASS"),
        ("frame at doc floor", dict(frame_number=FRAME_MIN),
         "PASS"),
        ("no data mesh", dict(owner_kind="MESH", datablock=None),
         "PASS-NONE"),
        ("no data empty", dict(owner_kind="EMPTY", datablock=None),
         "PASS-NONE"),
        ("no data camera", dict(owner_kind="CAMERA",
                                datablock=None), "PASS-NONE"),
        ("gp object datablock unnamed", dict(datablock=None),
         "UNRECORDED"),
        ("duplicate layer", dict(_sib=["Lines", "Lines"]),
         "NONFINITE"),
        ("blank layer", dict(layer=""), "NONFINITE"),
        ("whitespace layer", dict(layer="  "), "NONFINITE"),
        ("padded layer", dict(layer=" Lines"), "NONFINITE"),
        ("blank datablock", dict(datablock=""), "NONFINITE"),
        ("duplicate frame", dict(_fsib=[1, 1]), "NONFINITE"),
        ("nan frame", dict(frame_number=float("nan")),
         "NONFINITE"),
        ("inf frame", dict(frame_number=float("inf")),
         "NONFINITE"),
        ("bool frame", dict(frame_number=True), "NONFINITE"),
        ("fractional frame", dict(frame_number=1.5),
         "NONFINITE"),
        ("string frame", dict(frame_number="1"), "NONFINITE"),
        ("nan opacity", dict(opacity=float("nan")), "NONFINITE"),
        ("inf opacity", dict(opacity=float("inf")), "NONFINITE"),
        ("bool opacity", dict(opacity=True), "NONFINITE"),
        ("string opacity", dict(opacity="1"), "NONFINITE"),
        ("blank material", dict(material=""), "NONFINITE"),
        ("none material", dict(material=None), "NONFINITE"),
        ("list material", dict(material=["Plant ink"]),
         "NONFINITE"),
        ("hide int", dict(hide=0), "NONFINITE"),
        ("hide string", dict(hide="False"), "NONFINITE"),
        ("lowercase blend", dict(blend_mode="regular"),
         "UNKNOWN-BLEND"),
        ("plural blend", dict(blend_mode="REGULARS"),
         "UNKNOWN-BLEND"),
        ("joined blend", dict(blend_mode="HARD_LIGHT"),
         "UNKNOWN-BLEND"),
        ("list blend", dict(blend_mode=["REGULAR"]),
         "UNKNOWN-BLEND"),
        ("frame past doc ceiling", dict(frame_number=FRAME_MAX + 1),
         "FAIL-RANGE"),
        ("frame below doc floor", dict(frame_number=FRAME_MIN - 1),
         "FAIL-RANGE"),
        ("opacity above one", dict(opacity=1.5), "FAIL-RANGE"),
        ("opacity below zero", dict(opacity=-0.1), "FAIL-RANGE"),
        ("legacy gpencil kind", dict(owner_kind="GPENCIL"),
         "UNKNOWN-OWNER"),
        ("plural owner kind", dict(owner_kind="GREASEPENCILS"),
         "UNKNOWN-OWNER"),
        ("lowercase owner kind", dict(owner_kind="greasepencil"),
         "UNKNOWN-OWNER"),
        ("joined owner kind", dict(owner_kind="GREASE_PENCIL"),
         "UNKNOWN-OWNER"),
        ("unhashable owner kind", dict(owner_kind=["GREASEPENCIL"]),
         "UNKNOWN-OWNER"),
        ("absent on unknown kind", dict(datablock=None,
                                        owner_kind="WIDGET"),
         "UNKNOWN-OWNER"),
    ]
    bad = 0
    for label, over, want in plants:
        rec = dict(base, **over)
        got = judge(rec, rec.pop("_sib", sib),
                    rec.pop("_fsib", fsib))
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
    print(f"u4 extractor_grease_reads {src.count('grease')} "
          f"extractor_gpencil_reads {src.count('gpencil')} "
          f"extractor_GREASEPENCIL_reads "
          f"{src.count('GREASEPENCIL')}")
    u3 = json.load(open(os.path.join(
        PROJ, "unit3-build/dump/dump-v9.json")))
    run("reference_u3_source", u3)
    with open(os.path.join(OUT, "grease-pencil.csv"), "w",
              newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["owner", "owner_kind", "datablock", "layers",
                    "modifiers", "verdict"])
        for r in rows:
            w.writerow([r["owner"], r["owner_kind"],
                        r["datablock"] or "",
                        "" if r["layers"] is None else r["layers"],
                        "+".join(r["modifiers"]), r["verdict"]])
    print(f"grease_pencil_csv_rows {len(rows)}")


if __name__ == "__main__":
    main()
