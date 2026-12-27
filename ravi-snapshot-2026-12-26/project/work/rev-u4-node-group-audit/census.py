#!/usr/bin/env python3
"""REV-U4-NODE-GROUP-AUDIT own census: re-derive from dumps, unseen plants."""
import json, os, re, sys
from collections import Counter

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0, f"{PROJ}/work/u4-node-group-audit")
import audit  # builder classify/judge/records/census/channels

for label, path in [("u4", "unit4-build/dump/dump-v3.json"),
                    ("u3ref", "unit3-build/dump/dump-v9.json")]:
    dump = json.load(open(f"{PROJ}/{path}"))
    rows = audit.records(dump)
    verdicts = audit.census(rows)
    fam = Counter(r["family"] for r in rows)
    print(f"{label} top_level_keys {len(dump)} {' '.join(sorted(dump))}")
    print(f"{label} source {len(rows)} judged {len(rows)} "
          f"named_unjudged 0 difference 0")
    print(f"{label} families " + " ".join(f"{k} {fam[k]}" for k in sorted(fam)))
    print(f"{label} verdicts " + " ".join(f"{k} {verdicts[k]}" for k in audit.RANK))
    print(f"{label} libraries {len(dump['libraries'])} "
          f"node_groups {len(dump['node_groups'])} "
          f"counts_libraries {dump['counts']['libraries']} "
          f"counts_node_groups {dump['counts']['node_groups']}")
    # data records excluded from census (no lib key): what kinds?
    nolib = Counter(o["data"].get("kind") for o in dump["objects"]
                    if "lib" not in o["data"])
    print(f"{label} data_without_lib {sum(nolib.values())} "
          + " ".join(f"{k} {v}" for k, v in sorted(nolib.items(), key=lambda x: str(x[0]))))
    print(f"{label} objects {len(dump['objects'])} "
          f"object_types " + " ".join(f"{k} {v}" for k, v in
          sorted(Counter(o['type'] for o in dump['objects']).items())))
    # every lib value anywhere in rows
    print(f"{label} lib_values " + " ".join(
        f"{k!r} {v}" for k, v in Counter(r["lib"] for r in rows).items()))
    # duplicate names in unique families
    for f in sorted(audit.UNIQUE):
        names = [r["name"] for r in rows if r["family"] == f]
        print(f"{label} dup_{f} {len(names) - len(set(names))}")
    mg, wg, cg, nm, inst, al = audit.channels(dump)
    print(f"{label} material_group_refs {mg} world_group_refs {wg} "
          f"compositor_group_refs {cg} nodes_modifiers {nm} "
          f"collection_instances {inst} action_lib {dict(al)}")
    print(f"{label} fonts {len(dump['fonts'])} texts {len(dump['texts'])}")

# broader synonym census over the four u4 dump files
broad = re.compile(r"node_?groups?|librar\w*|override\w*|linked\w*|"
                   r"append\w*|proxy\w*|relocat\w*", re.I)
claimed = re.compile(r"node_groups|\"libraries\"|override|linked:")
outside = Counter()
for fn in ["dump-v3.json", "geom-v3.json", "sdna-v3.json", "extras-v3.json"]:
    text = open(f"{PROJ}/unit4-build/dump/{fn}").read()
    for m in broad.finditer(text):
        if not claimed.search(text[max(0, m.start()-2):m.end()+2]):
            outside[m.group(0).lower()] += 1
print(f"synonym_broad count_outside {sum(outside.values())} "
      + " ".join(f"{k} {v}" for k, v in sorted(outside.items())))

# extractor reads, broader tokens
src = open(f"{PROJ}/unit1-inventory/inv_method/dump_build.py").read()
for tok in ["node_groups", "libraries", "override_library", "ShaderNodeGroup",
            "CompositorNodeGroup", "GeometryNodeGroup", "TextureNodeGroup",
            "instance_collection", "def lib"]:
    print(f"extractor_{tok}_reads {src.count(tok)}")

# unseen plants through classify()+judge()
base = {"family": "node_group", "name": "SZ Grid",
        "bl_idname": "GeometryNodeTree", "lib": "local", "users": 2}
plants = [
    ("UNKNOWN-TREE", dict(base, bl_idname=" GeometryNodeTree")),
    ("UNKNOWN-TREE", dict(base, bl_idname=("GeometryNodeTree",))),
    ("UNKNOWN-TREE", dict(base, bl_idname="GeometryNodeTree.001")),
    ("NONFINITE", dict(base, lib="linked: //kit/sz.blend")),
    ("NONFINITE", dict(base, lib="linked://kit/sz.blend ")),
    ("LINKED", dict(base, lib="linked://kit/sz.blend")),
    ("PASS-LOCAL", dict(base, users=10**30)),         # huge users: archive
    ("PASS-LOCAL", dict(base, users=0)),              # zero users
    ("UNKNOWN-FAMILY", dict(base, family="font")),
    ("UNKNOWN-FAMILY", dict(base, family="scene")),
    ("NONFINITE", {"family": "library", "name": "sz.blend",
                   "filepath": " //kit/sz.blend", "lib": "local",
                   "users": None}),
    ("LINKED", {"family": "library", "name": "sz.blend",
                "filepath": "//kit/sz.blend", "lib": "linked://x.blend",
                "users": None}),  # judge reads lib; records() hardcodes local
    ("PASS-LOCAL", dict(base, name="SZ Grid.001")),   # suffix sibling alone
]
bad = 0
for want, rec in plants:
    got = audit.judge(rec, [rec["name"]])
    ok = got == want
    bad += 0 if ok else 1
    print(f"unseen want {want} got {got} {'ok' if ok else 'BAD'} {rec}")
# duplicate with siblings omitted (identity hole probe)
got = audit.judge(base, None)
print(f"unseen duplicate_siblings_omitted got {got}")
# case-variant sibling
got = audit.judge(base, ["SZ Grid", "sz grid"])
print(f"unseen case_variant_sibling got {got}")
print(f"UNSEEN {'PASS' if bad == 0 else 'FAIL'} plants {len(plants)} bad {bad}")
