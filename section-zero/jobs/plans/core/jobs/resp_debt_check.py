#!/usr/bin/env python3
"""Resp-debt consumer gate (objquest11, OBJECT_DASHBOARD drop 11 red).

lane_pair_check.census counts missing OPS-LANE-RESPOND resps and
blocked_lanes names the pick-block cascade (watchdog1813/1828), and
r-1272 accepted the census line into generation -- but no consumer
ran it: debt grew 13 -> 14 in one cycle (n-2278) and Reviews sat
6 wakes / 0 resps while every lane woke on cadence. A census nobody
runs is prose with exit codes.

This checker is the consumer-side bind: pipeline.py --check runs it,
so quoting state refuses while a Noema lane (Execute/Forward/Reviews/
Learning) carries resp-debt -- debt there is not a statistic, the
OPS-LANE-TLDR do_not_pick_when rule makes that lane claim nothing
until resps close. Ravi-lane debt (Context/TestB/Production) is named
in the verdict but does not refuse: own rule, own owner, and refusing
on another lead's historical debt would red every quote until fake
backfill resps were invented. Pending (newest wake, resp may still
land) is named, never debt. A tree whose sync set never fetched
hq/lane_tldr/ refuses as blind (objquest10 shape): census needs
filenames only, so sync templates materialize names, no blob fetch.

Exit 0 pass, 1 refuse (named), 2 usage.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PLANS = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import lane_pair_check

NOEMA_LANES = ("Execute", "Forward", "Reviews", "Learning")
LANE_TLDR = os.path.join("hq", "lane_tldr")


def verdict(plans):
    d = os.path.join(plans, LANE_TLDR)
    if not os.path.isdir(d):
        return 1, (f"REFUSED blind sync: {LANE_TLDR}/ absent from this tree -- "
                   "resp-debt invisible, pick-block cannot bind; add "
                   "plans/hq/lane_tldr/ names to the stream sync set "
                   "(filenames only, no blob fetch)")
    by = {}
    for lane in sorted(os.listdir(d)):
        p = os.path.join(d, lane)
        if os.path.isdir(p):
            by[lane] = os.listdir(p)
    missing = [lane for lane in NOEMA_LANES if lane not in by]
    if missing:
        return 1, (f"REFUSED blind sync: {LANE_TLDR}/ present but Noema "
                   f"lane dir(s) {missing} absent -- partial sync cannot "
                   "prove resp-debt zero")
    rows = lane_pair_check.census(by)
    refuse, named, pending = [], [], []
    for lane, _n, debt, pend in rows:
        if debt and lane in NOEMA_LANES:
            refuse.append(f"{lane} resp-debt {len(debt)} oldest {debt[0]} "
                          "(lane pick-blocked until resps close)")
        elif debt:
            named.append(f"{lane} resp-debt {len(debt)} oldest {debt[0]} "
                         "(ravi lane, own rule)")
        if pend:
            pending.append(f"{lane} pending {pend[0]}")
    if refuse:
        return 1, "REFUSED " + "; ".join(refuse + named)
    msg = "resp-debt ok: noema lanes 0"
    if named:
        msg += "; named " + "; ".join(named)
    if pending:
        msg += "; " + "; ".join(pending)
    return 0, msg


def _tree(lanes):
    td = tempfile.mkdtemp()
    for lane, names in lanes.items():
        p = os.path.join(td, LANE_TLDR, lane)
        os.makedirs(p)
        for n in names:
            open(os.path.join(p, n), "w").close()
    return td


def selftest():
    clean = {lane: ["20261216-1000.md", "20261216-1000-resp.md"]
             for lane in NOEMA_LANES}
    cases = [
        ("clean noema lanes pass", _tree(clean), 0),
        ("noema debt refuses (Reviews 5/0 shape)",
         _tree({**clean, "Reviews": [f"20261216-{h}.md" for h in
                ("1728", "1738", "1748", "1758", "1808")]}), 1),
        ("newest pending passes named",
         _tree({**clean, "Forward": clean["Forward"] + ["20261216-1010.md"]}), 0),
        ("ravi-lane debt named not refused",
         _tree({**clean, "Context": ["20261216-0944.md", "20261216-1040.md",
                "20261216-1040-resp.md"]}), 0),
        ("absent lane_tldr blind refuses", tempfile.mkdtemp(), 1),
        ("missing noema lane dir blind refuses",
         _tree({k: v for k, v in clean.items() if k != "Learning"}), 1),
        ("xreview is not a wake",
         _tree({**clean, "Reviews": clean["Reviews"] +
                ["20261216-1010-xreview-noema.md", "20261216-1020.md",
                 "20261216-1020-resp.md"]}), 0),
    ]
    fails = 0
    for name, td, want in cases:
        code, msg = verdict(td)
        ok = (code == want)
        print(("PASS " if ok else "FAIL ") + name + f" exit {code}: {msg}")
        fails += not ok
    print(f"resp_debt_check selftest {len(cases)-fails}/{len(cases)}")
    return 1 if fails else 0


if __name__ == "__main__":
    if "--selftest" in sys.argv[1:]:
        sys.exit(selftest())
    plans = sys.argv[1] if len(sys.argv) > 1 else PLANS
    code, msg = verdict(plans)
    print(msg)
    sys.exit(code)
