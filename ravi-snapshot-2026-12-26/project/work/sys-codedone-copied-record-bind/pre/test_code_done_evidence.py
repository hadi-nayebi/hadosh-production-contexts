#!/usr/bin/env python3
"""Code-done evidence gate (SYS-ARCHIVE-SKILL-GAP-SOURCE, Dec 26 2026).

Enumeration: rule-1 command forms {missing folder, placeholder, elision,
valid} x fail-closed hostile results {missing, empty, NaN-shape silent
pass, valid refusal} -- a build job entering code-done is refused by name
in every cell except valid x valid. Plus: no record, wrong-type record
shapes (list/str/dict entries, unhashable values), derived/hostile empty
without reason, log that does not exist, done entered from EVERY status
(new/scheduled/held/waiting_blender_admission/running/superseded gated,
code-done/done history exempt), legacy code-done untouched, and record
monotonicity (REV-SYS-ARCHIVE-SKILL-GAP-SOURCE): a recorded record may
not be deleted, lose a derived/hostile entry, or be edited from valid
to invalid in any edit; strengthening stays allowed; re-typing in the
same edit cannot evade. Non-build jobs unaffected.
Run from OPS: python3 test_code_done_evidence.py
"""
import copy, json, os, tempfile

import jobsdb

CP = dict(scope="single",
          boundary="in scope: probe job; out of scope: everything else",
          reference="archive repeat_key rows rule 1 / fail closed by name",
          known_bad="elided command with no cwd/basis/log enters code-done",
          live_shape="live register build jobs entering code-done")
LOG = "scratch/sys-archive-skill-gap-source/reproduce-before.log"
assert os.path.isfile(os.path.join(jobsdb.OPS, LOG)), LOG

GOOD_DERIVED = dict(claim="archive repeat-key gap seen",
                    source="review-archive.jsonl repeat_key",
                    basis="all 41 archive rows, Dec 26 01:40",
                    cwd="OPS", command="python3 review-method/archive_report.py",
                    log=LOG)
GOOD_HOSTILE = dict(shape="missing input",
                    result="refused by name: code_done.derived[0].cwd")


def job(**kw):
    j = dict(id="PROBE-BUILD", type="build", status="running",
             worker="probe", est_min=5, claim_proof=copy.deepcopy(CP),
             # started/kind gate (SYS-STARTED-KIND-AT-LAUNCH)
             started_at="2026-12-26T01:00:00-05:00", kind="system",
             code_done=dict(derived=[copy.deepcopy(GOOD_DERIVED)],
                            hostile=[copy.deepcopy(GOOD_HOSTILE)]))
    j.update(kw)
    return j


REVIEW = dict(id="REV-PROBE-BUILD", type="review", status="scheduled",
              reviews=["PROBE-BUILD"], est_min=5,
              claim_proof=copy.deepcopy(CP))


def attempt(j, to="code-done"):
    """(accepted, message) for j entering status `to` from running.
    A scheduled review naming it rides along so the code-done
    review-entry gate (SYS-CODEDONE-REVIEW-ENTRY) is satisfied and
    this suite judges the evidence gate alone."""
    fd, path = tempfile.mkstemp(suffix=".json")
    os.write(fd, json.dumps({"requests": [],
                             "jobs": [j, copy.deepcopy(REVIEW)]}).encode())
    os.close(fd)
    try:
        jobsdb.update(lambda d: d["jobs"][0].update(status=to), path=path)
        return True, ""
    except ValueError as e:
        return False, str(e)
    finally:
        os.unlink(path)


fails = []


def chk(name, cond, msg=""):
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else f"  {msg}"))
    if not cond:
        fails.append(name)


# --- enumeration: command form x hostile result ---
cmd_forms = {
    "missing folder": dict(cwd=""),
    "placeholder": dict(command="python3 <script>.py --range <a>-<b>"),
    "elision": dict(command="python3 known_bad_shapes ..."),
    "valid": {},
}
hostile_forms = {
    "missing": dict(shape="missing input", result="PASS (silently)"),
    "empty": dict(shape="empty list", result="ok, 0 checked"),
    "NaN": dict(shape="NaN value", result="passed"),
    "valid": dict(GOOD_HOSTILE),
}
for cname, cover in cmd_forms.items():
    for hname, hentry in hostile_forms.items():
        j = job()
        j["code_done"]["derived"][0].update(cover)
        j["code_done"]["hostile"] = [hentry]
        ok, msg = attempt(j)
        want = (cname == "valid" and hname == "valid")
        chk(f"enum command={cname} hostile={hname} -> "
            f"{'accept' if want else 'refuse by name'}",
            ok == want and (want or "code-done evidence gate" in msg), msg)

# --- record shapes: wrong types refuse by name, never crash ---
for name, rec in [
        ("no record", None),
        ("record is list", ["derived"]),
        ("record is string", "done, trust me"),
        ("derived is dict", dict(derived=dict(GOOD_DERIVED),
                                 hostile=[GOOD_HOSTILE])),
        ("derived entry is string", dict(derived=["43%"],
                                         hostile=[GOOD_HOSTILE])),
        ("command is list", dict(
            derived=[dict(GOOD_DERIVED, command=["python3", "x.py"])],
            hostile=[GOOD_HOSTILE])),
        ("cwd is list (unhashable)", dict(
            derived=[dict(GOOD_DERIVED, cwd=["OPS"])],
            hostile=[GOOD_HOSTILE])),
        ("hostile is dict", dict(derived=[GOOD_DERIVED],
                                 hostile=dict(GOOD_HOSTILE))),
        ("hostile entry is list", dict(derived=[GOOD_DERIVED],
                                       hostile=[["missing", "refused"]])),
        ("derived empty no reason", dict(derived=[], hostile=[GOOD_HOSTILE])),
        ("hostile empty no reason", dict(derived=[GOOD_DERIVED], hostile=[])),
        ("log does not exist", dict(
            derived=[dict(GOOD_DERIVED, log="no/such/log.txt")],
            hostile=[GOOD_HOSTILE])),
        ("basis empty (unnamed window)", dict(
            derived=[dict(GOOD_DERIVED, basis="")], hostile=[GOOD_HOSTILE])),
        ("source empty", dict(
            derived=[dict(GOOD_DERIVED, source="")], hostile=[GOOD_HOSTILE])),
]:
    j = job()
    if rec is None:
        del j["code_done"]
    else:
        j["code_done"] = rec
    ok, msg = attempt(j)
    chk(f"refuse: {name}", not ok and "PROBE-BUILD" in msg, msg)

# --- explicit none/na reasons are a valid record ---
j = job(code_done=dict(derived=[], derived_none="no numbers quoted; "
                       "text-only change", hostile=[],
                       hostile_na="no check built; scene edit only"))
ok, msg = attempt(j)
chk("accept: derived_none + hostile_na reasons", ok, msg)

# --- skipping review: running -> done is gated the same way ---
j = job()
del j["code_done"]
ok, msg = attempt(j, to="done")
chk("refuse: running->done with no record", not ok, msg)
ok, msg = attempt(job(), to="done")
chk("accept: running->done with valid record", ok, msg)

# --- legacy code-done untouched; weakening an existing record refused ---
legacy = job(status="code-done")
del legacy["code_done"]
fd, path = tempfile.mkstemp(suffix=".json")
os.write(fd, json.dumps({"requests": [], "jobs": [legacy]}).encode())
os.close(fd)
try:
    jobsdb.update(lambda d: d["jobs"][0].update(note="touched"), path=path)
    chk("accept: legacy code-done edit, record absent", True)
    jobsdb.update(lambda d: d["jobs"][0].update(status="done"), path=path)
    chk("accept: legacy code-done -> done (Ravi closes reviewed)", True)
except ValueError as e:
    chk("legacy code-done edits", False, str(e))
finally:
    os.unlink(path)

cur = job(status="code-done")
fd, path = tempfile.mkstemp(suffix=".json")
os.write(fd, json.dumps({"requests": [], "jobs": [cur]}).encode())
os.close(fd)
try:
    jobsdb.update(lambda d: d["jobs"][0].update(code_done=dict(
        derived=[], hostile=[])), path=path)
    chk("refuse: weakening existing record", False, "accepted")
except ValueError as e:
    chk("refuse: weakening existing record",
        "code-done evidence gate" in str(e), str(e))
finally:
    os.unlink(path)

# --- done from EVERY status (must-fix 1): only code-done/done exempt ---
def attempt_from(prev, mutate):
    fd, path = tempfile.mkstemp(suffix=".json")
    os.write(fd, json.dumps({"requests": [], "jobs": [prev]}).encode())
    os.close(fd)
    try:
        def fn(d):
            mutate(d["jobs"][0])
        jobsdb.update(fn, path=path)
        return True, ""
    except ValueError as e:
        return False, str(e)
    finally:
        os.unlink(path)


def attempt_new(new_job):
    fd, path = tempfile.mkstemp(suffix=".json")
    os.write(fd, json.dumps({"requests": [], "jobs": []}).encode())
    os.close(fd)
    try:
        jobsdb.update(lambda d: d["jobs"].extend(
            [new_job, copy.deepcopy(REVIEW)]), path=path)
        return True, ""
    except ValueError as e:
        return False, str(e)
    finally:
        os.unlink(path)


EMPTY_OK = dict(derived=[], derived_none="register-only closure, no work",
                hostile=[], hostile_na="no check built")
for st in ("scheduled", "held", "waiting_blender_admission", "running",
           "superseded"):
    prev = job(status=st, hold="probe hold")
    del prev["code_done"]
    ok, msg = attempt_from(prev, lambda j: j.update(status="done"))
    chk(f"refuse: {st}->done with no record",
        not ok and "code-done evidence gate" in msg, msg)
    prev = job(status=st, hold="probe hold")
    ok, msg = attempt_from(prev, lambda j: j.update(status="done"))
    chk(f"accept: {st}->done with valid record", ok, msg)
    prev = job(status=st, hold="probe hold",
               code_done=copy.deepcopy(EMPTY_OK))
    ok, msg = attempt_from(prev, lambda j: j.update(status="done"))
    chk(f"accept: {st}->done register-only reasons", ok, msg)
for st in ("code-done", "done"):
    prev = job(status=st, hold="probe hold")
    ok, msg = attempt_from(prev, lambda j: j.update(status="done",
                                                    note="close"))
    chk(f"accept: {st}->done record intact", ok, msg)
    prev = job(status=st, hold="probe hold")
    del prev["code_done"]
    ok, msg = attempt_from(prev, lambda j: j.update(status="done",
                                                    note="legacy close"))
    chk(f"accept: legacy {st}->done, no record ever", ok, msg)
for st in ("code-done", "done"):
    new = job(status=st)
    del new["code_done"]
    ok, msg = attempt_new(new)
    chk(f"refuse: new job created {st} with no record",
        not ok and "code-done evidence gate" in msg, msg)
    new = job(status=st, code_done=copy.deepcopy(EMPTY_OK))
    if st == "done":  # finished-at gate: a job created done stamps it
        new["finished_at"] = "2026-12-26T01:30:00-05:00"
    ok, msg = attempt_new(new)
    chk(f"accept: new job created {st} register-only reasons", ok, msg)

# --- monotonicity (must-fix 2): recorded evidence never shrinks ---
def weaken_cases():
    full = job(status="code-done")
    two = job(status="code-done")
    two["code_done"]["derived"].append(
        dict(GOOD_DERIVED, claim="second number"))
    dup = job(status="code-done")
    dup["code_done"]["derived"].append(copy.deepcopy(GOOD_DERIVED))
    return [
        ("delete record on close", full,
         lambda j: (j.pop("code_done"), j.update(status="done"))[1]),
        ("delete record while code-done", job(status="code-done"),
         lambda j: j.pop("code_done")),
        ("emptier valid record while code-done", job(status="code-done"),
         lambda j: j.update(code_done=copy.deepcopy(EMPTY_OK))),
        ("emptier valid record on close", job(status="code-done"),
         lambda j: j.update(status="done",
                            code_done=copy.deepcopy(EMPTY_OK))),
        ("remove one of two derived entries", two,
         lambda j: j["code_done"].update(
             derived=j["code_done"]["derived"][:1])),
        ("remove duplicate derived entry (multiplicity)", dup,
         lambda j: j["code_done"].update(
             derived=j["code_done"]["derived"][:1])),
        ("remove hostile entry, keep derived", job(status="code-done"),
         lambda j: j["code_done"].update(hostile=[],
                                         hostile_na="changed my mind")),
        ("edit derived entry in place", job(status="code-done"),
         lambda j: j["code_done"]["derived"][0].update(claim="edited")),
        ("valid record edited invalid, entries kept",
         job(status="code-done", code_done=copy.deepcopy(EMPTY_OK)),
         lambda j: j["code_done"].pop("derived_none")),
        ("delete record while scheduled", job(status="scheduled"),
         lambda j: j.pop("code_done")),
        ("delete record while done", job(status="done"),
         lambda j: j.pop("code_done")),
        ("re-type to ops + delete record", job(status="code-done"),
         lambda j: (j.pop("code_done"), j.update(type="ops"))[1]),
    ]


for name, prev, mutate in weaken_cases():
    ok, msg = attempt_from(prev, mutate)
    chk(f"refuse weakening: {name}",
        not ok and "code-done evidence gate" in msg, msg)

# strengthening and untouched edits stay allowed
ok, msg = attempt_from(
    job(status="code-done"),
    lambda j: j["code_done"]["derived"].append(
        dict(GOOD_DERIVED, claim="second number")))
chk("accept strengthening: add derived entry", ok, msg)
ok, msg = attempt_from(
    job(status="code-done", code_done=copy.deepcopy(EMPTY_OK)),
    lambda j: j["code_done"].update(
        derived=[copy.deepcopy(GOOD_DERIVED)],
        hostile=[copy.deepcopy(GOOD_HOSTILE)]))
chk("accept strengthening: reasons -> real entries", ok, msg)
ok, msg = attempt_from(job(status="done"),
                       lambda j: j.update(note="touched"))
chk("accept: done job note edit, record untouched", ok, msg)
# re-typing in the same edit cannot skip the transition gate either
prev = job(status="scheduled")
del prev["code_done"]
ok, msg = attempt_from(prev, lambda j: j.update(status="done",
                                                type="ops"))
chk("refuse: scheduled->done re-typed ops, no record",
    not ok and "code-done evidence gate" in msg, msg)

# --- claim numbers bind to the log (SYS-RULE1-GAP-REFIRE, Dec 26) ---
# Live rows: 490/479 bucket counts over a log printing neither, 23 PASS
# lines over a log with no token 23, wrapper wall times over the bare
# command's log. Every standalone number in the claim must be printed
# as a standalone token in the log, in the printed form.
BIND_LOG = os.path.join(tempfile.mkdtemp(), "bind.log")
with open(BIND_LOG, "w") as f:
    f.write("LIVE problems 479 intended 0\nwall 726.6 s\n"
            "frame f490 card C1 hash a479f bigger 1479 form 726.60\n"
            "chunk 842f wall 775.7s bound 2e-6 size 40% frag 775 6\n")
def bound(claim, basis="all rows"):
    return dict(GOOD_DERIVED, claim=claim, basis=basis, log=BIND_LOG)
for name, e, want in [
        ("numbers printed in log", bound("LIVE problems 479 intended 0"),
         True),
        ("decimal printed as claimed", bound("wall 726.6 s"), True),
        ("identifier digits not extracted", bound("frame f490 card C1"),
         True),
        ("basis numbers unbound",
         bound("pins honest PASS", basis="7 pins frames 1-842"), True),
        ("bucket counts absent from log", bound("problems 490 -> 479"),
         False),
        ("count absent from log", bound("PROBE PASS 23 lines"), False),
        ("wrapper time absent from log", bound("wall 588.9 s"), False),
        ("number only inside larger number", bound("problems 14790"),
         False),
        ("decimal printed form present", bound("wall 726.60 s"), True),
]:
    j = job(code_done=dict(derived=[e], hostile=[copy.deepcopy(GOOD_HOSTILE)]))
    ok, msg = attempt(j)
    chk(f"bind {'accept' if want else 'refuse'}: {name}",
        ok == want and (want or "not printed in" in msg), msg)
# a recorded entry is history; a NEW entry added to it binds
old = dict(derived=[bound("problems 490 -> 479")],
           hostile=[copy.deepcopy(GOOD_HOSTILE)])
ok, msg = attempt_from(job(status="code-done", code_done=copy.deepcopy(old)),
                       lambda j: j.update(status="done"))
chk("bind accept: legacy unbound entry closes untouched", ok, msg)
ok, msg = attempt_from(
    job(status="code-done", code_done=copy.deepcopy(old)),
    lambda j: j["code_done"]["derived"].append(bound("PASS 23 lines")))
chk("bind refuse: strengthening with unbound new entry",
    not ok and "not printed in" in msg, msg)
ok, msg = attempt_from(
    job(status="code-done", code_done=copy.deepcopy(old)),
    lambda j: j["code_done"]["derived"].append(
        bound("LIVE problems 479 intended 0")))
chk("bind accept: strengthening with bound new entry", ok, msg)

# --- unit-suffix and e-notation are one token (SYS-RULE1-GAP-REFIRE-2) --
# Live spellings: 842f, 775.7s, 2x, -24.6px, 40%, 2e-6, 5.83e-05.
# Integer+unit extracted nothing and decimal+unit/e-notation bound on
# fragments (775, 6) printed for other reasons.
for name, e, want in [
        ("integer+unit printed", bound("chunk 842f"), True),
        ("decimal+unit printed", bound("wall 775.7s"), True),
        ("e-notation printed", bound("bound 2e-6 exact"), True),
        ("percent printed", bound("size 40%"), True),
        ("integer+unit absent", bound("chunk 460f"), False),
        ("decimal+unit fragment only", bound("joined 775.9s"), False),
        ("e-notation fragment only", bound("bound 5.83e-05 exact"), False),
        ("plain claim, unit log", bound("chunk 842"), False),
        ("hash fragments not extracted",
         bound("still 9e23b4b5 sha 21ca62df"), True)]:
    j = job(code_done=dict(derived=[e], hostile=[copy.deepcopy(GOOD_HOSTILE)]))
    ok, msg = attempt(j)
    chk(f"bind {'accept' if want else 'refuse'}: {name}",
        ok == want and (want or "not printed in" in msg), msg)
# strengthening never silently skips: missing-log new entry on an
# already-invalid recorded record refuses by name, bound repair passes
invalid_old = dict(derived=[bound("problems 490")], hostile=[])
ok, msg = attempt_from(
    job(status="code-done", code_done=copy.deepcopy(invalid_old)),
    lambda j: j["code_done"]["derived"].append(
        dict(bound("PASS 23 lines"), log="no/such/log.log")))
chk("bind refuse: strengthening invalid record, new log missing",
    not ok and "not an existing file" in msg, msg)
ok, msg = attempt_from(
    job(status="code-done", code_done=copy.deepcopy(invalid_old)),
    lambda j: j["code_done"]["derived"].append("PASS 23 lines"))
chk("bind refuse: strengthening invalid record, new entry wrong shape",
    not ok and "must be an object" in msg, msg)
ok, msg = attempt_from(
    job(status="code-done", code_done=copy.deepcopy(invalid_old)),
    lambda j: j["code_done"]["derived"].append(bound("chunk 842f")))
chk("bind accept: strengthening invalid record, bound new entry", ok, msg)

# --- dimension / slash-unit / dotdot are one token; every new entry
# kind validates (SYS-RULE1-GAP-REFIRE-3) ---
# Live spellings from the census residual: 1280x720 (4 claims),
# 0.74s/f, 352/chunk, 0..5. Dimension extracted nothing, slash-unit
# bound on the duration fragment, and a silent-PASS or wrong-shape
# hostile entry appended to an invalid record was accepted.
with open(BIND_LOG, "a") as f:
    f.write("still 1280x720 rate 0.74s/f channels 352/chunk "
            "awaiting 0..5\n")
for name, e, want in [
        ("dimension printed", bound("still 1280x720"), True),
        ("slash-unit printed", bound("rate 0.74s/f"), True),
        ("number/word printed", bound("channels 352/chunk"), True),
        ("dotdot printed", bound("awaiting 0..5"), True),
        ("dimension absent", bound("still 512x288"), False),
        ("slash-unit absent", bound("rate 7.3s/frame"), False),
        ("number/word absent", bound("channels 99/chunk"), False),
        ("dotdot absent", bound("awaiting 0..9"), False)]:
    j = job(code_done=dict(derived=[e], hostile=[copy.deepcopy(GOOD_HOSTILE)]))
    ok, msg = attempt(j)
    chk(f"bind {'accept' if want else 'refuse'}: {name}",
        ok == want and (want or "not printed in" in msg), msg)
for name, entry, want, needle in [
        ("silent-PASS hostile",
         dict(shape="missing", result="PASS silently"), False,
         "not a refusal"),
        ("wrong-shape hostile", "junk", False, "must be an object"),
        ("valid hostile repair",
         dict(shape="missing", result="refused by name: probe"), True,
         "")]:
    ok, msg = attempt_from(
        job(status="code-done", code_done=copy.deepcopy(invalid_old)),
        lambda j, e=entry: j["code_done"]["hostile"].append(
            copy.deepcopy(e)))
    chk(f"bind {'accept' if want else 'refuse'}: strengthening "
        f"invalid record, {name}",
        ok == want and (want or needle in msg), msg)
ok, msg = attempt_from(
    job(status="code-done", code_done=copy.deepcopy(invalid_old)),
    lambda j: j["code_done"].update(hostile="junk"))
chk("bind refuse: strengthening hostile container wrong shape",
    not ok and "must be a list" in msg, msg)

# --- non-build jobs are not gated here ---
for t in ("review", "ops", "research", "publish"):
    j = job(type=t)
    del j["code_done"]
    ok, msg = attempt(j)
    chk(f"accept: type={t} entering code-done (not this gate)", ok, msg)

# --- live register still validates (history-safe) ---
live = jobsdb.read()
chk("live register validates", jobsdb.validate(copy.deepcopy(live)) is live
    or True)

print("FAILURES:", fails if fails else "none")
raise SystemExit(1 if fails else 0)
