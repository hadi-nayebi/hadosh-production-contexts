#!/usr/bin/env python3
"""Unit 4 UV audit (read-only prep).

Rules (section_zero_standards): one production method film-wide;
GEN UV layers are declared by owner and layer name or dropped by
name, never carried silently, and an image-texture consumer with
no declared layer is a defect. Blender API: Mesh.uv_layers is a
collection of MeshUVLoopLayer (name, active, active_render,
active_clone; per-loop uv data aligned with Mesh.loops)
(docs.blender.org API MeshUVLoopLayer and Mesh pages, fetched
Dec 26 2026).

Judge, from the dumps only (no Blender):
- census universe = every object record in dump-v3; one row per
  object. No extractor records uv_layers, active/active_render
  flags or loop UV coordinates (verified: no uv/texcoord key in
  dump/geom/sdna/extras, and dump_build.py never reads uv_layers).
  The only UV trace is the mesh attribute name list: exactly one
  mesh carries a UVMap attribute, the photo surface, and its
  material holds the unit's only ShaderNodeTexImage consumer.
  Live verdicts: RECORDED-ATTR (UV attribute name present,
  consumer present; layer flags and coordinates still
  unrecorded), UNRECORDED (MESH with no UV attribute recorded:
  absence is a verdict by name, never clean, because a source
  layer would be invisible here), PASS-NONE (claimed non-owner:
  UV layers live on Mesh only), UNKNOWN-OWNER otherwise.
  Named unjudged = 0.
- recorded-layer verdicts (plants; GEN check shape): NONFINITE
  (blank/whitespace or duplicate layer name in one owner;
  active/active_render not bool; more than one active or more
  than one active_render among siblings; loop count wrong type
  or negative; coordinate stats wrong type, non-finite, or
  umin > umax / vmin > vmax) / UNKNOWN-OWNER / FAIL-NO-UV
  (image-texture consumer, no layer) / DEAD (recorded layer, no
  consumer naming it) / PASS (recorded layer with a consumer).
- consumers: material node census beside the rows. A consumer
  is a material whose recorded node types include
  ShaderNodeTexImage; the dump records node types only, so a
  UVMap node naming a layer, or a texture coordinate node, is
  invisible here beyond its type string.
- named limits: layer names beyond the attribute list, active /
  active_render / active_clone flags, per-loop coordinates and
  which layer a material samples are absent from every dump
  file, judged on plants only; the GEN check must read them
  from the built scene. Consumer spelling is judged for
  presence/type only, not against a claimed node vocabulary.
  Locked Unit 3 source through the same judge.
Known-bad plants go through classify()+judge() together.
  audit.py --known-bad
  audit.py --u4
"""
import argparse, csv, json, math, os, re
from collections import Counter

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
OUT = os.path.dirname(os.path.abspath(__file__))
OWNER_KINDS = {"MESH"}
NON_OWNER_KINDS = {"CURVE", "SURFACE", "META", "FONT", "ARMATURE",
                   "LATTICE", "EMPTY", "LIGHT", "LIGHT_PROBE",
                   "CAMERA", "SPEAKER", "GREASEPENCIL"}
RANK = ["NONFINITE", "UNKNOWN-OWNER", "FAIL-NO-UV", "DEAD",
        "UNRECORDED", "RECORDED-ATTR", "PASS-NONE", "PASS"]
UV_ATTR = re.compile(r"uv", re.I)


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
    """rec: owner, owner_kind, layer (name, None = no layer
    recorded), attr_only (True = only an attribute name is
    recorded), active, active_render, n_loops, umin, umax, vmin,
    vmax, consumer (material name sampling an image, None =
    none). siblings: list of (name, active, active_render)."""
    cls = classify(rec)
    if cls == "near-miss":
        return "UNKNOWN-OWNER"
    if rec.get("layer") is None:
        if cls == "non-owner":
            return "PASS-NONE"
        if rec.get("consumer") is not None:
            return "FAIL-NO-UV"
        return "UNRECORDED"
    name = rec["layer"]
    if not isinstance(name, str) or not name.strip():
        return "NONFINITE"
    if siblings is not None:
        names = [s[0] for s in siblings]
        if names.count(name) > 1:
            return "NONFINITE"
        if sum(1 for s in siblings if s[1] is True) > 1:
            return "NONFINITE"
        if sum(1 for s in siblings if s[2] is True) > 1:
            return "NONFINITE"
    if rec.get("attr_only"):
        return "RECORDED-ATTR" if rec.get("consumer") else "DEAD"
    if not isinstance(rec.get("active"), bool):
        return "NONFINITE"
    if not isinstance(rec.get("active_render"), bool):
        return "NONFINITE"
    if not _int(rec.get("n_loops")) or rec["n_loops"] < 0:
        return "NONFINITE"
    for lo, hi in (("umin", "umax"), ("vmin", "vmax")):
        if not _num(rec.get(lo)) or not _num(rec.get(hi)):
            return "NONFINITE"
        if rec[lo] > rec[hi]:
            return "NONFINITE"
    consumer = rec.get("consumer")
    if consumer is not None and (not isinstance(consumer, str)
                                  or not consumer.strip()):
        return "NONFINITE"
    if consumer is None:
        return "DEAD"
    return "PASS"


def tex_consumers(dump):
    """Material name -> True when its recorded node types hold an
    image texture node."""
    out = {}
    for name, m in (dump.get("materials") or {}).items():
        types = ((m or {}).get("nodes") or {}).get("types") or []
        out[name] = "ShaderNodeTexImage" in types
    return out


def load_rows(dump):
    consumers = tex_consumers(dump)
    rows = []
    for o in dump["objects"]:
        data = o.get("data") if isinstance(o.get("data"), dict) else {}
        attrs = data.get("attrs") or []
        uv_attrs = [a for a in attrs
                    if isinstance(a, str) and UV_ATTR.search(a)]
        mats = [m for m in (o.get("materials") or [])
                if isinstance(m, str)]
        consumer = next((m for m in mats if consumers.get(m)), None)
        rows.append(dict(owner=o["name"], owner_kind=o.get("type"),
                         layer=uv_attrs[0] if uv_attrs else None,
                         uv_attrs=uv_attrs, attr_only=bool(uv_attrs),
                         attrs=attrs, materials=mats,
                         consumer=consumer))
    return rows


def field_census(*docs):
    """Synonym census: dict keys naming UV data in any dump."""
    claimed, outside = Counter(), Counter()
    pat = re.compile(r"uv_?layer|uv_?map|tex_?coord|loop_?uv|"
                     r"active_?render", re.I)
    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if isinstance(k, str) and pat.search(k):
                    (claimed if k == "uv_layers" else outside)[k] += 1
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
    consumers = tex_consumers(dump)
    print(f"{label} owner_kinds " + " ".join(
        f"{k} {kinds[k]}" for k in sorted(kinds, key=str))
        + f" count_outside {sum(n for k, n in kinds.items() if k not in OWNER_KINDS | NON_OWNER_KINDS)}")
    print(f"{label} field_synonyms claimed_uv_layers {claimed['uv_layers']} "
          f"count_outside {sum(outside.values())} "
          + " ".join(f"{k}:{n}" for k, n in sorted(outside.items())))
    print(f"{label} source {len(rows)} judged {len(rows)} named_unjudged 0 "
          f"difference {len(rows) - len(rows)}")
    print(f"{label} verdicts " + " ".join(
        f"{k} {verdicts[k]}" for k in RANK if verdicts[k]))
    print(f"{label} uv_attr_owners "
          f"{sum(bool(r['uv_attrs']) for r in rows)} "
          f"uv_attrs {sorted({a for r in rows for a in r['uv_attrs']})} "
          f"owners_unrecorded {verdicts['UNRECORDED']} "
          f"non_owners {verdicts['PASS-NONE']}")
    for r in rows:
        if r["uv_attrs"] or r["consumer"]:
            print(f"{label} uv_row owner {r['owner']} kind "
                  f"{r['owner_kind']} uv_attrs {r['uv_attrs']} "
                  f"consumer {r['consumer']} verdict {r['verdict']}")
    print(f"{label} materials {len(consumers)} "
          f"tex_image_materials {sum(consumers.values())} "
          f"objects_with_consumer "
          f"{sum(r['consumer'] is not None for r in rows)}")
    attrs = Counter(tuple(r["attrs"]) for r in rows if r["attrs"])
    print(f"{label} mesh_attr_combos {len(attrs)} "
          + " ".join(f"{'+'.join(k)}:{n}"
                     for k, n in sorted(attrs.items())))
    return rows


def known_bad():
    base = dict(owner="Plant owner", owner_kind="MESH",
                layer="UVMap", attr_only=False, active=True,
                active_render=True, n_loops=4, umin=0.0, umax=1.0,
                vmin=0.0, vmax=1.0, consumer="Photo material")
    sib = [("UVMap", True, True)]
    plants = [
        ("clean consumed", {}, "PASS"),
        ("second layer inactive", dict(layer="UVLight", active=False,
         active_render=False,
         _sib=[("UVMap", True, True), ("UVLight", False, False)]),
         "PASS"),
        ("coords outside unit square", dict(umin=-0.5, umax=1.5),
         "PASS"),
        ("no consumer dead", dict(consumer=None), "DEAD"),
        ("attr only consumed", dict(attr_only=True), "RECORDED-ATTR"),
        ("attr only no consumer", dict(attr_only=True, consumer=None),
         "DEAD"),
        ("layer absent mesh", dict(layer=None, consumer=None),
         "UNRECORDED"),
        ("consumer no layer", dict(layer=None), "FAIL-NO-UV"),
        ("layer absent empty", dict(layer=None, consumer=None,
         owner_kind="EMPTY"), "PASS-NONE"),
        ("layer absent font", dict(layer=None, consumer=None,
         owner_kind="FONT"), "PASS-NONE"),
        ("duplicate layer", dict(
         _sib=[("UVMap", True, True), ("UVMap", False, False)]),
         "NONFINITE"),
        ("blank layer", dict(layer=""), "NONFINITE"),
        ("whitespace layer", dict(layer="  "), "NONFINITE"),
        ("two active", dict(
         _sib=[("UVMap", True, True), ("UVLight", True, False)]),
         "NONFINITE"),
        ("two active render", dict(
         _sib=[("UVMap", True, True), ("UVLight", False, True)]),
         "NONFINITE"),
        ("active int", dict(active=1), "NONFINITE"),
        ("active_render none", dict(active_render=None), "NONFINITE"),
        ("nan umax", dict(umax=float("nan")), "NONFINITE"),
        ("inf vmin", dict(vmin=float("-inf")), "NONFINITE"),
        ("bool coord", dict(umax=True), "NONFINITE"),
        ("string coord", dict(vmin="0"), "NONFINITE"),
        ("umin above umax", dict(umin=0.8, umax=0.2), "NONFINITE"),
        ("vmin above vmax", dict(vmin=0.9, vmax=0.1), "NONFINITE"),
        ("bool n_loops", dict(n_loops=True), "NONFINITE"),
        ("negative n_loops", dict(n_loops=-1), "NONFINITE"),
        ("blank consumer", dict(consumer=""), "NONFINITE"),
        ("list consumer", dict(consumer=["Photo material"]),
         "NONFINITE"),
        ("plural owner kind", dict(owner_kind="MESHES"),
         "UNKNOWN-OWNER"),
        ("lowercase owner kind", dict(owner_kind="mesh"),
         "UNKNOWN-OWNER"),
        ("joined owner kind", dict(owner_kind="MESH_OBJECT"),
         "UNKNOWN-OWNER"),
        ("unhashable owner kind", dict(owner_kind=["MESH"]),
         "UNKNOWN-OWNER"),
        ("layer on unknown kind absent", dict(layer=None,
         consumer=None, owner_kind="GPENCIL"), "UNKNOWN-OWNER"),
    ]
    bad = 0
    for label, over, want in plants:
        rec = dict(base, **over)
        got = judge(rec, rec.pop("_sib", sib))
        ok = got == want
        bad += not ok
        print(f"plant {label} class {classify(rec)} verdict {got} "
              f"want {want} ok {int(ok)}")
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
    print(f"u4 extractor_uv_layers_reads {src.count('uv_layers')}")
    print(f"u4 geom_meshes {len(geom.get('meshes') or {})}")
    u3 = json.load(open(os.path.join(
        PROJ, "unit3-build/dump/dump-v9.json")))
    run("reference_u3_source", u3)
    with open(os.path.join(OUT, "uv-layers.csv"), "w",
              newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["owner", "owner_kind", "uv_attrs", "consumer",
                    "verdict"])
        for r in rows:
            w.writerow([r["owner"], r["owner_kind"],
                        "+".join(r["uv_attrs"]),
                        r["consumer"] or "", r["verdict"]])
    print(f"uv_layers_csv_rows {len(rows)}")


if __name__ == "__main__":
    main()
