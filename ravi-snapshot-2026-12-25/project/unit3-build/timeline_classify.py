#!/usr/bin/env python3
"""Reproducible job classification for U1-VS-U3-TIMELINE.md (SYS-U1-VS-U3-TIMELINE-2, Dec 25 2026).

Why: round 1 quoted "59% of jobs / 48% of worker-minutes on process" with no rule
and no job list (REV-SYS-U1-VS-U3-TIMELINE: shortcut). This script states three
classification rules, applies each to every register row once, and writes the
numbers plus the full per-class job lists. Same snapshot + same --now = same bytes.

Usage (from unit3-build/):
    python3 timeline_classify.py                # writes proof/timeline2/classes.json + CLASSES.md
    python3 timeline_classify.py --check        # regenerate in memory, compare to the files on disk
Inputs: proof/timeline2/jobs-snapshot.json (frozen copy of hidden_files/ops/jobs.json,
read 2026-12-25 22:11 EST), dailies-snapshot.json. The pipeline's own label
(focus.job_kind) and timestamp reader (drift_check.parse_t) are imported from
hidden_files/ops so there is one definition; their SHA-256 is recorded in the
output, so a later edit to them shows up as a hash change, not a silent drift.
Read only; changes no job.
"""
import argparse, datetime as _dt, hashlib, json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OPS = os.path.expanduser("~/workspace/goals/section-zero-blender-film/hidden_files/ops")
sys.path.insert(0, OPS)
import focus  # noqa: E402  (job_kind: the dashboard/throughput video-vs-system label)
from drift_check import parse_t  # noqa: E402  (reads ISO strings AND epoch floats)

PROOF = os.path.join(HERE, "proof", "timeline2")
SNAP = os.path.join(PROOF, "jobs-snapshot.json")
DAILIES = os.path.join(PROOF, "dailies-snapshot.json")
NOW_DEFAULT = "2026-12-25T22:11:24-05:00"   # time the snapshot was read
EST = _dt.timezone(_dt.timedelta(hours=-5))

# Windows: focus start -> first render/draft start (U1, U2: RENDER-S1 01:45,
# RENDER-U2 13:27:29 epoch stamp, as throughput.py measures 99 / 683.5 min).
# U3 has no render or draft yet: its window is focus start -> snapshot time.
WINDOWS = {
    "U1": ("2026-12-25T00:06:00-05:00", "2026-12-25T01:45:00-05:00", "focus -> RENDER-S1 start"),
    "U2": ("2026-12-25T02:04:00-05:00", 1798223249.8341098, "focus -> RENDER-U2 start"),
    "U3": ("2026-12-25T16:31:09-05:00", None, "focus -> snapshot (no render/draft yet)"),
}

# Rule C vocabulary: job ids whose work is a gate, check, scanner, staging,
# compare, audit, proof or dry run (film checks included). Matched on the id
# only (ids are stable identities; task text is free prose). Every matched job
# is listed in the output, so any row can be disputed by name.
CHECK_ID = re.compile(r"(GATE|CHECK|(^|-)CI(-|$)|COMPARE|AUDIT|SCANNER|STAGING|PREFLIGHT|SELFTEST|"
                      r"FLOORS|OVERLAP|INFRAME|RECHECK|PROOF|VERIFY|DRYRUN|KNOWN-BAD|MUTANT|RETIRE)")


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def t_start(j):
    return parse_t(j.get("started_at") or j.get("started"))


def t_finish(j):
    v = j.get("finished_at") or j.get("finished") or j.get("closed_at")
    if isinstance(v, bool):
        return None
    t = parse_t(v)
    return t if t is not None and math.isfinite(t) and t > 0 else None


def targets(j):
    r = j.get("reviews")
    if isinstance(r, str):
        return [r]
    return [x for x in (r or []) if isinstance(x, str)]


def types(j):
    return set(str(j.get("type") or "").split("+"))


def classify(reg):
    jobs = reg["jobs"]
    by = {j["id"]: j for j in jobs}
    a = {j["id"]: focus.job_kind(j, reg) == "system" for j in jobs}   # Rule A

    memo = {}

    def b(jid, seen=()):                                             # Rule B
        if jid in memo:
            return memo[jid]
        j = by[jid]
        v = a[jid] or "ops" in types(j)
        if not v and "review" in types(j):
            ts = [t for t in targets(j) if t in by and t not in seen]
            v = bool(ts) and all(b(t, seen + (jid,)) for t in ts)
        memo[jid] = v
        return v

    memo_c = {}

    def c(jid, seen=()):                                             # Rule C
        if jid in memo_c:
            return memo_c[jid]
        j = by[jid]
        v = b(jid) or bool(CHECK_ID.search(jid))
        if not v and "review" in types(j):
            ts = [t for t in targets(j) if t in by and t not in seen]
            v = bool(ts) and all(c(t, seen + (jid,)) for t in ts)
        memo_c[jid] = v
        return v

    return {j["id"]: {"A": a[j["id"]], "B": b(j["id"]), "C": c(j["id"])} for j in jobs}


def run(now_iso):
    reg = json.load(open(SNAP))
    dailies = json.load(open(DAILIES))["items"]
    now = parse_t(now_iso)
    cls = classify(reg)
    out = {"inputs": {"jobs_snapshot_sha256": sha(SNAP), "dailies_snapshot_sha256": sha(DAILIES),
                      "focus_py_sha256": sha(os.path.join(OPS, "focus.py")),
                      "drift_check_py_sha256": sha(os.path.join(OPS, "drift_check.py")),
                      "register_rows": len(reg["jobs"]), "now": now_iso},
           "rules": {
               "A": "pipeline label: focus.job_kind(job) == 'system' (explicit kind field first; for "
                    "unlabelled rows: SYSTEM_ID id prefixes, type ops, reviews of system, no unit)",
               "B": "A, or type includes ops, or a review whose every reviewed job is B "
                    "(catches reviews of system work that carry kind=video)",
               "C": "B, or job id matches CHECK_ID (gate/check/CI/compare/audit/scanner/staging/"
                    "preflight/selftest/floors/overlap/inframe/recheck/proof/verify/dryrun/"
                    "known-bad/mutant/retire), or a review whose every reviewed job is C; "
                    "includes film checks, so C is an upper bound on 'not making film'"},
           "worker_minutes_rule": "finish - start for each job started in the window; finish read from "
                                  "finished_at|finished|closed_at as ISO string or epoch float; jobs "
                                  "with no finish count 0 (lower bound); finish <= start or a stamp "
                                  "after the snapshot is a bad stamp, counts 0 and is listed. Includes "
                                  "queue/wait time (cpu.lock, Blender admission), not pure work.",
           "units": {}}
    future = sorted(j["id"] for j in reg["jobs"] if t_start(j) and t_start(j) > now)
    out["start_after_snapshot"] = future
    for u, (s, e, label) in WINDOWS.items():
        t0 = parse_t(s)
        t1 = parse_t(e) if e is not None else now
        inw = sorted((j for j in reg["jobs"] if t_start(j) is not None and t0 <= t_start(j) < t1),
                     key=lambda j: (t_start(j), j["id"]))
        mins, bad, unfinished = {}, [], []
        for j in inw:
            f = t_finish(j)
            if f is None:
                unfinished.append(j["id"]); mins[j["id"]] = 0.0
            elif f <= t_start(j) or f > now:
                bad.append(j["id"]); mins[j["id"]] = 0.0
            else:
                mins[j["id"]] = (f - t_start(j)) / 60
        tot_n, tot_m = len(inw), sum(mins.values())
        # first dailies item about THIS unit (named "Unit N" in its text) after focus start
        un = re.compile(r"\bUnit %s\b" % u[1:])
        first_watch = next((d for d in sorted(dailies, key=lambda d: d["t"])
                            if t0 <= d["t"] and un.search(d["what"])), None)
        row = {"window": [_dt.datetime.fromtimestamp(t0, EST).isoformat(),
                          _dt.datetime.fromtimestamp(t1, EST).isoformat(timespec="seconds"), label],
               "window_min": round((t1 - t0) / 60, 1),
               "jobs": tot_n, "worker_min": round(tot_m),
               "bad_stamps": bad, "no_finish": unfinished,
               "first_watchable_of_this_unit": first_watch and {"when": first_watch["when"],
                                                                  "what": first_watch["what"]},
               "classes": {}}
        for k in "ABC":
            ids = [j["id"] for j in inw if cls[j["id"]][k]]
            m = sum(mins[i] for i in ids)
            row["classes"][k] = {"jobs": len(ids), "jobs_pct": round(100 * len(ids) / tot_n) if tot_n else 0,
                                 "worker_min": round(m),
                                 "worker_min_pct": round(100 * m / tot_m) if tot_m else 0,
                                 "ids": ids}
        out["units"][u] = row
    return out


def render_md(o):
    L = ["# Timeline classes (generated by unit3-build/timeline_classify.py; do not edit by hand)", "",
         f"Snapshot: jobs.json read {o['inputs']['now']} ({o['inputs']['register_rows']} rows), "
         f"sha256 {o['inputs']['jobs_snapshot_sha256']}.", "",
         "## Rules", ""]
    for k, v in o["rules"].items():
        L.append(f"- **{k}**: {v}")
    L += ["", f"Worker-minutes: {o['worker_minutes_rule']}", "",
          "## Side by side", "",
          "| | window | min | jobs | worker-min | A jobs | A w-min | B jobs | B w-min | C jobs | C w-min | bad stamps | no finish |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for u, r in o["units"].items():
        cs = r["classes"]
        cell = lambda k, a, b: f"{cs[k][a]} ({cs[k][b]}%)"
        L.append(f"| {u} | {r['window'][2]} | {r['window_min']} | {r['jobs']} | {r['worker_min']} | "
                 f"{cell('A','jobs','jobs_pct')} | {cell('A','worker_min','worker_min_pct')} | "
                 f"{cell('B','jobs','jobs_pct')} | {cell('B','worker_min','worker_min_pct')} | "
                 f"{cell('C','jobs','jobs_pct')} | {cell('C','worker_min','worker_min_pct')} | "
                 f"{len(r['bad_stamps'])} | {len(r['no_finish'])} |")
    L += ["", f"Jobs whose start stamp is after the snapshot (VM clock wrote UTC labelled -05:00; "
              f"excluded from every window): {', '.join(o['start_after_snapshot']) or 'none'}", ""]
    for u, r in o["units"].items():
        L += [f"## {u} job lists ({r['window'][0]} -> {r['window'][1]})", ""]
        fw = r["first_watchable_of_this_unit"]
        L.append(f"- First dailies item naming this unit after focus: {fw['when'] + ' ' + fw['what'] if fw else 'none'}")
        L.append(f"- Bad stamps ({len(r['bad_stamps'])}): {', '.join(r['bad_stamps']) or 'none'}")
        L.append(f"- No finish yet ({len(r['no_finish'])}): {', '.join(r['no_finish']) or 'none'}")
        for k in "ABC":
            ids = r["classes"][k]["ids"]
            L.append(f"- **{k}** ({len(ids)}): {', '.join(ids) or 'none'}")
        L.append("")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--now", default=NOW_DEFAULT)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    o = run(a.now)
    js = json.dumps(o, indent=1, sort_keys=True) + "\n"
    md = render_md(o) + "\n"
    pj, pm = os.path.join(PROOF, "classes.json"), os.path.join(PROOF, "CLASSES.md")
    if a.check:
        ok = open(pj).read() == js and open(pm).read() == md
        print("REPRODUCED byte-identical" if ok else "MISMATCH")
        sys.exit(0 if ok else 1)
    open(pj, "w").write(js)
    open(pm, "w").write(md)
    for u, r in o["units"].items():
        cs = r["classes"]
        print(u, r["jobs"], r["worker_min"], *(f"{k}:{cs[k]['jobs']}/{cs[k]['jobs_pct']}%,"
                                               f"{cs[k]['worker_min']}/{cs[k]['worker_min_pct']}%" for k in "ABC"),
              "bad", len(r["bad_stamps"]), "nofin", len(r["no_finish"]))


if __name__ == "__main__":
    main()
