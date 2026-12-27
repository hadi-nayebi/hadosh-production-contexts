#!/usr/bin/env python3
"""Estimate-rebase gate (SYS-ESTIMATE-REBASE-REPEAT, Dec 26 2026).

Enumeration (claim_proof): family size {1,2,3} x last-sibling
actual/est ratio {<1, 1-1.5, =1.5, >1.5} x candidate est {stale
under half, stale, rebased, reason-recorded} asserting
accept/refuse-by-name on registering the candidate. Plus transitions
(grandfathered stale named by check, unrelated edits pass, launch /
park / weaken / worsen rules, sibling finishing in the same edit),
family spellings (chunk C1/C01, round -2, REV-/unit distinct,
leading-zero numbers not rounds), last-sibling-learned, hostile
estimate/reason/timestamp shapes, live-register recount, and the
known-bad shape catalogue over the predicate.
Run from OPS: python3 test_estimate_rebase.py
"""
import copy, json, os, sys, tempfile
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jobsdb

CP = dict(scope="single",
          boundary="in scope: probe job; out of scope: everything else",
          reference="U3-REBIND-C03-BEAD est 30 after C01 actual 37.4",
          known_bad="stale sibling launched unnamed",
          live_shape="live jobs.json families x est vs actual")
REASON = "this chunk is half the frames of the last, measured"
LONG = "one honest binding session, queues included"
T0 = datetime(2026, 12, 26, 3, 0, tzinfo=timezone(timedelta(hours=-5)))


def ts(minutes):
    return (T0 + timedelta(minutes=minutes)).isoformat()


def job(**kw):
    j = dict(id="U3-REBIND-C03-BEAD", type="build", status="scheduled",
             worker="probe", kind="video", started_at=ts(0), est_min=30,
             long_reason=LONG, claim_proof=copy.deepcopy(CP),
             code_done=dict(derived=[], derived_none="probe",
                            hostile=[], hostile_na="probe"),
             hold="probe hold reason")
    j.update(kw)
    return j


def sibling(actual, est=15, jid="U3-REBIND-C01-BEAD", start=0, **kw):
    j = job(id=jid, status="done", est_min=est, started_at=ts(start),
            finished_at=ts(start + actual))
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
    print(("PASS " if cond else "FAIL ") + name
          + ("" if cond else f"  {msg}"))
    if not cond:
        fails.append(name)


# --- enumeration: registering a candidate -----------------------------------
# sibling est 15; actuals give ratios <1, 1-1.5, =1.5, >1.5 (37.4 live).
RATIOS = {"<1": 10.0, "1-1.5": 20.0, "=1.5": 22.5, ">1.5": 37.4}
CANDS = {"stale-half": dict(est_min=15),
         "stale": dict(est_min=30),
         "rebased": dict(est_min=38),
         "reason": dict(est_min=30, est_rebase_reason=REASON)}
cells = 0
for fam_size in (1, 2, 3):
    for r_label, actual in RATIOS.items():
        for c_label, c_kw in CANDS.items():
            cells += 1
            prev = []
            if fam_size >= 2:
                prev.append(sibling(actual))
            if fam_size == 3:  # earlier sibling, finished before last
                prev.append(sibling(50.0, jid="U3-REBIND-C02-BEAD",
                                    start=-120))
            cand = job(**c_kw)
            ok, msg = attempt(prev, lambda d, n=cand: d["jobs"].append(n))
            stale = fam_size >= 2 and actual > 1.5 * 15 \
                and c_kw["est_min"] < actual \
                and "est_rebase_reason" not in c_kw
            chk(f"register fam={fam_size} ratio={r_label} cand={c_label}"
                f" -> {'refuse' if stale else 'accept'}",
                ok == (not stale)
                and (not stale or "estimate-rebase" in msg), msg[:200])
print(f"enumeration cells: {cells}")

# --- transitions --------------------------------------------------------------
SIB = sibling(37.4)
STALE = job()  # est 30 < 37.4, grandfathered when pre-existing


def trans(name, prev, mutate, want, gate="estimate-rebase"):
    ok, msg = attempt(copy.deepcopy(prev), mutate)
    chk(name, ok == want and (want or gate in msg), msg[:220])


trans("grandfathered unrelated edit passes", [SIB, STALE],
      lambda d: d["jobs"][1].update(note="touched"), True)
trans("grandfathered launch to running refuses", [SIB, STALE],
      lambda d: d["jobs"][1].update(status="running"), False)
trans("grandfathered to waiting_blender_admission refuses", [SIB, STALE],
      lambda d: d["jobs"][1].update(
          status="waiting_blender_admission"), False)
trans("grandfathered park to held passes", [SIB, STALE],
      lambda d: d["jobs"][1].update(status="held"), True)
trans("held stale release to scheduled refuses",
      [SIB, job(status="held")],
      lambda d: d["jobs"][1].update(status="scheduled"), False)
trans("grandfathered est raise still stale passes", [SIB, STALE],
      lambda d: d["jobs"][1].update(est_min=35), True)
trans("grandfathered est lower refuses", [SIB, STALE],
      lambda d: d["jobs"][1].update(est_min=20), False)
trans("grandfathered rebase passes", [SIB, STALE],
      lambda d: d["jobs"][1].update(est_min=38), True)
trans("grandfathered reason recorded passes", [SIB, STALE],
      lambda d: d["jobs"][1].update(est_rebase_reason=REASON), True)
trans("reason removed refuses",
      [SIB, job(est_rebase_reason=REASON)],
      lambda d: d["jobs"][1].pop("est_rebase_reason"), False)
trans("est lowered from rebased to stale refuses",
      [SIB, job(est_min=38)],
      lambda d: d["jobs"][1].update(est_min=30), False)
trans("register stale held refuses", [SIB],
      lambda d: d["jobs"].append(job(status="held")), False)
trans("register stale running refuses", [SIB],
      lambda d: d["jobs"].append(job(status="running")), False)
trans("register stale code-done refuses",
      [SIB, job(id="REV-U3-REBIND-C03-BEAD", type="review",
                reviews=["U3-REBIND-C03-BEAD"])],
      lambda d: d["jobs"].append(job(status="code-done")), False)
trans("register stale done history passes", [SIB],
      lambda d: d["jobs"].append(
          job(status="done", finished_at=ts(90))), True)
trans("register stale superseded passes", [SIB],
      lambda d: d["jobs"].append(job(status="superseded")), True)
# Sibling finishing in this edit: closing it must not be blocked by the
# pre-existing scheduled sibling it makes stale; registering a NEW
# stale sibling in that same batch is refused.
RUNNING_SIB = job(id="U3-REBIND-C01-BEAD", status="running", est_min=15,
                  started_at=ts(0))
trans("sibling finishes, candidate untouched passes",
      [RUNNING_SIB, STALE],
      lambda d: d["jobs"][0].update(status="done",
                                     finished_at=ts(37.4)), True)
trans("sibling finishes + new stale sibling refuses",
      [RUNNING_SIB],
      lambda d: (d["jobs"][0].update(status="done",
                                      finished_at=ts(37.4)),
                 d["jobs"].append(job())), False)
# Last sibling learned: earlier overrun, later done within ratio.
trans("last sibling within ratio clears gate",
      [sibling(50.0, jid="U3-REBIND-C01-BEAD", start=-120),
       sibling(20.0, jid="U3-REBIND-C02-BEAD", start=0)],
      lambda d: d["jobs"].append(job()), True)
# Later done sibling unmeasurable: earlier trigger still applies.
trans("later unmeasurable sibling keeps trigger",
      [SIB, job(id="U3-REBIND-C02-BEAD", status="done", est_min=15,
                started_at=ts(60), finished_at=None)],
      lambda d: d["jobs"].append(job()), False)
trans("superseded sibling is no trigger",
      [sibling(37.4, status="superseded")],
      lambda d: d["jobs"].append(job()), True)
trans("sibling est unreadable is no trigger",
      [sibling(37.4, est="15")],
      lambda d: d["jobs"].append(job()), True)

# --- family spellings ---------------------------------------------------------
FAMS = [("U3-REBIND-C01-BEAD", "U3-REBIND-C3-BEAD", True),
        ("U3-REBIND-C1-BEAD", "U3-REBIND-C03-BEAD", True),
        ("DAILY-U3-C1", "DAILY-U3-C2", True),
        ("SYS-FOO", "SYS-FOO-2", True),
        ("SYS-FOO-2", "SYS-FOO-3", True),
        ("U3-REBIND-C01-BEAD", "REV-U3-REBIND-C03-BEAD", False),
        ("U3-REBIND-C01-BEAD", "U4-REBIND-C03-BEAD", False),
        ("OPS-RULES-0155", "OPS-RULES-0156", False),
        ("U1-ARC-123", "U1-ARC-124", False),
        ("X-C123-Y", "X-C124-Y", False),
        ("DAILY-U3-C6-CHUNK", "DAILY-U3-C5", False)]
for a, b, same in FAMS:
    chk(f"family {a} vs {b} same={same}",
        (jobsdb.estimate_family(a) == jobsdb.estimate_family(b)) == same,
        f"{jobsdb.estimate_family(a)} vs {jobsdb.estimate_family(b)}")

# --- hostile shapes (predicate never crashes, never silently passes) ---------
cand = job()
for label, kw in [("est True", dict(est_min=True)),
                  ("est NaN", dict(est_min=float("nan"))),
                  ("est inf", dict(est_min=float("inf"))),
                  ("est string", dict(est_min="30")),
                  ("est zero", dict(est_min=0)),
                  ("est negative", dict(est_min=-5)),
                  ("est huge", dict(est_min=10 ** 400)),
                  ("reason list", dict(est_rebase_reason=[REASON])),
                  ("reason short", dict(est_rebase_reason="smaller")),
                  ("reason dict", dict(est_rebase_reason={"x": REASON})),
                  ("reason blank", dict(est_rebase_reason="   "))]:
    c = job(**kw)
    p = jobsdb.estimate_rebase_problem(c, [SIB, c])
    # unreadable est is the long-job gate's refusal (None here);
    # a readable stale est with a malformed reason must be named.
    want_named = label.startswith("reason")
    chk(f"hostile {label} -> {'named' if want_named else 'other gate'}",
        (p is not None) == want_named, str(p)[:160])
for label, sib in [("sibling finish garbage",
                    sibling(37.4, finished_at="garbage")),
                   ("sibling finish bool",
                    sibling(37.4, finished_at=True)),
                   ("sibling finish before start",
                    sibling(-5.0)),
                   ("sibling start missing",
                    sibling(37.4, started_at=None))]:
    chk(f"hostile {label} -> no trigger, no crash",
        jobsdb.estimate_rebase_problem(cand, [sib, cand]) is None)
epoch_sib = sibling(37.4)
epoch_sib["started_at"] = T0.timestamp()
epoch_sib["finished_at"] = str(T0.timestamp() + 37.4 * 60)
chk("epoch + epoch-string sibling times still trigger",
    jobsdb.estimate_rebase_problem(cand, [epoch_sib, cand]) is not None)
chk("predicate survives non-dict rows / bad ids",
    jobsdb.estimate_rebase_problem(cand, [None, 42, "x", {}, cand])
    is None
    and jobsdb.estimate_rebase_problem({"id": ["x"]}, [SIB]) is None
    and jobsdb.estimate_rebase_problem(None, [SIB]) is None)

# --- check naming -------------------------------------------------------------
reg = {"requests": [], "jobs": [SIB, job(),
                                job(id="U3-REBIND-C04-BEAD",
                                    status="held"),
                                job(id="U3-REBIND-C05-BEAD",
                                    status="running"),
                                job(id="U3-REBIND-C06-BEAD",
                                    status="done", finished_at=ts(90))]}
named = jobsdb.estimate_rebase_issues(reg)
chk("check names scheduled+held stale only",
    len(named) == 2 and "C03" in named[0] and "C04" in named[1],
    str(named))

# --- live recount ---------------------------------------------------------------
live = jobsdb.read()
live_named = jobsdb.estimate_rebase_issues(live)
print("live named:", live_named)
jobsdb.validate(live)
chk("live register validates (history-safe)", True)

# --- known-bad shape catalogue over the predicate -----------------------------
from known_bad_shapes import assert_all_fail, probe
base_in = {"id": "U3-REBIND-C03-BEAD", "status": "scheduled",
           "est_min": 38}


def gate_ok(x):
    return isinstance(x, dict) \
        and x.get("status") in jobsdb.ESTIMATE_REBASE_NAMED_STATUSES \
        and jobsdb.estimate_family(x.get("id")) \
        == "U3-REBIND-C#-BEAD" \
        and jobsdb._est_value(x) is not None \
        and jobsdb.estimate_rebase_problem(x, [SIB, x]) is None


report = probe(gate_ok, base_in)
print("catalogue:", {s: v["mutants"] for s, v in report.items()})
EST_WHY = ("estimate still at/above the last actual 37.4; the gate "
           "judges staleness against the measured actual, not one "
           "exact value; equivalent")
try:
    assert_all_fail(
        gate_ok, base_in,
        allow_surviving={
            ("bool_fraction_as_int", "est_min int -> +0.5"): EST_WHY,
            ("proof_not_content_bound",
             "est_min data mutated, proof untouched"): EST_WHY,
            ("set_equality_both_ways", "<root> extra entry invented"):
                "a job dict carries many fields; this gate reads only "
                "id/status/est_min/est_rebase_reason, extra fields "
                "are other gates' reads; equivalent",
            ("tolerance_perturbation", "est_min value x(1+0.0005)"):
                EST_WHY,
            ("tolerance_perturbation", "est_min value x(1+0.004)"):
                EST_WHY,
        },
        allow_not_applicable=[
            "declared_evidence_skipped", "duplicate_keep_last",
            "one_side_only", "identity_swap_count_preserving",
            "boundary_and_span", "malformed_mixed_entries",
            "timestamp_value", "matrix_improper", "wrong_container",
            "extent_vs_origin"])
    chk("known-bad catalogue: every shape fails or is named", True)
except AssertionError as e:
    chk("known-bad catalogue: every shape fails or is named", False,
        str(e)[:600])

print(f"\n{len(fails)} FAIL" if fails else "\nALL PASS")
sys.exit(1 if fails else 0)
