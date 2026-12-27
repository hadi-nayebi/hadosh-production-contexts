#!/usr/bin/env python3
"""Builder probe for SYS-RULE1-GAP-REFIRE-2, beyond the reviewer
plants: honest live spellings pass, fragments refuse, strengthening
never silently skips. Through jobsdb.update on a temp register.
Run from PROJ: python3 work/sys-rule1-gap-refire-2/probe.py"""
import copy, json, os, sys, tempfile
OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import jobsdb
CP = dict(scope="single", boundary="in scope: probe; out of scope: rest",
          reference="REV-SYS-RULE1-GAP-REFIRE plants FAIL 8",
          known_bad="unit/e-notation fragment binding, strengthening skip",
          live_shape="live claim census Dec 26")
REVIEW = dict(id="REV-PROBE", type="review", status="scheduled",
              reviews=["PROBE"], est_min=5, claim_proof=copy.deepcopy(CP))
HOSTILE = [dict(shape="missing input", result="refused by name: probe")]
tmp = tempfile.mkdtemp()
def logfile(name, text):
    p = os.path.join(tmp, name)
    open(p, "w").write(text)
    return p
EMPTY = logfile("empty.log", "nothing printed here\n")
def ent(claim, log=EMPTY):
    return dict(claim=claim, source="probe", basis="all rows", cwd="PROJ",
                command="python3 work/sys-rule1-gap-refire-2/probe.py",
                log=log)
def attempt(derived=None, prev_status="running", prev_record="ABSENT",
            mutate=None):
    j = dict(id="PROBE", type="build", status=prev_status, worker="probe",
             est_min=5, claim_proof=copy.deepcopy(CP),
             started_at="2026-12-26T08:00:00-05:00", kind="system")
    if prev_record != "ABSENT":
        j["code_done"] = prev_record
    fd, path = tempfile.mkstemp(suffix=".json")
    os.write(fd, json.dumps(
        {"requests": [], "jobs": [j, copy.deepcopy(REVIEW)]}).encode())
    os.close(fd)
    try:
        def fn(d):
            if mutate: mutate(d["jobs"][0])
            else: d["jobs"][0].update(
                status="code-done",
                code_done=dict(derived=derived,
                               hostile=copy.deepcopy(HOSTILE)))
        jobsdb.update(fn, path=path)
        return True, ""
    except ValueError as e:
        return False, str(e)
    except Exception as e:
        return None, f"CRASH {type(e).__name__}: {e}"
    finally:
        os.unlink(path)
fails = []
def chk(name, cond, msg=""):
    print(("PASS " if cond else "FAIL ") + name
          + ("" if cond else f"  {msg[:200]}"))
    if not cond: fails.append(name)

# extractor grammar on live census spellings
for claim, want in [
        ("C1 842f/28.067s ccc32ec1, joined 5406f/180.2s a5590b3e, "
         "still 9e23b4b5", ["842f", "28.067s", "5406f", "180.2s"]),
        ("wall 775.7s timeout 2x worst -24.6px step3 40% samples1",
         ["775.7s", "2x", "24.6px", "40%"]),
        ("bound 2e-6 sampled 5.83e-05 max 1.66e-04", 
         ["2e-6", "5.83e-05", "1.66e-04"]),
        ("frame f490 card C1 hash 21ca62df sha 8774e1c8aa", []),
        ("problems 490 -> 479 wall 726.6 s", ["490", "479", "726.6"])]:
    got = jobsdb._claim_numbers(claim)
    chk(f"extract {claim[:40]!r} -> {want}", got == want, f"got {got}")

# honest printed forms pass; fragments and respellings refuse
live = "C1 842f/28.067s ccc32ec1, joined 5406f/180.2s a5590b3e, still 9e23b4b5"
ok, msg = attempt([ent(live, logfile("live.log", live + "\n"))])
chk("accept honest live unit claim, hash fragments unextracted", ok is True, msg)
for name, claim, logtext in [
        ("plain claim, unit log", "problems 479", "problems 479f\n"),
        ("unit claim, plain log", "chunk 479f", "chunk 479\n"),
        ("unit claim, longer word log", "chunk 842f", "chunk 842frames\n"),
        ("percent claim, plain log", "size 40%", "size 40\n"),
        ("e-notation case respelled", "bound 1E5 exact", "bound 1e5 exact\n"),
        ("e-notation zeros respelled", "bound 2e-06 exact", "bound 2e-6 exact\n"),
        ("ordinal claim, plain log", "3rd chunk", "3 chunk\n")]:
    ok, msg = attempt([ent(claim, logfile("x.log", logtext))])
    chk(f"refuse {name}", ok is False and "not printed in" in msg,
        f"ok={ok} {msg}")
for name, claim, logtext in [
        ("percent printed", "size 40%", "size 40%\n"),
        ("ordinal printed", "3rd chunk", "3rd chunk\n"),
        ("range printed", "frames 1-842", "frames 1-842\n"),
        ("fraction printed", "checks 32/35", "checks 32/35\n")]:
    ok, msg = attempt([ent(claim, logfile("y.log", logtext))])
    chk(f"accept {name}", ok is True, msg)

# strengthening: no silent skip, whatever the recorded record's state
bad_before = dict(derived=[ent("problems 490")], hostile=[])  # invalid
bound_new = ent("PASS 23 lines", logfile("p23.log", "PASS 23 lines\n"))
ok, msg = attempt(prev_status="code-done", prev_record=copy.deepcopy(bad_before),
    mutate=lambda j: j["code_done"]["derived"].append(copy.deepcopy(bound_new)))
chk("accept strengthening invalid record with bound new entry (repair)",
    ok is True, msg)
for name, new in [
        ("string entry", "PASS 23 lines"),
        ("log int", ent("PASS 23 lines", log=23)),
        ("log list", ent("PASS 23 lines", log=["x"])),
        ("claim missing", dict(ent("x"), claim="")),
        ("log is a directory", ent("PASS 23 lines", log=tmp)),
        ("command placeholder", dict(bound_new, command="python3 <x>"))]:
    ok, msg = attempt(prev_status="code-done",
        prev_record=copy.deepcopy(bad_before),
        mutate=lambda j, n=new: j["code_done"]["derived"].append(
            copy.deepcopy(n)))
    chk(f"refuse strengthening invalid record, new entry {name}",
        ok is False, f"ok={ok} {msg}")
# recorded record wrong shape entirely (live: SYS-WRANGLER-STATE-PATH)
ok, msg = attempt(prev_status="code-done", prev_record="a string record",
    mutate=lambda j: j.update(code_done=dict(
        derived=[ent("PASS 23 lines")], hostile=copy.deepcopy(HOSTILE))))
chk("refuse replacing string record with unbound entry", ok is False,
    f"ok={ok} {msg}")
ok, msg = attempt(prev_status="code-done", prev_record="a string record",
    mutate=lambda j: j.update(code_done=dict(
        derived=[copy.deepcopy(bound_new)], hostile=copy.deepcopy(HOSTILE))))
chk("accept replacing string record with bound entry (repair)",
    ok is True, msg)
print("PROBE", "FAIL" if fails else "PASS", len(fails), "failures")
raise SystemExit(1 if fails else 0)
