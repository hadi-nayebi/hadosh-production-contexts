#!/usr/bin/env python3
"""Blind-claim gate (objquest10, OBJECT_DASHBOARD drop 10 red).

Work-claim locks live in plans/hq/_workclaims/, but stream sync sets
named inbox/job_types/core/plan/instances and never _workclaims, so a
stream learned a singleton was held only when the batch gate refused
its finished push (objquest9 dashboard claim, watchdog1838 batch-gate
claim -- both blind until refusal, duplicated work already built).
Claim-first cannot bind what the claimant cannot see.

This checker is the consumer-side bind: pipeline.py --check runs it,
so quoting state from a tree whose sync set is blind to _workclaims
refuses and names the missing sync entry. On a seeing tree it also
refuses malformed locks (bad JSON, slug != filename, missing stream,
unparseable/future 'at', non-positive/non-finite/bool ttl) -- a lock the gate cannot
parse is a claim nobody can honour. Expired locks pass but are named
(takeover state is legal; silent accumulation is not).

Exit 0 pass, 1 refuse (named), 2 usage.
"""
import datetime as dt
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PLANS = os.path.normpath(os.path.join(HERE, "..", ".."))
CLAIMS = os.path.join("hq", "_workclaims")


def verdict(plans, now=None):
    now = now or dt.datetime.now(dt.timezone.utc)
    d = os.path.join(plans, CLAIMS)
    if not os.path.isdir(d):
        return 1, (f"REFUSED blind sync: {CLAIMS}/ absent from this tree -- "
                   "work-claim locks invisible, claim-first cannot bind; "
                   "add plans/hq/_workclaims/ to the stream sync set")
    names = sorted(n for n in os.listdir(d) if n.endswith(".lock"))
    if not names:
        return 1, (f"REFUSED blind sync: {CLAIMS}/ present but empty -- "
                   "locks exist in git, so this sync set dropped them; "
                   "add plans/hq/_workclaims/ to the stream sync set")
    errs, expired, live = [], [], []
    for n in names:
        slug = n[:-len(".lock")]
        raw = open(os.path.join(d, n), encoding="utf-8").read()
        if len([l for l in raw.splitlines() if l.strip()]) > 1 and raw.lstrip().startswith("{") and raw.count('"slug"') > 1:
            errs.append(f"{n}: appended lock ({raw.count(chr(10))} JSON lines; a stream wrote >> instead of "
                        "overwriting) -- take/release only via core/jobs/workclaim.py, which replaces atomically")
            continue
        try:
            lock = json.loads(raw)
            at = dt.datetime.fromisoformat(str(lock["at"]).replace("Z", "+00:00"))
            if at.tzinfo is None:
                at = at.replace(tzinfo=dt.timezone.utc)
            ttl_raw = lock.get("ttl_min", 30)
            if isinstance(ttl_raw, bool):
                raise ValueError("ttl_min bool")
            ttl = float(ttl_raw)
            if not math.isfinite(ttl):
                raise ValueError("ttl_min non-finite")
        except Exception:
            errs.append(f"{n}: unparseable lock (need JSON slug/stream/at/ttl_min)")
            continue
        if lock.get("slug") != slug:
            errs.append(f"{n}: slug {lock.get('slug')!r} != filename")
        if not str(lock.get("stream") or "").strip():
            errs.append(f"{n}: missing stream")
        if ttl <= 0:
            errs.append(f"{n}: ttl_min {ttl:g} not positive")
        age_min = (now - at).total_seconds() / 60
        if age_min < -2:
            errs.append(f"{n}: at {-age_min:.0f}m in the future")
        elif age_min >= ttl:
            expired.append(f"{slug}({lock.get('stream')}, {age_min:.0f}m)")
        else:
            live.append(f"{slug}({lock.get('stream')})")
    if errs:
        return 1, "REFUSED " + "; ".join(errs)
    msg = f"workclaims ok: live {live or '[]'}"
    if expired:
        msg += f"; expired-takeoverable {expired}"
    return 0, msg


def selftest():
    import tempfile
    now = dt.datetime(2026, 12, 16, 23, 50, tzinfo=dt.timezone.utc)
    cases = []

    def run(locks):
        with tempfile.TemporaryDirectory() as td:
            if locks is not None:
                d = os.path.join(td, CLAIMS)
                os.makedirs(d)
                for name, body in locks.items():
                    open(os.path.join(d, name), "w").write(body)
            return verdict(td, now=now)[0]

    good = json.dumps({"slug": "a", "stream": "s1",
                       "at": "2026-12-16T23:45:00+00:00", "ttl_min": 30})
    old = json.dumps({"slug": "a", "stream": "s1",
                      "at": "2026-12-16T22:00:00+00:00", "ttl_min": 30})
    future = json.dumps({"slug": "a", "stream": "s1",
                         "at": "2026-12-17T01:00:00+00:00", "ttl_min": 30})
    cases.append(("live pass", run({"a.lock": good}) == 0))
    cases.append(("expired named pass", run({"a.lock": old}) == 0))
    cases.append(("absent dir blind refuse", run(None) == 1))
    cases.append(("empty dir blind refuse", run({}) == 1))
    cases.append(("bad json refuse", run({"a.lock": "nope"}) == 1))
    cases.append(("slug mismatch refuse",
                  run({"b.lock": good}) == 1))
    cases.append(("future refuse", run({"a.lock": future}) == 1))
    # planted 06:25Z: jobs-engine.lock held two JSON lines (FONT-0110 + queueR378)
    cases.append(("appended two-line lock refuse", run({"a.lock": good + "\n" + old + "\n"}) == 1))
    with tempfile.TemporaryDirectory() as td:
        d = os.path.join(td, CLAIMS); os.makedirs(d)
        open(os.path.join(d, "a.lock"), "w").write(good + "\n" + old + "\n")
        cases.append(("appended named", "appended lock" in verdict(td, now=now)[1]))
    # planted objquest109: ttl 0/NaN/Infinity read live forever via
    # `float(lock.get("ttl_min") or 30)` (0/empty fell back to 30,
    # NaN/Infinity never age past ttl); bool ttl silently became 1.
    for label, ttl in (("zero", 0), ("nan", float("nan")),
                       ("inf", float("inf")), ("true", True),
                       ("empty", "")):
        body = json.dumps({"slug": "a", "stream": "s1",
                           "at": "2026-12-16T23:45:00+00:00",
                           "ttl_min": ttl})
        cases.append((f"ttl {label} refuse", run({"a.lock": body}) == 1))
    bad = [n for n, ok in cases if not ok]
    print(f"workclaim_check selftest {len(cases) - len(bad)}/{len(cases)}"
          + (f" FAIL {bad}" if bad else " PASS"))
    return 1 if bad else 0


def main(argv):
    if "--selftest" in argv:
        return selftest()
    if argv:
        print("usage: workclaim_check.py [--selftest]"); return 2
    code, msg = verdict(PLANS)
    print(msg)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
