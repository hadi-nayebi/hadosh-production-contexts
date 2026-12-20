#!/usr/bin/env python3
"""stamp_seal_gate.py -- C406/A-1206: a lane wakeup report's stamps must
match the seal of the instance it picked.

Evidence: OPS-LANE-WAKEUP-ravi-R15 report claimed `claimed 03:31 ·
submitted 03:35 · own 5 min` and its checks passed 2/2, but the seal
says claimed_at 2026-12-19T08:31:34Z, done_at 08:33:12Z (03:33 NY),
own_minutes 1.6. Cross-review rejected it; nothing deterministic caught
the invented stamps. This gate is that deterministic check.

Rule (report `stamps:` line vs picked instance front matter):
- strict when the pick is OPS-LANE-WAKEUP itself (R15 shape):
  submitted within 1.5 min of done_at, own within max(0.6, 30%) of
  own_minutes;
- directional for production picks (stamps describe the wake, seal
  the instance): submitted not before done_at, own not under a third
  of own_minutes;
- wall >= own - 0.6. `submitted none` (BLOCKED/CRITIQUE) claims no
  submission and is not seal-bound.
picked: none carries no seal: passes only with claimed/submitted none
(the shape check in the type already binds that; rechecked here).
A real pick whose instance file or seal fields cannot be read FAILS
CLOSED: unverifiable stamps are the R15 failure, not a pass.

Wired into ops_checks.py lane-pair (the OPS-LANE-RESPOND deliverable
path) and lane_pair_check.check_pair (its mirror). CLI:
  stamp_seal_gate.py --report <wakeup.md> [--instances-dir DIR]
                     [--instance <instance.md>] | --selftest
Exit 0 pass, 1 mismatch/unverifiable, 2 usage.
"""
import argparse, datetime, os, re, sys

STAMPS = re.compile(
    r"^stamps: handoff-free; claimed (\S+) · submitted (\S+)"
    r"(?: \(BLOCKED\))? · own ([0-9.]+) min · wall ([0-9.]+) min\s*$", re.M)
PICKED = re.compile(r"^picked: (\S+)", re.M)
TIME_TOL_MIN = 1.5


def _fm(text):
    lines = text.splitlines()
    if not lines or lines[0].rstrip() != "---":
        return {}
    out = {}
    for line in lines[1:]:
        if line.rstrip() == "---":
            break
        m = re.match(r"^([A-Za-z_][\w-]*):\s*(.*?)\s*$", line)
        if m and m.group(1) not in out:
            out[m.group(1)] = m.group(2).strip("'\"")
    return out


def _ny_minutes(iso):
    """Minute-of-day in America/New_York for an ISO instant, else None."""
    try:
        dt = datetime.datetime.fromisoformat(str(iso).replace("Z", "+00:00"))
    except (ValueError, TypeError):
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=datetime.timezone.utc)
    try:
        from zoneinfo import ZoneInfo
        dt = dt.astimezone(ZoneInfo("America/New_York"))
    except Exception:
        dt = dt.astimezone(datetime.timezone(datetime.timedelta(hours=-5)))
    return dt.hour * 60 + dt.minute + dt.second / 60.0


def _clock_minutes(hhmm):
    m = re.fullmatch(r"(\d{1,2}):(\d{2})", hhmm or "")
    return int(m.group(1)) * 60 + int(m.group(2)) if m else None


def _circ_diff(a, b):
    d = abs(a - b) % 1440.0
    return min(d, 1440.0 - d)


def check(report_text, instance_text):
    """[] if stamps are consistent with the seal, else [error, ...].

    Calibration (3027 historical stamped reports, 2026-12-19): for a
    production pick the stamps describe the WAKE (own includes reading
    and reporting, submitted is report time after the seal), so equality
    would refuse most honest wakes. Two tiers instead:
    - strict, when the picked instance is OPS-LANE-WAKEUP itself (the
      R15 test shape: the report stamps ARE that instance's run):
      submitted within 1.5 min of done_at, own within max(0.6, 30%)
      of own_minutes;
    - directional otherwise, refusing only the impossible: submitted
      before done_at, or own under a third of seal own_minutes.
    claimed is wake-start, not claimed_at (honest reports differ by
    minutes both ways), so it is shape-checked only. Recent-300 sample
    under this rule: 3 refusals, all genuine stamp inventions.
    """
    errs = []
    pm = PICKED.search(report_text or "")
    sm = STAMPS.search(report_text or "")
    if not pm:
        return ["stamp-seal: report has no picked: line"]
    if not sm:
        return ["stamp-seal: report has no parseable stamps: line "
                "(claimed/submitted/own/wall)"]
    picked, claimed, submitted = pm.group(1), sm.group(1), sm.group(2)
    own, wall = float(sm.group(3)), float(sm.group(4))
    if wall < own - 0.6:
        errs.append(f"stamp-seal: wall {wall} min < own {own} min")
    if picked == "none":
        if claimed != "none" or submitted != "none":
            errs.append(f"stamp-seal: picked none but stamps claimed "
                        f"{claimed} submitted {submitted} (want none/none)")
        return errs
    if submitted == "none":
        return errs  # BLOCKED/CRITIQUE wake: no submission claimed
    if instance_text is None:
        return errs + [f"stamp-seal: picked {picked} but its instance "
                       f"file is unreadable; stamps unverifiable"]
    fm = _fm(instance_text)
    strict = picked.startswith("OPS-LANE-WAKEUP-")
    done = _ny_minutes(fm.get("done_at", ""))
    sub = _clock_minutes(submitted)
    if sub is None:
        errs.append(f"stamp-seal: submitted stamp {submitted!r} is not HH:MM")
    elif done is None:
        errs.append(f"stamp-seal: seal done_at {fm.get('done_at')!r} "
                    f"missing/unparseable; submitted {submitted} unverifiable")
    elif strict and _circ_diff(sub, done) > TIME_TOL_MIN:
        errs.append(f"stamp-seal: report submitted {submitted} vs seal "
                    f"done_at {fm.get('done_at')} "
                    f"({_circ_diff(sub, done):.1f} min apart, tol {TIME_TOL_MIN})")
    elif not strict and (sub - done + 720) % 1440 - 720 < -TIME_TOL_MIN:
        errs.append(f"stamp-seal: report submitted {submitted} is before "
                    f"seal done_at {fm.get('done_at')}")
    try:
        seal_own = float(fm.get("own_minutes", ""))
    except ValueError:
        seal_own = None
    if seal_own is None:
        errs.append(f"stamp-seal: seal own_minutes "
                    f"{fm.get('own_minutes')!r} missing/unparseable; "
                    f"own {own} min unverifiable")
    elif strict and abs(own - seal_own) > max(0.6, 0.3 * seal_own):
        errs.append(f"stamp-seal: report own {own} min vs seal "
                    f"own_minutes {seal_own}")
    elif not strict and own < seal_own / 3 - 0.6:
        errs.append(f"stamp-seal: report own {own} min is under a third "
                    f"of seal own_minutes {seal_own}")
    return errs


def resolve_instance(report_path, report_text, instances_dir=None):
    """Instance text for the picked id, searching the usual roots."""
    pm = PICKED.search(report_text or "")
    if not pm or pm.group(1) == "none":
        return None
    name = pm.group(1) + ".md"
    roots = []
    if instances_dir:
        roots.append(instances_dir)
    if report_path:
        # plans/hq/lane_wakeup/<lane>/x.md -> plans/job_instances/
        roots.append(os.path.join(os.path.dirname(os.path.abspath(report_path)),
                                  "..", "..", "..", "job_instances"))
    roots += ["plans/job_instances", "job_instances",
              os.path.expanduser("~/workspace/section-zero/polish/plans/job_instances")]
    for root in roots:
        path = os.path.normpath(os.path.join(root, name))
        if os.path.isfile(path):
            with open(path) as f:
                return f.read()
    return None


def selftest():
    # R15 verbatim stamps + seal (the planted failure, A-1206).
    r15_report = ("[WAKEUP · Context · STANDARD] 0330\n"
                  "picked: OPS-LANE-WAKEUP-ravi-R15 (OPS-LANE-WAKEUP@v15)\n"
                  "stamps: handoff-free; claimed 03:31 · submitted 03:35 · own 5 min · wall 5 min\n"
                  "checks: 2/2 exit 0\n")
    r15_seal = ("---\ninstance_id: OPS-LANE-WAKEUP-ravi-R15\nlifecycle: REJECTED\n"
                "claimed_at: '2026-12-19T08:31:34+00:00'\n"
                "done_at: '2026-12-19T08:33:12+00:00'\nown_minutes: 1.6\n---\n")
    good_report = r15_report.replace("submitted 03:35 · own 5", "submitted 03:33 · own 1.6")
    cases = [
        ("R15 mismatch refused", r15_report, r15_seal, True),
        ("matching stamps pass", good_report, r15_seal, False),
        ("integer-rounded own passes", good_report.replace("own 1.6", "own 2"), r15_seal, False),
        ("production submitted-before-seal refused",
         "picked: PDF-X-ravi-R1 (PDF-X@v1)\nstamps: handoff-free; claimed 03:31 · submitted 03:20 · own 5 min · wall 5 min\n", r15_seal, True),
        ("production wake stamps after seal pass",
         "picked: PDF-X-ravi-R1 (PDF-X@v1)\nstamps: handoff-free; claimed 03:31 · submitted 03:40 · own 9 min · wall 9 min\n", r15_seal, False),
        ("own inflated refused", good_report.replace("own 1.6", "own 4"), r15_seal, True),
        ("wall < own refused", good_report.replace("wall 5", "wall 0.5"), r15_seal, True),
        ("missing instance fails closed", good_report, None, True),
        ("missing seal fields fail closed", good_report, "---\nlifecycle: SUBMITTED\n---\n", True),
        ("CRITIQUE submitted-none passes", "picked: CRITIQUE X-1 pass 2\n"
         "stamps: handoff-free; claimed none · submitted none · own 5 min · wall 5 min\n", None, False),
        ("picked none passes", "picked: none — nothing claimable\n"
         "stamps: handoff-free; claimed none · submitted none · own 1 min · wall 1 min\n", None, False),
        ("picked none with times refused", "picked: none — x\n"
         "stamps: handoff-free; claimed 03:31 · submitted 03:33 · own 1 min · wall 1 min\n", None, True),
        ("BLOCKED submitted none passes", good_report.replace(
            "submitted 03:33", "submitted none (BLOCKED)"), r15_seal, False),
        ("no stamps line refused", "picked: X-1 (T@v1)\nchecks: 1/1 exit 0\n", r15_seal, True),
    ]
    fails = 0
    for name, rep, seal, want_err in cases:
        errs = check(rep, seal)
        ok = bool(errs) == want_err
        fails += not ok
        print(("PASS " if ok else "FAIL ") + name + (f" {errs}" if errs else ""))
    print(f"stamp_seal_gate selftest {len(cases)-fails}/{len(cases)}")
    return 1 if fails else 0


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--report")
    ap.add_argument("--instance")
    ap.add_argument("--instances-dir")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    if not a.report:
        ap.print_usage(sys.stderr)
        return 2
    with open(a.report) as f:
        report = f.read()
    if a.instance:
        with open(a.instance) as f:
            inst = f.read()
    else:
        inst = resolve_instance(a.report, report, a.instances_dir)
    errs = check(report, inst)
    for e in errs:
        print(e, file=sys.stderr)
    if not errs:
        print("stamp-seal OK: report stamps match the picked instance seal")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
