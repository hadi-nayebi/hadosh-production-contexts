#!/usr/bin/env python3
"""flow_bottlenecks.py — regenerate the flow+bottleneck diagram from fresh git.

Hadi 2026-12-17 16:53 (r-1999): regenerate from fresh-git stage counts each
dashboard refresh and land it. Counts come ONLY from demand_stat.py --json at
a pinned ref (same head printed on the diagram); nothing is typed in.
Stages per side: minted -> approved (2 checks) -> ready to pick (claimable)
-> running -> waiting review (submitted) -> done; held/not-ready branch;
stars/graduated merge at the bottom. Bottleneck callouts are computed from
the same counts (largest ready->running drop, done asymmetry, waiting pile,
held+pending pile), never hardcoded.

Usage:
  flow_bottlenecks.py [--ref FETCH_HEAD] [--out PNG] [--counts-out JSON]
  flow_bottlenecks.py selftest   # planted check: sidecar counts == demand_stat
                                  # --json at the same ref, canvas <=1800x3360
Default out: plans/job_types/_dashboard/flow-bottlenecks-<YYYYMMDD-HHMM>.png
(the dashboard PNG home on muse/sz-jobs) + .counts.json sidecar.
Wired into trend_dash.py main() so every dashboard refresh regenerates it.
"""
import json, os, subprocess, sys, datetime as dt

PLANS = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ROOT = os.path.dirname(PLANS)
DEMAND = os.path.join(PLANS, "core/jobs/demand_stat.py")
OUTDIR = os.path.join(PLANS, "job_types/_dashboard")


def counts(ref="FETCH_HEAD"):
    r = subprocess.run([sys.executable, DEMAND, "--ref", ref, "--json"],
                       capture_output=True, text=True, cwd=ROOT)
    if r.returncode != 0:
        raise SystemExit(f"demand_stat failed rc={r.returncode}: {r.stderr.strip()[-300:]}")
    return json.loads(r.stdout)


def stage(d, k):
    return int(d.get(k, 0) or 0)


def draw(C, out_png):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
    R, N = C["sides"]["ravi"], C["sides"]["noema"]
    head, when = C["ref"][0], C["ref"][1]
    est = dt.datetime.fromisoformat(when.replace("Z", "+00:00")).astimezone(
        dt.timezone(dt.timedelta(hours=-5))).strftime("%H:%M EST")
    W, H = 12, 20
    fig = plt.figure(figsize=(W, H), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
    BG = "#101418"; fig.patch.set_facecolor(BG)
    TXT, MUT, GRN, RED, AMB, BLU, PUR = "#f2f2f2", "#9aa4ad", "#3fbf6f", "#e5484d", "#f0a33a", "#4a9eff", "#b48cff"

    def box(x, y, w, h, label, n, col, sub=None):
        ax.add_patch(FancyBboxPatch((x - w/2, y - h/2), w, h,
                     boxstyle="round,pad=0.02,rounding_size=0.18", fc=col + "33", ec=col, lw=3))
        ax.text(x, y + 0.14, str(n), ha="center", va="center", fontsize=34, color=TXT, weight="bold")
        ax.text(x, y - 0.42, label, ha="center", va="center", fontsize=17, color=TXT)
        if sub:
            ax.text(x, y - 0.78, sub, ha="center", va="center", fontsize=13, color=MUT)

    def arrow(x1, y1, x2, y2, col=MUT, lw=3):
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=26, color=col, lw=lw))

    ax.text(W/2, 19.35, "Section Zero · job flow & bottlenecks", ha="center", fontsize=30, color=TXT, weight="bold")
    ax.text(W/2, 18.8, f"PDF-chain test jobs · fresh git {head} · {est} · demand_stat counts",
            ha="center", fontsize=16, color=MUT)
    ax.text(2.6, 18.05, "RAVI side", ha="center", fontsize=22, color=BLU, weight="bold")
    ax.text(9.4, 18.05, "NOEMA side", ha="center", fontsize=22, color=PUR, weight="bold")
    ys = dict(minted=16.8, approved=14.2, claimable=11.9, running=9.6, submitted=7.3, done=5.0)
    stages = [("minted", "minted"), ("approved", "approved (2 checks)"), ("claimable", "ready to pick"),
              ("running", "running"), ("submitted", "waiting review"), ("done", "done")]

    def col_for(d, k):
        if k == "claimable" and stage(d, k) >= 10 and stage(d, "running") <= 3: return RED
        if k == "running" and stage(d, k) < 3: return RED
        if k == "done" and stage(d, k) == 0: return RED
        if k == "submitted" and stage(d, k) >= 5: return AMB
        return GRN

    for x, d in ((2.6, R), (9.4, N)):
        prev = None
        for k, lab in stages:
            box(x, ys[k], 3.2, 1.7, lab, stage(d, k), col_for(d, k))
            if prev: arrow(x, ys[prev] - 0.9, x, ys[k] + 0.9)
            prev = k
        ax.text(x, 15.45, f"held {stage(d,'held')}  ·  not ready {stage(d,'pending')}",
                ha="center", va="center", fontsize=15, color=AMB, weight="bold")

    box(6.0, 2.3, 4.6, 1.8, "stars (both sides done, same round)", C["stars"],
        RED if min(stage(R, "done"), stage(N, "done")) == 0 else GRN,
        f"graduated {C['graduated']} · pairs {C['pairs']} · ledger {C.get('ledger_age','?')} old")
    arrow(2.6, 4.1, 4.6, 3.25); arrow(9.4, 4.1, 7.4, 3.25)

    calls = []
    for name, d in (("Ravi", R), ("Noema", N)):
        if stage(d, "claimable") >= 10 and stage(d, "running") <= 3:
            calls.append((10.75, f"{name} picks too few:\n{stage(d,'claimable')} ready → {stage(d,'running')} running"))
        if stage(d, "done") == 0:
            calls.append((5.0, f"{name} done = 0\n→ no star can form"))
        if stage(d, "submitted") >= 5:
            calls.append((7.3, f"{stage(d,'submitted')} {name} jobs wait\nfor review"))
    held_tot = stage(R, "held") + stage(N, "held"); pend_tot = stage(R, "pending") + stage(N, "pending")
    calls.append((15.5, f"{held_tot} held + {pend_tot} not ready\n(stamps, pass 2, deps)"))
    seen = set()
    for y, t in calls:
        if y in seen: continue
        seen.add(y)
        ax.text(6.0, y, t, ha="center", va="center", fontsize=13, color=TXT,
                bbox=dict(boxstyle="round,pad=0.35", fc=RED + "55", ec=RED, lw=2))
    ax.text(W/2, 0.75, "green = flowing   red = bottleneck   amber = held / waiting",
            ha="center", fontsize=14, color=MUT)
    fig.savefig(out_png, facecolor=BG)
    plt.close(fig)
    return out_png


def main(argv):
    if argv and argv[0] == "selftest":
        C = counts()
        stamp = dt.datetime.now(dt.timezone(dt.timedelta(hours=-5))).strftime("%Y%m%d-%H%M")
        out = os.path.join(OUTDIR, f"flow-bottlenecks-{stamp}.png")
        draw(C, out)
        side = out.replace(".png", ".counts.json")
        json.dump(C, open(side, "w"), indent=1)
        again = counts(C["ref"][0])
        assert again["sides"] == C["sides"] and again["stars"] == C["stars"], \
            f"counts drift at same ref {C['ref'][0]}: {again['sides']} vs {C['sides']}"
        from PIL import Image
        w, h = Image.open(out).size
        assert w <= 1800 and h <= 3360, f"canvas {w}x{h} over 1800x3360 cap"
        print(f"selftest ok: {out} {w}x{h} head {C['ref'][0]} counts==demand_stat")
        return out
    ref = argv[argv.index("--ref") + 1] if "--ref" in argv else "FETCH_HEAD"
    C = counts(ref)
    stamp = dt.datetime.now(dt.timezone(dt.timedelta(hours=-5))).strftime("%Y%m%d-%H%M")
    out = argv[argv.index("--out") + 1] if "--out" in argv else \
        os.path.join(OUTDIR, f"flow-bottlenecks-{stamp}.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    draw(C, out)
    json.dump(C, open(out.replace(".png", ".counts.json"), "w"), indent=1)
    print(out)
    print(json.dumps(C))
    return out


if __name__ == "__main__":
    main(sys.argv[1:])
