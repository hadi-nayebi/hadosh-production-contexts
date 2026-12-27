#!/usr/bin/env python3
"""Reviewer census/probes for U4-EXIT-AUDIT-2 (read-only)."""
import csv, json, os, sys
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audit as A

PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
meta = json.load(open(os.path.join(PROJ, "unit4-build/dump/v3.json")))
keys = meta["keys"]; types = meta.get("types", {})
print("keys", len(keys), "unique", len(set(keys)),
      "duplicate names", sum(1 for n, c in Counter(keys).items() if c > 1))

rows = list(csv.DictReader(open(os.path.join(
    PROJ, "work/u4-exit-audit-2/exits.csv"))))
print("exits.csv rows", len(rows),
      "unique names", len({r["name"] for r in rows}))
print("alpha_end min", min(float(r["alpha_end"]) for r in rows if r["alpha_end"]))
print("duration max", max(int(r["duration"]) for r in rows if r["duration"]),
      "over90", sum(1 for r in rows if r["duration"] and int(r["duration"]) > 90))

# Brute-force mixed-nearby: every 90-frame window per type (anchored at
# each event's last frame), families as in audit.mixed_nearby.
fam = {"SHRINK": "shrink", "SHRINK-TRAVEL": "shrink",
       "PARTIAL-SHRINK": "shrink", "FADE": "fade",
       "PARTIAL-FADE": "fade", "POP-OUT": "pop", "SLIDE-OUT": "slide"}
by = defaultdict(list)
for r in rows:
    if r["type"] in ("other", "near-miss") or r["verdict"] in ("SHORT", "NONFINITE"):
        continue
    by[r["type"]].append((int(r["last"]), fam[r["verdict"]]))
mixed_windows = []
for typ, evs in sorted(by.items()):
    evs.sort()
    for last, _ in evs:
        modes = Counter(m for l, m in evs if last <= l <= last + 90)
        if len(modes) > 1:
            mixed_windows.append((typ, last, dict(modes)))
print("brute mixed windows (type, anchor last):",
      sorted({(t, l) for t, l, _ in mixed_windows}))
print("brute mixed types", sorted({t for t, _, _ in mixed_windows}))

# Unseen-spelling census: exit-type synonym tokens in dump keys whose
# classify_type is other/near-miss (outside anchored patterns).
syn = ("axis", "drop", "grid", "highlight", "leader", "thread", "tether",
       "fleet", "model", "vector", "shaft", "arrow", "indicator",
       "parallel", "division", "register", "readout", "ink", "rim",
       "glaze", "clear plate", "card", "label", "plumb", "measure")
outside = [(n, A.classify_type(n, types.get(n, ""))) for n in keys
           if A.classify_type(n, types.get(n, "")) in ("other", "near-miss")
           and any(s in n.lower() for s in syn)]
print("synonym keys typed other/near-miss count_outside", len(outside))
for n, t in outside:
    print("  outside", t, n)
exit_names = {r["name"] for r in rows}
print("outside with exit events",
      sum(1 for n, _ in outside if n in exit_names))

# Reviewer unseen plants through classify_type (builder plants differ).
for name in ["Speed axis.001", "Drop_warm_core", "Leader_threads | canoe",
             "Vector|canoe", "Arrowheads | canoe", "B045 | Highlight.003",
             "Highlight | history", "Major axes", "Grid line | size",
             "Ink|word", "Fleet|Houseboat", "speed-axis", "SIZE AXIS"]:
    print("plant", name, "->", A.classify_type(name))

# Beat onsets sanity for the 15 overruns.
audio = json.load(open(os.path.join(PROJ, "unit4-ravi-v2/work/audio/u4-v2.json")))
onsets = {t["id"]: t["v2_frame"] for t in audio["takes"]}
print("onsets B036 B044 B045", onsets.get("B036"), onsets.get("B044"),
      onsets.get("B045"))
