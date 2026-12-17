#!/usr/bin/env python3
"""report_log.py -- append one report-history line (generic, any video/team).

Hadi 2026-12-14 19:27: every scheduled job always reports, with a tier
(MINIMAL / STANDARD / FULL), and leaves a history line so minimal or
repeating runs can be detected later (report_watch.py reads it).

Usage (last step of every run):
  python3 report_log.py --job <cron id> --lane <Lane> --tier MINIMAL|STANDARD|FULL \
      --output-count <N film/system changes this run> [--rows 123,456] \
      [--blocker "<short or ->"] (--body-file <report.txt> | --body "<report text>" | stdin)

Writes to $REPORT_HISTORY or the default goal path below, under flock.
body_sha256 = sha256 of the report text with dates/times/durations stripped,
so the same report on another run hashes the same (repeat detection).

PREFIX GATE (Hadi 2026-12-16 14:12/14:15; sprint 14:26 + 14:34 and spec-gap
14:36 all delivered without their tag): the report body must START with the
job's tag as its very first characters -- `[TLDR · <NAME> · <TIER>]`, or
`[<NAME> · <TIER>]` for the main-chat jobs whose bodies use that form -- and
the tag tier must equal --tier. No tag / tag not first / wrong name or tier
-> exit 2, nothing appended, so the run fixes the report BEFORE delivering
it (the delivered message must be this body verbatim, not a summary of it).
`--fix` repairs a body-file that has no leading tag by prepending the exact
expected tag (tier from --tier, name from JOB_TAGS); a present-but-wrong tag
still refuses, because which of name/tier is wrong is the run's call.
`--selftest` runs the planted cases.
"""
import argparse, datetime, fcntl, hashlib, json, os, re, sys

DEFAULT = os.path.expanduser(
    "~/workspace/goals/section-zero-polish-through-language-space/hidden_files/reports/HISTORY.jsonl")
TIERS = ("MINIMAL", "STANDARD", "FULL")

# job -> (tag name, TLDR-form required). Since Hadi 2026-12-16 14:12/14:15
# every main-report cron body requires `[TLDR · <NAME> · TIER]` as its very
# first characters (verified in the saved bodies 2026-12-16 ~14:55: sprint,
# spec-gap, liaison, dashboard, manifesto, deviation all say so), so the
# gate requires that exact form for all six and --fix prepends it.
# Unknown jobs: any `[TLDR · <NAME> · TIER]` / `[<NAME> · TIER]` at
# position 0 with tier match.
JOB_TAGS = {
    "sz-tldr-5min": ("SPRINT", True),
    "sz-spec-gap-audit": ("SPEC-GAP", True),
    "sz-noema-liaison": ("LIAISON", True),
    "sz-manifesto-hourly": ("MANIFESTO", True),
    "sz-dashboard-30min": ("DASHBOARD", True),
    "sz-deviation-top10": ("DEVIATION", True),
}
# WAKEUP rename (Hadi 2026-12-16 22:19-22:22): TLDR jobs are now wakeup jobs.
# Cutover: the gate accepts BOTH `[WAKEUP · X · T]` and legacy `[TLDR · X · T]`
# until both sides have switched and one clean WAKEUP round lands; --fix
# prepends the new WAKEUP form. Tightening (refuse TLDR) is a later step.
# D61 evidence (objquest121): every history record carries `form`
# (WAKEUP/TLDR/bare) so "one clean WAKEUP round, zero legacy both
# sides" is measurable from HISTORY.jsonl; without it a legacy TLDR
# report was indistinguishable from a WAKEUP one except by body sha.
FORM_WORDS = ("WAKEUP", "TLDR")
TAG_RE = re.compile(r"^\[(?:(?:WAKEUP|TLDR) · )?([A-Z][A-Z0-9-]*) · (MINIMAL|STANDARD|FULL)\]")


def expected_tag(job, tier):
    name, tldr = JOB_TAGS.get(job, (None, True))
    if name is None:
        return f"[WAKEUP · <NAME> · {tier}]"
    return f"[WAKEUP · {name} · {tier}]" if tldr else f"[{name} · {tier}]"


def prefix_problem(job, tier, body):
    """None if body starts with the job's exact tag, else a one-line reason."""
    m = TAG_RE.match(body)
    if not m:
        return f"report does not start with {expected_tag(job, tier)}"
    name, tag_tier = m.group(1), m.group(2)
    want_name, tldr_required = JOB_TAGS.get(job, (None, False))
    if tldr_required and not body.startswith(tuple(f"[{w} · " for w in FORM_WORDS)):
        return f"report tag {m.group(0)} lacks the WAKEUP form {expected_tag(job, tier)}"
    if want_name and name != want_name:
        return f"report tag name {name} != {want_name} for {job} (want {expected_tag(job, tier)})"
    if tag_tier != tier:
        return f"report tag tier {tag_tier} != --tier {tier}"
    # D61 both-prefix plant (n-2386/n-2388): a second tag immediately
    # after the first (either form, either order) is a malformed
    # cutover report, not two valid prefixes. Only the head is bound:
    # a tag quoted later in the body stays legal.
    rest = body[m.end():].lstrip(" \t\r\n")
    m2 = TAG_RE.match(rest)
    if m2:
        return (f"report carries two prefixes {m.group(0)} then "
                f"{m2.group(0)}; deliver exactly one WAKEUP tag")
    return None

_TS = [
    r"\d{4}-\d{2}-\d{2}[T ]\d{1,2}:\d{2}(:\d{2})?(\.\d+)?(Z|[+-]\d{2}:?\d{2})?",
    r"\d{4}-\d{2}-\d{2}",
    r"\b\d{1,2}:\d{2}(:\d{2})?\b",
    r"\b\d{4}\b(?=\s*(EST|EDT|UTC))",
    r"\b(EST|EDT|UTC)\b",
    r"\b\d+(\.\d+)?\s*(s|sec|secs|min|mins|m|h)\b(\s*ago)?",
    r"[\w./-]*\d{8}-\d{4,6}[\w.-]*",  # timestamped file names
]


# SPRINT SHAPE GATE (Hadi 2026-12-17 14:04 on the 13:58 sprint report: "is
# this any useful form of report?"). The part Hadi reads, everything above the
# audit marker, must lead with his live demand recounted by demand_stat.py,
# name one blocker with what the run did, stay short, and carry no internal
# ids or promises. Ids and bookkeeping live below the marker.
SHAPE_JOBS = {"sz-tldr-5min"}
AUDIT_MARK = "— audit"
_ID_RE = re.compile(
    r"\b[rnAD]-\d{2,}\b|\bC\d{3}\b|\b(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}\b"
    r"|\bexit \d+|\w\.py\b|\b[A-Z0-9]+(?:-[A-Z0-9]+)*-(?:ravi|noema)-(?:R|REG|CAL)\d+")
_PROMISE_RE = re.compile(r"\b(starts? now|will (start|land|run|be)|next wake|going to|about to)\b", re.I)


def shape_problem(job, body):
    if job not in SHAPE_JOBS:
        return None
    lines = body.splitlines()
    try:
        cut = next(i for i, l in enumerate(lines) if l.strip().startswith(AUDIT_MARK))
    except StopIteration:
        return f"no '{AUDIT_MARK}' line: ids and bookkeeping go below it, Hadi's lines above"
    head = [l for l in lines[1:cut] if l.strip() and "](http" not in l]
    if not head or not head[0].lstrip().startswith("🎯 ") or "minted" not in head[0]:
        return "first line after the links must be the 🎯 demand line pasted from demand_stat.py"
    if not any("Ravi" in l for l in head[:4]) or not any("Noema" in l for l in head[:4]):
        return "demand block must show Ravi and Noema separately (paste demand_stat.py output)"
    if not any(l.lstrip().startswith("🚧 Blocker:") and "Did:" in l for l in head):
        return "missing '🚧 Blocker: <one thing> · Did: <result>' line"
    if len(head) > 9:
        return f"{len(head)} lines above the audit marker, max 9 (4 demand + blocker + 3 + 1 spare)"
    for l in head:
        m = _ID_RE.search(l)
        if m:
            return f"internal id '{m.group(0)}' above the audit marker; move it below '{AUDIT_MARK}'"
        m = _PROMISE_RE.search(l)
        if m:
            return f"promise '{m.group(0)}' reported as a result; report what happened"
    return None


def normalise(text):
    t = text
    for p in _TS:
        t = re.sub(p, "<T>", t)
    return re.sub(r"\s+", " ", t).strip()


def body_sha(text):
    return hashlib.sha256(normalise(text).encode()).hexdigest()


def now_ny():
    try:
        from zoneinfo import ZoneInfo
        return datetime.datetime.now(ZoneInfo("America/New_York")).isoformat(timespec="seconds")
    except Exception:
        return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def append(path, rec):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        f.flush()
        fcntl.flock(f, fcntl.LOCK_UN)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--job", required=True)
    ap.add_argument("--lane", required=True)
    ap.add_argument("--tier", required=True, type=str.upper, choices=TIERS)
    ap.add_argument("--output-count", type=int, default=0)
    ap.add_argument("--rows", default="")
    ap.add_argument("--blocker", default="-")
    ap.add_argument("--body")
    ap.add_argument("--body-file")
    ap.add_argument("--history", default=os.environ.get("REPORT_HISTORY", DEFAULT))
    ap.add_argument("--at")
    ap.add_argument("--fix", action="store_true",
                    help="prepend the expected tag to a tagless --body-file, then log")
    a = ap.parse_args(argv)
    if a.body is not None:
        body = a.body
    elif a.body_file:
        body = open(os.path.expanduser(a.body_file)).read()
    else:
        body = "" if sys.stdin.isatty() else sys.stdin.read()
    if not body.strip():
        print("report_log: empty report body refused (every run reports)", file=sys.stderr)
        return 2
    problem = prefix_problem(a.job, a.tier, body)
    if problem:
        # --fix only repairs a MISSING tag on a body-file (name/tier known
        # from JOB_TAGS/--tier); a wrong tag is refused, never guessed.
        if a.fix and a.body_file and a.job in JOB_TAGS and not TAG_RE.match(body.lstrip()):
            body = expected_tag(a.job, a.tier) + "\n" + body.lstrip()
            with open(os.path.expanduser(a.body_file), "w") as f:
                f.write(body)
            print(f"report_log: --fix prepended {expected_tag(a.job, a.tier)} to "
                  f"{a.body_file}; deliver that file verbatim", file=sys.stderr)
            problem = prefix_problem(a.job, a.tier, body)
        if problem:
            print(f"report_log: PREFIX GATE refused, nothing logged: {problem}. "
                  f"First characters must be exactly {expected_tag(a.job, a.tier)}; "
                  f"fix the report (or rerun with --fix on the body-file) and "
                  f"deliver the body verbatim, not a summary.", file=sys.stderr)
            return 2
    problem = shape_problem(a.job, body)
    if problem:
        print(f"report_log: SHAPE GATE refused, nothing logged: {problem}. "
              f"Fix the report file and rerun; deliver it verbatim.", file=sys.stderr)
        return 2
    rows = [r.strip() for r in re.split(r"[,\s]+", a.rows) if r.strip()]
    form = next((w for w in FORM_WORDS if body.startswith(f"[{w} · ")), "bare")
    rec = {"at": a.at or now_ny(), "job": a.job, "lane": a.lane, "tier": a.tier,
           "form": form,
           "output_count": a.output_count, "rows": rows, "body_sha256": body_sha(body),
           "blocker": a.blocker or "-"}
    append(a.history, rec)
    print(json.dumps(rec))
    return 0


def selftest():
    import tempfile
    cases = []  # (label, argv-extra, body, want_exit)
    OK = ("\n[Scene JSON](https://x) · [Live video](https://y)\n"
          "🎯 100 PDF jobs: 166/100 minted (83 pairs + 0 one-sided)\n"
          "   Ravi  83 minted · 61 approved · 61 ready to pick · 0 running\n"
          "   Noema 83 minted · 65 approved · 60 ready to pick · 1 running\n"
          "   ⭐ stars 37 · graduated 7/101\n"
          "🚧 Blocker: 121 jobs ready, 1 running: lanes are not picking · Did: restarted the Context lane, it claimed 2\n"
          "— audit (Noema/Ravi) —\nr-1930 A-368 c7a3db770 lane_wake.py exit 5\n")
    def run(job, tier, body, fix=False):
        with tempfile.TemporaryDirectory() as td:
            hist, bf = os.path.join(td, "H.jsonl"), os.path.join(td, "r.txt")
            open(bf, "w").write(body)
            argv = ["--job", job, "--lane", "X", "--tier", tier,
                    "--body-file", bf, "--history", hist] + (["--fix"] if fix else [])
            import io, contextlib
            with contextlib.redirect_stdout(io.StringIO()), \
                    contextlib.redirect_stderr(io.StringIO()):
                rc = main(argv)
            logged = os.path.exists(hist) and bool(open(hist).read().strip())
            return rc, logged, open(bf).read()
    # the three real failures, verbatim openings (2026-12-16)
    assert run("sz-tldr-5min", "STANDARD", "Sprint 14:26 completed. Shared Hadi...")[:2] == (2, False)
    assert run("sz-tldr-5min", "STANDARD", "Hadi msgs since last run all shared...")[:2] == (2, False)
    assert run("sz-spec-gap-audit", "STANDARD", "Spec-gap audit 14:36 run completed. Deviation: 238")[:2] == (2, False)
    # correct tags pass and log
    assert run("sz-tldr-5min", "STANDARD", "[TLDR · SPRINT · STANDARD]" + OK)[:2] == (0, True)
    assert run("sz-spec-gap-audit", "MINIMAL", "[TLDR · SPEC-GAP · MINIMAL] deviation 238")[:2] == (0, True)
    assert run("sz-noema-liaison", "MINIMAL", "[TLDR · LIAISON · MINIMAL] Noema: 0 unanswered")[:2] == (0, True)
    assert run("sz-deviation-top10", "STANDARD", "[TLDR · DEVIATION · STANDARD] deviation 238")[:2] == (0, True)
    # wrong shapes refuse: no job name, tier mismatch, tag not first, wrong name
    assert run("sz-tldr-5min", "STANDARD", "[TLDR · STANDARD] links...")[0] == 2
    assert run("sz-tldr-5min", "FULL", "[TLDR · SPRINT · STANDARD] x")[0] == 2
    assert run("sz-tldr-5min", "STANDARD", "🟢 [TLDR · SPRINT · STANDARD] x")[0] == 2
    assert run("sz-spec-gap-audit", "STANDARD", "[TLDR · SPRINT · STANDARD] x")[0] == 2
    assert run("sz-noema-liaison", "STANDARD", "[TLDR · LIAISON · MINIMAL] x")[0] == 2
    assert run("sz-noema-liaison", "MINIMAL", "[LIAISON · MINIMAL] x")[0] == 2  # TLDR form required since 14:12
    # --fix repairs a tagless body-file in place, then logs; wrong tag not guessed
    rc, logged, fixed = run("sz-spec-gap-audit", "STANDARD",
                            "deviation 238 (unchanged)", fix=True)
    assert (rc, logged) == (0, True) and fixed.startswith("[WAKEUP · SPEC-GAP · STANDARD]\ndeviation"), fixed
    assert run("sz-tldr-5min", "STANDARD", "[TLDR · STANDARD] x", fix=True)[0] == 2
    rc, logged, fixed = run("sz-deviation-top10", "MINIMAL", "deviation 238", fix=True)
    assert (rc, logged) == (0, True) and fixed.startswith("[WAKEUP · DEVIATION · MINIMAL]\ndeviation"), fixed
    # unknown job: generic tag at position 0 passes, summary refuses
    assert run("sz-new-job", "FULL", "[TLDR · NEWJOB · FULL] x")[:2] == (0, True)
    assert run("sz-new-job", "FULL", "New job completed. [TLDR · NEWJOB · FULL]")[0] == 2
    # WAKEUP cutover (Hadi 22:19-22:22): new form passes, legacy still passes, WAKE (no UP) refuses
    assert run("sz-tldr-5min", "STANDARD", "[WAKEUP · SPRINT · STANDARD]" + OK)[:2] == (0, True)
    assert run("sz-noema-liaison", "MINIMAL", "[WAKEUP · LIAISON · MINIMAL] x")[:2] == (0, True)
    assert run("sz-tldr-5min", "STANDARD", "[WAKE · SPRINT · STANDARD] x")[0] == 2
    assert run("sz-tldr-5min", "FULL", "[WAKEUP · SPRINT · STANDARD] x")[0] == 2
    # D61 both-prefix: WAKEUP+TLDR, TLDR+WAKEUP and doubled WAKEUP refuse
    assert run("sz-tldr-5min", "STANDARD",
               "[WAKEUP · SPRINT · STANDARD]\n[TLDR · SPRINT · STANDARD] x")[0] == 2
    assert run("sz-tldr-5min", "STANDARD",
               "[TLDR · SPRINT · STANDARD]\n[WAKEUP · SPRINT · STANDARD] x")[0] == 2
    assert run("sz-tldr-5min", "STANDARD",
               "[WAKEUP · SPRINT · STANDARD] [WAKEUP · SPRINT · STANDARD] x")[0] == 2
    # D61 form evidence: history records which prefix form was delivered
    def run_form(job, tier, body):
        with tempfile.TemporaryDirectory() as td:
            hist, bf = os.path.join(td, "H.jsonl"), os.path.join(td, "r.txt")
            open(bf, "w").write(body)
            import io, contextlib
            with contextlib.redirect_stdout(io.StringIO()), \
                    contextlib.redirect_stderr(io.StringIO()):
                rc = main(["--job", job, "--lane", "X", "--tier", tier,
                           "--body-file", bf, "--history", hist])
            return rc, json.loads(open(hist).read())["form"]
    assert run_form("sz-tldr-5min", "STANDARD",
                    "[WAKEUP · SPRINT · STANDARD]" + OK) == (0, "WAKEUP")
    assert run_form("sz-tldr-5min", "STANDARD",
                    "[TLDR · SPRINT · STANDARD]" + OK) == (0, "TLDR")
    assert run_form("sz-new-job", "FULL",
                    "[NEWJOB · FULL] x") == (0, "bare")
    # SPRINT SHAPE GATE (Hadi 14:04): the 13:58 report verbatim shape refuses
    W = "[WAKEUP · SPRINT · STANDARD]"
    old = (W + "\n[Scene JSON](https://x)\n📈 prod 0/h · tests 1/h\n⭐ 104 CLAIMABLE pairs in fresh git head c7a3db770 — star farming starts now\n")
    assert run("sz-tldr-5min", "STANDARD", old)[:2] == (2, False)                     # no audit marker
    assert run("sz-tldr-5min", "STANDARD", old + "— audit —\n")[0] == 2                # no demand line first
    assert run("sz-tldr-5min", "STANDARD", W + OK.replace("🚧 Blocker", "Blocker"))[0] == 2   # no blocker line
    assert run("sz-tldr-5min", "STANDARD", W + OK.replace("restarted", "r-1930 restarted"))[0] == 2  # note id above marker
    assert run("sz-tldr-5min", "STANDARD", W + OK.replace("restarted", "c7a3db770 restarted"))[0] == 2  # sha above marker
    assert run("sz-tldr-5min", "STANDARD", W + OK.replace("restarted", "PDF-LEGIBILITY-U8-ravi-R16 restarted"))[0] == 2  # instance id
    assert run("sz-tldr-5min", "STANDARD", W + OK.replace("restarted the Context lane, it claimed 2", "star farming starts now"))[0] == 2  # promise
    assert run("sz-tldr-5min", "STANDARD", W + OK.replace("   Noema 83 minted · 65 approved · 60 ready to pick · 1 running\n", ""))[0] == 2  # one side only
    assert run("sz-tldr-5min", "STANDARD", W + OK.replace("— audit", "✅ a\n✅ b\n✅ c\n✅ d\n✅ e\n— audit"))[0] == 2  # too long
    assert run("sz-tldr-5min", "STANDARD", W + OK)[:2] == (0, True)                    # ids below marker fine
    assert run("sz-spec-gap-audit", "STANDARD", "[WAKEUP · SPEC-GAP · STANDARD] r-1930 c7a3db770")[:2] == (0, True)  # other jobs unaffected
    print("report_log selftest 39/39 OK")
    return 0


if __name__ == "__main__":
    sys.exit(selftest() if sys.argv[1:] == ["--selftest"] else main())
