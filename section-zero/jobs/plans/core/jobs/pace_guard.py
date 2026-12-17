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
import math
import sys

HOUR_CAP = 200        # writes / rolling hour / VM (40% of 500)
MIN_CAP = 32          # writes / rolling minute / VM
HOUR = 3600.0
MINUTE = 60.0


def _valid_stamp(s):
    return (isinstance(s, (int, float)) and not isinstance(s, bool)
            and math.isfinite(s))


def pace_errs(stamps, now, writes):
    """stamps: epoch floats of past content writes on this VM.
    Returns [] if `writes` more may land now, else [refusal].
    Fail closed: a malformed stamp log must refuse, never evade the
    cap (NaN compared False against every window) or crash the guard
    (Infinity in the wait arithmetic) [pace-stamp-nonfinite]."""
    if not isinstance(writes, int) or isinstance(writes, bool) or writes < 0:
        return [f"pace guard: bad planned writes {writes!r}; refuse"]
    if writes > MIN_CAP:
        # A batch bigger than the minute cap can never land as one
        # planned unit; the wait arithmetic below indexes into the
        # stamp list for a stamp that need not exist, so this shape
        # crashed the guard instead of refusing [pace-batch-over-cap].
        return [f"pace guard: {writes} planned writes alone exceed "
                f"minute cap {MIN_CAP}/VM (hour cap {HOUR_CAP}); "
                f"split the batch, waiting will not cure"]
    if not _valid_stamp(now):
        return [f"pace guard: bad now {now!r}; refuse"]
    bad = [s for s in stamps if not _valid_stamp(s)]
    if bad:
        return [f"pace guard: {len(bad)} malformed write stamp(s) "
                f"(e.g. {bad[0]!r}); log corrupt, refuse until repaired"]
    errs = []
    # A future stamp (clock step) counts as now: conservative, and the
    # wait arithmetic stays bounded instead of naming a far-future wait.
    hour = sorted(min(s, now) for s in stamps if now - s < HOUR)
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
    return [min(s, now) for s in stamps
            if _valid_stamp(s) and now - s < HOUR]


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
    # malformed stamps fail closed, never evade or crash the guard
    assert pace_errs([math.nan] * 500, now, 3); ok += 1       # NaN evaded
    assert pace_errs([math.inf] * 500, now, 3); ok += 1       # inf crashed
    assert pace_errs(["x"] * 500, now, 3); ok += 1            # str crashed
    assert pace_errs([True] * 500, now, 3); ok += 1           # bool stamp
    assert pace_errs([now - 5] * 500, now, -1000); ok += 1    # neg writes
    assert pace_errs([], now, True); ok += 1                  # bool writes
    e = pace_errs([now + 10**9] * 500, now, 3)                # future stamp
    assert e and int(e[0].split("wait ~")[1].split("s")[0]) <= 3601; ok += 1
    assert prune([math.nan, now - 10], now) == [now - 10]; ok += 1
    # a batch over the cap alone refuses, never crashes the guard
    e = pace_errs([], now, MIN_CAP + 1)
    assert e and "split the batch" in e[0]; ok += 1          # over minute
    e = pace_errs([], now, HOUR_CAP + 1)
    assert e and "split the batch" in e[0]; ok += 1          # over hour
    assert pace_errs([], now, MIN_CAP) == []; ok += 1        # at minute cap
    print(f"pace_guard selftest {ok}/20 PASS")
    return 0


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        raise SystemExit(selftest())
    print(__doc__)
