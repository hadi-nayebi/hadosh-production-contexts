#!/usr/bin/env python3
"""Live census for SYS-FIX-TURN-LEGACY-VERDICT-2.
Run from OPS: python3 /home/hatch/workspace/projects/section-zero-blender/work/sys-fix-turn-legacy-verdict-2/census.py
"""
import collections
import json
import os
import sys

OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import throughput as T  # noqa: E402

live = json.load(open(os.path.join(OPS, "jobs.json")))
print("jobs", len(live["jobs"]))
c = collections.Counter(T._verdict_class(j.get("method_verdict"))
                        for j in live["jobs"] if j.get("method_verdict"))
print("verdict_class over jobs with method_verdict:", dict(c))
for jid in ["U3-KIT-STAGING-2", "U3-KIT-STAGING-3", "U3-KIT-STAGING-5",
            "U3-SPEC-SKELETON-2"]:
    j = next(x for x in live["jobs"] if x["id"] == jid)
    print(jid, "class", T._verdict_class(j.get("method_verdict")),
          "substring-right", "right" in str(j.get("method_verdict")).lower())
for label, a, b in [("05:39-07:39 Dec 26", "2026-12-26T05:39:00-05:00",
                     "2026-12-26T07:39:00-05:00"),
                    ("wide Dec 25 00:00-Dec 26 08:30",
                     "2026-12-25T00:00:00-05:00", "2026-12-26T08:30:00-05:00")]:
    r = T.compute(live, T.parse_t(a), T.parse_t(b))
    print(label, "fix_n", r["fix_n"], "med", r["fix_turn_med_min"],
          "excluded", r["fix_turn_excluded"])
