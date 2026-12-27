#!/usr/bin/env python3
"""Known-bad probe: SYS-UNSEEN-SPELLINGS-GAP-2.

The three live archive rows since the 08:52:19 Dec 26 baseline
(review-archive.jsonl lines 201, 202, 205) are unseen-spelling findings
from reviews REV-SYS-RULE1-GAP-REFIRE-2 (x2) and -3. Both reviews
closed (done + verdict) with a spelling/shape claim and no structured
census + unseen-plant evidence field -- the skill-line procedure alone
did not stop it. This probe replays those closes on a temp register
through jobsdb.update: they must refuse by name. Controls: a close
carrying census + unseen plant accepts; a close declaring claim none
with a reason accepts; claim with only one of census/plant refuses.
Run from OPS: python3 ~/workspace/projects/section-zero-blender/work/sys-unseen-spellings-gap-2/probe.py
"""
import copy, json, os, sys, tempfile

OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import jobsdb

live = json.load(open(os.path.join(OPS, "jobs.json")))["jobs"]
by_id = {j["id"]: j for j in live}
rows = [json.loads(l) for l in open(os.path.join(OPS, "review-archive.jsonl"))]
since = [r for r in rows
         if r.get("repeat_key") == "worker_review critical: unseen spellings"
         and r.get("t", "") > "2026-12-26T08:52:19-05:00"]
print(f"live rows since baseline: {len(since)} "
      f"reviews={sorted({r['review'] for r in since})}")
for r in since:
    print(f"  row {r['t']} {r['review']}: {r['finding'][:70]}")

EVIDENCE = {
    "claim": "claim numbers bind whole (dimension, fraction spellings)",
    "census": {"command": "python3 ~/workspace/projects/section-zero-blender/"
                          "work/sys-unseen-spellings-gap-2/census.py",
               "cwd": "OPS",
               "count_outside": 10,
               "log": "~/workspace/projects/section-zero-blender/work/"
                      "sys-unseen-spellings-gap-2/census.log"},
    "unseen_plant": {"spelling": "1280X720",
                     "outcome": "refused_by_name",
                     "result": "refused by name: 1280X720 not printed whole"},
}
NONE = {"claim": "none",
        "reason": "no spelling/shape enumeration claimed in this review"}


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


def chk(name, want_ok, prev, mutate, needle="spelling_shape_evidence"):
    ok, msg = attempt(prev, mutate)
    good = ok == want_ok and (want_ok or needle in msg)
    print(("PASS " if good else "FAIL ") + name
          + ("" if good else f"  ok={ok} msg={msg[:160]}"))
    if not good:
        fails.append(name)


def replay(review_id, evidence=None):
    """Prev: the live review rewound to running, no verdict/finish.
    Mutate: close it exactly as live (done + verdict + finished_at)."""
    done = copy.deepcopy(by_id[review_id])
    prev = copy.deepcopy(done)
    prev["status"] = "running"
    for k in ("method_verdict", "review_verdicts", "finished_at",
              "spelling_shape_evidence"):
        prev.pop(k, None)
    close = {k: done[k] for k in ("status", "method_verdict", "finished_at")
             if k in done}
    if evidence is not None:
        close["spelling_shape_evidence"] = copy.deepcopy(evidence)
    return [prev], lambda d: d["jobs"][0].update(close)


for rid in sorted({r["review"] for r in since}):
    prev, mut = replay(rid)
    chk(f"live close {rid} no structured evidence -> refuse",
        False, prev, mut)
    prev, mut = replay(rid, EVIDENCE)
    chk(f"live close {rid} census+plant -> accept", True, prev, mut)
    prev, mut = replay(rid, NONE)
    chk(f"live close {rid} claim none+reason -> accept", True, prev, mut)
    only_census = {"claim": EVIDENCE["claim"], "census": EVIDENCE["census"]}
    prev, mut = replay(rid, only_census)
    chk(f"live close {rid} census only -> refuse plant",
        False, prev, mut, needle="unseen_plant")
    only_plant = {"claim": EVIDENCE["claim"],
                  "unseen_plant": EVIDENCE["unseen_plant"]}
    prev, mut = replay(rid, only_plant)
    chk(f"live close {rid} plant only -> refuse census",
        False, prev, mut, needle="census")

print(f"PROBE {'PASS' if not fails else 'FAIL'} {len(fails)} failures")
sys.exit(1 if fails else 0)
