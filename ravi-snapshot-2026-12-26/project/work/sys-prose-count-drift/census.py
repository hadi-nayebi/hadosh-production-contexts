#!/usr/bin/env python3
"""Census: prose-count-drift archive rows + register prose records.
Run from PROJ: python3 work/sys-prose-count-drift/census.py
"""
import json, os, re

OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
rows = [json.loads(l) for l in
        open(os.path.join(OPS, "review-archive.jsonl")) if l.strip()]


def canon(k):
    return " ".join(re.sub(r"[^a-z0-9]+", " ", k.lower()).split())


drift = [(i + 1, r) for i, r in enumerate(rows)
         if canon(r.get("repeat_key", "")) == "new prose count drift"]
for i, r in drift:
    print(f"row {i} {r.get('t')} {r.get('review')} "
          f"{r.get('disposition')}")
print(f"prose count drift rows {len(drift)}")
jobs = json.load(open(os.path.join(OPS, "jobs.json")))["jobs"]
with_rec = [j["id"] for j in jobs if "prose_count_evidence" in j]
print(f"jobs with prose_count_evidence {len(with_rec)} {with_rec}")
print(f"archive rows total {len(rows)}")
