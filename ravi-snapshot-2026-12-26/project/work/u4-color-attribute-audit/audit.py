#!/usr/bin/env python3
"""Unit 4 color attribute audit (read-only prep).

Rules (section_zero_standards): one production method film-wide;
GEN color attributes are declared by owner and name or dropped by
name, never carried silently, and a color attribute no material
consumer names is dead state. Blender API: Mesh.color_attributes
(also Curves/PointCloud) holds Attribute records (name, domain,
data_type); color data types are FLOAT_COLOR and BYTE_COLOR on
POINT or CORNER domain, with AttributeGroup.active_color and
render_color naming the active/render attribute; a material shows
it through a ShaderNodeAttribute (or legacy ShaderNodeVertexColor)
node (docs.blender.org API Attribute page, fetched Dec 26 2026).

Judge, from the dumps only (no Blender):
- census universe = every object record in dump-v3; one row per
  object. The only attribute trace is the mesh attribute NAME
  list (extractor records [a.name for a in d.attributes if not
  dot-prefixed]): no domain, data_type, active_color,
  render_color or per-element values anywhere, and
  dump_build.py never reads color_attributes. Live mesh attr
  names are exactly position/sharp_face/material_index/UVMap, so
  no extra attribute name is recorded, but a color attribute's
  type/domain/active/render state would be invisible here even
  under a recorded name. Live verdicts: UNRECORDED (claimed
  owner MESH/CURVES/POINTCLOUD: absence is a verdict by name,
  never clean), PASS-NONE (claimed non-owner), UNKNOWN-OWNER
  otherwise (GREASEPENCIL/GPENCIL unclaimed: grease pencil carries
  its own vertex colour, fail closed). Named unjudged = 0.
- recorded-attribute verdicts (plants; GEN check shape):
  NONFINITE (blank/whitespace/padded or duplicate name in one
  owner; active/render not bool; more than one active or render
  among siblings; element count wrong type or negative; colour
  stats wrong type, non-finite, or cmin > cmax; consumer blank
  or wrong type) / UNKNOWN-OWNER / UNKNOWN-DOMAIN (domain
  spelling outside the claimed attribute-domain set) /
  FAIL-DOMAIN (claimed domain a colour attribute cannot use:
  EDGE/FACE/CURVE/INSTANCE) / UNKNOWN-TYPE (data_type spelling
  outside the claimed attribute-type set) / FAIL-TYPE (claimed
  non-colour type) / FAIL-RANGE (BYTE_COLOR stats outside
  [0, 1]; FLOAT_COLOR may exceed it) / FAIL-NO-COLOR (material
  consumer, no attribute) / DEAD (recorded attribute, no
  consumer naming it) / PASS (recorded attribute with consumer).
- consumers: material node census beside the rows. A consumer is
  a material whose recorded node types include
  ShaderNodeAttribute or ShaderNodeVertexColor; the extractor
  also records attribute nodes as materials[].attributes, absent
  from every material here. Object colour (object.color) is a
  separate channel, censused beside the rows, never a colour
  attribute.
- named limits: attribute domain/data_type, active_color,
  render_color, per-element values, dot-prefixed attributes and
  which attribute a material samples are absent from every dump
  file, judged on plants only; the GEN check must read them from
  the built scene. Colour-stat magnitude beyond finite/order and
  consumer spelling beyond presence/type are unjudged. Locked
  Unit 3 source through the same judge.
Known-bad plants go through classify()+judge() together.
  audit.py --known-bad
  audit.py --u4
"""
import argparse, csv, json, math, os, re
from collections import Counter

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
OUT = os.path.dirname(os.path.abspath(__file__))
OWNER_KINDS = {"MESH", "CURVES", "POINTCLOUD"}
NON_OWNER_KINDS = {"CURVE", "SURFACE", "META", "FONT", "ARMATURE",
                   "LATTICE", "EMPTY", "LIGHT", "LIGHT_PROBE",
                   "CAMERA", "SPEAKER", "VOLUME"}
DOMAINS = {"POINT", "EDGE", "FACE", "CORNER", "CURVE", "INSTANCE"}
COLOR_DOMAINS = {"POINT", "CORNER"}
DATA_TYPES = {"FLOAT", "INT", "FLOAT_VECTOR", "FLOAT_COLOR",
              "BYTE_COLOR", "STRING", "BOOLEAN", "FLOAT2",
              "INT32_2D", "QUATERNION", "INT8"}
COLOR_TYPES = {"FLOAT_COLOR", "BYTE_COLOR"}
CONSUMER_NODES = {"ShaderNodeAttribute", "ShaderNodeVertexColor"}
RANK = ["NONFINITE", "UNKNOWN-OWNER", "UNKNOWN-DOMAIN",
        "FAIL-DOMAIN", "UNKNOWN-TYPE", "FAIL-TYPE", "FAIL-RANGE",
        "FAIL-NO-COLOR", "DEAD", "UNRECORDED", "PASS-NONE", "PASS"]


def classify(rec):
    kind = rec.get("owner_kind")
    if not isinstance(kind, str):
        return "near-miss"
    if kind in OWNER_KINDS:
        return kind
    if kind in NON_OWNER_KINDS:
        return "non-owner"
    return "near-miss"


def _num(v):
    return (not isinstance(v, bool) and isinstance(v, (int, float))
            and math.isfinite(v))


def _int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def judge(rec, siblings=None):
    """rec: owner, owner_kind, attr (name, None = none recorded),
    domain, data_type, active, render, n_elements, cmin, cmax,
    consumer (material naming it, None = none). siblings: list of
    (name, active, render)."""
    cls = classify(rec)
    if cls == "near-miss":
        return "UNKNOWN-OWNER"
    if rec.get("attr") is None:
        if cls == "non-owner":
            return "PASS-NONE"
        if rec.get("consumer") is not None:
            return "FAIL-NO-COLOR"
        return "UNRECORDED"
    name = rec["attr"]
    if not isinstance(name, str) or not name.strip() \
            or name != name.strip():
        return "NONFINITE"
    if siblings is not None:
        names = [s[0] for s in siblings]
        if names.count(name) > 1:
            return "NONFINITE"
        if sum(1 for s in siblings if s[1] is True) > 1:
            return "NONFINITE"
        if sum(1 for s in siblings if s[2] is True) > 1:
            return "NONFINITE"
    domain = rec.get("domain")
    if not isinstance(domain, str) or domain not in DOMAINS:
        return "UNKNOWN-DOMAIN"
    if domain not in COLOR_DOMAINS:
        return "FAIL-DOMAIN"
    dtype = rec.get("data_type")
    if not isinstance(dtype, str) or dtype not in DATA_TYPES:
        return "UNKNOWN-TYPE"
    if dtype not in COLOR_TYPES:
        return "FAIL-TYPE"
    if not isinstance(rec.get("active"), bool):
        return "NONFINITE"
    if not isinstance(rec.get("render"), bool):
        return "NONFINITE"
    if not _int(rec.get("n_elements")) or rec["n_elements"] < 0:
        return "NONFINITE"
    if not _num(rec.get("cmin")) or not _num(rec.get("cmax")):
        return "NONFINITE"
    if rec["cmin"] > rec["cmax"]:
        return "NONFINITE"
    consumer = rec.get("consumer")
    if consumer is not None and (not isinstance(consumer, str)
                                  or not consumer.strip()):
        return "NONFINITE"
    if dtype == "BYTE_COLOR" and (rec["cmin"] < 0.0
                                   or rec["cmax"] > 1.0):
        return "FAIL-RANGE"
    if consumer is None:
        return "DEAD"
    return "PASS"


def load_rows(dump):
    rows = []
    for o in dump["objects"]:
        data = o.get("data") if isinstance(o.get("data"), dict) else {}
        rows.append(dict(owner=o["name"], owner_kind=o.get("type"),
                         attr=o.get("color_attributes"),
                         attrs=data.get("attrs") or [],
                         object_color=o.get("color")))
    return rows


def field_census(*docs):
    """Synonym census: dict keys naming colour attributes."""
    claimed, outside = Counter(), Counter()
    pat = re.compile(r"color_?attribute|vertex_?colou?r|active_?colou?r"
                     r"|render_?colou?r|byte_?colou?r|float_?colou?r",
                     re.I)
    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if isinstance(k, str) and pat.search(k):
                    (claimed if k == "color_attributes"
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
    claimed, outside = field_census(dump, *extra_docs)
    attr_names = Counter(a for r in rows for a in r["attrs"])
    combos = Counter(tuple(r["attrs"]) for r in rows if r["attrs"])
    mats = dump["materials"]
    node_types = Counter(t for m in mats.values()
                         for t in m["nodes"]["types"])
    consumers = sum(1 for m in mats.values()
                    if CONSUMER_NODES & set(m["nodes"]["types"]))
    attr_key_mats = sum(1 for m in mats.values() if "attributes" in m)
    obj_colours = Counter(tuple(r["object_color"])
                          if isinstance(r["object_color"], list)
                          else r["object_color"] for r in rows)
    print(f"{label} owner_kinds " + " ".join(
        f"{k} {kinds[k]}" for k in sorted(kinds, key=str))
        + f" count_outside {sum(n for k, n in kinds.items() if k not in OWNER_KINDS | NON_OWNER_KINDS)}")
    print(f"{label} field_synonyms claimed_color_attributes {claimed['color_attributes']} "
          f"count_outside {sum(outside.values())} "
          + " ".join(f"{k}:{n}" for k, n in sorted(outside.items())))
    print(f"{label} source {len(rows)} judged {len(rows)} named_unjudged 0 "
          f"difference {len(rows) - len(rows)}")
    print(f"{label} verdicts " + " ".join(f"{k} {verdicts[k]}" for k in RANK if verdicts[k]))
    print(f"{label} color_attrs_recorded {sum(r['attr'] is not None for r in rows)} "
          f"owners_unrecorded {verdicts['UNRECORDED']} "
          f"non_owners {verdicts['PASS-NONE']}")
    print(f"{label} mesh_attr_names " + " ".join(
        f"{k}:{attr_names[k]}" for k in sorted(attr_names))
        + f" mesh_attr_combos {len(combos)} "
        + " ".join(f"{'+'.join(k)}:{n}" for k, n in sorted(combos.items())))
    print(f"{label} materials {len(mats)} consumer_materials {consumers} "
          f"attribute_node_materials {node_types['ShaderNodeAttribute']} "
          f"vertex_color_node_materials {node_types['ShaderNodeVertexColor']} "
          f"materials_with_attributes_key {attr_key_mats}")
    print(f"{label} object_colour_distinct {len(obj_colours)} "
          + " ".join(f"{k}:{n}" for k, n in sorted(obj_colours.items(), key=str)))
    return rows


def known_bad():
    base = dict(owner="Plant owner", owner_kind="MESH", attr="Tint",
                domain="CORNER", data_type="FLOAT_COLOR",
                active=True, render=True, n_elements=120,
                cmin=0.0, cmax=1.0, consumer="Plant material")
    sib = [("Tint", True, True)]
    plants = [
        ("clean consumed", {}, "PASS"),
        ("byte point", dict(domain="POINT", data_type="BYTE_COLOR"),
         "PASS"),
        ("float above one", dict(cmax=2.5), "PASS"),
        ("no consumer dead", dict(consumer=None), "DEAD"),
        ("consumer no attr", dict(attr=None), "FAIL-NO-COLOR"),
        ("attr absent mesh", dict(attr=None, consumer=None),
         "UNRECORDED"),
        ("attr absent empty", dict(attr=None, consumer=None,
                                   owner_kind="EMPTY"), "PASS-NONE"),
        ("attr absent font", dict(attr=None, consumer=None,
                                  owner_kind="FONT"), "PASS-NONE"),
        ("duplicate attr", dict(_sib=[("Tint", True, True),
                                      ("Tint", False, False)]),
         "NONFINITE"),
        ("two active", dict(_sib=[("Tint", True, True),
                                  ("Shade", True, False)]),
         "NONFINITE"),
        ("two render", dict(_sib=[("Tint", True, True),
                                  ("Shade", False, True)]),
         "NONFINITE"),
        ("blank attr", dict(attr=""), "NONFINITE"),
        ("whitespace attr", dict(attr="  "), "NONFINITE"),
        ("padded attr", dict(attr=" Tint"), "NONFINITE"),
        ("nan cmax", dict(cmax=float("nan")), "NONFINITE"),
        ("inf cmin", dict(cmin=float("-inf")), "NONFINITE"),
        ("bool stat", dict(cmax=True), "NONFINITE"),
        ("string stat", dict(cmin="0"), "NONFINITE"),
        ("cmin above cmax", dict(cmin=0.8, cmax=0.2), "NONFINITE"),
        ("byte above one", dict(data_type="BYTE_COLOR", cmax=1.5),
         "FAIL-RANGE"),
        ("byte below zero", dict(data_type="BYTE_COLOR", cmin=-0.1),
         "FAIL-RANGE"),
        ("edge domain", dict(domain="EDGE"), "FAIL-DOMAIN"),
        ("face domain", dict(domain="FACE"), "FAIL-DOMAIN"),
        ("lowercase domain", dict(domain="corner"), "UNKNOWN-DOMAIN"),
        ("joined domain", dict(domain="FACE_CORNER"), "UNKNOWN-DOMAIN"),
        ("list domain", dict(domain=["CORNER"]), "UNKNOWN-DOMAIN"),
        ("float type", dict(data_type="FLOAT"), "FAIL-TYPE"),
        ("float2 type", dict(data_type="FLOAT2"), "FAIL-TYPE"),
        ("lowercase type", dict(data_type="float_color"),
         "UNKNOWN-TYPE"),
        ("joined type", dict(data_type="COLOR_FLOAT"), "UNKNOWN-TYPE"),
        ("active int", dict(active=1), "NONFINITE"),
        ("render int", dict(render=0), "NONFINITE"),
        ("bool n_elements", dict(n_elements=True), "NONFINITE"),
        ("negative n_elements", dict(n_elements=-1), "NONFINITE"),
        ("blank consumer", dict(consumer=""), "NONFINITE"),
        ("list consumer", dict(consumer=["Plant material"]),
         "NONFINITE"),
        ("plural owner kind", dict(owner_kind="MESHES"),
         "UNKNOWN-OWNER"),
        ("lowercase owner kind", dict(owner_kind="mesh"),
         "UNKNOWN-OWNER"),
        ("joined owner kind", dict(owner_kind="MESH_OBJECT"),
         "UNKNOWN-OWNER"),
        ("unhashable owner kind", dict(owner_kind=["MESH"]),
         "UNKNOWN-OWNER"),
        ("greasepencil unclaimed", dict(attr=None, consumer=None,
                                        owner_kind="GREASEPENCIL"),
         "UNKNOWN-OWNER"),
    ]
    bad = 0
    for label, over, want in plants:
        rec = dict(base, **over)
        got = judge(rec, rec.pop("_sib", sib))
        ok = got == want
        bad += not ok
        print(f"plant {label} class {classify(rec)} verdict {got} want {want} ok {int(ok)}")
    print(f"KNOWN-BAD {'PASS' if bad == 0 else 'FAIL'} plants {len(plants)} bad {bad}")
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--known-bad", action="store_true")
    ap.add_argument("--u4", action="store_true")
    a = ap.parse_args()
    if a.known_bad:
        raise SystemExit(1 if known_bad() else 0)
    dump = json.load(open(os.path.join(PROJ, "unit4-build/dump/dump-v3.json")))
    geom = json.load(open(os.path.join(PROJ, "unit4-build/dump/geom-v3.json")))
    sdna = json.load(open(os.path.join(PROJ, "unit4-build/dump/sdna-v3.json")))
    extras = json.load(open(os.path.join(PROJ, "unit4-build/dump/extras-v3.json")))
    rows = run("u4", dump, (geom, sdna, extras))
    src = open(os.path.join(
        PROJ, "unit1-inventory/inv_method/dump_build.py")).read()
    print(f"u4 extractor_color_attributes_reads {src.count('color_attributes')} "
          f"extractor_active_color_reads {src.count('active_color')} "
          f"extractor_render_color_reads {src.count('render_color')}")
    u3 = json.load(open(os.path.join(PROJ, "unit3-build/dump/dump-v9.json")))
    run("reference_u3_source", u3)
    with open(os.path.join(OUT, "color-attributes.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["owner", "owner_kind", "attrs", "verdict"])
        for r in rows:
            w.writerow([r["owner"], r["owner_kind"],
                        "+".join(r["attrs"]), r["verdict"]])
    print(f"color_attributes_csv_rows {len(rows)}")


if __name__ == "__main__":
    main()
