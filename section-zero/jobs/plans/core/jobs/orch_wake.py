#!/usr/bin/env python3
"""orch_wake.py — what the lead (Ravi-main, or Noema-main for her team) runs at the start of its WAKEUP wake.

  orch_wake.py --lanes context,learning,reviews,teamwork,dispatcher --throughput lanes.json [--high 120 --low 30]

Prints, per lane: claimable minutes in queue vs high/low water marks (minutes of that lane's measured
throughput), REFILL flags, and every lifecycle exception the lead must act on this wake:
KILLED (investigate + change + reactivate), ESCALATED, REJECTED without redo, HELD over 2h, SUBMITTED awaiting review.
Seesaw: lanes under LOW are refilled first (OPS-INSTANCE-CREATE); otherwise the lead spends the wake on SYS-LENS.
Malformed instance/throughput shapes are named (MALFORMED / usage), never silently
counted as an empty queue: a queue census the lead refills from must not certify
work absent because a lifecycle, lane or estimate was written in a shape it
could not read [orch-wake-evasion].
"""
import os, sys, json, argparse, datetime as dt, math, re, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import jobs

IID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")

def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)

def parse_lanes(text):
    lanes = []
    for part in str(text).split(","):
        lane = part.strip().lower()
        if not lane:
            raise ValueError("--lanes has an empty lane name")
        if lane in lanes:
            raise ValueError(f"--lanes repeats {lane!r}")
        lanes.append(lane)
    if not lanes:
        raise ValueError("--lanes names no lane")
    return lanes

def load_throughput(path, lanes):
    """Explicit throughput file must exist and be a JSON object of finite
    positive rates; absent file/rate is a named refusal, never a silent 1.0
    for a file the lead believed was measured."""
    if not path:
        return {}
    try:
        text = open(path).read()
    except OSError as e:
        raise ValueError(f"--throughput unreadable: {path} ({e.strerror or e})")
    def no_dup(pairs):
        out = {}
        for k, v in pairs:
            if k in out:
                raise ValueError(f"--throughput duplicate key {k!r}")
            out[k] = v
        return out
    try:
        data = json.loads(text, object_pairs_hook=no_dup)
    except ValueError as e:
        raise ValueError(f"--throughput not valid JSON object: {e}")
    if not isinstance(data, dict):
        raise ValueError("--throughput must be a JSON object of lane -> rate")
    thr = {}
    for k, v in data.items():
        if not isinstance(k, str) or not k.strip():
            raise ValueError("--throughput lane names must be non-empty strings")
        thr[k.strip().lower()] = v
    for lane in lanes:
        if lane in thr and not (_num(thr[lane]) and thr[lane] > 0):
            raise ValueError(f"--throughput rate for {lane!r} must be a finite number > 0, got {thr[lane]!r}")
    return thr

def _held_since(fm):
    hist = fm.get("history", [])
    if isinstance(hist, str):
        hist = [hist]
    if not isinstance(hist, list):
        return None, "history is not a list"
    held = [x for x in hist if isinstance(x, str) and "->HELD" in x]
    if not held:
        return None, None
    token = held[-1].split()[0] if held[-1].split() else ""
    try:
        when = dt.datetime.fromisoformat(token.replace("Z", "+00:00"))
    except ValueError:
        return None, f"HELD stamp {token!r} is not an ISO timestamp"
    if when.tzinfo is None:
        when = when.replace(tzinfo=dt.timezone.utc)
    return when, None

def summarize(instances, lanes, thr, high, low, now, redo_exists=lambda iid: False):
    if not (_num(high) and _num(low) and 0 <= low <= high and high > 0):
        raise ValueError(f"water marks must be finite with 0 <= --low <= --high and --high > 0, got low={low!r} high={high!r}")
    q = {l: 0.0 for l in lanes}
    exc = {"KILLED": [], "ESCALATED": [], "REJECTED": [], "HELD>2h": [], "SUBMITTED": [], "MALFORMED": []}
    for fm in instances:
        if not isinstance(fm, dict):
            exc["MALFORMED"].append(f"<non-mapping instance {type(fm).__name__}>"); continue
        iid = fm.get("instance_id")
        if not isinstance(iid, str) or not IID_RE.match(iid) or ".." in iid:
            exc["MALFORMED"].append(f"<instance_id {iid!r}>"); continue
        s = fm.get("lifecycle")
        s = s.strip().upper() if isinstance(s, str) else ""
        if s == "CLAIMABLE":
            lane = fm.get("default_lane")
            lane = lane.strip().lower() if isinstance(lane, str) else ""
            est = fm.get("estimated_minutes", 10)
            if lane in q:
                if _num(est) and est >= 0:
                    q[lane] += float(est)
                else:
                    exc["MALFORMED"].append(f"{iid} estimated_minutes {est!r}")
        if s in ("KILLED", "ESCALATED", "SUBMITTED"):
            exc[s].append(iid)
        if s == "REJECTED" and not redo_exists(iid + "-R") and not iid.endswith("-R"):
            exc["REJECTED"].append(iid)
        if s == "HELD":
            when, err = _held_since(fm)
            if err:
                exc["MALFORMED"].append(f"{iid} {err}")
            elif when is not None and (now - when).total_seconds() > 7200:
                exc["HELD>2h"].append(f"{iid} on {fm.get('held_on')}")
    refill = []
    rows = []
    for l in lanes:
        rate = float(thr.get(l, 1.0))  # worker-minutes per clock minute; 1.0 until measured
        minutes = q[l] / rate
        flag = "REFILL" if minutes < low else ("full" if minutes >= high else "ok")
        if flag == "REFILL":
            refill.append(l)
        rows.append((l, q[l], minutes, flag))
    return rows, exc, refill

def selftest():
    ok = 0
    now = dt.datetime(2026, 12, 17, 12, 0, tzinfo=dt.timezone.utc)
    lanes = parse_lanes("execute,reviews")
    rows, exc, refill = summarize([
        {"instance_id": "A-ravi-R1", "lifecycle": "CLAIMABLE", "default_lane": "execute", "estimated_minutes": 20},
        {"instance_id": "B-ravi-R1", "lifecycle": "KILLED"}], lanes, {}, 120, 30, now)
    assert rows[0][1] == 20 and exc["KILLED"] == ["B-ravi-R1"] and refill == ["execute", "reviews"]; ok += 1  # honest
    rows, exc, _ = summarize([
        {"instance_id": "A-ravi-R1", "lifecycle": " claimable ", "default_lane": "Execute", "estimated_minutes": 20},
        {"instance_id": "B-ravi-R1", "lifecycle": "killed"}], lanes, {}, 120, 30, now)
    assert rows[0][1] == 20 and exc["KILLED"] == ["B-ravi-R1"]; ok += 1  # case/pad lifecycle+lane bind
    for bad_est in ("20", True, float("nan"), float("inf"), -50, None):
        rows, exc, _ = summarize([{"instance_id": "A-ravi-R1", "lifecycle": "CLAIMABLE",
            "default_lane": "execute", "estimated_minutes": bad_est}], lanes, {}, 120, 30, now)
        assert rows[0][1] == 0 and len(exc["MALFORMED"]) == 1, bad_est
    ok += 1  # garbage estimates named, never counted/crash
    rows, exc, _ = summarize([{"lifecycle": "KILLED"}, {"instance_id": "../secret", "lifecycle": "KILLED"}, "junk"],
                             lanes, {}, 120, 30, now)
    assert len(exc["MALFORMED"]) == 3 and not exc["KILLED"]; ok += 1  # missing/traversal/non-mapping id named
    _, exc, _ = summarize([{"instance_id": "A-ravi-R1", "lifecycle": "HELD",
        "history": "2026-12-16T00:00:00+00:00 ->HELD", "held_on": "x"}], lanes, {}, 120, 30, now)
    assert len(exc["HELD>2h"]) == 1; ok += 1  # string history is one entry, old HELD surfaces
    _, exc, _ = summarize([{"instance_id": "A-ravi-R1", "lifecycle": "HELD",
        "history": ["garbage ->HELD"], "held_on": "x"}], lanes, {}, 120, 30, now)
    assert len(exc["MALFORMED"]) == 1; ok += 1  # garbage HELD stamp named, no crash
    for bad in ("execute,,reviews", "execute,execute", " , "):
        try: parse_lanes(bad); raise AssertionError(bad)
        except ValueError: pass
    ok += 1  # empty/duplicate lanes refused
    for high, low in ((10, 30), (float("nan"), 0), (120, -1), (0, 0)):
        try: summarize([], lanes, {}, high, low, now); raise AssertionError((high, low))
        except ValueError: pass
    ok += 1  # inverted/non-finite water marks refused
    with tempfile.TemporaryDirectory() as d:
        def thr_file(text):
            p = os.path.join(d, "thr.json"); open(p, "w").write(text); return p
        assert load_throughput(thr_file('{"execute": 2}'), lanes) == {"execute": 2}; ok += 1  # honest rate
        for text in ('{"execute": 0}', '{"execute": "fast"}', '{"execute": true}', '[1,2]',
                     '{"execute": 1, "execute": 2}', 'not json'):
            try: load_throughput(thr_file(text), lanes); raise AssertionError(text)
            except ValueError: pass
        ok += 1  # zero/string/bool/list/duplicate/garbage throughput refused
        try: load_throughput(os.path.join(d, "missing.json"), lanes); raise AssertionError("missing")
        except ValueError: pass
        ok += 1  # explicit missing throughput file refused, not silent 1.0
    print(f"orch_wake selftest {ok}/{ok} PASS"); return 0

def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv == ["--selftest"]:
        return selftest()
    if "--selftest" in argv:
        print("usage: orch_wake.py --lanes LANES [--throughput FILE] [--high N] [--low N] | --selftest", file=sys.stderr); return 2
    ap = argparse.ArgumentParser(); ap.add_argument("--lanes", required=True); ap.add_argument("--throughput")
    ap.add_argument("--high", type=float, default=120); ap.add_argument("--low", type=float, default=30); a = ap.parse_args(argv)
    try:
        lanes = parse_lanes(a.lanes)
        thr = load_throughput(a.throughput, lanes)
        if not (_num(a.high) and _num(a.low) and 0 <= a.low <= a.high and a.high > 0):
            raise ValueError(f"water marks must be finite with 0 <= --low <= --high and --high > 0, got low={a.low!r} high={a.high!r}")
    except ValueError as e:
        print(f"orch_wake: {e}", file=sys.stderr); return 2
    jobs.ensure_root()  # queueR139 cwd trap: empty queues from plans/ were silent
    killed = jobs.kill_scan(); jobs.readiness(); now = jobs.now()
    if now.tzinfo is None:
        now = now.replace(tzinfo=dt.timezone.utc)
    instances = [fm for _, fm, _ in jobs.all_inst()]
    rows, exc, refill = summarize(instances, lanes, thr, a.high, a.low, now,
                                  redo_exists=lambda iid: os.path.exists(jobs.inst_path(iid)))
    print("LANE QUEUES (claimable own-minutes; water marks in minutes of measured throughput)")
    for l, queued, minutes, flag in rows:
        print(f"  {l:<12} {queued:>6.0f} min queued · {minutes:>5.0f} min of throughput · {flag}")
    print("EXCEPTIONS (act on every one this wake)")
    for k, v in exc.items(): print(f"  {k:<10} {len(v):>3}  {', '.join(v[:8])}")
    print("NEXT: " + (f"refill {', '.join(refill)} first (OPS-INSTANCE-CREATE from the day plan)" if refill else "lanes full → run SYS-LENS / repairs"))
    # C274/R-154 (Hadi 2026-12-19 22:27): objectively correct vs incorrect
    # supervising, from census/lane numbers; act on every incorrect fix
    # this wake. A flag, never a block on mint/approve/pickup (C439).
    try:
        import supervision_check
        print("SUPERVISION (C274: correct vs incorrect, act on incorrect)")
        for ok, line in supervision_check.audit(supervision_check.collect()):
            print("  " + ("✅ " if ok else "❌ ") + line)
    except Exception as e:
        print(f"SUPERVISION unavailable: {e}")
    return 1 if exc["MALFORMED"] else 0

if __name__ == "__main__": sys.exit(main())
