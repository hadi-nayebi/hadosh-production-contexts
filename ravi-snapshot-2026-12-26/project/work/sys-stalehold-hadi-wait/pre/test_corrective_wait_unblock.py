#!/usr/bin/env python3
"""Corrective-job unblock gate (SYS-HADI-WAIT-CORRECTIVE-UNBLOCK).

Enumeration (claim_proof): dependency target {waiting-on-Hadi lock,
other held, done} x purpose {corrective-for-that-wait (declared
corrects_finding), film-dependent, unrelated} x depends_on {target,
none} asserting write outcome: only a corrective job depending on the
still-waiting job refuses (and a corrective declaration naming a
non-waiting job refuses as a mismatch); film/between-units jobs keep
their lock dependency. Plus transitive closure, legacy depends field,
cycles, unknown/malformed dependencies, superseded target, transitions
(grandfathered offender, launch, edit-created, weakening removal /
retarget, repair), check naming, live-register recount, and the
known-bad shape catalogue over the predicate.
Run from OPS: python3 test_corrective_wait_unblock.py
"""
import copy, json, os, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jobsdb

CP = dict(scope="single",
          boundary="in scope: probe job; out of scope: everything else",
          reference="live SYS-DAILIES-HADI-WAIT shape",
          known_bad="corrective job depending on LOCK-U3 accepted",
          live_shape="live jobs.json waiting_on census")
START = "2026-12-26T03:00:00-05:00"


def job(**kw):
    j = dict(id="PROBE-1", type="build", status="scheduled", kind="system",
             est_min=5, claim_proof=copy.deepcopy(CP), depends_on=[],
             hold="probe hold reason text")
    j.update(kw)
    return j


TARGETS = {
    "waiting lock": job(id="LOCK-U3", type="ops", kind="video",
                        status="held", waiting_on="hadi"),
    "other held": job(id="OTHER-HELD", status="held"),
    "done": job(id="DONE-LOCK", type="ops", kind="video", status="done",
                waiting_on="hadi", started_at=START,
                finished_at="2026-12-26T09:00:00-05:00"),
}
fails = []
passes = 0


def chk(name, cond, msg=""):
    global passes
    passes += bool(cond)
    print(("PASS " if cond else "FAIL ") + name
          + ("" if cond else f"  {msg}"))
    if not cond:
        fails.append(name)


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


# --- enumeration: target x purpose x depends -------------------------------
cells = 0
for t_label, target in TARGETS.items():
    for purpose in ("corrective", "film", "unrelated"):
        for dep in ("target", "none"):
            cells += 1
            kw = {}
            if purpose == "corrective":
                kw["corrects_finding"] = {
                    "rule": "DAILIES", "waiting_on_job": target["id"]}
            if purpose == "film":
                kw["kind"] = "video"
            kw["depends_on"] = [target["id"]] if dep == "target" else []
            new = job(**kw)
            ok, msg = attempt([copy.deepcopy(target)],
                              lambda d, n=new: d["jobs"].append(n))
            if purpose == "corrective" and t_label == "waiting lock":
                want = dep == "none"
            elif purpose == "corrective" and t_label == "other held":
                want = False  # declaration names a non-waiting job
            else:
                want = True
            chk(f"register target={t_label} purpose={purpose} dep={dep} "
                f"-> {'accept' if want else 'refuse'}",
                ok == want and (want or "corrective" in msg), msg[:200])
print(f"enumeration cells: {cells}")

# --- closure shapes ----------------------------------------------------------
LOCK = TARGETS["waiting lock"]
CORR = {"rule": "DAILIES", "waiting_on_job": "LOCK-U3"}


def reg(name, prev, new, want):
    ok, msg = attempt(prev, lambda d: d["jobs"].append(new))
    chk(name, ok == want and (want or "corrective" in msg), msg[:200])


reg("transitive via MID refuses",
    [copy.deepcopy(LOCK), job(id="MID-1", depends_on=["LOCK-U3"])],
    job(corrects_finding=dict(CORR), depends_on=["MID-1"]), False)
reg("transitive two hops refuses",
    [copy.deepcopy(LOCK), job(id="MID-1", depends_on=["LOCK-U3"]),
     job(id="MID-2", depends_on=["MID-1"])],
    job(corrects_finding=dict(CORR), depends_on=["MID-2"]), False)
reg("cycle not reaching lock accepts",
    [copy.deepcopy(LOCK), job(id="MID-1", depends_on=["MID-2"]),
     job(id="MID-2", depends_on=["MID-1"])],
    job(corrects_finding=dict(CORR), depends_on=["MID-1"]), True)
reg("legacy depends field reaching lock refuses",
    [copy.deepcopy(LOCK)],
    job(corrects_finding=dict(CORR), depends_on=None,
        depends=["LOCK-U3"]), False)
reg("depends_on empty overrides legacy depends (focus read) accepts",
    [copy.deepcopy(LOCK)],
    job(corrects_finding=dict(CORR), depends_on=[],
        depends=["LOCK-U3"]), True)
reg("unknown dependency in closure refuses",
    [copy.deepcopy(LOCK)],
    job(corrects_finding=dict(CORR), depends_on=["NOPE-1"]), False)
reg("malformed intermediate depends_on refuses",
    [copy.deepcopy(LOCK), job(id="MID-1", depends_on=42)],
    job(corrects_finding=dict(CORR), depends_on=["MID-1"]), False)
reg("superseded target refuses",
    [job(id="LOCK-U3", status="superseded", waiting_on="hadi")],
    job(corrects_finding=dict(CORR), depends_on=[]), False)
reg("waiting_on truthy non-hadi still waiting, dep refuses",
    [job(id="LOCK-U3", status="held", waiting_on=True)],
    job(corrects_finding=dict(CORR), depends_on=["LOCK-U3"]), False)
reg("waiting_on empty is not waiting, declaration refuses",
    [job(id="LOCK-U3", status="held", waiting_on="")],
    job(corrects_finding=dict(CORR), depends_on=[]), False)
reg("done corrective history depending on lock accepts",
    [copy.deepcopy(LOCK)],
    job(corrects_finding=dict(CORR), depends_on=["LOCK-U3"],
        status="done", started_at=START,
        finished_at="2026-12-26T09:00:00-05:00",
        code_done=dict(derived=[], derived_none="probe", hostile=[],
                       hostile_na="probe"),
        prose_count_evidence=dict(claim="none", reason="probe"),
        census_evidence=dict(claim="none", reason="probe")), True)

# --- transitions -------------------------------------------------------------
def trans(name, prev, mutate, want):
    ok, msg = attempt(prev, mutate)
    chk(name, ok == want and (want or "corrective" in msg), msg[:240])


grand = [copy.deepcopy(LOCK),
         job(id="PROBE-1", corrects_finding=dict(CORR),
             depends_on=["LOCK-U3"])]
trans("grandfathered unrelated edit passes", copy.deepcopy(grand),
      lambda d: d["jobs"][1].update(note="touched"), True)
trans("grandfathered launch to running refuses", copy.deepcopy(grand),
      lambda d: d["jobs"][1].update(status="running", worker="probe",
                                    started_at=START), False)
trans("grandfathered park to held passes", copy.deepcopy(grand),
      lambda d: d["jobs"][1].update(status="held"), True)
trans("grandfathered fix (drop dependency) passes", copy.deepcopy(grand),
      lambda d: d["jobs"][1].update(depends_on=[]), True)
trans("grandfathered close to done passes", copy.deepcopy(grand),
      lambda d: d["jobs"][1].update(
          status="done", started_at=START,
          finished_at="2026-12-26T09:00:00-05:00",
          code_done=dict(derived=[], derived_none="probe", hostile=[],
                         hostile_na="probe"),
          prose_count_evidence=dict(claim="none", reason="probe"),
          census_evidence=dict(claim="none", reason="probe")), True)

clean = [copy.deepcopy(LOCK),
         job(id="PROBE-1", corrects_finding=dict(CORR), depends_on=[])]
trans("edit adding lock dependency refuses", copy.deepcopy(clean),
      lambda d: d["jobs"][1].update(depends_on=["LOCK-U3"]), False)
trans("edit removing declaration while clear passes",
      copy.deepcopy(clean),
      lambda d: d["jobs"][1].pop("corrects_finding"), True)
blocked = [copy.deepcopy(LOCK), job(id="MID-1", depends_on=[]),
           job(id="PROBE-1", corrects_finding=dict(CORR),
               depends_on=["MID-1"])]
trans("intermediate edit reaching lock refuses", copy.deepcopy(blocked),
      lambda d: d["jobs"][1].update(depends_on=["LOCK-U3"]), False)
trans("weakening: remove declaration, keep dependency, refuses",
      copy.deepcopy(grand),
      lambda d: d["jobs"][1].pop("corrects_finding"), False)
# grand is grandfathered-invalid, so weakening needs a valid recorded
# declaration whose closure reaches the lock only via a later edit in
# the same write: retarget + add dependency in one edit.
two_locks = [copy.deepcopy(LOCK),
             job(id="LOCK-U4", type="ops", kind="video", status="held",
                 waiting_on="hadi"),
             job(id="PROBE-1", corrects_finding=dict(CORR),
                 depends_on=[])]
trans("weakening: retarget declaration + depend on old lock refuses",
      copy.deepcopy(two_locks),
      lambda d: d["jobs"][2].update(
          corrects_finding={"rule": "DAILIES",
                            "waiting_on_job": "LOCK-U4"},
          depends_on=["LOCK-U3"]), False)
trans("repair: retarget declaration, closure clear, passes",
      copy.deepcopy(two_locks),
      lambda d: d["jobs"][2].update(
          corrects_finding={"rule": "STALEHOLD",
                            "waiting_on_job": "LOCK-U4"}), True)
trans("lock finishing in same edit accepts corrective dependency",
      copy.deepcopy(clean),
      lambda d: (d["jobs"][0].update(
          status="done", started_at=START,
          finished_at="2026-12-26T09:00:00-05:00"),
          d["jobs"][1].update(depends_on=["LOCK-U3"])), True)

# --- check naming ------------------------------------------------------------
issues = jobsdb.corrective_wait_issues({"jobs": grand})
chk("check names grandfathered offender",
    len(issues) == 1 and "PROBE-1" in issues[0], repr(issues))
chk("check silent on clean register",
    jobsdb.corrective_wait_issues({"jobs": clean}) == [])

# --- live register recount ---------------------------------------------------
live = json.load(open(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "jobs.json")))
locks = [j["id"] for j in live["jobs"]
         if j.get("waiting_on") == "hadi" and j.get("status") == "held"]
print("live held waiting-on-Hadi locks:", locks)
corr = [j for j in live["jobs"] if "corrects_finding" in j]
print("live corrective jobs:", [(j["id"], j["corrects_finding"],
                                 j.get("depends_on")) for j in corr])
for lk in locks:
    rows = [j["id"] for j in live["jobs"]
            if isinstance(j.get("depends_on"), list)
            and lk in j["depends_on"]
            and j.get("status") not in ("done", "superseded")]
    bad = [j["id"] for j in corr if lk in (j.get("depends_on") or [])]
    print(f"live {lk} open dependents: {len(rows)}; "
          f"corrective dependents: {len(bad)}")
    chk(f"live no corrective job depends on {lk}", bad == [])
chk("live both corrective jobs unblocked",
    {j["id"] for j in corr}
    >= {"SYS-DAILIES-HADI-WAIT", "SYS-STALEHOLD-HADI-WAIT"}
    and all(j.get("depends_on") == [] for j in corr
            if j["id"] in ("SYS-DAILIES-HADI-WAIT",
                           "SYS-STALEHOLD-HADI-WAIT")))
chk("live corrective_wait_issues empty",
    jobsdb.corrective_wait_issues(live) == [],
    repr(jobsdb.corrective_wait_issues(live)))

# --- known-bad catalogue -----------------------------------------------------
from known_bad_shapes import assert_all_fail, probe
base_in = {"id": "PROBE-1", "status": "scheduled",
           "corrects_finding": dict(CORR), "depends_on": []}


def gate_ok(x):
    return isinstance(x, dict) and jobsdb.corrective_wait_problem(
        x, [x, LOCK]) is None


report = probe(gate_ok, base_in)
print("catalogue:", {s: r["mutants"] for s, r in report.items()})
ID_WHY = ("id is validate()'s read; this predicate reads it only to "
          "refuse a self-naming declaration; equivalent")
STATUS_WHY = ("status is the transition gate's read (launch/grandfather "
              "cells above), not the predicate's; equivalent")
DECL_WHY = ("no declaration = not a corrective job by design; removing "
            "a RECORDED declaration is the weakening guard's read, "
            "probed in transitions; equivalent on a fresh record")
NODEP_WHY = ("absent/empty depends_on is a provably clear closure, "
             "read the same way by focus._deps; equivalent")
RULE_WHY = ("rule name is not validated against the drift vocabulary; "
            "the guard keys on waiting_on_job, so a respelled rule "
            "still declares and still refuses; equivalent")
try:
    assert_all_fail(
        gate_ok, base_in,
        allow_surviving={
            ("missing_vs_empty", "id deleted"): ID_WHY,
            ("missing_vs_empty", "id set None"): ID_WHY,
            ("missing_vs_empty", "id set []"): ID_WHY,
            ("missing_vs_empty", "id set {}"): ID_WHY,
            ("missing_vs_empty", "id set ''"): ID_WHY,
            ("missing_vs_empty", "status deleted"): STATUS_WHY,
            ("missing_vs_empty", "status set None"): STATUS_WHY,
            ("missing_vs_empty", "status set []"): STATUS_WHY,
            ("missing_vs_empty", "status set {}"): STATUS_WHY,
            ("missing_vs_empty", "status set ''"): STATUS_WHY,
            ("missing_vs_empty", "corrects_finding deleted"): DECL_WHY,
            ("missing_vs_empty", "depends_on deleted"): NODEP_WHY,
            ("missing_vs_empty", "depends_on set None"): NODEP_WHY,
            ("missing_vs_empty", "depends_on set ''"): NODEP_WHY,
            ("proof_not_content_bound",
             "id data mutated, proof untouched"): ID_WHY,
            ("proof_not_content_bound",
             "status data mutated, proof untouched"): STATUS_WHY,
            ("proof_not_content_bound",
             "corrects_finding.rule data mutated, proof untouched"):
                RULE_WHY,
            ("enum_and_spelling", "id string -> 'FOO'"): ID_WHY,
            ("enum_and_spelling", "id string -> ' PROBE-1 '"): ID_WHY,
            ("enum_and_spelling", "id string -> 'PROBE-1+x'"): ID_WHY,
            ("enum_and_spelling", "id non-ASCII digit suffix"): ID_WHY,
            ("enum_and_spelling", "status string -> 'FOO'"): STATUS_WHY,
            ("enum_and_spelling", "status string -> 'SCHEDULED'"):
                STATUS_WHY,
            ("enum_and_spelling", "status string -> ' scheduled '"):
                STATUS_WHY,
            ("enum_and_spelling", "status string -> 'scheduled+x'"):
                STATUS_WHY,
            ("enum_and_spelling",
             "corrects_finding.rule string -> 'FOO'"): RULE_WHY,
            ("enum_and_spelling",
             "corrects_finding.rule string -> 'DAILIES+x'"): RULE_WHY,
            ("enum_and_spelling", "id key renamed (typo)"): ID_WHY,
            ("enum_and_spelling", "status key renamed (typo)"):
                STATUS_WHY,
            ("enum_and_spelling",
             "corrects_finding key renamed (typo)"): DECL_WHY,
            ("enum_and_spelling", "depends_on key renamed (typo)"):
                NODEP_WHY,
            ("set_equality_both_ways", "<root> extra entry invented"):
                "a job dict carries many fields; this gate reads only "
                "corrects_finding/depends_on, extra fields are other "
                "gates' reads; equivalent",
            ("set_equality_both_ways", "id container/entry deleted"):
                ID_WHY,
            ("set_equality_both_ways", "status container/entry deleted"):
                STATUS_WHY,
            ("set_equality_both_ways",
             "corrects_finding container/entry deleted"): DECL_WHY,
            ("set_equality_both_ways",
             "depends_on container/entry deleted"): NODEP_WHY,
        },
        # Not applicable, with reasons: no evidence list, duplicate
        # entries, numeric field, paired inputs, counted identities,
        # boundary/span, timestamps, matrices, tolerance or extent in
        # the predicate input; depends_on is empty in the base, so
        # malformed entries/containers are probed directly in the
        # closure cells above and in probe.py.
        allow_not_applicable=[
            "declared_evidence_skipped", "duplicate_keep_last",
            "bool_fraction_as_int", "nonfinite_value", "one_side_only",
            "identity_swap_count_preserving", "boundary_and_span",
            "malformed_mixed_entries", "timestamp_value",
            "matrix_improper", "tolerance_perturbation",
            "wrong_container", "extent_vs_origin"])
    chk("known-bad catalogue assert_all_fail", True)
except AssertionError as e:
    chk("known-bad catalogue assert_all_fail", False, str(e)[:2000])

print(f"checks pass: {passes} fail: {len(fails)}")
print(f"\n{'ALL PASS' if not fails else 'FAILURES: ' + ', '.join(fails)}")
sys.exit(1 if fails else 0)
