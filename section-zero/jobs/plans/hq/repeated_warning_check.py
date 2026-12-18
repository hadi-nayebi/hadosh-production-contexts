#!/usr/bin/env python3
"""Repeated-warning detector (C219: a warning that repeats is a bug).

Reads a warning log and fails if any warning key is seen >= 2 times
without an intervening fix for that same key. A ``fixed: <key>`` line
clears that key's count (and any repeat of it), so a later single
occurrence starts a fresh segment.

Log format (one event per line; other lines are ignored):

  Text:
    warning: <key> [free-text message]
    fixed:   <key> [free-text message]
    (``warn:`` is accepted as an alias for ``warning:``; the prefix is
    case-insensitive; <key> is the first whitespace-separated token.)

  JSONL (a line that is a JSON object), either form:
    {"warning": "<key>", ...}        {"fixed": "<key>", ...}
    {"event": "warning", "key": "<key>", ...}
    {"event": "fixed",   "key": "<key>", ...}
    (``type`` / ``kind`` are accepted in place of ``event``.)

Usage:
  python3 repeated_warning_check.py [LOG ...]   # no LOG, or '-', = stdin
  python3 repeated_warning_check.py --selftest

Exit codes: 0 = no repeated warning, 1 = repeated warning(s) listed,
2 = usage / unreadable input.
"""

import json
import re
import sys

_TEXT_RE = re.compile(r"^\s*(warning|warn|fixed)\s*:\s*(\S+)", re.IGNORECASE)


def parse_line(line):
    """Return ('warning'|'fixed', key) or None if the line is not an event."""
    stripped = line.strip()
    if not stripped:
        return None
    if stripped.startswith("{"):
        try:
            obj = json.loads(stripped)
        except json.JSONDecodeError:
            return None
        if not isinstance(obj, dict):
            return None
        for kind in ("warning", "fixed"):
            if isinstance(obj.get(kind), str) and obj[kind].strip():
                return kind, obj[kind].strip()
        event = obj.get("event") or obj.get("type") or obj.get("kind")
        key = obj.get("key")
        if isinstance(event, str) and isinstance(key, str) and key.strip():
            event = event.strip().lower()
            if event in ("warning", "warn"):
                return "warning", key.strip()
            if event == "fixed":
                return "fixed", key.strip()
        return None
    match = _TEXT_RE.match(line)
    if not match:
        return None
    kind = match.group(1).lower()
    if kind == "warn":
        kind = "warning"
    return kind, match.group(2).rstrip(",;")


def check_lines(lines):
    """Return {key: [line_numbers]} for keys repeated since their last fix.

    Only keys whose current (unfixed) segment has >= 2 occurrences are
    returned; a 'fixed' line clears the key's segment.
    """
    segments = {}  # key -> [line numbers since last fix]
    for lineno, line in enumerate(lines, start=1):
        event = parse_line(line)
        if event is None:
            continue
        kind, key = event
        if kind == "fixed":
            segments.pop(key, None)
        else:
            segments.setdefault(key, []).append(lineno)
    return {key: nums for key, nums in segments.items() if len(nums) >= 2}


def report(repeats, out):
    for key in sorted(repeats):
        nums = repeats[key]
        out.write(
            f"REPEATED WARNING: {key} seen {len(nums)} times without a fix "
            f"(lines {', '.join(str(n) for n in nums)})\n"
        )


def selftest():
    cases = [
        # (name, lines, expect_fail)
        ("repeat without fix FAILs",
         ["warning: noema-stale dashboard stale",
          "warning: other ok",
          "warning: noema-stale still stale"], True),
        ("repeat after fix PASSes",
         ["warning: noema-stale dashboard stale",
          "fixed: noema-stale traced to source and repaired",
          "warning: noema-stale one fresh occurrence"], False),
        ("single PASSes",
         ["warning: noema-stale dashboard stale"], False),
        ("repeat, fix, repeat again FAILs",
         ["warning: k a", "fixed: k done",
          "warning: k b", "warning: k c"], True),
        ("repeat then fix PASSes (fix clears the segment)",
         ["warning: k a", "warning: k b", "fixed: k done"], False),
        ("JSONL repeat FAILs",
         ['{"warning": "k", "msg": "a"}',
          '{"event": "warning", "key": "k"}'], True),
        ("JSONL fixed clears",
         ['{"warning": "k"}', '{"fixed": "k"}', '{"warning": "k"}'], False),
        ("unrelated lines ignored",
         ["INFO starting", "", "warning: k once", "# note"], False),
    ]
    failures = 0
    for name, lines, expect_fail in cases:
        repeats = check_lines(lines)
        got_fail = bool(repeats)
        ok = got_fail == expect_fail
        failures += 0 if ok else 1
        print(f"{'ok  ' if ok else 'FAIL'} {name}: "
              f"expected {'FAIL' if expect_fail else 'PASS'}, "
              f"got {'FAIL' if got_fail else 'PASS'} {sorted(repeats)}")
    print(f"selftest: {len(cases) - failures}/{len(cases)} passed")
    return 0 if failures == 0 else 1


def main(argv):
    if "--selftest" in argv:
        if len(argv) != 1:
            print("usage: repeated_warning_check.py --selftest", file=sys.stderr)
            return 2
        return selftest()
    if any(a.startswith("-") and a != "-" for a in argv):
        print(__doc__, file=sys.stderr)
        return 2
    lines = []
    for path in argv or ["-"]:
        try:
            if path == "-":
                lines.extend(sys.stdin.read().splitlines())
            else:
                with open(path, encoding="utf-8", errors="replace") as fh:
                    lines.extend(fh.read().splitlines())
        except OSError as exc:
            print(f"error: cannot read {path}: {exc}", file=sys.stderr)
            return 2
    repeats = check_lines(lines)
    if repeats:
        report(repeats, sys.stdout)
        return 1
    print("OK: no repeated warnings")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
