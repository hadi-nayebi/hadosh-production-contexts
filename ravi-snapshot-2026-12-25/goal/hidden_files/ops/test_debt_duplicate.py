"""SYS-DEBT-DUPLICATE: a duplicate request is closed, never work debt.

Enumeration (claim_proof): duplicate_of {absent, valid, missing target,
self} x jobs {none, scheduled, running, done} asserting debt/problem/
all_done, plus chain/cycle/malformed markers, jobs_diag orders, the live
register (H143 duplicate_of H145 must not flag), and the known-bad
catalogue over the classification.
"""
import copy
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dashboard as D
import known_bad_shapes as kbs

fails = []


def check(name, cond, detail=""):
    if not cond:
        fails.append(f"{name}: {detail}")


def reg(dup, job_status):
    """H1 (maybe duplicate), H2 the duplicated request, optional job on H1."""
    h1 = {"id": "H1", "source": "hadi", "text": "ask one"}
    if dup == "valid":
        h1["duplicate_of"] = "H2"
    elif dup == "missing":
        h1["duplicate_of"] = "H404"
    elif dup == "self":
        h1["duplicate_of"] = "H1"
    elif dup != "absent":
        h1["duplicate_of"] = dup
    jobs = [{"id": "J2", "request": "H2", "status": "done"}]
    if job_status != "none":
        jobs.append({"id": "J1", "request": "H1", "status": job_status})
    return {"requests": [h1, {"id": "H2", "source": "hadi", "text": "ask two"}],
            "jobs": jobs}


# ---- enumeration: duplicate_of x jobs -------------------------------------
# (debt, problem?, all_done) per cell, derived from the rule, not the code:
# absent+no job = real debt; valid duplicate = closed in every cell;
# missing/self = named problem in every cell, debt only with no job.
EXPECT = {
    "absent":  {"none": (True, False, False), "scheduled": (False, False, False),
                "running": (False, False, False), "done": (False, False, True)},
    "valid":   {j: (False, False, True) for j in ("none", "scheduled", "running", "done")},
    "missing": {"none": (True, True, False), "scheduled": (False, True, False),
                "running": (False, True, False), "done": (False, True, False)},
    "self":    {"none": (True, True, False), "scheduled": (False, True, False),
                "running": (False, True, False), "done": (False, True, False)},
}
for dup, by_job in EXPECT.items():
    for job_status, (debt, problem, all_done) in by_job.items():
        row = D.request_rows(reg(dup, job_status))[0]
        got = (row["debt"], bool(row["duplicate_problem"]), row["all_done"])
        check(f"enum {dup}x{job_status}", got == (debt, problem, all_done),
              f"got {got} want {(debt, problem, all_done)}")

# ---- beyond the table: chains, cycles, malformed markers ------------------
def rows_of(requests, jobs=()):
    return {r["id"]: r for r in D.request_rows({"requests": requests, "jobs": list(jobs)})}


chain = rows_of([{"id": "H1", "text": "a", "duplicate_of": "H2"},
                 {"id": "H2", "text": "b", "duplicate_of": "H3"},
                 {"id": "H3", "text": "c"}],
                [{"id": "J1", "request": "H3", "status": "running"}])
check("chain H1 closed", not chain["H1"]["debt"] and chain["H1"]["all_done"]
      and not chain["H1"]["duplicate_problem"], str(chain["H1"]))
check("chain H2 closed", not chain["H2"]["debt"] and chain["H2"]["all_done"], str(chain["H2"]))

cycle = rows_of([{"id": "H1", "text": "a", "duplicate_of": "H2"},
                 {"id": "H2", "text": "b", "duplicate_of": "H1"}])
check("cycle flagged both", all(cycle[h]["duplicate_problem"] and not cycle[h]["all_done"]
                                for h in ("H1", "H2")), str(cycle))

broken_chain = rows_of([{"id": "H1", "text": "a", "duplicate_of": "H2"},
                        {"id": "H2", "text": "b", "duplicate_of": "H404"}])
check("broken chain flagged", bool(broken_chain["H1"]["duplicate_problem"])
      and bool(broken_chain["H2"]["duplicate_problem"]), str(broken_chain))

for bad in (None, "", " H2", "H2 ", 123, True, ["H2"], {"id": "H2"}):
    row = D.request_rows(reg(bad, "none"))[0]
    check(f"malformed {bad!r}", bool(row["duplicate_problem"]) and row["debt"]
          and not row["all_done"], str(row))

# a valid duplicate keeps its own jobs visible but stays closed
row = D.request_rows(reg("valid", "running"))[0]
check("valid dup keeps jobs", len(row["jobs"]) == 1 and row["cnt"]["running"] == 1, str(row))

# ---- jobs_diag orders ------------------------------------------------------
def orders(r):
    return [o for o in D.jobs_diag(r, []) if "Work debt" in o["problem"]]


check("valid dup: no debt order", orders(reg("valid", "none")) == [],
      str(orders(reg("valid", "none"))))
o = orders(reg("absent", "none"))
check("real debt order fires", len(o) == 1 and "H1" in o[0]["problem"], str(o))
for dup in ("missing", "self"):
    for job_status in ("none", "done"):
        o = orders(reg(dup, job_status))
        check(f"{dup}x{job_status} order names marker",
              len(o) == 1 and "duplicate" in o[0]["problem"] and "H1" in o[0]["change"], str(o))

# ---- live register ---------------------------------------------------------
live = D.load_jobs()
check("live register loads", live is not None and "error" not in live, str(live)[:200])
if live and "error" not in live:
    live_rows = {r["id"]: r for r in D.request_rows(live)}
    h143 = live_rows.get("H143")
    check("live H143 present", h143 is not None, "H143 missing from register")
    if h143:
        check("live H143 not debt", not h143["debt"] and not h143["duplicate_problem"]
              and h143["all_done"], str({k: h143[k] for k in
                                         ("debt", "duplicate_problem", "all_done", "duplicate_of")}))
    check("live H145 present", "H145" in live_rows, "H145 missing")
    named = [o for o in D.jobs_diag(live, []) if "H143" in o["problem"] + o["change"]]
    check("live no order names H143", named == [], str(named))

# ---- known-bad catalogue ----------------------------------------------------
# Minimal base: only fields the debt classification reads. Predicate guards
# register shape (jobsdb.validate owns shape; a malformed mutant is a
# known-bad the classification must not pass).
BASE = {"requests": [{"id": "H1", "duplicate_of": "H2"},
                     {"id": "H2"},
                     {"id": "H3"}],
        "jobs": [{"request": "H2", "status": "done"}]}


def classification_ok(r):
    if not isinstance(r, dict):
        return False
    reqs, jobs = r.get("requests"), r.get("jobs")
    if not (isinstance(reqs, list) and isinstance(jobs, list)
            and all(isinstance(x, dict) and isinstance(x.get("id"), str) for x in reqs)
            and all(isinstance(x, dict) for x in jobs)):
        return False
    rows = D.request_rows(r)
    if [x["id"] for x in rows] != ["H1", "H2", "H3"]:
        return False
    h1, h2, h3 = rows
    return (not h1["debt"] and h1["all_done"] and not h1["duplicate_problem"]
            and not h2["debt"] and h2["all_done"] and h2["cnt"]["done"] == 1
            and h3["debt"] and not h3["all_done"])


check("catalogue base passes", classification_ok(copy.deepcopy(BASE)), "")
try:
    rep = kbs.assert_all_fail(
        classification_ok, copy.deepcopy(BASE),
        allow_surviving={
            ("enum_and_spelling", "jobs.0.request string -> ' H2 '"):
                "_job_request_ids strips combined-list entries by design (dashboard.py)",
            ("set_equality_both_ways", "<root> extra entry invented"):
                "register root carries focus/deliverables/etc; classification reads requests+jobs only",
            ("set_equality_both_ways", "jobs extra entry invented"):
                "invented job serves no request; cannot change any request's debt",
            ("set_equality_both_ways", "jobs.0 extra entry invented"):
                "job records carry many free fields by design",
            **{("set_equality_both_ways", f"requests.{n} extra entry invented"):
               "request records carry free fields (text/source/time) by design"
               for n in range(3)},
            **{("wrong_container", f"<root> entry {n} duplicated 'requests' -> 'jobs'"):
               "copied request dict as a job serves no request (no request field)"
               for n in range(3)},
        },
        # no numeric/evidence/span/matrix/timestamp field in the minimal
        # classification input, so these shapes generate no mutant
        allow_not_applicable=["declared_evidence_skipped", "bool_fraction_as_int",
                              "nonfinite_value", "one_side_only", "boundary_and_span",
                              "timestamp_value", "matrix_improper",
                              "tolerance_perturbation", "extent_vs_origin"])
    print("catalogue mutants:", sum(r["mutants"] for r in rep.values()),
          "survivors allowed by name: 10, crashes: 0")
except AssertionError as e:
    fails.append(f"catalogue: {e}")

# Twin-consumer catalogue triage (SYS-DEBT-DUPLICATE-2): equivalent mutants
# named with the consumer line that makes them equivalent.
LEDGER_ALLOW = {
    ("enum_and_spelling", "jobs.0.request string -> ' H42 '"):
        "both consumers strip combined-list request ids by design "
        "(dashboard.py _job_request_ids, drift_check.py _list)",
    ("set_equality_both_ways", "<root> extra entry invented"):
        "register root carries focus/deliverables/etc; consumers read requests+jobs only",
    ("set_equality_both_ways", "jobs.0 extra entry invented"):
        "job records carry many free fields by design",
    **{("set_equality_both_ways", f"requests.{n} extra entry invented"):
       "request records carry free fields (text/source/time) by design" for n in range(3)},
}
# minimal register input has no numeric/evidence/span/matrix/timestamp field
LEDGER_NA = ["declared_evidence_skipped", "bool_fraction_as_int", "nonfinite_value",
             "one_side_only", "boundary_and_span", "timestamp_value", "matrix_improper",
             "tolerance_perturbation", "extent_vs_origin"]

# ---- SYS-DEBT-DUPLICATE-2: both debt consumers share one duplicate rule ----
# Twin enforcement points: dashboard.request_rows (Requests panel, work-debt
# orders) and drift_check.r_ledger (asks-ledger rows linked by H-id). A ledger
# row citing request X must read debt in drift exactly when the dashboard
# reads debt on the request X's work lives under (X's chain end for a valid
# duplicate, X itself otherwise). Expected values come from the table below,
# derived from the rule, never from request_dup. Ids carry two digits
# because r_ledger links only \bH\d{2,3}\b ids (H41, H42, ...).
import drift_check as DC
import request_dup as RD

# marker -> (H41 duplicate_of value, extra requests, work request W or None=H41,
#            broken marker expected)
MARKERS = {
    "absent":      (None,        [],                                   "H41", False),
    "valid":       ("H42",        [],                                   "H42", False),
    "chain":       ("H42",        [("H42", "H43"), ("H43", None)],         "H43", False),
    "missing":     ("H404",      [],                                   "H41", True),
    "self":        ("H41",        [],                                   "H41", True),
    "cycle":       ("H42",        [("H42", "H41")],                       "H41", True),
    "chain_broken": ("H42",       [("H42", "H404")],                     "H41", True),
    "mal_None":    (("raw", None), [],                                 "H41", True),
    "mal_empty":   ("",          [],                                   "H41", True),
    "mal_pad":     (" H42",       [],                                   "H41", True),
    "mal_lower":   ("h42",        [],                                   "H41", True),
    "mal_int":     (42,          [],                                   "H41", True),
    "mal_list":    (["H42"],      [],                                   "H41", True),
}
TARGET_STATES = ("none", "scheduled", "running", "done", "held")
# where the one job sits: on the cited id, or on the request the marker names
PLACEMENTS = ("cited", "named")


def agree_reg(marker, state, placement):
    val, extra, work, broken = MARKERS[marker]
    h1 = {"id": "H41", "source": "hadi", "text": "ask one"}
    if marker != "absent":
        h1["duplicate_of"] = val[1] if isinstance(val, tuple) else val
    reqs = [h1]
    have = {"H41"}
    for rid, dup in extra:
        r = {"id": rid, "source": "hadi", "text": "ask " + rid}
        if dup is not None:
            r["duplicate_of"] = dup
        reqs.append(r)
        have.add(rid)
    if "H42" not in have:
        reqs.append({"id": "H42", "source": "hadi", "text": "ask two"})
        have.add("H42")
    jobs = []
    if state != "none":
        if placement == "cited":
            on = "H41"
        else:  # the request the marker resolves to when valid, else H42
            on = work if work != "H41" else "H42"
        jobs.append({"id": "J1", "type": "build", "request": on, "status": state,
                     **({"held_reason": "unit turn"} if state == "held" else {})})
    reg_ = {"requests": reqs, "jobs": jobs}
    expect_debt = state == "none" or jobs[0]["request"] != work
    return reg_, work, broken, expect_debt


def drift_verdict(reg_, cited="H41"):
    ledger = [{"n": 1, "asked": "Dec 25", "ask": "the ask", "status": "running",
               "evidence": cited}]
    f = DC.r_ledger({"reg": reg_, "ledger": ledger})
    return (any(x.get("subject") == "debt" for x in f),
            [x for x in f if x.get("subject") == "duplicate"])


n_cells = 0
for marker in MARKERS:
    for state in TARGET_STATES:
        for placement in PLACEMENTS:
            if state == "none" and placement == "named":
                continue
            n_cells += 1
            reg_, work, broken, expect_debt = agree_reg(marker, state, placement)
            rows = {r["id"]: r for r in D.request_rows(reg_)}
            dash_debt = rows[work]["debt"]
            drift_debt, dup_findings = drift_verdict(reg_)
            tag = f"agree {marker}x{state}x{placement}"
            check(tag + " dashboard", dash_debt == expect_debt,
                  f"dashboard debt on {work}={dash_debt} want {expect_debt}")
            check(tag + " drift", drift_debt == expect_debt,
                  f"drift LEDGER debt={drift_debt} want {expect_debt}")
            check(tag + " consumers agree", dash_debt == drift_debt,
                  f"dashboard {dash_debt} vs drift {drift_debt}")
            if work != "H41":
                check(tag + " duplicate itself closed", not rows["H41"]["debt"]
                      and rows["H41"]["all_done"], str(rows["H41"]))
            check(tag + " broken marker named in both",
                  bool(rows["H41"]["duplicate_problem"]) == broken
                  and (len(dup_findings) == 1) == broken
                  and all("H41" in x["evidence"] for x in dup_findings),
                  f"dashboard problem={rows['H41']['duplicate_problem']!r} drift={dup_findings}")
check("agreement cells counted", n_cells == len(MARKERS) * (len(TARGET_STATES) * 2 - 1),
      str(n_cells))
print("agreement cells:", n_cells)

# reviewer probe P6, verbatim shape: open row citing only H143
p6 = {"requests": [{"id": "H143", "source": "hadi", "text": "a", "duplicate_of": "H145"},
                   {"id": "H145", "source": "hadi", "text": "b"}],
      "jobs": [{"id": "DRAFT-X", "type": "build", "request": "H145", "status": "running"}]}
p6_dash = {r["id"]: r for r in D.request_rows(p6)}["H143"]["debt"]
p6_drift, _ = drift_verdict(p6, "H143")
check("P6 drift agrees with dashboard on H143", p6_dash is False and p6_drift is False,
      f"dashboard {p6_dash} drift {p6_drift}")
# and the duplicate's debt still reaches drift when the target has no job
p6b = copy.deepcopy(p6)
p6b["jobs"] = []
check("P6b dup of a jobless target: debt in both",
      {r["id"]: r for r in D.request_rows(p6b)}["H145"]["debt"] and drift_verdict(p6b, "H143")[0],
      "")

# unknown cited id (not in register) keeps old behaviour: debt, no marker fault
unk = {"requests": [{"id": "H42", "text": "b"}], "jobs": []}
d_, f_ = drift_verdict(unk, "H777")
check("unknown cited id: debt, no duplicate finding", d_ and not f_, str((d_, f_)))

# ---- one rule, not a copy ----------------------------------------------------
check("dashboard uses the shared rule", D._duplicate_state is RD.duplicate_state, "")
check("drift_check imports the shared rule", DC.request_dup is RD, "")
HERE = os.path.dirname(os.path.abspath(__file__))
copies = []
for fn in sorted(os.listdir(HERE)):
    if not fn.endswith(".py") or fn.startswith("test_") or fn == "request_dup.py":
        continue
    txt = open(os.path.join(HERE, fn)).read()
    for marker in ("cycles back to", "names missing request", "is not a request id",
                   '"duplicate_of" not in', "'duplicate_of' not in"):
        if marker in txt:
            copies.append(f"{fn}: {marker}")
check("no second copy of the duplicate rule in ops/*.py", not copies, "; ".join(copies))

# ---- known-bad catalogue over BOTH consumers --------------------------------
# Mutated input = the register fields the duplicate rule and both debt
# consumers read. The ledger is a fixed probe (row 1 cites the valid
# duplicate H41, row 2 cites the jobless H43): the ledger parser and its free
# text are outside this rule. The predicate guards register shape the way
# jobsdb.validate does (job status from the fixed list).
LBASE = {"requests": [{"id": "H41", "duplicate_of": "H42"}, {"id": "H42"}, {"id": "H43"}],
         "jobs": [{"request": "H42", "status": "running"}]}
LPROBE = [{"n": 1, "ask": "a", "status": "running", "evidence": "H41"},
          {"n": 2, "ask": "b", "status": "running", "evidence": "H43"}]


def both_ok(x):
    if not isinstance(x, dict):
        return False
    reqs, jobs = x.get("requests"), x.get("jobs")
    if not (isinstance(reqs, list) and isinstance(jobs, list)
            and all(isinstance(r, dict) and isinstance(r.get("id"), str) for r in reqs)
            and all(isinstance(j, dict) and isinstance(j.get("status"), str) for j in jobs)):
        return False
    reg_ = {"requests": reqs, "jobs": jobs}
    f = DC.r_ledger({"reg": reg_, "ledger": copy.deepcopy(LPROBE)})
    debt = [y for y in f if y.get("subject") == "debt"]
    drift_good = (len(debt) == 1 and debt[0]["evidence"].endswith("rows 2")
                  and not any(y.get("subject") in ("duplicate", "stale") for y in f))
    rows = D.request_rows(reg_)
    if [r["id"] for r in rows] != ["H41", "H42", "H43"]:
        return False
    h41, h42, h43 = rows
    dash_good = (not h41["debt"] and h41["all_done"] and not h41["duplicate_problem"]
                 and not h42["debt"] and h42["cnt"]["running"] == 1
                 and h43["debt"])
    return drift_good and dash_good


check("twin catalogue base passes", both_ok(copy.deepcopy(LBASE)), "")
try:
    rep2 = kbs.assert_all_fail(both_ok, copy.deepcopy(LBASE), allow_surviving=LEDGER_ALLOW,
                               allow_not_applicable=LEDGER_NA)
    print("twin catalogue mutants:", sum(r["mutants"] for r in rep2.values()),
          "survivors allowed by name:", len(LEDGER_ALLOW), "crashes: 0")
except AssertionError as e:
    fails.append(f"twin catalogue: {e}")

if fails:
    print("FAIL")
    for f in fails:
        print(" -", f)
    sys.exit(1)
print("ALL PASS test_debt_duplicate")
