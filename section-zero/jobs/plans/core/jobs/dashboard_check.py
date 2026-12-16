#!/usr/bin/env python3
"""Duplicate-dashboard gate (objquest9, OBJECT_DASHBOARD drop 9 red).

Two files claimed to be Noema's object dashboard: OBJECT_DASHBOARD.md
(drops 1-7, singleton-claimed in batch_gate rule 16) and
OBJECT_DASHBOARD_noema.md (drop 8 landed there, no singleton slug, so
the claim gate never bound it). One object, two truths, and the twin
was the ungated one. This checker is the consumer: pipeline.py --check
runs it, so quoting PIPELINE/dashboard state refuses while the twin
still carries drops.

Verdict rules:
- canonical plan/OBJECT_DASHBOARD.md must exist with sequential,
  unique '## Drop N' headings starting at 1.
- twin plan/OBJECT_DASHBOARD_noema.md, if present, must be a pointer:
  no '## Drop' headings and it must name the canonical file.
Exit 0 pass, 1 refuse (named), 2 usage.
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PLANS = os.path.normpath(os.path.join(HERE, "..", ".."))
CANON = os.path.join("plan", "OBJECT_DASHBOARD.md")
TWIN = os.path.join("plan", "OBJECT_DASHBOARD_noema.md")
DROP_RX = re.compile(r"(?m)^## Drop (\d+)\b")

def verdict(plans):
    errs = []
    canon_path = os.path.join(plans, CANON)
    try:
        canon = open(canon_path, encoding="utf-8").read()
    except OSError:
        return 1, f"REFUSED canonical dashboard missing: {CANON}"
    drops = [int(n) for n in DROP_RX.findall(canon)]
    if drops != list(range(1, len(drops) + 1)):
        errs.append(f"canonical drops not sequential from 1: {drops}")
    twin_path = os.path.join(plans, TWIN)
    if os.path.exists(twin_path):
        twin = open(twin_path, encoding="utf-8").read()
        twin_drops = DROP_RX.findall(twin)
        if twin_drops:
            errs.append(
                f"twin dashboard {TWIN} carries Drop {', '.join(twin_drops)} "
                f"beside canonical {CANON} drops {drops} -- one object, two "
                "truths; merge drops into canonical and leave a pointer")
        elif "OBJECT_DASHBOARD.md" not in twin:
            errs.append(f"twin {TWIN} is not a pointer to {CANON}")
    if errs:
        return 1, "REFUSED " + "; ".join(errs)
    return 0, f"dashboard ok: canonical drops {drops}, twin pointer/absent"

def selftest():
    import tempfile
    cases = []
    def run(canon, twin):
        with tempfile.TemporaryDirectory() as td:
            os.makedirs(os.path.join(td, "plan"))
            if canon is not None:
                open(os.path.join(td, CANON), "w").write(canon)
            if twin is not None:
                open(os.path.join(td, TWIN), "w").write(twin)
            return verdict(td)[0]
    cases.append(run("## Drop 1\n## Drop 2\n", None) == 0)                       # 1 sequential pass
    cases.append(run("## Drop 1\n", "moved: see OBJECT_DASHBOARD.md\n") == 0)    # 2 pointer pass
    cases.append(run("## Drop 1\n", "## Drop 8\n") == 1)                         # 3 twin drop refuse (live red)
    cases.append(run("## Drop 1\n## Drop 1\n", None) == 1)                       # 4 duplicate drop refuse
    cases.append(run("## Drop 2\n", None) == 1)                                  # 5 gap refuse
    cases.append(run(None, "## Drop 1\n") == 1)                                  # 6 missing canonical refuse
    cases.append(run("## Drop 1\n", "orphan text\n") == 1)                       # 7 non-pointer twin refuse
    ok = all(cases)
    print(f"dashboard_check selftest {sum(cases)}/{len(cases)} {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1

def main(argv):
    if "--selftest" in argv:
        return selftest()
    if argv and argv[0] not in ("--check",):
        print(__doc__); return 2
    code, msg = verdict(PLANS)
    print(msg)
    return code

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
