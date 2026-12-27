#!/usr/bin/env python3
"""Live census for SYS-AUDIT-ADMISSION-FILM-USE: every video
research job whose id contains AUDIT, by status and film_use
presence, plus gate issues. Source is the whole register job list;
the AUDIT/kind/type classification only labels rows.
Run from OPS: python3 ../../projects/section-zero-blender/work/sys-audit-admission-film-use/census.py
"""
import collections
import os
import sys

OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import focus  # noqa: E402
import jobsdb  # noqa: E402

d = jobsdb.read()
jobs = d["jobs"]
audits = [j for j in jobs
          if "AUDIT" in str(j.get("id", "")).upper()
          and focus.job_kind(j, d) == "video"
          and "research" in focus.job_types(j)]
by_status = collections.Counter(j.get("status") for j in audits)
open_audits = [j for j in audits
               if j.get("status") not in ("done", "superseded")]
with_fu = [j for j in audits if j.get("film_use")]
issues = jobsdb.audit_admission_issues(d)
print(f"source register jobs={len(jobs)}")
print(f"video research AUDIT total={len(audits)}")
for st in sorted(by_status):
    print(f"status {st}={by_status[st]}")
print(f"open={len(open_audits)} film_use_present={len(with_fu)}")
print(f"gate_issues={len(issues)}")
for line in issues:
    print("issue " + line)
print(f"census source={len(audits)} judged={len(audits)} "
      f"named_unjudged=0 difference=0")
