"""Role 2 -- standards auditor (H130/H132, Dec 25 2026). Internal process audit
(ISO 19011 / ISO 9001 APG: criterion, evidence, nonconformity; correction,
cause, corrective action; verified closure; recurrence escalated). Runs
drift_check every 20 min from a hook, writes drift.json for the coordinator,
advances drift-state.json (repeat counts, estimate streaks) -- the ONLY writer
of that state -- and wakes Ravi only on findings new since the last poll or
newly escalated to recurring (repeat x2). Notes (severity note) never wake.

Usage: standards_auditor.py [--dry] [--now EPOCH] -> one JSON line
"""
import json, os, sys, time

ROLES = os.path.dirname(os.path.abspath(__file__))
OPS = os.path.dirname(ROLES)
sys.path.insert(0, OPS)
import drift_check  # noqa: E402


def decide(res, prev_keys):
    """Pure: wake keys = findings (not notes) whose key is new, or whose repeat just reached 2."""
    wake = [f for f in res["findings"] if f.get("severity") != "note"
            and (f.get("key") not in prev_keys or f.get("repeat") == 2)]
    return wake


def main(argv):
    now = float(argv[argv.index("--now") + 1]) if "--now" in argv else None
    dry = "--dry" in argv
    t0 = time.time()
    ctx = drift_check.context(now)
    prev = set((ctx["state"] or {}).get("findings", {}))
    res = drift_check.run(ctx)
    wake = decide(res, prev)
    if not dry:
        drift_check.write_result(res, os.path.join(OPS, "drift.json"))   # atomic (DASH-PROBLEM-STALE-2)
        drift_check.commit_state(ctx)
    payload = dict(findings=len([f for f in res["findings"] if f.get("severity") != "note"]),
                   recurring=res.get("recurring", 0), closed=len(res.get("closed", [])),
                   wake=[dict(rule=f["rule"], evidence=f["evidence"], order=f["order"], repeat=f.get("repeat", 1)) for f in wake],
                   run_s=round(time.time() - t0, 2))
    if wake:
        print(json.dumps(dict(decision="wake", reason="; ".join(f"{f['rule']}{' repeat x2' if f.get('repeat') == 2 else ''}: {f['evidence'][:90]}" for f in wake[:4]), payload=payload)))
    else:
        print(json.dumps(dict(decision="silent", reason=f"no new findings ({payload['findings']} open, {payload['recurring']} recurring)", payload=payload)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
