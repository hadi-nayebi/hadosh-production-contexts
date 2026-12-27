#!/usr/bin/env python3
"""Census arithmetic for SYS-ARCHIVE-GAP-DEC26D: firing gap keys
at census (census.log) = baselined in this job (gap-baselines.json
fix_job) + named unjudged. Run from PROJ:
python3 work/sys-archive-gap-dec26d/counts.py
"""
import json, os

E = os.path.dirname(os.path.abspath(__file__))
OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
firing = [l for l in open(os.path.join(E, "census.log"))
          if l.startswith("firing ") and "gap keys" not in l]
baselines = json.load(open(os.path.join(
    OPS, "review-method", "gap-baselines.json")))
judged = [k for k, v in baselines.items()
          if v.get("fix_job") == "SYS-ARCHIVE-GAP-DEC26D"]
print(f"source_count {len(firing)} judged_count {len(judged)} "
      f"named_unjudged_count {len(firing) - len(judged)}")
