#!/usr/bin/env python3
"""GH-cap preflight (learn2037-1213, r-398/r-399 Topic135).
Run BEFORE GH1. Refuses a cycle plan that would breach cap 5:
1. every fetch path under section-zero/jobs/ or in VERIFIED_LIVE;
2. worst case = fetch + fetchb + commit + postgrep + stale_reserve <= 5;
3. validator work fetches the whole bundle in ONE call (transitive imports
   are not discovered hop-by-hop past the cap).
"""
import sys
CAP=5
PREFIX="section-zero/jobs/"
VERIFIED_LIVE=set()  # add only paths verified at a named head, with date
VALIDATOR_BUNDLE=("validate_compartments","scene_include","scene_sequence")
def check(paths, calls, stale_reserve=2):
    errs=[]
    for p in paths:
        if not (p.startswith(PREFIX) or p in VERIFIED_LIVE):
            errs.append(f"path-prefix: {p} not under {PREFIX} and not verified-live")
    worst=sum(calls.values())+stale_reserve
    if worst>CAP:
        errs.append(f"worst-case {worst}>{CAP}: {calls}+stale{stale_reserve} - split the job, never breach to land")
    joined=" ".join(paths)
    if "validate_compartments" in joined:
        for hop in VALIDATOR_BUNDLE:
            if hop not in joined:
                errs.append(f"validator-bundle: missing {hop} - one bundle fetch or named blocker")
    return errs
def _test():
    good=check([PREFIX+"plans/hq/LESSONS.md"],{"fetch":1,"commit":1,"postgrep":1})
    assert not good, good
    bad1=check(["plans/hq/LESSONS.md"],{"fetch":1,"commit":1,"postgrep":1})
    assert any("path-prefix" in e for e in bad1), bad1
    bad2=check([PREFIX+"plans/hq/LESSONS.md"],{"fetch":1,"fetchb":2,"commit":1,"postgrep":1})
    assert any("worst-case" in e for e in bad2), bad2
    bad3=check([PREFIX+"tools/validate_compartments.py"],{"fetch":1,"commit":1,"postgrep":1})
    assert any("validator-bundle" in e for e in bad3), bad3
    print("gh_cap_preflight planted 4/4: good passes, prefix/worst-case/bundle refused")
if __name__=="__main__":
    if "--test" in sys.argv: _test()
    else: print(__doc__)
