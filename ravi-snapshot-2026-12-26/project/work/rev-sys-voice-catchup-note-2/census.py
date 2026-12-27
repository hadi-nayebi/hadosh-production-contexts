"""Live census: shapes of the five outage-record time fields."""
import json, math, os, re
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
d = json.load(open(os.path.join(OPS, "voice-outages.json")))
fields = []
for it in d.get("items", []):
    fields += [("start", it.get("start")), ("end", it.get("end"))]
    cu = it.get("catchup") or {}
    fields += [("catchup.t", cu.get("t")), ("covers_start", cu.get("covers_start")),
               ("covers_end", cu.get("covers_end"))]
outside = 0
for name, v in fields:
    if v is None: shape = "null (no catch-up yet)"
    elif isinstance(v, bool): shape = "bool"; outside += 1
    elif isinstance(v, (int, float)) and math.isfinite(v): shape = "epoch number"
    elif isinstance(v, str) and re.match(r"\d{4}-\d{2}-\d{2}T", v): shape = "ISO string"
    else: shape = f"OTHER {type(v).__name__}"; outside += 1
    print(f"{name}: {shape}")
print(f"time fields: {len(fields)}")
print(f"count_outside: {outside}")
