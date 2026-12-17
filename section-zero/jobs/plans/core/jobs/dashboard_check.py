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
- no inbox_noema note may claim a '## Dashboard drop N' OR '## Drop N'
  beyond the canonical max (objquest25: drops 20-25 lived text-only in
  notes for six quests while this checker passed; objquest26: the
  bare '## Drop N' / '## Drop N summary' heading shape evaded the
  Dashboard-word regex, planted exit 0 at canonical max 26 -- bind
  every heading shape that can claim the next number). Merged
  historical note drops (N <= canonical max) pass.
Exit 0 pass, 1 refuse (named), 2 usage.
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PLANS = os.path.normpath(os.path.join(HERE, "..", ".."))
CANON = os.path.join("plan", "OBJECT_DASHBOARD.md")
TWIN = os.path.join("plan", "OBJECT_DASHBOARD_noema.md")
# objquest133: heading shape must not evade -- case, heading depth,
# extra spaces and bold around the number all still claim a drop.
DROP_RX = re.compile(r"(?mi)^[ \t]{0,3}#{1,6}[ \t]+(?:\*\*)?drop[ \t]+(?:\*\*)?(\d+)\b")
NOTE_DROP_RX = re.compile(r"(?mi)^[ \t]{0,3}#{1,6}[ \t]+(?:\*\*)?(?:dashboard[ \t]+)?drop[ \t]+(?:\*\*)?(\d+)\b")

def verdict(plans):
    errs = []
    canon_path = os.path.join(plans, CANON)
    try:
        canon = open(canon_path, encoding="utf-8").read()
    except (OSError, UnicodeDecodeError):
        return 1, f"REFUSED canonical dashboard missing/unreadable: {CANON}"
    drops = [int(n) for n in DROP_RX.findall(canon)]
    if not drops:
        errs.append("canonical drops empty: no Drop headings")
    elif drops != list(range(1, len(drops) + 1)):
        errs.append(f"canonical drops not sequential from 1: {drops}")
    twin_path = os.path.join(plans, TWIN)
    if os.path.lexists(twin_path):
        try:
            twin = open(twin_path, encoding="utf-8").read()
        except (OSError, UnicodeDecodeError):
            errs.append(f"twin dashboard {TWIN} unreadable -- merge drops "
                        f"into canonical and leave a pointer")
            twin = ""
        twin_drops = DROP_RX.findall(twin)
        if twin_drops:
            errs.append(
                f"twin dashboard {TWIN} carries Drop {', '.join(twin_drops)} "
                f"beside canonical {CANON} drops {drops} -- one object, two "
                "truths; merge drops into canonical and leave a pointer")
        elif twin and "OBJECT_DASHBOARD.md" not in twin:
            errs.append(f"twin {TWIN} is not a pointer to {CANON}")
    canon_max = max(drops) if drops else 0
    inbox = os.path.join(plans, "hq", "inbox_noema")
    if os.path.isdir(inbox):
        for fn in sorted(os.listdir(inbox)):
            if not fn.endswith(".md"):
                continue
            try:
                text = open(os.path.join(inbox, fn), encoding="utf-8").read()
            except (OSError, UnicodeDecodeError):
                errs.append(f"note {fn} unreadable -- a drop claim in it "
                            f"cannot be checked; fix or remove it")
                continue
            for n in NOTE_DROP_RX.findall(text):
                if int(n) > canon_max:
                    errs.append(
                        f"note {fn} claims Dashboard drop {n} beyond "
                        f"canonical max {canon_max} -- text-only drop is a "
                        "second truth; merge it into canonical under the "
                        "object-dashboard claim")
    if errs:
        return 1, "REFUSED " + "; ".join(errs)
    return 0, f"dashboard ok: canonical drops {drops}, twin pointer/absent"

def selftest():
    import tempfile
    cases = []
    def run(canon, twin, note=None):
        with tempfile.TemporaryDirectory() as td:
            os.makedirs(os.path.join(td, "plan"))
            if canon is not None:
                open(os.path.join(td, CANON), "w").write(canon)
            if twin is not None:
                open(os.path.join(td, TWIN), "w").write(twin)
            if note is not None:
                os.makedirs(os.path.join(td, "hq", "inbox_noema"))
                open(os.path.join(td, "hq", "inbox_noema", "n-1-x.md"), "w").write(note)
            return verdict(td)[0]
    cases.append(run("## Drop 1\n## Drop 2\n", None) == 0)                       # 1 sequential pass
    cases.append(run("## Drop 1\n", "moved: see OBJECT_DASHBOARD.md\n") == 0)    # 2 pointer pass
    cases.append(run("## Drop 1\n", "## Drop 8\n") == 1)                         # 3 twin drop refuse (live red)
    cases.append(run("## Drop 1\n## Drop 1\n", None) == 1)                       # 4 duplicate drop refuse
    cases.append(run("## Drop 2\n", None) == 1)                                  # 5 gap refuse
    cases.append(run(None, "## Drop 1\n") == 1)                                  # 6 missing canonical refuse
    cases.append(run("## Drop 1\n", "orphan text\n") == 1)                       # 7 non-pointer twin refuse
    cases.append(run("## Drop 1\n", None, "## Dashboard drop 2\n") == 1)        # 8 text-only note drop refuse (live red)
    cases.append(run("## Drop 1\n## Drop 2\n", None, "## Dashboard drop 2\n") == 0)  # 9 merged historical note drop pass
    cases.append(run("## Drop 1\n", None, "mentions drop 9 in prose\n") == 0)    # 10 prose mention pass
    cases.append(run("## Drop 1\n", None, "## Drop 2\n") == 1)                  # 11 bare Drop note evasion refuse (objquest26 live red)
    cases.append(run("## Drop 1\n", None, "## Drop 2 summary (canonical)\n") == 1)  # 12 summary-shape evasion refuse
    cases.append(run("## Drop 1\n## Drop 2\n", None, "## Drop 2 summary (canonical)\n") == 0)  # 13 merged summary pass
    cases.append(run("## Drop 1\n", "see OBJECT_DASHBOARD.md\n## drop 8\n") == 1)  # 14 lowercase twin evasion refuse
    cases.append(run("## Drop 1\n", None, "##  Drop 2\n") == 1)                    # 15 double-space note evasion refuse
    cases.append(run("## Drop 1\n", None, "### Drop 2\n") == 1)                    # 16 h3 note evasion refuse
    cases.append(run("## Drop 1\n", None, "## Drop **2**\n") == 1)                # 17 bold-number note evasion refuse
    cases.append(run("", None) == 1)                                                 # 18 empty canonical refuse
    cases.append(run("## Drop 1\n## drop 2\n## Drop 2\n", None) == 1)              # 19 lowercase canon duplicate refuse
    import contextlib, io
    with contextlib.redirect_stdout(io.StringIO()):
        cases.append(main(["--check", "extra"]) == 2)                                # 20 trailing arg usage
        cases.append(main(["--bogus"]) == 2)                                         # 21 unknown flag usage
        cases.append(main(["--selftest", "extra"]) == 2)                             # 24 selftest trailing arg usage
    with tempfile.TemporaryDirectory() as td:                                        # 22 twin directory refuse, no crash
        os.makedirs(os.path.join(td, "plan"))
        open(os.path.join(td, CANON), "w").write("## Drop 1\n")
        os.makedirs(os.path.join(td, TWIN))
        cases.append(verdict(td)[0] == 1)
    with tempfile.TemporaryDirectory() as td:                                        # 23 invalid-utf8 note refuse, no crash
        os.makedirs(os.path.join(td, "plan")); os.makedirs(os.path.join(td, "hq", "inbox_noema"))
        open(os.path.join(td, CANON), "w").write("## Drop 1\n")
        open(os.path.join(td, "hq", "inbox_noema", "n-1-x.md"), "wb").write(b"## Drop 2 \xff\n")
        cases.append(verdict(td)[0] == 1)
    ok = all(cases)
    print(f"dashboard_check selftest {sum(cases)}/{len(cases)} {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1

def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    if argv not in ([], ["--check"]):
        print(__doc__); return 2
    code, msg = verdict(PLANS)
    print(msg)
    return code

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
