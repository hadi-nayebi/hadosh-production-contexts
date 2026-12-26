"""Role 1 -- render wrangler (H132, Dec 25 2026). Studio render wranglers watch the
queue, catch failed/stalled/slow jobs and keep the farm busy (torchora.com
render-wrangler spec; Swaybox Lead Render Wrangler posting). Here: one machine,
one Blender slot. Plain Python, no agent; run by a hook every 5 min.

Wakes Ravi only when a condition becomes true that was not true on the last poll:
  stalled    Blender alive, render unfinished, no new done frame for
             > max(3 x whole-run s/frame, 180 s)
  slot_idle  no Blender process while in-focus work is open (running /
             scheduled / waiting_blender_admission)
  drift      whole-run finish differs from the time told to Hadi
             (promises.json kind=estimate tracks=render) by > 15 min on 2
             consecutive polls
  finished   every frame of the render target is done (assemble next)
Done frame and rate come from ops/renderstat.py (same numbers as the
dashboard). Target: ops/roles/render-target.json if present, else renderstat.TARGET.

Usage: render_wrangler.py --state FILE [--dry] [--now EPOCH] -> one JSON line
  {"decision": "wake"|"silent", "reason": str, "payload": {...}}
"""
import json, os, sys, time

ROLES = os.path.dirname(os.path.abspath(__file__))
OPS = os.path.dirname(ROLES)
sys.path.insert(0, OPS)
import renderstat, focus  # noqa: E402
from drift_check import parse_t, clock, blender_live  # noqa: E402

DRIFT_MIN, DRIFT_POLLS, STALL_X, STALL_MIN_S = 15, 2, 3.0, 180


def _load(p, d):
    try:
        return json.load(open(p))
    except (OSError, ValueError):
        return d


def target():
    return dict(renderstat.TARGET, **_load(os.path.join(ROLES, "render-target.json"), {}))


def evaluate(now, live, rp, reg, promises, state):
    """Pure: returns (active {key: text}, new_state_fields)."""
    active, streak = {}, dict(state.get("drift_streak", {}))
    done, total = rp.get("done", 0), rp.get("total", 0)
    rate, last = rp.get("s_per_frame"), rp.get("last_frame_t")
    unit = rp.get("unit", "?")
    if total and done >= total:
        active[f"finished:{unit}"] = f"Render {unit} finished: {done} of {total} frames done. Assemble now."
    elif live and last:
        limit = max(STALL_X * (rate or 0), STALL_MIN_S)
        if now - last > limit:
            active[f"stalled:{unit}"] = (f"Render {unit} stalled: no new done frame for {(now - last) / 60:.1f} min "
                                         f"(limit {limit / 60:.1f} min), {done} of {total} done.")
    if not live:
        allowed = focus.focus_units(reg)
        open_f = [j["id"] for j in reg.get("jobs", []) if j.get("status") in ("running", "scheduled", "waiting_blender_admission")
                  and focus.in_focus(j, allowed)]
        if open_f:
            active["slot_idle"] = f"Blender slot idle while {len(open_f)} in-focus jobs are open (e.g. {', '.join(open_f[:3])})."
    seen = set()
    for p in promises.get("items", []):
        if p.get("kind") != "estimate" or p.get("tracks") != "render" or p.get("status") == "closed":
            continue
        told, fin = parse_t(p.get("told_finish")), rp.get("finish")
        key = f"drift:{p.get('id')}@{p.get('told_finish')}"
        seen.add(key)
        if told and fin and done < total and abs(fin - told) / 60 > DRIFT_MIN:
            streak[key] = streak.get(key, 0) + 1
            if streak[key] >= DRIFT_POLLS:
                active[key] = (f"Finish drift: told Hadi ~{clock(told)}, whole-run finish now ~{clock(fin)} "
                               f"({clock(rp.get('finish_lo'))}-{clock(rp.get('finish_hi'))}), {streak[key]} polls in a row.")
        else:
            streak[key] = 0
    streak = {k: v for k, v in streak.items() if k in seen and v}
    return active, {"drift_streak": streak}


def main(argv):
    sp = argv[argv.index("--state") + 1] if "--state" in argv else os.path.join(ROLES, "state", "render-wrangler.json")
    now = float(argv[argv.index("--now") + 1]) if "--now" in argv else time.time()
    dry = "--dry" in argv
    t0 = time.time()
    state = _load(sp, {})
    rp = renderstat.progress(target())
    reg = _load(os.path.join(OPS, "jobs.json"), {"jobs": []})
    active, upd = evaluate(now, blender_live(), rp, reg, _load(os.path.join(OPS, "promises.json"), {}), state)
    new = sorted(set(active) - set(state.get("active", [])))
    payload = dict(new=new, active=active, done=rp.get("done"), total=rp.get("total"),
                   s_per_frame=rp.get("s_per_frame"), finish=clock(rp.get("finish")),
                   finish_range=f"{clock(rp.get('finish_lo'))}-{clock(rp.get('finish_hi'))}", run_s=round(time.time() - t0, 2))
    if not dry:
        os.makedirs(os.path.dirname(sp), exist_ok=True)
        json.dump(dict(state, active=sorted(active), t=now, **upd), open(sp, "w"))
    if new:
        print(json.dumps(dict(decision="wake", reason=" | ".join(active[k] for k in new), payload=payload)))
    else:
        print(json.dumps(dict(decision="silent", reason=f"no new condition ({len(active)} still active)", payload=payload)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
