#!/usr/bin/env python3
"""Combined day view. Usage: python3 daily.py [YYYY-MM-DD]  (default today, America/New_York)
Output: files/dashboard/daily-YYYY-MM-DD.png
Sources: plan.json (+ git history fill), workers.json + history.jsonl samples, git history of asks-ledger.md
and runs/*.json for work debt over time, lessons.md for the day's lessons, performance.py for the job review."""
import os, sys, re, json, time, textwrap, datetime as dt
from dashstyle import *
import matplotlib.pyplot as plt
import history_src as H
import performance as P

OPS = H.OPS
GOAL = os.path.dirname(os.path.dirname(OPS))


def debt_series(t0, t1):
    pts = {}
    for ct, sha in H.commits("asks-ledger.md"):
        if t0 <= ct < t1:
            pts[ct] = H.parse_ledger_text(H.show(sha, "asks-ledger.md"))
    for rt, r, p in H.run_files():
        if t0 <= rt < t1 and rt not in pts:
            pts[rt] = r["ledger"]["rows"]
    return sorted(pts.items())


def lessons_for(day):
    out = []
    p = os.path.join(OPS, "lessons.md")
    if os.path.exists(p):
        for line in open(p):
            if line.startswith(f"- {day.isoformat()}"):
                out.append(line[2 + len(day.isoformat()) + 1:].strip(" :"))
    return out


def main():
    day = dt.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else dt.datetime.now(TZ).date()
    t0, t1 = P.day_bounds(day)
    now = min(time.time(), t1)
    perf = P.compute(day, now)
    plan = P.fill_from_git(json.load(open(os.path.join(OPS, "plan.json"))))
    blocks = [b for b in plan["blocks"] if b.get("started_at") and b["started_at"] < t1
              and (b.get("finished_at") or now) >= t0]
    blocks.sort(key=lambda b: b["started_at"])
    hist = [h for h in H.load_history() if t0 <= h["t"] < t1]
    workers = json.load(open(os.path.join(OPS, "workers.json")))["workers"]
    workers = [w for w in workers if (w.get("started_at") or 0) < t1 and (w.get("finished_at") or now) >= t0]
    debt = debt_series(t0, t1)
    lessons = lessons_for(day)
    starts = [b["started_at"] for b in blocks] + [h["t"] for h in hist] + [w.get("started_at") or now for w in workers]
    x0 = max(t0, min(starts) - 900) if starts else t0
    x1 = now + 900
    span = x1 - x0

    n, nw = max(len(blocks), 1), max(len(workers), 1)
    lh = sum(0.27 * (textwrap.fill(l, 95).count('\n') + 1) + 0.15 for l in (lessons or ['x']))
    hts = [1.6, 0.55 * n + 1.6, 0.7 * nw + 1.4, 5.6, 3.4, 1.2 + lh, 3.6]
    fig = plt.figure(figsize=(10.8, sum(hts) + 0.6), dpi=100, facecolor=BG)
    gs = fig.add_gridspec(len(hts), 1, height_ratios=hts, hspace=0, left=0.33, right=0.96, top=0.99, bottom=0.01)
    FH = fig.get_figheight()

    def title(ax, text, sub=None, left=0.05):
        p = ax.get_position()
        fig.text(left, p.y1 + 0.55 / FH, text, fontsize=24, fontweight="bold", color=INK, va="bottom")
        if sub:
            fig.text(left, p.y1 + 0.15 / FH, sub, fontsize=14, color=MUTED, va="bottom")

    def squeeze(ax, top=1.2, bottom=0.5):
        p = ax.get_position()
        ax.set_position([p.x0, p.y0 + bottom / FH, p.width, p.height - (top + bottom) / FH])

    # header
    ax = fig.add_subplot(gs[0]); ax.axis("off"); ax.set_position([0.05, ax.get_position().y0, 0.91, ax.get_position().height])
    done = sum(b["status"] == "done" for b in blocks)
    ax.text(0, 0.72, f"Day view · {day.strftime('%a %b %-d, %Y')}", fontsize=32, fontweight="bold", color=INK, transform=ax.transAxes)
    peak_mem = max([h.get("mem_pct") or 0 for h in hist] + [0]); peak_r = max([h.get("renders", 0) for h in hist] + [0])
    items = [(f"{len(blocks)} blocks · {done} done", "#E8E2D0", INK), (f"{len(workers)} workers", "#5F5F5F", "white"),
             (f"peak memory {peak_mem:.0f}%", OVER_C if peak_mem >= 100 else MEM_C, "white" if peak_mem >= 100 else INK),
             (f"peak renders {peak_r}", OVER_C if peak_r > 1 else CPU_C, "white"), (f"{len(lessons)} lessons", "#7B3FA0", "white")]
    pills(ax, 0, 0.2, items, fs=15)

    # blocks timeline
    ax = fig.add_subplot(gs[1], facecolor=PANEL); squeeze(ax, 1.5)
    title(ax, "Blocks across the day", "Colour = job type. Solid = done, striped = still running, red X = blocked.")
    ax.set_ylim(-0.7, n - 0.3); ax.set_xlim(d2n(x0), d2n(x1))   # limits first, so block_bar keeps its word on the picture
    for i, b in enumerate(blocks):
        y = n - 1 - i
        tys = types_of(b)
        e = b.get("finished_at") or now
        block_bar(ax, y, b["started_at"], e, tys, b["status"] if b["status"] != "waiting" else "running", now, h=0.6)
        type_markers(ax, y, tys)
        ax.text(-0.012 - 0.022 * len(tys), y, f"{b['id']}  {b['title'][:26]}", transform=ax.get_yaxis_transform(),
                ha="right", va="center", fontsize=14, color=INK)
    ax.set_ylim(-0.7, n - 0.3); ax.set_xlim(d2n(x0), d2n(x1)); ax.set_yticks([]); time_axis(ax, span)
    ax.axvline(d2n(now), color="#B02A2A", lw=2)

    # workers
    ax = fig.add_subplot(gs[2], facecolor=PANEL); squeeze(ax, 1.3)
    title(ax, "Workers across the day", "Pale = alive. Dark = seen working in a 15-minute sample.")
    for i, w in enumerate(workers):
        y = nw - 1 - i
        t = types_of(w); col = TYPES[t[0]][0]
        s = w.get("started_at") or now; e = w.get("finished_at") or now
        ax.barh(y, (e - s) / 86400, left=d2n(s), height=0.4, color=col, alpha=0.3, edgecolor=col)
        for h in hist:
            if any(x["name"] == w["name"] for x in h.get("workers", [])):
                ax.barh(y, 900 / 86400, left=d2n(h["t"] - 450), height=0.4, color=col, alpha=0.9)
        type_markers(ax, y, t)
        ax.text(-0.012 - 0.022 * len(t), y, w["name"], transform=ax.get_yaxis_transform(), ha="right", va="center",
                fontsize=15, color=INK, fontweight="bold")
    ax.set_ylim(-0.6, nw - 0.4); ax.set_xlim(d2n(x0), d2n(x1)); ax.set_yticks([]); time_axis(ax, span)

    # resources
    sub = gs[3].subgridspec(2, 1, height_ratios=[3, 1.3], hspace=0.15)
    ax = fig.add_subplot(sub[0], facecolor=PANEL); squeeze(ax, 1.3, 0)
    title(ax, "CPU, memory and renders", "100% = the 1.5-core budget and 6 GB. Orange-red = over budget.")
    ax2 = fig.add_subplot(sub[1], facecolor=PANEL, sharex=ax); squeeze(ax2, 0.1, 0.6)
    resources(ax, ax2, hist, span)
    ax.set_xlim(d2n(x0), d2n(x1))

    # debt over time
    ax = fig.add_subplot(gs[4], facecolor=PANEL); squeeze(ax, 1.3)
    title(ax, "Work debt over the day", "Asks from Hadi by status at each saved state (git or run archive).")
    if debt:
        xs = [d2n(t) for t, _ in debt]
        bottom = [0] * len(debt)
        for key, col, mk, word in reversed(LEDGER):
            vals = [sum(r["status"] == key for r in rows) for _, rows in debt]
            ax.bar(xs, vals, bottom=bottom, width=4 / 1440, color=col, edgecolor="white", label=word)
            bottom = [a + b for a, b in zip(bottom, vals)]
        d_ = [sum(r["status"] == "DEBT" for r in rows) for _, rows in debt]
        ax.text(1.0, 1.02, f"DEBT now: {d_[-1]}", transform=ax.transAxes, ha="right", fontsize=15, fontweight="bold",
                color="#C62828" if d_[-1] else "#00664A")
        ax.legend(loc="upper left", fontsize=12, ncol=5, frameon=False)
        ax.set_ylim(0, max(bottom) * 1.7 + 1)
    else:
        ax.text(0.02, 0.5, "No saved ledger states yet for this day.", transform=ax.transAxes, fontsize=16)
    ax.set_xlim(d2n(x0), d2n(x1)); ax.set_ylabel("asks", fontsize=14); time_axis(ax, span)

    # lessons
    ax = fig.add_subplot(gs[5]); ax.axis("off"); ax.set_position([0.05, ax.get_position().y0, 0.91, ax.get_position().height])
    ax.text(0, 1.0, "Lessons learned today", fontsize=24, fontweight="bold", color=INK, transform=ax.transAxes, va="top")
    H5 = ax.get_position().height * FH
    y = 1 - 0.7 / H5
    for l in lessons or ["None recorded yet."]:
        txt = textwrap.fill(l, 95)
        ax.text(0.01, y, "• " + txt, fontsize=13, color=INK, transform=ax.transAxes, va="top")
        y -= (0.27 * (txt.count("\n") + 1) + 0.15) / H5

    # performance summary
    ax = fig.add_subplot(gs[6]); ax.axis("off"); ax.set_position([0.05, ax.get_position().y0, 0.91, ax.get_position().height])
    ax.text(0, 1.0, "Job performance (full review: performance-" + day.isoformat() + ".png)", fontsize=20,
            fontweight="bold", color=INK, transform=ax.transAxes, va="top")
    H6 = ax.get_position().height * FH
    y = 1 - 0.7 / H6
    for t, v in perf["by_type"].items():
        col, mk, word = TYPES[t]
        ax.plot([0.012], [y - 0.1 / H6], marker=mk, color=col, markersize=12, transform=ax.transAxes, markeredgecolor=INK)
        ax.text(0.03, y, f"{word}: {v['n']} blocks · {v['total_actual']:.0f} min actual vs {v['total_est']:.0f} planned · median {v['median_actual']:.0f} min",
                fontsize=14, color=INK, transform=ax.transAxes, va="top")
        y -= 0.42 / H6
    if perf["worst"]:
        w0 = perf["worst"][0]
        ax.text(0, y - 0.05 / H6, f"Worst overrun: {w0['id']} {w0['title']} — {w0['actual_min']:.0f} min vs {w0['est_min']} planned",
                fontsize=14, color=OVER_C, fontweight="bold", transform=ax.transAxes, va="top")

    out = os.path.join(GOAL, "files", "dashboard", f"daily-{day.isoformat()}.png")
    fig.savefig(out, facecolor=BG); plt.close(fig)
    print(out)


if __name__ == "__main__":
    main()
