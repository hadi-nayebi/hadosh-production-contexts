#!/usr/bin/env python3
"""U4-CUSTOM-PROPS-AUDIT: read-only census of every custom property (ID
property) recorded in the Unit 4 dump vs locked Unit 3 source, same judge.

Extractor (unit1-inventory/inv_method/dump_build.py): scene props
str(v)[:200], object props str(v)[:120], keys starting '_' skipped,
object 'cycles' key skipped; no other owner family recorded. So every
recorded value is a string, long values truncate, array/group contents
collapse to a bpy repr, and props on materials/meshes/collections/world/
actions (and '_'-private and object cycles props) are invisible.
"""
import csv, json, math, os, re, sys
from collections import Counter

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
U4 = os.path.join(PROJ, "unit4-build/dump/dump-v3.json")
U3 = os.path.join(PROJ, "unit3-build/dump/dump-v9.json")
HERE = os.path.dirname(os.path.abspath(__file__))

OWNER_KINDS = {"SCENE", "MESH", "EMPTY", "CURVE", "FONT", "CAMERA", "LIGHT",
               "ARMATURE", "LATTICE", "SURFACE", "META", "GPENCIL", "VOLUME",
               "POINTCLOUD", "SPEAKER", "HAIR"}
TRUNC = {"SCENE": 200}          # object owners truncate at 120
OBJ_TRUNC = 120
INT_RE = re.compile(r"^-?\d+$")
FLOAT_RE = re.compile(r"^-?(\d+\.\d*|\.\d+)([eE][-+]?\d+)?$")
ARRAY_RE = re.compile(r"^<bpy id property array \[(\d+)\]>$")
IDPROP_RE = re.compile(r'^<bpy id prop: owner=".*", name=".*", address=0x[0-9a-f]+>$')


def classify(row):
    """row: dict(owner, owner_kind, key, value). Returns shape class."""
    v = row.get("value")
    if not isinstance(v, str):
        return "NONSTRING"
    if ARRAY_RE.match(v):
        return "ARRAY-REPR"
    if IDPROP_RE.match(v):
        return "IDPROP-REPR"
    if v in ("True", "False"):
        return "BOOL"
    if INT_RE.match(v):
        return "INT"
    if FLOAT_RE.match(v):
        return "FLOAT"
    if v.startswith("{") or v.startswith("["):
        try:
            json.loads(v)
            return "JSON"
        except Exception:
            return "TEXT"
    return "TEXT"


def judge(row, peers=()):
    """Verdict for one (owner, key, value) row; peers = sibling rows of the
    same owner, for the duplicate-key check."""
    kind, key, v = row.get("owner_kind"), row.get("key"), row.get("value")
    if not isinstance(kind, str) or kind not in OWNER_KINDS:
        return "UNKNOWN-OWNER"
    if not isinstance(key, str) or not key.strip():
        return "FAIL-KEY"
    if key.startswith("_") or (kind != "SCENE" and key == "cycles"):
        return "FAIL-UNRECORDED-KEY"   # extractor never records these
    if sum(1 for p in peers if p.get("key") == key) > 1:
        return "DUPLICATE-KEY"
    shape = classify(row)
    if shape == "NONSTRING":
        return "NONFINITE"             # bool/NaN/list/dict/None never recorded
    if len(v) > TRUNC.get(kind, OBJ_TRUNC):
        return "FAIL-TRUNC"
    if shape in ("ARRAY-REPR", "IDPROP-REPR"):
        return "PASS-OPAQUE"           # contents unrecorded, named
    if shape == "FLOAT" and not math.isfinite(float(v)):
        return "NONFINITE"
    return "PASS"


def rows_of(dump):
    rows = []
    sc = dump["scene"]
    for k, v in (sc.get("custom_props") or {}).items():
        rows.append({"owner": sc.get("name"), "owner_kind": "SCENE",
                     "key": k, "value": v})
    for o in dump["objects"]:
        for k, v in (o.get("custom_props") or {}).items():
            rows.append({"owner": o.get("name"), "owner_kind": o.get("type"),
                         "key": k, "value": v})
    return rows


def summary(tag, rows):
    by_owner = {}
    for r in rows:
        by_owner.setdefault((r["owner_kind"], r["owner"]), []).append(r)
    verdicts, shapes, keys = Counter(), Counter(), Counter()
    for r in rows:
        r["shape"] = classify(r)
        r["verdict"] = judge(r, by_owner[(r["owner_kind"], r["owner"])])
        verdicts[r["verdict"]] += 1
        shapes[r["shape"]] += 1
        keys[r["key"]] += 1
    print(f"{tag} source {len(rows)} judged {len(rows)} named_unjudged 0 "
          f"difference 0")
    print(f"{tag} verdicts " + " ".join(f"{k} {verdicts[k]}"
                                        for k in sorted(verdicts)))
    print(f"{tag} shapes " + " ".join(f"{k} {shapes[k]}"
                                      for k in sorted(shapes)))
    print(f"{tag} distinct_keys {len(keys)} distinct_kv "
          f"{len({(r['key'], r['value']) for r in rows})}")
    print(f"{tag} keys " + " ".join(f"{k}={keys[k]}" for k in sorted(keys)))
    return verdicts, shapes, keys


def known_bad():
    base = {"owner": "Plant", "owner_kind": "MESH", "key": "lesson",
            "value": "4"}
    plants = []  # (row, peers, expected)
    def P(**kw):
        r = dict(base); r.update(kw); return r
    plants += [
        (P(value=float("nan")), (), "NONFINITE"),
        (P(value=float("inf")), (), "NONFINITE"),
        (P(value=True), (), "NONFINITE"),          # bool-as-number
        (P(value=4), (), "NONFINITE"),             # int never recorded
        (P(value=0.31), (), "NONFINITE"),
        (P(value=["a", ["b"]]), (), "NONFINITE"),  # nested list
        (P(value={"a": {"b": 1}}), (), "NONFINITE"),  # nested dict
        (P(value=None), (), "NONFINITE"),
        (P(key=""), (), "FAIL-KEY"),
        (P(key="   "), (), "FAIL-KEY"),
        (P(key=None), (), "FAIL-KEY"),
        (P(key=7), (), "FAIL-KEY"),
        (P(), (P(), P()), "DUPLICATE-KEY"),
        (P(owner_kind="MATERIAL"), (), "UNKNOWN-OWNER"),
        (P(owner_kind="mesh"), (), "UNKNOWN-OWNER"),
        (P(owner_kind="Meshes"), (), "UNKNOWN-OWNER"),
        (P(owner_kind=["MESH"]), (), "UNKNOWN-OWNER"),
        (P(owner_kind=None), (), "UNKNOWN-OWNER"),
        (P(key="_private"), (), "FAIL-UNRECORDED-KEY"),
        (P(key="cycles"), (), "FAIL-UNRECORDED-KEY"),
        (P(owner_kind="SCENE", key="cycles",
           value='<bpy id prop: owner="S", name="cycles", address=0xabc123>'),
         (), "PASS-OPAQUE"),
        (P(value="x" * 121), (), "FAIL-TRUNC"),
        (P(owner_kind="SCENE", value="x" * 201), (), "FAIL-TRUNC"),
        (P(owner_kind="SCENE", value="x" * 200), (), "PASS"),
        (P(value="x" * 120), (), "PASS"),
        (P(value="<bpy id property array [4]>"), (), "PASS-OPAQUE"),
        (P(value="<bpy id property array [x]>"), (), "PASS"),  # text, not array
        (P(value="True"), (), "PASS"),
        (P(value="-3"), (), "PASS"),
        (P(value="0.31"), (), "PASS"),
        (P(value='{"a": 1}'), (), "PASS"),
        (P(value="plain note"), (), "PASS"),
        (P(key="front plane", value="Local Y -0.015"), (), "PASS"),
    ]
    bad = 0
    for row, peers, want in plants:
        got = judge(row, peers)
        if got != want:
            bad += 1
            print("PLANT FAIL", row, "want", want, "got", got)
    print(f"KNOWN-BAD {'PASS' if bad == 0 else 'FAIL'} plants {len(plants)} "
          f"bad {bad} NONFINITE FAIL-KEY DUPLICATE-KEY UNKNOWN-OWNER "
          f"FAIL-UNRECORDED-KEY FAIL-TRUNC PASS-OPAQUE PASS")
    # reference: locked Unit 3 source through the same judge
    u3 = json.load(open(U3))
    rows = rows_of(u3)
    summary("reference_u3_source", rows)
    print("reference objects", len(u3["objects"]), "owners",
          sum(1 for o in u3["objects"] if o.get("custom_props")),
          "scene_props", len(u3["scene"].get("custom_props") or {}))
    return bad


def run_u4():
    d = json.load(open(U4))
    rows = rows_of(d)
    verdicts, shapes, keys = summary("u4", rows)
    objs = d["objects"]
    owners = [o for o in objs if o.get("custom_props")]
    print("objects", len(objs), "owners_with_props", len(owners),
          "owners_empty", len(objs) - len(owners),
          "scene_props", len(d["scene"].get("custom_props") or {}))
    print("owner_kinds " + " ".join(
        f"{k}={n}" for k, n in sorted(Counter(o["type"] for o in owners).items())))
    print("object_types " + " ".join(
        f"{k}={n}" for k, n in sorted(Counter(o["type"] for o in objs).items())))
    print("max_value_len", max(len(r["value"]) for r in rows),
          "trunc_obj", OBJ_TRUNC, "trunc_scene", TRUNC["SCENE"])
    print("lesson_values " + " ".join(
        f"{v}={n}" for v, n in sorted(Counter(
            r["value"] for r in rows if r["key"] == "lesson").items())))
    # synonym census: key spellings outside the claimed live key set
    claimed = set(keys)
    variants = {"lessons", "Lesson", "lesson_id", "lesson-id", "unit_id",
                "backgrounds", "is_background", "arrow-upgraded",
                "arrival-frame", "photo-surface", "cue_text"}
    outside = [k for k in keys if k in variants]
    print("synonym_keys", len(variants), "count_outside", len(outside), outside)
    kinds_out = [r["owner_kind"] for r in rows
                 if r["owner_kind"] not in OWNER_KINDS]
    print("owner_kinds_outside", len(kinds_out))
    # sections the extractor records no custom_props for
    for sec in ("materials", "collections", "world", "actions", "images",
                "fonts", "texts", "node_groups", "libraries"):
        n = json.dumps(d.get(sec)).count('"custom_props"')
        print("section_custom_props", sec, n)
    opaque = [r for r in rows if r["verdict"] == "PASS-OPAQUE"]
    print("opaque_rows", len(opaque),
          "opaque_keys", sorted({r["key"] for r in opaque}))
    with open(os.path.join(HERE, "props.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["owner", "owner_kind", "key", "value", "shape", "verdict"])
        for r in sorted(rows, key=lambda r: (r["owner_kind"], r["owner"],
                                             r["key"])):
            w.writerow([r["owner"], r["owner_kind"], r["key"], r["value"],
                        r["shape"], r["verdict"]])
    print("props_csv_rows", len(rows))


if __name__ == "__main__":
    if "--known-bad" in sys.argv:
        sys.exit(1 if known_bad() else 0)
    run_u4()
