#!/usr/bin/env python3
"""Content pace guard (r-1318, queueR320).

GitHub's secondary limit is ~500 content-creation writes/hour per
user; both leads write as Hadi's token, so the pool is shared.
Ravi capped his VM at 200 writes/rolling hour and 32/minute (40%
share, MAIN-1958c); Noema's pusher had no guard at all, so the
combined rate could still cross 500 and 403 both sides (19:32Z).

This module is the shared, landed copy of the cap logic. Each VM
keeps its own write-stamp log (one epoch float per content write:
POST trees/commits/blobs, PATCH ref); before a landing attempt the
pusher checks the log and records its planned writes atomically.
Refusal is exit 3 with the wait named -- never a silent retry.

Caps are per-VM share, not per-stream: every stream on the VM
shares one log file, or the guard measures nothing.
"""
import sys

HOUR_CAP = 200        # writes / rolling hour / VM (40% of 500)
MIN_CAP = 32          # writes / rolling minute / VM
HOUR = 3600.0
MINUTE = 60.0


def pace_errs(stamps, now, writes):
    """stamps: epoch floats of past content writes on this VM.
    Returns [] if `writes` more may land now, else [refusal]."""
    errs = []
    hour = sorted(s for s in stamps if now - s < HOUR)
    minute = [s for s in hour if now - s < MINUTE]
    if len(hour) + writes > HOUR_CAP:
        wait = int(hour[len(hour) + writes - HOUR_CAP - 1] + HOUR - now) + 1
        errs.append(
            f"pace guard: {len(hour)} writes in rolling hour + {writes} "
            f"planned > cap {HOUR_CAP}/VM (shared 500/hr content pool, "
            f"r-1318); wait ~{wait}s, batch bigger, do not retry-loop")
    if len(minute) + writes > MIN_CAP:
        wait = int(sorted(minute)[len(minute) + writes - MIN_CAP - 1]
                   + MINUTE - now) + 1
        errs.append(
            f"pace guard: {len(minute)} writes in rolling minute + "
            f"{writes} planned > cap {MIN_CAP}/VM; wait ~{wait}s")
    return errs


def prune(stamps, now):
    return [s for s in stamps if now - s < HOUR]


def selftest():
    ok = 0
    now = 1_000_000.0
    assert pace_errs([], now, 3) == []; ok += 1                # empty ok
    assert pace_errs([now - 120] * 197, now, 3) == []; ok += 1  # at cap ok*
    assert pace_errs([now - 120] * 198, now, 3); ok += 1        # hour over
    assert pace_errs([now - 3700] * 500, now, 3) == []; ok += 1  # aged out
    assert pace_errs([now - 5] * 30, now, 3); ok += 1          # minute over
    assert pace_errs([now - 5] * 29, now, 3) == []; ok += 1    # minute at cap
    assert pace_errs([now - 120] * 100, now, 3) == []; ok += 1  # spread ok
    e = pace_errs([now - 120] * 198, now, 3)
    assert "wait" in e[0] and str(HOUR_CAP) in e[0]; ok += 1   # wait named
    assert prune([now - 3700, now - 10], now) == [now - 10]; ok += 1
    print(f"pace_guard selftest {ok}/9 PASS")
    return 0


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        raise SystemExit(selftest())
    print(__doc__)
