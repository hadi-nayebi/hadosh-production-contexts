#!/usr/bin/env python3
"""Reviewer unseen-spelling plants for REV-SYS-RULE1-GAP-REFIRE-2,
through jobsdb.update on a temp register (the real consumer).
Spellings the builder's probes do not contain, checked against the
live claim census: dimension NxN (4 live claims), slash unit s/f
(1 live), time N:N (7 live), version a.b.c / comma thousands /
upper-E / e-plus / fps (0 live, census in README).
FAIL = hole or crash."""
import copy, json, os, sys, tempfile
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import jobsdb
CP = dict(scope="single", boundary="in scope: plant; out of scope: rest",
          reference="live claim census Dec 26 (263 derived claims)",
          known_bad="claim numbers absent from log enter code-done",
          live_shape="dimension 1280x720 in 4 live claims, 0.74s/f in 1")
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
                command="python3 work/rev-sys-rule1-gap-refire-2/plants.py",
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

# dimension NxN: live spelling (1280x720 in 4 derived claims).
# Extracts nothing today, so it enters over an empty log unbound.
ok, msg = attempt([ent("still 1280x720")])
chk("refuse unbound dimension claim 'still 1280x720'", ok is False, f"ok={ok} {msg}")
ok, msg = attempt([ent("still 1280x720", logfile("dim.log", "still 1280x720\n"))])
chk("accept dimension printed in log", ok is True, msg)
# slash unit: live spelling 0.74s/f (U4-ASSEMBLY-DRYRUN-PLAN).
# Must not bind on a log printing only the duration 0.74s.
ok, msg = attempt([ent("render est 0.74s/f", logfile("dur.log", "wall 0.74s\n"))])
chk("refuse slash-unit fragment-bound claim '0.74s/f'", ok is False, f"ok={ok} {msg}")
ok, msg = attempt([ent("render est 0.74s/f", logfile("rate.log", "rate 0.74s/f\n"))])
chk("accept slash-unit printed in log", ok is True, msg)
# unseen spellings with 0 live claims: record behaviour, safe direction
for claim, logtext in [("bound 2E-6 exact", "checks 6 cases\n"),
                       ("sampled 1e+5 rows", "rows 5 cols 1\n"),
                       ("draft 30fps", "frames 30\n"),
                       ("wall 775.7S", "wall 775.7\n")]:
    ok, msg = attempt([ent(claim, logfile("frag.log", logtext))])
    chk(f"refuse fragment-bound claim {claim!r}", ok is False, f"ok={ok} {msg}")
# strengthening: new hostile entry with silent-PASS result on invalid record
bad_before = dict(derived=[ent("problems 490")], hostile=[])
ok, msg = attempt(prev_status="code-done", prev_record=copy.deepcopy(bad_before),
    mutate=lambda j: j["code_done"]["hostile"].append(
        dict(shape="missing input", result="PASS silently")))
chk("refuse strengthening silent-PASS hostile entry", ok is False, f"ok={ok} {msg}")
ok, msg = attempt(prev_status="code-done", prev_record=copy.deepcopy(bad_before),
    mutate=lambda j: j["code_done"]["hostile"].append("junk"))
chk("refuse strengthening wrong-shape hostile entry", ok is False, f"ok={ok} {msg}")
# strengthening: new derived entry whose log is a directory
ok, msg = attempt(prev_status="code-done", prev_record=copy.deepcopy(bad_before),
    mutate=lambda j: j["code_done"]["derived"].append(ent("PASS 23 lines", log=tmp)))
chk("refuse strengthening new entry log is directory", ok is False, f"ok={ok} {msg}")
# strengthening: bound new entry on invalid record still passes (repair)
ok, msg = attempt(prev_status="code-done", prev_record=copy.deepcopy(bad_before),
    mutate=lambda j: j["code_done"]["derived"].append(
        ent("PASS 23 lines", log=logfile("pass23.log", "PASS 23 lines\n"))))
chk("accept bound repair entry on invalid record", ok is True, msg)
# info-only shapes (archive evidence, no live claim or both fragments bind)
for claim, logtext in [("Blender 4.3.2", "Blender 4.3\n"),
                       ("count 1,479 rows", "rows 1 cols 479\n"),
                       ("archive rows at 06:27", "hour 06 min 27\n"),
                       ("gap +21.2px", "gap 21.2px\n")]:
    ok, msg = attempt([ent(claim, logfile("info.log", logtext))])
    print(f"INFO fragment claim {claim!r} over {logtext.strip()!r} ok={ok}")
print(f"PLANTS {'FAIL' if fails else 'PASS'} {len(fails)} failures")
sys.exit(1 if fails else 0)
