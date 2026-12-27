#!/usr/bin/env python3
"""Reviewer unseen plants for REV-SYS-CENSUS-NEARMISS-UNNAMED-2.
Shapes the builder probe does not contain, through census_problems.
Run from PROJ: python3 work/rev-sys-census-nearmiss-unnamed-2/plants.py
"""
import copy, json, os, sys, tempfile
OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import jobsdb

TD = tempfile.mkdtemp(prefix="census2-rev-")
LOG = os.path.join(TD, "run.log")
open(LOG, "w").write("materials 224 judged 66 named_unjudged 158\n"
                     "shrunk 66 judged 66 named_unjudged 0\n")
FULL = {"censuses": [{
    "source": "every material in the Unit 4 dump",
    "source_count": 224, "judged_count": 66,
    "named_unjudged_count": 158,
    "unjudged_reasons": ["other: no boat-named object uses them"],
    "command": "python3 work/u4-boat-colour-audit/audit.py",
    "cwd": "PROJ", "log": LOG}]}


def job(status="code-done", rec="absent"):
    j = {"id": "PLANT-1", "type": "research", "status": status}
    if rec != "absent":
        j["census_evidence"] = copy.deepcopy(rec)
    return j


def variant(**kw):
    rec = copy.deepcopy(FULL)
    rec["censuses"][0].update(kw)
    return rec


def probs(before, after):
    return jobsdb.census_problems(
        [before] if before is not None else [], {"jobs": [after]})


cases = []
def chk(label, cond, detail=""):
    cases.append(cond)
    print(("PASS " if cond else "FAIL ") + label +
          (f" :: {detail}" if detail else ""))

# identity swap: source+log both changed, counts shrunk, arithmetic ok
p = probs(job(rec=FULL), job(rec=variant(
    source="every material (keyword subset)",
    log=LOG + ".other", source_count=66, judged_count=66,
    named_unjudged_count=0, unjudged_reasons=[])))
chk("identity-swap shrink refused", bool(p), p[:1])
# count turned string / bool (builder probed float only)
p = probs(job(rec=FULL), job(rec=variant(source_count="224")))
chk("count turned string refused", bool(p), p[:1])
p = probs(job(rec=FULL), job(rec=variant(judged_count=True)))
chk("count turned bool refused", bool(p), p[:1])
# huge-int recorded count shrunk to normal
p = probs(job(rec=variant(source_count=10**400)), job(rec=FULL))
chk("huge-int count shrink refused", bool(p), p[:1])
# unhashable source/log first-recorded: named refusal, no raise
try:
    p = probs(job(status="done"),
              job(status="done", rec=variant(source=["x"], log=["y"])))
    chk("unhashable source/log first-record refused by name",
        bool(p), p[:1])
except Exception as e:  # noqa
    chk("unhashable source/log first-record refused by name",
        False, f"raised {type(e).__name__}: {e}")
# unhashable identity weakening a recorded entry: no raise
try:
    p = probs(job(rec=variant(source=["x"])),
              job(rec=variant(source=["x"], source_count=66,
                              judged_count=66, named_unjudged_count=0,
                              unjudged_reasons=[])))
    chk("unhashable-identity shrink refused, no raise", bool(p), p[:1])
except Exception as e:  # noqa
    chk("unhashable-identity shrink refused, no raise",
        False, f"raised {type(e).__name__}: {e}")
# duplicate reason multiplicity drop (strength nominal)
dup = variant(unjudged_reasons=["r1", "r1"])
one = variant(unjudged_reasons=["r1"])
p = probs(job(rec=dup), job(rec=one))
print(f"INFO duplicate-reason drop problems: {p}")
# non-dict history entry repair to a clean record
p = probs(job(status="done", rec={"censuses": ["junk"]}),
          job(status="done", rec=FULL))
print(f"INFO non-dict history entry repair problems: {p}")
# log respelled same file (./ prefix) with same counts: identity?
p = probs(job(rec=FULL), job(rec=variant(log="./" + LOG)))
print(f"INFO log respell problems: {p[:1]}")
# live census of record forms
reg = json.load(open(os.path.join(OPS, "jobs.json")))
forms = {"claim-none": 0, "censuses": 0, "absent": 0, "outside": 0}
outside = []
nondict_entries = 0
for j in reg["jobs"]:
    rec = j.get("census_evidence", "absent")
    if rec == "absent":
        forms["absent"] += 1
    elif isinstance(rec, dict) and rec.get("claim") == "none":
        forms["claim-none"] += 1
    elif isinstance(rec, dict) and isinstance(rec.get("censuses"), list) \
            and rec["censuses"]:
        forms["censuses"] += 1
        nondict_entries += sum(
            1 for e in rec["censuses"] if not isinstance(e, dict))
    else:
        forms["outside"] += 1
        outside.append(j["id"])
print(f"live record forms: {forms} count_outside: {forms['outside']} "
      f"outside_ids: {outside} nondict_entries: {nondict_entries}")
print(f"PLANTS PASS {sum(cases)} FAIL {len(cases) - sum(cases)}")
sys.exit(0 if all(cases) else 1)
