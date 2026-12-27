"""Census: every v3 dump key the ZAX patterns touch, and how gate_u4_gen classifies it."""
import json, os, sys
sys.path.insert(0, "unit4-build")
import gate_u4_gen as g
m = json.load(open("unit4-build/dump/v3.json"))
keys, types = m["keys"], m["types"]
src = [k for k in keys if g.Z_PAT.search(k) or g.KIT_Z_PAT.search(k)]
kit = [k for k in src if g.KIT_Z_PAT.search(k)]
story = [k for k in src if not g.KIT_Z_PAT.search(k) and types.get(k, "MESH") in ("MESH", "CURVE", "FONT")]
unj = [k for k in src if k not in kit and k not in story]
print("v3 keys", len(keys))
print("source_count (Z_PAT or KIT_Z_PAT)", len(src), src)
print("kit Z", len(kit), kit)
print("story Z", len(story), story)
print("judged_count", len(kit) + len(story))
print("named_unjudged_count", len(unj), [(k, types.get(k)) for k in unj])
