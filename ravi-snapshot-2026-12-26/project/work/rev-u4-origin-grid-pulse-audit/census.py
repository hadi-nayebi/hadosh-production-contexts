#!/usr/bin/env python3
"""Reviewer census/plants for REV-U4-ORIGIN-GRID-PULSE-AUDIT (read-only)."""
import json, sys
sys.path.insert(0, "work/u4-origin-grid-pulse-audit")
import audit as A
tray, core, near, dump = A.assemblies()
keys = json.load(open("unit4-build/dump/v3.json"))["keys"]
outside = [k for k in keys
           if A.classify(k, set(tray), set(core), set(near)) == "non-grid"
           and A.SYN.search(k)]
print("count_outside=%d %s" % (len(outside), outside))
print("parallel keys outside core",
      [k for k in keys if "parallel" in k.lower() and k not in core])
print("radial keys", [k for k in keys if "radial" in k.lower()])
print("grid keys outside judged/near",
      [k for k in keys if "grid" in k.lower()
       and k not in tray and k not in core and k not in near])
for name in ["B037 | Parallel to speed", "B037 | Radial light.002",
             "Grid • speed", "B037 | Parallel to size#2",
             "B037 | Parallel to Size", "Origin grid | speed"]:
    try:
        cls = A.classify(name, set(tray), set(core), set(near))
        print("plant %r class %s synonym_named %s"
              % (name, cls, bool(A.SYN.search(name))))
    except SystemExit:
        print("plant %r REFUSED by name" % name)
