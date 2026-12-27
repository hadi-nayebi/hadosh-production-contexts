#!/usr/bin/env python3
"""Final binding verify for U3-REBIND-C04-BEAD (read-only)."""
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
checks = json.load(open(os.path.join(PROJ, "draft/u3/c04/film-checks.json")))["checks"]
cls = json.load(open(os.path.join(PROJ, "draft/u3/c04/gate-classification.json")))
live = sha("unit3-build/Picture-03-GEN-c04.blend")
print("blend live", live)
print("manifest blend match", man["blend_sha256"] == live)
for inp in man["inputs"]:
    print("manifest input", os.path.basename(inp["path"]), sha(inp["path"]) == inp["sha256"])
print("pin script ok", sha(pin["script"]) == pin["script_sha256"], "pinned_by", pin.get("pinned_by"))
for p, s in sorted(pin["inputs_sha256"].items()):
    print("pin input", p, sha(p) == s)
man_sha = sha("draft/u3/c04/manifest.json")
for name in sorted(checks):
    c = checks[name]
    print("check", name, c["verdict"], "blend_bound", c.get("blend_sha256") == live,
          "manifest_bound", c.get("manifest_sha256") == man_sha)
print("classification blend_bound", cls["blend_sha256"] == live,
      "manifest_bound", cls["manifest_sha256"] == man_sha,
      "by", cls["classified_by"], "reviewed_by", cls["reviewed_by"],
      "judgment", cls["judgment"],
      "classes", {c: sum(1 for e in cls["pairs"] if e["class"] == c) for c in "ABCD"})
import glob
print("draft pngs", len(glob.glob(os.path.join(PROJ, "draft/u3/c04/f_*.png"))))
gen = json.load(open(os.path.join(PROJ, "unit3-build/dump-gen-c04/gen.json")))
print("dump frames", gen["frames"], "sealed_to_live_blend",
      gen["sha256_before"] == live == gen["sha256_after"],
      "not_evaluated", gen.get("not_evaluated"))
