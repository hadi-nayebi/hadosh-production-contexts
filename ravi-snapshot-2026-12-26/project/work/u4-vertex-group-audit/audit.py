#!/usr/bin/env python3
"""Unit 4 vertex group audit (read-only prep).

Rules (section_zero_standards): one production method film-wide;
GEN vertex groups are declared by owner and name or dropped by
name, never carried silently, and a group with no consumer is
dead state. Blender API: VertexGroup (name, index, lock_weight;
weight in [0, 1]) lives on Object.vertex_groups and is consumed
by name, e.g. ArmatureModifier.vertex_group and
BevelModifier.vertex_group (docs.blender.org API VertexGroup page
and general index, fetched Dec 26 2026).

Judge, from the dumps only (no Blender):
- census universe = every object record in dump-v3; one row per
  object. No extractor records vertex groups (verified: no
  vertex/vgroup/defbase/dvert key in dump/geom/sdna/extras, and
  dump_build.py never reads vertex_groups), so every live row is
  group=None: UNRECORDED for a claimed owner kind (MESH, CURVE,
  SURFACE, LATTICE, FONT), PASS-NONE for a claimed non-owner
  (EMPTY, CAMERA, LIGHT, ARMATURE), UNKNOWN-OWNER otherwise.
  Named unjudged = 0: absence is a verdict by name, never clean.
- recorded-group verdicts (plants; GEN check shape): NONFINITE
  (blank/whitespace or duplicate group name in one owner; index
  or n_weighted wrong type or negative; wmin/wmax wrong type,
  non-finite, or wmin > wmax; lock_weight not bool; consumer
  blank or wrong type) / UNKNOWN-OWNER / FAIL-RANGE (weight
  outside [0, 1]) / DEAD (recorded group, no consumer naming
  it) / PASS (recorded group with a consumer).
- consumers: modifier census beside the rows. Live modifiers are
  BEVEL and WEIGHTED_NORMAL only; BevelModifier carries a
  vertex_group name the dump does not record, so a bevel limited
  by a group is invisible here. No ARMATURE object or modifier.
- named limits: group names, indices, lock_weight, per-vertex
  weights and every modifier's vertex_group name are absent from
  every dump file, judged on plants only; the GEN check must
  read them from the built scene. Consumer spelling is judged
  for presence/type only, not against a claimed modifier
  vocabulary. Locked Unit 3 source through the same judge.
Known-bad plants go through classify()+judge() together.
  audit.py --known-bad
  audit.py --u4
"""
import argparse, csv, json, math, os, re
from collections import Counter

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
OUT = os.path.dirname(os.path.abspath(__file__))
OWNER_KINDS = {"MESH", "CURVE", "SURFACE", "LATTICE", "FONT"}
NON_OWNER_KINDS = {"EMPTY", "CAMERA", "LIGHT", "ARMATURE"}
RANK = ["NONFINITE", "UNKNOWN-OWNER", "FAIL-RANGE", "DEAD",
        "UNRECORDED", "PASS-NONE", "PASS"]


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
    """rec: owner, owner_kind, group (name, None = field absent),
    index, n_weighted, wmin, wmax, lock_weight, consumer
    (modifier type naming the group, None = none)."""
    cls = classify(rec)
    if cls == "near-miss":
        return "UNKNOWN-OWNER"
    if rec.get("group") is None:
        return "UNRECORDED" if cls != "non-owner" else "PASS-NONE"
    name = rec["group"]
    if not isinstance(name, str) or not name.strip():
        return "NONFINITE"
    if siblings is not None and siblings.count(name) > 1:
        return "NONFINITE"
    if not _int(rec.get("index")) or rec["index"] < 0:
        return "NONFINITE"
    if not _int(rec.get("n_weighted")) or rec["n_weighted"] < 0:
        return "NONFINITE"
    if not _num(rec.get("wmin")) or not _num(rec.get("wmax")):
        return "NONFINITE"
    if rec["wmin"] > rec["wmax"]:
        return "NONFINITE"
    if not isinstance(rec.get("lock_weight"), bool):
        return "NONFINITE"
    consumer = rec.get("consumer")
    if consumer is not None and (not isinstance(consumer, str)
                                  or not consumer.strip()):
        return "NONFINITE"
    if rec["wmin"] < 0.0 or rec["wmax"] > 1.0:
        return "FAIL-RANGE"
    if consumer is None:
        return "DEAD"
    return "PASS"


def load_rows(dump):
    rows = []
    for o in dump["objects"]:
        rows.append(dict(owner=o["name"], owner_kind=o.get("type"),
                         group=o.get("vertex_groups"),
                         modifiers=[m[0] for m in (o.get("modifiers") or [])]))
    return rows


def field_census(*docs):
    """Synonym census: dict keys naming vertex groups in any dump."""
    claimed, outside = Counter(), Counter()
    pat = re.compile(r"vertex_?group|vgroup|defbase|dvert|deform_?group",
                     re.I)
    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if isinstance(k, str) and pat.search(k):
                    (claimed if k == "vertex_groups" else outside)[k] += 1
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
        + f" count_outside {sum(n for k, n in kinds.items() if k not in OWNER_KINDS | NON_OWNER_KINDS)}")
    print(f"{label} field_synonyms claimed_vertex_groups {claimed['vertex_groups']} "
          f"count_outside {sum(outside.values())} "
          + " ".join(f"{k}:{n}" for k, n in sorted(outside.items())))
    print(f"{label} source {len(rows)} judged {len(rows)} named_unjudged 0 "
          f"difference {len(rows) - len(rows)}")
    print(f"{label} verdicts " + " ".join(f"{k} {verdicts[k]}" for k in RANK if verdicts[k]))
    print(f"{label} groups_recorded {sum(r['group'] is not None for r in rows)} "
          f"owners_unrecorded {verdicts['UNRECORDED']} "
          f"non_owners {verdicts['PASS-NONE']}")
    print(f"{label} modifiers " + " ".join(f"{k} {mods[k]}" for k in sorted(mods))
          + f" armature_modifiers {mods['ARMATURE']} "
          f"objects_with_modifiers {sum(bool(r['modifiers']) for r in rows)}")
    return rows


def known_bad():
    base = dict(owner="Plant owner", owner_kind="MESH", group="Bevel limit",
                index=0, n_weighted=12, wmin=0.0, wmax=1.0,
                lock_weight=False, consumer="BEVEL")
    sib = ["Bevel limit"]
    plants = [
        ("clean consumed", {}, "PASS"),
        ("armature consumed", dict(consumer="ARMATURE"), "PASS"),
        ("curve owner", dict(owner_kind="CURVE"), "PASS"),
        ("weight at bounds", dict(wmin=0.0, wmax=1.0), "PASS"),
        ("no consumer dead", dict(consumer=None), "DEAD"),
        ("field absent owner", dict(group=None), "UNRECORDED"),
        ("field absent empty", dict(group=None, owner_kind="EMPTY"), "PASS-NONE"),
        ("field absent camera", dict(group=None, owner_kind="CAMERA"), "PASS-NONE"),
        ("duplicate group", dict(_sib=["Bevel limit", "Bevel limit"]), "NONFINITE"),
        ("blank group", dict(group=""), "NONFINITE"),
        ("whitespace group", dict(group="  "), "NONFINITE"),
        ("nan wmax", dict(wmax=float("nan")), "NONFINITE"),
        ("inf wmin", dict(wmin=float("-inf")), "NONFINITE"),
        ("bool weight", dict(wmax=True), "NONFINITE"),
        ("string weight", dict(wmin="0"), "NONFINITE"),
        ("wmin above wmax", dict(wmin=0.8, wmax=0.2), "NONFINITE"),
        ("weight above one", dict(wmax=1.5), "FAIL-RANGE"),
        ("weight below zero", dict(wmin=-0.1), "FAIL-RANGE"),
        ("bool n_weighted", dict(n_weighted=True), "NONFINITE"),
        ("negative n_weighted", dict(n_weighted=-1), "NONFINITE"),
        ("fractional index", dict(index=0.5), "NONFINITE"),
        ("lock_weight int", dict(lock_weight=0), "NONFINITE"),
        ("blank consumer", dict(consumer=""), "NONFINITE"),
        ("list consumer", dict(consumer=["BEVEL"]), "NONFINITE"),
        ("plural owner kind", dict(owner_kind="MESHES"), "UNKNOWN-OWNER"),
        ("lowercase owner kind", dict(owner_kind="mesh"), "UNKNOWN-OWNER"),
        ("joined owner kind", dict(owner_kind="MESH_OBJECT"), "UNKNOWN-OWNER"),
        ("unhashable owner kind", dict(owner_kind=["MESH"]), "UNKNOWN-OWNER"),
        ("group on unknown kind absent", dict(group=None, owner_kind="GPENCIL"),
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
    print(f"u4 extractor_vertex_groups_reads {src.count('vertex_groups')}")
    attrs = Counter(tuple(o["data"]["attrs"]) for o in dump["objects"]
                    if isinstance(o.get("data"), dict) and "attrs" in o["data"])
    print(f"u4 mesh_attr_combos {len(attrs)} "
          + " ".join(f"{'+'.join(k)}:{n}" for k, n in sorted(attrs.items())))
    u3 = json.load(open(os.path.join(PROJ, "unit3-build/dump/dump-v9.json")))
    run("reference_u3_source", u3)
    with open(os.path.join(OUT, "vertex-groups.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["owner", "owner_kind", "modifiers", "verdict"])
        for r in rows:
            w.writerow([r["owner"], r["owner_kind"],
                        "+".join(r["modifiers"]), r["verdict"]])
    print(f"vertex_groups_csv_rows {len(rows)}")


if __name__ == "__main__":
    main()
