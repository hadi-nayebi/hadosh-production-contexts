"""Shared look for the Section Zero dashboards (latest + daily).

Colour carries the worker/job TYPE everywhere (same palette as the worker lanes).
Status is shown by FILL PATTERN + a WORD, never by colour alone.
Palette is colour-blind safe (Okabe-Ito based) and always paired with a shape and a word.
"""
import os, datetime as dt
from zoneinfo import ZoneInfo
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle
import matplotlib.dates as mdates

TZ = ZoneInfo("America/New_York")

for f in ("/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf", "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
          "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
    if os.path.exists(f):
        font_manager.fontManager.addfont(f)
plt.rcParams.update({"font.family": ["Noto Sans", "DejaVu Sans"], "font.size": 15, "axes.edgecolor": "#3a3a3a",
                     "axes.labelcolor": "#1a1a1a", "xtick.color": "#1a1a1a", "ytick.color": "#1a1a1a",
                     "hatch.linewidth": 2.0})

BG = "#FBF5E6"      # cream
PANEL = "#FFFDF6"
INK = "#1A1A1A"
MUTED = "#4A4A4A"

# type = colour + shape + word  (colour-blind safe hues; same as the worker lanes)
TYPES = {"research": ("#7B3FA0", "o", "research"),
         "review":   ("#D55E00", "D", "review"),
         "build":    ("#0072B2", "s", "build"),
         "publish":  ("#009E73", "^", "publish"),
         "ops":      ("#5F5F5F", "h", "ops")}
# lighter tint of each type (for 'still to do' part of a running bar)
TINT = {"research": "#D9C6E6", "review": "#F6CDB0", "build": "#B3D4EA", "publish": "#B0E2D3", "ops": "#D4D4D4"}

BLOCKED = "#B00020"     # thick outline + crosshatch + word "blocked"

# severity in the problem box = colour + word
SEV = {3: ("Now", "#C62828", "white", "#FDECEA"),
       2: ("Soon", "#E69F00", INK, "#FFF4D6"),
       1: ("Note", "#5F5F5F", "white", "#F1F1F1"),
       0: ("OK", "#0072B2", "white", "#EAF2F8")}

# resources
CPU_C = "#0072B2"       # blue line, circles
MEM_C = "#E69F00"       # orange line, squares
MEM_TXT = "#9A6200"     # darker orange for text contrast
OVER_C = "#D55E00"      # over-budget tint

# asks ledger status = colour + shape + word (DEBT first)
LEDGER = [("DEBT", "#C62828", "X", "DEBT"), ("waiting-on-Hadi", "#7B3FA0", "D", "waiting on Hadi"),
          ("running", "#E69F00", "o", "running"), ("scheduled", "#0072B2", "s", "scheduled"),
          ("done", "#009E73", "^", "done")]
LEDGER_KEY = {k.lower(): (k, c, m, w) for k, c, m, w in LEDGER}

STATUS_WORD = {"done": "✓ done", "running": "running", "waiting": "waiting", "blocked": "✕ blocked",
               "superseded": "superseded"}


def ts(t):
    return dt.datetime.fromtimestamp(t, TZ)


def d2n(t):
    return mdates.date2num(ts(t))


def types_of(x):
    t = x.get("type", "ops")
    t = t if isinstance(t, list) else [t]
    return [k for k in t if k in TYPES] or ["ops"]


def time_axis(ax, span_s=None):
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%-I:%M", tz=TZ))
    if span_s and span_s > 4 * 3600:
        ax.xaxis.set_major_locator(mdates.HourLocator(interval=2 if span_s > 10 * 3600 else 1, tz=TZ))
    else:
        ax.xaxis.set_major_locator(mdates.MinuteLocator(byminute=[0, 30], tz=TZ))
    ax.tick_params(axis="x", labelsize=15)
    ax.grid(axis="x", color="#d8d0bc", lw=1)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


def type_markers(ax, y, types, x=-0.012, size=11):
    """Shape(s) for the block's type(s), left of the axis."""
    for i, t in enumerate(types):
        col, mk, _ = TYPES[t]
        ax.plot([x - 0.022 * i], [y], marker=mk, color=col, markersize=size, transform=ax.get_yaxis_transform(),
                clip_on=False, markeredgecolor=INK, markeredgewidth=0.8)


def block_bar(ax, y, s, e, types, status, now, h=0.62):
    """Draw one task block. Colour = type (split stripes for 2 types). Status = fill pattern + word.
    done: solid; running: solid to now then light + hatched; waiting: outline only (dashed); blocked: crosshatch + thick red outline."""
    k = len(types)
    x0, x1 = d2n(s), d2n(e)
    xn = min(max(d2n(now), x0), x1)
    for i, t in enumerate(types):
        col = TYPES[t][0]
        yb = y - h / 2 + h * (k - 1 - i) / k
        hh = h / k
        if status == "done":
            ax.add_patch(Rectangle((x0, yb), x1 - x0, hh, facecolor=col, edgecolor="none", zorder=3))
        elif status == "running":
            ax.add_patch(Rectangle((x0, yb), xn - x0, hh, facecolor=col, edgecolor="none", zorder=3))
            ax.add_patch(Rectangle((xn, yb), x1 - xn, hh, facecolor=TINT[t], edgecolor="none", zorder=3))
            ax.add_patch(Rectangle((xn, yb), x1 - xn, hh, facecolor="none", edgecolor=col, hatch="///", lw=0, zorder=3))
        elif status == "superseded":
            ax.add_patch(Rectangle((x0, yb), x1 - x0, hh, facecolor="#B8B2A4", edgecolor="none", zorder=3))
        elif status == "blocked":
            ax.add_patch(Rectangle((x0, yb), x1 - x0, hh, facecolor=TINT[t], edgecolor="none", zorder=3))
            ax.add_patch(Rectangle((x0, yb), x1 - x0, hh, facecolor="none", edgecolor=BLOCKED, hatch="xx", lw=0, zorder=3))
        else:  # waiting: outline only
            ax.add_patch(Rectangle((x0, yb), x1 - x0, hh, facecolor=PANEL, edgecolor="none", zorder=3))
    # outline
    if status == "blocked":
        ax.add_patch(Rectangle((x0, y - h / 2), x1 - x0, h, facecolor="none", edgecolor=BLOCKED, lw=4, zorder=4))
    elif status == "waiting":
        ax.add_patch(Rectangle((x0, y - h / 2), x1 - x0, h, facecolor="none", edgecolor=TYPES[types[0]][0], lw=2.4,
                               ls=(0, (4, 2)), zorder=4))
    else:
        ax.add_patch(Rectangle((x0, y - h / 2), x1 - x0, h, facecolor="none", edgecolor=INK, lw=1.0, zorder=4))
    word = STATUS_WORD.get(status, status)
    col = BLOCKED if status == "blocked" else INK
    t = ax.text(x1 + 0.0012, y, " " + word, va="center", fontsize=14, color=col, zorder=5,
                fontweight="bold" if status in ("running", "blocked") else "normal",
                bbox=dict(boxstyle="round,pad=0.1", fc=PANEL, ec="none"))
    # a bar ending at the right edge (running/blocked) would push its word off the
    # picture: measure it and flip it inside the bar end instead. Callers must set
    # the x limits before drawing bars so the measurement is real.
    try:
        r = ax.figure.canvas.get_renderer()
        if t.get_window_extent(r).x1 > ax.get_window_extent(r).x1 - 2:
            t.set_position((x1 - 0.0012, y)); t.set_ha("right"); t.set_text(word + " ")
    except Exception:
        pass


def status_legend(ax, x, y, fs=14):
    """Small legend: what the fill patterns mean (uses build blue as the sample)."""
    col = TYPES["build"][0]
    items = [("done", "solid"), ("running", "solid → striped"), ("waiting", "outline"), ("blocked", "red X")]
    tr = ax.transAxes
    for name, desc in items:
        w, hgt = 0.045, 0.32
        if name == "done":
            ax.add_patch(Rectangle((x, y - hgt / 2), w, hgt, transform=tr, facecolor=col, edgecolor=INK, lw=1, clip_on=False))
        elif name == "running":
            ax.add_patch(Rectangle((x, y - hgt / 2), w / 2, hgt, transform=tr, facecolor=col, edgecolor="none", clip_on=False))
            ax.add_patch(Rectangle((x + w / 2, y - hgt / 2), w / 2, hgt, transform=tr, facecolor=TINT["build"], edgecolor="none", clip_on=False))
            ax.add_patch(Rectangle((x + w / 2, y - hgt / 2), w / 2, hgt, transform=tr, facecolor="none", edgecolor=col, hatch="///", lw=0, clip_on=False))
            ax.add_patch(Rectangle((x, y - hgt / 2), w, hgt, transform=tr, facecolor="none", edgecolor=INK, lw=1, clip_on=False))
        elif name == "waiting":
            ax.add_patch(Rectangle((x, y - hgt / 2), w, hgt, transform=tr, facecolor=PANEL, edgecolor=col, lw=2.2, ls=(0, (4, 2)), clip_on=False))
        else:
            ax.add_patch(Rectangle((x, y - hgt / 2), w, hgt, transform=tr, facecolor=TINT["build"], edgecolor="none", clip_on=False))
            ax.add_patch(Rectangle((x, y - hgt / 2), w, hgt, transform=tr, facecolor="none", edgecolor=BLOCKED, hatch="xx", lw=0, clip_on=False))
            ax.add_patch(Rectangle((x, y - hgt / 2), w, hgt, transform=tr, facecolor="none", edgecolor=BLOCKED, lw=3, clip_on=False))
        ax.text(x + w + 0.01, y, f"{name}", transform=tr, va="center", fontsize=fs, color=INK, fontweight="bold")
        x += w + 0.02 + 0.0125 * len(name) + 0.03
    return x


def type_legend(ax, x, y, fs=16, step=0.19):
    for t, (col, mk, word) in TYPES.items():
        ax.plot([x + 0.008], [y], marker=mk, color=col, markersize=13, transform=ax.transAxes,
                markeredgecolor=INK, markeredgewidth=0.8, clip_on=False)
        ax.text(x + 0.024, y, word, fontsize=fs, color=col, fontweight="bold", transform=ax.transAxes, va="center")
        x += step


def pills(ax, x, y, items, fs=17):
    """Row of coloured pills: items = [(text, bg, fg)]. Measures real widths."""
    fig = ax.figure
    r = fig.canvas.get_renderer()
    inv = ax.transAxes.inverted()
    for text, bg, fg in items:
        t = ax.text(x, y, text, transform=ax.transAxes, va="center", ha="left", fontsize=fs, fontweight="bold", color=fg,
                    bbox=dict(boxstyle="round,pad=0.35", fc=bg, ec="none"))
        bb = t.get_window_extent(r)
        x = inv.transform((bb.x1, bb.y0))[0] + 0.03
    return x


def resources(ax, ax2, hist, span_s=None, ann=True):
    """CPU (blue, circles) + memory (orange, squares) vs the budget; over-budget area tinted; renders step chart."""
    xs = [d2n(h["t"]) for h in hist]
    cpu = [h.get("cpu_live_pct") or 0 for h in hist]
    mem = [h.get("mem_pct") or 0 for h in hist]
    if hist:
        ax.fill_between(xs, cpu, 100, where=[c < 100 for c in cpu], color="#E3E3E3", alpha=0.8, interpolate=True,
                        label="unused CPU")
        top = [max(c, m) for c, m in zip(cpu, mem)]
        ax.fill_between(xs, 100, top, where=[v > 100 for v in top], color=OVER_C, alpha=0.30, interpolate=True,
                        label="over budget")
        ax.plot(xs, cpu, "-o", color=CPU_C, lw=3, ms=7 if len(xs) < 40 else 3, label="CPU")
        ax.plot(xs, mem, "-s", color=MEM_C, lw=3, ms=7 if len(xs) < 40 else 3, label="memory")
        if ann:
            ax.text(xs[-1], cpu[-1], f"  CPU {cpu[-1]:.0f}%", color=CPU_C, fontsize=15, fontweight="bold", va="bottom")
            ax.text(xs[-1], mem[-1], f"  memory {mem[-1]:.0f}%", color=MEM_TXT, fontsize=15, fontweight="bold", va="top")
    ax.axhline(100, color=INK, lw=1.8, ls="--")
    ax.text(0.995, 100, "budget ", transform=ax.get_yaxis_transform(), fontsize=13, va="bottom", ha="right", color=INK)
    ax.set_ylim(0, max(140, max(mem + cpu + [0]) + 15))
    ax.set_ylabel("% of budget", fontsize=15)
    ax.legend(loc="lower left", fontsize=13, frameon=True, facecolor=PANEL, edgecolor="none", ncol=4)
    time_axis(ax, span_s)
    ax.tick_params(axis="x", labelbottom=False)
    rs = []
    if hist:
        from collect import blender_render_count   # Blender only; ffmpeg is CPU load
        rs = [blender_render_count(h) for h in hist]
        ax2.fill_between(xs, rs, step="post", color=CPU_C, alpha=0.30)
        ax2.fill_between(xs, rs, 1, where=[r > 1 for r in rs], step="post", color=OVER_C, alpha=0.55,
                         label="too many renders")
        ax2.step(xs, rs, where="post", color=INK, lw=2)
        if len(xs) < 40:
            ax2.plot(xs, rs, "o", color=INK)
            for x_, r in zip(xs, rs):
                ax2.text(x_, r + 0.1, f"{r}", ha="center", fontsize=13, fontweight="bold")
        if any(r > 1 for r in rs):
            ax2.legend(loc="upper right", fontsize=12, frameon=False)
    ax2.axhline(1, color=INK, lw=1.5, ls="--")
    ax2.text(0.995, 1, "best: 1 render ", transform=ax2.get_yaxis_transform(), fontsize=12, va="bottom", ha="right")
    ax2.set_ylim(0, max(4, max(rs + [0]) + 1))
    ax2.set_ylabel("renders", fontsize=15)
    ax2.set_title("Blender renders running", loc="left", fontsize=15, color=INK, pad=4)
    time_axis(ax2, span_s)
