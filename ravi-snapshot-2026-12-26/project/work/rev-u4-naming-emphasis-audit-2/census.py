#!/usr/bin/env python3
"""Reviewer census+plants: boat-name keys outside builder boat() pattern.
Builder claim: every dump key carrying the boat name classified, count_outside 0.
Census here is substring-based (broader than builder's \\bname\\b), so a key
carrying the name joined/plural/underscored would show outside."""
import json, os, re, sys
sys.path.insert(0, os.path.expanduser("~/workspace/projects/section-zero-blender/work/u4-naming-emphasis-audit"))
from audit import boat, classify
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
keys = json.load(open(os.path.join(PROJ, "unit4-build/dump/v3.json")))["keys"]
print("dump keys", len(keys))
for name in ("speedboat", "houseboat", "cutter"):
    classified = classify(boat(name), keys)
    substring = [k for k in keys if name in k.lower()]
    outside = [k for k in substring if k not in classified]
    print("census %s classified %d substring %d count_outside %d %s"
          % (name, len(classified), len(substring), len(outside), outside))
# other claimed enumerations: axis/size/history/speed member keys
for label, pat, frag in [
    ("B043 size", r"^(Indicator \| SIZE|Size axis)(\.\d+)?(#\d+)?$", "size"),
    ("B043 history", r"^(Indicator \| HISTORY|History axis)(\.\d+)?(#\d+)?$", "history"),
    ("B045 size", r"^(B045 \| (size|Highlight|SIZE|Size)|Indicator \| SIZE)(#\d+)?$", "b045")]:
    cl = classify(pat, keys)
    print(label, "classified", len(cl), cl)
print("size-fragment keys", [k for k in keys if "size" in k.lower()])
print("history-fragment keys", [k for k in keys if "history" in k.lower()])
print("B045 keys", [k for k in keys if k.startswith("B045")])
# unseen plants (not in builder known-bad)
plants = ["Fleet | Speedboats", "Vector | speed_boat", "Fleet | Houseboat2",
          "Vector | cutter-2", "Fleet | CUTTER#2", "Model | houseboat.002"]
for p in plants:
    hit = [n for n in ("speedboat", "houseboat", "cutter") if classify(boat(n), [p])]
    print("plant %r classified_as %s" % (p, hit or "NONE"))
