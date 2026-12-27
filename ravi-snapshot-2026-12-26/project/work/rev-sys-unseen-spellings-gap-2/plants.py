#!/usr/bin/env python3
"""Reviewer unseen plants: REV-SYS-UNSEEN-SPELLINGS-GAP-2.

Shapes the builder probe/test do not contain, replayed through
jobsdb.update on temp registers. Expectation stated per plant;
accepts that weaken the attestation are printed OBSERVE for triage,
not silently passed.
Run from OPS: python3 ~/workspace/projects/section-zero-blender/work/rev-sys-unseen-spellings-gap-2/plants.py
"""
import copy, json, os, sys, tempfile

OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import jobsdb

live = json.load(open(os.path.join(OPS, "jobs.json")))["jobs"]
base = copy.deepcopy([j for j in live
                      if j["id"] == "REV-SYS-RULE1-GAP-REFIRE-3"][0])

EVIDENCE = {
    "claim": "claim numbers bind whole (dimension, fraction spellings)",
    "census": {"command": "python3 ~/workspace/projects/section-zero-blender/"
                          "work/sys-unseen-spellings-gap-2/census.py",
               "cwd": "OPS", "count_outside": 10,
               "log": "~/workspace/projects/section-zero-blender/work/"
                      "sys-unseen-spellings-gap-2/census.log"},
    "unseen_plant": {"spelling": "1280X720",
                     "outcome": "refused_by_name",
                     "result": "refused by name: 1280X720 not printed whole"},
}
NONE = {"claim": "none", "reason": "no enumeration claimed"}


def running(**kw):
    j = copy.deepcopy(base)
    j["status"] = "running"
    for k in ("method_verdict", "review_verdicts", "finished_at",
              "spelling_shape_evidence"):
        j.pop(k, None)
    j.update(kw)
    return j


def attempt(prev_jobs, mutate):
    fd, path = tempfile.mkstemp(suffix=".json")
    os.write(fd, json.dumps({"requests": [], "jobs": prev_jobs}).encode())
    os.close(fd)
    try:
        jobsdb.update(lambda d: mutate(d) and None, path=path)
        return True, ""
    except Exception as e:  # noqa: BLE001 - crash is a finding, named
        return False, f"{type(e).__name__}: {e}"
    finally:
        os.unlink(path)


fails = []


def chk(name, want_ok, prev, mutate, needle="spelling_shape_evidence"):
    ok, msg = attempt(prev, mutate)
    good = ok == want_ok and (want_ok or needle in msg)
    print(("PASS " if good else "FAIL ") + name
          + ("" if good else f"  ok={ok} msg={msg[:200]}"))
    if not good:
        fails.append(name)


def observe(name, prev, mutate):
    ok, msg = attempt(prev, mutate)
    print(f"OBSERVE {name}: ok={ok} msg={msg[:160]}")


def close_with(ev):
    return lambda d: d["jobs"][0].update(
        status="done", method_verdict="right way",
        spelling_shape_evidence=copy.deepcopy(ev))


# case/padding variants of the none claim
chk("claim 'None' capital + reason -> refuse (enumeration, no census)",
    False, [running()], close_with({"claim": "None", "reason": "x"}),
    needle="census")
chk("claim ' none ' padded + reason -> accept",
    True, [running()], close_with({"claim": " none ", "reason": "x"}))
chk("claim none + whitespace reason -> refuse",
    False, [running()], close_with({"claim": "none", "reason": "  "}),
    needle="reason")
chk("claim none + census beside it -> refuse",
    False, [running()],
    close_with({"claim": "none", "reason": "x",
                "census": EVIDENCE["census"]}), needle="none")

# falsy / wrong-type shapes refuse by name, never crash
for name, ev in [
        ("record []", []),
        ("record 0", 0),
        ("claim 0", {"claim": 0}),
        ("census [] falsy", {"claim": "x", "census": [],
                             "unseen_plant": EVIDENCE["unseen_plant"]}),
        ("plant [] falsy", {"claim": "x", "census": EVIDENCE["census"],
                            "unseen_plant": []}),
        ("spelling unhashable list",
         {"claim": "x", "census": EVIDENCE["census"],
          "unseen_plant": {"spelling": ["a"], "outcome": "flagged",
                           "result": "flagged"}}),
        ("count_outside 0.0 float",
         {"claim": "x",
          "census": dict(EVIDENCE["census"], count_outside=0.0),
          "unseen_plant": EVIDENCE["unseen_plant"]}),
        ("count_outside 10**400",
         {"claim": "x",
          "census": dict(EVIDENCE["census"], count_outside=10 ** 400),
          "unseen_plant": EVIDENCE["unseen_plant"]}),
        ("count_outside fragment 1 in log printing 10",
         {"claim": "x",
          "census": dict(EVIDENCE["census"], count_outside=1),
          "unseen_plant": EVIDENCE["unseen_plant"]}),
        ("log is a directory",
         {"claim": "x",
          "census": dict(EVIDENCE["census"], log="~/workspace"),
          "unseen_plant": EVIDENCE["unseen_plant"]}),
        ("census command bare python3",
         {"claim": "x",
          "census": dict(EVIDENCE["census"], command="python3"),
          "unseen_plant": EVIDENCE["unseen_plant"]}),
        ("outcome refused_by_name result silent PASS",
         {"claim": "x", "census": EVIDENCE["census"],
          "unseen_plant": {"spelling": "y", "outcome": "refused_by_name",
                           "result": "PASS accepted"}}),
]:
    chk(f"{name} -> refuse by name", False, [running()], close_with(ev))

# born-done review, no evidence
chk("new review created done+verdict, no evidence -> refuse",
    False, [],
    lambda d: d["jobs"].append(running(
        status="done", method_verdict="right way")))

# verdict rewrite on done review, evidence stripped in same edit
done_ev = running(status="done", method_verdict="shortcut",
                  spelling_shape_evidence=copy.deepcopy(EVIDENCE))
chk("verdict rewrite + evidence removed -> refuse",
    False, [copy.deepcopy(done_ev)],
    lambda d: (d["jobs"][0].update(method_verdict="right way"),
               d["jobs"][0].pop("spelling_shape_evidence")))

# observations for triage (attestation-weakening accepts)
observe("verdict rewrite, old census record unchanged (stale evidence)",
        [copy.deepcopy(done_ev)],
        lambda d: d["jobs"][0].update(method_verdict="right way"))
observe("valid census record replaced by claim none on verdict rewrite",
        [copy.deepcopy(done_ev)],
        lambda d: d["jobs"][0].update(
            method_verdict="right way",
            spelling_shape_evidence=copy.deepcopy(NONE)))
observe("done review carrying valid record deleted entirely",
        [copy.deepcopy(done_ev)],
        lambda d: d["jobs"].clear())
observe("type 'Review' capital closes, no evidence",
        [running(type="Review")],
        lambda d: d["jobs"][0].update(status="done",
                                      method_verdict="right way"))
observe("status 'Done' capital, verdict, no evidence",
        [running()],
        lambda d: d["jobs"][0].update(status="Done",
                                      method_verdict="right way"))
observe("outcome refused_by_name, result 'FAIL x'",
        [running()],
        close_with({"claim": "x", "census": EVIDENCE["census"],
                    "unseen_plant": {"spelling": "y",
                                     "outcome": "refused_by_name",
                                     "result": "FAIL x"}}))
observe("census command 'python3 x' (no real path)",
        [running()],
        close_with({"claim": "x",
                    "census": dict(EVIDENCE["census"], command="python3 x"),
                    "unseen_plant": EVIDENCE["unseen_plant"]}))
observe("claim none + extra key",
        [running()],
        close_with({"claim": "none", "reason": "x", "note": "hi"}))

print(f"PLANTS {'PASS' if not fails else 'FAIL'} {len(fails)} failures")
sys.exit(1 if fails else 0)
