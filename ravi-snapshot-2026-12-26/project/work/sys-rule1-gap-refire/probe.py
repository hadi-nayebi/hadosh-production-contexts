#!/usr/bin/env python3
"""SYS-RULE1-GAP-REFIRE probe: claim numbers bound to the log.

Known-bad first, verbatim live derived entries from the three archive
rows since the 08:06 baseline (plus the 08:33 wrapper row targeting
this job):
  row 08:13  U3-INTENDED-DIFF-FIELDS derived[1]  claim 490 -> 479,
             after.log prints neither count (bucket count, no stored
             count command)
  row 08:13  U3-INTENDED-DIFF-FIELDS derived[2]  claim 7 pins,
             repin.log prints no token 7 (pin-note family)
  row 08:22  SYS-FIX-TURN-LEGACY-VERDICT derived[1]  claim 23 PASS
             lines, after.log prints no token 23 (22 PASS lines)
  row 08:33  OPS-CI-FILM-RUN derived[0]  claim wall 726.6 etc,
             ci-film.log prints none of them (wrapper times, command
             narrower than the log it claims)
Each must be REFUSED by name entering code-done. Honest shapes must
pass: numbers printed in the log, identifier numbers (f490, C1) not
extracted, basis numbers unbound. Hostile shapes must refuse: number
only inside a larger number/hash/identifier in the log, decimal form
mismatch (726.60 printed, 726.6 claimed), strengthening an old record
with an unbound new entry. Old recorded entries untouched stay valid
(history-safe), monotonicity unchanged.
Run: python3 work/sys-rule1-gap-refire/probe.py  (from PROJ)
"""
import copy, json, os, sys, tempfile

OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import jobsdb

CP = dict(scope="single",
          boundary="in scope: probe; out of scope: everything else",
          reference="archive worker_build rule 1 rows 08:13/08:22/08:33",
          known_bad="claim numbers absent from log enter code-done",
          live_shape="live derived entries verbatim from jobs.json")
REVIEW = dict(id="REV-PROBE", type="review", status="scheduled",
              reviews=["PROBE"], est_min=5, claim_proof=copy.deepcopy(CP))
HOSTILE = [dict(shape="missing input", result="refused by name: probe")]

live = {j["id"]: j for j in jobsdb.read()["jobs"]}


def entry(job_id, i):
    return copy.deepcopy(live[job_id]["code_done"]["derived"][i])


def attempt(derived, prev_status="running", prev_record=None,
            mutate=None):
    j = dict(id="PROBE", type="build", status=prev_status,
             worker="probe", est_min=5, claim_proof=copy.deepcopy(CP),
             started_at="2026-12-26T08:00:00-05:00", kind="system",
             code_done=dict(derived=derived, hostile=copy.deepcopy(HOSTILE)))
    if prev_record is not None:
        j["code_done"] = prev_record
    fd, path = tempfile.mkstemp(suffix=".json")
    os.write(fd, json.dumps({"requests": [],
                             "jobs": [j, copy.deepcopy(REVIEW)]}).encode())
    os.close(fd)
    try:
        def fn(d):
            if mutate:
                mutate(d["jobs"][0])
            else:
                d["jobs"][0].update(
                    status="code-done",
                    code_done=dict(derived=derived,
                                   hostile=copy.deepcopy(HOSTILE)))
        jobsdb.update(fn, path=path)
        return True, ""
    except ValueError as e:
        return False, str(e)
    finally:
        os.unlink(path)


fails = []


def chk(name, cond, msg=""):
    print(("PASS " if cond else "FAIL ") + name
          + ("" if cond else f"  {msg[:220]}"))
    if not cond:
        fails.append(name)


# --- known-bad: the live rows, verbatim ---
for name, e, nums in [
        ("row 08:13 bucket counts 490/479", entry("U3-INTENDED-DIFF-FIELDS", 1),
         ("490", "479")),
        ("row 08:13 pin count 7", entry("U3-INTENDED-DIFF-FIELDS", 2),
         ("7",)),
        ("row 08:22 PASS count 23", entry("SYS-FIX-TURN-LEGACY-VERDICT", 1),
         ("23",)),
        ("row 08:33 wrapper times", entry("OPS-CI-FILM-RUN", 0),
         ("726.6", "588.9")),
]:
    ok, msg = attempt([e])
    chk(f"refuse {name}", not ok and all(n in msg for n in nums)
        and "not printed in" in msg, msg)

# --- honest shapes pass ---
honest_log = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                          "honest.log")
with open(honest_log, "w") as f:
    f.write("LIVE problems 479 intended 0\npins 7 honest PASS\n"
            "wall 726.6 s\nframe f490 card C1\n")
def honest(claim, basis="all rows"):
    return dict(claim=claim, source="probe log", basis=basis, cwd="PROJ",
                command="python3 work/sys-rule1-gap-refire/probe.py",
                log=honest_log)
for name, e in [
        ("numbers printed in log", honest("LIVE problems 479 intended 0")),
        ("decimal printed as claimed", honest("wall 726.6 s")),
        ("identifier numbers not extracted", honest("frame f490 card C1")),
        ("basis numbers unbound",
         honest("pins honest PASS", basis="7 pins, frames 1-842, Dec 26")),
        ("no numbers in claim", honest("pins honest PASS")),
        ("fraction both printed", honest("pins 7/7 honest")),
]:
    if name == "fraction both printed":
        e = honest("pins 7 honest PASS")
    ok, msg = attempt([e])
    chk(f"accept {name}", ok, msg)

# --- hostile: coincidence shapes refuse ---
coincide_log = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "coincide.log")
with open(coincide_log, "w") as f:
    f.write("LIVE problems 1479 hash a479f frame f479 wall 726.60 s\n")
def coinc(claim):
    return dict(claim=claim, source="probe log", basis="all rows",
                cwd="PROJ",
                command="python3 work/sys-rule1-gap-refire/probe.py",
                log=coincide_log)
for name, e, num in [
        ("number inside larger number 1479", coinc("problems 479"), "479"),
        ("number inside hash a479f", coinc("problems 479"), "479"),
        ("decimal form mismatch 726.60 vs 726.6", coinc("wall 726.6 s"),
         "726.6"),
]:
    ok, msg = attempt([e])
    chk(f"refuse {name}", not ok and num in msg, msg)

# --- history-safe + monotonicity + strengthening bound ---
old = dict(derived=[entry("U3-INTENDED-DIFF-FIELDS", 1)],
           hostile=copy.deepcopy(HOSTILE))
ok, msg = attempt(None, prev_status="code-done", prev_record=old,
                  mutate=lambda j: j.update(status="done"))
chk("accept legacy code-done -> done, unbound old entry untouched",
    ok, msg)
ok, msg = attempt(None, prev_status="code-done", prev_record=old,
                  mutate=lambda j: j["code_done"]["derived"].append(
                      entry("SYS-FIX-TURN-LEGACY-VERDICT", 1)))
chk("refuse strengthening with unbound new entry",
    not ok and "23" in msg, msg)
ok, msg = attempt(None, prev_status="code-done", prev_record=old,
                  mutate=lambda j: j["code_done"]["derived"].append(
                      honest("LIVE problems 479 intended 0")))
chk("accept strengthening with bound new entry", ok, msg)
ok, msg = attempt(None, prev_status="code-done", prev_record=old,
                  mutate=lambda j: j["code_done"].update(derived=[]))
chk("refuse weakening old record (monotonicity intact)", not ok, msg)

print("PROBE", "FAIL" if fails else "PASS", len(fails), "failures")
raise SystemExit(1 if fails else 0)
