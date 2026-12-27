#!/usr/bin/env python3
"""Reviewer plants for REV-SYS-RULE1-GAP-REFIRE, through jobsdb.update
on a temp register (the real consumer). Each plant states the safe
direction; FAIL = hole or crash."""
import copy, json, os, sys, tempfile
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import jobsdb
CP = dict(scope="single", boundary="in scope: plant; out of scope: rest",
          reference="archive worker_build rule 1 rows 08:13/08:22/08:33",
          known_bad="claim numbers absent from log enter code-done",
          live_shape="live claim spellings census Dec 26")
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
    return dict(claim=claim, source="plant", basis="all rows", cwd="PROJ",
                command="python3 work/rev-sys-rule1-gap-refire/plants.py",
                log=log)
def attempt(derived=None, prev_status="running", prev_record="ABSENT", mutate=None):
    j = dict(id="PROBE", type="build", status=prev_status, worker="probe",
             est_min=5, claim_proof=copy.deepcopy(CP),
             started_at="2026-12-26T08:00:00-05:00", kind="system")
    if prev_record != "ABSENT":
        j["code_done"] = prev_record
    fd, path = tempfile.mkstemp(suffix=".json")
    os.write(fd, json.dumps({"requests": [], "jobs": [j, copy.deepcopy(REVIEW)]}).encode())
    os.close(fd)
    try:
        def fn(d):
            if mutate: mutate(d["jobs"][0])
            else: d["jobs"][0].update(status="code-done",
                code_done=dict(derived=derived, hostile=copy.deepcopy(HOSTILE)))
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
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else f"  {msg[:200]}"))
    if not cond: fails.append(name)
# unit-suffix spellings, live in 16 claims (560s, 842f, 28.067s, 2x)
for claim in ["wall 775.7s", "chunk 842f", "joined 180.2s", "timeout 2x measured",
              "worst -24.6px", "draft step3 40% samples1 problems 0"]:
    ok, msg = attempt([ent(claim)])
    chk(f"refuse unbound unit-suffix claim {claim!r}", ok is False, f"ok={ok} {msg}")
# decimal+unit fragment binding: log prints only the integer part
frag2 = logfile("frag2.log", "frames 775 joined 180 worst 24\n")
for claim in ["wall 775.7s", "joined 180.2s", "worst -24.6px"]:
    ok, msg = attempt([ent(claim, frag2)])
    chk(f"refuse decimal-unit fragment-bound claim {claim!r}", ok is False, f"ok={ok} {msg}")
# e-notation live spellings (2e-6, 5.83e-05): must not bind on fragments
lg = logfile("frag.log", "checks 6 cases 5 rows 05 cols\n")
for claim in ["bound 2e-6 exact", "sampled max 5.83e-05"]:
    ok, msg = attempt([ent(claim, lg)])
    chk(f"refuse e-notation fragment-bound claim {claim!r}", ok is False, f"ok={ok} {msg}")
ok, msg = attempt([ent("bound 2e-6 exact", logfile("enot.log", "bound 2e-6 exact\n"))])
chk("accept e-notation printed in log", ok is True, msg)
# honest unit-suffix printed in log must pass (either form)
ok, msg = attempt([ent("wall 775.7s", logfile("wall.log", "wall 775.7s\n"))])
chk("accept unit-suffix printed in log", ok is True, msg)
# strengthening an invalid recorded record with missing-log new entry
bad_before = dict(derived=[ent("problems 490")], hostile=[])  # invalid: hostile empty
ok, msg = attempt(prev_status="code-done", prev_record=copy.deepcopy(bad_before),
    mutate=lambda j: j["code_done"]["derived"].append(
        ent("PASS 23 lines", log=os.path.join(tmp, "nope.log"))))
chk("refuse strengthening invalid record, new entry log missing", ok is False, f"ok={ok} {msg}")
# strengthening valid record, missing log (control)
good_before = dict(derived=[ent("nothing printed")], hostile=copy.deepcopy(HOSTILE))
ok, msg = attempt(prev_status="code-done", prev_record=copy.deepcopy(good_before),
    mutate=lambda j: j["code_done"]["derived"].append(
        ent("PASS 23 lines", log=os.path.join(tmp, "nope.log"))))
chk("refuse strengthening valid record, new entry log missing", ok is False, msg)
# duplicate unbound entry appended
ok, msg = attempt(prev_status="code-done", prev_record=copy.deepcopy(good_before),
    mutate=lambda j: j["code_done"]["derived"].append(ent("PASS 23 lines")))
chk("refuse duplicate-shape unbound new entry", ok is False, msg)
# record added where none recorded, already code-done (route-around check)
ok, msg = attempt(prev_status="code-done", prev_record="ABSENT",
    mutate=lambda j: j.update(code_done=dict(derived=[ent("PASS 23 lines")],
                                             hostile=copy.deepcopy(HOSTILE))))
print(f"INFO add-record-to-code-done-no-record ok={ok} {msg[:120]}")
# wrong-type claim/log entering: named refusal, no crash
for name, e in [("claim int", ent(23)), ("claim list", ent(["23"])),
                ("log list", ent("PASS 23 lines", log=["x"])),
                ("log int", ent("PASS 23 lines", log=23))]:
    ok, msg = attempt([e])
    chk(f"refuse {name} by name, no crash", ok is False, f"ok={ok} {msg}")
# extraction shapes with no live claim (archive census): report only
for claim in [".74 s/frame", "six known-bad refused", "-5 problems", "1_479 rows"]:
    ok, msg = attempt([ent(claim, logfile("five.log", "5 problems\n"))])
    print(f"INFO no-live-shape claim {claim!r} ok={ok}")
print("PLANTS", "FAIL" if fails else "PASS", len(fails), "failures")
raise SystemExit(1 if fails else 0)
