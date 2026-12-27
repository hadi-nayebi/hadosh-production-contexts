import copy
import json
import os
import sys
from datetime import datetime, timezone, timedelta

OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
os.chdir(OPS)
import jobsdb  # noqa: E402

now = datetime.now(timezone(timedelta(hours=-5))).strftime(
    "%Y-%m-%dT%H:%M:%S-05:00")
W = "work/sys-stalehold-hadi-wait"
review = {
    "id": "REV-SYS-STALEHOLD-HADI-WAIT",
    "type": "review",
    "kind": "system",
    "unit": "U3",
    "status": "scheduled",
    "est_min": 6,
    "depends_on": ["SYS-STALEHOLD-HADI-WAIT"],
    "reviews": ["SYS-STALEHOLD-HADI-WAIT"],
    "request": "H132",
    "skills": ["~/workspace/custom-skills/worker_review/SKILL.md",
               "~/workspace/custom-skills/worker_build/SKILL.md",
               "~/workspace/custom-skills/worker_ops/SKILL.md"],
    "claim_proof": {
        "scope": "single",
        "boundary": "STALEHOLD rule, jobsdb waiting_on validation, "
                    "dashboard waiting-on-Hadi count and the LOCK-U3 "
                    "migration only; out of scope: other drift rules, "
                    "lock decision itself, film, pins, delivery",
        "reference": "probe 9 passed 0 failed; LOCK-U3 held with "
                     "structured waiting_on, STALEHOLD silent, "
                     "dashboard counts 1 Hadi",
        "known_bad": "prose waiting_on LOCK-U3 fired STALEHOLD and "
                     "counted nowhere before (probe-before 5 passed "
                     "4 failed)",
        "live_shape": "live waiting_on carriers 1, well-formed 1, "
                      "malformed 0, held 56",
    },
    "task": "Review SYS-STALEHOLD-HADI-WAIT against its task, "
            "claim_proof and evidence in "
            "~/workspace/projects/section-zero-blender/work/"
            "sys-stalehold-hadi-wait/ (README, probe-before/probe/"
            "probe-rerun, census, test/test-rerun, test-drift, "
            "consumer logs, pre/). Judge the real product: structured "
            "waiting_on {who, since, delivered} accepted by "
            "STALEHOLD, validated by name in jobsdb, counted as "
            "waiting on Hadi by dashboard, malformed shapes fire and "
            "refuse by name, LOCK-U3 migrated still held and never "
            "released. Verdict right way or shortcut, must-fix/"
            "archive split; record spelling_shape_evidence on your "
            "close. Read-only; heavy steps under render-slot/cpulock, "
            "sub-5 s probes direct at nice 15; no Blender/film/pins/"
            "delivery; never release LOCK-U3.",
}
code_done = {
    "derived": [
        {"claim": "probe 9 passed, 0 failed",
         "source": "work/sys-stalehold-hadi-wait/probe.py cases",
         "basis": "known-bad probe against live code",
         "cwd": "OPS",
         "command": "python3 ~/workspace/projects/section-zero-blender/work/sys-stalehold-hadi-wait/probe.py",
         "log": f"~/workspace/projects/section-zero-blender/{W}/probe.log"},
        {"claim": "probe-before 5 passed, 4 failed",
         "source": "same probe against pre/ copies",
         "basis": "known-bad before the fix",
         "cwd": "OPS",
         "command": "python3 ~/workspace/projects/section-zero-blender/work/sys-stalehold-hadi-wait/probe.py",
         "log": f"~/workspace/projects/section-zero-blender/{W}/probe-before.log"},
        {"claim": "test 105 passed, 0 failed, enumeration cells 23",
         "source": "OPS test_hadi_wait_blocker.py",
         "basis": "waiting_on shapes x predicate/STALEHOLD/dashboard/jobsdb",
         "cwd": "OPS",
         "command": "python3 test_hadi_wait_blocker.py",
         "log": f"~/workspace/projects/section-zero-blender/{W}/test.log"},
        {"claim": "live waiting_on carriers 1, well-formed waits 1, "
                  "malformed waits 0, dashboard waiting-on-hadi 1",
         "source": "live jobs.json waiting_on census",
         "basis": "every job in the register",
         "cwd": "OPS",
         "command": "python3 ~/workspace/projects/section-zero-blender/work/sys-stalehold-hadi-wait/census.py",
         "log": f"~/workspace/projects/section-zero-blender/{W}/census.log"},
    ],
    "hostile": [
        {"shape": "prose waiting_on string",
         "result": "refused by name: waiting_on must be {who, since, "
                   "delivered}; STALEHOLD fires"},
        {"shape": "delivered naming unknown/undelivered/duplicate/"
                  "self/padded job",
         "result": "refused by name per entry; STALEHOLD fires"},
        {"shape": "since naive/garbage/future/number",
         "result": "refused by name: not an ISO time with offset / "
                   "in the future"},
        {"shape": "who respelled, extra/missing keys, list/bool/"
                  "empty shapes",
         "result": "refused by name; counted nowhere"},
        {"shape": "entering running/code-done while waiting",
         "result": "refused by name: the wait ends first"},
        {"shape": "grandfathered malformed waiting_on entering "
                  "scheduled",
         "result": "refused by name: cannot enter scheduled on a "
                   "malformed Hadi wait"},
    ],
}
prose = {"files": [{
    "path": f"{W}/README.md", "cwd": "PROJ",
    "logs": [f"{W}/probe-before.log", f"{W}/probe.log",
             f"{W}/test.log", f"{W}/census.log",
             f"{W}/test-roles-fix.log",
             f"{W}/test_ready_count.py.log"],
    "exempt": [],
}]}
_counts = {}
for _line in open(os.path.expanduser(
        "~/workspace/projects/section-zero-blender/"
        "work/sys-stalehold-hadi-wait/census.log")):
    _parts = _line.split()
    if len(_parts) == 2 and _parts[1].isdigit():
        _counts[_parts[0]] = int(_parts[1])
census = {"censuses": [{
    "source": "every job in live jobs.json (waiting_on carriers "
              "judged by focus.waiting_on_hadi, rest named unjudged)",
    "source_count": _counts["source_count"],
    "judged_count": _counts["judged_count"],
    "named_unjudged_count": _counts["named_unjudged_count"],
    "unjudged_reasons": ["jobs carrying no waiting_on blocker are "
                         "not Hadi waits; held jobs among them are "
                         "judged by STALEHOLD's other blockers"],
    "command": "python3 ~/workspace/projects/section-zero-blender/work/sys-stalehold-hadi-wait/census.py",
    "cwd": "OPS", "log": f"~/workspace/projects/section-zero-blender/{W}/census.log",
}]}


def fn(d):
    ids = {j["id"] for j in d["jobs"]}
    if review["id"] not in ids:
        d["jobs"].append(copy.deepcopy(review))
    for j in d["jobs"]:
        if j["id"] == "SYS-STALEHOLD-HADI-WAIT":
            j["status"] = "code-done"
            j["code_done"] = copy.deepcopy(code_done)
            j["prose_count_evidence"] = copy.deepcopy(prose)
            j["census_evidence"] = copy.deepcopy(census)


jobsdb.update(fn)
print("code-done + review registered", now)
