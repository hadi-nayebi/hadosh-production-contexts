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
"""
import argparse, datetime, fcntl, hashlib, json, os, re, sys

DEFAULT = os.path.expanduser(
    "~/workspace/goals/section-zero-polish-through-language-space/hidden_files/reports/HISTORY.jsonl")
TIERS = ("MINIMAL", "STANDARD", "FULL")

_TS = [
    r"\d{4}-\d{2}-\d{2}[T ]\d{1,2}:\d{2}(:\d{2})?(\.\d+)?(Z|[+-]\d{2}:?\d{2})?",
    r"\d{4}-\d{2}-\d{2}",
    r"\b\d{1,2}:\d{2}(:\d{2})?\b",
    r"\b\d{4}\b(?=\s*(EST|EDT|UTC))",
    r"\b(EST|EDT|UTC)\b",
    r"\b\d+(\.\d+)?\s*(s|sec|secs|min|mins|m|h)\b(\s*ago)?",
    r"[\w./-]*\d{8}-\d{4,6}[\w.-]*",  # timestamped file names
]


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
    rows = [r.strip() for r in re.split(r"[,\s]+", a.rows) if r.strip()]
    rec = {"at": a.at or now_ny(), "job": a.job, "lane": a.lane, "tier": a.tier,
           "output_count": a.output_count, "rows": rows, "body_sha256": body_sha(body),
           "blocker": a.blocker or "-"}
    append(a.history, rec)
    print(json.dumps(rec))
    return 0


if __name__ == "__main__":
    sys.exit(main())
