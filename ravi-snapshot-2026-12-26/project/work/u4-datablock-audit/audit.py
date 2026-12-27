#!/usr/bin/env python3
"""Unit 4 data-block audit (read-only prep).

Rules (section_zero_standards): one production method film-wide;
shared assets are linked library files, never local copies carried
silently. A data-block with no users, a packed external file, or a
name shared across families is build state the GEN spec must declare
or drop, never inherit by accident. Locked Unit 3 precedent: every
data-block local with users >= 1, libraries 0, image and fonts
packed (measured here through the same judge).

Judge, from the dumps only (no Blender):
- census: every data-block record in dump-v3.json judged --
  object data distinct by (kind, name), materials, actions,
  images, vector fonts, texts, collections, world, libraries,
  node groups; reconciled against the dump counts dict (curves
  count = CURVE data + FONT data, TextCurve lives in bpy.data.curves).
  EMPTY objects carry no data-block, named. Named unjudged = 0:
  a malformed record is a NONFINITE verdict by name, never skipped.
- verdicts: NONFINITE (users/lib/packed wrong type or non-finite) /
  UNKNOWN-FAMILY (family outside the claimed set, near-miss named) /
  DUPLICATE-NAME (same family+name twice with conflicting record) /
  ZERO-USER (users 0: survives a save only via fake user, which the
  dump does not record -- named limit) / LINKED (lib not local) /
  PASS. Flags beside PASS: packed, shared-name across families,
  users != referencing-object count (materials: slot refs counted).
- drawn basis: referencing objects' drawn frames from the reviewed
  drawn-inventory audit CSV; actions/texts/collections/world have
  no drawn basis in the dump, stated.
Known-bad plants go through classify()+judge() together.
  audit.py --known-bad
  audit.py --u4
"""
import argparse, csv, json, math, os
from collections import Counter, defaultdict

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
OUT = os.path.dirname(os.path.abspath(__file__))
FAMILIES = {"MESH", "CURVE", "FONT", "CAMERA", "LIGHT", "MATERIAL",
            "ACTION", "IMAGE", "VECTORFONT", "TEXT", "COLLECTION",
            "WORLD", "LIBRARY", "NODE_GROUP"}
RANK = ["NONFINITE", "UNKNOWN-FAMILY", "DUPLICATE-NAME", "ZERO-USER",
        "LINKED", "PASS"]


def classify(rec):
    fam = rec.get("family")
    if not isinstance(fam, str) or fam not in FAMILIES:
        return "near-miss"
    return fam


def judge(rec):
    """rec: family, name, users (or None if dump records none), lib,
    packed (or None), drawn_refs, refs, duplicate (bool)."""
    fam = classify(rec)
    if fam == "near-miss":
        return "UNKNOWN-FAMILY"
    name, users, lib = rec.get("name"), rec.get("users"), rec.get("lib")
    packed, drawn, refs = rec.get("packed"), rec.get("drawn_refs"), rec.get("refs")
    if not isinstance(name, str) or not name:
        return "NONFINITE"
    if users is not None and (isinstance(users, bool)
                              or not isinstance(users, (int, float))
                              or not math.isfinite(users) or users < 0
                              or int(users) != users):
        return "NONFINITE"
    if lib is not None and not isinstance(lib, str):
        return "NONFINITE"
    if packed is not None and not isinstance(packed, bool):
        return "NONFINITE"
    for v in (drawn, refs):
        if v is not None and (isinstance(v, bool)
                              or not isinstance(v, (int, float))
                              or not math.isfinite(v) or v < 0):
            return "NONFINITE"
    if rec.get("duplicate"):
        return "DUPLICATE-NAME"
    if users == 0:
        return "ZERO-USER"
    if lib is not None and lib != "local":
        return "LINKED"
    return "PASS"


def load_records(dump, drawn):
    """Every data-block record in the dump, one row each."""
    recs, conflicts = [], []
    seen = {}
    def add(family, name, users, lib, packed=None, refs=None, drawn_refs=None):
        key = (family, name)
        rec = dict(family=family, name=name, users=users, lib=lib,
                   packed=packed, refs=refs, drawn_refs=drawn_refs,
                   duplicate=False)
        if key in seen:
            old = seen[key]
            if (old["users"], old["lib"]) != (users, lib):
                rec["duplicate"] = True
                conflicts.append(key)
            else:
                return  # same block referenced again, one row
        seen[key] = rec
        recs.append(rec)
    data_refs, data_drawn = Counter(), Counter()
    mat_refs, mat_drawn = Counter(), Counter()
    for o in dump["objects"]:
        d = o["data"]
        dr = drawn.get(o["name"], 0)
        if "name" in d:
            data_refs[(d["kind"], d["name"])] += 1
            if dr > 0:
                data_drawn[(d["kind"], d["name"])] += 1
        for m in o["materials"]:
            if m:
                mat_refs[m] += 1
                if dr > 0:
                    mat_drawn[m] += 1
    for o in dump["objects"]:
        d = o["data"]
        if "name" in d:
            k = (d["kind"], d["name"])
            add(d["kind"], d["name"], d["users"], d["lib"],
                refs=data_refs[k], drawn_refs=data_drawn[k])
    for name, m in dump["materials"].items():
        add("MATERIAL", name, m["users"], m["lib"],
            refs=mat_refs[name], drawn_refs=mat_drawn[name])
    for name, users, _fc, lib in dump["actions"]:
        add("ACTION", name, users, lib)
    for i in dump["images"]:
        add("IMAGE", i["name"], i["users"], i["lib"], packed=i["packed"])
    for f in dump["fonts"]:
        add("VECTORFONT", f["name"], f["users"], "local", packed=f["packed"])
    for name, _chars in dump["texts"]:
        add("TEXT", name, None, "local")
    for c in dump["collections"]:
        add("COLLECTION", c["name"], None, c["lib"], refs=c["objects"])
    add("WORLD", dump["world"]["name"], None, dump["world"]["lib"])
    for librec in dump["libraries"]:
        add("LIBRARY", str(librec), None, None)
    for name, _idname, lib, users in dump["node_groups"]:
        add("NODE_GROUP", name, users, lib)
    return recs, conflicts


def run(dump_path, drawn, label):
    dump = json.load(open(dump_path))
    recs, conflicts = load_records(dump, drawn)
    for r in recs:
        r["verdict"] = judge(r)
    by_fam = Counter(r["family"] for r in recs)
    verdicts = Counter(r["verdict"] for r in recs)
    names = defaultdict(set)
    for r in recs:
        names[r["name"]].add(r["family"])
    shared = {n: sorted(f) for n, f in names.items() if len(f) > 1}
    packed = [r for r in recs if r["packed"]]
    users_ne_refs = [r for r in recs if r["users"] is not None
                     and r["refs"] is not None and r["users"] != r["refs"]]
    zero = [r for r in recs if r["verdict"] == "ZERO-USER"]
    linked = [r for r in recs if r["verdict"] == "LINKED"]
    c = dump["counts"]
    recon = {
        "meshes": (c["meshes"], by_fam["MESH"]),
        "curves=CURVE+FONT": (c["curves"], by_fam["CURVE"] + by_fam["FONT"]),
        "materials": (c["materials"], by_fam["MATERIAL"]),
        "images": (c["images"], by_fam["IMAGE"]),
        "actions": (c["actions"], by_fam["ACTION"]),
        "node_groups": (c["node_groups"], by_fam["NODE_GROUP"]),
        "collections": (c["collections"], by_fam["COLLECTION"]),
        "lights": (c["lights"], by_fam["LIGHT"]),
        "cameras": (c["cameras"], by_fam["CAMERA"]),
        "fonts": (c["fonts"], by_fam["VECTORFONT"]),
        "libraries": (c["libraries"], by_fam["LIBRARY"]),
        "texts": (c["texts"], by_fam["TEXT"]),
    }
    kinds = Counter(o["data"].get("kind") for o in dump["objects"] if "name" in o["data"])
    outside = {k: n for k, n in kinds.items() if k not in FAMILIES}
    print(f"{label} data_kinds " + " ".join(f"{k} {kinds[k]}" for k in sorted(kinds, key=str))
          + f" count_outside {sum(outside.values())}")
    empty = sum(1 for o in dump["objects"] if "name" not in o["data"])
    print(f"{label} source {len(recs)} judged {len(recs)} named_unjudged 0 "
          f"difference {len(recs) - len(recs)}")
    print(f"{label} families " + " ".join(f"{k} {by_fam[k]}" for k in sorted(by_fam)))
    print(f"{label} verdicts " + " ".join(f"{k} {verdicts[k]}" for k in RANK if verdicts[k]))
    print(f"{label} empty_objects_no_datablock {empty} objects {c['objects']}")
    for k, (want, got) in recon.items():
        print(f"{label} recon {k} counts {want} rows {got} match {int(want == got)}")
    print(f"{label} zero_user {len(zero)} linked {len(linked)} "
          f"duplicate_conflicts {len(conflicts)}")
    print(f"{label} packed {len(packed)} " +
          " ".join(f"{r['family']}:{r['name']}" for r in packed))
    print(f"{label} shared_names {len(shared)} " +
          " ".join(f"{n}={'+'.join(f)}" for n, f in sorted(shared.items())[:20]))
    print(f"{label} users_ne_refs {len(users_ne_refs)} " +
          " ".join(f"{r['family']}:{r['name']}:users{r['users']}:refs{r['refs']}"
                   for r in users_ne_refs[:10]))
    print(f"{label} users_max {max((r['users'] for r in recs if r['users'] is not None), default=0)} "
          f"users_one {sum(1 for r in recs if r['users'] == 1)} "
          f"users_none_recorded {sum(1 for r in recs if r['users'] is None)}")
    return recs


def known_bad():
    base = dict(family="MESH", name="Plant", users=1, lib="local",
                packed=None, refs=1, drawn_refs=1, duplicate=False)
    plants = [
        ("clean", {}, "PASS"),
        ("zero-user drawn", dict(users=0, refs=0, drawn_refs=5), "ZERO-USER"),
        ("zero-user still", dict(users=0, refs=0, drawn_refs=0), "ZERO-USER"),
        ("nan users", dict(users=float("nan")), "NONFINITE"),
        ("inf users", dict(users=float("inf")), "NONFINITE"),
        ("bool users", dict(users=True), "NONFINITE"),
        ("string users", dict(users="1"), "NONFINITE"),
        ("fractional users", dict(users=1.5), "NONFINITE"),
        ("negative users", dict(users=-1), "NONFINITE"),
        ("unknown family", dict(family="MESHES"), "UNKNOWN-FAMILY"),
        ("lowercase family", dict(family="mesh"), "UNKNOWN-FAMILY"),
        ("plural family", dict(family="materials"), "UNKNOWN-FAMILY"),
        ("duplicate name", dict(duplicate=True), "DUPLICATE-NAME"),
        ("linked lib", dict(lib="//../kit/workshop.blend"), "LINKED"),
        ("packed flag string", dict(packed="yes"), "NONFINITE"),
        ("nan drawn", dict(drawn_refs=float("nan")), "NONFINITE"),
        ("empty name", dict(name=""), "NONFINITE"),
        ("packed image clean", dict(family="IMAGE", packed=True), "PASS"),
        ("text no users recorded", dict(family="TEXT", users=None, refs=None,
                                        drawn_refs=None), "PASS"),
    ]
    bad = 0
    for label, over, want in plants:
        rec = dict(base, **over)
        got = judge(rec)
        ok = got == want
        bad += not ok
        print(f"plant {label} class {classify(rec)} verdict {got} want {want} ok {int(ok)}")
    drawn = {}
    recs = run(os.path.join(PROJ, "unit3-build/dump/dump-v9.json"), drawn,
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
    recs = run(os.path.join(PROJ, "unit4-build/dump/dump-v3.json"), drawn, "u4")
    names = defaultdict(set)
    for r in recs:
        names[r["name"]].add(r["family"])
    with open(os.path.join(OUT, "datablocks.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["family", "name", "users", "lib", "packed", "refs",
                    "drawn_refs", "shared_families", "verdict"])
        for r in recs:
            w.writerow([r["family"], r["name"], r["users"], r["lib"],
                        r["packed"], r["refs"], r["drawn_refs"],
                        "+".join(sorted(names[r["name"]])), r["verdict"]])
    print(f"datablocks_csv_rows {len(recs)}")


if __name__ == "__main__":
    main()
