import json, os, sys, tempfile, time, math
sys.path.insert(0, os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops"))
import dashboard as D
now = time.time()
good = dict(t=now-60, rules=16, rules_clean=16, findings=[dict(rule="WIP", severity="finding", evidence="e", order="DO NOW: x. Done when y.")], closed=[], recurring=0)
def case(name, obj, raw=None, mtime=None, expect="recomputed"):
    d = tempfile.mkdtemp(); p = os.path.join(d, "drift.json")
    with open(p, "w") as f:
        f.write(raw if raw is not None else json.dumps(obj, allow_nan=True))
    if mtime: os.utime(p, (mtime, mtime))
    before = os.stat(p).st_mtime_ns
    res, src = D.load_drift(now=now, path=p, recompute=lambda: {"recomputed": True})
    ok = src == expect and os.stat(p).st_mtime_ns == before
    if src == "auditor":
        try: D.drift_diag(res); import drift_check; drift_check.strip_lines(res) if hasattr(drift_check,"strip_lines") else None
        except Exception as e: ok = False; name += f" (draw raised {type(e).__name__}: {e})"
    print(("PASS" if ok else "FAIL"), name, src)
    return ok
r = []
r.append(case("good fresh -> auditor", good, expect="auditor"))
r.append(case("good fresh, mtime 1 h old -> auditor (content decides)", good, mtime=now-3600, expect="auditor"))
r.append(case("t exactly 600 s -> recompute", dict(good, t=now-600)))
r.append(case("t 599.9 s -> auditor", dict(good, t=now-599.9), expect="auditor"))
r.append(case("t NaN", None, raw=json.dumps(good).replace(str(good['t']), "NaN")))
r.append(case("t Infinity", None, raw=json.dumps(good).replace(str(good['t']), "Infinity")))
r.append(case("t -Infinity", None, raw=json.dumps(good).replace(str(good['t']), "-Infinity")))
r.append(case("t string epoch", dict(good, t=str(now-60))))
r.append(case("t ISO string", dict(good, t="2026-12-25T03:58:00-05:00")))
r.append(case("t bool True", dict(good, t=True)))
r.append(case("rules_clean missing", {k:v for k,v in good.items() if k!="rules_clean"}))
r.append(case("finding repeat as string", dict(good, findings=[dict(good['findings'][0], repeat="2")])))
r.append(case("finding severity None", dict(good, findings=[dict(good['findings'][0], severity=None)])))
r.append(case("empty file", None, raw=""))
r.append(case("truncated half write", None, raw=json.dumps(good)[:40]))
r.append(case("t 1 h old, mtime fresh", dict(good, t=now-3600), mtime=now-5))
r.append(case("t 5 s future", dict(good, t=now+5)))
r.append(case("findings empty list fresh -> auditor", dict(good, findings=[]), expect="auditor"))
print(f"{sum(r)}/{len(r)}")
