#!/usr/bin/env python3
"""Known-bad probe for SYS-CENSUS-NEARMISS-UNNAMED-2.

Reviewer plants (REV-SYS-CENSUS-NEARMISS-UNNAMED): a recorded
censuses record shrinks source_count, invalidates in place, drops
unjudged_reasons, or a first census_evidence record added to a
history job is invalid -- all ACCEPTED before the fix, refused by
name after. Plus judged/named shrink with arithmetic kept valid,
reasons replaced, first-record/new-born shapes, strengthening and
unchanged controls, and every live censuses record replayed
unchanged (accept) and shrunk (refuse).
Run from PROJ: python3 work/sys-census-nearmiss-unnamed-2/probe.py
"""
import copy, json, os, sys, tempfile

OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
# CENSUS_PROBE_OPS points at pre/ to replay the known-bad on the
# pre-fix gate; unset judges the live gate.
sys.path.insert(0, OPS)
if os.environ.get("CENSUS_PROBE_OPS"):
    sys.path.insert(0, os.environ["CENSUS_PROBE_OPS"])
import jobsdb

TD = tempfile.mkdtemp(prefix="census2-probe-")
LOG = os.path.join(TD, "run.log")
with open(LOG, "w") as f:
    f.write("materials 224 judged 66 named_unjudged 158\n"
             "shrunk 66 judged 66 named_unjudged 0\n"
             "residue judged 10 named_unjudged 214\n"
             "regrown judged 100 named_unjudged 124\n"
             "bigger 300 judged 100 named_unjudged 200\n")
FULL = {"censuses": [{
    "source": "every material in the Unit 4 dump",
    "source_count": 224, "judged_count": 66,
    "named_unjudged_count": 158,
    "unjudged_reasons": ["other: no boat-named object uses them"],
    "command": "python3 work/u4-boat-colour-audit/audit.py",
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


def job(status="code-done", rec="absent", jtype="research"):
    j = {"id": "PROBE-1", "type": jtype, "status": status}
    if rec != "absent":
        j["census_evidence"] = copy.deepcopy(rec)
    return j


def variant(**kw):
    rec = copy.deepcopy(FULL)
    rec["censuses"][0].update(kw)
    return rec


# --- reviewer plants: weakening a recorded censuses record ------
chk("shrink source_count 224->66 refused",
    bool(probs(job(rec=FULL), job(rec=variant(
        source_count=66, judged_count=66, named_unjudged_count=0,
        unjudged_reasons=[])))))
chk("shrink judged_count 66->10 (named grows) refused",
    bool(probs(job(rec=FULL), job(rec=variant(
        judged_count=10, named_unjudged_count=214)))))
chk("shrink named_unjudged 158->124 (judged grows) refused",
    bool(probs(job(rec=FULL), job(rec=variant(
        judged_count=100, named_unjudged_count=124)))))
chk("invalidate in place (residue) refused",
    bool(probs(job(rec=FULL), job(rec=variant(judged_count=10)))))
chk("unjudged_reasons dropped refused",
    bool(probs(job(rec=FULL),
               job(rec=variant(unjudged_reasons=[])))))
chk("unjudged_reasons replaced refused",
    bool(probs(job(rec=FULL), job(rec=variant(
        unjudged_reasons=["a different reason"])))))
chk("count turned float refused",
    bool(probs(job(rec=FULL),
               job(rec=variant(source_count=224.0)))))
chk("cwd turned bogus refused",
    bool(probs(job(rec=FULL), job(rec=variant(cwd="HOME")))))

# --- first-recorded record validates whatever the status --------
RESIDUE = variant(judged_count=10)
for st in ("scheduled", "running", "code-done", "done"):
    chk(f"first-record invalid on {st} job refused",
        bool(probs(job(status=st), job(status=st, rec=RESIDUE))))
    chk(f"first-record valid on {st} job accepted",
        probs(job(status=st), job(status=st, rec=FULL)) == [])
chk("new born scheduled invalid record refused",
    bool(probs(None, job(status="scheduled", rec=RESIDUE))))
chk("new born scheduled valid record accepted",
    probs(None, job(status="scheduled", rec=FULL)) == [])
chk("new born scheduled claim none accepted",
    probs(None, job(status="scheduled", rec=NONE)) == [])
chk("first-record claim none without reason refused",
    bool(probs(job(status="done"),
               job(status="done", rec={"claim": "none"}))))

# --- controls: unchanged / strengthening / history --------------
chk("unchanged valid record accepted",
    probs(job(rec=FULL), job(rec=FULL)) == [])
chk("source/judged/named all grow accepted",
    probs(job(rec=FULL), job(rec=variant(
        source_count=300, judged_count=100,
        named_unjudged_count=200))) == [])
chk("reason added accepted",
    probs(job(rec=FULL), job(rec=variant(unjudged_reasons=[
        "other: no boat-named object uses them",
        "second group named"]))) == [])
chk("none->censuses strengthening accepted",
    probs(job(rec=NONE), job(rec=FULL)) == [])
chk("none->invalid censuses refused",
    bool(probs(job(rec=NONE), job(rec=RESIDUE))))
chk("invalid history untouched passes",
    probs(job(status="done", rec={"claim": "partial"}),
          job(status="done", rec={"claim": "partial"})) == [])
chk("history no record unrelated edit passes",
    probs(job(status="done"), job(status="done")) == [])

# --- live censuses shapes replayed ------------------------------
reg = json.load(open(os.path.join(OPS, "jobs.json")))
live = [j for j in reg["jobs"]
        if isinstance(j.get("census_evidence"), dict)
        and isinstance(j["census_evidence"].get("censuses"), list)
        and j["census_evidence"]["censuses"]]
print(f"live censuses records: {len(live)}")
for j in live:
    before = copy.deepcopy(j)
    chk(f"live {j['id']} unchanged accepted",
        probs(before, copy.deepcopy(j)) == [])
    shrunk = copy.deepcopy(j)
    e = shrunk["census_evidence"]["censuses"][0]
    e["source_count"] -= 1
    if e["judged_count"] > 0:
        e["judged_count"] -= 1
    else:
        e["named_unjudged_count"] -= 1
    chk(f"live {j['id']} shrink refused",
        bool(probs(before, shrunk)))
    stripped = copy.deepcopy(j)
    stripped.pop("census_evidence", None)
    residue = copy.deepcopy(j)
    residue["census_evidence"]["censuses"][0]["judged_count"] = 0
    residue["census_evidence"]["censuses"][0][
        "named_unjudged_count"] = 0
    chk(f"live {j['id']} first-record residue refused",
        bool(probs(stripped, residue)))

total = 26 + 3 * len(live)
print(f"PROBE PASS {total - len(fails)} FAIL {len(fails)}")
sys.exit(1 if fails else 0)
