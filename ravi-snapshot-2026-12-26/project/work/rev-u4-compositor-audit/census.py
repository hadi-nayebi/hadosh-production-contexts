import json, os, sys
sys.path.insert(0, os.path.expanduser("~/workspace/projects/section-zero-blender/work/u4-compositor-audit"))
import audit
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
d = json.load(open(os.path.join(PROJ, "unit4-build/dump/dump-v3.json")))
cn = d["scene"]["compositor_nodes"]; nodes = cn["detail"]["nodes"]; links = cn["detail"]["links"]
print("nodes", len(nodes), "links", len(links), "types", cn.get("types"))
print("types outside KNOWN count_outside", sum(1 for n in nodes if n["type"] not in audit.KNOWN))
print("types outside DECLARED count_outside", sum(1 for n in nodes if n["type"] not in audit.DECLARED))
print("anim", cn.get("anim"), "images", cn.get("images"), "groups", cn.get("groups"))
