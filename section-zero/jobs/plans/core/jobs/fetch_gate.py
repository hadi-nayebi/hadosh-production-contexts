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
import sys

DEFAULT_LIMIT = 50


class FetchRefused(Exception):
    pass


def assert_fetch_count(count, limit=DEFAULT_LIMIT, allow_large=None):
    if not isinstance(count, int) or isinstance(count, bool) or count < 0:
        raise FetchRefused(f"bad fetch count {count!r}")
    if not isinstance(limit, int) or limit <= 0:
        raise FetchRefused(f"bad fetch limit {limit!r}")
    if count < limit:
        return count
    if allow_large and str(allow_large).strip():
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
        try:
            count = int(argv[1])
        except ValueError:
            print(f"bad count {argv[1]!r}", file=sys.stderr)
            return 2
        limit, allow, rest = DEFAULT_LIMIT, None, argv[2:]
        while rest:
            if rest[0] == "--limit" and len(rest) > 1:
                try:
                    limit = int(rest[1])
                except ValueError:
                    print(f"bad limit {rest[1]!r}", file=sys.stderr)
                    return 2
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
