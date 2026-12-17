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
Learning) carries resp-debt -- debt there is not a statistic, resp-debt escalates (OPS-LANE-TLDR v12, n-2348: escalation-only,
builder pick not blocked) and this consumer gate still refuses
quoting state until resps close. Ravi-lane debt (Context/TestB/Production) is named
in the verdict but does not refuse: own rule, own owner, and refusing
on another lead's historical debt would red every quote until fake
backfill resps were invented. Pending (newest wake, resp may still
land) is named, never debt -- objquest21 measure bound: pending
exempt forever meant a lane that dies after its newest wake never
becomes debt (no later wake lands to promote it), so the consumer
measured zero while the lane was dead. A pending stamp ahead of now
has negative age and never crosses that bound either -- a typo'd or
skewed future stamp read pending forever (objquest119) -- so future
beyond FUTURE_SKEW_MIN of clock skew is debt the same way. Pending older than
PENDING_MAX_MIN (30m = 3x the slowest 10m lane cadence; resp turns
run ~5m) is debt. Wake stamps are America/New_York wall time.
Verdict carries the measure (wakes/closed/debt/pending-age per
Noema lane), not only a binary. A tree whose sync set never fetched
hq/lane_tldr/ refuses as blind (objquest10 shape): census needs
filenames only, so sync templates materialize names, no blob fetch.

Exit 0 pass, 1 refuse (named), 2 usage.
CLI is exact (watchdog1048): [--pending-max-min=N] [PLANS] | --selftest;
unknown/duplicate flags, extra positionals and a non-integer or
non-positive bound are usage exit 2, never a traceback, a silently
ignored first bound, or --selftest extra printing PASS.
"""
import os
import sys
import tempfile
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
PLANS = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import lane_pair_check

NOEMA_LANES = ("Execute", "Forward", "Reviews", "Learning")
LANE_TLDR = os.path.join("hq", "lane_tldr")
PENDING_MAX_MIN = 30
FUTURE_SKEW_MIN = 5  # wake stamp ahead of now beyond this is not pending
WAKE_TZ = ZoneInfo("America/New_York")


def _wake_age_min(stamp, now):
    try:
        t = datetime.strptime(stamp, "%Y%m%d-%H%M").replace(tzinfo=WAKE_TZ)
    except ValueError:
        return None
    return (now - t.astimezone(timezone.utc)).total_seconds() / 60


def verdict(plans, now=None, pending_max_min=PENDING_MAX_MIN):
    now = now or datetime.now(timezone.utc)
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
    dw = os.path.join(plans, "hq", "lane_wakeup")  # WAKEUP rename: merge new dir (Hadi 22:19-22:22)
    for lane in sorted(os.listdir(dw)) if os.path.isdir(dw) else []:
        p = os.path.join(dw, lane)
        if os.path.isdir(p):
            by[lane] = by.get(lane, []) + os.listdir(p)
    missing = [lane for lane in NOEMA_LANES if lane not in by]
    if missing:
        return 1, (f"REFUSED blind sync: {LANE_TLDR}/ present but Noema "
                   f"lane dir(s) {missing} absent -- partial sync cannot "
                   "prove resp-debt zero")
    rows = lane_pair_check.census(by)
    refuse, named, pending, measure = [], [], [], []
    for lane, n, debt, pend in rows:
        age = _wake_age_min(pend[0], now) if pend else None
        if pend and (age is None or age > pending_max_min
                     or age < -FUTURE_SKEW_MIN):
            debt = debt + pend  # stale/future pending is debt: dead lane
            pend = []
        if lane in NOEMA_LANES:
            measure.append(f"{lane} {n - len(debt) - len(pend)}/{n} closed"
                           + (f" pending-age {age:.0f}m" if pend and age is not None else ""))
        if debt and lane in NOEMA_LANES:
            refuse.append(f"{lane} resp-debt {len(debt)} oldest {debt[0]} "
                          "(escalation owed; builder pick NOT blocked, OPS-LANE-TLDR v12/n-2348)")
        elif debt:
            named.append(f"{lane} resp-debt {len(debt)} oldest {debt[0]} "
                         "(ravi lane, own rule)")
        if pend:
            pending.append(f"{lane} pending {pend[0]}")
    if refuse:
        return 1, "REFUSED " + "; ".join(refuse + named)
    msg = "resp-debt ok: noema lanes 0 [" + ", ".join(measure) + "]"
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
    cases += [
        ("stale pending is debt (dead lane shape)",
         _tree({**clean, "Reviews": ["20261216-0930.md"]}), 1),
        ("unparseable pending stamp refuses",
         _tree({**clean, "Reviews": ["20261316-1010.md"]}), 1),
        ("future pending stamp refuses (never ages into debt)",
         _tree({**clean, "Reviews": ["20261217-1000.md"]}), 1),
        ("pending within clock skew passes named",
         _tree({**clean, "Reviews": clean["Reviews"] + ["20261216-1023.md"]}), 0),
    ]
    now = datetime(2026, 12, 16, 15, 20, tzinfo=timezone.utc)  # 10:20 EST
    fails = 0
    for name, td, want in cases:
        code, msg = verdict(td, now=now)
        ok = (code == want)
        print(("PASS " if ok else "FAIL ") + name + f" exit {code}: {msg}")
        fails += not ok
    for name, argv, want in [
            ("cli exact: selftest extra usage", ["--selftest", "extra"], None),
            ("cli exact: bad bound usage", ["--pending-max-min=abc"], None),
            ("cli exact: zero bound usage", ["--pending-max-min=0"], None),
            ("cli exact: duplicate bound usage",
             ["--pending-max-min=5", "--pending-max-min=999"], None),
            ("cli exact: unknown flag usage", ["--bogus"], None),
            ("cli exact: extra positional usage", ["/tmp", "/tmp"], None),
            ("cli exact: bound+plans ok", ["--pending-max-min=45", "/tmp"], ("/tmp", 45))]:
        got = parse_args(argv)
        ok = (got == want)
        print(("PASS " if ok else "FAIL ") + name + f" -> {got}")
        fails += not ok
    print(f"resp_debt_check selftest {len(cases)+7-fails}/{len(cases)+7}")
    return 1 if fails else 0


def parse_args(argv):
    """(plans, bound) or None for usage; --selftest handled by caller exact."""
    plans, bound, seen_bound = None, PENDING_MAX_MIN, False
    for a in argv:
        if a.startswith("--pending-max-min="):
            if seen_bound:
                return None
            seen_bound = True
            try:
                bound = int(a.split("=", 1)[1])
            except ValueError:
                return None
            if bound <= 0:
                return None
        elif a.startswith("-") or plans is not None:
            return None
        else:
            plans = a
    return plans or PLANS, bound


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        sys.exit(selftest())
    parsed = parse_args(sys.argv[1:])
    if parsed is None:
        print("usage: resp_debt_check.py [--pending-max-min=N] [PLANS] | --selftest")
        sys.exit(2)
    plans, bound = parsed
    code, msg = verdict(plans, pending_max_min=bound)
    print(msg)
    sys.exit(code)
