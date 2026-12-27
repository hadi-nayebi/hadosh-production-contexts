#!/usr/bin/env python3
"""Reviewer probe: are size/history/speed-fragment keys outside the audit
patterns drawn (or moving) in B038 f338-534 / B043 f980-1172? If one is
drawn there, ABSENT/STILL rows would feed wrong data to U4-GEN-INPUTS."""
import os, sys
sys.path.insert(0, os.path.expanduser("~/workspace/projects/section-zero-blender/work/u4-naming-emphasis-audit"))
from audit import load_dump, metrics_for, classify, member_kinds, PROJ
meta, mw, pres, col = load_dump(os.path.join(PROJ, "unit4-build/dump"), "v3")
keys = meta["keys"]
pats = {
 "B038 size": r"^(Size axis|Size division.*|Indicator \| SIZE)(\.\d+)?(#\d+)?$",
 "B038 history": r"^(History axis|History division.*|Indicator \| HISTORY)(\.\d+)?(#\d+)?$",
 "B038/B043 speed": r"^(B036 \| Speed axis|Indicator \| SPEED)(\.\d+)?(#\d+)?$",
 "B043 size": r"^(Indicator \| SIZE|Size axis)(\.\d+)?(#\d+)?$",
 "B043 history": r"^(Indicator \| HISTORY|History axis)(\.\d+)?(#\d+)?$",
}
for frag, windows in [("size", [("B038",338,534),("B043",980,1172)]),
                      ("history", [("B038",338,534),("B043",980,1172)]),
                      ("speed", [("B038",338,534),("B043",980,1172)])]:
    frag_keys = [k for k in keys if frag in k.lower()]
    for beat, f0, f1 in windows:
        pat = pats.get("%s %s" % (beat, frag)) or pats["B038/B043 speed"]
        inside = set(classify(pat, keys))
        outside = [k for k in frag_keys if k not in inside]
        ms = metrics_for(outside, keys, mw, pres, col, f0, f1)
        drawn = [(m["name"], sorted(member_kinds(m)), m["first_drawn"])
                 for m in ms if m["drawn_in"]]
        print("%s %s outside_pattern %d drawn_in_window %d %s"
              % (beat, frag, len(outside), len(drawn), drawn))
