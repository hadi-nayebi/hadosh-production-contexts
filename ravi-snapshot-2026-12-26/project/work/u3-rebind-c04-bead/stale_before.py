#!/usr/bin/env python3
"""Stale proof for U3-REBIND-C04-BEAD: manifest/pin/classification vs live inputs."""
import hashlib, json, os
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
def sha(p):
    h = hashlib.sha256()
    with open(os.path.join(PROJ, p), "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()
man = json.load(open(os.path.join(PROJ, "draft/u3/c04/manifest.json")))
pin = json.load(open(os.path.join(PROJ, "draft/u3/c04/compare.json")))
cls = json.load(open(os.path.join(PROJ, "draft/u3/c04/gate-classification.json")))
print("manifest blend", man["blend_sha256"], "live", sha("unit3-build/Picture-03-GEN-c04.blend"))
for inp in man["inputs"]:
    live = sha(inp["path"]) if os.path.exists(os.path.join(PROJ, inp["path"])) else "MISSING"
    print("manifest input", inp["path"], inp["sha256"][:12], "live", live[:12],
          "STALE" if live != inp["sha256"] else "same")
print("pin script", pin["script_sha256"][:12], "live", sha(pin["script"])[:12],
      "STALE" if sha(pin["script"]) != pin["script_sha256"] else "same")
for p, s in sorted(pin["inputs_sha256"].items()):
    print("pin input", p, s[:12], "live", sha(p)[:12], "STALE" if sha(p) != s else "same")
print("classification blend", cls["blend_sha256"][:12], "pairs", len(cls["pairs"]),
      "classes", {c: sum(1 for e in cls["pairs"] if e["class"] == c) for c in "ABCD"})
print("live u3_props", sha("unit3-build/assets/u3_props.blend"))
