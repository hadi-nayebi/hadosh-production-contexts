#!/usr/bin/env python3
"""Reviewer census + unseen plants for U4-PARENT-STRUCTURE-AUDIT."""
import csv, json, math, os, re, sys
from collections import Counter
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0, os.path.join(PROJ, "work/u4-parent-structure-audit"))
import audit

rows = list(csv.DictReader(open(os.path.join(
    PROJ, "work/u4-parent-structure-audit/chains.csv"))))
print("csv rows", len(rows))
print("verdicts", dict(sorted(Counter(r["verdict"] for r in rows).items())))
print("families", dict(sorted(Counter(r["family"] for r in rows).items())))
print("flags", dict(sorted(Counter(f for r in rows
      for f in r["flags"].split(";") if f).items())))
print("depth_max", max(int(r["depth"]) for r in rows),
      "roots", sum(1 for r in rows if r["depth"] == "0"))
print("inv_norms distinct", sorted(set(r["inv_norms"] for r in rows)))
print("camera_subtree_root", sorted(set(r["root"] for r in rows
      if r["family"] == "camera-subtree")))

dump = json.load(open(os.path.join(PROJ, "unit4-build/dump/dump-v3.json")))
objs = dump["objects"]
names = [o["name"] for o in objs]
print("dump objects", len(objs), "distinct names", len(set(names)),
      "duplicate names", len(names) - len(set(names)))
print("parent_type", dict(Counter(o["parent_type"] for o in objs)))
print("types", dict(sorted(Counter(o["type"] for o in objs).items())))
# synonym census: camera-rig words outside builder SYN, and SYN hits by family
SYN2 = re.compile(r"lens|strobe|snapshot|aperture|viewfinder|flash|photo|shutter|cam", re.I)
outside = [o["name"] for o in objs if SYN2.search(o["name"])
           and not audit.SYN.search(o["name"])]
print("synonym count_outside", len(outside), outside)
syn_hits = [r["name"] for r in rows if audit.SYN.search(r["name"])]
print("builder SYN hits", len(syn_hits),
      "in camera-subtree", sum(1 for r in rows
      if audit.SYN.search(r["name"]) and r["family"] == "camera-subtree"),
      "near-miss", sum(1 for r in rows if r["family"] == "near-miss"))

base = {"name": "Plant | card", "type": "FONT", "parent": "Rig",
        "parent_type": "OBJECT", "parentinv": audit.IDENT4, "depth": 1,
        "cycle": False, "parent_missing": False,
        "parent_type_of_parent": "EMPTY", "camera_ancestor": False,
        "root": "Rig", "flags": []}
def plant(**kw):
    r = dict(base); r.update(kw); return r
def inv(rows3, trans=(0, 0, 0), last=(0, 0, 0, 1)):
    return [list(rows3[i]) + [trans[i]] for i in range(3)] + [list(last)]
plants = [
    ("reflection-inverse", plant(parentinv=inv([(-1,0,0),(0,1,0),(0,0,1)]))),
    ("translation-inverse", plant(parentinv=inv([(1,0,0),(0,1,0),(0,0,1)], trans=(1000,-500,25)))),
    ("row4-scaled", plant(parentinv=inv([(1,0,0),(0,1,0),(0,0,1)], last=(0,0,0,2)))),
    ("rotation-inverse-90z", plant(parentinv=inv([(0,-1,0),(1,0,0),(0,0,1)]))),
    ("root-bone-type", plant(parent=None, parent_type="BONE", depth=0)),
    ("lowercase-object-type", plant(parent_type="object")),
    ("armature-type", plant(parent_type="ARMATURE")),
    ("camera-parent-bone-type", plant(parent_type="BONE",
        parent_type_of_parent="CAMERA", camera_ancestor=True)),
    ("lens-synonym", plant(name="Lens | wide")),
    ("strobe-synonym", plant(name="Strobe | head")),
    ("scamp-substring", plant(name="Scamp | boat")),
    ("norm-just-inside-tol", plant(parentinv=inv([(1+9e-7,0,0),(0,1,0),(0,0,1)]))),
    ("inf-inverse", plant(parentinv=inv([(float("inf"),0,0),(0,1,0),(0,0,1)]))),
    ("parent-int", plant(parent=42)),
]
for name, rec in plants:
    try:
        print("plant", name, "family", audit.classify(rec),
              "verdict", audit.judge(rec))
    except Exception as e:
        print("plant", name, "RAISES", type(e).__name__, e)
# live-path plants through build_records: self-parent, duplicate name, missing geom
objs2 = [
    {"name": "Self", "type": "MESH", "parent": "Self", "parent_type": "OBJECT"},
    {"name": "Dup", "type": "MESH", "parent": None, "parent_type": "OBJECT"},
    {"name": "Dup", "type": "FONT", "parent": "Self", "parent_type": "OBJECT"},
    {"name": "NoGeom", "type": "MESH", "parent": None, "parent_type": "OBJECT"},
]
geom2 = {n: {"parentinv": audit.IDENT4} for n in ("Self", "Dup")}
for r in audit.build_records(objs2, geom2, {}):
    print("liveplant", r["name"], r["type"], "depth", r["depth"],
          "cycle", r["cycle"], "verdict", audit.judge(r))
