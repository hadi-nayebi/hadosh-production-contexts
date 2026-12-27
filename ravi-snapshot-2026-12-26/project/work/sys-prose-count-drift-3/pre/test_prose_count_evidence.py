#!/usr/bin/env python3
"""Prose count evidence gate (SYS-PROSE-COUNT-DRIFT, Dec 26 2026).

Enumeration: transition {scheduled/running/held -> code-done,
scheduled/running -> done (skip), code-done -> done, done
unrelated edit, new born code-done/done, re-type build->ops and
research->ops entering, ops/review entering} x evidence {bound
files, claim none+reason, absent, unbound token} asserting
accept/refuse-by-name. Plus record shapes (wrong-type/falsy
containers, claim contradictions, missing file/log, stale/
duplicate/reasonless exemptions, unhashable tokens), unseen token
spellings in prose (fraction, dimension, count-joined, en-dash
range bind whole; identifier grammar exempt), weakening (valid
record removed/invalidated vs invalid history untouched), the
live archive rows replayed, and the known-bad shape catalogue
over the record predicate.
Run from OPS: python3 test_prose_count_evidence.py
"""
import copy, json, os, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jobsdb

CP = dict(scope="single",
          boundary="in scope: probe job; out of scope: everything else",
          reference="archive prose count drift rows Dec 26 2026",
          known_bad="README count 48 over log printing 46",
          live_shape="new: prose count drift seen 6")
START = "2026-12-26T03:00:00-05:00"
FINISH = "2026-12-26T04:00:00-05:00"
TD = tempfile.mkdtemp(prefix="prose-test-")


def w(name, text):
    p = os.path.join(TD, name)
    with open(p, "w") as f:
        f.write(text)
    return p


README = w("README.md", "Dec 2026: place 46 rows, fraction 32/35, "
                        "size 1280x720, count42, range 1-842, "
                        "frame f490, chunk C1\n")
LOG = w("run.log", "place 46 fraction 32/35 size 1280x720 "
                   "count42 range 1-842\n")
README_BAD = w("README-bad.md", "all other 48 rows place by the map\n")
LOG46 = w("rows.log", "rows 53 cannot-place 7 place 46\n")
BOUND = {"files": [{"path": README, "cwd": "PROJ", "logs": [LOG],
                    "exempt": [{"token": "2026", "reason": "date"}]}]}
NONE = {"claim": "none",
        "reason": "no evidence prose with derived counts"}
UNBOUND = {"files": [{"path": README_BAD, "cwd": "PROJ",
                      "logs": [LOG46], "exempt": []}]}


def job(jtype="build", status="running", **kw):
    j = dict(id="PROBE-1", type=jtype, status=status, worker="probe",
             kind="system", started_at=START, est_min=5,
             claim_proof=copy.deepcopy(CP),
             code_done={"derived": [], "derived_none": "probe record",
                        "hostile": [], "hostile_na": "probe record"},
             # census gate (SYS-CENSUS-NEARMISS-UNNAMED): this
             # suite judges the prose gate alone
             census_evidence=dict(
                 claim="none",
                 reason="probe job, no census universe claimed"))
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


# --- enumeration: transition x evidence -------------------------------------
EVIDENCES = {"bound": BOUND, "none": NONE, "absent": "absent",
             "unbound": UNBOUND}
cells = 0
for jtype in ("build", "research", "research+build"):
    for prev_status, target in (("scheduled", "code-done"),
                                ("running", "code-done"),
                                ("held", "code-done"),
                                ("scheduled", "done"),
                                ("running", "done")):
        for ev_name, ev in EVIDENCES.items():
            cells += 1
            prev = job(jtype, prev_status)
            if prev_status == "held":
                prev["hold"] = "probe hold reason naming blocker"
            fields = {"status": target}
            if target == "done":
                fields["finished_at"] = FINISH
            if ev != "absent":
                fields["prose_count_evidence"] = copy.deepcopy(ev)
            ok, msg = attempt([prev, review()],
                              lambda d, f=fields:
                              d["jobs"][0].update(f))
            want = ev_name in ("bound", "none")
            chk(f"enum {jtype} {prev_status}->{target} ev={ev_name}",
                ok == want and (want or "prose" in msg), msg)
# born code-done / done
for target in ("code-done", "done"):
    for ev_name, ev in EVIDENCES.items():
        cells += 1
        born = job("build", target)
        if target == "done":
            born["finished_at"] = FINISH
        if ev != "absent":
            born["prose_count_evidence"] = copy.deepcopy(ev)
        ok, msg = attempt([review()],
                          lambda d, b=born: d["jobs"].append(b))
        want = ev_name in ("bound", "none")
        chk(f"enum born {target} ev={ev_name}",
            ok == want and (want or "prose" in msg), msg)
print(f"enumeration cells {cells}")

# --- non-entering / other types ----------------------------------------------
# code-done -> done (Ravi close) without record: history, accept
ok, msg = attempt([job("build", "code-done")],
                  lambda d: d["jobs"][0].update(
                      status="done", finished_at=FINISH))
chk("code-done->done no record -> accept (history)", ok, msg)
# done unrelated edit: accept
ok, msg = attempt([job("build", "done", finished_at=FINISH)],
                  lambda d: d["jobs"][0].update(note="touched"))
chk("done history unrelated edit -> accept", ok, msg)
# ops entering code-done: not gated by prose rule
ok, msg = attempt([job("ops"), review()],
                  lambda d: d["jobs"][0].update(status="code-done"))
chk("ops entering code-done -> accept", ok, msg)
# re-type build->ops in entering edit: still gated
ok, msg = attempt([job("build"), review()],
                  lambda d: d["jobs"][0].update(
                      status="code-done", type="ops"))
chk("re-type build->ops entering absent -> refuse",
    not ok and "prose_count_evidence" in msg, msg)
# re-type research->ops entering done: still gated
ok, msg = attempt([job("research"), review()],
                  lambda d: d["jobs"][0].update(
                      status="done", type="ops", finished_at=FINISH))
chk("re-type research->ops entering done absent -> refuse",
    not ok and "prose_count_evidence" in msg, msg)

# --- weakening -----------------------------------------------------------------
prev = job("build", "running", prose_count_evidence=copy.deepcopy(BOUND))
ok, msg = attempt([prev], lambda d: d["jobs"][0].pop(
    "prose_count_evidence"))
chk("valid record removed -> refuse", not ok, msg)
ok, msg = attempt([copy.deepcopy(prev)],
                  lambda d: d["jobs"][0].update(
                      prose_count_evidence={"claim": "none"}))
chk("valid record invalidated -> refuse", not ok, msg)
ok, msg = attempt([copy.deepcopy(prev)],
                  lambda d: d["jobs"][0].update(
                      prose_count_evidence=copy.deepcopy(NONE)))
chk("valid files record replaced by valid none -> refuse "
    "(strength weakening)", not ok and "weakening" in msg, msg)
# files->none on the entering edit and after entry: refuse too
for prev_status, target in (("running", "code-done"),
                            ("code-done", "code-done"),
                            ("running", "done")):
    p = job("build", prev_status,
            prose_count_evidence=copy.deepcopy(BOUND))
    fields = {"status": target,
              "prose_count_evidence": copy.deepcopy(NONE)}
    if target == "done":
        fields["finished_at"] = FINISH
    ok, msg = attempt([p, review()],
                      lambda d, f=fields: d["jobs"][0].update(f))
    chk(f"files->none {prev_status}->{target} -> refuse",
        not ok and "weakening" in msg, msg)
# none->files strengthening and files->files adding an entry: accept
prev_none = job("build", "code-done",
                prose_count_evidence=copy.deepcopy(NONE))
ok, msg = attempt([prev_none],
                  lambda d: d["jobs"][0].update(
                      prose_count_evidence=copy.deepcopy(BOUND)))
chk("none->files strengthening -> accept", ok, msg)
OTHER = w("OTHER.md", "place 46 rows\n")
BOUND2 = {"files": BOUND["files"] + [
    {"path": OTHER, "cwd": "PROJ", "logs": [LOG46], "exempt": []}]}
prev2 = job("build", "code-done",
            prose_count_evidence=copy.deepcopy(BOUND2))
ok, msg = attempt([copy.deepcopy(prev2)],
                  lambda d: d["jobs"][0].update(
                      prose_count_evidence=copy.deepcopy(BOUND)))
chk("files record drops a declared prose entry -> refuse",
    not ok and "may not be removed" in msg, msg)
prev1 = job("build", "code-done",
            prose_count_evidence=copy.deepcopy(BOUND))
ok, msg = attempt([prev1],
                  lambda d: d["jobs"][0].update(
                      prose_count_evidence=copy.deepcopy(BOUND2)))
chk("files->files adding an entry -> accept", ok, msg)
prev_bad = job("build", "running",
               prose_count_evidence={"claim": "none"})
ok, msg = attempt([prev_bad],
                  lambda d: d["jobs"][0].update(note="touched"))
chk("invalid history unrelated edit -> accept", ok, msg)

# --- record shapes ---------------------------------------------------------------
def rec_bad(name, rec, needle="prose_count_evidence"):
    probs = jobsdb.prose_count_record_problems(rec)
    chk(name, bool(probs) and any(needle in p for p in probs),
        "; ".join(probs))


rec_bad("record string", "bound")
rec_bad("record list", [])
rec_bad("record falsy dict fields", {"files": {}})
rec_bad("files empty list", {"files": []})
rec_bad("files falsy 0", {"files": 0})
rec_bad("claim word", {"claim": "some", "reason": "x"})
rec_bad("claim none + files", {"claim": "none", "reason": "x",
                               "files": []})
rec_bad("claim none no reason", {"claim": "none"})
rec_bad("file entry string", {"files": ["README.md"]})
rec_bad("file missing path", {"files": [{"cwd": "PROJ",
                                         "logs": [LOG],
                                         "exempt": []}]})
rec_bad("file bad cwd", {"files": [{"path": README, "cwd": "HOME",
                                    "logs": [LOG], "exempt": []}]})
rec_bad("file missing on disk",
        {"files": [{"path": "work/nope/README.md", "cwd": "PROJ",
                    "logs": [LOG], "exempt": []}]})
rec_bad("logs empty", {"files": [{"path": README, "cwd": "PROJ",
                                  "logs": [], "exempt": []}]})
rec_bad("logs falsy string", {"files": [{"path": README,
                                         "cwd": "PROJ",
                                         "logs": LOG, "exempt": []}]})
rec_bad("log missing on disk",
        {"files": [{"path": README, "cwd": "PROJ",
                    "logs": ["work/nope/run.log"], "exempt": []}]})
rec_bad("exempt missing", {"files": [{"path": README, "cwd": "PROJ",
                                      "logs": [LOG]}]})
rec_bad("exempt entry string",
        {"files": [{"path": README, "cwd": "PROJ", "logs": [LOG],
                    "exempt": ["2026"]}]})
rec_bad("exempt unhashable token",
        {"files": [{"path": README, "cwd": "PROJ", "logs": [LOG],
                    "exempt": [{"token": ["2026"],
                                "reason": "date"}]}]})
rec_bad("exempt duplicate",
        {"files": [{"path": README, "cwd": "PROJ", "logs": [LOG],
                    "exempt": [{"token": "2026", "reason": "date"},
                               {"token": "2026",
                                "reason": "date again"}]}]})
rec_bad("exempt stale identifier",
        {"files": [{"path": README, "cwd": "PROJ", "logs": [LOG],
                    "exempt": [{"token": "2026", "reason": "date"},
                               {"token": "f490",
                                "reason": "frame"}]}]})
# self-binding log: prose file as its own log, every spelling of
# the same file (identity, not string), and another declared
# prose file as log (REV-SYS-PROSE-COUNT-DRIFT must-fix)
LINK = os.path.join(TD, "link.log")
os.symlink(README, LINK)
HARD = os.path.join(TD, "hard.log")
os.link(README, HARD)
for name, logpath in (("self-log same path", README),
                      ("self-log ./ spelling",
                       os.path.join(TD, ".", "README.md")),
                      ("self-log symlink", LINK),
                      ("self-log hardlink", HARD)):
    rec_bad(name, {"files": [{"path": README, "cwd": "PROJ",
                              "logs": [logpath],
                              "exempt": [{"token": "2026",
                                          "reason": "date"}]}]},
            needle="itself")
rec_bad("other declared prose as log",
        {"files": [{"path": README, "cwd": "PROJ", "logs": [OTHER],
                    "exempt": [{"token": "2026", "reason": "date"}]},
                   {"path": OTHER, "cwd": "PROJ", "logs": [LOG46],
                    "exempt": []}]},
        needle="itself")
chk("bound record valid (unseen spellings bind whole, "
    "identifiers exempt by grammar)",
    jobsdb.prose_count_record_problems(copy.deepcopy(BOUND)) == [])
chk("none record valid",
    jobsdb.prose_count_record_problems(copy.deepcopy(NONE)) == [])

# --- known-bad catalogue ---------------------------------------------------------
try:
    import known_bad_shapes as kbs
    allow = {}
    FREE = ("free-text annotation; mutating it changes no bound "
            "token, file or log")
    for label in ("<root> extra entry invented",
                  "files.0 extra entry invented",
                  "files.0.exempt.0 extra entry invented"):
        allow[("set_equality_both_ways", label)] = (
            "record carries free annotation fields by design")
    allow[("proof_not_content_bound",
           "files.0.exempt.0.reason data mutated, proof untouched")] = FREE
    for label in ("files.0.exempt.0.reason string -> 'FOO'",
                  "files.0.exempt.0.reason string -> 'DATE'",
                  "files.0.exempt.0.reason string -> ' date '",
                  "files.0.exempt.0.reason string -> 'date+x'"):
        allow[("enum_and_spelling", label)] = FREE
    rep = kbs.assert_all_fail(
        lambda rec: not jobsdb.prose_count_record_problems(rec),
        copy.deepcopy(BOUND),
        allow_surviving=allow,
        allow_not_applicable=[
            "declared_evidence_skipped", "duplicate_keep_last",
            "one_side_only", "boundary_and_span",
            "timestamp_value", "matrix_improper",
            "bool_fraction_as_int", "nonfinite_value",
            "tolerance_perturbation", "extent_vs_origin"])
    print("catalogue mutants:", sum(r["mutants"] for r in rep.values()),
          f"survivors allowed by name: {len(allow)}")
except AssertionError as e:
    fails.append(f"catalogue: {e}")
    print(f"FAIL catalogue: {e}")

if fails:
    print(f"FAILURES: {len(fails)}")
    sys.exit(1)
print("ALL PASS test_prose_count_evidence")
