"""Reviewer plants for REV-SYS-CODEDONE-COPIED-RECORD-BIND-2.

Shapes the builder probe does not contain, through jobsdb.update on
temp registers (live U3 shape on a copy of the live register):
direct-entry bound copy (new job code-done / first record + done /
running->done), retype evasion, key-order-reversed copy, wrong-type
entries, duplicate-id source, type/status spelling variants, own
entry also in an after-only job, source record deleted same edit,
silent-PASS own hostile, own derived with missing log, and the live
U3-COMPARE-HARDEN-2 append-duplicate / append-own pair. Two
trivial-mutation shapes (padded result, extra field) are printed as
observed behaviour, not pass/fail: exact-equality identity is the
floor's definition and one unique entry beside a copy is the named
floor-not-sufficiency limit.
"""
import copy, json, os, sys, tempfile
OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import jobsdb

CP = dict(scope="single", boundary="in scope: probe; out of scope: rest",
          reference="REV-SYS-CODEDONE-COPIED-RECORD-BIND shortcut",
          known_bad="copied record enters with zero own entries",
          live_shape="held U3-COMPARE-HARDEN-2 copied record")
LOG = os.path.join(tempfile.mkdtemp(), "bind.log")
open(LOG, "w").write("LIVE problems 479 intended 0\n")


def derived(c):
    return dict(claim=c, source="probe", basis="rows", cwd="OPS",
                command="python3 jobsdb.py check", log=LOG)


BOUND = dict(derived=[derived("LIVE problems 479 intended 0")],
             hostile=[dict(shape="missing",
                           result="refused by name: probe")])
OWN_H = dict(shape="own", result="refused by name: own")


def job(**kw):
    j = dict(id="PROBE-BUILD", type="build", status="held", worker="p",
             est_min=5, claim_proof=copy.deepcopy(CP),
             started_at="2026-12-26T01:00:00-05:00", kind="system",
             hold="probe hold waiting gate")
    j.update(kw)
    return j


REV = dict(id="REV-PROBE-BUILD", type="review", status="scheduled",
           reviews=["PROBE-BUILD"], est_min=5,
           claim_proof=copy.deepcopy(CP))


def src(rec=BOUND, jid="PROBE-SOURCE"):
    return job(id=jid, status="done", code_done=copy.deepcopy(rec),
               finished_at="2026-12-26T02:00:00-05:00")


def run(before, mut):
    fd, path = tempfile.mkstemp(suffix=".json")
    os.write(fd, json.dumps({"requests": [], "jobs": before}).encode())
    os.close(fd)
    try:
        jobsdb.update(mut, path=path)
        return True, ""
    except ValueError as e:
        return False, str(e)
    except Exception as e:  # crash is a failure, named
        return False, f"CRASH {type(e).__name__}: {e}"
    finally:
        os.unlink(path)


fails = []


def chk(name, got, want, msg=""):
    print(("PASS " if got == want else "FAIL ") + name +
          f" got={'accept' if got else 'refuse'}" +
          f" want={'accept' if want else 'refuse'}" +
          ("" if got == want else " " + msg[:240]))
    if got != want or "CRASH" in msg:
        fails.append(name)


def seq(*fns):
    def mut(d):
        for f in fns:
            f(d)
    return mut


def enter(st="code-done"):
    return lambda d: d["jobs"][0].update(status=st)


# direct-entry copies: floor judged however the job arrives
ok, m = run([src(), copy.deepcopy(REV)],
            lambda d: d["jobs"].insert(
                0, job(status="code-done", code_done=copy.deepcopy(BOUND))))
chk("new job created code-done with bound copy", ok, False, m)
ok, m = run([job(), src(), copy.deepcopy(REV)],
            lambda d: d["jobs"][0].update(
                status="done", code_done=copy.deepcopy(BOUND),
                finished_at="2026-12-26T03:00:00-05:00"))
chk("first record bound copy + held->done", ok, False, m)
ok, m = run([job(status="running", code_done=copy.deepcopy(BOUND)),
             src(), copy.deepcopy(REV)],
            lambda d: d["jobs"][0].update(
                status="done", finished_at="2026-12-26T03:00:00-05:00"))
chk("bound copy running->done", ok, False, m)
ok, m = run([job(code_done=copy.deepcopy(BOUND)), src(),
             copy.deepcopy(REV)],
            lambda d: d["jobs"][0].update(status="code-done",
                                          type="ops"))
chk("retype build->ops in entering edit, bound copy", ok, False, m)

# identity: key order is not a new entry
rev_rec = dict(
    hostile=[dict(result="refused by name: probe", shape="missing")],
    derived=[dict(log=LOG, command="python3 jobsdb.py check",
                  cwd="OPS", basis="rows", source="probe",
                  claim="LIVE problems 479 intended 0")])
ok, m = run([job(code_done=rev_rec), src(), copy.deepcopy(REV)], enter())
chk("key-order-reversed copy", ok, False, m)

# wrong-type / unhashable shapes refuse by name, never crash
for name, rec in [
        ("hostile entry is a list",
         dict(derived=[], derived_none="x", hostile=[["missing"]])),
        ("derived entry is a string",
         dict(derived=["claim 479"], hostile=[],
              hostile_na="x")),
        ("derived container is a dict",
         dict(derived={"claim": "479"}, hostile=[OWN_H]))]:
    ok, m = run([job(code_done=copy.deepcopy(rec)), src(),
                 copy.deepcopy(REV)], enter())
    chk(name, ok, False, m)
    if "CRASH" in m:
        fails.append(name + " crashed")

# duplicate-id source renamed onto the entering job
ok, m = run([job(code_done=copy.deepcopy(BOUND)), src(),
             copy.deepcopy(REV)],
            seq(lambda d: d["jobs"][1].update(id="PROBE-BUILD"),
                enter()))
chk("source renamed to duplicate id same edit", ok, False, m)

# type/status spelling variants refuse at the vocabulary
ok, m = run([job(type=["build"], code_done=copy.deepcopy(BOUND)),
             src(), copy.deepcopy(REV)], enter())
chk("type as list ['build']", ok, False, m)
ok, m = run([job(code_done=copy.deepcopy(BOUND)), src(),
             copy.deepcopy(REV)], enter("code_done"))
chk("status spelling code_done", ok, False, m)

# own entry also present in an after-only job is not own
def after_only(d):
    d["jobs"][0]["code_done"]["hostile"].append(copy.deepcopy(OWN_H))
    d["jobs"][0]["status"] = "code-done"
    d["jobs"].append(src(dict(derived=[], derived_none="x",
                              hostile=[copy.deepcopy(OWN_H)]),
                         "PROBE-AFTER"))
ok, m = run([job(code_done=copy.deepcopy(BOUND)), src(),
             copy.deepcopy(REV)], after_only)
chk("own hostile also in after-only job", ok, False, m)

# source record deleted in the entering edit
ok, m = run([job(code_done=copy.deepcopy(BOUND)), src(),
             copy.deepcopy(REV)],
            seq(lambda d: d["jobs"][1].pop("code_done"), enter()))
chk("source record deleted same edit", ok, False, m)

# own entries that are not valid evidence do not meet the floor
ok, m = run([job(code_done=copy.deepcopy(BOUND)), src(),
             copy.deepcopy(REV)],
            seq(lambda d: d["jobs"][0]["code_done"]["hostile"].append(
                dict(shape="own", result="PASS silently")), enter()))
chk("own hostile silent PASS", ok, False, m)
bad_log = derived("own claim 479")
bad_log["log"] = "/nonexistent/bind.log"
rec = copy.deepcopy(BOUND)
rec["derived"].append(bad_log)
ok, m = run([job(code_done=rec), src(), copy.deepcopy(REV)], enter())
chk("own derived missing log recorded earlier", ok, False, m)

# trivial mutations: observed, floor definition is exact identity
for name, entry in [
        ("padded-result duplicate",
         dict(shape="missing", result=" refused by name: probe ")),
        ("extra-field duplicate",
         dict(shape="missing", result="refused by name: probe",
              note="x"))]:
    ok, m = run([job(code_done=copy.deepcopy(BOUND)), src(),
                 copy.deepcopy(REV)],
                seq(lambda d, e=entry:
                    d["jobs"][0]["code_done"]["hostile"].append(
                        copy.deepcopy(e)), enter()))
    print(f"OBSERVED {name} got={'accept' if ok else 'refuse'}")

# live U3 shape on a copy of the live register
live = json.load(open(os.path.join(OPS, "jobs.json")))
u3 = [j for j in live["jobs"] if j["id"] == "U3-COMPARE-HARDEN-2"][0]
dup = copy.deepcopy(u3["code_done"]["hostile"][0])


def live_run(entry):
    fd, path = tempfile.mkstemp(suffix=".json")
    os.write(fd, json.dumps(live).encode())
    os.close(fd)
    try:
        def mut(d):
            for j in d["jobs"]:
                if j["id"] == "U3-COMPARE-HARDEN-2":
                    j["code_done"]["hostile"].append(
                        copy.deepcopy(entry))
                    j["status"] = "code-done"
                    j.pop("held_reason", None)
        jobsdb.update(mut, path=path)
        return True, ""
    except ValueError as e:
        return False, str(e)
    finally:
        os.unlink(path)


ok, m = live_run(dup)
chk("live U3 append duplicate hostile + code-done", ok, False, m)
ok, m = live_run(dict(shape="rev-bind-2 own probe",
                      result="refused by name: rev-bind-2"))
chk("live U3 append own hostile + code-done", ok, True, m)

print("FAILURES:", fails if fails else "none")
raise SystemExit(1 if fails else 0)
