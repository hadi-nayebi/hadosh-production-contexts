#!/usr/bin/env python3
"""Daily job-performance review.
Usage: python3 performance.py [YYYY-MM-DD]   (default: today, America/New_York)
Outputs: files/dashboard/performance-YYYY-MM-DD.png and hidden_files/ops/perf/performance-YYYY-MM-DD.csv
Per block: type, worker, estimate vs actual minutes, wait before start (after its last dependency finished).
Per type: count, total and median actual, total estimate, overrun. Render share of the CPU budget. Worst overruns.
Block times: plan.json at the latest git commit (main source after 01:13 EST Dec 23), filled from git history
(first commit showing running/done) where a block has no evidence time; *_approx marks inferred times."""
import os, sys, csv, json, time, statistics as st, datetime as dt
from dashstyle import *
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import history_src as H

OPS = H.OPS
GOAL = os.path.dirname(os.path.dirname(OPS))
BUDGET = 150.0   # % = 1.5 cores


def day_bounds(day):
    d0 = dt.datetime.combine(day, dt.time(0, 0), TZ)
    return int(d0.timestamp()), int((d0 + dt.timedelta(days=1)).timestamp())


def latest_plan():
    head = H._git("rev-parse", "HEAD").strip()
    disk = json.load(open(os.path.join(OPS, "plan.json")))
    return disk, head


def fill_from_git(plan):
    """For blocks without times, take the first commit where git saw them running / done."""
    seen_run, seen_done = {}, {}
    for ct, sha in H.commits("plan.json"):
        try:
            p = json.loads(H.show(sha, "plan.json"))
        except Exception:
            continue
        for b in p.get("blocks", []):
            if b.get("status") in ("running", "done", "blocked"):
                seen_run.setdefault(b["id"], ct)
            if b.get("status") == "done":
                seen_done.setdefault(b["id"], ct)
    for b in plan["blocks"]:
        if not b.get("started_at") and b["id"] in seen_run:
            b["started_at"] = seen_run[b["id"]]; b["started_src"] = "git: first commit running"; b["started_approx"] = True
        if b.get("status") == "done" and not b.get("finished_at") and b["id"] in seen_done:
            b["finished_at"] = seen_done[b["id"]]; b["finished_src"] = "git: first commit done"; b["finished_approx"] = True
    return plan


def compute(day=None, now=None):
    now = now or time.time()
    day = day or dt.datetime.now(TZ).date()
    t0, t1 = day_bounds(day)
    plan, head = latest_plan()
    plan = fill_from_git(plan)
    blocks = {b["id"]: b for b in plan["blocks"]}
    rows = []
    for b in plan["blocks"]:
        s, f = b.get("started_at"), b.get("finished_at")
        if not s:
            continue
        end = f or min(now, t1)
        if end < t0 or s >= t1:
            continue
        dep_f = [blocks[d].get("finished_at") for d in b.get("depends_on", []) if d in blocks and blocks[d].get("finished_at")]
        wait = (s - max(dep_f)) / 60 if dep_f and max(dep_f) <= s else None
        est = b.get("est_minutes")
        act = (end - s) / 60
        rows.append(dict(id=b["id"], title=b["title"], type="+".join(types_of(b)), main_type=types_of(b)[0],
                         worker=b.get("worker", ""), status=b["status"], est_min=est, actual_min=round(act, 1),
                         over_min=round(act - est, 1) if est else None, ratio=round(act / est, 2) if est else None,
                         wait_min=round(wait, 1) if wait is not None else None,
                         started=ts(s).strftime("%H:%M"), finished=ts(f).strftime("%H:%M") if f else "(running)",
                         approx=bool(b.get("started_approx") or b.get("finished_approx")),
                         started_before_day=s < t0))
    by_type = {}
    for t in TYPES:
        r = [x for x in rows if x["main_type"] == t]
        if not r:
            continue
        acts = [x["actual_min"] for x in r]
        ests = [x["est_min"] or 0 for x in r]
        by_type[t] = dict(n=len(r), total_actual=round(sum(acts), 1), median_actual=round(st.median(acts), 1),
                          total_est=round(sum(ests), 1), over=round(sum(acts) - sum(ests), 1),
                          median_wait=round(st.median([x["wait_min"] for x in r if x["wait_min"] is not None]), 1)
                          if any(x["wait_min"] is not None for x in r) else None)
    hist = [h for h in H.load_history() if t0 <= h["t"] < t1]
    rshare = None
    if hist:
        rend = []
        for h in hist:
            rc = sum(p.get("cpu_pct", 0) for p in h.get("procs", []) if p.get("comm", "").startswith(("blender", "ffmpeg")))
            rend.append(rc)
        rshare = dict(samples=len(hist), with_render=sum(1 for h in hist if h.get("renders", 0) > 0),
                      mean_render_cpu_pct_of_budget=round(st.mean(rend) / BUDGET * 100, 1),
                      mean_total_cpu_pct_of_budget=round(st.mean([h.get("cpu_live_pct") or 0 for h in hist]), 1),
                      over_mem_samples=sum(1 for h in hist if (h.get("mem_pct") or 0) >= 100))
    worst = sorted([x for x in rows if x["over_min"] is not None], key=lambda x: -x["over_min"])[:5]
    return dict(day=str(day), rows=rows, by_type=by_type, render=rshare, worst=worst, git_head=head[:7])


def write_csv(res):
    os.makedirs(os.path.join(OPS, "perf"), exist_ok=True)
    p = os.path.join(OPS, "perf", f"performance-{res['day']}.csv")
    keys = ["id", "title", "type", "worker", "status", "est_min", "actual_min", "over_min", "ratio", "wait_min",
            "started", "finished", "approx", "started_before_day"]
    with open(p, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys, extrasaction="ignore")
        w.writeheader(); w.writerows(res["rows"])
        fh.write("\n# per type\n")
        for t, v in res["by_type"].items():
            fh.write(f"# {t}," + ",".join(f"{k}={x}" for k, x in v.items()) + "\n")
        if res["render"]:
            fh.write("# render," + ",".join(f"{k}={x}" for k, x in res["render"].items()) + "\n")
    return p


def draw(res, out):
    rows = sorted(res["rows"], key=lambda x: (list(TYPES).index(x["main_type"]), x["id"]))
    n = len(rows)
    fig = plt.figure(figsize=(10.8, 6.5 + 0.55 * n + 4.6), dpi=100, facecolor=BG)
    H_ = fig.get_figheight()
    fig.text(0.05, 1 - 0.55 / H_, f"Job performance · {dt.date.fromisoformat(res['day']).strftime('%a %b %-d')}",
             fontsize=32, fontweight="bold", color=INK)
    tot_a = sum(x["actual_min"] for x in rows); tot_e = sum(x["est_min"] or 0 for x in rows)
    fig.text(0.05, 1 - 1.05 / H_, f"{n} blocks · {tot_a/60:.1f} h actual vs {tot_e/60:.1f} h planned"
             + (f" · renders used {res['render']['mean_render_cpu_pct_of_budget']:.0f}% of CPU budget on average" if res["render"] else ""),
             fontsize=16, color=MUTED)
    # per-type panel
    ax = fig.add_axes([0.22, 1 - 5.6 / H_, 0.73, 3.9 / H_], facecolor=PANEL)
    fig.text(0.05, 1 - 1.55 / H_, "By job type: planned (outline) vs actual (solid), total minutes", fontsize=20,
             fontweight="bold", color=INK, va="top")
    ts_ = list(res["by_type"].items())
    for i, (t, v) in enumerate(ts_):
        y = len(ts_) - 1 - i
        col = TYPES[t][0]
        ax.barh(y + 0.17, v["total_actual"], height=0.32, color=col, edgecolor=INK, lw=0.8)
        ax.barh(y - 0.17, v["total_est"], height=0.32, facecolor=PANEL, edgecolor=col, lw=2.2, ls=(0, (4, 2)))
        ax.text(v["total_actual"] + 2, y + 0.17, f"{v['total_actual']:.0f} min actual · median {v['median_actual']:.0f}",
                va="center", fontsize=13, color=INK, fontweight="bold")
        ax.text(v["total_est"] + 2, y - 0.17, f"{v['total_est']:.0f} planned"
                + (f" · median wait {v['median_wait']:.0f}" if v["median_wait"] is not None else ""), va="center", fontsize=13, color=MUTED)
        ax.plot([-0.02], [y], marker=TYPES[t][1], color=col, markersize=13, transform=ax.get_yaxis_transform(), clip_on=False,
                markeredgecolor=INK, markeredgewidth=0.8)
        ax.text(-0.045, y, f"{t} ({v['n']})", transform=ax.get_yaxis_transform(), ha="right", va="center",
                fontsize=16, color=col, fontweight="bold")
    ax.set_yticks([]); ax.set_ylim(-0.6, len(ts_) - 0.4)
    ax.set_xlim(0, max([v["total_actual"] for _, v in ts_] + [v["total_est"] for _, v in ts_] + [1]) * 1.55)
    ax.set_xlabel("minutes", fontsize=14)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    # per-block panel
    ax = fig.add_axes([0.37, 1 - (6.9 + 0.55 * n) / H_, 0.58, 0.55 * n / H_], facecolor=PANEL)
    fig.text(0.05, 1 - 6.15 / H_, "Every block: planned (outline) vs actual (solid)", fontsize=20, fontweight="bold",
             color=INK, va="top")
    xmax = max([max(x["actual_min"], x["est_min"] or 0) for x in rows] + [1])
    for i, x in enumerate(rows):
        y = n - 1 - i
        col = TYPES[x["main_type"]][0]
        ax.barh(y, x["actual_min"], height=0.55, color=col, edgecolor=INK, lw=0.8,
                hatch="///" if x["status"] == "running" else None)
        if x["est_min"]:
            ax.barh(y, x["est_min"], height=0.55, facecolor="none", edgecolor=INK, lw=2, ls=(0, (3, 2)))
        lbl = f"{x['actual_min']:.0f}/{x['est_min'] or '?'} min"
        if x["ratio"] and x["ratio"] >= 1.5:
            lbl += f"  ×{x['ratio']:.1f} over"
        if x["status"] == "running":
            lbl += "  (still running)"
        if x["approx"]:
            lbl += "  ~"
        ax.text(max(x["actual_min"], x["est_min"] or 0) + xmax * 0.01, y, lbl, va="center", fontsize=12,
                color=OVER_C if (x["ratio"] or 0) >= 1.5 else INK, fontweight="bold" if (x["ratio"] or 0) >= 1.5 else "normal")
        ax.plot([-0.015], [y], marker=TYPES[x["main_type"]][1], color=col, markersize=10, transform=ax.get_yaxis_transform(),
                clip_on=False, markeredgecolor=INK, markeredgewidth=0.8)
        ax.text(-0.035, y, f"{x['id']}  {x['title'][:24]}", transform=ax.get_yaxis_transform(), ha="right", va="center",
                fontsize=14, color=INK)
    ax.set_yticks([]); ax.set_ylim(-0.6, n - 0.4); ax.set_xlim(0, xmax * 1.45)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    # worst overruns + render share
    y0 = 1 - (7.6 + 0.55 * n) / H_
    fig.text(0.05, y0, "Worst overruns", fontsize=20, fontweight="bold", color=INK, va="top")
    for i, x in enumerate(res["worst"][:4]):
        fig.text(0.07, y0 - (0.45 + 0.4 * i) / H_, f"{x['id']} {x['title']}: {x['actual_min']:.0f} min vs {x['est_min']} planned"
                 + (" (still running)" if x["status"] == "running" else ""), fontsize=15,
                 color=OVER_C if (x["ratio"] or 0) >= 1.5 else INK, va="top")
    if res["render"]:
        r = res["render"]
        fig.text(0.05, y0 - 2.2 / H_, f"Renders: seen in {r['with_render']} of {r['samples']} samples · renders used "
                 f"{r['mean_render_cpu_pct_of_budget']:.0f}% of the 1.5-core budget on average (all work {r['mean_total_cpu_pct_of_budget']:.0f}%) · "
                 f"memory over budget in {r['over_mem_samples']} samples", fontsize=14, color=INK, va="top", wrap=True)
    fig.text(0.05, 0.01, "~ = time inferred from file times or git. Striped = still running (measured to now).",
             fontsize=12, color=MUTED)
    fig.savefig(out, facecolor=BG); plt.close(fig)


def main():
    day = dt.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else None
    res = compute(day)
    p = write_csv(res)
    out = os.path.join(GOAL, "files", "dashboard", f"performance-{res['day']}.png")
    draw(res, out)
    print(json.dumps({"png": out, "csv": p, "by_type": res["by_type"], "render": res["render"]}, indent=1))


if __name__ == "__main__":
    main()
