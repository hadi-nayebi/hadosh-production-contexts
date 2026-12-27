#!/usr/bin/env python3
"""Live census for SYS-CODEDONE-COPIED-RECORD-BIND: which register
shapes carry a code_done record before code-done, and do their claim
numbers bind? Run from OPS."""
import collections, json, os, sys

sys.path.insert(0, os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb

d = json.load(open(os.path.join(jobsdb.OPS, "jobs.json")))
jobs = d["jobs"]
print("jobs total", len(jobs))
c = collections.Counter((j.get("type"), j.get("status"))
                        for j in jobs if "code_done" in j)
for k, v in sorted(c.items(), key=lambda x: -x[1]):
    print("code_done carried:", k, v)
print("code_done value shapes:",
      dict(collections.Counter(type(j["code_done"]).__name__
                               for j in jobs if "code_done" in j)))
for j in jobs:
    if jobsdb._is_build(j) and j.get("status") not in ("code-done",
                                                       "done") \
            and "code_done" in j:
        rec = j["code_done"]
        bad = jobsdb.code_done_record_problems(rec, bind_numbers=True) \
            if isinstance(rec, dict) else ["record is not an object"]
        print("open build with record:", j["id"], j["status"],
              "redo_of", j.get("redo_of"),
              "derived", len(rec.get("derived", []))
              if isinstance(rec, dict) else "-",
              "hostile", len(rec.get("hostile", []))
              if isinstance(rec, dict) else "-",
              "bind problems", len(bad))
nonbuild_open = [j["id"] for j in jobs
                 if not jobsdb._is_build(j) and "code_done" in j
                 and j.get("status") not in ("code-done", "done")]
print("open non-build with record:", nonbuild_open)
a = [j for j in jobs if j["id"] == "U3-COMPARE-HARDEN-2"][0]
b = [j for j in jobs if j["id"] == "U3-COMPARE-HARDEN"][0]
print("U3-COMPARE-HARDEN-2 record identical to round 1:",
      a["code_done"] == b["code_done"])
