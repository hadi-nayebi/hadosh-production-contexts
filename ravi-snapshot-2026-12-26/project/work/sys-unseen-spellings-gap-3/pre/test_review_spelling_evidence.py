#!/usr/bin/env python3
"""Review spelling/shape evidence gate (SYS-UNSEEN-SPELLINGS-GAP-2,
Dec 26 2026).

Enumeration: transition {new done, scheduled/running/held/
superseded -> done, done unrelated edit, done verdict change,
running verdict write, running no verdict, supersede, re-type
review->ops closing, ops->review closing, build/ops closing} x
evidence {valid claim census+plant, claim none+reason, absent,
census only, plant only} asserting accept/refuse-by-name. Plus
record shapes (wrong-type containers, claim none contradictions,
census command/cwd/count/log shapes incl. count not printed in log,
plant spelling/outcome/result shapes), weakening (valid record
removed/invalidated vs replaced, invalid history untouched), the
three live archive rows since the 08:52:19 baseline replayed as
closes, and the known-bad shape catalogue over the record predicate.
Run from OPS: python3 test_review_spelling_evidence.py
"""
import copy, json, os, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jobsdb

CP = dict(scope="single",
          boundary="in scope: probe job; out of scope: everything else",
          reference="live review closes Dec 26 2026",
          known_bad="review closes with spelling claim, no census/plant",
          live_shape="archive rows 201/202/205 since 08:52:19 baseline")
START = "2026-12-26T03:00:00-05:00"
FINISH = "2026-12-26T04:00:00-05:00"
EVIDENCE = {
    "claim": "claim numbers bind whole (dimension, fraction spellings)",
    "census": {"command": "python3 ~/workspace/projects/section-zero-"
                          "blender/work/sys-unseen-spellings-gap-2/census.py",
               "cwd": "OPS", "count_outside": 10,
               "log": "~/workspace/projects/section-zero-blender/work/"
                      "sys-unseen-spellings-gap-2/census.log"},
    "unseen_plant": {"spelling": "1280X720",
                     "outcome": "refused_by_name",
                     "result": "refused by name: 1280X720 not printed whole"},
}
NONE = {"claim": "none",
        "reason": "no spelling/shape enumeration claimed in this review"}


def review(**kw):
    j = dict(id="REV-PROBE-1", type="review", status="running",
             worker="probe", kind="system", started_at=START, est_min=5,
             claim_proof=copy.deepcopy(CP), reviews=["PROBE-1"],
             hold="probe hold reason")
    j.update(kw)
    return j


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
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else f"  {msg}"))
    if not cond:
        fails.append(name)


def close(prev_status, evidence="absent", **prev_kw):
    prev = review(status=prev_status, **prev_kw)
    fields = dict(status="done", method_verdict="right way",
                  finished_at=FINISH)
    if evidence != "absent":
        fields["spelling_shape_evidence"] = copy.deepcopy(evidence)
    return [prev], lambda d: d["jobs"][0].update(fields)


# --- enumeration: transition x evidence -------------------------------------
EVIDENCES = {"valid": EVIDENCE, "none": NONE, "absent": "absent",
             "census only": {"claim": EVIDENCE["claim"],
                             "census": EVIDENCE["census"]},
             "plant only": {"claim": EVIDENCE["claim"],
                            "unseen_plant": EVIDENCE["unseen_plant"]}}
cells = 0
for trans in ("scheduled", "running", "held", "superseded"):
    for ev_name, ev in EVIDENCES.items():
        cells += 1
        prev, mut = close(trans, ev)
        ok, msg = attempt(prev, mut)
        want = ev_name in ("valid", "none")
        chk(f"enum {trans}->done evidence={ev_name} "
            f"-> {'accept' if want else 'refuse'}",
            ok == want and (want or "spelling_shape_evidence" in msg), msg)
# new review born done
for ev_name, ev in EVIDENCES.items():
    cells += 1
    born = review(status="done", method_verdict="right way",
                  finished_at=FINISH)
    if ev != "absent":
        born["spelling_shape_evidence"] = copy.deepcopy(ev)
    ok, msg = attempt([], lambda d, b=born: d["jobs"].append(b))
    want = ev_name in ("valid", "none")
    chk(f"enum new done evidence={ev_name} -> {'accept' if want else 'refuse'}",
        ok == want and (want or "spelling_shape_evidence" in msg), msg)
print(f"enumeration cells {cells}")

# --- non-closing transitions -------------------------------------------------
# done history, unrelated edit, no evidence: pass (never rewritten)
prev = [review(status="done", method_verdict="right way", finished_at=FINISH)]
ok, msg = attempt(prev, lambda d: d["jobs"][0].update(note="touched"))
chk("done history unrelated edit -> accept", ok, msg)
# done verdict change without evidence: refuse
ok, msg = attempt(prev, lambda d: d["jobs"][0].update(
    method_verdict="shortcut"))
chk("done verdict change no evidence -> refuse",
    not ok and "spelling_shape_evidence" in msg, msg)
# done verdict change with evidence: accept
ok, msg = attempt(prev, lambda d: d["jobs"][0].update(
    method_verdict="shortcut",
    spelling_shape_evidence=copy.deepcopy(EVIDENCE)))
chk("done verdict change with evidence -> accept", ok, msg)
# running verdict write without evidence: refuse; with: accept
prev = [review()]
ok, msg = attempt(prev, lambda d: d["jobs"][0].update(
    method_verdict="right way", finished_at=FINISH))
chk("running verdict write no evidence -> refuse",
    not ok and "spelling_shape_evidence" in msg, msg)
ok, msg = attempt(prev, lambda d: d["jobs"][0].update(
    method_verdict="right way", finished_at=FINISH,
    spelling_shape_evidence=copy.deepcopy(NONE)))
chk("running verdict write claim none -> accept", ok, msg)
# review_verdicts write is a verdict write too
ok, msg = attempt(prev, lambda d: d["jobs"][0].update(
    review_verdicts={"PROBE-1": "right way"}, finished_at=FINISH))
chk("running review_verdicts write no evidence -> refuse",
    not ok and "spelling_shape_evidence" in msg, msg)
# running, no verdict, no evidence: accept; supersede: accept
ok, msg = attempt(prev, lambda d: d["jobs"][0].update(note="working"))
chk("running no verdict -> accept", ok, msg)
ok, msg = attempt(prev, lambda d: d["jobs"][0].update(status="superseded"))
chk("supersede no verdict -> accept", ok, msg)
# re-type evasion both ways
prev, mut = close("running", "absent")
ok, msg = attempt(prev, lambda d: d["jobs"][0].update(
    type="ops", status="done", method_verdict="right way",
    finished_at=FINISH))
chk("re-type review->ops closing no evidence -> refuse",
    not ok and "spelling_shape_evidence" in msg, msg)
prev = [review(type="ops")]
ok, msg = attempt(prev, lambda d: d["jobs"][0].update(
    type="review", status="done", method_verdict="right way",
    finished_at=FINISH))
chk("re-type ops->review closing no evidence -> refuse",
    not ok and "spelling_shape_evidence" in msg, msg)
# build/ops closing need no spelling evidence (code_done gate is theirs)
build = review(id="PROBE-1", type="build",
               code_done=dict(derived=[], derived_none="probe",
                              hostile=[], hostile_na="probe"))
build["prose_count_evidence"] = {"claim": "none",
                                 "reason": "probe, no prose counts"}
ok, msg = attempt([build, review(status="scheduled")],
                  lambda d: d["jobs"][0].update(status="code-done"))
chk("build code-done no spelling evidence -> accept", ok, msg)
ops = review(id="OPS-1", type="ops")
ok, msg = attempt([ops], lambda d: d["jobs"][0].update(
    status="done", finished_at=FINISH))
chk("ops done no spelling evidence -> accept", ok, msg)

# --- weakening ----------------------------------------------------------------
prev = [review(spelling_shape_evidence=copy.deepcopy(EVIDENCE))]
ok, msg = attempt(prev, lambda d: d["jobs"][0].pop(
    "spelling_shape_evidence"))
chk("valid record removed -> refuse",
    not ok and "spelling_shape_evidence" in msg, msg)
ok, msg = attempt(prev, lambda d: d["jobs"][0].update(
    spelling_shape_evidence={"claim": "x"}))
chk("valid record invalidated -> refuse",
    not ok and "spelling_shape_evidence" in msg, msg)
ok, msg = attempt(prev, lambda d: d["jobs"][0].update(
    spelling_shape_evidence=copy.deepcopy(NONE)))
chk("valid record replaced by valid -> accept", ok, msg)
prev = [review(status="done", method_verdict="right way",
               finished_at=FINISH,
               spelling_shape_evidence={"claim": "x"})]
ok, msg = attempt(prev, lambda d: d["jobs"][0].update(note="touched"))
chk("invalid history record unrelated edit -> accept", ok, msg)

# --- record shapes -------------------------------------------------------------
def shape_case(name, rec, want_ok, needle="spelling_shape_evidence"):
    prev, mut = close("running", rec)
    ok, msg = attempt(prev, mut)
    chk(f"shape {name} -> {'accept' if want_ok else 'refuse'}",
        ok == want_ok and (want_ok or needle in msg), msg)


shape_case("record string", "census done", False)
shape_case("record list", [], False)
shape_case("record null", None, False)
shape_case("claim empty", {"claim": " "}, False, "claim")
shape_case("claim int", {"claim": 42}, False, "claim")
shape_case("none no reason", {"claim": "none"}, False, "reason")
shape_case("none empty reason", {"claim": "none", "reason": ""},
           False, "reason")
shape_case("none with census",
           {"claim": "none", "reason": "r",
            "census": EVIDENCE["census"]}, False, "none")
shape_case("census string",
           {"claim": "x", "census": "ran it",
            "unseen_plant": EVIDENCE["unseen_plant"]}, False, "census")
shape_case("census empty dict",
           {"claim": "x", "census": {},
            "unseen_plant": EVIDENCE["unseen_plant"]}, False, "census")
for name, patch, needle in (
        ("command placeholder", {"command": "python3 <script>"}, "command"),
        ("command no prefix", {"command": "census.py"}, "command"),
        ("command empty", {"command": ""}, "command"),
        ("cwd wrong", {"cwd": "HOME"}, "cwd"),
        ("cwd missing", {"cwd": None}, "cwd"),
        ("count bool", {"count_outside": True}, "count_outside"),
        ("count string", {"count_outside": "0"}, "count_outside"),
        ("count negative", {"count_outside": -1}, "count_outside"),
        ("count float", {"count_outside": 0.0}, "count_outside"),
        ("count not printed", {"count_outside": 424242}, "count_outside"),
        ("log missing", {"log": ""}, "log"),
        ("log nonexistent", {"log": "~/no-such-census.log"}, "log")):
    rec = copy.deepcopy(EVIDENCE)
    rec["census"].update(patch)
    shape_case(f"census {name}", rec, False, needle)
for name, patch, needle in (
        ("spelling empty", {"spelling": ""}, "spelling"),
        ("spelling int", {"spelling": 42}, "spelling"),
        ("outcome silent", {"outcome": "silent_pass"}, "outcome"),
        ("outcome missing", {"outcome": None}, "outcome"),
        ("result empty", {"result": ""}, "result"),
        ("refused outcome silent result",
         {"result": "accepted quietly"}, "result")):
    rec = copy.deepcopy(EVIDENCE)
    rec["unseen_plant"].update(patch)
    shape_case(f"plant {name}", rec, False, needle)
shape_case("plant list",
           {"claim": "x", "census": EVIDENCE["census"],
            "unseen_plant": [EVIDENCE["unseen_plant"]]},
           False, "unseen_plant")
for outcome, result in (("flagged", "FAIL by name: unseen shape"),
                        ("accepted_finding", "accepted: must-fix filed"),
                        ("outside_boundary", "outside declared boundary")):
    rec = copy.deepcopy(EVIDENCE)
    rec["unseen_plant"].update(outcome=outcome, result=result)
    shape_case(f"plant outcome {outcome}", rec, True)

# --- live rows since baseline, replayed ---------------------------------------
OPS = os.path.dirname(os.path.abspath(__file__))
live = {j["id"]: j for j in
        json.load(open(os.path.join(OPS, "jobs.json")))["jobs"]}
rows = [json.loads(l) for l in open(os.path.join(OPS, "review-archive.jsonl"))]
since = [r for r in rows
         if r.get("repeat_key") == "worker_review critical: unseen spellings"
         and r.get("t", "") > "2026-12-26T08:52:19-05:00"]
chk("live rows since baseline = 3", len(since) == 3, str(len(since)))
for rid in sorted({r["review"] for r in since}):
    done = copy.deepcopy(live[rid])
    prev = copy.deepcopy(done)
    prev["status"] = "running"
    for k in ("method_verdict", "review_verdicts", "finished_at",
              "spelling_shape_evidence"):
        prev.pop(k, None)
    fields = {k: done[k] for k in ("status", "method_verdict",
                                   "finished_at") if k in done}
    ok, msg = attempt([prev], lambda d, f=fields: d["jobs"][0].update(f))
    chk(f"live close {rid} no evidence -> refuse",
        not ok and "spelling_shape_evidence" in msg, msg)

# --- known-bad shape catalogue over the record predicate ----------------------
try:
    import known_bad_shapes as kbs
    # Free-text fields (claim, census command, plant spelling/result)
    # are content the reviewer judges; the gate binds structure and
    # the census count to its log. Mutating one non-empty text to
    # another is an equivalent record, allowed by name below.
    FREE = ("free-text content judged by the reviewer; gate binds "
            "structure + census count to log; equivalent")
    allow = {}
    for label in ("claim data mutated, proof untouched",
                  "census.command data mutated, proof untouched",
                  "unseen_plant.spelling data mutated, proof untouched",
                  "unseen_plant.result data mutated, proof untouched"):
        allow[("proof_not_content_bound", label)] = FREE
    for label in ("claim string -> 'FOO'",
                  "claim string -> 'CLAIM NUMBERS BIND WHOLE "
                  "(DIMENSION, FRACTION SPELLINGS)'",
                  "claim string -> ' claim numbers bind whole "
                  "(dimension, fraction spellings) '",
                  "claim string -> 'claim numbers bind whole "
                  "(dimension, fraction spellings)+x'",
                  "census.command string -> ' python3 ~/workspace/"
                  "projects/section-zero-blender/work/"
                  "sys-unseen-spellings-gap-2/census.py '",
                  "census.command string -> 'python3 ~/workspace/"
                  "projects/section-zero-blender/work/"
                  "sys-unseen-spellings-gap-2/census.py+x'",
                  "census.log string -> ' ~/workspace/projects/"
                  "section-zero-blender/work/sys-unseen-spellings-"
                  "gap-2/census.log '",
                  "unseen_plant.spelling string -> 'FOO'",
                  "unseen_plant.spelling string -> ' 1280X720 '",
                  "unseen_plant.spelling string -> '1280X720+x'",
                  "unseen_plant.spelling non-ASCII digit suffix",
                  "unseen_plant.result string -> 'REFUSED BY NAME: "
                  "1280X720 NOT PRINTED WHOLE'",
                  "unseen_plant.result string -> ' refused by name: "
                  "1280X720 not printed whole '",
                  "unseen_plant.result string -> 'refused by name: "
                  "1280X720 not printed whole+x'"):
        allow[("enum_and_spelling", label)] = FREE
    for label in ("<root> extra entry invented",
                  "census extra entry invented",
                  "unseen_plant extra entry invented"):
        allow[("set_equality_both_ways", label)] = (
            "record carries free annotation fields by design")
    rep = kbs.assert_all_fail(
        lambda rec: not jobsdb.spelling_shape_record_problems(rec),
        copy.deepcopy(EVIDENCE),
        allow_surviving=allow,
        # base record has no list/span/timestamp/matrix/geometry
        # field for these shapes to mutate; wrong-container shapes
        # (census/plant as string/list) are probed explicitly above
        allow_not_applicable=[
            "declared_evidence_skipped", "duplicate_keep_last",
            "one_side_only", "identity_swap_count_preserving",
            "boundary_and_span", "malformed_mixed_entries",
            "timestamp_value", "matrix_improper",
            "wrong_container",
            "extent_vs_origin"])
    print("catalogue mutants:", sum(r["mutants"] for r in rep.values()),
          f"survivors allowed by name: {len(allow)}")
except AssertionError as e:
    fails.append(f"catalogue: {e}")
    print(f"FAIL catalogue: {e}")

if fails:
    print(f"FAILURES: {len(fails)}")
    sys.exit(1)
print("ALL PASS test_review_spelling_evidence")
