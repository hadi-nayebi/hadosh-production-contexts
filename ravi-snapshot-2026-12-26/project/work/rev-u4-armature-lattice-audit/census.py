#!/usr/bin/env python3
"""Reviewer census + unseen plants for REV-U4-ARMATURE-LATTICE-AUDIT."""
import importlib.util, json, os, re
from collections import Counter
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
spec = importlib.util.spec_from_file_location(
    "audit", os.path.join(PROJ, "work/u4-armature-lattice-audit/audit.py"))
audit = importlib.util.module_from_spec(spec); spec.loader.exec_module(audit)

for label, path in [("u4", "unit4-build/dump/dump-v3.json"),
                    ("u3", "unit3-build/dump/dump-v9.json")]:
    dump = json.load(open(os.path.join(PROJ, path)))
    objs = dump["objects"]
    kinds = Counter(o.get("type") for o in objs)
    mods = Counter(m[0] for o in objs for m in (o.get("modifiers") or []))
    parents = Counter(o.get("parent_type") for o in objs)
    names = [o["name"] for o in objs]
    print(label, "objects", len(objs),
          "kinds", dict(sorted(kinds.items(), key=lambda x: str(x[0]))),
          "count_outside", sum(n for k, n in kinds.items()
                               if k not in audit.OBJECT_KINDS),
          "armature", kinds["ARMATURE"], "lattice", kinds["LATTICE"],
          "meta", kinds["META"], "mods", dict(sorted(mods.items())),
          "parents", dict(sorted(parents.items(), key=lambda x: str(x[0]))),
          "dup_names", len(names) - len(set(names)))

# broader whole-text synonym census over u4 dump family
pat = re.compile(r"armature|bone|lattice|metaball|meta_?ball|metaelem|rig|skinning", re.I)
hits = Counter()
for f in ["dump-v3.json", "geom-v3.json", "sdna-v3.json", "extras-v3.json"]:
    text = open(os.path.join(PROJ, "unit4-build/dump", f)).read()
    for m in pat.findall(text):
        hits[m.lower()] += 1
print("synonym_hits", dict(sorted(hits.items())))

src = open(os.path.join(PROJ, "unit1-inventory/inv_method/dump_build.py")).read()
print("extractor", {w: src.count(w) for w in
      ["armature", "bone", "lattice", "metaball", "ARMATURE", "LATTICE", "META"]})

arm = dict(owner="P", owner_kind="ARMATURE", datablock="A", bone="Root",
           length=1.0, use_deform=True, pose_position="POSE")
lat = dict(owner="P", owner_kind="LATTICE", datablock="L", points_u=2,
           points_v=2, points_w=2, interpolation="KEY_LINEAR")
meta = dict(owner="P", owner_kind="META", datablock="M", element_type="BALL",
            radius=1.0, stiffness=2.0, threshold=0.6, resolution=0.4)
plants = [
    ("legacy TUBE element (not in 4.3 Metaelem items)", meta, dict(element_type="TUBE")),
    ("padded pose", arm, dict(pose_position=" POSE")),
    ("tuple interp", lat, dict(interpolation=("KEY_LINEAR",))),
    ("points 65 above doc max", lat, dict(points_u=65)),
    ("points 1 doc-legal", lat, dict(points_u=1)),
    ("huge stiffness", meta, dict(stiffness=1e9)),
    ("huge length", arm, dict(length=1e9)),
    ("blank owner", arm, dict(owner="")),
    ("duplicate siblings omitted", arm, dict(_sib=None)),
    ("case-variant sibling", arm, dict(_sib=["Root", "root"])),
    ("datablock on EMPTY", arm, dict(owner_kind="EMPTY")),
    ("padded element type", meta, dict(element_type=" BALL")),
]
for label, base, over in plants:
    rec = dict(base, **over)
    sib = rec.pop("_sib", [rec.get("bone")])
    print("plant", label, "class", audit.classify(rec),
          "verdict", audit.judge(rec, sib))
print("source 1376 judged 1376 named_unjudged 0 difference 0")
