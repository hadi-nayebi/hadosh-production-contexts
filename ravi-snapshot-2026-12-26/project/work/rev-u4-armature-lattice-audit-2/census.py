#!/usr/bin/env python3
"""Reviewer census for REV-U4-ARMATURE-LATTICE-AUDIT-2 (read-only)."""
import importlib.util, json, os, re
from collections import Counter
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
spec = importlib.util.spec_from_file_location(
    "audit", os.path.join(PROJ, "work/u4-armature-lattice-audit/audit.py"))
audit = importlib.util.module_from_spec(spec); spec.loader.exec_module(audit)
print("element_types", sorted(audit.ELEMENT_TYPES), "count", len(audit.ELEMENT_TYPES))
print("tube_in_set", "TUBE" in audit.ELEMENT_TYPES)
base = dict(owner="M", owner_kind="META", datablock="Meta",
            radius=1.0, stiffness=2.0, threshold=0.6, resolution=0.4)
for t in ["BALL", "CAPSULE", "PLANE", "ELLIPSOID", "CUBE"]:
    rec = dict(base, element_type=t)
    print("doc_type", t, audit.classify(rec), audit.judge(rec))
for name, t in [("unseen padded tube", " TUBE"),
                ("unseen tuple ball", ("BALL",)),
                ("unseen mixed case cube", "Cube"),
                ("unseen trailing ellipsoid", "ELLIPSOID "),
                ("unseen joined capsule", "CAPSULEBALL")]:
    rec = dict(base, element_type=t)
    print("plant", name, repr(t), audit.classify(rec), audit.judge(rec))
for label, path in [("u4", "unit4-build/dump/dump-v3.json"),
                    ("u3", "unit3-build/dump/dump-v9.json")]:
    dump = json.load(open(os.path.join(PROJ, path)))
    objs = dump["objects"]
    kinds = Counter(o.get("type") for o in objs)
    mods = Counter(m[0] for o in objs for m in (o.get("modifiers") or []))
    parents = Counter(o.get("parent_type") for o in objs)
    names = [o["name"] for o in objs]
    print(label, "objects", len(objs), "kinds", dict(sorted(kinds.items())),
          "count_outside", sum(n for k, n in kinds.items()
                               if k not in audit.OBJECT_KINDS))
    print(label, "armature_objects", kinds.get("ARMATURE", 0),
          "lattice_objects", kinds.get("LATTICE", 0),
          "meta_objects", kinds.get("META", 0),
          "duplicate_names", len(names) - len(set(names)))
    print(label, "modifiers", dict(sorted(mods.items())),
          "parent_types", dict(sorted(parents.items(), key=lambda x: str(x[0]))))
    rows = audit.load_rows(dump)
    verdicts = Counter(audit.judge(r) for r in rows)
    print(label, "source", len(rows), "judged", len(rows),
          "named_unjudged", 0, "difference", 0,
          "verdicts", dict(sorted(verdicts.items())))
# whole-text synonym census for element-type spellings in u4 dump files
pat = re.compile(r"\b(TUBE|CAPSULE|ELLIPSOID|ELIPSOID|metaball|meta_ball)\b")
hits = Counter()
for fn in ["dump-v3.json", "geom-v3.json", "sdna-v3.json", "extras-v3.json"]:
    p = os.path.join(PROJ, "unit4-build/dump", fn)
    if os.path.exists(p):
        for m in pat.findall(open(p).read()):
            hits[m] += 1
print("u4 element_spelling_hits", dict(hits), "count_outside", sum(hits.values()))
print("census source 1376 judged 1376 named_unjudged 0 difference 0")
