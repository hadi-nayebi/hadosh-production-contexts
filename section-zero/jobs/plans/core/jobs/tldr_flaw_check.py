#!/usr/bin/env python3
"""TLDR flaw contract check (Hadi 2026-12-16 17:56 via r-1253).

Every TLDR / lead note must make a supervision flaw visible and route it:
exactly one each of
  flaw: <named gap/problem + evidence, or none-found with what was checked>
  action: <mint:<job> | worker:<who> | discuss:<lead> | side-chat:<lane> | direct:<what>>
  owner: <noema|ravi|hadi|lane-name>
A repeated flaw (same slug as a previous report, passed via --prev) must
carry strategy: <what changes> -- repeating a flaw with the same action is
the supervision failure Hadi named. Usage:
  tldr_flaw_check.py <file> [--prev <file>]   exit 0 ok, 1 refused
  tldr_flaw_check.py --selftest
Staged rollout: checker + TLDR-NOEMA v3 clause land first (watchdog1758);
batch_gate enforcement after Ravi view (DESIGN_LOG D52), so in-flight
streams are not refused by a contract they have not seen.
"""
import re, sys
OWNERS = {"noema", "ravi", "hadi", "execute", "forward", "reviews",
          "learning", "context", "production", "testb"}
ACTIONS = ("mint:", "worker:", "discuss:", "side-chat:", "direct:")

def field(text, name):
    return re.findall(rf"(?m)^{name}: (.+)$", text)

def check(text, prev_text=None):
    errs = []
    vals = {}
    for k in ("flaw", "action", "owner"):
        got = field(text, k)
        if len(got) != 1:
            errs.append(f"needs exactly one {k}: line (found {len(got)})")
        else:
            vals[k] = got[0].strip()
    if "owner" in vals and vals["owner"].lower() not in OWNERS:
        errs.append(f"owner {vals['owner']!r} not a routable owner {sorted(OWNERS)}")
    if "action" in vals:
        if not vals["action"].lower().startswith(ACTIONS):
            errs.append(f"action must start one of {ACTIONS}: {vals['action'][:60]!r}")
        elif not re.search(r"[A-Za-z0-9]", vals["action"].split(":", 1)[1]):
            # watchdog1805 plant: "action: direct:" passed -- a route with
            # no payload routes nothing, same ceremony as no action.
            errs.append(f"action route has empty payload, routes nothing: {vals['action'][:60]!r}")
    if "flaw" in vals and len(vals["flaw"].split()) < 4:
        errs.append("flaw: needs a named gap with evidence (>=4 words), not a label")
    if prev_text and "flaw" in vals:
        prev = field(prev_text, "flaw")
        slug = vals["flaw"].split()[0].strip("[]").lower()
        if prev and prev[0].split()[0].strip("[]").lower() == slug and slug != "none-found":
            strat = field(text, "strategy")
            if len(strat) != 1 or len(strat[0].split()) < 4:
                errs.append(f"flaw {slug} repeats previous report: needs one strategy: "
                            "line naming what changes, not the same action again")
    return errs

def selftest():
    ok = 0
    good = ("flaw: [gap-stamp-format] first stamp used at/units, parser read ts, "
            "throughput read zero\n"
            "action: direct:normalize stamp + parser alias + malformed RED\n"
            "owner: noema\n")
    assert check(good) == []; ok += 1
    assert check("action: direct:x\nowner: noema\n"); ok += 1          # missing flaw
    assert check(good + "flaw: [x] second flaw line here now\n"); ok += 1  # dup flaw
    assert check(good.replace("owner: noema", "owner: nobody")); ok += 1
    assert check(good.replace("action: direct:", "action: think-about:")); ok += 1
    assert check(good.replace(good.splitlines()[0], "flaw: stuff")); ok += 1
    assert check(good, prev_text=good); ok += 1                          # repeat, no strategy
    assert check(good + "strategy: enforce in batch_gate after one announced wake\n",
                 prev_text=good) == []; ok += 1
    none_found = ("flaw: none-found checked inbox locks census this wake\n"
                  "action: worker:execute drain claimable mirrors\nowner: execute\n")
    assert check(none_found, prev_text=none_found) == []; ok += 1
    assert check(good.replace("action: direct:normalize stamp + parser alias + malformed RED",
                              "action: direct:")); ok += 1       # empty payload refused
    assert check(good.replace("action: direct:normalize stamp + parser alias + malformed RED",
                              "action: worker:  ")); ok += 1     # blank payload refused
    print(f"tldr_flaw_check selftest {ok}/11 PASS"); return 0

if __name__ == "__main__":
    if "--selftest" in sys.argv: raise SystemExit(selftest())
    prev = None
    if "--prev" in sys.argv:
        prev = open(sys.argv[sys.argv.index("--prev") + 1]).read()
    errs = check(open(sys.argv[1]).read(), prev)
    for e in errs: print(f"REFUSED {e}")
    print("OK" if not errs else f"{len(errs)} refusal(s)")
    raise SystemExit(1 if errs else 0)
