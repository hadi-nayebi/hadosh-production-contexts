#!/usr/bin/env python3
"""Before behavior of probe cases T/U against pre/jobsdb.py (the
copied-record gate before SYS-CODEDONE-COPIED-RECORD-BIND), loaded
by path with OPS pointed at the live ops folder. Run from OPS."""
import copy, importlib.util, os

OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
spec = importlib.util.spec_from_file_location(
    "jobsdb_pre", os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               "pre", "jobsdb.py"))
pre = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pre)
pre.OPS = OPS
pre.PATH = os.path.join(OPS, "jobs.json")
pre.CODE_DONE_ROOTS["OPS"] = OPS

OWN_HOSTILE = dict(shape="empty input", result="refused by name: probe2")
live = pre.read(pre.PATH)

# T: pure copy, zero new entries -> before gate refuses (binds all)
before = copy.deepcopy(live["jobs"])
after = copy.deepcopy(live)
for j in after["jobs"]:
    if j["id"] == "U3-COMPARE-HARDEN-2":
        j["status"] = "code-done"
probs = [p for p in pre.code_done_problems(before, after)
         if p.startswith("U3-COMPARE-HARDEN-2")]
print("T before: pure copy refused:", bool(probs))

# U: own hostile recorded earlier, code-done unchanged -> before
# gate still refuses (deadlock: recorded entries re-judged)
before = copy.deepcopy(live["jobs"])
for j in before:
    if j["id"] == "U3-COMPARE-HARDEN-2":
        j["code_done"]["hostile"].append(copy.deepcopy(OWN_HOSTILE))
after = {"jobs": copy.deepcopy(before)}
for j in after["jobs"]:
    if j["id"] == "U3-COMPARE-HARDEN-2":
        j["status"] = "code-done"
probs = [p for p in pre.code_done_problems(before, after)
         if p.startswith("U3-COMPARE-HARDEN-2")]
print("U before: own hostile recorded earlier, still refused:",
      bool(probs))
