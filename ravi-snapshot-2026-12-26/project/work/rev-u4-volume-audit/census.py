#!/usr/bin/env python3
"""Reviewer census for REV-U4-VOLUME-AUDIT: independent counts,
broader synonym census, unseen plants through classify()+judge()."""
import json, os, re, sys
from collections import Counter
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
sys.path.insert(0, os.path.join(PROJ, "work/u4-volume-audit"))
import audit

for label, path in [("u4", "unit4-build/dump/dump-v3.json"),
                    ("u3", "unit3-build/dump/dump-v9.json")]:
    dump = json.load(open(os.path.join(PROJ, path)))
    objs = dump["objects"]
    kinds = Counter(o.get("type") for o in objs)
    mods = Counter(m[0] for o in objs for m in (o.get("modifiers") or []))
    print(label, "objects", len(objs), dict(sorted(kinds.items(), key=str)),
          "count_outside", sum(n for k, n in kinds.items()
                               if k not in audit.OBJECT_KINDS))
    print(label, "targets", {k: kinds[k] for k in sorted(audit.TARGET_KINDS)},
          "mods", dict(sorted(mods.items())),
          "dup_names", len(objs) - len({o["name"] for o in objs}))

# broader whole-text synonym census over dump/geom/sdna/extras
pat = re.compile(r"volume|point_?cloud|light_?probe|openvdb|\bvdb\b"
                 r"|curves_|hair", re.I)
for name in ("dump-v3", "geom-v3", "sdna-v3", "extras-v3"):
    text = open(os.path.join(PROJ, f"unit4-build/dump/{name}.json")).read()
    hits = Counter(m.group(0).lower() for m in pat.finditer(text))
    print("synonym", name, dict(sorted(hits.items())))

src = open(os.path.join(PROJ, "unit1-inventory/inv_method/dump_build.py")).read()
for tok in ("volume", "pointcloud", "lightprobe", "VOLUME", "POINTCLOUD",
            "CURVES", "LIGHT_PROBE", "GPENCIL", "GREASEPENCIL"):
    print("extractor_reads", tok, src.count(tok))

base = dict(owner="Plant owner", owner_kind="VOLUME", datablock="Plant fog",
            density=1.0, velocity_scale=1.0, sequence_mode="CLIP",
            frame_start=1, frame_duration=0, filepath="//fog.vdb",
            grid="density", is_sequence=False, count=0,
            probe_type="SPHERE", clip_start=0.8, influence=2.5)
plants = [
    ("padded mode", dict(sequence_mode=" CLIP"), None),
    ("tuple probe type", dict(owner_kind="LIGHT_PROBE",
                              probe_type=("SPHERE",)), None),
    ("datablock on mesh", dict(owner_kind="MESH"), None),
    ("blank owner", dict(owner=""), None),
    ("duplicate siblings omitted", {}, None),
    ("case-variant sibling", {}, ["Plant fog", "plant fog"]),
    ("huge density", dict(density=1e308), ["Plant fog"]),
    ("huge count", dict(owner_kind="POINTCLOUD", count=10**9),
     ["Plant fog"]),
    ("frame start below floor", dict(frame_start=-1048575), ["Plant fog"]),
    ("padded filepath", dict(filepath=" //fog.vdb"), ["Plant fog"]),
    ("zero count pointcloud", dict(owner_kind="POINTCLOUD", count=0),
     ["Plant fog"]),
]
for label, over, sib in plants:
    rec = dict(base, **over)
    print("plant", label, "class", audit.classify(rec),
          "verdict", audit.judge(rec, sib))
print("claimed kinds", len(audit.OBJECT_KINDS), sorted(audit.OBJECT_KINDS))
print("modes", sorted(audit.SEQUENCE_MODES), "probes", sorted(audit.PROBE_TYPES))
