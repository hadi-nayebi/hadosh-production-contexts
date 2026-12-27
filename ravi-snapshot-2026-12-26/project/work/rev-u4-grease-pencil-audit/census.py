#!/usr/bin/env python3
"""REV-U4-GREASE-PENCIL-AUDIT independent census + unseen plants."""
import json, os, re, sys
from collections import Counter
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0, os.path.join(PROJ, "work/u4-grease-pencil-audit"))
import audit

for label, path in [("u4", "unit4-build/dump/dump-v3.json"),
                    ("reference_u3", "unit3-build/dump/dump-v9.json")]:
    dump = json.load(open(os.path.join(PROJ, path)))
    objs = dump["objects"]
    kinds = Counter(o.get("type") for o in objs)
    mods = Counter(m[0] for o in objs for m in (o.get("modifiers") or []))
    print(label, "objects", len(objs),
          "kinds", " ".join(f"{k} {kinds[k]}" for k in sorted(kinds, key=str)),
          "count_outside", sum(n for k, n in kinds.items() if k not in audit.OBJECT_KINDS))
    print(label, "grease_pencil_objects", kinds["GREASEPENCIL"],
          "legacy_gpencil", kinds["GPENCIL"],
          "materials", len(dump.get("materials") or {}),
          "modifiers", " ".join(f"{k} {mods[k]}" for k in sorted(mods)),
          "grease_pencil_modifiers",
          sum(n for k, n in mods.items() if k.startswith("GREASE_PENCIL")))

# broader whole-text synonym census than builder's key walk
for name in ["dump-v3", "geom-v3", "sdna-v3", "extras-v3"]:
    text = open(os.path.join(PROJ, f"unit4-build/dump/{name}.json")).read()
    hits = Counter(m.lower() for m in re.findall(
        r"grease_?pencil|gpencil|annotation|stroke|onion", text, re.I))
    print("text_census", name, dict(hits) or "none")

src = open(os.path.join(PROJ, "unit1-inventory/inv_method/dump_build.py")).read()
print("extractor grease", src.count("grease"), "gpencil", src.count("gpencil"),
      "GREASEPENCIL", src.count("GREASEPENCIL"))

base = dict(owner="Plant owner", owner_kind="GREASEPENCIL",
            datablock="Plant sketch", layer="Lines", frame_number=1,
            opacity=1.0, blend_mode="REGULAR", material="Plant ink", hide=False)
plants = [
    ("padded blend", dict(blend_mode=" REGULAR"), ["Lines"], [1]),
    ("tuple blend", dict(blend_mode=("REGULAR",)), ["Lines"], [1]),
    ("case-variant layer sibling", {}, ["Lines", "lines"], [1]),
    ("siblings omitted duplicate", {}, None, None),
    ("datablock on mesh", dict(owner_kind="MESH"), ["Lines"], [1]),
    ("blank owner", dict(owner=""), ["Lines"], [1]),
    ("padded material", dict(material=" Plant ink"), ["Lines"], [1]),
    ("huge frame in range", dict(frame_number=1048574), ["Lines"], [1048574]),
]
for label, over, sib, fsib in plants:
    rec = dict(base, **over)
    print("plant", label, "class", audit.classify(rec),
          "verdict", audit.judge(rec, sib, fsib))
