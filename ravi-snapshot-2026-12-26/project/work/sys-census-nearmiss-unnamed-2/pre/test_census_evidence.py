#!/usr/bin/env python3
"""Census evidence gate (SYS-CENSUS-NEARMISS-UNNAMED, Dec 26 2026).

Enumeration: transition {scheduled/running/held -> code-done,
running -> done (skip), code-done -> done, done unrelated edit,
new born code-done, re-type research->ops entering, ops/review
entering} x evidence {full universe, keyword universe, claim
none+reason, absent} asserting accept/refuse-by-name. Plus record
shapes (wrong-type/falsy containers, bool/float/negative counts,
empty universe, stale/missing unjudged reasons, duplicate entry,
padded claim/log, placeholder command, counts not printed in
log), weakening (censuses->none and entry loss judged on the
recorded shape even after the log is invalidated; valid record
removed/invalidated; invalid history untouched), the live archive
rows replayed, and the known-bad shape catalogue over the record
predicate.
Run from OPS: python3 test_census_evidence.py
"""
import copy, json, os, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jobsdb

TD = tempfile.mkdtemp(prefix="census-test-")
LOG = os.path.join(TD, "run.log")
with open(LOG, "w") as f:
    f.write("drawn 1356 judged 139 named_unjudged 24\n"
             "materials 224 judged 66 named_unjudged 158\n"
             "all judged 10 of 10 named_unjudged 0\n")
FULL = {"censuses": [{
    "source": "every material in the Unit 4 dump",
    "source_count": 224, "judged_count": 66,
    "named_unjudged_count": 158,
    "unjudged_reasons": ["other: no boat-named object uses them"],
    "command": "python3 work/u4-boat-colour-audit/audit.py",
    "cwd": "PROJ", "log": LOG}]}
KEYWORD = {"censuses": [{
    "source": "every drawn object in unit4-build/dump",
    "source_count": 1356, "judged_count": 139,
    "named_unjudged_count": 24,
    "unjudged_reasons": ["near-miss members named"],
    "command": "python3 work/u4-grid-arrow-world-audit/audit.py",
    "cwd": "PROJ", "log": LOG}]}
NONE = {"claim": "none",
        "reason": "no census universe claimed in this job"}

fails = []


def chk(label, cond):
    print(("PASS " if cond else "FAIL ") + label)
    if not cond:
        fails.append(label)


def probs(before, after):
    return jobsdb.census_problems(
        [before] if before is not None else [], {"jobs": [after]})


def job(jtype="research", status="running", rec="absent"):
    j = {"id": "PROBE-1", "type": jtype, "status": status}
    if rec != "absent":
        j["census_evidence"] = copy.deepcopy(rec)
    return j


# --- transition enumeration -------------------------------------
for pst in ("scheduled", "running", "held"):
    chk(f"{pst}->code-done full universe accepted",
        probs(job(status=pst), job(status="code-done", rec=FULL)) == [])
    chk(f"{pst}->code-done keyword universe refused",
        bool(probs(job(status=pst),
                   job(status="code-done", rec=KEYWORD))))
    chk(f"{pst}->code-done absent refused",
        bool(probs(job(status=pst), job(status="code-done"))))
    chk(f"{pst}->code-done claim none accepted",
        probs(job(status=pst), job(status="code-done", rec=NONE)) == [])
chk("running->done skip absent refused",
    bool(probs(job(), job(status="done"))))
chk("running->done skip full accepted",
    probs(job(), job(status="done", rec=FULL)) == [])
chk("code-done->done history absent passes",
    probs(job(status="code-done"), job(status="done")) == [])
chk("done unrelated edit absent passes",
    probs(job(status="done"), job(status="done")) == [])
chk("new born code-done absent refused",
    bool(probs(None, job(status="code-done"))))
chk("new born code-done full accepted",
    probs(None, job(status="code-done", rec=FULL)) == [])
chk("build entering absent refused",
    bool(probs(job(jtype="build"),
               job(jtype="build", status="code-done"))))
chk("re-type research->ops entering absent refused",
    bool(probs(job(), job(jtype="ops", status="code-done"))))
chk("ops entering absent passes (not build/research)",
    probs(job(jtype="ops"),
          job(jtype="ops", status="code-done")) == [])
chk("review entering absent passes",
    probs(job(jtype="review"),
          job(jtype="review", status="code-done")) == [])
chk("register jobs not a list refused by name",
    bool(jobsdb.census_problems([], {"jobs": {}})))

# --- record shapes ----------------------------------------------
def rec_bad(label, rec, needle=None):
    p = jobsdb.census_record_problems(copy.deepcopy(rec))
    chk(label, bool(p) and (needle is None
                            or any(needle in x for x in p)))


def entry(**kw):
    e = copy.deepcopy(FULL["censuses"][0])
    e.update(kw)
    return {"censuses": [e]}


rec_bad("record list", [], "must be an object")
rec_bad("record falsy dict", {}, "non-empty list")
rec_bad("censuses falsy list", {"censuses": []}, "non-empty list")
rec_bad("censuses dict", {"censuses": {}}, "non-empty list")
rec_bad("entry string", {"censuses": ["x"]}, "must be an object")
rec_bad("claim padded", {"claim": " none ", "reason": "x"},
        "exactly")
rec_bad("claim other word", {"claim": "partial", "reason": "x"},
        "exactly")
rec_bad("claim none no reason", {"claim": "none"}, "reason")
rec_bad("claim none with censuses",
        dict(NONE, censuses=FULL["censuses"]), "censuses is recorded")
rec_bad("source missing", entry(source=""), "source")
rec_bad("source_count bool", entry(source_count=True), "integer")
rec_bad("source_count float", entry(source_count=224.0), "integer")
rec_bad("judged negative", entry(judged_count=-1), "integer")
rec_bad("named unhashable", entry(named_unjudged_count=[158]),
        "integer")
rec_bad("empty universe", entry(source_count=0, judged_count=0,
                                named_unjudged_count=0,
                                unjudged_reasons=[]), "empty")
rec_bad("over-accounted", entry(judged_count=100,
                                named_unjudged_count=158),
        "accounts for")
rec_bad("reasons missing", entry(unjudged_reasons=None),
        "unjudged_reasons")
rec_bad("reasons empty strings", entry(unjudged_reasons=[""]),
        "unjudged_reasons")
rec_bad("stale reasons", entry(source_count=10, judged_count=10,
                               named_unjudged_count=0),
        "stale reasons")
chk("all judged, no reasons, valid",
    jobsdb.census_record_problems(entry(
        source_count=10, judged_count=10, named_unjudged_count=0,
        unjudged_reasons=None)) == [])
rec_bad("duplicate entry",
        {"censuses": [FULL["censuses"][0], FULL["censuses"][0]]},
        "duplicates")
rec_bad("cwd wrong", entry(cwd="HOME"), "cwd")
rec_bad("command placeholder",
        entry(command="python3 work/<job>/audit.py"), "placeholder")
rec_bad("command no starter", entry(command="audit.py"), "start")
rec_bad("log padded", entry(log=" " + LOG), "padded")
rec_bad("log missing on disk", entry(log="work/nope/run.log"),
        "not an existing file")
rec_bad("count not printed in log",
        entry(source_count=225, judged_count=67), "not printed")
chk("full record valid",
    jobsdb.census_record_problems(copy.deepcopy(FULL)) == [])
chk("none record valid",
    jobsdb.census_record_problems(copy.deepcopy(NONE)) == [])

# --- weakening / monotonicity -----------------------------------
chk("censuses->none refused (not entering)",
    bool(probs(job(status="code-done", rec=FULL),
               job(status="code-done", rec=NONE))))
chk("censuses removed refused",
    bool(probs(job(status="code-done", rec=FULL),
               job(status="code-done"))))
two = {"censuses": FULL["censuses"] + [{
    "source": "every drawn object in unit4-build/dump",
    "source_count": 10, "judged_count": 10,
    "named_unjudged_count": 0,
    "command": "python3 work/x/audit.py", "cwd": "PROJ",
    "log": LOG}]}
chk("census entry loss refused",
    bool(probs(job(status="code-done", rec=two),
               job(status="code-done", rec=FULL))))
chk("adding a census entry accepted",
    probs(job(status="code-done", rec=FULL),
          job(status="code-done", rec=two)) == [])
chk("none->censuses strengthening accepted",
    probs(job(status="code-done", rec=NONE),
          job(status="code-done", rec=FULL)) == [])
# invalidate-then-weaken: recorded shape judged, not validity
stale = entry(log="work/gone/run.log")
chk("stale-log censuses->none still refused",
    bool(probs(job(status="code-done", rec=stale),
               job(status="code-done", rec=NONE))))
chk("valid none removed refused",
    bool(probs(job(status="code-done", rec=NONE),
               job(status="code-done"))))
chk("invalid history untouched passes unrelated edit",
    probs(job(status="done", rec={"claim": "partial"}),
          job(status="done", rec={"claim": "partial"})) == [])

# --- live archive rows replayed ---------------------------------
reg = json.load(open(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "jobs.json")))
for jid in ("U4-CARD-CLEARANCE-AUDIT", "U4-GRID-ARROW-WORLD-AUDIT",
            "U4-NAMING-EMPHASIS-AUDIT-2"):
    live = [j for j in reg["jobs"] if j["id"] == jid]
    if not live:
        chk(f"live {jid} present", False)
        continue
    before = copy.deepcopy(live[0])
    before["status"] = "running"
    before.pop("census_evidence", None)
    after = copy.deepcopy(before)
    after["status"] = "code-done"
    chk(f"live {jid} entering without record refused",
        bool(probs(before, after)))

# --- known-bad catalogue ----------------------------------------
try:
    import known_bad_shapes as kbs
    allow = {}
    FREE = ("free-text annotation; mutating it changes no bound "
            "count, file or log")
    for label in ("<root> extra entry invented",
                  "censuses.0 extra entry invented"):
        allow[("set_equality_both_ways", label)] = (
            "record carries free annotation fields by design")
    for label in ("censuses.0.unjudged_reasons.0 data mutated, "
                  "proof untouched",
                  "censuses.0.source data mutated, proof untouched",
                  "censuses.0.command data mutated, proof "
                  "untouched"):
        allow[("proof_not_content_bound", label)] = (
            "source/command/reasons are attestations review "
            "re-derives; the bound counts and log are the proof")
    allow[("set_equality_both_ways",
           "censuses.0.unjudged_reasons extra entry invented")] = (
        "an added reason is strengthening free text")
    allow[("identity_swap_count_preserving",
           "censuses.0.unjudged_reasons reference 0 -> NOPE")] = FREE
    allow[("enum_and_spelling",
           "censuses.0.command string -> 'python3 "
           "work/u4-boat-colour-audit/audit.py+x'")] = (
        "command is an attestation; counts bind to the log")
    for label in ("censuses.0.source string -> 'FOO'",
                  "censuses.0.source string -> 'EVERY MATERIAL IN "
                  "THE UNIT 4 DUMP'",
                  "censuses.0.source string -> ' every material in "
                  "the Unit 4 dump '",
                  "censuses.0.source string -> 'every material in "
                  "the Unit 4 dump+x'",
                  "censuses.0.unjudged_reasons.0 string -> 'FOO'",
                  "censuses.0.unjudged_reasons.0 string -> 'OTHER: "
                  "NO BOAT-NAMED OBJECT USES THEM'",
                  "censuses.0.unjudged_reasons.0 string -> 'other: "
                  "no boat-named object uses them+x'"):
        allow[("enum_and_spelling", label)] = FREE
    rep = kbs.assert_all_fail(
        lambda rec: not jobsdb.census_record_problems(rec),
        copy.deepcopy(FULL),
        allow_surviving=allow,
        allow_not_applicable=[
            "declared_evidence_skipped", "duplicate_keep_last",
            "one_side_only", "boundary_and_span",
            "timestamp_value", "matrix_improper",
            "wrong_container", "extent_vs_origin"])
    print("catalogue mutants:", sum(r["mutants"] for r in rep.values()),
          f"survivors allowed by name: {len(allow)}")
except AssertionError as e:
    fails.append(f"catalogue: {e}")
    print(f"FAIL catalogue: {e}")

if fails:
    print(f"FAILURES: {len(fails)}")
    sys.exit(1)
print("ALL PASS test_census_evidence")
