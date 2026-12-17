#!/usr/bin/env python3
"""Mirror-completeness gate (objquest23, mirror-lag route hole).

batch_gate.py validate() is the Noema-route landing gate; Ravi's
jobcommit.py mirrors a named subset by enumeration (rules 15-21:
pipeline/workclaim/note-action/expiry/registry/consumer). Every new rule
added to batch_gate is a hole in jobcommit until someone enumerates
it there -- rule 19 sat unmirrored while a registry clobber through
jobcommit returned [] (planted objquest23), and the rule-18 plant
carrier exemption drifted the other way (batch_gate exempted only
itself, jobcommit excluded both carriers, so Noema's route refused
to land jobcommit.py at all).

This checker binds the pair: every REQUIRED mirror function must be
called from jobcommit as bg.<fn>(...), must exist in batch_gate
validate(), and the expiry plant-carrier exemption set must match
on both sides. Consumer wiring into pipeline.py --check is owed
the pipeline claim holder.

Exit 0 pass, 1 refuse (named), 2 usage.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PLANS = os.path.normpath(os.path.join(HERE, "..", ".."))
REQUIRED = ("pipeline_errs", "workclaim_errs", "note_action_errs",
            "expiry_errs", "registry_errs", "consumer_errs",
            "pin_landed_errs")
CARRIERS = ("batch_gate.py", "jobcommit.py")


def _validate_calls(text):
    m = re.search(r"(?:^|\n)def validate\(.*?(?=\ndef |\Z)", text, re.S)
    if not m:
        return None
    return set(re.findall(r"errs \+= (\w+_errs)\(", m.group(0)))


def _exempt_carriers_batch(text):
    m = re.search(r"def expiry_errs\(.*?(?=\ndef |\Z)", text, re.S)
    if not m:
        return None
    return {c for c in CARRIERS if f'endswith("{c}")' in m.group(0)
            or f"endswith('{c}')" in m.group(0)}


def _exempt_carriers_jobcommit(text):
    m = re.search(r"_pys = \[r for r in rels.*?\]\n", text, re.S)
    if not m:
        return None
    return {c for c in CARRIERS if c in m.group(0)}


def verdict(batch_text, jobcommit_text):
    errs = []
    calls = _validate_calls(batch_text)
    if calls is None:
        return 1, "REFUSED batch_gate validate() not found (mirror unproven)"
    for fn in REQUIRED:
        if fn not in calls:
            errs.append(f"{fn} not in batch_gate validate() (required mirror list stale)")
        if not re.search(rf"\bbg\.{fn}\(", jobcommit_text):
            errs.append(f"{fn} not wired in jobcommit (bg.{fn}( absent; route hole)")
    b_ex = _exempt_carriers_batch(batch_text)
    j_ex = _exempt_carriers_jobcommit(jobcommit_text)
    if b_ex is None or j_ex is None:
        errs.append("expiry exemption set unparseable on one side (mirror unproven)")
    elif b_ex != j_ex:
        errs.append(f"expiry plant-carrier exemption drift: batch_gate {sorted(b_ex)} "
                    f"vs jobcommit {sorted(j_ex)}")
    if errs:
        return 1, "REFUSED " + "; ".join(errs)
    return 0, (f"mirror ok: rules 15-21 wired both routes {list(REQUIRED)}; "
               f"expiry carriers {sorted(b_ex)}")


def selftest():
    batch = (
        "def validate(paths):\n    errs = []\n"
        + "".join(f"    errs += {fn}(paths)\n" for fn in REQUIRED)
        + "    return errs\n"
        "def expiry_errs(paths):\n"
        "    if p.endswith(\"batch_gate.py\") or p.endswith(\"jobcommit.py\"):\n"
        "        continue\n")
    job = ("_pys = [r for r in rels if r not in "
           "('context/jobcommit.py', 'core/jobs/batch_gate.py')]\n"
           + "".join(f"mirror_errs += bg.{fn}(manifest)\n" for fn in REQUIRED))
    cases = [
        ("honest pass", verdict(batch, job)[0] == 0),
        ("missing wiring refuse",
         verdict(batch, job.replace("bg.registry_errs(", "bg.other("))[0] == 1),
        ("stale required refuse",
         verdict(batch.replace("errs += registry_errs(paths)\n", ""), job)[0] == 1),
        ("exemption drift refuse",
         verdict(batch.replace(' or p.endswith("jobcommit.py")', ""), job)[0] == 1),
        ("no validate refuse", verdict("x = 1\n", job)[0] == 1),
    ]
    bad = [n for n, ok in cases if not ok]
    print(f"mirror_check selftest {len(cases) - len(bad)}/{len(cases)}"
          + (f" FAIL {bad}" if bad else " PASS"))
    return 1 if bad else 0


def main(argv):
    if "--selftest" in argv:
        return selftest()
    if argv:
        print("usage: mirror_check.py [--selftest]")
        return 2
    batch = open(os.path.join(PLANS, "core", "jobs", "batch_gate.py"),
                 encoding="utf-8").read()
    job = open(os.path.join(PLANS, "context", "jobcommit.py"),
               encoding="utf-8").read()
    code, msg = verdict(batch, job)
    print(msg)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
