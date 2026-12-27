#!/usr/bin/env python3
"""Known-bad probe: prose count drift (SYS-PROSE-COUNT-DRIFT).

Replays the live archive rows through jobsdb.update on temp
registers: README/report prose counts that no stored log prints
(row 148: 'all other 48 rows' vs 53-7=46; row 1: report 6 vs
table 7) entering code-done today. Before the gate: accepted
(FAIL here). After: refused by name; bound counts, claim-none
with reason, and named exemptions pass.
Run from PROJ: python3 work/sys-prose-count-drift/probe.py
"""
import copy, json, os, sys, tempfile

OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import jobsdb

CP = dict(scope="single",
          boundary="in scope: probe job; out of scope: everything else",
          reference="archive rows 1/148/207/209/213 prose count drift",
          known_bad="README count 48 over log printing 53 7 46",
          live_shape="new: prose count drift seen 6 Dec 26 2026")
START = "2026-12-26T03:00:00-05:00"
TD = tempfile.mkdtemp(prefix="prose-probe-")


def w(name, text):
    p = os.path.join(TD, name)
    with open(p, "w") as f:
        f.write(text)
    return p


README48 = w("readme48.md", "all other 48 rows place by the map\n")
LOG46 = w("rows.log", "rows 53 cannot-place 7 place 46\n")
REPORT6 = w("report6.md", "table.py shows 6 problems\n")
LOG7 = w("table.log", "problems 7\n")
README46 = w("readme46.md", "all other 46 rows place by the map\n")
README_DATE = w("readme-date.md", "Dec 26 2026: place 46 rows\n")
README_CENSUS = w("readme-census.md", "census: 1352 jobs at code-done\n")
LOG_CENSUS = w("census.log", "jobs 1352\n")


def rec(readme, log, exempt=()):
    return {"files": [{"path": readme, "cwd": "PROJ", "logs": [log],
                       "exempt": list(exempt)}]}


def job(jtype="build", **kw):
    j = dict(id="PROBE-1", type=jtype, status="running", worker="probe",
             kind="system", started_at=START, est_min=5,
             claim_proof=copy.deepcopy(CP),
             code_done={"derived": [], "derived_none": "probe record",
                        "hostile": [], "hostile_na": "probe record"})
    j.update(kw)
    return j


def review():
    return dict(id="REV-PROBE-1", type="review", status="scheduled",
                kind="system", est_min=5, claim_proof=copy.deepcopy(CP),
                reviews=["PROBE-1"])


def attempt(prev_jobs, mutate):
    fd, path = tempfile.mkstemp(suffix=".json")
    os.write(fd, json.dumps({"requests": [], "jobs": prev_jobs}).encode())
    os.close(fd)
    try:
        jobsdb.update(lambda d: mutate(d) and None, path=path)
        return True, ""
    except ValueError as e:
        return False, str(e)
    finally:
        os.unlink(path)


fails = []


def chk(name, cond, msg=""):
    print(("PASS " if cond else "FAIL ") + name
          + ("" if cond else f"  {msg}"))
    if not cond:
        fails.append(name)


def enter(record="absent", jtype="build"):
    fields = {"status": "code-done"}
    if record != "absent":
        fields["prose_count_evidence"] = copy.deepcopy(record)
    return attempt([job(jtype), review()],
                   lambda d: d["jobs"][0].update(fields))


# live row 148: README 48, log prints 53/7/46 -> refuse naming 48
ok, msg = enter(rec(README48, LOG46))
chk("row148 README 48 unbound -> refuse", not ok and "48" in msg, msg)
# live row 1: report 6, log prints 7 -> refuse naming 6
ok, msg = enter(rec(REPORT6, LOG7))
chk("row1 report 6 unbound -> refuse", not ok and "prose" in msg, msg)
# no record at all -> refuse by name
ok, msg = enter()
chk("absent prose_count_evidence -> refuse",
    not ok and "prose_count_evidence" in msg, msg)
# research job, no record -> refuse (camera-audit shape)
ok, msg = enter(jtype="research")
chk("research absent record -> refuse",
    not ok and "prose_count_evidence" in msg, msg)
# bound count -> accept
ok, msg = enter(rec(README46, LOG46))
chk("bound 46 -> accept", ok, msg)
# claim none with reason -> accept
ok, msg = enter({"claim": "none",
                 "reason": "no evidence prose with derived counts"})
chk("claim none + reason -> accept", ok, msg)
# claim none without reason -> refuse
ok, msg = enter({"claim": "none"})
chk("claim none no reason -> refuse", not ok, msg)
# date tokens exempt by name with reason -> accept
ok, msg = enter(rec(README_DATE, LOG46, exempt=[
    {"token": "26", "reason": "date"}, {"token": "2026",
                                          "reason": "date"}]))
chk("date exempt named -> accept", ok, msg)
# exemption without reason -> refuse
ok, msg = enter(rec(README_DATE, LOG46, exempt=[
    {"token": "26"}, {"token": "2026", "reason": "date"}]))
chk("exempt no reason -> refuse", not ok, msg)
# stale exemption (token not in prose) -> refuse
ok, msg = enter(rec(README46, LOG46, exempt=[
    {"token": "99", "reason": "copied list"}]))
chk("stale exempt -> refuse", not ok and "99" in msg, msg)
# census count bound at code-done (rows 209/213 shape) -> accept
ok, msg = enter(rec(README_CENSUS, LOG_CENSUS))
chk("census 1352 bound -> accept", ok, msg)

print(f"PROBE PASS {11 - len(fails)} FAIL {len(fails)}")
sys.exit(1 if fails else 0)
