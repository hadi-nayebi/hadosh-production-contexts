#!/usr/bin/env python3
"""Live census for SYS-OVERRUN-CAUSE-ON-DONE: every job in the register
classified once. Judged = done jobs whose est_min, start and finish are
all readable with finish > start (actual vs estimate decidable).
Named unjudged = every other job, by reason. Also reproduces the task
window (finished 09:39-11:39 EST Dec 26 2026) overrun count/excess.
Run from PROJ: python3 work/sys-overrun-cause-on-done/census.py
"""
import collections
import json
import os
import sys

OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import jobsdb  # noqa: E402

d = json.load(open(os.path.join(OPS, "jobs.json")))
jobs = d["jobs"]
print("source_jobs", len(jobs))
print("status_counts", dict(sorted(collections.Counter(
    str(j.get("status")) for j in jobs).items())))

judged = []
unjudged = collections.Counter()
done_shapes = collections.Counter()
for j in jobs:
    if j.get("status") != "done":
        unjudged[f"status {j.get('status')}"] += 1
        continue
    est = jobsdb._est_value(j)
    start, finish = jobsdb._start_time(j), jobsdb._finish_time(j)
    cause = j.get("overrun_cause")
    cause_ok = isinstance(cause, str) and len(cause.strip()) >= 12
    done_shapes[("est", type(j.get("est_min")).__name__,
                 "readable" if est is not None else "unreadable")] += 1
    done_shapes[("start", "readable" if start is not None
                 else "unreadable")] += 1
    done_shapes[("finish", "readable" if finish is not None
                 else "unreadable")] += 1
    done_shapes[("cause", type(cause).__name__,
                 "ok" if cause_ok else "absent-or-short")] += 1
    if est is None:
        unjudged["done est_min unreadable"] += 1
    elif start is None:
        unjudged["done start unreadable"] += 1
    elif finish is None:
        unjudged["done finish unreadable"] += 1
    elif finish <= start:
        unjudged["done finish<=start"] += 1
    else:
        judged.append((j, (finish - start) / 60.0, est, cause_ok, finish))

print("judged_done_measurable", len(judged))
print("named_unjudged", sum(unjudged.values()))
print("judged_plus_named", len(judged) + sum(unjudged.values()))
for k in sorted(unjudged):
    print("unjudged", k, unjudged[k])
for k in sorted(done_shapes, key=str):
    print("done_shape", k, done_shapes[k])

over = [(j, a, e, ok) for j, a, e, ok, _ in judged if a > e]
print("done_overrun", len(over))
print("done_overrun_with_cause", sum(1 for *_, ok in over if ok))
print("done_overrun_without_cause", sum(1 for *_, ok in over if not ok))
print("done_overrun_excess_min",
      round(sum(a - e for _, a, e, _ in over), 1))
print("done_in_estimate", len(judged) - len(over))

# Task window: finished 09:39-11:39 EST Dec 26 2026.
lo = jobsdb._finish_time({"finished_at": "2026-12-26T09:39:00-05:00"})
hi = jobsdb._finish_time({"finished_at": "2026-12-26T11:39:00-05:00"})
win = [(j, a, e, ok) for j, a, e, ok, f in judged if lo <= f <= hi]
w_over = [(j, a, e, ok) for j, a, e, ok in win if a > e]
print("window_done_measurable", len(win))
print("window_overrun", len(w_over))
print("window_overrun_excess_min",
      round(sum(a - e for _, a, e, _ in w_over), 1))
print("window_overrun_with_cause", sum(1 for *_, ok in w_over if ok))
for j, a, e, ok in sorted(w_over, key=lambda x: -(x[1] - x[2])):
    print("window_overrun_job", j["id"], j.get("kind"),
          "actual", round(a, 1), "est", e, "excess", round(a - e, 1),
          "cause_ok", ok)
