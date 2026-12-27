#!/usr/bin/env python3
"""Derive C4 classification pairs from the gate's structured g11 output.
Classes/reasons are U3-CARD-CLEARANCE-C4's reviewed conclusion (REPORT.md,
REV-U3-CARD-CLEARANCE-C4 right way): 19 failing = class B transient fly-in /
landing bounce, 5 flagged = class C clearance only, zero class A."""
import json, sys
g = json.load(open(sys.argv[1]))
pairs = []
for e in g["g11"]["failing"]:
    if e["card"] == "Rim | speedboat" and e["point"] == "Map pin | hovercraft":
        reason = "landing-bounce apex f2583-2584, settled gap +21.2 px from f2599 (REPORT.md)"
    else:
        reason = "transient overlap 1-2 frames while the card flies in at 66-88 px/frame; settled gap >=21 px (REPORT.md)"
    pairs.append({"card": e["card"], "point": e["point"], "class": "B", "reason": reason})
for e in g["g11"]["flagged"]:
    pairs.append({"card": e["card"], "point": e["point"], "class": "C",
                  "reason": "clearance only, pixels clear, gap %.1f px while moving (REPORT.md)" % e["gap_px"]})
json.dump({"pairs": pairs}, open(sys.argv[2], "w"), indent=1)
print("pairs:", len(pairs), "B:", sum(p["class"] == "B" for p in pairs),
      "C:", sum(p["class"] == "C" for p in pairs))
