#!/usr/bin/env python3
"""Known-bad probe: code-done gate deadlock on a copied code_done record
(SYS-CODEDONE-COPIED-RECORD-BIND, Dec 26 2026).

Live shape: U3-COMPARE-HARDEN-2 was registered deep-copied from
U3-COMPARE-HARDEN including its code_done record; claim numbers 13,
352/chunk, 7 are not printed in the round-1 logs, transition binding
re-judges every entry, and monotonicity forbids editing/removing the
copied entries -- code-done is unreachable even with the redo's own
bound entries appended.

Want (after fix): entries bind when first recorded (new job, or first
record on an existing job); the transition binds only entries new in
that edit; entering with zero new entries over a record whose entries
do not bind still refuses by name (append this job's own bound
entries). Run from OPS: python3 <this file>. Prints PASS/FAIL per
case; exit 1 if any case differs from want.
"""
import copy, json, os, sys, tempfile

sys.path.insert(0, os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import jobsdb

CP = dict(scope="single",
          boundary="in scope: probe job; out of scope: everything else",
          reference="U3-COMPARE-HARDEN-2 code-done refusal Dec 26 2026",
          known_bad="copied record, claim 13 not printed in its log",
          live_shape="held build job carrying a copied code_done record")

LOG = os.path.join(tempfile.mkdtemp(), "bind.log")
with open(LOG, "w") as f:
    f.write("LIVE problems 479 intended 0\n")

def derived(claim):
    return dict(claim=claim, source="probe log", basis="probe rows",
                cwd="OPS", command="python3 jobsdb.py check", log=LOG)

COPIED = dict(derived=[derived("probes: 13 silent PASS before")],
              hostile=[dict(shape="missing input",
                            result="refused by name: probe")])
BOUND = dict(derived=[derived("LIVE problems 479 intended 0")],
             hostile=[dict(shape="missing input",
                           result="refused by name: probe")])
OWN_DERIVED = derived("LIVE problems 479 intended 0")
OWN_HOSTILE = dict(shape="empty input", result="refused by name: probe2")

def job(**kw):
    j = dict(id="PROBE-BUILD", type="build", status="running",
             worker="probe", est_min=5, claim_proof=copy.deepcopy(CP),
             started_at="2026-12-26T01:00:00-05:00", kind="system",
             hold="probe hold: waiting on the copied-record gate fix")
    j.update(kw)
    return j

REVIEW = dict(id="REV-PROBE-BUILD", type="review", status="scheduled",
              reviews=["PROBE-BUILD"], est_min=5,
              claim_proof=copy.deepcopy(CP))

def run(before_jobs, mutate):
    fd, path = tempfile.mkstemp(suffix=".json")
    os.write(fd, json.dumps({"requests": [], "jobs": before_jobs}).encode())
    os.close(fd)
    try:
        jobsdb.update(mutate, path=path)
        return True, ""
    except ValueError as e:
        return False, str(e)
    finally:
        os.unlink(path)

def with_review(j):
    return [j, copy.deepcopy(REVIEW)]

# the round-1 job the copied record came from, present in the register
SOURCE = job(id="PROBE-SOURCE", status="done",
             code_done=copy.deepcopy(COPIED),
             finished_at="2026-12-26T02:00:00-05:00")

def with_source_review(j):
    return [j, copy.deepcopy(SOURCE), copy.deepcopy(REVIEW)]

fails = []
def chk(name, got, want, msg=""):
    ok = got == want
    print(("PASS " if ok else "FAIL ") + name +
          f" (got {'accept' if got else 'refuse'}, "
          f"want {'accept' if want else 'refuse'})" +
          ("" if ok else f"  {msg[:300]}"))
    if not ok:
        fails.append(name)

# A: the deadlock -- copied record, own bound entries appended in the
# same edit as held -> code-done
def mut_a(d):
    j = d["jobs"][0]
    j["code_done"]["derived"].append(copy.deepcopy(OWN_DERIVED))
    j["code_done"]["hostile"].append(copy.deepcopy(OWN_HOSTILE))
    j["status"] = "code-done"
ok, msg = run(with_source_review(job(status="held",
                              code_done=copy.deepcopy(COPIED))), mut_a)
chk("A copied record + own bound entries + code-done", ok, True, msg)

# B: append own bound entries while held, then code-done unchanged
fd, path = tempfile.mkstemp(suffix=".json")
os.write(fd, json.dumps({"requests": [], "jobs": with_source_review(
    job(status="held", code_done=copy.deepcopy(COPIED)))}).encode())
os.close(fd)
try:
    def mut_b1(d):
        d["jobs"][0]["code_done"]["derived"].append(
            copy.deepcopy(OWN_DERIVED))
    jobsdb.update(mut_b1, path=path)
    ok1, msg1 = True, ""
except ValueError as e:
    ok1, msg1 = False, str(e)
chk("B1 copied record + append own bound entry while held", ok1, True, msg1)
try:
    jobsdb.update(lambda d: d["jobs"][0].update(status="code-done"),
                  path=path)
    ok2, msg2 = True, ""
except ValueError as e:
    ok2, msg2 = False, str(e)
finally:
    os.unlink(path)
chk("B2 then code-done unchanged", ok2, True, msg2)

# C: new job created scheduled carrying a copied unbound record
ok, msg = run([], lambda d: d["jobs"].append(
    job(status="scheduled", code_done=copy.deepcopy(COPIED))))
chk("C new scheduled job with copied unbound record", ok, False, msg)

# D: existing running job, first record added unbound
ok, msg = run([job()], lambda d: d["jobs"][0].update(
    code_done=copy.deepcopy(COPIED)))
chk("D first record added unbound while running", ok, False, msg)

# E: new job created scheduled with a bound record
ok, msg = run([], lambda d: d["jobs"].append(
    job(status="scheduled", code_done=copy.deepcopy(BOUND))))
chk("E new scheduled job with bound record", ok, True, msg)

# F: first record bound while running, then code-done unchanged
fd, path = tempfile.mkstemp(suffix=".json")
os.write(fd, json.dumps({"requests": [],
                         "jobs": with_review(job())}).encode())
os.close(fd)
try:
    jobsdb.update(lambda d: d["jobs"][0].update(
        code_done=copy.deepcopy(BOUND)), path=path)
    jobsdb.update(lambda d: d["jobs"][0].update(status="code-done"),
                  path=path)
    ok, msg = True, ""
except ValueError as e:
    ok, msg = False, str(e)
finally:
    os.unlink(path)
chk("F bound first record, then code-done", ok, True, msg)

# G: unbound record added in the same edit as code-done
ok, msg = run(with_review(job()), lambda d: d["jobs"][0].update(
    status="code-done", code_done=copy.deepcopy(COPIED)))
chk("G unbound record + code-done same edit", ok, False, msg)

# H: unbound entry appended in the same edit as code-done
def mut_h(d):
    d["jobs"][0]["code_done"]["derived"].append(
        derived("PASS 23 lines"))
    d["jobs"][0]["status"] = "code-done"
ok, msg = run(with_review(job(code_done=copy.deepcopy(BOUND))), mut_h)
chk("H unbound new entry + code-done same edit", ok, False, msg)

# I: copied record, code-done with zero new entries
ok, msg = run(with_source_review(job(status="held",
                              code_done=copy.deepcopy(COPIED))),
              lambda d: d["jobs"][0].update(status="code-done"))
chk("I copied record, code-done, zero new entries", ok, False, msg)

# J/K/L: first record wrong shape / silent hostile / empty-no-reason
ok, msg = run([job()], lambda d: d["jobs"][0].update(
    code_done="done, trust me"))
chk("J first record is a string", ok, False, msg)
silent = dict(derived=[copy.deepcopy(OWN_DERIVED)],
              hostile=[dict(shape="missing", result="PASS silently")])
ok, msg = run([job()], lambda d: d["jobs"][0].update(
    code_done=copy.deepcopy(silent)))
chk("K first record silent-PASS hostile", ok, False, msg)
empty = dict(derived=[], hostile=[copy.deepcopy(OWN_HOSTILE)])
ok, msg = run([job()], lambda d: d["jobs"][0].update(
    code_done=copy.deepcopy(empty)))
chk("L first record derived empty, no reason", ok, False, msg)

# M: new held job with silent-hostile record
ok, msg = run([], lambda d: d["jobs"].append(
    job(status="held", code_done=copy.deepcopy(silent))))
chk("M new held job, silent-hostile record", ok, False, msg)

# N: copied record, own bound hostile only, code-done (evidence floor)
def mut_n(d):
    d["jobs"][0]["code_done"]["hostile"].append(
        copy.deepcopy(OWN_HOSTILE))
    d["jobs"][0]["status"] = "code-done"
ok, msg = run(with_source_review(job(status="held",
                              code_done=copy.deepcopy(COPIED))), mut_n)
chk("N copied record + own hostile only + code-done", ok, True, msg)

# O: removing the copied entry is still weakening
def mut_o(d):
    j = d["jobs"][0]
    j["code_done"] = copy.deepcopy(BOUND)
    j["status"] = "code-done"
ok, msg = run(with_source_review(job(status="held",
                              code_done=copy.deepcopy(COPIED))), mut_o)
chk("O copied entry removed + code-done", ok, False, msg)

# P: non-build job records unbound evidence (gate is build-only;
# named limit, census in README)
ok, msg = run([job(type="research")], lambda d: d["jobs"][0].update(
    code_done=copy.deepcopy(COPIED)))
chk("P research job first record unbound (build-only gate)", ok, True, msg)

# Q: legacy code-done with no record still closes
ok, msg = run([job(status="code-done")],
              lambda d: d["jobs"][0].update(status="done"))
chk("Q legacy code-done, no record, closes", ok, True, msg)

# R: bound record recorded before, code-done unchanged
ok, msg = run(with_review(job(code_done=copy.deepcopy(BOUND))),
              lambda d: d["jobs"][0].update(status="code-done"))
chk("R bound recorded record, code-done unchanged", ok, True, msg)

# S: live shape at the function edge -- the real held job, own bound
# entries appended, held -> code-done, judged by code_done_problems
live = jobsdb.read(os.path.join(jobsdb.OPS, "jobs.json"))
before = copy.deepcopy(live["jobs"])
after = copy.deepcopy(live)
for j in after["jobs"]:
    if j["id"] == "U3-COMPARE-HARDEN-2":
        j["code_done"]["derived"].append(copy.deepcopy(OWN_DERIVED))
        j["code_done"]["hostile"].append(copy.deepcopy(OWN_HOSTILE))
        j["status"] = "code-done"
probs = [p for p in jobsdb.code_done_problems(before, after)
         if p.startswith("U3-COMPARE-HARDEN-2")]
chk("S live U3-COMPARE-HARDEN-2 + own entries, no gate problems",
    not probs, True, "; ".join(probs))

# T: live pure copy -- U3-COMPARE-HARDEN-2 held -> code-done with
# zero new entries (its record is identical to round 1's, one entry
# binds) must still refuse: no entry is this job's own
before = copy.deepcopy(live["jobs"])
after = copy.deepcopy(live)
for j in after["jobs"]:
    if j["id"] == "U3-COMPARE-HARDEN-2":
        j["status"] = "code-done"
probs = [p for p in jobsdb.code_done_problems(before, after)
         if p.startswith("U3-COMPARE-HARDEN-2")]
chk("T live pure copy, code-done, zero new entries",
    bool(probs), True, "; ".join(probs))

# U: live record plus own hostile appended in an earlier edit, then
# code-done unchanged (the held-job flow) accepts
before = copy.deepcopy(live["jobs"])
for j in before:
    if j["id"] == "U3-COMPARE-HARDEN-2":
        j["code_done"]["hostile"].append(copy.deepcopy(OWN_HOSTILE))
after = {"jobs": copy.deepcopy(before)}
for j in after["jobs"]:
    if j["id"] == "U3-COMPARE-HARDEN-2":
        j["status"] = "code-done"
probs = [p for p in jobsdb.code_done_problems(before, after)
         if p.startswith("U3-COMPARE-HARDEN-2")]
chk("U live copied record + own hostile recorded earlier, code-done",
    not probs, True, "; ".join(probs))

print("FAILURES:", fails if fails else "none")
raise SystemExit(1 if fails else 0)
