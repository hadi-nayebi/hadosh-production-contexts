#!/usr/bin/env python3
"""Work-claim lock writer for plans/hq/_workclaims/<slug>.lock (the only writer).

Why: no code wrote these locks; streams hand-wrote them, and at 06:25Z
jobs-engine.lock held TWO JSON lines (FONT-0110 + queueR378) because a stream
appended (`>>`) instead of overwriting. workclaim_check.py refuses a lock it
cannot parse, so an appended lock is a claim nobody can honour. This writer
always replaces the whole file atomically (tmp + os.replace) with exactly one
JSON object, refuses to take a live lock held by another stream, and repairs a
malformed (e.g. appended) lock only by replacing it.

Usage (cwd = plans/ or any; paths resolve from this file):
  workclaim.py take <slug> <stream> [--ttl MIN]    exit 0 taken/renewed, 3 held (prints holder)
  workclaim.py release <slug> <stream>             exit 0 released (expired stub written), 3 not yours
  workclaim.py status <slug>                       prints holder / expired / malformed
  workclaim.py --selftest
"""
import datetime as dt
import json
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PLANS = os.path.normpath(os.path.join(HERE, "..", ".."))
CLAIMS = os.path.join(PLANS, "hq", "_workclaims")


def _now():
    return dt.datetime.now(dt.timezone.utc)


def read(path):
    """Return (lock dict or None, state) with state in missing|malformed|live|expired."""
    if not os.path.exists(path):
        return None, "missing"
    txt = open(path, encoding="utf-8").read()
    try:
        lock = json.loads(txt)
        at = dt.datetime.fromisoformat(str(lock["at"]).replace("Z", "+00:00"))
        if at.tzinfo is None:
            at = at.replace(tzinfo=dt.timezone.utc)
        ttl = float(lock.get("ttl_min") or 30)
    except Exception:
        return None, "malformed"
    return lock, ("live" if at + dt.timedelta(minutes=ttl) > _now() else "expired")


def write_atomic(path, obj):
    d = os.path.dirname(path)
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".wc-", suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(json.dumps(obj) + "\n")
    os.replace(tmp, path)


SLUG = re.compile(r"^[a-z0-9][a-z0-9-]*$")


def _valid(slug, stream=None, ttl=None):
    """Slug is a filename inside _workclaims, never a path: '../escape'
    wrote a lock outside the claims dir on the pristine writer (queueR382
    plant). Empty stream makes a lock anyone can renew; ttl<=0 makes a
    claim that is expired at birth. All three refuse before any write."""
    if not SLUG.match(slug or ""):
        return f"REFUSED slug {slug!r}: must match [a-z0-9][a-z0-9-]*"
    if stream is not None and not str(stream).strip():
        return "REFUSED empty stream"
    if ttl is not None and not (isinstance(ttl, (int, float)) and ttl > 0):
        return f"REFUSED ttl {ttl!r}: must be > 0"
    return None


def take(slug, stream, ttl=30, claims=CLAIMS):
    bad = _valid(slug, stream, ttl)
    if bad:
        return 2, bad
    path = os.path.join(claims, slug + ".lock")
    lock, state = read(path)
    if state == "live" and lock.get("stream") != stream:
        return 3, f"HELD {slug} by {lock.get('stream')} at {lock.get('at')} ttl {lock.get('ttl_min')}"
    write_atomic(path, {"slug": slug, "stream": stream, "at": _now().isoformat(), "ttl_min": ttl})
    how = {"missing": "taken", "expired": "taken (expired)", "malformed": "taken (replaced malformed/appended lock)",
           "live": "renewed"}[state]
    return 0, f"OK {slug} {how} by {stream}"


def release(slug, stream, claims=CLAIMS):
    bad = _valid(slug, stream)
    if bad:
        return 2, bad
    path = os.path.join(claims, slug + ".lock")
    lock, state = read(path)
    if state == "live" and lock.get("stream") != stream:
        return 3, f"NOT YOURS {slug}: held by {lock.get('stream')}"
    # keep the file (workclaim_check refuses an empty _workclaims dir) but expired
    write_atomic(path, {"slug": slug, "stream": stream, "at": (_now() - dt.timedelta(minutes=2)).isoformat(),
                        "ttl_min": 1, "released": True})
    return 0, f"OK {slug} released by {stream}"


def selftest():
    ok = fail = 0
    def chk(n, c):
        nonlocal ok, fail
        if c: ok += 1
        else: fail += 1; print("FAIL", n)
    d = tempfile.mkdtemp()
    p = os.path.join(d, "jobs-engine.lock")
    chk("take empty", take("jobs-engine", "A", 30, d)[0] == 0)
    chk("one line", open(p).read().count("\n") == 1 and json.loads(open(p).read())["stream"] == "A")
    chk("other refused while live", take("jobs-engine", "B", 30, d)[0] == 3)
    chk("still A", json.loads(open(p).read())["stream"] == "A")
    chk("renew own", take("jobs-engine", "A", 45, d)[0] == 0 and json.loads(open(p).read())["ttl_min"] == 45)
    # planted: the 06:25Z appended state (two JSON lines) is malformed and is replaced, never appended to
    old = (_now() - dt.timedelta(minutes=90)).isoformat()
    open(p, "w").write(json.dumps({"slug": "jobs-engine", "stream": "FONT-0110", "at": old, "ttl_min": 30}) + "\n"
                       + json.dumps({"slug": "jobs-engine", "stream": "queueR378", "at": old, "ttl_min": 30}) + "\n")
    chk("appended reads malformed", read(p)[1] == "malformed")
    rc, msg = take("jobs-engine", "C", 30, d)
    chk("appended replaced", rc == 0 and "malformed" in msg)
    chk("replaced is one object", len([l for l in open(p).read().splitlines() if l.strip()]) == 1)
    chk("release not yours", release("jobs-engine", "Z", d)[0] == 3)
    chk("release own", release("jobs-engine", "C", d)[0] == 0 and read(p)[1] == "expired")
    chk("take after release", take("jobs-engine", "B", 30, d)[0] == 0)
    chk("no tmp left", not [n for n in os.listdir(d) if n.endswith(".tmp")])
    # planted queueR382: slug traversal / empty stream / dead ttl wrote locks on pristine
    chk("traversal slug refused", take("../escape", "A", 30, d)[0] == 2
        and not os.path.exists(os.path.join(os.path.dirname(d), "escape.lock")))
    chk("slash slug refused", take("a/b", "A", 30, d)[0] == 2)
    chk("empty stream refused", take("ok-slug", "", 30, d)[0] == 2
        and not os.path.exists(os.path.join(d, "ok-slug.lock")))
    chk("negative ttl refused", take("ok2", "A", -5, d)[0] == 2
        and not os.path.exists(os.path.join(d, "ok2.lock")))
    chk("release traversal refused", release("../escape", "A", d)[0] == 2)
    print(f"workclaim selftest {'PASS' if not fail else 'FAIL'} {ok}/{ok + fail}")
    return 0 if not fail else 1


def main(a):
    if a[:1] == ["--selftest"]:
        return selftest()
    if len(a) >= 3 and a[0] == "take":
        ttl = int(a[a.index("--ttl") + 1]) if "--ttl" in a else 30
        rc, msg = take(a[1], a[2], ttl)
    elif len(a) >= 3 and a[0] == "release":
        rc, msg = release(a[1], a[2])
    elif len(a) >= 2 and a[0] == "status":
        bad = _valid(a[1])
        if bad:
            print(bad); return 2
        lock, state = read(os.path.join(CLAIMS, a[1] + ".lock"))
        rc, msg = 0, f"{a[1]} {state} {json.dumps(lock) if lock else ''}"
    else:
        print(__doc__); return 2
    print(msg)
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
