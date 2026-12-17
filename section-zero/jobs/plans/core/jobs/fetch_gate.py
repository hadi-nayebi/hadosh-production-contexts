#!/usr/bin/env python3
"""Sync fetch-count gate (watchdog0743, queueR221/R224).

Sync overfetch burned the shared GitHub pool repeatedly (4110, 5369 and
6143-blob fetches; 403 freezes followed). A diff-first sync between two
nearby heads fetches tens of blobs. Anything at or over the limit is a
stale-base or nested-copy defect until proven otherwise: stop BEFORE the
first blob fetch, never after the budget is spent.

  fetch_gate.py check <count> [--limit N] [--allow-large REASON]
      exit 0 = fetch may proceed; exit 3 = refused (count >= limit and
      no named override); exit 2 = usage / bad count.
  fetch_gate.py --selftest

Importable: assert_fetch_count(count, limit=50, allow_large=None)
raises FetchRefused. An override must name its reason (e.g. catch-up
after a rate-limit freeze); a bare override refuses, so the reason
lands in the wake note instead of being silently waved through.
"""
import re, sys

DEFAULT_LIMIT = 50
_INT = re.compile(r"-?[0-9]+\Z")


class FetchRefused(Exception):
    pass


def assert_fetch_count(count, limit=DEFAULT_LIMIT, allow_large=None):
    if not isinstance(count, int) or isinstance(count, bool) or count < 0:
        raise FetchRefused(f"bad fetch count {count!r}")
    if not isinstance(limit, int) or isinstance(limit, bool) or limit <= 0:
        raise FetchRefused(f"bad fetch limit {limit!r}")
    if count < limit:
        return count
    # objquest125 plant: a non-string allow_large (123, object()) passed
    # as a "named" reason via str(); a reason is text or it is nothing.
    if isinstance(allow_large, str) and allow_large.strip() \
            and not allow_large.strip().startswith("--"):
        return count
    raise FetchRefused(
        f"fetch count {count} >= limit {limit}: stop before fetching; "
        "diff-first against a nearer base, or pass a named "
        "--allow-large REASON (catch-up after a freeze) in the wake note"
    )


def selftest():
    cases = [
        # (count, limit, allow_large, should_pass)
        (0, 50, None, True),
        (27, 50, None, True),          # queueR224 real diff-first sync
        (49, 50, None, True),
        (50, 50, None, False),         # at limit refuses (< 50 or stop)
        (236, 50, None, False),        # post-freeze catch-up, unnamed
        (236, 50, "catch-up after 403 freeze", True),
        (6143, 50, None, False),       # watchdog0553 nested-copy overfetch
        (4110, 50, "", False),         # bare override refuses
        (4110, 50, "   ", False),      # whitespace reason refuses
        (-1, 50, None, False),
        (10, 0, None, False),
        (10, 50, None, True),
        (0, True, None, False),        # bool limit is not a limit
        (6143, 50, 123, False),        # non-string reason names nothing
        (6143, 50, "--limit", False),  # a flag is not a named reason
    ]
    ok = 0
    for count, limit, allow, want in cases:
        try:
            assert_fetch_count(count, limit, allow)
            got = True
        except FetchRefused:
            got = False
        assert got == want, (count, limit, allow, want, got)
        ok += 1
    print(f"fetch_gate selftest {ok}/{len(cases)}")
    return 0


def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    if len(argv) >= 2 and argv[0] == "check":
        # objquest125 plants: int() accepted "1_0"; a repeated --limit
        # silently last-won, so `--limit 50 --limit 999999` raised the cap
        # the first flag named. Strict digits, each flag at most once.
        if not _INT.match(argv[1]):
            print(f"bad count {argv[1]!r}", file=sys.stderr)
            return 2
        count = int(argv[1])
        limit, allow, rest, seen = DEFAULT_LIMIT, None, argv[2:], set()
        while rest:
            if rest[0] in seen:
                print(f"duplicate flag {rest[0]}", file=sys.stderr)
                return 2
            seen.add(rest[0])
            if rest[0] == "--limit" and len(rest) > 1:
                if not _INT.match(rest[1]):
                    print(f"bad limit {rest[1]!r}", file=sys.stderr)
                    return 2
                limit = int(rest[1])
                rest = rest[2:]
            elif rest[0] == "--allow-large" and len(rest) > 1:
                allow, rest = rest[1], rest[2:]
            else:
                print(f"usage: fetch_gate.py check <count> "
                      f"[--limit N] [--allow-large REASON]", file=sys.stderr)
                return 2
        try:
            assert_fetch_count(count, limit, allow)
        except FetchRefused as e:
            print(f"REFUSED: {e}", file=sys.stderr)
            return 3
        print(f"fetch {count} < limit {limit} ok" if allow is None
              else f"fetch {count} allowed over limit {limit}: {allow}")
        return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
