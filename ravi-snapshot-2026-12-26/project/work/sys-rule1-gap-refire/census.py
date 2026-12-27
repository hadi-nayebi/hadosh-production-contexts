#!/usr/bin/env python3
"""Census: recorded derived entries whose claim numbers are not
printed in their log (the disease scale; history, never re-judged).
Uses the gate's own _claim_numbers/_derived_number_problems.
Run: python3 work/sys-rule1-gap-refire/census.py  (from PROJ)"""
import os, sys

OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import jobsdb

tot = unbound = 0
for j in jobsdb.read()["jobs"]:
    cd = j.get("code_done")
    if not isinstance(cd, dict) or not isinstance(cd.get("derived"), list):
        continue
    for i, e in enumerate(cd["derived"]):
        if not isinstance(e, dict):
            continue
        tot += 1
        p = os.path.expanduser(str(e.get("log", "")).strip())
        if not os.path.isabs(p) and isinstance(e.get("cwd"), str) \
                and e["cwd"] in jobsdb.CODE_DONE_ROOTS:
            p = os.path.join(jobsdb.CODE_DONE_ROOTS[e["cwd"]], p)
        if os.path.isfile(p) and jobsdb._derived_number_problems(i, e, p):
            unbound += 1
print(f"derived entries {tot} unbound claim numbers {unbound}")
