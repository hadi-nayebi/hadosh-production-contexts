#!/usr/bin/env python3
"""JOB SYSTEM composition section of the TLDR chart (Hadi 2026-12-13 22:55).

Reads hidden_files/tldr/jobflow.json (built by tldr/dash/jobflow.py; rules R1-R6 live there) and draws,
per HOUR over the last 24 h, one phone-width figure:
  A  WHO RAN JOBS   stacked bars by actor; solid = worker/row jobs, hatched = the lane's own wake-up work
  A2 WORKERS LAUNCHED (agent DB) stacked by launcher
  B  IDLE / PACE    heatmap lane x hour, cell = jobs landed + review verdicts written; 0 = red
  C  FLOW           up: new rows, recycled; down: rejected, failed, sent back to pending; line = backlog
                    (one denominator: rows done-unreviewed = strategy.py backlog_rows / NUMBERS.json)
                    + strategy mode band (HISTORY.jsonl) along the top
  D  WHO REVIEWS    stacked bars by reviewer type + pile now by producer
  E  NOT MEASURABLE note (from jobflow.json "unmeasurable"), printed on the chart
One colour per actor everywhere (COL). Legend drawn once at the top.
"""
import datetime as dt
import json
import os
from zoneinfo import ZoneInfo

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch

TZ = ZoneInfo("America/New_York")
GOAL = os.path.expanduser("~/workspace/goals/section-zero-polish-through-language-space")
JF = GOAL + "/hidden_files/tldr/jobflow.json"
NUMBERS = os.path.expanduser("~/workspace/section-zero/polish/plans/hq/NUMBERS.json")

COL = {  # one fixed colour per actor, used in every panel
    "main": "#c62828", "tldr": "#ef9a9a", "dispatcher": "#1565c0", "context": "#2e7d32",
    "learning": "#9e9d24", "reviews": "#00acc1", "teamwork": "#6d4c41", "dashboard": "#ec407a",
    "converge": "#757575", "ravi_unrec": "#cfd8dc",
    "noema_main": "#4a148c", "noema_execute": "#7b1fa2", "noema_forward": "#ab47bc",
    "noema_reviews": "#ce93d8", "noema_learning": "#e1bee7",
    # reviewer-only types
    "noema": "#7b1fa2", "fresh_worker": "#212121", "ravi_main": "#c62828", "unrecorded": "#cfd8dc",
}
SHORT = {"main": "Ravi main", "tldr": "TLDR", "dispatcher": "Dispatcher", "context": "Context",
         "learning": "Learning", "reviews": "Reviews", "teamwork": "Teamwork", "dashboard": "Dashboard",
         "converge": "Converge", "ravi_unrec": "lane not recorded", "noema_main": "Noema main",
         "noema_execute": "N Execute", "noema_forward": "N Forward", "noema_reviews": "N Reviews",
         "noema_learning": "N Learning", "noema": "Noema", "fresh_worker": "fresh worker",
         "ravi_main": "Ravi main", "unrecorded": "not recorded"}
MODE_COL = {"NORMAL": "#a5d6a7", "ELEVATED": "#ffcc80", "SURGE": "#ef5350"}


def load():
    return json.load(open(JF))


def _x(J):
    return list(range(len(J["hours"])))


def _ticks(ax, J, every=3, labels=True):
    hs = J["hours"]
    idx = [i for i, h in enumerate(hs) if dt.datetime.fromtimestamp(h, TZ).hour % every == 0]
    ax.set_xticks(idx)
    ax.set_xticklabels([dt.datetime.fromtimestamp(hs[i], TZ).strftime("%H") + "h" for i in idx] if labels else [],
                       fontsize=14)
    ax.set_xlim(-0.6, len(hs) - 0.4)


def _title(ax, t, sub=None):
    ax.set_title(t, loc="left", fontsize=21, fontweight="bold", pad=34 if sub else 10)
    if sub:
        ax.annotate(sub, (0, 1), xycoords="axes fraction", xytext=(0, 6), textcoords="offset points",
                    fontsize=13.5, color="#333", va="bottom", ha="left", annotation_clip=False)


def panel_who_ran(ax, J):
    x = _x(J); bot = [0] * len(x)
    for a in J["actors"]:
        w = J["landed_workers"][a]; o = J["landed_own"][a]
        if sum(w):
            ax.bar(x, w, bottom=bot, color=COL[a], width=0.8, edgecolor="white", lw=0.3)
            bot = [b + v for b, v in zip(bot, w)]
        if sum(o):
            ax.bar(x, o, bottom=bot, color=COL[a], width=0.8, hatch="///", edgecolor="white", lw=0.3)
            bot = [b + v for b, v in zip(bot, o)]
    ax.set_ylabel("jobs landed / h", fontsize=14)
    _ticks(ax, J)
    tot = bot[-1]; prev = bot[-2] if len(bot) > 1 else 0
    noema = sum(J["landed_workers"][a][-2] + J["landed_own"][a][-2] for a in J["actors"] if a.startswith("noema"))
    _title(ax, "A  Who ran jobs, per hour",
           f"last full hour {prev} jobs (Noema {noema}) · this hour so far {tot} · hatched = lane's own wake-up")


def panel_spawns(ax, J):
    x = _x(J); bot = [0] * len(x)
    for a in ["main", "tldr", "dispatcher", "context", "learning", "reviews", "teamwork", "dashboard", "converge"]:
        v = J["spawns"].get(a)
        if v and sum(v):
            ax.bar(x, v, bottom=bot, color=COL[a], width=0.8, edgecolor="white", lw=0.3)
            bot = [b + q for b, q in zip(bot, v)]
    ax.set_ylabel("launched / h", fontsize=14)
    _ticks(ax, J)
    last = {a: J["spawns"][a][-2] for a in ("main", "dispatcher", "context", "learning")}
    _title(ax, "A2  Workers launched (agent log)",
           f"last full hour: main {last['main']} · dispatcher {last['dispatcher']} · context {last['context']}"
           f" · learning {last['learning']} · Noema's not visible")


HEAT_ROWS = ["context", "learning", "reviews", "teamwork", "dashboard", "converge", "dispatcher", "main",
             "noema_main", "noema_execute", "noema_forward", "noema_reviews", "noema_learning"]
REV_OF = {"context": "context", "learning": "learning", "reviews": "reviews", "teamwork": "teamwork",
          "dashboard": "dashboard", "dispatcher": "dispatcher", "main": "ravi_main"}


def heat_values(J):
    """cell = jobs landed (own + workers) + review verdicts written by that lane (Noema reviews -> N Reviews)."""
    M = []
    for a in HEAT_ROWS:
        v = [o + w for o, w in zip(J["landed_own"][a], J["landed_workers"][a])]
        r = REV_OF.get(a) or ("noema" if a == "noema_reviews" else None)
        if r and r in J["reviews_by"]:
            v = [p + q for p, q in zip(v, J["reviews_by"][r])]
        M.append(v)
    return M


def panel_heat(ax, J):
    M = heat_values(J)
    # colour code: -2 = this hour (still running), -1 = no trace (lane did not wake / Noema side chat posted
    # nothing that hour), 0 = woke but finished nothing (IDLE, red), then busy bands
    W = J.get("wakes", {}); NM = J.get("noema_msgs", {})
    C = []
    for a, row in zip(HEAT_ROWS, M):
        cr = []
        for j, v in enumerate(row):
            if j == len(row) - 1:
                cr.append(-2)
            elif v == 0 and a.startswith("noema") and j < len(row) - 7:
                cr.append(-3)  # Noema >6 h ago: rows only show their LAST change -> not visible, never 'idle'
            elif v == 0:
                woke = (W.get(a, [1] * len(row))[j] > 0) if a in W else (NM.get(a, [1] * len(row))[j] > 0) if a in NM else True
                cr.append(0 if woke else -1)
            else:
                cr.append(v)
        C.append(cr)
    cmap = ListedColormap(["#ede7f6", "#eeeeee", "#616161", "#d50000", "#fff59d", "#c5e1a5", "#66bb6a", "#2e7d32"])
    norm = BoundaryNorm([-3.5, -2.5, -1.5, -0.5, 0.5, 3.5, 8.5, 20.5, 10000], cmap.N)
    ax.imshow(C, aspect="auto", cmap=cmap, norm=norm, interpolation="nearest")
    for i, row in enumerate(M):
        for j, v in enumerate(row):
            c = C[i][j]
            ax.text(j, i, "?" if c == -3 else "–" if c == -1 else (str(v) if v < 100 else "99+"), ha="center", va="center", fontsize=9.5,
                    color="white" if c in (0, -1) or v > 20 else "#777" if c in (-2, -3) else "#111",
                    fontweight="bold" if c == 0 else None)
    ax.set_yticks(range(len(HEAT_ROWS)))
    ax.set_yticklabels([SHORT[a] for a in HEAT_ROWS], fontsize=13.5)
    for tl, a in zip(ax.get_yticklabels(), HEAT_ROWS):
        tl.set_color(COL[a] if a not in ("noema_reviews", "noema_learning", "ravi_unrec") else "#6a1b9a")
    ax.axhline(7.5, color="black", lw=2)
    _ticks(ax, J)
    ax.grid(False)
    ax.set_ylim(len(HEAT_ROWS) - 0.5, -0.5)
    last6 = {a: sum(r[-7:-1]) for a, r in zip(HEAT_ROWS, M)}
    idle = [SHORT[a] for a, s in last6.items() if s == 0]
    low = [f"{SHORT[a]} {s}" for a, s in sorted(last6.items(), key=lambda z: z[1]) if 0 < s <= 12][:3]
    sub = ("idle all last 6 h: " + (", ".join(idle) if idle else "none")) + (" · slow: " + ", ".join(low) if low else "")
    _title(ax, "B  Idle or busy? jobs + reviews per lane", sub)
    ax.legend(handles=[Patch(color="#d50000", label="0 = woke, idle"), Patch(color="#616161", label="– no trace"),
                       Patch(color="#fff59d", label="1-3"), Patch(color="#c5e1a5", label="4-8"),
                       Patch(color="#66bb6a", label="9-20"), Patch(color="#2e7d32", label="21+"),
                       Patch(color="#eeeeee", label="this hour"),
                       Patch(color="#ede7f6", label="? Noema >6 h ago, not visible")],
              loc="upper center", bbox_to_anchor=(0.5, -0.07), ncol=4, fontsize=12.5, frameon=False,
              handlelength=1.2, columnspacing=1.0)


def panel_flow(ax, J):
    x = _x(J); f = J["flow"]
    up = [("new", "#1565c0", "new rows"), ("recycled", "#00897b", "recycled (-R / redo)")]
    dn = [("rejected", "#e53935", "review rejected"), ("failed", "#6a1b9a", "failed / killed"),
          ("requeued", "#fb8c00", "sent back to pending")]
    b = [0] * len(x)
    for k, c, l in up:
        ax.bar(x, f[k], bottom=b, color=c, width=0.8, label=l); b = [p + q for p, q in zip(b, f[k])]
    b = [0] * len(x)
    for k, c, l in dn:
        v = [-q for q in f[k]]
        ax.bar(x, v, bottom=b, color=c, width=0.8, label=l); b = [p + q for p, q in zip(b, v)]
    ax.plot(x, f["finished"], color="#2e7d32", lw=3, marker="o", ms=4, label="finished")
    ax.plot(x, f["accepted"], color="#00acc1", lw=2.5, ls="--", label="review accepted")
    ax.axhline(0, color="black", lw=1)
    ax.set_ylabel("rows / h  (down = bad)", fontsize=14)
    _ticks(ax, J)
    ax2 = ax.twinx(); ax2.grid(False); ax2.spines["right"].set_visible(True)
    bl = J["backlog"]
    ax2.plot(x, bl, color="black", lw=3, ls=":", label="backlog (right)")
    bn = J.get("backlog_now")
    try:
        N = json.load(open(NUMBERS)); bn = N.get("backlog", bn); nt = N.get("t", "")
    except Exception:
        nt = ""
    ax2.plot([x[-1]], [bn], "ko", ms=9)
    ax2.annotate(f"{bn}", (x[-1], bn), xytext=(6, 4), textcoords="offset points", fontsize=14, fontweight="bold")
    ax2.set_ylim(0, max(bl + [bn or 0]) * 1.3 + 1)
    ax2.set_ylabel("waiting review", fontsize=14)
    # strategy mode band along the top
    h0 = J["hours"][0]
    for p in J.get("strategy_hist", []):
        xi = (p["t"] - h0) / 3600 - 0.5
        ax.axvspan(xi, min(xi + 0.1, len(x) - 0.4), ymin=0.93, ymax=1.0, color=MODE_COL.get(p["mode"], "#bbb"), lw=0)
    ax.text(0.0, 0.965, "strategy mode band (recorded only since 22:29)", transform=ax.transAxes, fontsize=11,
            color="#555", va="center")
    h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="upper center", bbox_to_anchor=(0.5, -0.09), ncol=3, fontsize=12.5,
              frameon=False, columnspacing=1.0)
    mode = (J.get("strategy_hist") or [{}])[-1].get("mode", "?")
    _title(ax, "C  Flow: in, out, recycled",
           f"last full hour: new {f['new'][-2]} · finished {f['finished'][-2]} · rejected {f['rejected'][-2]}"
           f" · recycled {f['recycled'][-2]} · backlog {bn} · {mode}")
    lo, hi = ax.get_ylim(); ax.set_ylim(lo, hi * 1.12)


def panel_reviews(ax, axp, J):
    x = _x(J); R = J["reviews_by"]; b = [0] * len(x)
    order = ["reviews", "dispatcher", "context", "learning", "teamwork", "dashboard", "ravi_main", "fresh_worker",
             "noema", "unrecorded"]
    for k in order:
        v = R.get(k)
        if v and sum(v):
            ax.bar(x, v, bottom=b, color=COL[k], width=0.8, label=SHORT[k], edgecolor="white", lw=0.3)
            b = [p + q for p, q in zip(b, v)]
    st = J.get("reviews_same_team", [])
    if st:
        ax.plot(x, st, color="black", lw=2, marker="x", ms=7, label="same lane as producer")
    ax.set_ylabel("verdicts / h", fontsize=14)
    _ticks(ax, J)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.08), ncol=4, fontsize=12, frameon=False, columnspacing=0.8)
    last = b[-2]
    _title(ax, "D  Who reviews, per hour", f"last full hour {last} verdicts · x = own lane")
    pile = sorted(J["pile_by_producer"].items(), key=lambda z: -z[1])
    ys = list(range(len(pile)))[::-1]
    mx = max([v for _, v in pile] + [1])
    for y, (k, v) in zip(ys, pile):
        axp.barh(y, v, color=COL.get(k, "#999"), height=0.7)
        axp.text(v + mx * 0.04, y, f"{v} {SHORT.get(k, k).replace('lane not recorded', 'unknown')}", va="center",
                 fontsize=12.5, fontweight="bold")
    axp.set_yticks([])
    axp.set_xlim(0, mx * 2.6)
    axp.grid(False); axp.set_xticks([])
    for s in ("top", "right", "bottom"):
        axp.spines[s].set_visible(False)
    axp.set_title(f"pile now ({sum(v for _, v in pile)})\nby who made it", fontsize=14, fontweight="bold", loc="left")


def render(out_png, J=None):
    J = J or load()
    plt.rcParams.update({"font.size": 15, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.grid": True, "grid.alpha": 0.25, "font.family": "DejaVu Sans"})
    fig = plt.figure(figsize=(10.8, 33))
    gs = fig.add_gridspec(6, 2, height_ratios=[1.15, 0.6, 1.5, 1.1, 1.0, 0.3], width_ratios=[3.2, 1.6],
                          hspace=0.68, wspace=0.05, left=0.15, right=0.9, top=0.895, bottom=0.01)
    built = J.get("built_local", "")
    fig.suptitle("Job system: who works, who reviews, who is idle", fontsize=25, fontweight="bold", y=0.997)
    fig.text(0.5, 0.982, f"per hour, last 24 h · collector {built} · same colour = same actor everywhere",
             ha="center", fontsize=13, color="#555")
    # legend once
    acts = [a for a in J["actors"] if a != "ravi_unrec"] + ["ravi_unrec"]
    hs = [Patch(color=COL[a], label=SHORT[a]) for a in acts]
    hs.append(Patch(facecolor="#bbbbbb", hatch="///", edgecolor="white", label="hatched = wake-up itself"))
    fig.legend(handles=hs, loc="upper center", bbox_to_anchor=(0.5, 0.975), ncol=4, fontsize=12.5, frameon=False,
               handlelength=1.3, columnspacing=1.0)
    panel_who_ran(fig.add_subplot(gs[0, :]), J)
    panel_spawns(fig.add_subplot(gs[1, :]), J)
    panel_heat(fig.add_subplot(gs[2, :]), J)
    panel_flow(fig.add_subplot(gs[3, :]), J)
    panel_reviews(fig.add_subplot(gs[4, 0]), fig.add_subplot(gs[4, 1]), J)
    axn = fig.add_subplot(gs[5, :]); axn.axis("off")
    um = J.get("unmeasurable", [])
    short = ["Noema: only each row's last change is visible; her own commits and worker launches are not",
             "Noema rows with no side-chat tag count as 'Noema main'",
             "Dashboard Space edits are not jobs (only its reviews count)",
             "Strategy mode before 22:29 was not recorded",
             "Backlog history is rebuilt from our ledger (approximate); exact now and at strategy points",
             "Self-review by the same worker is not recorded per row ('own lane' shown instead)"]
    txt = "NOT MEASURABLE (never filled in):\n" + "\n".join("• " + s for s in (short if len(um) >= 6 else um))
    axn.text(0.0, 1.0, txt, va="top", ha="left", fontsize=12.5, color="#b71c1c", transform=axn.transAxes,
             linespacing=1.35)
    fig.savefig(out_png, dpi=100, facecolor="white")
    plt.close(fig)
    return out_png


def check(max_age_min=30):
    """Gate: jobflow.json present, fresh, has every series the section draws."""
    try:
        J = load()
    except Exception as e:
        return False, f"jobflow.json unreadable: {e}"
    need = ["landed_own", "landed_workers", "spawns", "flow", "reviews_by", "backlog", "pile_by_producer",
            "unmeasurable", "strategy_hist"]
    miss = [k for k in need if k not in J]
    if miss:
        return False, f"jobflow.json missing {miss}"
    for k in ("new", "recycled", "finished", "accepted", "rejected", "failed", "requeued"):
        if k not in J["flow"]:
            return False, f"flow series {k} missing"
    age = (dt.datetime.now(TZ).timestamp() - J.get("built", 0)) / 60
    if age > max_age_min:
        return False, f"jobflow.json is {age:.0f} min old (run tldr/dash/jobflow.py)"
    return True, f"jobflow ok ({age:.0f} min old, {len(J['hours'])} h)"


if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/jobflow_section.png"
    print(render(out))
