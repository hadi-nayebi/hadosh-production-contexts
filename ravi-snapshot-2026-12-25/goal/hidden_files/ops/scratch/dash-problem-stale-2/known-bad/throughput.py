"""THROUGHPUT: is system work paying off in faster video work? (Hadi, Dec 25 2026
02:14, H132: system work is allowed only while it shows measured progress --
more video jobs processed, faster -- not paperwork.)

Kanban flow metrics computed from jobs.json timestamps only:
  video_done / video_per_h   video jobs done (right-way reviewed) in the window;
                             code-done is reported apart as awaiting_review
  lead_med_min               median launch -> finished minutes of those jobs
  fix_turn_med_min           median fix start -> verified (its reviewer's finish) for
                             fix/redo video builds verified in the window
  unit_focus_to_render_min   per unit: jobs.json focus.starts[unit] -> RENDER-<U> start
                             (Unit 1 baseline 97 min: 00:06 -> 01:43 Dec 25); takt_min
                             render start -> next unit's render start
  defects_pre_hadi           shortcut verdicts reached by reviews in the window
  defects_by_hadi            Hadi requests in the window tagged defect: true by the
                             request clerk; untagged ones are shown as unknown
  rework                     redo jobs (redo_of) registered in the window
  system_job_min / system_done  system work in the window (job-minutes overlap)
Verdict per window vs the previous window: improving | flat_or_worse |
insufficient; cut_system when video throughput was flat or worse for 2 windows
in a row while system jobs ran in both -> the process-reviewer orders Ravi to
cut system jobs to the one aimed at the measured bottleneck.

Series: throughput.jsonl (one line per process-reviewer window). Only the
process-reviewer appends (--append); the coordinator reports (--report) the
open window without appending.

Usage: python3 throughput.py [--report|--append] [--now EPOCH] [--json]
"""
import json, os, re, statistics, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import focus  # noqa: E402
from drift_check import parse_t, clock  # noqa: E402

SERIES = os.path.join(HERE, "throughput.jsonl")
REBUILD_ERA = parse_t("2026-12-25T00:06")
U1_BASELINE_MIN = 97.0
DEFAULT_WINDOW_S = 2 * 3600
IMPROVE = 0.10        # >10 % better on jobs/hour or lead time = improving
DEFECT_RE = re.compile(r"\b(wrong|defect|broken|bug|reject|mistake|not right|glitch|jump|slant|misalign|off[- ]cent)", re.I)
FINISHED = ("done",)   # Hadi's Definition of Done: done only after a right-way review; code-done is WIP (REV-ROLES defect 5)


def t_start(j):
    return parse_t(j.get("started_at") or j.get("started"))


def t_finish(j):
    return parse_t(j.get("finished_at") or j.get("finished") or j.get("closed_at"))


def t_created(j):
    return parse_t(j.get("created_at") or j.get("created") or j.get("registered_at")) or t_start(j)


def _med(xs):
    return round(statistics.median(xs), 1) if xs else None


def compute(reg, t0, t1):
    jobs = reg.get("jobs", [])
    byid = {j.get("id"): j for j in jobs}
    kind = {j.get("id"): focus.job_kind(j, reg) for j in jobs}
    vfin = [j for j in jobs if kind[j["id"]] == "video" and j.get("status") in FINISHED
            and t_finish(j) and t0 < t_finish(j) <= t1]
    leads = [(t_finish(j) - t_start(j)) / 60 for j in vfin if t_start(j) and t_finish(j) >= t_start(j)]
    # fix turnaround: fix/redo video build -> its reviewer's finish
    turns = []
    for j in jobs:
        if kind[j["id"]] != "video":
            continue
        is_fix = bool(j.get("redo_of")) or re.search(r"FIX|REDO", str(j.get("id", "")).upper()) \
            or re.match(r"\s*(fix|redo)\b", str(j.get("task") or ""), re.I)
        rv = byid.get(j.get("reviewed_by"))
        if not is_fix or not rv or not t_start(j) or not t_finish(rv):
            continue
        if t0 < t_finish(rv) <= t1 and "right" in str(j.get("method_verdict") or "").lower():
            turns.append((t_finish(rv) - t_start(j)) / 60)
    # defects caught before Hadi: shortcut verdicts reached in the window
    pre = 0
    for j in jobs:
        if "shortcut" not in str(j.get("method_verdict") or "").lower():
            continue
        rv = byid.get(j.get("reviewed_by"))
        tv = t_finish(rv) if rv else t_finish(j)
        if tv and t0 < tv <= t1:
            pre += 1
    by_hadi, defect_unknown = 0, 0
    for r in reg.get("requests", []):
        if str(r.get("from", "hadi")).lower() != "hadi":
            continue
        tr = parse_t(r.get("time"))
        if tr and t0 < tr <= t1:
            if r.get("defect") is True:      # tagged by the request clerk (REV-ROLES defect 7)
                by_hadi += 1
            elif r.get("defect") is None:
                defect_unknown += 1          # untagged: unknown, shown, never counted
    rework = sum(1 for j in jobs if j.get("redo_of") and t_created(j) and t0 < t_created(j) <= t1)
    # system work in the window
    sys_min, sys_done = 0.0, 0
    for j in jobs:
        if kind[j["id"]] != "system" or not t_start(j):
            continue
        a = max(t_start(j), t0)
        b = min(t_finish(j) or (t1 if j.get("status") == "running" else t_start(j)), t1)
        if b > a:
            sys_min += (b - a) / 60
        if j.get("status") in FINISHED and t_finish(j) and t0 < t_finish(j) <= t1:
            sys_done += 1
    # unit focus start -> render start (REV-ROLES defect 6): measured from
    # jobs.json focus.starts[unit] (when the unit became the focus), never from
    # prep jobs run during the previous unit's focus. Takt = render start ->
    # next unit's render start.
    units, rstart = {}, {}
    for j in jobs:
        # a full-unit render job: id RENDER*, exactly one unit, started in the rebuild era, not superseded
        us = focus.item_units(j)
        if not str(j.get("id", "")).upper().startswith("RENDER") or len(us) != 1 or not t_start(j) \
                or t_start(j) < REBUILD_ERA or j.get("status") == "superseded":
            continue
        u = next(iter(us))
        rstart[u] = min(rstart.get(u, t_start(j)), t_start(j))
    for u, rs in rstart.items():
        fs = focus.focus_start(reg, u)
        if fs and rs >= fs:
            units[u] = round((rs - fs) / 60, 1)
    units.setdefault("U1", U1_BASELINE_MIN)
    order = sorted(rstart, key=lambda u: int(u[1:]))
    takt = {f"{a}->{b}": round((rstart[b] - rstart[a]) / 60, 1) for a, b in zip(order, order[1:])}
    awaiting = [j["id"] for j in jobs if kind[j["id"]] == "video" and j.get("status") == "code-done"]
    hours = max((t1 - t0) / 3600, 1e-9)
    waiting = [j["id"] for j in jobs if j.get("status") == "waiting_blender_admission" and kind[j["id"]] == "video"]
    lead = _med(leads)
    bottleneck = (f"Blender slot admission ({len(waiting)} video jobs waiting)" if waiting
                  else (f"video lead time (median {lead} min)" if lead else "no video flow measured"))
    return dict(window_start=t0, window_end=t1, hours=round(hours, 2),
                video_done=len(vfin), video_per_h=round(len(vfin) / hours, 2), lead_med_min=lead,
                fix_turn_med_min=_med(turns), fix_n=len(turns),
                unit_focus_to_render_min=units, u1_baseline_min=U1_BASELINE_MIN,
                defects_pre_hadi=pre, defects_by_hadi=by_hadi, defects_untagged=defect_unknown, rework=rework,
                awaiting_review=len(awaiting), takt_min=takt,
                system_job_min=round(sys_min, 1), system_done=sys_done, bottleneck=bottleneck)


def flat_or_worse(cur, prev):
    """Video throughput did not improve: jobs/hour not >10 % up AND lead time not >10 % down."""
    up = cur["video_per_h"] > prev["video_per_h"] * (1 + IMPROVE) and cur["video_done"] > 0
    faster = (cur.get("lead_med_min") is not None and prev.get("lead_med_min") is not None
              and cur["lead_med_min"] < prev["lead_med_min"] * (1 - IMPROVE))
    return not (up or faster)


def judge(cur, history):
    """history: earlier windows, oldest first. Adds `vs_prev` and `verdict`."""
    if not history:
        cur["vs_prev"], cur["verdict"] = None, "insufficient"
        return cur
    prev = history[-1]
    fw = flat_or_worse(cur, prev)
    cur["vs_prev"] = "flat_or_worse" if fw else "improving"
    cur["verdict"] = cur["vs_prev"]
    if fw and prev.get("vs_prev") == "flat_or_worse" and cur["system_job_min"] > 0 and prev.get("system_job_min", 0) > 0:
        cur["verdict"] = "cut_system"
        cur["order"] = (f"DO NOW: Ravi cut system jobs to the one aimed at the measured bottleneck ({cur['bottleneck']}); "
                        "stop or hold the others with reason \"THROUGHPUT flat 2 windows\". Done when 1 system job runs "
                        "and the next window's video_per_h or lead time is >10% better.")
    return cur


def read_series(path=SERIES):
    try:
        return [json.loads(l) for l in open(path) if l.strip()]
    except (OSError, ValueError):
        return []


def window(now=None, path=SERIES, reg=None):
    now = now or time.time()
    hist = read_series(path)
    t0 = hist[-1]["window_end"] if hist else now - DEFAULT_WINDOW_S
    reg = reg if reg is not None else json.load(open(os.path.join(HERE, "jobs.json")))
    cur = compute(reg, t0, now)
    cur["t"] = now
    return judge(cur, hist), hist


def line(c):
    u = c["unit_focus_to_render_min"]
    us = ", ".join(f"{k} {v:.0f} min" for k, v in sorted(u.items()))
    return (f"Throughput ({clock(c['window_start'])}-{clock(c['window_end'])}): {c['video_done']} video jobs done "
            f"({c['video_per_h']}/h), lead time median {c['lead_med_min'] if c['lead_med_min'] is not None else '-'} min, "
            f"fix turnaround {c['fix_turn_med_min'] if c['fix_turn_med_min'] is not None else '-'} min; "
            f"focus→render {us} (Unit 1 baseline 97); awaiting review {c.get('awaiting_review', 0)}; defects caught before Hadi {c['defects_pre_hadi']} vs by Hadi "
            f"{c['defects_by_hadi']} (+{c.get('defects_untagged', 0)} untagged, unknown); rework {c['rework']}; system work {c['system_job_min']:.0f} job-min. "
            f"Verdict: {c['verdict']}.")


def main(argv):
    now = float(argv[argv.index("--now") + 1]) if "--now" in argv else None
    cur, _ = window(now)
    if "--append" in argv:
        with open(SERIES, "a") as f:
            f.write(json.dumps(cur) + "\n")
    print(json.dumps(cur, indent=1) if "--json" in argv else line(cur))
    if cur.get("order"):
        print(cur["order"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
