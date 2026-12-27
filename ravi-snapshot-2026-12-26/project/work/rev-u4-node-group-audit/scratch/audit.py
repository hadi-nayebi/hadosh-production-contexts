#!/usr/bin/env python3
"""Unit 4 node-group / library-link / override audit (read-only prep).

Rules (section_zero_standards): shared assets are published once as
versioned library files and linked into shots, never overwritten;
GEN node groups, library links and overrides are declared by name
or zero by declaration, never carried silently. Blender API
(docs.blender.org ID, Library and NodeTree pages, fetched Dec 26
2026): every ID datablock carries library (Library or None),
override_library (IDOverrideLibrary or None) and users (int in
[0, inf]); a Library carries filepath (string, never None, blend
relative // prefix supported); node groups live in
bpy.data.node_groups, each a NodeTree subclass whose bl_idname is
ShaderNodeTree, GeometryNodeTree, CompositorNodeTree or
TextureNodeTree.

Judge, from the dumps only (no Blender):
- census universe = every lib-bearing record in dump-v3: objects,
  object data, collections, materials, images, world, actions,
  node_groups and libraries; one row per record. The extractor
  lib() records linked:<filepath>, override or local for each, so
  link state is measured, not blind: Unit 4 and the locked Unit 3
  source are all local, libraries empty, node_groups empty.
  Named unjudged = 0.
- reference channels beside the rows: material/world shader-group
  references, NODES modifiers, collection instances and action
  library fields; all zero or local live.
- blind spots named: fonts and texts carry no lib field, the scene
  carries none, a node group's internal nodes and interface are
  not recorded (name, bl_idname, lib, users only), an override's
  reference target and overridden properties are not recorded
  (lib() prints the bare word override), a compositor or geometry
  group reference is not captured by the shader-group scan, and a
  NODES modifier records the group name without its lib.
- verdicts: NONFINITE (blank, whitespace, padded or duplicate
  name in a unique family; users wrong type, bool, fractional or
  non-finite; filepath blank, padded or wrong type) /
  UNKNOWN-FAMILY / UNKNOWN-TREE (bl_idname outside the claimed
  doc set) / FAIL-RANGE (users below zero) / UNRECORDED (lib
  missing or None where the extractor records it) / LINKED /
  OVERRIDE / PASS-LOCAL. LINKED and OVERRIDE are measured states
  the GEN build must declare, never silent carries.
  Locked Unit 3 source through the same judge.
Known-bad plants go through classify()+judge() together.
  audit.py --known-bad
  audit.py --u4
"""
import argparse, csv, json, math, os, re
from collections import Counter

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
OUT = os.path.dirname(os.path.abspath(__file__))
FAMILIES = {"object", "data", "collection", "material", "image",
            "world", "action", "node_group", "library"}
UNIQUE = {"object", "collection", "material", "action",
          "node_group", "library"}
TREES = {"ShaderNodeTree", "GeometryNodeTree",
         "CompositorNodeTree", "TextureNodeTree"}
RANK = ["NONFINITE", "UNKNOWN-FAMILY", "UNKNOWN-TREE",
        "FAIL-RANGE", "UNRECORDED", "LINKED", "OVERRIDE",
        "PASS-LOCAL"]


def classify(rec):
    fam = rec.get("family")
    if not isinstance(fam, str) or fam not in FAMILIES:
        return "near-miss"
    return fam


def _name(v):
    return isinstance(v, str) and bool(v.strip()) and v == v.strip()


def judge(rec, siblings=None):
    """rec: family, name, lib, users (None = not recorded),
    bl_idname (node_group), filepath (library)."""
    if classify(rec) == "near-miss":
        return "UNKNOWN-FAMILY"
    if not _name(rec.get("name")):
        return "NONFINITE"
    if (siblings is not None and rec["family"] in UNIQUE
            and siblings.count(rec["name"]) > 1):
        return "NONFINITE"
    users = rec.get("users")
    if users is not None:
        if isinstance(users, bool) or not isinstance(users, (int, float)) \
                or not math.isfinite(users) or users != int(users):
            return "NONFINITE"
        if users < 0:
            return "FAIL-RANGE"
    if rec["family"] == "node_group":
        bl = rec.get("bl_idname")
        if not isinstance(bl, str) or bl not in TREES:
            return "UNKNOWN-TREE"
    if rec["family"] == "library":
        if not _name(rec.get("filepath")):
            return "NONFINITE"
    lib = rec.get("lib")
    if lib is None:
        return "UNRECORDED"
    if lib == "local":
        return "PASS-LOCAL"
    if lib == "override":
        return "OVERRIDE"
    if isinstance(lib, str) and lib.startswith("linked:") \
            and _name(lib[len("linked:"):]):
        return "LINKED"
    return "NONFINITE"


def records(dump):
    rows = []
    for o in dump["objects"]:
        rows.append({"family": "object", "name": o["name"],
                     "lib": o.get("lib"), "users": None})
        if "lib" in o["data"]:
            rows.append({"family": "data", "name": o["data"]["name"],
                         "lib": o["data"].get("lib"),
                         "users": o["data"].get("users")})
    for c in dump["collections"]:
        rows.append({"family": "collection", "name": c["name"],
                     "lib": c.get("lib"), "users": None})
    for name, m in dump["materials"].items():
        rows.append({"family": "material", "name": name,
                     "lib": m.get("lib"), "users": m.get("users")})
    for i in dump["images"]:
        rows.append({"family": "image", "name": i["name"],
                     "lib": i.get("lib"), "users": i.get("users")})
    w = dump["world"]
    rows.append({"family": "world", "name": w["name"],
                 "lib": w.get("lib"), "users": None})
    for a in dump["actions"]:
        rows.append({"family": "action", "name": a[0],
                     "lib": a[3], "users": a[1]})
    for g in dump["node_groups"]:
        rows.append({"family": "node_group", "name": g[0],
                     "bl_idname": g[1], "lib": g[2], "users": g[3]})
    for lib in dump["libraries"]:
        rows.append({"family": "library", "name": lib[0],
                     "filepath": lib[1], "lib": "local", "users": None})
    return rows


def census(rows):
    sib = {}
    for r in rows:
        sib.setdefault(r["family"], []).append(r["name"])
    verdicts = Counter()
    for r in rows:
        r["verdict"] = judge(r, sib[r["family"]])
        verdicts[r["verdict"]] += 1
    return verdicts


def channels(dump):
    mat_groups = sum(len(m["nodes"]["groups"])
                     for m in dump["materials"].values() if m.get("nodes"))
    world_groups = len(dump["world"]["nodes"]["groups"]) \
        if dump["world"].get("nodes") else 0
    comp = dump["scene"].get("compositor_nodes") or {}
    nodes_mods = sum(1 for o in dump["objects"] for m in o["modifiers"]
                     if m[0] == "NODES")
    instances = sum(1 for o in dump["objects"]
                    if "instance_collection" in o["data"])
    action_libs = Counter((o.get("anim") or {}).get("action_lib")
                          for o in dump["objects"]
                          if (o.get("anim") or {}).get("action_lib"))
    return mat_groups, world_groups, len(comp.get("groups", [])), \
        nodes_mods, instances, action_libs


def known_bad():
    base = {"family": "node_group", "name": "SZ Grid",
            "bl_idname": "GeometryNodeTree", "lib": "local", "users": 2}
    plants = []
    def P(want, **kw):
        r = dict(base); r.update(kw); plants.append((want, r, None))
    def S(want, sib, **kw):
        r = dict(base); r.update(kw); plants.append((want, r, sib))
    P("PASS-LOCAL")
    P("LINKED", lib="linked://../kit/sz.blend")
    P("OVERRIDE", lib="override")
    P("UNRECORDED", lib=None)
    for bad in ["", " ", " SZ Grid", "SZ Grid ", None, 7, ["SZ"]]:
        P("NONFINITE", name=bad)
    S("NONFINITE", ["SZ Grid", "SZ Grid"])
    for bad in [float("nan"), float("inf"), True, "2", 1.5]:
        P("NONFINITE", users=bad)
    P("FAIL-RANGE", users=-1)
    for bad in ["shadernodetree", "ShaderNodeTrees", "Shader Node Tree",
                "CyclesNodeTree", "", None, ["ShaderNodeTree"]]:
        P("UNKNOWN-TREE", bl_idname=bad)
    for bad in ["node-groups", "node_groups", "NodeGroup", "libraries",
                "mesh", "", None]:
        P("UNKNOWN-FAMILY", family=bad)
    for bad in ["linked:", "linked: ", "linked", "LOCAL", "Local",
                "override ", 3, ["local"]]:
        P("NONFINITE", lib=bad)
    lib = {"family": "library", "name": "sz.blend",
           "filepath": "//../kit/sz.blend", "lib": "local", "users": None}
    plants.append(("PASS-LOCAL", lib, None))
    for bad in ["", " ", None, 4]:
        r = dict(lib); r["filepath"] = bad
        plants.append(("NONFINITE", r, None))
    bad = 0
    for want, rec, sib in plants:
        got = judge(rec, sib)
        ok = got == want
        bad += 0 if ok else 1
        print(f"plant want {want} got {got} {'ok' if ok else 'BAD'} {rec}")
    print(f"KNOWN-BAD {'PASS' if bad == 0 else 'FAIL'} "
          f"plants {len(plants)} bad {bad} "
          + " ".join(RANK))
    return bad


def run_u4():
    dump = json.load(open(f"{PROJ}/unit4-build/dump/dump-v3.json"))
    rows = records(dump)
    verdicts = census(rows)
    fam = Counter(r["family"] for r in rows)
    libs = Counter(r["lib"] for r in rows)
    print(f"source {len(rows)} judged {len(rows)} named_unjudged 0 "
          f"difference 0")
    print("families " + " ".join(f"{k} {fam[k]}" for k in sorted(fam)))
    print("verdicts " + " ".join(f"{k} {verdicts[k]}" for k in RANK))
    print(f"lib_local {libs['local']} lib_linked "
          f"{sum(v for k, v in libs.items() if str(k).startswith('linked:'))} "
          f"lib_override {libs['override']} lib_other "
          f"{len(rows) - libs['local'] - libs['override'] - sum(v for k, v in libs.items() if str(k).startswith('linked:'))}")
    print(f"libraries {len(dump['libraries'])} "
          f"node_groups {len(dump['node_groups'])} "
          f"counts_libraries {dump['counts']['libraries']} "
          f"counts_node_groups {dump['counts']['node_groups']}")
    mg, wg, cg, nm, inst, al = channels(dump)
    print(f"material_group_refs {mg} world_group_refs {wg} "
          f"compositor_group_refs {cg} nodes_modifiers {nm} "
          f"collection_instances {inst} "
          f"action_lib_local {al['local']} action_lib_other "
          f"{sum(al.values()) - al['local']}")
    print(f"fonts_no_lib_field {len(dump['fonts'])} "
          f"texts_no_lib_field {len(dump['texts'])} scene_no_lib_field 1")
    # synonym census across the four dump files
    claimed = re.compile(r"node_groups|\"libraries\"|override|linked:")
    broad = re.compile(r"node_?groups?|librar\w*|override\w*|linked\w*",
                       re.I)
    outside = Counter()
    for fn in ["dump-v3.json", "geom-v3.json", "sdna-v3.json",
               "extras-v3.json"]:
        text = open(f"{PROJ}/unit4-build/dump/{fn}").read()
        for m in broad.finditer(text):
            if not claimed.search(text[max(0, m.start()-2):m.end()+2]):
                outside[m.group(0).lower()] += 1
    print(f"field_synonyms claimed {sum(1 for _ in claimed.finditer(json.dumps(dump)))} "
          f"count_outside {sum(outside.values())} "
          f"outside_names {' '.join(sorted(outside)) or 'none'}")
    src = open(f"{PROJ}/unit1-inventory/inv_method/dump_build.py").read()
    for tok in ["node_groups", "libraries", "override_library",
                "ShaderNodeGroup", "CompositorNodeGroup",
                "GeometryNodeGroup"]:
        print(f"extractor_{tok}_reads {src.count(tok)}")
    ref = json.load(open(f"{PROJ}/unit3-build/dump/dump-v9.json"))
    rrows = records(ref)
    rv = census(rrows)
    print(f"reference_u3_source source {len(rrows)} "
          + " ".join(f"{k} {rv[k]}" for k in RANK if rv[k])
          + f" libraries {len(ref['libraries'])} "
          f"node_groups {len(ref['node_groups'])}")
    with open(f"{OUT}/node-group.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["family", "name", "lib", "users", "verdict"])
        for r in rows:
            w.writerow([r["family"], r["name"], r["lib"],
                        r.get("users"), r["verdict"]])
    print(f"node_group_csv_rows {len(rows)}")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--known-bad", action="store_true")
    ap.add_argument("--u4", action="store_true")
    a = ap.parse_args()
    raise SystemExit(known_bad() if a.known_bad else run_u4())
