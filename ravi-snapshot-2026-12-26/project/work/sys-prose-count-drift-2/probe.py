"""Known-bad probe for SYS-PROSE-COUNT-DRIFT-2.

Reviewer must-fix shapes (REV-SYS-PROSE-COUNT-DRIFT, plants.py):
(1) self-binding log: prose file declared as its own log (any
    spelling) binds every token to itself;
(2) files->none weakening: a valid bound files record replaced by
    claim none passes (validity-only monotonicity).
Plus the same class one step out: symlink/hardlink/absolute/../
spellings of the prose file as log, another declared prose file as
log, files->none on the entering edit and while running, and a
files record dropping a declared prose entry. Controls that must
stay accepted: bound files, none->files strengthening, files->files
adding an entry, none->none.
Run from PROJ: python3 work/sys-prose-count-drift-2/probe.py
"""
import os, shutil, sys, tempfile
OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import jobsdb
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
HERE = os.path.join(PROJ, "work/sys-prose-count-drift-2")
tmp = tempfile.mkdtemp(dir=HERE)
rel = os.path.relpath(tmp, PROJ)
readme = os.path.join(rel, "README.md")
other = os.path.join(rel, "OTHER.md")
log = os.path.join(rel, "run.log")
open(os.path.join(tmp, "README.md"), "w").write(
    "all other 48 rows, 7 dropped\n")
open(os.path.join(tmp, "OTHER.md"), "w").write(
    "all other 48 rows, 7 dropped\n")
open(os.path.join(tmp, "run.log"), "w").write("rows 48 dropped 7\n")
os.symlink(os.path.join(tmp, "README.md"), os.path.join(tmp, "link.log"))
os.link(os.path.join(tmp, "README.md"), os.path.join(tmp, "hard.log"))


def job(status="running", **kw):
    j = {"id": "PLANT", "type": "build", "status": status,
         "started_at": "2026-12-26T09:00:00-05:00", "kind": "system"}
    j.update(kw)
    return j


def attempt(prev, after):
    return jobsdb.prose_count_problems(prev, {"jobs": after})


def files(*entries):
    return {"files": list(entries)}


def entry(path, logs):
    return {"path": path, "cwd": "PROJ", "logs": logs, "exempt": []}


BOUND = files(entry(readme, [log]))
BOUND2 = files(entry(readme, [log]), entry(other, [log]))
NONE = {"claim": "none", "reason": "no prose"}
abs_readme = os.path.join(PROJ, readme)
dotdot = os.path.join(rel, "sub", "..", "README.md")
os.mkdir(os.path.join(tmp, "sub"))

# (name, problems, expect_refused)
cases = [
    ("self-log same spelling",
     attempt([job()], [job("code-done",
              prose_count_evidence=files(entry(readme, [readme])))]),
     True),
    ("self-log ./ spelling",
     attempt([job()], [job("code-done",
              prose_count_evidence=files(entry(readme,
                                               ["./" + readme])))]),
     True),
    ("self-log ../ spelling",
     attempt([job()], [job("code-done",
              prose_count_evidence=files(entry(readme, [dotdot])))]),
     True),
    ("self-log absolute spelling",
     attempt([job()], [job("code-done",
              prose_count_evidence=files(entry(readme,
                                               [abs_readme])))]),
     True),
    ("self-log symlink",
     attempt([job()], [job("code-done",
              prose_count_evidence=files(
                  entry(readme, [os.path.join(rel, "link.log")])))]),
     True),
    ("self-log hardlink",
     attempt([job()], [job("code-done",
              prose_count_evidence=files(
                  entry(readme, [os.path.join(rel, "hard.log")])))]),
     True),
    ("other declared prose as log",
     attempt([job()], [job("code-done",
              prose_count_evidence=files(entry(readme, [other]),
                                         entry(other, [log])))]),
     True),
    ("self-log beside a real log",
     attempt([job()], [job("code-done",
              prose_count_evidence=files(entry(readme,
                                               [log, readme])))]),
     True),
    ("files->none after entry",
     attempt([job("code-done", prose_count_evidence=BOUND)],
             [job("code-done", prose_count_evidence=NONE)]), True),
    ("files->none on entering edit",
     attempt([job(prose_count_evidence=BOUND)],
             [job("code-done", prose_count_evidence=NONE)]), True),
    ("files->none while running",
     attempt([job(prose_count_evidence=BOUND)],
             [job(prose_count_evidence=NONE)]), True),
    ("files->none entering done skipping code-done",
     attempt([job(prose_count_evidence=BOUND)],
             [job("done", prose_count_evidence=NONE)]), True),
    ("files drops a declared prose entry",
     attempt([job("code-done", prose_count_evidence=BOUND2)],
             [job("code-done", prose_count_evidence=BOUND)]), True),
    ("bound files control",
     attempt([job()], [job("code-done", prose_count_evidence=BOUND)]),
     False),
    ("none->files strengthening",
     attempt([job("code-done", prose_count_evidence=NONE)],
             [job("code-done", prose_count_evidence=BOUND)]), False),
    ("files->files adding an entry",
     attempt([job("code-done", prose_count_evidence=BOUND)],
             [job("code-done", prose_count_evidence=BOUND2)]), False),
    ("none->none new reason",
     attempt([job("code-done", prose_count_evidence=NONE)],
             [job("code-done", prose_count_evidence={
                 "claim": "none", "reason": "still no prose"})]),
     False),
    ("files record unchanged unrelated edit",
     attempt([job("code-done", prose_count_evidence=BOUND)],
             [job("done", prose_count_evidence=BOUND)]), False),
]
fails = 0
for name, probs, expect in cases:
    refused = bool(probs)
    ok = refused == expect
    fails += 0 if ok else 1
    detail = probs[0].replace(rel, "TMP").replace(tmp, "TMP") \
        if probs else ""
    print(f"{'PASS' if ok else 'FAIL'} {name} -> "
          f"{'REFUSED' if refused else 'ACCEPTED'}"
          f"{' ' + detail if detail else ''}")
print(f"PROBE PASS {len(cases) - fails} FAIL {fails}")
shutil.rmtree(tmp, ignore_errors=True)
sys.exit(1 if fails else 0)
