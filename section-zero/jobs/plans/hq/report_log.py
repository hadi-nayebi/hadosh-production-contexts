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

CITATION GATE (A-442, 2026-12-17: main cited r-notes older than the report
8x in one window -- a note written before the report cannot carry the
decision answering it, so the citation is false). A body citing
`noema: r-<N>` is checked against the report time (--report-at, else --at,
else the body-file mtime): the note's _alloc lock mtime (fallback note
mtime) must be >= report time. Stale or missing citations do not refuse
the log (the delivery already happened); they are flagged in the HISTORY
record as `citation_flags` and surfaced by repeat_warn.py. The compliant
path is hq/cite_noema.py: create the note after the report, paste the
exact `noema: r-<N>` line it prints.

REPEATED-WARNING GATE (C219, Hadi 2026-12-16 12:50: a warning that
repeats is a bug, traced to its source and fixed that turn). A report
declares warnings/fixes with `warning: <key> ...` / `fixed: <key> ...`
lines (hq/repeated_warning_check.py format). report_log maintains a
warnings log (default WARNINGS.log beside the history file;
--warnings-log / $REPORT_WARNINGS overrides) of those events, namespaced
per job. A report whose warning key was already warned for that job
since its last `fixed:` line -- or warned twice in the same report --
is REFUSED (exit 2, nothing logged): fix the source, then report
`fixed: <key> ...` instead of repeating the warning. Reports with no
warning/fixed lines are unaffected.

OWNERSHIP GATE (C423, Hadi 2026-12-16 21:46: no ownership lines; every
miss answered with root cause + structural fix landed). A body carrying
an ownership line ("that's on me", "my miss", "I failed to", ...) -- or
a first-person miss admission with no root-cause + fix markers -- is
REFUSED (exit 2, nothing logged) by core/jobs/ownership_scan.py, loaded
from ../core/jobs/. Quoting/prohibiting the phrase is exempt. If the
scan module is absent the gate warns and continues, so landing this file
alone cannot brick reporting; a hit never passes.

ASK GATE (C418, Hadi 2026-12-16 17:56 D49; A-1571 2026-12-19: deviation
top-10 DONE 0/10 two rounds, C418 closest to done -- contract + ledger ran
in manifesto/spec-gap/deviation/lanes, but dashboard had no ask block at
all and nothing refused a report that skipped it). Every main wakeup job
in JOB_TAGS must carry a `🔍 lens: <RESP> — <finding|clean>` line and
either a routed `🎯 A-<n> <KIND> · ...` ask line or an explicit
`🎯 asks: none` line. Missing either -> exit 2, nothing logged, so the
run adds the flaw->action lines before delivering, never after.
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


CITATION_RE = re.compile(r"noema:\s*r-(\d+)")
DEFAULT_INBOX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "inbox_ravi")


def _epoch(iso):
    try:
        dt = datetime.datetime.fromisoformat(str(iso).replace("Z", "+00:00"))
    except (ValueError, TypeError):
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=datetime.timezone.utc)
    return dt.timestamp()


ASK_JOBS = set(JOB_TAGS)
_LENS_RE = re.compile(r"^🔍 lens: (production|growth|communication|allocation|truth)\b", re.M)
_ASK_RE = re.compile(r"^🎯 (?:A-\d+ (?:MINT|WORKER|NOEMA|LANE|HADI)\b|asks: none\b)", re.M)


def ask_problem(job, body):
    """C418: main wakeup reports carry lens + routed ask (or explicit none)."""
    if job not in ASK_JOBS:
        return None
    if not _LENS_RE.search(body):
        return ("no '🔍 lens: <RESP> — <finding|clean>' line (C418 ask "
                "contract): run asks.py lens --job " + job + " --next, "
                "check that lens, and print the line")
    if not _ASK_RE.search(body):
        return ("no '🎯 A-<n> <KIND> · <what> · evidence · flaw: <RESP>' "
                "ask line and no explicit '🎯 asks: none' (C418): every "
                "flaw this run found becomes a routed ask via asks.py add, "
                "or the report states none")
    return None


def citation_flags(body, report_epoch, inbox=None):
    """[{note, reason, note_at, report_at, age_s}] for each cited r-note
    that is missing or predates the report (A-442). Fresh notes pass."""
    inbox = inbox or DEFAULT_INBOX
    flags, seen = [], set()
    for m in CITATION_RE.finditer(body or ""):
        n = m.group(1)
        if n in seen:
            continue
        seen.add(n)
        lock = os.path.join(inbox, "_alloc", f"r-{n}.lock")
        note = os.path.join(inbox, f"r-{n}.md")
        src = lock if os.path.exists(lock) else note
        if not os.path.exists(src):
            flags.append({"note": f"r-{n}", "reason": "missing",
                          "report_at": report_epoch})
            continue
        mt = os.path.getmtime(src)
        if report_epoch is not None and mt < report_epoch:
            flags.append({"note": f"r-{n}", "reason": "stale_citation",
                          "note_at": mt, "report_at": report_epoch,
                          "age_s": round(report_epoch - mt, 1)})
    return flags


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


def _detector():
    """Load the sibling repeated_warning_check module (C219 detector)."""
    import importlib.util
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "repeated_warning_check.py")
    spec = importlib.util.spec_from_file_location("repeated_warning_check", path)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def warning_events(job, body):
    """[(kind, namespaced_key)] declared by this report, in body order."""
    det = _detector()
    events = []
    for line in body.splitlines():
        ev = det.parse_line(line)
        if ev is None:  # one-line report: "[WAKEUP · X · T] warning: k ..."
            m = TAG_RE.match(line)
            if m:
                ev = det.parse_line(line[m.end():].strip())
        if ev:
            kind, key = ev
            events.append((kind, f"{job}:{key}"))
    return events


def repeated_warning_problem(job, body, warnings_path):
    """(problem, events, fh): check this report's warnings against the log.

    On success fh is the warnings log held under flock, positioned for
    append; the caller appends the events + history, then closes fh, so
    check-and-append is atomic against concurrent report_log runs.
    On refusal fh is None and nothing was written. A repeat only blocks
    when THIS report warns the repeated key; a pre-existing repeat in
    the log never blocks an unrelated report.
    """
    events = warning_events(job, body)
    if not events:
        return None, events, None
    det = _detector()
    os.makedirs(os.path.dirname(os.path.abspath(warnings_path)), exist_ok=True)
    fh = open(warnings_path, "a+", encoding="utf-8")
    fcntl.flock(fh, fcntl.LOCK_EX)
    fh.seek(0)
    prior = fh.read().splitlines()
    current = [f"{kind}: {key}" for kind, key in events]
    repeats = det.check_lines(prior + current)
    warned_now = {key for kind, key in events if kind == "warning"}
    blocking = sorted(k for k in repeats if k in warned_now)
    if blocking:
        fcntl.flock(fh, fcntl.LOCK_UN)
        fh.close()
        keys = ", ".join(k.split(":", 1)[1] for k in blocking)
        return (f"warning(s) {keys} already reported for {job} with no "
                f"intervening fix; a repeated warning is a bug (C219) -- "
                f"trace it to its source, fix it, and report "
                f"'fixed: <key> ...' instead of repeating the warning"), events, None
    return None, events, fh


def multitask_problem():
    """C443: refuse to log while any recurring wakeup body lacks the
    MULTITASKING block / streams line (wakeup_multitask_gate census).
    Fail-open only when the crons tree is absent (other machines)."""
    crons = os.environ.get("REPORT_CRONS_DIR") or os.path.expanduser(
        "~/workspace/goals/section-zero-polish-through-language-space/crons")
    if not os.path.isdir(crons):
        return None
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from wakeup_multitask_gate import census
    bad = [(f, m) for f, m in census(crons) if m]
    if bad:
        return "; ".join(f"{f} missing {', '.join(m)}" for f, m in bad)
    return None


def ownership_problem(body):
    """None if body has no C423 ownership line, else a refusal reason.

    Fail-open ONLY when the scan module itself is missing/unloadable
    (warned on stderr); a found hit always refuses.
    """
    import importlib.util
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "..", "core", "jobs", "ownership_scan.py")
    if not os.path.exists(path):
        print(f"report_log: OWNERSHIP GATE module absent ({path}); "
              f"report not scanned (C423)", file=sys.stderr)
        return None
    try:
        spec = importlib.util.spec_from_file_location("ownership_scan", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        hits = mod.scan_text(body, "<report>")
    except Exception as exc:
        print(f"report_log: OWNERSHIP GATE could not run ({exc}); "
              f"report not scanned (C423)", file=sys.stderr)
        return None
    if hits:
        return mod.format_hits(hits)
    return None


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
    ap.add_argument("--report-at", help="report/delivery time the citation must postdate (A-442); default --at, else body-file mtime")
    ap.add_argument("--inbox", default=os.environ.get("REPORT_INBOX", DEFAULT_INBOX))
    ap.add_argument("--warnings-log", default=os.environ.get("REPORT_WARNINGS"),
                    help="C219 warnings log (default WARNINGS.log beside --history)")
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
    problem = ask_problem(a.job, body)
    if problem:
        print(f"report_log: ASK GATE refused, nothing logged: {problem}. "
              f"Fix the report file and rerun; deliver it verbatim.", file=sys.stderr)
        return 2
    problem = multitask_problem()
    if problem:
        print(f"report_log: MULTITASK GATE refused, nothing logged (C443): "
              f"{problem}. Add the MULTITASKING block + streams line to "
              f"that wakeup body (hidden_files/wakeup/MULTITASKING.md).",
              file=sys.stderr)
        return 2
    problem = ownership_problem(body)
    if problem:
        print(f"report_log: OWNERSHIP GATE refused, nothing logged (C423):\n"
              f"{problem}\nReplace each ownership line with the root cause "
              f"found from evidence and the structural fix landed.", file=sys.stderr)
        return 2
    warnings_path = os.path.expanduser(a.warnings_log) if a.warnings_log else os.path.join(
        os.path.dirname(os.path.abspath(os.path.expanduser(a.history))), "WARNINGS.log")
    try:
        problem, warn_events, warn_fh = repeated_warning_problem(
            a.job, body, warnings_path)
    except (ImportError, OSError) as exc:
        print(f"report_log: REPEATED-WARNING GATE could not run ({exc}); "
              f"nothing logged", file=sys.stderr)
        return 2
    if problem:
        print(f"report_log: REPEATED-WARNING GATE refused, nothing logged: "
              f"{problem}.", file=sys.stderr)
        return 2
    rows = [r.strip() for r in re.split(r"[,\s]+", a.rows) if r.strip()]
    form = next((w for w in FORM_WORDS if body.startswith(f"[{w} · ")), "bare")
    rec = {"at": a.at or now_ny(), "job": a.job, "lane": a.lane, "tier": a.tier,
           "form": form,
           "output_count": a.output_count, "rows": rows, "body_sha256": body_sha(body),
           "blocker": a.blocker or "-"}
    report_epoch = _epoch(a.report_at or a.at)
    if report_epoch is None and a.body_file:
        report_epoch = os.path.getmtime(os.path.expanduser(a.body_file))
    flags = citation_flags(body, report_epoch, a.inbox)
    if flags:
        rec["citation_flags"] = flags
        for f in flags:
            print(f"report_log: CITATION FLAG {f['note']} {f['reason']}"
                  + (f" ({f['age_s']}s before report)" if "age_s" in f else "")
                  + "; create the note after the report via hq/cite_noema.py "
                    "and cite the line it prints", file=sys.stderr)
    if warn_events:
        rec["warnings"] = [k.split(":", 1)[1] for kind, k in warn_events
                           if kind == "warning"]
        rec["fixed"] = [k.split(":", 1)[1] for kind, k in warn_events
                        if kind == "fixed"]
    try:
        if warn_fh is not None:
            warn_fh.seek(0, os.SEEK_END)
            for kind, key in warn_events:
                warn_fh.write(f"{kind}: {key}\n")
            warn_fh.flush()
        append(a.history, rec)
    finally:
        if warn_fh is not None:
            fcntl.flock(warn_fh, fcntl.LOCK_UN)
            warn_fh.close()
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
          "— audit (Noema/Ravi) —\nr-1930 A-368 c7a3db770 lane_wake.py exit 5\n"
          "🔍 lens: truth — clean\n🎯 A-1 WORKER · fix x · evidence y · flaw: truth\n")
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
    assert run("sz-spec-gap-audit", "MINIMAL", "[TLDR · SPEC-GAP · MINIMAL] deviation 238\n🔍 lens: truth — clean\n🎯 asks: none")[:2] == (0, True)
    assert run("sz-noema-liaison", "MINIMAL", "[TLDR · LIAISON · MINIMAL] Noema: 0 unanswered\n🔍 lens: communication — clean\n🎯 asks: none")[:2] == (0, True)
    assert run("sz-deviation-top10", "STANDARD", "[TLDR · DEVIATION · STANDARD] deviation 238\n🔍 lens: growth — clean\n🎯 asks: none")[:2] == (0, True)
    # wrong shapes refuse: no job name, tier mismatch, tag not first, wrong name
    assert run("sz-tldr-5min", "STANDARD", "[TLDR · STANDARD] links...")[0] == 2
    assert run("sz-tldr-5min", "FULL", "[TLDR · SPRINT · STANDARD] x")[0] == 2
    assert run("sz-tldr-5min", "STANDARD", "🟢 [TLDR · SPRINT · STANDARD] x")[0] == 2
    assert run("sz-spec-gap-audit", "STANDARD", "[TLDR · SPRINT · STANDARD] x")[0] == 2
    assert run("sz-noema-liaison", "STANDARD", "[TLDR · LIAISON · MINIMAL] x")[0] == 2
    assert run("sz-noema-liaison", "MINIMAL", "[LIAISON · MINIMAL] x")[0] == 2  # TLDR form required since 14:12
    # --fix repairs a tagless body-file in place, then logs; wrong tag not guessed
    rc, logged, fixed = run("sz-spec-gap-audit", "STANDARD",
                            "deviation 238 (unchanged)\n🔍 lens: truth — clean\n🎯 asks: none", fix=True)
    assert (rc, logged) == (0, True) and fixed.startswith("[WAKEUP · SPEC-GAP · STANDARD]\ndeviation"), fixed
    assert run("sz-tldr-5min", "STANDARD", "[TLDR · STANDARD] x", fix=True)[0] == 2
    rc, logged, fixed = run("sz-deviation-top10", "MINIMAL", "deviation 238\n🔍 lens: growth — clean\n🎯 asks: none", fix=True)
    assert (rc, logged) == (0, True) and fixed.startswith("[WAKEUP · DEVIATION · MINIMAL]\ndeviation"), fixed
    # unknown job: generic tag at position 0 passes, summary refuses
    assert run("sz-new-job", "FULL", "[TLDR · NEWJOB · FULL] x")[:2] == (0, True)
    assert run("sz-new-job", "FULL", "New job completed. [TLDR · NEWJOB · FULL]")[0] == 2
    # C423 ownership gate: ownership line refuses, root-cause+fix passes
    assert run("sz-spec-gap-audit", "STANDARD",
               "[WAKEUP · SPEC-GAP · STANDARD] deviation 3. That's on me.")[0] == 2
    assert run("sz-spec-gap-audit", "STANDARD",
               "[WAKEUP · SPEC-GAP · STANDARD] deviation 3. Queue stalled: "
               "root cause picker cap; fix landed abc123.\n🔍 lens: truth — clean\n🎯 asks: none")[0] == 0
    # WAKEUP cutover (Hadi 22:19-22:22): new form passes, legacy still passes, WAKE (no UP) refuses
    assert run("sz-tldr-5min", "STANDARD", "[WAKEUP · SPRINT · STANDARD]" + OK)[:2] == (0, True)
    assert run("sz-noema-liaison", "MINIMAL", "[WAKEUP · LIAISON · MINIMAL] x\n🔍 lens: communication — clean\n🎯 asks: none")[:2] == (0, True)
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
    assert run("sz-spec-gap-audit", "STANDARD", "[WAKEUP · SPEC-GAP · STANDARD] r-1930 c7a3db770\n🔍 lens: truth — clean\n🎯 asks: none")[:2] == (0, True)  # other jobs unaffected
    # A-442 citation gate: old note flagged in HISTORY, fresh note passes,
    # missing note flagged; flagging never refuses the log itself.
    import time as _time
    def run_cite(body, note_age_s, report_age_s=0):
        with tempfile.TemporaryDirectory() as td:
            hist, bf = os.path.join(td, "H.jsonl"), os.path.join(td, "r.txt")
            inbox = os.path.join(td, "inbox_ravi")
            os.makedirs(os.path.join(inbox, "_alloc"))
            now = _time.time()
            if note_age_s is not None:
                lock = os.path.join(inbox, "_alloc", "r-7.lock")
                open(lock, "w").write("r-7\n")
                open(os.path.join(inbox, "r-7.md"), "w").write("# r-7\n")
                os.utime(lock, (now - note_age_s, now - note_age_s))
            open(bf, "w").write(body)
            at = datetime.datetime.fromtimestamp(
                now - report_age_s, datetime.timezone.utc).isoformat()
            import io, contextlib
            with contextlib.redirect_stdout(io.StringIO()), \
                    contextlib.redirect_stderr(io.StringIO()):
                rc = main(["--job", "sz-noema-liaison", "--lane", "X",
                           "--tier", "MINIMAL", "--body-file", bf,
                           "--history", hist, "--at", at, "--inbox", inbox])
            return rc, json.loads(open(hist).read())
    B = "[WAKEUP · LIAISON · MINIMAL] [RAVI → LIAISON] found: x did: y noema: r-7\n🔍 lens: communication — clean\n🎯 asks: none"
    rc, rec = run_cite(B, note_age_s=3600)            # note 1h before report
    assert rc == 0 and rec["citation_flags"][0]["reason"] == "stale_citation" \
        and rec["citation_flags"][0]["note"] == "r-7", rec
    rc, rec = run_cite(B, note_age_s=0, report_age_s=60)  # note after report
    assert rc == 0 and "citation_flags" not in rec, rec
    rc, rec = run_cite(B, note_age_s=None)            # cited note does not exist
    assert rc == 0 and rec["citation_flags"][0]["reason"] == "missing", rec
    rc, rec = run_cite("[WAKEUP · LIAISON · MINIMAL] no citation\n🔍 lens: communication — clean\n🎯 asks: none", note_age_s=3600)
    assert rc == 0 and "citation_flags" not in rec, rec
    # C219 REPEATED-WARNING GATE: first warning logs, the same warning
    # again (no intervening fix) refuses and logs nothing, `fixed:`
    # clears it, a fresh warning then passes; twice in one report
    # refuses; the same key under another job is a different warning.
    def run_seq(steps):
        with tempfile.TemporaryDirectory() as td:
            hist, bf = os.path.join(td, "H.jsonl"), os.path.join(td, "r.txt")
            out = []
            for job, body in steps:
                open(bf, "w").write(body)
                import io, contextlib
                with contextlib.redirect_stdout(io.StringIO()), \
                        contextlib.redirect_stderr(io.StringIO()):
                    rc = main(["--job", job, "--lane", "X", "--tier", "MINIMAL",
                               "--body-file", bf, "--history", hist])
                logged = len(open(hist).read().splitlines()) \
                    if os.path.exists(hist) else 0
                out.append((rc, logged))
            return out
    D = "[WAKEUP · DEVIATION · MINIMAL]\n🔍 lens: growth — clean\n🎯 asks: none\n"
    assert run_seq([("sz-deviation-top10", D + "\nwarning: noema-stale stale"),
                    ("sz-deviation-top10", D + "\nwarning: noema-stale still stale")]) \
        == [(0, 1), (2, 1)]                                     # repeat refuses, nothing logged
    assert run_seq([("sz-deviation-top10", D + "\nwarning: noema-stale stale"),
                    ("sz-deviation-top10", D + "\nfixed: noema-stale traced and repaired"),
                    ("sz-deviation-top10", D + "\nwarning: noema-stale fresh once")]) \
        == [(0, 1), (0, 2), (0, 3)]                             # fix clears, fresh warning passes
    assert run_seq([("sz-deviation-top10",
                     D + "\nwarning: k a\nwarning: k b")]) == [(2, 0)]  # twice in one report
    assert run_seq([("sz-deviation-top10", D + "\nwarning: k a"),
                    ("sz-noema-liaison",
                     "[WAKEUP · LIAISON · MINIMAL]\n🔍 lens: communication — clean\n🎯 asks: none\nwarning: k a")]) \
        == [(0, 1), (0, 2)]                                     # namespaced per job
    assert run_seq([("sz-deviation-top10", D + "\nwarning: k a"),
                    ("sz-deviation-top10", D + "\nno warning here")]) \
        == [(0, 1), (0, 2)]                                     # unrelated report unaffected
    assert run_seq([("sz-deviation-top10", "warning: k a no tag")]) \
        == [(2, 0)]                                             # prefix gate still first
    assert run_seq([("sz-deviation-top10", D + "warning: k a"),
                    ("sz-deviation-top10", D + "warning: k again")]) \
        == [(0, 1), (2, 1)]                                     # warning on the tag line counts
    # C418 ASK GATE: no lens refuses, lens without ask/none refuses,
    # lens + explicit none passes, lens + routed ask passes, unknown job exempt
    assert run("sz-dashboard-30min", "STANDARD",
               "[WAKEUP · DASHBOARD · STANDARD] whole video 41%")[:2] == (2, False)
    assert run("sz-dashboard-30min", "STANDARD",
               "[WAKEUP · DASHBOARD · STANDARD] x\n🔍 lens: allocation — workers 14<29")[:2] == (2, False)
    assert run("sz-dashboard-30min", "STANDARD",
               "[WAKEUP · DASHBOARD · STANDARD] x\n🔍 lens: allocation — clean\n🎯 asks: none")[:2] == (0, True)
    assert run("sz-dashboard-30min", "STANDARD",
               "[WAKEUP · DASHBOARD · STANDARD] x\n🔍 lens: allocation — workers 14<29\n🎯 A-9 WORKER · relaunch weakest layer · evidence census · flaw: allocation")[:2] == (0, True)
    assert run("sz-dashboard-30min", "STANDARD",
               "[WAKEUP · DASHBOARD · STANDARD] x\n🔍 lens: bogus — clean\n🎯 asks: none")[0] == 2
    # C443 MULTITASK GATE: a recurring wakeup body without the block
    # refuses logging; compliant bodies pass (planted crons dirs)
    with tempfile.TemporaryDirectory() as td:
        os.makedirs(os.path.join(td, "minutely"))
        body_ok = ("MULTITASKING (Hadi 2026-12-17 16:34: x)\n"
                   "streams: 1 mint · 2 approve · 3 pickup · 4 review · "
                   "5 xrev · 6 stars · 7 landing\n")
        open(os.path.join(td, "minutely", "bad__interval@5m.md"), "w").write("no block\n")
        os.environ["REPORT_CRONS_DIR"] = td
        try:
            assert run("sz-dashboard-30min", "STANDARD",
                       "[WAKEUP · DASHBOARD · STANDARD] x\n🔍 lens: truth — clean\n🎯 asks: none")[:2] == (2, False)
            open(os.path.join(td, "minutely", "bad__interval@5m.md"), "w").write(body_ok)
            assert run("sz-dashboard-30min", "STANDARD",
                       "[WAKEUP · DASHBOARD · STANDARD] x\n🔍 lens: truth — clean\n🎯 asks: none")[:2] == (0, True)
        finally:
            del os.environ["REPORT_CRONS_DIR"]
    print("report_log selftest 57/57 OK")
    return 0


if __name__ == "__main__":
    sys.exit(selftest() if sys.argv[1:] == ["--selftest"] else main())
