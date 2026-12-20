#!/usr/bin/env python3
"""hourly_rates.py — shared hourly rate table (Hadi 2026-12-16 17:34, r-1236/D48).

One table both leads answer from, computed from git instance stamps only:
  production   run_kind production (adopted counted separately, never merged)
  graduation   run_kind test (star attempts)
  gap          side-quest/gap-filling work is NOT an instance, so it has no
               stamp to count: reported UNINSTRUMENTED, never estimated.
               Proxy shown beside it: lane TLDR wake files in the window
               (timestamped filenames), labelled proxy, not gap units.
Events counted in the window: ->CLAIMED (started), ->SUBMITTED (sealed),
->DONE, ->REJECTED, per bucket x side. Plus current CLAIMABLE/CLAIMED depth.
SUPERVISING line (C417): current window vs the immediately prior window of
the same length, per angle (production done, graduation done, gap units,
production+graduation starts, peak parallel), each marked up/down/equal and
summed as improved-in-N-of-M -- supervising effectiveness is a measured
comparison between consecutive windows, never a narrative claim. A bucket
with no instrument (gap stamps absent) reads n/a and leaves the denominator.
PARALLEL line (C417): claimed-now total, distinct named claimers holding
them, distinct named claimers who claimed in the window, and peak concurrent
active instances in the window (active = ->CLAIMED until the next
->SUBMITTED/BLOCKED/HELD/ESCALATED/REJECTED/DONE/INVALIDATED/KILLED/
CANCELLED stamp, open intervals clipped to the window). claimed_by is the
last claimer, so distinct-claimer counts are a floor, never exact headcount.
A rate without its window and denominator is decoration: both are printed.

usage: hourly_rates.py [--minutes 60] [--now ISO] [--out plan/HOURLY_RATES.md (default)] [--stdout]
       hourly_rates.py --check-fresh MINUTES [--now ISO]
       hourly_rates.py --selftest

--check-fresh (objquest7): quoting plan/HOURLY_RATES.md is gated like the
star ledger (objquest2) and PIPELINE (objquest1). The 22:52Z generation
still read "gap UNINSTRUMENTED, no gap_stamps.jsonl yet" at 23:21Z with
8 stamps in the tree (n-2275/n-2278): a generated file quoting a dead
world is a false object. Exit 0 fresh; 3 stale (age over bound, future
stamp, or a gap stamp newer than generation -- the table cannot contain
it); 2 missing/unparseable generation stamp. Bound is caller's, named
at quote time, never a hidden standard (D49).
"""
import os, re, sys, glob, json, math, argparse, datetime as dt
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
PLANS = os.path.abspath(os.path.join(HERE, "..", ".."))
HIST = re.compile(r"^- (\S+) (\S+?)->(\S+)", re.M)
# [^\S\n]* not \s*: a bare-empty field must not capture the next line's key
# (claimed_by: <empty> read as "lifecycle:", inventing a named claimer, C417 plant)
_FIELD_RX = {}
def FIELD(txt, k):
    rx = _FIELD_RX.get(k)
    if rx is None:
        rx = _FIELD_RX[k] = re.compile(rf"^{k}:[^\S\n]*(\S+)", re.M)
    m = rx.search(txt)
    return m.group(1).strip("'\"#") if m else ""
EVENTS = ("CLAIMED", "SUBMITTED", "DONE", "REJECTED")

def bucket(run_kind):
    return {"production": "production", "test": "graduation",
            "adopted": "adopted"}.get(run_kind, "unknown")

# claimed_by -> worker side (n-2265 counter: instance side != worker side).
# Lane names from job_types/lanes/lanes.{ravi,noema}.yaml; Reviews/Learning
# exist on both sides, so those claimers stay "ambiguous", never guessed.
WORKER_SIDE = {"context": "ravi", "testb": "ravi", "teamwork": "ravi",
               "production": "ravi", "execute": "noema", "forward": "noema",
               "reviews": "ambiguous", "learning": "ambiguous"}
def worker_side(claimed_by):
    c = (claimed_by or "").strip().strip("'\"").lower()
    if not c: return "unknown"
    head = re.split(r"[-_ ]", c)[0]
    if head in ("ravi", "noema"): return head
    return WORKER_SIDE.get(head, "unknown")

def gap_stamps(plans, start, end):
    """Gap/side-quest stamp records: hq/gap_stamps.jsonl, one JSON line per
    landed unit {ts, stream, unit, sha, minutes[, side]}, appended in the
    unit's own commit (r-1246). Absent file -> None (UNINSTRUMENTED)."""
    f = os.path.join(plans, "hq", "gap_stamps.jsonl")
    if not os.path.exists(f): return None
    out = []
    for line in open(f, errors="replace"):
        line = line.strip()
        if not line: continue
        try:
            r = json.loads(line)
            # legacy alias (watchdog1753 first stamp used at/units): a stamp
            # the parser silently skips makes throughput read zero while
            # work landed -- normalize instead of dropping (r-1252).
            if "ts" not in r and "at" in r: r["ts"] = r["at"]
            if "unit" not in r and r.get("units"): r["unit"] = "+".join(r["units"])
            t = dt.datetime.fromisoformat(r["ts"])
            if t.tzinfo is None:
                raise ValueError("naive ts")  # watchdog1805 plant: naive ts crashed compare
            if isinstance(r["minutes"], bool):
                raise ValueError("bool minutes")  # float(True)=1 invented a minute
            mins = float(r["minutes"])
            if mins < 0 or not math.isfinite(mins):
                # negative rendered -500 worker-min; NaN/Infinity (json.loads
                # accepts both) rendered nan/inf worker-min and poisoned the sum
                raise ValueError("negative or non-finite minutes")
            if isinstance(r.get("side"), str):
                # " Ravi " read unknown, so a real ravi stamp never cured the
                # D48 one-sided RED; side is a two-value token, normalize it
                r["side"] = r["side"].strip().lower()
        except (ValueError, KeyError, TypeError, AttributeError):
            out.append({"malformed": line[:80]})  # counted RED below, never silent
            continue
        if start <= t <= end: out.append(r)
    return out

GEN_RX = re.compile(r"HOURLY RATES — generated (\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z)")

def check_fresh(plans, max_min, now):
    """(code, msg) for plan/HOURLY_RATES.md quote-time freshness."""
    f = os.path.join(plans, "plan", "HOURLY_RATES.md")
    if not os.path.exists(f):
        return 2, "HOURLY_RATES.md missing; regenerate before quoting"
    m = GEN_RX.search(open(f, errors="replace").read())
    if not m:
        return 2, "HOURLY_RATES.md has no parseable generated stamp; regenerate"
    gen = dt.datetime.strptime(m.group(1), "%Y-%m-%dT%H:%M:%SZ").replace(
        tzinfo=dt.timezone.utc)
    age = (now - gen).total_seconds() / 60.0
    if age < 0:
        return 3, f"HOURLY_RATES.md generated {-age:.0f}m in the future; regenerate"
    if age > max_min:
        return 3, (f"HOURLY_RATES.md stale: generated {age:.0f}m ago, "
                   f"bound {max_min:g}m; regenerate before quoting")
    stamps = gap_stamps(plans, dt.datetime.min.replace(tzinfo=dt.timezone.utc),
                        dt.datetime.max.replace(tzinfo=dt.timezone.utc)) or []
    newer = [r for r in stamps if not r.get("malformed")
             and dt.datetime.fromisoformat(r.get("ts") or r.get("at")) > gen]
    if newer:
        return 3, (f"HOURLY_RATES.md predates {len(newer)} gap stamp(s); "
                   "table cannot contain them, regenerate before quoting")
    return 0, f"HOURLY_RATES.md fresh: generated {age:.0f}m ago, bound {max_min:g}m"

ACTIVE_END = ("SUBMITTED", "BLOCKED", "HELD", "ESCALATED", "REJECTED",
              "DONE", "INVALIDATED", "KILLED", "CANCELLED")

def parse_instance(txt):
    _side = FIELD(txt, "side")
    side = _side.split()[0] if _side else "?"
    ev, intervals, open_since, bad_hist = [], [], None, 0
    for ts, _a, b in HIST.findall(txt):
        try:
            t = dt.datetime.fromisoformat(ts)
            if t.tzinfo is None:
                # naive history stamp crashed render comparing against the
                # aware window (TypeError, no RED): one malformed instance
                # killed the whole table -- count it malformed, never guess
                # a timezone for a stamp that did not carry one
                raise ValueError("naive history ts")
        except ValueError:
            bad_hist += 1; continue
        ev.append((t, b))
        if b == "CLAIMED" and open_since is None:
            open_since = t
        elif b in ACTIVE_END and open_since is not None:
            intervals.append((open_since, t)); open_since = None
    if open_since is not None: intervals.append((open_since, None))
    _cb = FIELD(txt, "claimed_by")
    return dict(type=FIELD(txt, "type_id"), side=side,
                claimed_by=_cb.strip(),
                worker=worker_side(_cb),
                bucket=bucket(FIELD(txt, "run_kind")),
                lifecycle=FIELD(txt, "lifecycle"), events=ev,
                intervals=intervals, bad_hist=bad_hist)

def collect(plans, start, end, parsed=None):
    counts, depth, types, wcounts, cross = Counter(), Counter(), Counter(), Counter(), Counter()
    par = dict(claimed_now=0, holders=set(), holders_unnamed=0,
               claimers_window=set(), claimers_window_unnamed=0, sweep=[])
    # TLDR-1932b: render() collects current + prior windows; parsing all
    # 1291 instances twice cost ~8s under load. Parse once, reuse.
    if parsed is None:
        parsed = [parse_instance(open(f, errors="replace").read())
                  for f in glob.glob(os.path.join(plans, "job_instances", "*.md"))]
    for r in parsed:
        if r["bad_hist"]: par["bad_hist"] = par.get("bad_hist", 0) + r["bad_hist"]
        if r["lifecycle"] in ("CLAIMABLE", "CLAIMED"):
            depth[(r["bucket"], r["side"], r["lifecycle"])] += 1
        if r["lifecycle"] == "CLAIMED":
            par["claimed_now"] += 1
            if r["claimed_by"]: par["holders"].add(r["claimed_by"].lower())
            else: par["holders_unnamed"] += 1
        for lo, hi in r["intervals"]:
            lo_c, hi_c = max(lo, start), min(hi or end, end)
            if hi is None and r["lifecycle"] not in ("CLAIMED", "RUNNING"):
                # stale open interval: lifecycle moved on with no end stamp;
                # counting it to window-end invents concurrency (peak read 11
                # from 9 pre-window stale intervals, 2026-12-17) -- exclude, count
                if lo_c < hi_c: par["stale_open"] = par.get("stale_open", 0) + 1
            elif lo_c < hi_c: par["sweep"] += [(lo_c, 1), (hi_c, -1)]
            if start <= lo <= end:
                if r["claimed_by"]: par["claimers_window"].add(r["claimed_by"].lower())
                else: par["claimers_window_unnamed"] += 1
        for t, b in r["events"]:
            if start <= t <= end and b in EVENTS:
                counts[(r["bucket"], r["side"], b)] += 1
                wcounts[(r["bucket"], r["worker"], b)] += 1
                if b == "CLAIMED" and r["worker"] in ("ravi", "noema") and r["worker"] != r["side"]:
                    cross[(r["bucket"], r["side"], r["worker"])] += 1
                if b == "DONE": types[(r["bucket"], r["type"])] += 1
    cur = peak = 0
    for _t, d in sorted(par.pop("sweep"), key=lambda x: (x[0], x[1])):
        cur += d; peak = max(peak, cur)
    par["peak_active"] = peak
    return counts, depth, types, wcounts, cross, par

def lane_wakes(plans, start, end):
    """Proxy only: timestamped lane TLDR files (ET filenames) in window."""
    out = Counter()
    for f in glob.glob(os.path.join(plans, "hq", "lane_tldr", "*", "*.md")) + glob.glob(os.path.join(plans, "hq", "lane_wakeup", "*", "*.md")):  # WAKEUP rename: legacy lane_tldr + new lane_wakeup (Hadi 22:19-22:22)
        m = re.match(r"^(\d{8})-(\d{4})(-resp)?\.md$", os.path.basename(f))
        if not m: continue
        t = dt.datetime.strptime(m.group(1) + m.group(2), "%Y%m%d%H%M")
        t = t.replace(tzinfo=dt.timezone(dt.timedelta(hours=-5))).astimezone(dt.timezone.utc)
        if start <= t <= end:
            out[(os.path.basename(os.path.dirname(f)), "resp" if m.group(3) else "wake")] += 1
    return out

COV_MAX_AGE_MIN = 30   # coverage.json older than this is recomputed live (source: sprint cadence 5m x 6, D49 bound named here)

def load_coverage(plans, now):
    """Coverage summary {type: {gaps, held_gaps, ...}} or (None, why). plan/coverage.json when fresh,
    else computed live by core/jobs/coverage.py (same truth GRADUATED_COVERAGE.md prints). Fail closed."""
    f = os.path.join(plans, "plan", "coverage.json")
    try:
        d = json.load(open(f))
        g = dt.datetime.fromisoformat(str(d.get("generated", "")).replace("Z", "+00:00"))
        if g.tzinfo is None: g = g.replace(tzinfo=dt.timezone.utc)
        if 0 <= (now - g).total_seconds() / 60 <= COV_MAX_AGE_MIN and isinstance(d.get("summary"), dict):
            return d["summary"], f"plan/coverage.json {g:%H:%MZ}"
    except Exception:
        pass
    try:
        sys.path.insert(0, os.path.join(plans, "core", "jobs"))
        import coverage as _cov
        res = _cov.compute(_cov.load(plans), plans)
        # TLDR-1932b: the live compute never refreshed coverage.json, so
        # every run past the 30m bound paid it again. Cache it atomically
        # (same shape coverage.write_outputs writes); best-effort only.
        try:
            tmp = f + ".tmp"
            with open(tmp, "w") as fh:
                json.dump({"generated": now.strftime("%Y-%m-%dT%H:%M:%SZ"), **res}, fh, indent=1)
            os.replace(tmp, f)
        except Exception:
            pass
        return res["summary"], "coverage.py live"
    except Exception as e:
        return None, f"coverage unreadable ({type(e).__name__}: {str(e)[:60]})"

def prod_state(prod_done, claimable, cov, cov_src):
    """MAIN-1905r (Hadi 2026-12-16 19:00: "If there is no production job left that is not a bad thing...
    if all production jobs are completed then ... focus on the other bottleneck graduate more jobs").
    RED only for true starvation: owed-and-unminted (coverage gaps, holds excluded) or minted-and-unclaimed
    production. Coverage complete (incl. held-for-calibration) = caught up, graduation is the bottleneck."""
    if prod_done: return "", ""
    if cov is None: return " RED", f"production state unknown: {cov_src} (fail closed)"
    gaps = sum(int(v.get("gaps") or 0) for v in cov.values())
    held = sum(int(v.get("held_gaps") or 0) for v in cov.values())
    if gaps or claimable:
        return " RED starved", f"production starved: {gaps} owed-unminted gap(s), {claimable} minted-unclaimed ({cov_src})"
    return " ✅ caught up → graduation is the bottleneck", \
        f"production caught up: coverage gaps 0, {held} held-for-calibration ({cov_src}); idle production capacity → graduation"

def render(plans, minutes, now, cov="auto"):
    end, start = now, now - dt.timedelta(minutes=minutes)
    parsed = [parse_instance(open(f, errors="replace").read())
              for f in glob.glob(os.path.join(plans, "job_instances", "*.md"))]
    counts, depth, types, wcounts, cross, par = collect(plans, start, end, parsed)
    stamps = gap_stamps(plans, start, end)
    wakes = lane_wakes(plans, start, end)
    prod_done = sum(counts[("production", s, "DONE")] for s in ("noema", "ravi", "pool"))
    grad_done = sum(counts[("graduation", s, "DONE")] for s in ("noema", "ravi", "pool"))
    gap_good = [] if stamps is None else [r for r in stamps if not r.get("malformed")]
    gap_n = len(gap_good)
    gap_sides = {side: sum(1 for r in gap_good if r.get("side") == side) for side in ("noema", "ravi")}
    gap_unknown = gap_n - sum(gap_sides.values())
    # D48 (n-2447): stamps are both-leads by design, but live rows are all
    # side=noema; a one-sided window must read as that side's floor, never
    # as a both-leads rate. Unknown-side legacy rows do not cure one-sidedness.
    gap_one_sided = [side for side, n in gap_sides.items()
                     if n and not gap_sides["ravi" if side == "noema" else "noema"]]
    # C417 supervising: same-length prior window, computed from the same stamps
    p_end = start - dt.timedelta(seconds=1)
    p_start = p_end - dt.timedelta(minutes=minutes) + dt.timedelta(seconds=1)
    p_counts, _pd, _pt, _pw, _pc, p_par = collect(plans, p_start, p_end, parsed)
    p_stamps = gap_stamps(plans, p_start, p_end)
    def _done(c, b): return sum(c[(b, s, "DONE")] for s in ("noema", "ravi", "pool"))
    def _starts(c): return sum(c[(b, s, "CLAIMED")] for b in ("production", "graduation")
                               for s in ("noema", "ravi", "pool"))
    angles = [("production done", prod_done, _done(p_counts, "production")),
              ("graduation done", grad_done, _done(p_counts, "graduation")),
              ("gap units", None if stamps is None else gap_n,
               None if p_stamps is None else len([r for r in p_stamps if not r.get("malformed")])),
              ("starts", _starts(counts), _starts(p_counts)),
              ("peak parallel", par["peak_active"], p_par["peak_active"])]
    scored = [(n, c, q) for n, c, q in angles if c is not None and q is not None]
    improved = sum(1 for _n, c, q in scored if c > q)
    sup_line = (f"SUPERVISING (current vs prior {minutes} min): " + " · ".join(
        f"{n} n/a (uninstrumented)" if c is None or q is None else
        f"{n} {c} vs {q} {'↑' if c > q else '↓' if c < q else '='}"
        for n, c, q in angles)
        + f" — improved in {improved}/{len(scored)} angles")
    per_h = 60.0 / minutes
    def _rate(b, side): return counts[(b, side, "DONE")] * per_h
    bucket_line = ("Buckets done/h by side: "
        f"production ravi {_rate('production','ravi'):g} noema {_rate('production','noema'):g} · "
        f"graduation ravi {_rate('graduation','ravi'):g} noema {_rate('graduation','noema'):g} · "
        + ("gap uninstrumented" if stamps is None else
           f"gap ravi {gap_sides['ravi'] * per_h:g} noema {gap_sides['noema'] * per_h:g} "
           f"unknown {gap_unknown * per_h:g}"))
    claimable = sum(depth[("production", s, "CLAIMABLE")] for s in ("noema", "ravi", "pool"))
    cov_src = "given"
    if prod_done == 0 and cov == "auto": cov, cov_src = load_coverage(plans, now)
    tag, why = prod_state(prod_done, claimable, cov if cov != "auto" else None, cov_src)
    L = [f"THROUGHPUT (last {minutes} min): production {prod_done * per_h:g}/h"
         + tag
         + f" · graduation {grad_done * per_h:g}/h · gap/side-quest {gap_n * per_h:g}/h"
         + (" RED uninstrumented" if stamps is None else
            f" ({gap_one_sided[0]}-only stamps, both-leads floor)" if gap_one_sided else ""),
         f"# HOURLY RATES — generated {now:%Y-%m-%dT%H:%M:%SZ} by core/jobs/hourly_rates.py; do not hand-edit",
         "", f"Window: last {minutes} min ({start:%H:%M}–{end:%H:%M} UTC). Source: job_instances history stamps.",
         "Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.",
         ] + ([f"Production state: {why}"] if why else []) + [
         "", "| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |",
         "|---|---|---:|---:|---:|---:|---:|---:|"]
    for b in ("production", "graduation", "adopted", "unknown"):
        for side in ("noema", "ravi", "pool"):
            row = [counts[(b, side, e)] for e in EVENTS]
            d = [depth[(b, side, s)] for s in ("CLAIMABLE", "CLAIMED")]
            if any(row) or any(d):
                L.append(f"| {b} | {side} | " + " | ".join(map(str, row + d)) + " |")
    for b in ("production", "graduation"):
        tot = {e: sum(counts[(b, s, e)] for s in ("noema", "ravi", "pool")) for e in EVENTS}
        L.append(f"| **{b} total** | both | {tot['CLAIMED']} | {tot['SUBMITTED']} | {tot['DONE']} | {tot['REJECTED']} | "
                 f"{sum(depth[(b,s,'CLAIMABLE')] for s in ('noema','ravi','pool'))} | "
                 f"{sum(depth[(b,s,'CLAIMED')] for s in ('noema','ravi','pool'))} |")
    done_types = sorted(((n, b, t) for (b, t), n in types.items()), reverse=True)
    L += ["", f"PARALLEL: claimed now {par['claimed_now']} held by {len(par['holders'])} named claimer(s)"
          + (f" + {par['holders_unnamed']} unnamed" if par["holders_unnamed"] else "")
          + f" · distinct named claimers claiming in window {len(par['claimers_window'])}"
          + (f" + {par['claimers_window_unnamed']} unnamed claim(s)" if par["claimers_window_unnamed"] else "")
          + f" · peak concurrent active instances in window {par['peak_active']}"
          + (f" ({par['stale_open']} stale open interval(s) excluded: non-active lifecycle, no end stamp)"
             if par.get("stale_open") else "")
          + " (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)",
          ] + ([f"RED malformed history stamps (unparseable or naive, not counted): {par['bad_hist']}"]
               if par.get("bad_hist") else []) + [
          sup_line, bucket_line,
          "", "DONE by type in window: " + (", ".join(f"{t} ({b}) {n}" for n, b, t in done_types) or "none"),
          "", "By worker side (claimed_by, n-2265: instance side != worker side;",
          "claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):",
          "| bucket | worker side | claimed | submitted | done | rejected |",
          "|---|---|---:|---:|---:|---:|"]
    for b in ("production", "graduation", "adopted", "unknown"):
        for w in ("ravi", "noema", "ambiguous", "unknown"):
            row = [wcounts[(b, w, e)] for e in EVENTS]
            if any(row):
                L.append(f"| {b} | {w} | " + " | ".join(map(str, row)) + " |")
    L.append("Cross-side claims in window (instance side -> worker side): " +
             (", ".join(f"{b} {s}->{w} {n}" for (b, s, w), n in sorted(cross.items())) or "none"))
    if stamps is None:
        L += ["", "GAP / SIDE-QUEST: UNINSTRUMENTED — no hq/gap_stamps.jsonl yet; gap units land as",
              "notes/checker commits, not instances, so no stamp exists to count and any number",
              "here would be invented. Fix (r-1246): each gap stream appends one JSON line",
              "{ts, stream, unit, sha, minutes} to hq/gap_stamps.jsonl in the unit's own commit."]
    else:
        good = [r for r in stamps if not r.get("malformed")]
        bad = [r for r in stamps if r.get("malformed")]
        mins = sum(float(r.get("minutes") or 0) for r in good)
        L += ["", f"GAP / SIDE-QUEST (hq/gap_stamps.jsonl): {len(good)} units, {mins:g} worker-min in window"
              f" · by side: noema {gap_sides['noema']}, ravi {gap_sides['ravi']}, unknown {gap_unknown}"]
        if gap_one_sided:
            L += [f"RED one-sided gap stamps (D48): window stamps are {gap_one_sided[0]}-only; "
                  "the gap rate above is that side's floor, not a both-leads rate — "
                  "the other lead's streams append {side} stamps in-unit to cure it"]
        L += [f"- {r.get('stream','?')} {r.get('unit','?')} {str(r.get('sha','?'))[:9]} {r.get('minutes','?')}m"
              for r in good]
        if bad:
            L += [f"RED malformed gap stamps (unparseable, not counted): {len(bad)}"]
            L += [f"- {r['malformed']}" for r in bad]
    L += ["Proxy (lane TLDR files in window, NOT gap units): " +
          (", ".join(f"{k[0]} {k[1]} {v}" for k, v in sorted(wakes.items())) or "none"),
          "", "Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).",
          "Production claimable 0 with coverage complete/held is not starvation; graduation claimable",
          "all on one side is allocation, named in PIPELINE.md RED lines."]
    return "\n".join(L) + "\n"

def selftest():
    import tempfile, shutil
    d = tempfile.mkdtemp()
    try:
        os.makedirs(os.path.join(d, "job_instances")); os.makedirs(os.path.join(d, "hq", "lane_tldr", "Execute"))
        now = dt.datetime(2026, 12, 16, 22, 45, tzinfo=dt.timezone.utc)
        def inst(name, kind, side, life, hist, claimed_by=""):
            open(os.path.join(d, "job_instances", name), "w").write(
                f"---\ntype_id: T-{name}\nrun_kind: {kind}\nside: {side}\nclaimed_by: {claimed_by}\nlifecycle: {life}\nhistory:\n{hist}---\n")
        inst("a.md", "production", "ravi", "DONE",
             "- 2026-12-16T22:10:00+00:00 CLAIMABLE->CLAIMED x\n- 2026-12-16T22:30:00+00:00 SUBMITTED->DONE x\n",
             claimed_by="Context-2210")
        inst("b.md", "test", "noema", "CLAIMABLE",
             "- 2026-12-16T20:00:00+00:00 SUBMITTED->DONE old, outside window\n")
        inst("c.md", "adopted", "ravi", "DONE",
             "- 2026-12-16T22:40:00+00:00 SUBMITTED->DONE x\n")
        inst("d.md", "banana", "noema", "CLAIMED",
             "- 2026-12-16T22:41:00+00:00 CLAIMABLE->CLAIMED x\n")
        inst("e.md", "test", "noema", "CLAIMED",
             "- 2026-12-16T22:20:00+00:00 CLAIMABLE->CLAIMED x\n", claimed_by="Ravi-leg-1737")
        inst("f.md", "test", "noema", "HELD",   # stale open interval: claimed pre-window, no end stamp
             "- 2026-12-16T21:00:00+00:00 CLAIMABLE->CLAIMED x\n", claimed_by="Stale-2100")
        open(os.path.join(d, "hq", "lane_tldr", "Execute", "20261216-1730.md"), "w").write("x")
        s = render(d, 60, now)
        assert "| production | ravi | 1 | 0 | 1 | 0 | 0 | 0 |" in s, s
        assert "| graduation | noema | 1 | 0 | 0 | 0 | 1 | 1 |" in s, s  # old DONE excluded; claim is plant e
        assert "| adopted | ravi | 0 | 0 | 1 | 0 | 0 | 0 |" in s, s     # never merged into production
        assert "| unknown | noema | 1 | 0 | 0 | 0 | 0 | 1 |" in s, s    # banana kind named, not dropped
        assert "UNINSTRUMENTED" in s and "Execute wake 1" in s, s
        assert "| production | ravi | 1 | 0 | 1 | 0 |" in s, s        # worker side from claimed_by
        assert "graduation noema->ravi 1" in s, s                      # cross-side claim named
        # C417 plants: d+e claimed now (e named, d unnamed); a+e named claimers
        # in window + d unnamed; a(22:10-22:30) overlaps e(22:20-open) -> peak 2
        assert "PARALLEL: claimed now 2 held by 1 named claimer(s) + 1 unnamed" in s, s
        assert "distinct named claimers claiming in window 2 + 1 unnamed claim(s)" in s, s
        assert "peak concurrent active instances in window 2" in s, s
        assert "(1 stale open interval(s) excluded" in s, s   # f must not inflate peak to 3
        # C417 supervising plants: prior window 20:45-21:44 holds only f's
        # 21:00 claim (start, stale-open so peak 0); current prod/grad done
        # 1/0, starts a+e=2 (d unknown bucket excluded), peak 2; gap uninstrumented leaves denominator
        assert "SUPERVISING (current vs prior 60 min): production done 1 vs 0 ↑" in s, s
        assert "graduation done 0 vs 0 =" in s and "gap units n/a (uninstrumented)" in s, s
        assert "starts 2 vs 1 ↑" in s and "peak parallel 2 vs 0 ↑" in s, s
        assert "improved in 3/4 angles" in s, s
        assert "Buckets done/h by side: production ravi 1 noema 0 · graduation ravi 0 noema 0 · gap uninstrumented" in s, s
        assert worker_side("Execute-1655") == "noema" and worker_side("Reviews-1") == "ambiguous"
        assert worker_side("") == "unknown" and worker_side("noema-queueR99") == "noema"
        # objquest114 plant: naive/unparseable history stamps must not crash
        # render (naive vs aware TypeError) nor count; named RED instead
        inst("g.md", "test", "noema", "DONE",
             "- 2026-12-16T22:25:00 CLAIMABLE->CLAIMED naive\n"
             "- not-a-time SUBMITTED->DONE garbage\n")
        s_bad = render(d, 60, now)
        assert "RED malformed history stamps (unparseable or naive, not counted): 2" in s_bad, s_bad
        assert "| graduation | noema | 1 | 0 | 0 | 0 | 1 | 1 |" in s_bad, s_bad  # neither stamp counted
        os.unlink(os.path.join(d, "job_instances", "g.md"))
        open(os.path.join(d, "hq", "gap_stamps.jsonl"), "w").write(
            '{"ts":"2026-12-16T22:15:00+00:00","stream":"objquest1","unit":"splice","sha":"abc1234567","minutes":12}\n'
            '{"ts":"2026-12-16T20:00:00+00:00","stream":"old","unit":"x","sha":"def","minutes":99}\n')
        s2 = render(d, 60, now)
        assert "1 units, 12 worker-min" in s2 and "objquest1 splice abc123456 12m" in s2, s2
        assert "UNINSTRUMENTED" not in s2, s2
        assert s2.startswith("THROUGHPUT (last 60 min): production 1/h"), s2.splitlines()[0]
        assert "gap/side-quest 1/h" in s2.splitlines()[0], s2.splitlines()[0]
        # legacy at/units stamp counted, malformed named RED not silent (r-1252)
        open(os.path.join(d, "hq", "gap_stamps.jsonl"), "a").write(
            '{"stream":"watchdog1753","units":["a","b"],"minutes":7,"at":"2026-12-16T22:20:00+00:00"}\n'
            'not json at all\n')
        s3 = render(d, 60, now)
        assert "2 units, 19 worker-min" in s3 and "watchdog1753 a+b" in s3, s3
        assert "RED malformed gap stamps" in s3 and "not json at all" in s3, s3
        # watchdog1805 plants: naive ts must not crash, negative minutes RED
        open(os.path.join(d, "hq", "gap_stamps.jsonl"), "a").write(
            '{"ts":"2026-12-16T22:25:00","stream":"naive","unit":"x","sha":"a","minutes":5}\n'
            '{"ts":"2026-12-16T22:26:00+00:00","stream":"neg","unit":"x","sha":"b","minutes":-500}\n')
        s4 = render(d, 60, now)
        assert "RED malformed gap stamps" in s4 and "2 units, 19 worker-min" in s4, s4
        # objquest101 plants (D48 n-2447): one-sided stamps = floor, not both-leads
        open(os.path.join(d, "hq", "gap_stamps.jsonl"), "w").write(
            '{"ts":"2026-12-16T22:15:00+00:00","stream":"objquestX","unit":"a","sha":"abc","minutes":5,"side":"noema"}\n')
        s5 = render(d, 60, now)
        assert "by side: noema 1, ravi 0, unknown 0" in s5 and "RED one-sided gap stamps" in s5, s5
        assert "(noema-only stamps, both-leads floor)" in s5.splitlines()[0], s5.splitlines()[0]
        open(os.path.join(d, "hq", "gap_stamps.jsonl"), "a").write(
            '{"ts":"2026-12-16T22:16:00+00:00","stream":"raviX","unit":"b","sha":"def","minutes":5,"side":"ravi"}\n')
        s6 = render(d, 60, now)
        assert "by side: noema 1, ravi 1, unknown 0" in s6 and "one-sided" not in s6, s6
        # objquest106 plants: NaN/Infinity/bool minutes are malformed, never
        # good stamps poisoning worker-min; " Ravi " side normalizes and
        # cures one-sidedness like "ravi"
        open(os.path.join(d, "hq", "gap_stamps.jsonl"), "w").write(
            '{"ts":"2026-12-16T22:15:00+00:00","stream":"a","unit":"x","sha":"1","minutes":NaN,"side":"noema"}\n'
            '{"ts":"2026-12-16T22:16:00+00:00","stream":"b","unit":"y","sha":"2","minutes":Infinity,"side":"noema"}\n'
            '{"ts":"2026-12-16T22:17:00+00:00","stream":"c","unit":"z","sha":"3","minutes":true,"side":"noema"}\n'
            '{"ts":"2026-12-16T22:18:00+00:00","stream":"d","unit":"w","sha":"4","minutes":5,"side":"noema"}\n'
            '{"ts":"2026-12-16T22:19:00+00:00","stream":"e","unit":"v","sha":"5","minutes":5,"side":" Ravi "}\n')
        s7 = render(d, 60, now)
        assert "2 units, 10 worker-min" in s7 and "RED malformed gap stamps" in s7, s7
        assert "by side: noema 1, ravi 1, unknown 0" in s7 and "one-sided" not in s7, s7
        # MAIN-1905r plants (Hadi 19:00): production 0 is RED only when starved
        os.unlink(os.path.join(d, "job_instances", "a.md"))
        z = render(d, 60, now, cov={"T": {"gaps": 0, "held_gaps": 15}})
        assert "production 0/h ✅ caught up → graduation is the bottleneck" in z.splitlines()[0] and "RED starved" not in z, z
        assert "15 held-for-calibration" in z, z
        z = render(d, 60, now, cov={"T": {"gaps": 2, "held_gaps": 0}})
        assert "production 0/h RED starved" in z.splitlines()[0] and "2 owed-unminted" in z, z
        inst("p.md", "production", "ravi", "CLAIMABLE", "")
        z = render(d, 60, now, cov={"T": {"gaps": 0, "held_gaps": 0}})
        assert "RED starved" in z.splitlines()[0] and "1 minted-unclaimed" in z, z   # minted but nobody claims = starved
        os.unlink(os.path.join(d, "job_instances", "p.md"))
        z = render(d, 60, now, cov=None)
        assert "production 0/h RED" in z.splitlines()[0] and "fail closed" in z, z     # unknown coverage never reads caught up
        # objquest7 plants: quote-time freshness (n-2275/n-2278 stale table)
        os.makedirs(os.path.join(d, "plan"))
        os.unlink(os.path.join(d, "hq", "gap_stamps.jsonl"))
        def genfile(stamp):
            open(os.path.join(d, "plan", "HOURLY_RATES.md"), "w").write(
                f"# HOURLY RATES — generated {stamp} by core/jobs/hourly_rates.py\n")
        genfile("2026-12-16T22:40:00Z")
        assert check_fresh(d, 20, now)[0] == 0          # fresh, 5m old
        assert check_fresh(d, 2, now)[0] == 3           # stale vs bound
        open(os.path.join(d, "hq", "gap_stamps.jsonl"), "w").write(
            '{"ts":"2026-12-16T22:44:00+00:00","stream":"x","unit":"y","sha":"z","minutes":1}\n')
        assert check_fresh(d, 20, now)[0] == 3          # stamp after generation
        open(os.path.join(d, "plan", "HOURLY_RATES.md"), "w").write("no stamp\n")
        assert check_fresh(d, 20, now)[0] == 2          # unparseable
        genfile("2026-12-16T23:40:00Z")
        assert check_fresh(d, 20, now)[0] == 3          # future generation
        # TLDR-1932b plant: parse-once collect == parse-per-window collect
        _parsed = [parse_instance(open(f, errors="replace").read())
                   for f in glob.glob(os.path.join(d, "job_instances", "*.md"))]
        _w = (now - dt.timedelta(minutes=60), now)
        assert collect(d, *_w, _parsed)[:5] == collect(d, *_w)[:5]
        assert collect(d, *_w, _parsed)[5]["peak_active"] == collect(d, *_w)[5]["peak_active"]
        print("hourly_rates selftest 37/37 PASS")
    finally:
        shutil.rmtree(d)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--minutes", type=int, default=60)
    ap.add_argument("--now"); ap.add_argument("--out"); ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--check-fresh", type=float, metavar="MINUTES")
    ap.add_argument("--stdout", action="store_true", help="print only, do not write plan/HOURLY_RATES.md")
    a = ap.parse_args()
    if a.selftest: selftest(); sys.exit(0)
    now = dt.datetime.fromisoformat(a.now) if a.now else dt.datetime.now(dt.timezone.utc)
    if now.tzinfo is None: now = now.replace(tzinfo=dt.timezone.utc)
    if a.check_fresh is not None:
        code, msg = check_fresh(PLANS, a.check_fresh, now)
        print(msg); sys.exit(code)
    text = render(PLANS, a.minutes, now)
    print(text)
    # MAIN-1905r: the sprint runs this with no --out and quoted a table stamped 23:25Z at 23:52Z —
    # print-only never regenerated plan/HOURLY_RATES.md. Every run now writes it (--stdout = print only).
    if not a.stdout:
        out = a.out or os.path.join("plan", "HOURLY_RATES.md")
        dest = out if os.path.isabs(out) else os.path.join(PLANS, out)
        tmp = dest + ".tmp"; open(tmp, "w").write(text); os.replace(tmp, dest); print("wrote", dest)
