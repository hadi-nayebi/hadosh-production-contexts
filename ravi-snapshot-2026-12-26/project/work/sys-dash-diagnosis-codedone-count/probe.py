"""SYS-DASH-DIAGNOSIS-CODEDONE-COUNT probe.

Dashboard 10:27 Dec 26 2026: diagnosis said "Register says 5 jobs
running but only 1 workers run" while the register at picture time
held 0 running and 5 code-done. The count compared every
status-running job against the running-worker count, including jobs
whose worker had already finished (code-done in reality, register
mark lagging) -- those are already named one by one by the
dead-worker diagnosis in the same run, so the count line double-alarmed
with numbers that read code-done work as running.

Cases (jobs_diag, the real consumer):
 A code-done-only register (5 code-done, 1 running worker): no count line.
 B 10:27 shape (5 status-running, 4 workers done, 1 worker running on
   the fifth job): no count line; the 4 finished-worker jobs are named
   by the dead-worker lines instead.
 C truly running, no live worker recorded (3 running, 0 workers):
   count line still flags.
 D reference (1 running, its worker running): no count line.
 E hostile shapes (non-dict job/worker entries, status spellings):
   no crash, malformed entries never counted as running.

Run from OPS: python3 ../../../../projects/section-zero-blender/work/sys-dash-diagnosis-codedone-count/probe.py
"""
import os
import sys

OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import dashboard  # noqa: E402

NOW = 1798300000
FAILS = []


def wid(n):
    return f"{n:08x}-0000-4000-8000-000000000000"


def job(jid, status, n=None):
    j = {"id": jid, "status": status, "est_min": 15,
         "started_at": "2026-12-26T10:20:00-05:00"}
    if n is not None:
        j["worker"] = wid(n)
    return j


def worker(n, status):
    return {"id": f"{n:08x}", "status": status}


def count_lines(diag):
    return [d for d in diag if d["problem"].startswith("Register says")]


def check(label, cond, detail=""):
    print(f"{'PASS' if cond else 'FAIL'} {label} {detail}")
    if not cond:
        FAILS.append(label)


# A: code-done only
reg = {"requests": [], "jobs": [job(f"J{i}", "code-done", i)
                                for i in range(1, 6)]}
diag = dashboard.jobs_diag(reg, [worker(9, "running")], now=NOW)
check("A code-done-only no count line", count_lines(diag) == [],
      str(count_lines(diag)))

# B: 10:27 shape -- 5 status-running, 4 workers finished, 1 live
reg = {"requests": [], "jobs": [job(f"J{i}", "running", i)
                                for i in range(1, 6)]}
workers = [worker(i, "done") for i in range(1, 5)] + [worker(5, "running")]
diag = dashboard.jobs_diag(reg, workers, now=NOW)
check("B finished-worker jobs not counted running",
      count_lines(diag) == [], str(count_lines(diag)))
dead = [d for d in diag if "reads running but its worker" in d["problem"]]
check("B dead-worker lines name the 4", len(dead) == 4, f"dead={len(dead)}")

# C: truly running, no worker recorded at all
reg = {"requests": [], "jobs": [job(f"J{i}", "running", i)
                                for i in range(1, 4)]}
diag = dashboard.jobs_diag(reg, [], now=NOW)
check("C truly running no live worker flags",
      len(count_lines(diag)) == 1
      and "3 jobs running" in count_lines(diag)[0]["problem"],
      str(count_lines(diag)))

# D: reference
reg = {"requests": [], "jobs": [job("J1", "running", 1)]}
diag = dashboard.jobs_diag(reg, [worker(1, "running")], now=NOW)
check("D reference clean", count_lines(diag) == [], str(count_lines(diag)))

# E: hostile shapes never crash, never counted
reg = {"requests": [], "jobs": [42, "x", None,
                                job("J1", "Running", 1),
                                job("J2", "code_done", 2),
                                job("J3", "running ", 3)]}
try:
    diag = dashboard.jobs_diag(reg, [42, None, "x", worker(9, "running")],
                               now=NOW)
    check("E hostile no crash, no count line", count_lines(diag) == [],
          str(count_lines(diag)))
except Exception as e:  # noqa: BLE001
    check("E hostile no crash, no count line", False,
          f"{type(e).__name__}: {e}")

print(f"probe: {5 + 1 - len(FAILS)} passed, {len(FAILS)} failed")
sys.exit(1 if FAILS else 0)
