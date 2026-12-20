#!/usr/bin/env python3
"""supervision_check.py -- C274 / R-154: is supervising objectively correct?

Hadi 2026-12-19 ~22:27: "Is there anything that you are doing objectively
in a correct way or incorrect way in your supervising and orchestrating
different lanes of workers? to build the PDFs... assets... JSON layer and
the live video". This check answers from numbers, every wake, instead of
prose: capacity vs the 29-of-36 target (Hadi 2026-12-19 14:03), census
freshness (30-min dashboard cadence), starved lanes and lane pace vs job
length (Hadi 2026-12-16 03:48), review independence (non-maker reviewer,
Hadi 2026-12-19 16:42 Ravi-only), story order for the JSON/video build
(units approved/built in story order; PDF structure in parallel is
Hadi-ordered 2026-12-19 13:54 and exempt), unassigned workers.

Output: one line per check, `correct:` or `incorrect: ... -> fix: ...`.
Exit 2 when any line is incorrect (a flag for the wake to act on the same
turn, never a block on mint/approve/pickup -- C439). `--line` prints the
one-line form a wakeup/sprint report carries. `--selftest` planted cases:
under-capacity + starved lane flagged with named fixes; healthy clean.

Inputs (local plans tree + goal STATUS; no GitHub calls):
  plans/hq/census/ravi.json            workers by type, working, target
  plans/hq/lane_wakeup|lane_tldr/      lane wakes (picked / own minutes)
  plans/job_instances/*.md             maker_run vs reviewer fields
  hidden_files/video_build/STATUS.json beats reviewed per unit
"""
import glob
import json
import os
import re
import statistics
import sys
import datetime as dt

HERE = os.path.dirname(os.path.abspath(__file__))
PLANS = os.path.abspath(os.path.join(HERE, "..", ".."))
STATUS = os.path.expanduser(
    "~/workspace/goals/section-zero-polish-through-language-space"
    "/hidden_files/video_build/STATUS.json")
TARGET_WORKING = 29          # 80% of 36 (Hadi 2026-12-19 14:03)
CENSUS_MAX_AGE_MIN = 45      # dashboard cadence 30 min + slack
LANE_MAX_SILENCE_MIN = 30    # 3-min lanes; 30 min silent = starved/stalled
ACTIVE_LANES = ("Context", "TestB", "Production")


def audit(state):
    """state -> [(ok: bool, line: str)] pure, planted-testable."""
    out = []
    c = state.get("census") or {}
    working = c.get("working")
    if working is None:
        out.append((False, "incorrect: capacity unknown, no census -> "
                           "fix: run a fresh worker census this wake"))
    elif working >= TARGET_WORKING:
        out.append((True, f"correct: capacity {working} working >= "
                          f"{TARGET_WORKING} target (80% of 36)"))
    else:
        out.append((False, f"incorrect: capacity {working} working < "
                           f"{TARGET_WORKING} target -> fix: launch "
                           f"{TARGET_WORKING - working} more workers on "
                           "the thinnest lane this wake"))
    age = state.get("census_age_min")
    if age is not None and age > CENSUS_MAX_AGE_MIN:
        out.append((False, f"incorrect: census {age:.0f} min old, "
                           "allocation judged on stale numbers -> fix: "
                           "fresh census before allocating"))
    elif age is not None:
        out.append((True, f"correct: census fresh ({age:.0f} min old)"))

    unassigned = c.get("unassigned", 0)
    if unassigned:
        out.append((False, f"incorrect: {unassigned} worker(s) unassigned "
                           "-> fix: name their unit/job or stop them"))
    else:
        out.append((True, "correct: every counted worker assigned"))

    for lane, info in sorted((state.get("lanes") or {}).items()):
        silence = info.get("silence_min")
        if silence is not None and silence > LANE_MAX_SILENCE_MIN:
            out.append((False, f"incorrect: lane {lane} silent "
                               f"{silence:.0f} min (starved/stalled) -> "
                               "fix: mint ahead for it or diagnose its "
                               "wakeup job this wake"))
        elif info.get("picked_none_share", 0) >= 0.5 and info.get("wakes", 0) >= 4:
            out.append((False, f"incorrect: lane {lane} picked none in "
                               f"{info['picked_none_share']:.0%} of last "
                               f"{info['wakes']} wakes (starved) -> fix: "
                               "mint ahead depth >= lanes for it"))
        else:
            out.append((True, f"correct: lane {lane} fed "
                              f"({info.get('wakes', 0)} recent wakes)"))
        own, interval = info.get("median_own_min"), info.get("interval_min")
        if own and interval and own < interval / 3:
            out.append((False, f"incorrect: lane {lane} pace {interval:.0f}"
                               f"-min wakes for {own:.1f}-min jobs -> fix: "
                               "shorten its cadence toward job length"))
        elif own and interval:
            out.append((True, f"correct: lane {lane} pace matches job "
                              f"length ({own:.1f} min jobs, "
                              f"{interval:.0f}-min wakes)"))

    builders = c.get("builders", 0)
    reviewers = c.get("reviewers", 0)
    self_reviews = state.get("self_reviews", [])
    if self_reviews:
        out.append((False, "incorrect: maker reviewed own work: "
                           + ", ".join(self_reviews[:3])
                           + " -> fix: reassign to a non-maker lane, "
                             "verdict void"))
    elif builders and not reviewers:
        out.append((False, f"incorrect: {builders} builders, 0 reviewers "
                           "-> fix: launch non-maker reviewers now"))
    else:
        out.append((True, f"correct: review independent "
                          f"({reviewers} reviewers vs {builders} builders, "
                          "no self-review in recent instances)"))

    waits = state.get("noema_waits")
    if waits:
        out.append((False, "incorrect: work waits on Noema (stopped "
                           "2026-12-19 16:42, C476): "
                           + "; ".join(waits[:3])
                           + " -> fix: reassign to Ravi workers/lanes, "
                             "noema_route_check.py must pass"))
    elif waits is not None:
        out.append((True, "correct: nothing waits on Noema "
                          "(noema_route_check clean)"))

    earliest = state.get("earliest_unpassed_unit")
    ahead = [u for u in state.get("json_builder_units", [])
             if earliest and u > earliest + 1]
    if ahead:
        out.append((False, f"incorrect: JSON build on U{ahead} while U"
                           f"{earliest} beats unpassed (story order) -> "
                           f"fix: move those builders to U{earliest}/"
                           f"U{earliest + 1}"))
    else:
        out.append((True, "correct: JSON/video build in story order"
                          + (f" (earliest unpassed U{earliest})"
                             if earliest else "")))
    return out


def collect(now=None):
    now = now or dt.datetime.now(dt.timezone.utc)
    state = {"lanes": {}, "self_reviews": []}
    try:
        import noema_route_check
        state["noema_waits"] = noema_route_check.scan()
    except Exception as e:
        state["noema_waits"] = [f"noema_route_check unreadable: {e}"]
    cpath = os.path.join(PLANS, "hq", "census", "ravi.json")
    try:
        c = json.load(open(cpath))
    except Exception:
        c = {}
    workers = c.get("workers", [])
    def count(pred):
        return sum(w.get("count", 0) for w in workers if pred(w.get("type", "")))
    def units_on(pred):
        # single-unit assignments only: a range "U1-U7" spans the earliest
        # unpassed unit too, so it is not out-of-order work on U7.
        out = set()
        for w in workers:
            if not pred(w.get("type", "")):
                continue
            for s in w.get("on", []):
                s = re.sub(r"U\d+\s*[-\u2013]\s*U?\d+", "", s)
                out.update(int(m) for m in re.findall(r"U(\d+)", s))
        return sorted(out)
    state["census"] = {
        "working": c.get("working"),
        "builders": count(lambda t: "builder" in t.lower()),
        "reviewers": count(lambda t: "reviewer" in t.lower()),
        "unassigned": sum(1 for w in workers for s in w.get("on", [])
                          if "unassigned" in s),
    }
    state["json_builder_units"] = units_on(
        lambda t: "json" in t.lower() or "scene/unit" in t.lower())
    if c.get("at"):
        try:
            at = dt.datetime.fromisoformat(c["at"].replace("Z", "+00:00"))
            state["census_age_min"] = (now - at).total_seconds() / 60
        except ValueError:
            pass
    # lanes: newest wake mtime + picked-none share / own minutes (lane_speed)
    sys.path.insert(0, HERE)
    try:
        import lane_speed
        rows = lane_speed.tldr_rows(PLANS)
    except Exception:
        rows = []
    for lane in ACTIVE_LANES:
        files = [f for d in ("lane_wakeup", "lane_tldr")
                 for f in glob.glob(os.path.join(PLANS, "hq", d, lane, "*.md"))]
        info = {}
        if files:
            newest = max(os.path.getmtime(f) for f in files)
            info["silence_min"] = (now.timestamp() - newest) / 60
        recent = sorted([r for r in rows if r["lane"] == lane],
                        key=lambda r: r["t"])[-8:]
        info["wakes"] = len(recent)
        if recent:
            last4 = recent[-4:]  # current feeding state, not the era
            info["picked_none_share"] = (
                sum(1 for r in last4 if not r["picked"]) / len(last4))
            owns = [r["own"] for r in recent if r.get("own")]
            if owns:
                info["median_own_min"] = statistics.median(owns)
            if len(recent) > 1:
                gaps = [(b["t"] - a["t"]).total_seconds() / 60
                        for a, b in zip(recent, recent[1:])]
                info["interval_min"] = statistics.median(gaps)
        state["lanes"][lane] = info
    # review independence: newest instances, maker lane == reviewer lane
    inst = sorted(glob.glob(os.path.join(PLANS, "job_instances", "*.md")),
                  key=os.path.getmtime)[-200:]
    for f in inst:
        text = open(f, errors="replace").read(4000)
        maker = re.search(r"^maker_run:\s*'?([A-Za-z]+)", text, re.M)
        rev = re.search(r"^reviewed_by:\s*'?([A-Za-z]+)", text, re.M)
        if maker and rev and maker.group(1) == rev.group(1):
            state["self_reviews"].append(os.path.basename(f))
    # story order from STATUS
    try:
        units = json.load(open(STATUS)).get("units", {})
        for name in sorted(units, key=lambda n: int(n[1:])):
            u = units[name]
            if u.get("beats_reviewed_pass", 0) < u.get("beats_total", 0):
                state["earliest_unpassed_unit"] = int(name[1:])
                break
    except Exception:
        pass
    return state


def selftest():
    bad = {"census": {"working": 12, "builders": 8, "reviewers": 0,
                      "unassigned": 2},
           "census_age_min": 300,
           "lanes": {"Context": {"silence_min": 90, "wakes": 6,
                                 "picked_none_share": 0.8,
                                 "median_own_min": 1.0, "interval_min": 10}},
           "self_reviews": ["X-ravi-R1.md"],
           "noema_waits": ["ask A-1: open NOEMA-kind ask"],
           "earliest_unpassed_unit": 3, "json_builder_units": [7]}
    lines = audit(bad)
    text = "\n".join(l for _, l in lines)
    assert all(not ok for ok, _ in lines), lines
    for needle in ("capacity 12", "starved", "pace", "maker reviewed",
                   "story order", "unassigned", "census 300",
                   "waits on Noema"):
        assert needle in text, needle
    assert text.count("-> fix:") == len(lines)
    good = {"census": {"working": 30, "builders": 18, "reviewers": 9,
                       "unassigned": 0},
            "census_age_min": 10,
            "lanes": {"Context": {"silence_min": 2, "wakes": 8,
                                  "picked_none_share": 0.1,
                                  "median_own_min": 2.0, "interval_min": 3}},
            "self_reviews": [], "noema_waits": [],
            "earliest_unpassed_unit": 3,
            "json_builder_units": [3, 4]}
    lines = audit(good)
    assert all(ok for ok, _ in lines), lines
    print("supervision_check selftest PASS "
          f"(planted bad: {len(audit(bad))} incorrect with fixes; "
          f"healthy: {len(lines)} correct)")
    return 0


def main(argv):
    if "--selftest" in argv or "selftest" in argv:
        return selftest()
    lines = audit(collect())
    bad = [l for ok, l in lines if not ok]
    if "--line" in argv:
        print(f"supervision: {len(lines) - len(bad)} correct / "
              f"{len(bad)} incorrect"
              + ((" — " + "; ".join(l.split('-> fix:')[0].replace(
                  'incorrect: ', '') for l in bad)) if bad else ""))
    else:
        for _, l in lines:
            print(("✅ " if l.startswith("correct") else "❌ ") + l)
    return 2 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
