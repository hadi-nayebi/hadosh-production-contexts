#!/usr/bin/env python3
"""Mutant probe for SYS-UNSEEN-SPELLINGS-GAP. cwd = OPS. Temp copies only.

Each mutant must make the gap signal / census fail by name; the live
state must pass. A baseline that cannot re-fire is a silencer, not a fix.
"""
import json, os, shutil, subprocess, sys, tempfile

OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
WORK = os.path.expanduser(
    "~/workspace/projects/section-zero-blender/work/sys-unseen-spellings-gap")
KEY = "worker review critical unseen spellings"
fails = []

def check(name, cond, detail=""):
    print(f"{'PASS' if cond else 'FAIL'} {name} {detail}")
    if not cond:
        fails.append(name)

def run_archive(cwd):
    r = subprocess.run([sys.executable, "review-method/archive_report.py",
                        "--check"], cwd=cwd, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr

def make_temp():
    d = tempfile.mkdtemp(prefix="unseen-probe-")
    os.makedirs(os.path.join(d, "review-method"))
    for src, dst in [
            ("review-archive.jsonl", "review-archive.jsonl"),
            ("review-escapes.jsonl", "review-escapes.jsonl"),
            ("jobs.json", "jobs.json"),
            ("review-method/gap-baselines.json",
             "review-method/gap-baselines.json"),
            ("review-method/archive_report.py",
             "review-method/archive_report.py")]:
        shutil.copyfile(os.path.join(OPS, src), os.path.join(d, dst))
    return d

# Live state passes, no SKILL GAP line.
rc, out = run_archive(OPS)
check("live archive --check rc 0, no SKILL GAP",
      rc == 0 and "SKILL GAP" not in out, f"rc={rc}")
check("live GAP BASELINE unseen total 7, 0 since",
      "unseen spellings total 7, 0 since" in out)

# Mutant 1: baseline removed -> gap re-fires.
d = make_temp()
p = os.path.join(d, "review-method/gap-baselines.json")
b = json.load(open(p)); del b[KEY]; json.dump(b, open(p, "w"))
rc, out = run_archive(d)
check("baseline removed re-fires SKILL GAP unseen",
      "SKILL GAP: worker_review critical: unseen spellings seen 7" in out)
shutil.rmtree(d)

# Mutant 2: count_at_fix off by one -> BASELINE PROBLEM by name.
d = make_temp()
p = os.path.join(d, "review-method/gap-baselines.json")
b = json.load(open(p)); b[KEY]["count_at_fix"] = 6; json.dump(b, open(p, "w"))
rc, out = run_archive(d)
check("count_at_fix 6 refused by name",
      rc == 1 and "BASELINE PROBLEM" in out and "unseen" in out, f"rc={rc}")
shutil.rmtree(d)

# Mutant 3: three rows after the fix -> gap re-fires (behaviour proof).
d = make_temp()
row = {"t": "2026-12-26T09:30:00-05:00", "review": "REV-PROBE",
       "job": "SYS-UNSEEN-SPELLINGS-GAP", "finding": "probe unseen row",
       "why_archive": "probe", "repeat_key":
       "worker_review critical: unseen spellings",
       "disposition": "dropped", "reason": "probe"}
with open(os.path.join(d, "review-archive.jsonl"), "a") as f:
    for _ in range(3):
        f.write(json.dumps(row) + "\n")
rc, out = run_archive(d)
check("3 rows after fix re-fire SKILL GAP",
      "SKILL GAP" in out and "unseen spellings" in out)
shutil.rmtree(d)

# Mutant 4: pre-fix skill text -> census FAIL naming missing procedure.
env = dict(os.environ, SZ_SKILL=os.path.join(WORK, "pre/worker_review-SKILL.md"))
r = subprocess.run([sys.executable, os.path.join(WORK, "census.py")],
                   cwd=OPS, env=env, capture_output=True, text=True)
check("pre-fix skill census FAILs by name",
      r.returncode == 1 and "missing procedure" in r.stdout,
      f"rc={r.returncode}")

# Live census passes.
r = subprocess.run([sys.executable, os.path.join(WORK, "census.py")],
                   cwd=OPS, capture_output=True, text=True)
check("live census PASS", r.returncode == 0 and "CENSUS PASS" in r.stdout)

print(f"PROBE {'FAIL ' + str(fails) if fails else 'PASS'} "
      f"({6 - len(fails)}/6)")
sys.exit(1 if fails else 0)
