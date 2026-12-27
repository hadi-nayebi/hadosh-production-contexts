#!/usr/bin/env python3
"""SYS-FIX-TURN-LEGACY-VERDICT-2 probe: fix-turn candidate gate must use
throughput._verdict_class(...) == 'right', not substring 'right'.

Known-bad: the 4 live shortcut-prose verdicts containing 'right'
(U3-KIT-STAGING-2/-3/-5, U3-SPEC-SKELETON-2) counted as verified fixes.
Run from OPS: python3 /home/hatch/workspace/projects/section-zero-blender/work/sys-fix-turn-legacy-verdict-2/probe.py
"""
import copy
import json
import os
import sys

OPS = os.path.expanduser(
    "~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import throughput as T  # noqa: E402

ok = True


def chk(cond, label):
    global ok
    print(("PASS " if cond else "FAIL ") + label)
    ok = ok and bool(cond)


FT0 = T.parse_t("2026-12-25T00:00:00-05:00")
FT1 = T.parse_t("2026-12-28T00:00:00-05:00")


def cell(verdict, jid="FIX-X"):
    jobs = [
        dict(id=jid, type="build", kind="video", unit="U3", status="done",
             redo_of="OLD", method_verdict=verdict, reviewed_by="REV-OWN",
             started_at="2026-12-25T06:00:00-05:00",
             finished_at="2026-12-25T06:10:00-05:00"),
        dict(id="REV-OWN", type="review", kind="video", unit="U3",
             status="done", finished_at="2026-12-25T06:30:00-05:00"),
    ]
    return T.compute({"requests": [], "jobs": jobs}, FT0, FT1)


# reference spellings: counted as verified fixes (turn 30.0)
for v in ["right way", "right", "right-way", "Right Way",
          "right way (REV-U1-CHECKS)"]:
    c = cell(v)
    chk(c["fix_n"] == 1 and c["fix_turn_med_min"] == 30.0
        and c["fix_turn_excluded"] == [],
        f"verdict {v!r} counted (n={c['fix_n']} med={c['fix_turn_med_min']})")

# classifier semantics, single source: starts-with-right wins even when
# prose later mentions shortcut (same as first-round counting)
c = cell("right way, one shortcut hole noted for later")
chk(c["fix_n"] == 1,
    f"starts-with-right prose counted per _verdict_class (n={c['fix_n']})")

# shortcut / mixed / negated spellings: NOT candidates at all
# (not counted, and not in fix_turn_excluded -- exclusion is for
# right-way candidates whose verdict is a backfill)
for v in ["shortcut",
          "shortcut: round-1 holes closed, evidence right, but two holes",
          "mixed: 1 right way, 1 shortcut (superseded)",
          "mixed: 9 right way, 1 shortcut, 2 not reviewed - legacy",
          "not right way", "not-right-way",
          "not reviewed - legacy, evidence does not survive",
          "unsure", "", None, 42, True, ["right way"],
          {"v": "right way"}]:
    c = cell(v)
    chk(c["fix_n"] == 0 and c["fix_turn_excluded"] == [],
        f"verdict {v!r} not a fix candidate "
        f"(n={c['fix_n']} excl={c['fix_turn_excluded']})")

# known-bad first: the 4 live jobs, verbatim records + their reviewers
live = json.load(open(os.path.join(OPS, "jobs.json")))
byid = {j["id"]: j for j in live["jobs"]}
FOUR = ["U3-KIT-STAGING-2", "U3-KIT-STAGING-3", "U3-KIT-STAGING-5",
        "U3-SPEC-SKELETON-2"]
jobs = []
for jid in FOUR:
    jobs.append(copy.deepcopy(byid[jid]))
    jobs.append(copy.deepcopy(byid[byid[jid]["reviewed_by"]]))
c = T.compute({"requests": [], "jobs": jobs}, FT0, FT1)
chk(c["fix_n"] == 0 and c["fix_turn_excluded"] == [],
    f"live 4 shortcut-prose fixes not counted "
    f"(n={c['fix_n']} med={c['fix_turn_med_min']} excl={c['fix_turn_excluded']})")
for jid in FOUR:
    print(f"INFO {jid} verdict_class={T._verdict_class(byid[jid].get('method_verdict'))}")

# round-1 proofs still green: legacy backfill excluded+named, own counted
c = T.compute(live, T.parse_t("2026-12-26T05:39:00-05:00"),
              T.parse_t("2026-12-26T07:39:00-05:00"))
chk(c["fix_n"] == 0 and c["fix_turn_excluded"] == ["RD-AUDIO"],
    f"live 05:39-07:39 Dec 26 RD-AUDIO excluded+named "
    f"(n={c['fix_n']} excl={c['fix_turn_excluded']})")

# wide live window: the 4 must not inflate fix_n
c = T.compute(live, T.parse_t("2026-12-25T00:00:00-05:00"),
              T.parse_t("2026-12-26T08:30:00-05:00"))
print(f"INFO wide window fix_n={c['fix_n']} med={c['fix_turn_med_min']} "
      f"excluded={c['fix_turn_excluded']}")

print("PROBE PASS" if ok else "PROBE FAIL")
sys.exit(0 if ok else 1)
