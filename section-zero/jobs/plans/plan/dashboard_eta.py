#!/usr/bin/env python3
"""ETA — per-unit completion estimates (Hadi 2026-12-20 00:58: "Do you have a rate at which you're completing
the units and the assets and based on that can you dashboard start to include an estimate for when each unit
will be completed considering that you are working in parallel with multiple workers on multiple lanes?").

Model (every number below is measured from files; assumptions are named in the output):
  * RATES per layer from dated evidence, over the last 6 h and the last 2 h, with denominators;
    if the 6 h window measured nothing the window widens to 24 h then 72 h (named in the
    output) before any unit may read no_rate, and unknown totals are None, never 0h:
      beats  = independent beat verdicts (review_line/verdicts/*.json `reviewed_est` + plans
               context/video_build/verdicts/*.md `reviewed_at`); a beat counts as passed while its latest
               verdict is PASS (net, so a re-review FAIL takes it back off). A counting-rule step
               (one hourly bin losing >= STEP_DROP_MIN beats at once, e.g. the 2026-12-20 waiver
               recount 84->53 census / -18 verdict bin) is excluded from the rate like an asset
               denominator step, and named in the output; ordinary re-review losses still count.
      assets = census history assets_passed deltas, EXCLUDING steps where the needs denominator changed
               (counting-rule changes are not progress).
      review latency = item_ready_est -> reviewed_est of scene/unit verdicts (median / p80).
  * LAYERS per unit are sequential: PDF stamp -> assets -> beats -> scene/unit review -> (live).
    Units run in parallel EXCEPT Blender-bound work: U8+ assets are 3D and U8+ beats are Blender sequences,
    and there is ONE Blender render lock (assets_line/blender_lock.py), so that work queues in story order.
  * WORKER SCALING: measured rate x (Ravi workers now / mean Ravi workers during the window), clamped
    0.5-2. Total workers, not per type: the census type classifier put 10 of 15 workers in "other" at 00:34.
  * p50-p80 from a bootstrap over the hourly rate bins of the 6 h window (2000 resamples).
  * HADI GATES are not estimable: such units read "after Hadi's <gate> + Xh". Units at 100% show done time.
Writes census/eta-<stamp>.json + appends census/eta_history.jsonl (ETA trend vs previous run).
Usage: eta.py [--census census/census-<stamp>.json] [--now EPOCH] [--no-write] [--backtest] | --selftest | --check-cron
Canonical source in git at section-zero/jobs/plans/plan/dashboard_eta.py (landed copy, C487);
runtime data (census/history/verdicts) lives under the goal hidden_files/dashboard dir,
resolved below (SZ_DASHBOARD_DIR overrides). This file and the landed copy are kept identical.
Gate: --check-cron fails (exit 1) if the dashboard cron body stops calling eta.py/dashboard_eta.py.
PER-TYPE TIMES (R-JOB-TIMING, Hadi 2026-12-20 14:34; not yet wired): orchestration/JOB_TIMES.json (job_times.py, from
  timing/*.jsonl stopwatch logs + JOB_TIMES_HISTORY.json) gives p50/p80 wall minutes per job type. Planned replacement
  for the beat-rate model above: remaining work per unit = count of owed jobs by type (assets to create/swap, beats to
  build, reviews, landings, publish) x p50/p80 of that type, divided over the parallel slots each type can really use
  (Blender 2 slots, landing writer 150 GitHub calls/h, capture lock 1, workers by memory); the binding resource sets the
  ETA. Wire in compute() once >=5 logged samples exist per type; until then the measured-rate model stays.
"""
import argparse, glob, json, os, random, re, statistics, sys, time
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

_HERE = os.path.dirname(os.path.abspath(__file__))
_DASH = os.path.expanduser("~/workspace/goals/section-zero-polish-through-language-space/hidden_files/dashboard")
D = os.environ.get("SZ_DASHBOARD_DIR") or (_DASH if os.path.isdir(_DASH) else _HERE)
G = os.path.dirname(D)                                   # goal hidden_files
PLANS = os.path.expanduser("~/workspace/section-zero/polish/plans")
TZ = ZoneInfo("America/New_York")
BLENDER_UNITS = range(8, 15)                             # U8+ assets 3D + beats Blender sequences (U8_BUILD_PLAN)
# Beats per unit U8-U14 from each unit's TRANSCRIPT_LOCKED.md beat headings (counted 2026-12-20 00:59).
BEATS_LOCKED = {8: 15, 9: 12, 10: 25, 11: 16, 12: 16, 13: 17, 14: 11}
U8_ASSETS_PER_BEAT = 32 / 15                             # ASSET_NEEDS-U8.json rows / U8 beats (estimate for U9+)
# PDF iteration to Hadi-80 measured on U8: Hadi said <80 on v21 13:31, stamped v31 17:19 (MEMORY/STAMPS).
PDF_TO_80_H = (17 + 19 / 60) - (13 + 31 / 60)
# Non-PDF Hadi gates (story/taste calls). PDF gates (80 stamp, final 100) are
# DERIVED from STAMPS.md / pdf_line STATUS below, never hardcoded (A-1624:
# U8 stayed gated on "final 100" after Hadi gave it 2026-12-20 03:44, v38).
BASE_GATES = {9: ["sketch OK"], 10: ["U9 stable"], 11: ["word/bank call"]}


def pdf_stamps(n, pdf_status=None, stamps_text=None):
    """(has_80, has_final) for unit n from pdf_line STATUS stamps, else STAMPS.md."""
    rows = []
    if stamps_text is not None:
        pass  # explicit text (planted tests): parse it below, ignore STATUS
    elif pdf_status is not None:
        rows = ((pdf_status.get("units") or {}).get(f"U{n}") or {}).get("stamps") or []
    else:
        try:
            st = json.load(open(f"{G}/pdf_line/STATUS.json"))
            rows = ((st.get("units") or {}).get(f"U{n}") or {}).get("stamps") or []
        except Exception:
            rows = []
    if not rows:
        if stamps_text is None:
            try:
                stamps_text = open(f"{PLANS}/context/units/unit-{n:02d}/STAMPS.md").read()
            except OSError:
                stamps_text = ""
        for line in stamps_text.splitlines():
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) >= 3 and cells[1] not in ("stage", "---"):
                rows.append({"stage": cells[1], "score": cells[2],
                             "verdict": cells[3] if len(cells) > 3 else ""})
    has_final = any(str(r.get("stage")).lower() in ("final", "100")
                    or str(r.get("score")) == "100"
                    or str(r.get("verdict", "")).upper() in ("FINAL", "ACCEPT")
                    for r in rows)
    has_80 = has_final or any(str(r.get("stage")) == "80" or str(r.get("score")) == "80"
                              for r in rows)
    return has_80, has_final


def gates_for(n, pdf_cell=None, pdf_status=None, stamps_text=None):
    """Open Hadi gates for unit n. An approved/100 PDF cell in the census also
    closes the PDF gates. U8 v38 final 100 (2026-12-20 03:44) -> no gate."""
    if n <= 7:
        return []
    has_80, has_final = pdf_stamps(n, pdf_status, stamps_text)
    if pdf_cell and pdf_cell.get("state") == "approved" and (pdf_cell.get("pct") or 0) >= 100:
        has_80 = has_final = True
    gates = list(BASE_GATES.get(n, []))
    if not has_80:
        gates.append("PDF 80 stamp")
    if not has_final:
        gates.append("final 100" if n >= 9 else "final 100 on the PDF")
    return gates
LIVE_GATE_U3_U7 = "merged player + Hadi live-publish OK"


def est(ts):
    return datetime.fromtimestamp(ts, TZ)


def parse_est(s):
    s = (s or "").strip()
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S"):
        try:
            return int(datetime.strptime(s[:len("2026-12-19 16:54:00") if fmt.endswith("%S") else 16], fmt)
                       .replace(tzinfo=TZ).timestamp())
        except ValueError:
            pass
    return None


# ------------------------------------------------------------------ evidence
def beat_verdicts():
    """[(ts, beat, verdict)] from both verdict stores; job ids normalised to the beat id."""
    ev = []
    for f in glob.glob(f"{G}/review_line/verdicts/*.json"):
        try:
            v = json.load(open(f))
        except Exception:
            continue
        if v.get("level") != "beat":
            continue
        t = parse_est(v.get("reviewed_est"))
        m = re.search(r"B\d{3}(?:\.\d+)?", v.get("job") or "")
        if t and m and v.get("verdict") in ("PASS", "FAIL"):
            ev.append((t, m.group(0), v["verdict"]))
    for f in glob.glob(f"{PLANS}/context/video_build/verdicts/*.md"):
        head = open(f, errors="ignore").read(4000)
        m1 = re.search(r"^# Verdict\s+\S*?(B\d{3}(?:\.\d+)?)\S*\s+[—-]+\s+(PASS|FAIL)", head, re.M)
        m2 = re.search(r"reviewed_at:\s*(\d{4}-\d{2}-\d{2} \d{2}:\d{2})", head)
        if m1 and m2:
            ev.append((parse_est(m2.group(1)), m1.group(1), m1.group(2)))
    for f in glob.glob(f"{G}/video_build/review_queue/*.VERDICT*.md"):
        head = open(f, errors="ignore").read(2000)
        m = re.search(r"^#\s*BEAT-(B\d+(?:\.\d+)?)\b[^\n]*\bVERDICT:\s*(PASS|FAIL)\b", head, re.M)
        if m:  # a verdict file is a review result, not unreviewed work (A-1624)
            ev.append((int(os.path.getmtime(f)), m.group(1), m.group(2)))
    ev = sorted(set(e for e in ev if e[0]))
    return ev


def passed_at(ev, t):
    last = {}
    for ts, b, v in ev:
        if ts <= t:
            last[b] = v
    return sum(1 for v in last.values() if v == "PASS")


def review_latency():
    lat = []
    for f in glob.glob(f"{G}/review_line/verdicts/*.json"):
        try:
            v = json.load(open(f))
        except Exception:
            continue
        if v.get("level") in ("scene", "unit", "beat"):
            a, b = parse_est(v.get("item_ready_est")), parse_est(v.get("reviewed_est"))
            if a and b and b >= a:
                lat.append((b - a) / 3600)
    lat.sort()
    if not lat:
        return None
    return {"n": len(lat), "p50_h": round(statistics.median(lat), 2),
            "p80_h": round(lat[min(len(lat) - 1, int(0.8 * len(lat)))], 2)}


def usable_hist(rows):
    """Drop workers=0 census rows (A-1622: 2026-12-20 04:07 wrote ravi_total=0
    from a malformed agents input while 15 workers ran). Such a row must never
    drag the worker mean or the asset deltas; neighbours still delta cleanly."""
    return [r for r in rows if r.get("ravi_total") != 0 and not r.get("bogus")]


def census_history():
    rows = []
    for l in open(f"{D}/census/history.jsonl"):
        try:
            rows.append(json.loads(l))
        except Exception:
            pass
    return usable_hist(sorted(rows, key=lambda r: r["ts"]))


def asset_deltas(hist):
    """[(ts, delta)] of assets passed between consecutive runs, dropping counting-rule steps
    (needs denominator changed, or a value missing)."""
    out, prev = [], None
    for r in hist:
        if r.get("assets_passed") is None or r.get("assets_needed") is None:
            prev = None if r.get("assets_passed") is None else r
            continue
        if prev is not None and prev.get("assets_needed") == r["assets_needed"]:
            out.append((r["ts"], r["assets_passed"] - prev["assets_passed"]))
        prev = r
    return out


def hourly_bins(points_fn, now, hours):
    """List of per-hour amounts for the last `hours` whole hours ending at now."""
    return [points_fn(now - (i + 1) * 3600, now - i * 3600) for i in range(hours)][::-1]


STEP_DROP_MIN = 5  # net beats lost in ONE hourly bin at/above this = counting-rule step, not work pace
# (measured beat throughput is ~0-2/h; the 2026-12-20 05:15 waiver recount took the census
# 84->53 and the verdict bin to -18 in one hour, A-1628. A smaller loss is a real re-review
# FAIL and stays in the rate.)


def clean_step_bins(bins):
    """(clean_bins, steps) dropping hourly bins that are counting-rule steps.

    A step bin is excluded from both the rate and the bootstrap, exactly as
    asset_deltas drops a denominator-change step; the caller names it in the
    output so the exclusion is never silent. Remaining bins keep their order.
    """
    steps = [{"bin": i, "delta": b} for i, b in enumerate(bins) if b <= -STEP_DROP_MIN]
    if not steps:
        return list(bins), []
    drop = {s["bin"] for s in steps}
    return [b for i, b in enumerate(bins) if i not in drop], steps


def rate_block(bins_6, amt_2h, workers_scale, hours_2h=2.0, window_h=6):
    r6 = sum(bins_6) / max(1, len(bins_6))
    r2 = amt_2h / hours_2h if hours_2h else 0.0
    return {"per_h_6h": round(r6, 2), "per_h": round(r6, 2), "window_h": window_h,
            "per_h_2h": round(r2, 2), "bins_6h": bins_6, "bins": bins_6,
            "scale": round(workers_scale, 2), "per_h_used": round(r6 * workers_scale, 2)}


RATE_WINDOWS_H = (6, 24, 72)


def measured_bins(bin_fn, now):
    """(window_h, raw_bins, clean_bins, steps) at the shortest measured window
    with a positive net rate.

    Root cause of the 2026-12-21 00:38 all-no_rate ETA: the fixed 6 h window
    had aged out the last beat move (17:52, 6.8 h earlier) and the last asset
    move (15:33), so both rates read 0.0/h and every unit printed no_rate /
    0h while 24 h of verdict + census evidence measured beats 0.71/h and
    assets 1.25/h. A zero in the shortest window is a window that is too
    short, not proof the line never moves: widen 6 -> 24 -> 72 h, name the
    window used, and only report no rate when even 72 h measured nothing.
    """
    raw = clean = steps = None
    for h in RATE_WINDOWS_H:
        raw = hourly_bins(bin_fn, now, h)
        clean, steps = clean_step_bins(raw)
        if sum(clean) > 0:
            return h, raw, clean, steps
    return RATE_WINDOWS_H[-1], raw, clean, steps


def fmt_h_range(lo, hi):
    """Hours range text; remaining work never prints as 0h."""
    if lo is None or hi is None:
        return "unknown (no measured rate)"
    if hi < 0.5:
        return "<1h"
    return f"{max(1, round(lo))}–{max(1, round(hi))}h"


def boot_hours(remaining, bins, scale, n=2000, seed=7):
    """Bootstrap hours-to-finish over hourly bins; returns (p50, p80); None = unbounded."""
    if remaining <= 0:
        return 0.0, 0.0
    if not bins or sum(bins) <= 0:
        return None, None
    rnd = random.Random(seed)
    hs = []
    for _ in range(n):
        s = [rnd.choice(bins) for _ in bins]
        r = sum(s) / len(s) * scale
        hs.append(remaining / r if r > 0 else float("inf"))
    hs.sort()
    p50, p80 = hs[n // 2], hs[int(n * 0.8)]
    return (round(p50, 1) if p50 != float("inf") else None, round(p80, 1) if p80 != float("inf") else None)


def last_move(series):
    """Time of the last increase in a [(ts, value)] series."""
    t = None
    for (t0, v0), (t1, v1) in zip(series, series[1:]):
        if v1 > v0:
            t = t1
    return t


# ------------------------------------------------------------------ model
def compute(census, now, hist=None, ev=None):
    hist = hist if hist is not None else census_history()
    ev = ev if ev is not None else beat_verdicts()
    units = census["units"]
    # fresher JSON counts if video_build/STATUS.json is newer than the census (named in output)
    vb_note = None
    try:
        vb = json.load(open(f"{G}/video_build/STATUS.json"))
        vt = parse_est(vb.get("updated_est"))
        if vt and vt > census["ts"]:
            for k, u in vb["units"].items():
                if k in units and u.get("beats_total"):
                    units[k]["json"]["passed"] = u.get("beats_reviewed_pass", units[k]["json"].get("passed", 0))
            vb_note = f"JSON counts from video_build/STATUS.json {vb['updated_est']} (newer than census)"
    except Exception:
        pass
    try:                                                   # U8 beats live in video_build/U8_STATUS.json
        u8s = json.load(open(f"{G}/video_build/U8_STATUS.json"))
        j8 = units["U8"]["json"]
        if (u8s.get("beats_passed") or 0) > (j8.get("passed") or 0):
            j8["passed"] = u8s["beats_passed"]; j8["total"] = u8s.get("beats_total") or j8.get("total")
            vb_note = (vb_note + "; " if vb_note else "") + f"U8 beats from U8_STATUS.json {u8s.get('updated_est')}"
    except Exception:
        pass

    # worker scale: now vs window mean (total workers; classifier unreliable).
    # A workers=0 census is ignored for scaling, never scaled by (A-1622:
    # 04:07 ravi_total=0 clamped scale to 0.5 and pushed the ETA out ~17.7 h).
    hist = usable_hist(hist)
    win6 = [r for r in hist if now - 6 * 3600 <= r["ts"] <= now and r.get("ravi_total")]
    w_mean = statistics.mean(r["ravi_total"] for r in win6) if win6 else None
    w_now = census.get("ravi_total")
    scale = 1.0
    if w_now == 0:
        vb_note = (vb_note + "; " if vb_note else "") + \
            "census workers=0 ignored for worker scaling (malformed census, A-1622)"
    elif w_mean and w_now is not None:
        scale = min(2.0, max(0.5, w_now / w_mean))

    # beats (counting-rule step bins excluded, A-1628; named below, never silent;
    # window widens past 6 h when 6 h measured nothing, see measured_bins)
    b_win, b_bins_raw, b_bins, b_steps = measured_bins(
        lambda a, b: passed_at(ev, b) - passed_at(ev, a), now)
    b_2h_clean, _ = clean_step_bins(b_bins_raw[-2:])
    beats = rate_block(b_bins, sum(b_2h_clean), scale, hours_2h=len(b_2h_clean), window_h=b_win)
    beats["bins_6h_raw"] = b_bins_raw
    beats["step_excluded"] = b_steps
    beats["denominator"] = (f"{passed_at(ev, now)} beats passed by verdict files ({len(ev)} beat verdicts)"
                            f"; rate window {b_win}h"
                            + (f"; counting-rule step bin(s) {[(s['bin'], s['delta']) for s in b_steps]} "
                               f"excluded from rate" if b_steps else ""))
    bser = sorted(set((t, passed_at(ev, t)) for t, _, _ in ev))
    beats["last_move_est"] = est(last_move(bser)).strftime("%H:%M") if last_move(bser) else None

    # assets
    ad = asset_deltas(hist)
    a_win, _a_raw, a_bins, a_steps = measured_bins(
        lambda a, b: sum(d for t, d in ad if a < t <= b), now)
    a_2h = sum(d for t, d in ad if now - 7200 < t <= now)
    assets = rate_block(a_bins, a_2h, scale, window_h=a_win)
    assets["step_excluded"] = a_steps
    assets["denominator"] = (f"{len(ad)} clean run-to-run deltas (counting-rule steps excluded)"
                             f"; rate window {a_win}h")
    aser = [(r["ts"], r["assets_passed"]) for r in hist if r.get("assets_passed") is not None]
    assets["last_move_est"] = est(last_move(aser)).strftime("%H:%M") if last_move(aser) else None

    lat = review_latency()
    rev_h = (lat["p50_h"], lat["p80_h"]) if lat else (0.5, 0.5)

    # kind-audit rework rows for U8 (ASSET_NEEDS-U8.json kind_verdict WRONG -> one more asset to build)
    rework_u8 = 0
    try:
        n8 = json.load(open(f"{G}/assets_line/ASSET_NEEDS-U8.json"))
        rework_u8 = sum(1 for r in n8.get("rows", []) if str(r.get("kind_verdict", "")).startswith("WRONG"))
    except Exception:
        pass
    kind_rework_u5_u7 = None
    try:
        ka = json.load(open(f"{G}/assets_line/ASSET_KIND_AUDIT.json"))
        kind_rework_u5_u7 = ka
    except Exception:
        pass

    out_units, blender_clock = {}, (0.0, 0.0)    # serial Blender queue (p50, p80) in story order
    for n in range(1, 15):
        k = f"U{n}"
        u = units[k]
        a, j = u["assets"], u["json"]
        need = a.get("needed") or 0
        a_rem = max(0, need - (a.get("passed") or 0))
        # built but not yet passed = one review batch (latency), not build time; unbuilt = build rate
        a_await = max(0, min(a_rem, (a.get("built") or 0) - (a.get("passed") or 0)))
        a_rem -= a_await
        if n == 8:
            a_rem += rework_u8
        b_tot = j.get("total") or BEATS_LOCKED.get(n, 0)
        b_rem = max(0, b_tot - (j.get("passed") or 0))
        est_assets = False
        if n >= 9 and not need:
            a_rem = round(BEATS_LOCKED[n] * U8_ASSETS_PER_BEAT)
            est_assets = True
        row = {"assets_remaining": a_rem, "assets_awaiting_review": a_await, "assets_estimated": est_assets, "beats_remaining": b_rem,
               "beats_total": b_tot, "pct": u.get("pct"), "gates": gates_for(n, u.get("pdf"))}
        ha = boot_hours(a_rem, assets["bins_6h"], scale)
        hb = boot_hours(b_rem, beats["bins_6h"], scale)
        rv = (rev_h if (a_rem or b_rem or not j.get("unit_refined")) and n >= 8 else (0, 0))
        if a_await:                                       # one asset review batch; p80 adds a fix round
            rv = (rv[0] + rev_h[0], rv[1] + rev_h[1] * 2)
        if u.get("pct", 0) >= 100:
            row.update(status="done", eta_text="done", binding="—")
        elif (a_rem if ha[0] is None else 0) + (b_rem if hb[0] is None else 0):
            stalled = []
            if ha[0] is None and a_rem:
                stalled.append(f"assets (no measured rate in {assets['window_h']}h; last move {assets['last_move_est'] or '?'})")
            if hb[0] is None and b_rem:
                stalled.append(f"beats (no measured rate in {beats['window_h']}h; last move {beats['last_move_est'] or '?'})")
            row.update(status="no_rate", eta_text="no rate", binding="; ".join(stalled))
        else:
            work50 = ha[0] + hb[0] + rv[0]
            work80 = (ha[1] or ha[0]) + (hb[1] or hb[0]) + rv[1]
            if n in BLENDER_UNITS:                    # serial behind earlier Blender units
                start50, start80 = blender_clock
                blender_clock = (start50 + ha[0] + hb[0], start80 + (ha[1] or ha[0]) + (hb[1] or hb[0]))
                q50, q80 = start50, start80
            else:
                q50 = q80 = 0.0
            row["build_hours"] = [max(0.1, round(work50, 1)) if work50 > 0 else 0.0,
                                  max(0.1, round(work80, 1)) if work80 > 0 else 0.0]
            row["blender_queue_hours"] = [round(q50, 1), round(q80, 1)]
            bind = "assets" if ha[0] >= hb[0] else "beats"
            if a_await and rv[0] >= max(ha[0], hb[0]):
                bind = "asset review"
            if n in BLENDER_UNITS and q50 > 0:
                bind = f"Blender lock (behind U{n-1})"
            gates = row["gates"]
            if n >= 9:                                   # PDF not yet at 80: add measured PDF iteration
                work50 += PDF_TO_80_H; work80 += PDF_TO_80_H
                row["build_hours"] = [max(0.1, round(work50, 1)), max(0.1, round(work80, 1))]
            t50, t80 = now + (q50 + work50) * 3600, now + (q80 + work80) * 3600
            if gates and n >= 9:
                tot50, tot80 = q50 + work50, q80 + work80
                row.update(status="hadi_gate", binding=f"Hadi: {gates[0]}",
                           eta_text=f"after Hadi's {gates[0]} + {fmt_h_range(tot50, tot80)}"
                           + (f" (incl. {fmt_h_range(q50, q50)} Blender queue if cleared now)" if q50 >= 1 else ""))
            else:
                row.update(status="estimated", binding=bind, eta_p50=int(t50), eta_p80=int(t80),
                           eta_text=f"{est(t50):%a %H:%M}–{est(t80):%a %H:%M}")
                if gates:                                # build estimable, remaining gate is Hadi's
                    row["eta_text"] += f" build · then Hadi's {gates[0]}"
        # live
        if n <= 2:
            row["live"] = "live"
        elif n <= 7:
            row["live"] = f"after {LIVE_GATE_U3_U7}"
        else:
            row["live"] = "after build + Hadi live-publish OK"
        out_units[k] = row

    u8p = None
    try:
        start8 = parse_est("2026-12-19 17:22")           # U8 build start (Hadi build rule 17:22, MEMORY)
        p8 = units["U8"]["json"].get("passed") or 0
        h8 = (now - start8) / 3600
        u8p = {"beats_passed": p8, "hours_since_start": round(h8, 1),
               "per_h": round(p8 / h8, 2) if h8 > 0 else None,
               "implied_hours_left": round((BEATS_LOCKED[8] - p8) / (p8 / h8), 0) if p8 else None}
    except Exception:
        pass
    gated = [k for k, r in out_units.items() if r["status"] in ("hadi_gate",) or r.get("gates")]
    ung = [r for r in out_units.values() if r["status"] == "estimated"]
    # Unknown is not zero: any unit with remaining work but no measured rate
    # makes the totals unknown (None), never 0h (2026-12-21 00:38 board
    # printed "build work alone 0-0h" over 10 unfinished units).
    unknown = [k for k, r in out_units.items() if r["status"] == "no_rate"]
    whole = {"text": ("after Hadi's gates on " + ", ".join(gated) if gated else
                      (max((est(r["eta_p80"]) for r in ung)).strftime("%a %H:%M") if ung else "?")),
             "no_rate_units": unknown,
             "blender_queue_hours": ([None, None] if any(
                 out_units[f"U{n}"]["status"] == "no_rate" for n in BLENDER_UNITS)
                 else [round(blender_clock[0], 1), round(blender_clock[1], 1)])}
    whole["build_only_hours"] = ([None, None] if unknown else
        [round(sum(r.get("build_hours", [0, 0])[0] for r in out_units.values()), 1),
         round(sum(r.get("build_hours", [0, 0])[1] for r in out_units.values()), 1)])
    whole["build_only_text"] = fmt_h_range(*whole["build_only_hours"])
    return {"ts": now, "time_est": est(now).strftime("%Y-%m-%d %H:%M"), "census_ts": census["ts"],
            "workers_now": w_now, "workers_mean_6h": round(w_mean, 1) if w_mean else None,
            "rates": {"beats": beats, "assets": assets, "review_latency_h": lat},
            "units": out_units, "whole_video": whole, "u8_pace_so_far": u8p,
            "notes": [x for x in [vb_note] if x] + [
                f"{name} rate measured over {blk['window_h']}h (6h window measured nothing; "
                f"last move {blk['last_move_est']})"
                for name, blk in (("beats", beats), ("assets", assets)) if blk["window_h"] > 6],
            "assumptions": [
                f"U9-U14 assets estimated at U8 ratio {U8_ASSETS_PER_BEAT:.2f}/beat (no needs tables yet)",
                f"PDF to Hadi-80 = {PDF_TO_80_H:.1f}h worker time, measured on U8 (Hadi looks in between)",
                "beat rate measured on U1-U7, mostly legacy pictures; U8+ beats are new Blender sequences, so it is optimistic",
                "worker scaling uses total Ravi workers (type classifier unreliable)",
                "Blender-bound work (U8+ assets and beats) is serial in story order on one render lock"]}


def trend(cur, prev):
    """Per unit: hours the p50 ETA moved (+ later / - earlier) vs previous run."""
    out = {}
    if not prev:
        return out
    for k, r in cur["units"].items():
        p = prev.get("units", {}).get(k, {})
        if r.get("eta_p50") and p.get("eta_p50"):
            out[k] = round((r["eta_p50"] - p["eta_p50"]) / 3600, 1)
        elif r.get("status") != p.get("status"):
            out[k] = f"{p.get('status')}→{r.get('status')}"
    return out


def backtest(at_est="2026-12-19 20:00", to_est="2026-12-19 23:33"):
    ev = beat_verdicts()
    hist = census_history()
    at, to = parse_est(at_est), parse_est(to_est)
    bins, _steps = clean_step_bins(hourly_bins(lambda a, b: passed_at(ev, b) - passed_at(ev, a), at, 6))
    r6 = sum(bins) / max(1, len(bins))
    _c2, _ = clean_step_bins(hourly_bins(lambda a, b: passed_at(ev, b) - passed_at(ev, a), at, 6)[-2:])
    r2 = sum(_c2) / len(_c2) if _c2 else 0.0
    h = (to - at) / 3600
    base_ev = passed_at(ev, at)
    act_ev = passed_at(ev, to)
    # census series (what the dashboard showed): nearest runs
    def near(t):
        return min(hist, key=lambda r: abs(r["ts"] - t))
    c0, c1 = near(at), near(to)
    cser = [(r["ts"], r.get("beats_passed")) for r in hist if r.get("beats_passed") and r["ts"] <= at]
    c_r6 = None
    w = [x for x in cser if x[0] >= at - 6 * 3600]
    if len(w) >= 2:
        c_r6 = (w[-1][1] - w[0][1]) / ((w[-1][0] - w[0][0]) / 3600)
    res = {"at": at_est, "to": to_est, "hours": round(h, 2),
           "events": {"passed_at": base_ev, "rate6": round(r6, 2), "rate2": round(r2, 2), "bins": bins,
                      "pred6": round(base_ev + r6 * h, 1), "pred2": round(base_ev + r2 * h, 1), "actual": act_ev},
           "census": {"at_value": c0.get("beats_passed"), "at_run": est(c0["ts"]).strftime("%H:%M"),
                      "actual": c1.get("beats_passed"), "actual_run": est(c1["ts"]).strftime("%H:%M"),
                      "rate6": round(c_r6, 2) if c_r6 is not None else None,
                      "pred6": round(c0["beats_passed"] + c_r6 * h, 1) if c_r6 is not None else None}}
    for blk in (res["events"],):
        for k in ("pred6", "pred2"):
            blk[k + "_err"] = round(blk[k] - blk["actual"], 1)
    if res["census"]["pred6"] is not None:
        res["census"]["pred6_err"] = round(res["census"]["pred6"] - res["census"]["actual"], 1)
    return res


def latest_census():
    """Newest census file, skipping workers=0 files (A-1622 malformed census)."""
    for f in reversed(sorted(glob.glob(f"{D}/census/census-*.json"))):
        try:
            if json.load(open(f)).get("ravi_total"):
                return f
        except Exception:
            continue
    return None


def selftest():
    # planted: 10 beats passed evenly over the last 5 h -> ~2/h; 6 remaining -> ~3 h
    now = 1797745000
    ev = [(now - 3600 * 5 + i * 1800, f"B{900+i}", "PASS") for i in range(10)]
    ev.append((now - 100, "B900", "FAIL"))       # re-review fail takes one back
    assert passed_at(ev, now) == 9, passed_at(ev, now)
    bins = hourly_bins(lambda a, b: passed_at(ev, b) - passed_at(ev, a), now, 6)
    assert sum(bins) == 9 and len(bins) == 6, bins
    p50, p80 = boot_hours(6, bins, 1.0)
    assert p50 and 3 < p50 < 6 and p80 >= p50, (p50, p80)
    assert boot_hours(5, [0, 0, 0], 1.0) == (None, None)            # stalled = no rate, never a date
    assert boot_hours(0, [0], 1.0) == (0.0, 0.0)
    # asset deltas drop a counting-rule step (needs 100 -> 900)
    h = [{"ts": 1, "assets_passed": 10, "assets_needed": 100}, {"ts": 2, "assets_passed": 12, "assets_needed": 100},
         {"ts": 3, "assets_passed": 800, "assets_needed": 900}, {"ts": 4, "assets_passed": 803, "assets_needed": 900}]
    assert asset_deltas(h) == [(2, 2), (4, 3)], asset_deltas(h)
    # compute on a planted census: U1 done, U8 estimable+gated, U9 Hadi-gated text, stalled assets -> no rate
    units = {f"U{n}": {"pct": 100 if n == 1 else 30, "assets": {"needed": 0 if n >= 9 else 10, "passed": 10 if n == 1 else 2},
                       "json": {"total": BEATS_LOCKED.get(n, 9), "passed": 9 if n == 1 else 0, "unit_refined": n == 1}}
             for n in range(1, 15)}
    hist = [{"ts": now - 3600 * k, "ravi_total": 10, "assets_passed": 100 + (6 - k) * 2, "assets_needed": 500} for k in range(6, -1, -1)]
    c = {"ts": now, "ravi_total": 10, "units": units}
    r = compute(c, now, hist, ev)
    assert r["units"]["U1"]["status"] == "done"
    assert r["units"]["U8"]["status"] == "estimated"
    # planted A-1624: PDF gates derive from STAMPS/status, not hardcoded text
    final_stamps = "| sha | stage | score | verdict |\n| 93ab | final | 100 | ACCEPT |\n"
    assert gates_for(8, stamps_text=final_stamps) == []          # U8 v38 final 100, 2026-12-20 03:44
    assert gates_for(8, stamps_text="| df2a | 80 | 80 | STAMP |\n") == ["final 100 on the PDF"]
    assert gates_for(9, stamps_text="") == ["sketch OK", "PDF 80 stamp", "final 100"]
    assert gates_for(12, pdf_cell={"state": "approved", "pct": 100}, stamps_text="") == []
    assert gates_for(8) == [], gates_for(8)  # live STAMPS/status: final already given
    assert r["units"]["U8"]["gates"] == [] and "Hadi" not in r["units"]["U8"]["eta_text"], r["units"]["U8"]
    assert r["units"]["U9"]["status"] == "hadi_gate" and r["units"]["U9"]["eta_text"].startswith("after Hadi's")
    assert r["units"]["U9"]["blender_queue_hours"][0] > 0, "U9 must queue behind U8 on the Blender lock"
    hist0 = [dict(x, assets_passed=100) for x in hist]
    r0 = compute(c, now, hist0, ev)
    assert r0["units"]["U8"]["status"] == "no_rate" and "no measured rate" in r0["units"]["U8"]["binding"], r0["units"]["U8"]
    # planted 2026-12-21 00:38: last moves aged out of the 6 h window (beats
    # 17:52, assets 15:33) -> every unit no_rate and build work printed 0-0h,
    # while 24 h evidence measured a real rate. Window must widen, not zero.
    ev_aged = [(now - 20 * 3600 + i * 600, f"B{3000+i}", "PASS") for i in range(10)]
    hist_aged = [{"ts": now - 24 * 3600, "ravi_total": 10, "assets_passed": 100, "assets_needed": 500},
                 {"ts": now - 20 * 3600, "ravi_total": 10, "assets_passed": 130, "assets_needed": 500}] + \
                [{"ts": now - k * 3600, "ravi_total": 10, "assets_passed": 130, "assets_needed": 500}
                 for k in range(19, -1, -1)]
    r_aged = compute(c, now, hist_aged, ev_aged)
    assert r_aged["rates"]["beats"]["window_h"] == 24 and r_aged["rates"]["beats"]["per_h_used"] > 0, r_aged["rates"]["beats"]
    assert r_aged["rates"]["assets"]["window_h"] == 24 and r_aged["rates"]["assets"]["per_h_used"] > 0, r_aged["rates"]["assets"]
    assert r_aged["units"]["U8"]["status"] == "estimated", r_aged["units"]["U8"]
    assert any("rate measured over 24h" in n for n in r_aged["notes"]), r_aged["notes"]
    # unknown is never 0h: no measured rate at any window -> totals None
    r_none = compute(c, now, hist0, [])
    assert r_none["whole_video"]["build_only_hours"] == [None, None], r_none["whole_video"]
    assert r_none["whole_video"]["build_only_text"] == "unknown (no measured rate)"
    assert r_none["whole_video"]["blender_queue_hours"] == [None, None]
    assert fmt_h_range(None, None) == "unknown (no measured rate)"
    assert fmt_h_range(0.2, 0.4) == "<1h" and fmt_h_range(0.6, 2.4) == "1–2h"
    t = trend(r, {"units": {"U8": {"eta_p50": r["units"]["U8"]["eta_p50"] - 7200}}})
    assert t["U8"] == 2.0, t
    # planted A-1622: workers=0 census/history ignored, never scaled by
    assert usable_hist([{"ravi_total": 0}, {"ravi_total": 12}, {}]) == [{"ravi_total": 12}, {}]
    r_bad = compute(dict(c, ravi_total=0), now, hist + [{"ts": now, "ravi_total": 0,
                     "assets_passed": 999, "assets_needed": 500}], ev)
    assert r_bad["rates"]["beats"]["scale"] == 1.0, r_bad["rates"]["beats"]
    assert r_bad["workers_mean_6h"] == 10.0, r_bad["workers_mean_6h"]  # 0-row not in mean
    assert any("workers=0 ignored" in n for n in r_bad["notes"]), r_bad["notes"]
    assert r_bad["units"]["U8"]["eta_p50"] == r["units"]["U8"]["eta_p50"]  # ETA unmoved
    # planted A-1628: the real waiver recount. Census beats passed 84 -> 53 in one
    # step (2026-12-20 05:02 -> 05:34); verdict bins were [1,0,-1,0,1,-18], rate
    # -2.83/h, every unit "no rate". The step bin is excluded, the rest still rates.
    ev_step = [(now - 10 * 3600, f"B{2000+i}", "PASS") for i in range(82)]
    ev_step += [(now - 5 * 3600 - 60, "B2082", "PASS"), (now - 3600 - 60, "B2083", "PASS")]
    ev_step += [(now - 600, f"B{2000+i}", "FAIL") for i in range(31)]  # recount: 84 -> 53
    assert passed_at(ev_step, now - 3600) == 84 and passed_at(ev_step, now) == 53
    raw = hourly_bins(lambda a, b: passed_at(ev_step, b) - passed_at(ev_step, a), now, 6)
    clean, steps = clean_step_bins(raw)
    assert steps == [{"bin": 5, "delta": -31}], (raw, steps)
    assert sum(raw) / 6 < 0 and sum(clean) / len(clean) > 0, (raw, clean)
    assert boot_hours(14, clean, 1.0)[0] is not None       # U8-sized remainder gets a date again
    # a small re-review loss is real work signal and is NOT excluded
    assert clean_step_bins([1, 0, -2, 0, 1, 0]) == ([1, 0, -2, 0, 1, 0], [])
    r_step = compute(c, now, hist, ev_step)
    assert r_step["rates"]["beats"]["step_excluded"] and r_step["rates"]["beats"]["per_h_used"] > 0
    assert r_step["units"]["U8"]["status"] == "estimated", r_step["units"]["U8"]
    # planted (landed-copy checks, C487): parallel lanes shorten ETA; one Blender
    # lock serialises U10 behind U8+U9; gate-bound unit shows 'after <gate> + Xh'
    r_par = compute(dict(c, ravi_total=20), now, hist, ev)
    assert r_par["units"]["U8"]["build_hours"][0] < r["units"]["U8"]["build_hours"][0]
    assert r["units"]["U10"]["blender_queue_hours"][0] > r["units"]["U9"]["blender_queue_hours"][0] > 0
    assert re.search(r"^after Hadi's .+ \+ \d+–\d+h", r["units"]["U9"]["eta_text"]), r["units"]["U9"]["eta_text"]
    print("eta selftest OK (9 checks + A-1622 workers=0 + A-1624 derived gates + A-1628 step exclusion + C487 parallel/serial/gate + 2026-12-21 aged-out window widening, unknown != 0h)")


def check_cron():
    """Read-only gate (C487): dashboard cron body must call the ETA step. Never edits crons."""
    cron = os.path.expanduser("~/workspace/goals/section-zero-polish-through-language-space/crons/minutely/sz-dashboard-30min__interval@30m.md")
    try:
        body = open(cron).read()
    except OSError as e:
        print(f"check-cron FAIL: cannot read {cron}: {e}"); return 1
    calls = [ln.strip()[:160] for ln in body.splitlines() if "eta.py" in ln or "dashboard_eta.py" in ln]
    if not calls:
        print("check-cron FAIL: dashboard cron body never calls eta.py/dashboard_eta.py"); return 1
    landed = any("dashboard_eta.py" in ln for ln in calls)
    print(f"check-cron PASS: dashboard cron calls ETA ({len(calls)} line(s)); landed-copy path called: {landed}")
    if not landed:
        print("check-cron WARN: cron still calls local hidden_files/dashboard/eta.py, not plans/plan/dashboard_eta.py — main to repoint cron body")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--census")
    ap.add_argument("--now", type=int)
    ap.add_argument("--no-write", action="store_true")
    ap.add_argument("--backtest", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--check-cron", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest(); sys.exit(0)
    if a.check_cron:
        sys.exit(check_cron())
    if a.backtest:
        print(json.dumps(backtest(), indent=1)); sys.exit(0)
    cp = a.census or latest_census()
    c = json.load(open(cp))
    now = a.now or int(time.time())
    r = compute(c, now)
    hp = f"{D}/census/eta_history.jsonl"
    prev = None
    if os.path.exists(hp):
        ls = [l for l in open(hp) if l.strip()]
        prev = json.loads(ls[-1]) if ls else None
    r["trend_h"] = trend(r, prev)
    r["census_file"] = os.path.basename(cp)
    if not a.no_write:
        stamp = est(now).strftime("%Y%m%d-%H%M")
        json.dump(r, open(f"{D}/census/eta-{stamp}.json", "w"), indent=1)
        with open(hp, "a") as f:
            f.write(json.dumps({k: r[k] for k in ("ts", "units", "whole_video", "trend_h")}) + "\n")
    print(json.dumps(r, indent=1))
