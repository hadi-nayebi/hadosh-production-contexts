#!/usr/bin/env python3
"""repeat_warn.py — C219 repeated-warning detector (Hadi 2026-12-16 12:50: "a warning that
repeats is a bug, not a status; any field stale/no-data/not-connected twice gets traced and
fixed that turn"). Until now that rule was prose only (glossary C219 DESCRIBED-ONLY).

Reads, per job, the run history (goal hidden_files/reports/HISTORY.jsonl `blocker` field,
plus ⚠️ lines from report bodies where a body file is available — attached to its run by
body_sha256, else appended at file mtime) and hq/asks.jsonl. A warning segment that appears
in >=2 CONSECUTIVE runs of the same job is flagged, unless a landed fix sits between the
occurrences: an asks.jsonl `close` (its evidence names the fix commit) matching the warning
(same A-<n> id, or >=60% token overlap with the closed ask's text). A fix between breaks the
streak and the repeat is reported as resolved, not flagged. Asks REPEATED already covers open
asks; this covers warning text/fields, which had no detector.

Normalization: case/emoji/punct folded, digits -> # (ages, counts, times change every run),
r-/n- note ids and hex shas folded; A-<n> and C<n> ids kept distinct (different ask/gap =
different warning). Blocker/⚠️ text splits on ';' into segments; '-'/none/empty skipped.

Usage:
  repeat_warn.py [--history PATH] [--asks PATH] [--bodies DIR] [--open-only] [--json]
  repeat_warn.py --selftest
--open-only: only streaks still present in the job's latest run (the sprint/dashboard line);
exit 1 if any flagged, else 0. Default prints every streak in history, exit 0.
Cron line to add (sprint/dashboard body, one command):
  python3 P/core/jobs/repeat_warn.py --open-only   # ⚠️ line per repeat; exit 1 = repeats open

A-442 citation flags: report_log.py records `citation_flags` in HISTORY when a
response cites an r-note older than the report (or missing). Those become
warning segments here (so repeats streak like any warning) and the latest
run's flags print as ⚠️ CITATION lines under --open-only, exit 1.
A-311 inbox freshness: --open-only also runs hq/inbox_fresh.py sync (git
fetch + create-only pull-down of inbox_noema) so the wake reads a fresh
inbox instead of claiming from a stale directory; --no-inbox-sync or
SZ_NO_INBOX_SYNC=1 opts out (selftests, offline).
"""
import collections, datetime, glob, hashlib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PLANS = os.path.dirname(os.path.dirname(HERE))
DEFAULT_HISTORY = os.path.expanduser(
    "~/workspace/goals/section-zero-polish-through-language-space/hidden_files/reports/HISTORY.jsonl")
DEFAULT_ASKS = os.path.join(PLANS, "hq", "asks.jsonl")
DEFAULT_BODIES = os.path.expanduser("~/workspace/scratch")
SKIP = {"", "-", "none", "no blocker", "clean"}


def norm(s):
    s = (s or "").lower()
    keep = {}
    def stash(m):
        k = "zzkeep" + chr(97 + len(keep)) + "zz"; keep[k] = m.group(0); return k
    s = re.sub(r"\ba-\d+\b|\bc\d{2,}\b", stash, s)          # ask/gap ids stay distinct
    s = re.sub(r"\b[rn]-\d+\b", "note", s)                  # note ids churn
    s = re.sub(r"\b[0-9a-f]{7,}\b", "#", s)                 # shas churn
    s = re.sub(r"\d+", "#", s)                              # ages/counts/times churn
    s = re.sub(r"[^a-z#\- ]", " ", s)
    s = re.sub(r"\s+", " ", s).strip(" -")
    for k, v in keep.items():
        s = s.replace(k, v)
    return s


def segments(text):
    """Warning segments from a blocker field or a ⚠️ line."""
    out = []
    if not isinstance(text, str):
        return out
    for part in re.split(r"[;\n|•·]", text):
        n = norm(re.sub(r"⚠️?|warning:?", " ", part, flags=re.I))
        if n not in SKIP and len(n) > 2:
            out.append(n)
    return out


def parse_ts(s):
    if not isinstance(s, str):
        return None
    try:
        dt = datetime.datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=datetime.timezone.utc)


def load_runs(history_path, bodies_dir=None):
    """{job: [ {at, warnings:set} ]} in run order; bodies attach by sha or append by mtime."""
    runs, by_sha = collections.defaultdict(list), {}
    if history_path and os.path.exists(history_path):
        for line in open(history_path, errors="replace"):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if not isinstance(r, dict):
                continue
            flags = r.get("citation_flags") if isinstance(r.get("citation_flags"), list) else []
            flags = [f for f in flags if isinstance(f, dict) and f.get("note")]
            warns = set(segments(r.get("blocker")))
            for f in flags:  # A-442: stale/missing citation is a warning segment
                warns.update(segments(
                    f"stale noema citation {f['note']} predates report"
                    if f.get("reason") == "stale_citation"
                    else f"missing noema citation {f['note']}"))
            run = {"at": r.get("at") if isinstance(r.get("at"), str) else "",
                   "warnings": warns, "citation_flags": flags}
            job = r.get("job") if isinstance(r.get("job"), str) and r.get("job") else "?"
            runs[job].append(run)
            if isinstance(r.get("body_sha256"), str) and r.get("body_sha256"):
                by_sha[r["body_sha256"]] = run
    if bodies_dir and os.path.isdir(bodies_dir):
        for f in sorted(glob.glob(os.path.join(bodies_dir, "*report.txt"))):
            raw = open(f, "rb").read()
            warns = set()
            for line in raw.decode(errors="replace").splitlines():
                if "⚠" in line:
                    warns.update(segments(line))
            if not warns:
                continue
            sha = hashlib.sha256(raw).hexdigest()
            if sha in by_sha:
                by_sha[sha]["warnings"] |= warns
            else:  # body newer than history: it is the job's latest run
                job = re.sub(r"-report\.txt$", "", os.path.basename(f))
                at = datetime.datetime.fromtimestamp(os.path.getmtime(f)).astimezone().isoformat()
                runs[job].append({"at": at, "warnings": warns})
    for job in runs:
        runs[job].sort(key=lambda r: r["at"])
    return runs


def open_citations(runs):
    """A-442: citation flags on each job's LATEST run (still-open false citations)."""
    out = []
    for job, rs in sorted(runs.items()):
        if rs:
            for f in rs[-1].get("citation_flags") or []:
                out.append({"job": job, "at": rs[-1].get("at", ""), **f})
    return out


def inbox_sync_line():
    """A-311: sync local inbox_noema from fresh git; (lines, bad)."""
    sys.path.insert(0, os.path.join(PLANS, "hq"))
    import inbox_fresh
    try:
        r = inbox_fresh.sync()
    except Exception as e:
        return [f"⚠️ INBOX-FRESH unknown: {e} (do not claim inbox is fresh)"], True
    line = (f"inbox_fresh: remote n-{r['remote_newest']} local "
            f"n-{r['local_before']}->n-{r['local_after']} lag {r['lag_notes']} "
            f"materialised {len(r['materialised'])} conflicts {len(r['conflicts'])}")
    bad = bool(r["conflicts"]) or r["local_after"] < r["remote_newest"]
    return [("⚠️ " if bad else "") + line], bad


def load_fixes(asks_path):
    """Landed fixes from asks.jsonl closes: (ts, ask_id, normalized text of ask+evidence)."""
    adds, fixes = {}, []
    if asks_path and os.path.exists(asks_path):
        for line in open(asks_path, errors="replace"):
            try:
                a = json.loads(line)
            except ValueError:
                continue
            if not isinstance(a, dict):
                continue
            aid = a.get("id") if isinstance(a.get("id"), str) else ""
            if a.get("ev") == "add" and aid:
                adds[aid] = a
            elif a.get("ev") == "close":
                src = adds.get(aid, {})
                parts = [x for x in (src.get("what"), src.get("evidence"), a.get("evidence"))
                         if isinstance(x, str)]
                text = norm(" ".join(parts))
                fixes.append({"at": a.get("ts") if isinstance(a.get("ts"), str) else "",
                              "id": aid.lower(), "tokens": set(text.split())})
    return fixes


def fix_between(fixes, warning, t0, t1):
    """A close between two occurrences that matches this warning breaks the streak."""
    wt = set(warning.split())
    p0, p1 = parse_ts(t0), parse_ts(t1)
    for fx in fixes:
        pf = parse_ts(fx.get("at"))
        if p0 is not None and p1 is not None and pf is not None:
            if not (p0 < pf <= p1):
                continue
        elif not (t0 < fx["at"] <= t1):
            continue
        if fx["id"] and fx["id"] in wt:
            return fx
        if wt and len(wt & fx["tokens"]) / len(wt) >= 0.6:
            return fx
    return None


def detect(runs, fixes):
    """Flagged streaks (>=2 consecutive, no fix between) + resolved repeats (fix between)."""
    flagged, resolved = [], []
    newest = max((parse_ts(r["at"]) for rs in runs.values() for r in rs
                  if parse_ts(r["at"])), default=None)
    for job, rs in sorted(runs.items()):
        cur = {}  # warning -> [count, first_at, last_at, last_idx]
        for i, run in enumerate(rs):
            for w in list(cur):
                if w not in run["warnings"]:
                    if cur[w][0] >= 2:
                        flagged.append({"job": job, "warning": w, "count": cur[w][0],
                                        "first": cur[w][1], "last": cur[w][2], "open": False})
                    del cur[w]
            for w in run["warnings"]:
                if w in cur and cur[w][3] == i - 1:
                    fx = fix_between(fixes, w, cur[w][2], run["at"])
                    if fx:
                        resolved.append({"job": job, "warning": w, "count": cur[w][0] + 1,
                                         "first": cur[w][1], "last": run["at"],
                                         "fix": fx["id"] or "close"})
                        cur[w] = [1, run["at"], run["at"], i]  # streak restarts after fix
                        continue
                    cur[w][0] += 1; cur[w][2] = run["at"]; cur[w][3] = i
                else:
                    cur[w] = [1, run["at"], run["at"], i]
        for w, v in cur.items():
            if v[0] >= 2:
                flagged.append({"job": job, "warning": w, "count": v[0], "first": v[1],
                                "last": v[2], "open": v[3] == len(rs) - 1 and newest is not None
                                and parse_ts(v[2]) is not None
                                and (newest - parse_ts(v[2])).total_seconds() <= 6 * 3600})
    flagged.sort(key=lambda x: (-x["count"], x["job"], x["warning"]))
    return flagged, resolved


# RESCUE (Hadi 2026-12-17 00:05-00:08 root cause: mints sat local ~30 min). The sprint already runs
# `repeat_warn.py --open-only` every wake, so the unlanded-instance gate rides here instead of a new
# cron line: local job_instances/*.md older than 10 min, absent from FETCH_HEAD AND not already in
# the commit queue (context/gitq/QUEUE.jsonl) -> one ⚠️ UNLANDED line + ONE jobcommit RESCUE-<HHMM>
# with those instance files and their .files sidecars, so it self-heals instead of only warning.
# Queued-but-unpushed files (pusher paused, stale FETCH_HEAD) are never re-queued. Opt out:
# --no-rescue or SZ_MINT_NO_COMMIT=1 (selftests). Exit 1 when anything was unlanded.
def queued_files(queue_path):
    out = set()
    try:
        for line in open(queue_path):
            try: out.update(json.loads(line).get("files") or [])
            except ValueError: pass
    except OSError: pass
    return out

def rescue_files(inst, iids):
    files = []
    for iid in iids:
        files.append(os.path.join(inst, iid + ".md"))
        sd = os.path.join(inst, iid + ".files")
        if os.path.isdir(sd):
            for r, _, fs in os.walk(sd):
                files += [os.path.join(r, f) for f in sorted(fs)]
    return files

def unlanded_rescue(inst=None, repo=None, queue=None, minutes=10, commit=True, runner=None, stamp=None):
    """Returns (lines, unlanded_ids, rc). rc: 0 ok/none, 2 FETCH_HEAD unreadable, else jobcommit exit."""
    import subprocess
    sys.path.insert(0, HERE); import unlanded_mints as um
    inst = inst or os.path.join(PLANS, "job_instances"); repo = repo or um.REPO
    queue = queue or os.path.join(PLANS, "context", "gitq", "QUEUE.jsonl")
    names = um.remote_names(repo)
    if names is None:
        return [f"⚠️ UNLANDED gate cannot read FETCH_HEAD in {repo}"], [], 2
    q = queued_files(queue)
    u = [(i, m) for i, m in um.unlanded(inst, names, minutes) if f"job_instances/{i}.md" not in q]
    if not u: return [], [], 0
    ids = [i for i, _ in u]
    lines = [f"⚠️ UNLANDED {len(ids)} local instance(s) >{minutes:g}m not in git or queue: " + ", ".join(ids[:12])
             + (f" +{len(ids)-12} more" if len(ids) > 12 else "")]
    rc = 0
    if commit:
        runner = runner or subprocess.run
        jc = os.environ.get("SZ_JOBCOMMIT") or os.path.join(PLANS, "context", "jobcommit.py")
        jid = "RESCUE-" + (stamp or datetime.datetime.now().strftime("%H%M"))
        r = runner(["python3", jc, jid, f"rescue unlanded instances: {', '.join(ids[:6])}",
                    "--files", *rescue_files(inst, ids), "--author", os.environ.get("SZ_AUTHOR") if os.environ.get("SZ_AUTHOR") in ("ravi", "noema") else "ravi"],
                   capture_output=True, text=True)
        rc = 0 if r.returncode in (0, 4) else r.returncode
        lines.append(f"   rescue {jid} {'QUEUED' if rc == 0 else 'FAILED exit %d' % r.returncode}")
    return lines, ids, rc


def selftest():
    import tempfile
    ok = 0
    def runs_of(blockers, job="sz-x"):
        return {job: [{"at": f"2026-12-16T1{i}:00:00-05:00", "warnings": set(segments(b))}
                      for i, b in enumerate(blockers)]}
    # 1 repeat across 2 consecutive runs flagged (age digit churns, same warning)
    f, _ = detect(runs_of(["Noema stale since 12-15; ok", "Noema stale since 12-16"]), [])
    assert len(f) == 1 and f[0]["count"] == 2 and "stale" in f[0]["warning"] and f[0]["open"]; ok += 1
    # 2 single occurrence not flagged
    f, _ = detect(runs_of(["Noema stale since 12-15", "-", "clean"]), [])
    assert f == []; ok += 1
    # 3 repeat with landed fix (ask close, same A-id) between: resolved, not flagged
    fixes = [{"at": "2026-12-16T10:30:00-05:00", "id": "a-48", "tokens": {"citation", "lag"}}]
    f, r = detect(runs_of(["A-48 citation lag", "A-48 citation lag"]), fixes)
    assert f == [] and len(r) == 1 and r[0]["fix"] == "a-48"; ok += 1
    # 4 fix matched by token overlap (no id in warning)
    fixes = [{"at": "2026-12-16T10:30:00-05:00", "id": "a-9",
              "tokens": set(norm("dashboard field not connected stale").split())}]
    f, r = detect(runs_of(["dashboard field not connected", "dashboard field not connected"]), fixes)
    assert f == [] and len(r) == 1; ok += 1
    # 5 non-consecutive repeat not flagged; different A-id is a different warning
    f, _ = detect(runs_of(["A-2 repeated", "-", "A-2 repeated"]), [])
    assert f == []; ok += 1
    f, _ = detect(runs_of(["A-2 repeated", "A-48 repeated"]), [])
    assert f == []; ok += 1
    # 6 three-run streak counts 3, first/last carried; closed streak not open
    f, _ = detect(runs_of(["queue empty", "queue empty", "queue empty", "-"]), [])
    assert len(f) == 1 and f[0]["count"] == 3 and not f[0]["open"] \
        and f[0]["first"].endswith("10:00:00-05:00") and f[0]["last"].endswith("12:00:00-05:00"); ok += 1
    # 7 end-to-end files: history + asks close + body ⚠️ attached by sha
    d = tempfile.mkdtemp()
    body = "[TLDR]\n⚠️ panels no data; queue empty\n"
    sha = hashlib.sha256(body.encode()).hexdigest()
    open(f"{d}/sz-x-report.txt", "w").write(body)
    hist = [json.dumps({"at": "2026-12-16T10:00:00-05:00", "job": "sz-x",
                        "blocker": "panels no data", "body_sha256": sha}),
            json.dumps({"at": "2026-12-16T10:10:00-05:00", "job": "sz-x",
                        "blocker": "panels no data"})]
    open(f"{d}/HISTORY.jsonl", "w").write("\n".join(hist))
    open(f"{d}/asks.jsonl", "w").write("")
    f, _ = detect(load_runs(f"{d}/HISTORY.jsonl", d), load_fixes(f"{d}/asks.jsonl"))
    assert len(f) == 1 and f[0]["warning"] == "panels no data" and f[0]["count"] == 2; ok += 1
    # 9-12 RESCUE plants: unlanded old instance rescued with sidecar; queued one skipped; landed/fresh skipped; no commit when clean
    import subprocess, time as _t
    d = tempfile.mkdtemp(); repo = f"{d}/repo"; inst = f"{d}/inst"; os.makedirs(inst)
    subprocess.run(["git", "init", "-q", repo], check=True)
    tree = "section-zero/jobs/plans/job_instances/"; os.makedirs(f"{repo}/{tree}")
    open(f"{repo}/{tree}LANDED.md", "w").write("x")
    env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
    subprocess.run(["git", "-C", repo, "add", "-A"], check=True); subprocess.run(["git", "-C", repo, "commit", "-qm", "t"], check=True, env=env)
    sha = subprocess.run(["git", "-C", repo, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    open(f"{repo}/.git/FETCH_HEAD", "w").write(f"{sha}\t\tbranch 'x'\n")
    old = _t.time() - 30 * 60
    for n in ("LANDED", "LOST", "QUEUED", "FRESH"):
        open(f"{inst}/{n}.md", "w").write("x")
        if n != "FRESH": os.utime(f"{inst}/{n}.md", (old, old))
    os.makedirs(f"{inst}/LOST.files"); open(f"{inst}/LOST.files/out.json", "w").write("{}")
    open(f"{d}/Q.jsonl", "w").write(json.dumps({"files": ["job_instances/QUEUED.md"]}) + "\n")
    calls = []
    class _R:
        def __init__(s_, rc): s_.returncode, s_.stdout, s_.stderr = rc, "", ""
    lines, ids, rc = unlanded_rescue(inst, repo, f"{d}/Q.jsonl", runner=lambda c, **k: calls.append(c) or _R(0), stamp="0010")
    assert ids == ["LOST"] and rc == 0 and lines[0].startswith("⚠️ UNLANDED 1"); ok += 1
    assert calls[-1][2] == "RESCUE-0010" and calls[-1][5:7] == [f"{inst}/LOST.md", f"{inst}/LOST.files/out.json"]; ok += 1
    open(f"{d}/Q.jsonl", "a").write(json.dumps({"files": ["job_instances/LOST.md"]}) + "\n"); n0 = len(calls)
    assert unlanded_rescue(inst, repo, f"{d}/Q.jsonl", runner=lambda c, **k: calls.append(c) or _R(0)) == ([], [], 0) and len(calls) == n0; ok += 1
    assert unlanded_rescue(inst, f"{d}/nope", f"{d}/Q.jsonl")[2] == 2; ok += 1
    import shutil; shutil.rmtree(d)
    # 13-18 evasion plants (objquest145): newline/pipe segment split, tz fix, naive mix,
    # malformed history/asks/blocker, exact CLI
    f, _ = detect(runs_of(["stale field\nqueue empty", "stale field"]), [])
    assert len(f) == 1 and f[0]["warning"] == "stale field"; ok += 1
    f, _ = detect(runs_of(["stale field | queue empty", "stale field"]), [])
    assert len(f) == 1 and f[0]["warning"] == "stale field"; ok += 1
    fixes = [{"at": "2026-12-16T15:30:00+00:00", "id": "a-48", "tokens": {"citation", "lag"}}]
    f, r = detect(runs_of(["A-48 citation lag", "A-48 citation lag"]), fixes)
    assert f == [] and len(r) == 1; ok += 1
    f, _ = detect({"j": [{"at": "2026-12-16T10:00:00", "warnings": {"stale field"}},
                         {"at": "2026-12-16T11:00:00-05:00", "warnings": {"stale field"}}]}, [])
    assert len(f) == 1; ok += 1
    d = tempfile.mkdtemp()
    open(f"{d}/h.jsonl", "w").write(
        '123\n{"at": 9, "job": ["x"], "blocker": ["stale"]}\n'
        '{"at": "2026-12-16T10:00:00-05:00", "job": "j", "blocker": "stale field"}\n'
        '{"at": "2026-12-16T11:00:00-05:00", "job": "j", "blocker": "stale field"}\n')
    open(f"{d}/a.jsonl", "w").write('{"ev": "close", "id": 48, "ts": 9, "evidence": 3}\n')
    f, _ = detect(load_runs(f"{d}/h.jsonl", None), load_fixes(f"{d}/a.jsonl"))
    assert len(f) == 1 and segments(123) == []; ok += 1
    assert main(["--selftest", "extra"]) == 2 and main(["--bogus"]) == 2 \
        and main(["--history"]) == 2 and main(["--json", "--json"]) == 2; ok += 1
    shutil.rmtree(d)
    # 19-20 A-442: citation_flags become a repeatable warning + open citation line
    d = tempfile.mkdtemp()
    hist = [json.dumps({"at": f"2026-12-17T15:{m}:00-05:00", "job": "sz-x",
                        "blocker": "-",
                        "citation_flags": [{"note": f"r-{n}", "reason": "stale_citation",
                                            "age_s": 600}]})
            for m, n in (("22", 1962), ("42", 1966))]
    open(f"{d}/H.jsonl", "w").write("\n".join(hist))
    runs = load_runs(f"{d}/H.jsonl", None)
    f, _ = detect(runs, [])
    assert len(f) == 1 and "stale noema citation" in f[0]["warning"] and f[0]["count"] == 2; ok += 1
    oc = open_citations(runs)
    assert len(oc) == 1 and oc[0]["note"] == "r-1966" and oc[0]["job"] == "sz-x"; ok += 1
    shutil.rmtree(d)
    print(f"repeat_warn selftest PASS {ok}/20")


def main(argv):
    if argv == ["--selftest"]:
        selftest(); return 0
    opts, flags, i = {}, set(), 0
    while i < len(argv):
        a = argv[i]
        if a in ("--history", "--asks", "--bodies"):
            if a in opts or i + 1 >= len(argv):
                print(f"usage: repeat_warn.py [--history P] [--asks P] [--bodies D] "
                      f"[--open-only] [--json] [--no-rescue] [--no-inbox-sync] | --selftest", file=sys.stderr)
                return 2
            opts[a] = argv[i + 1]; i += 2
        elif a in ("--open-only", "--json", "--no-rescue", "--no-inbox-sync"):
            if a in flags:
                print("usage: duplicate flag " + a, file=sys.stderr); return 2
            flags.add(a); i += 1
        else:
            print("usage: unknown argument " + a, file=sys.stderr); return 2
    def arg(name, default):
        return opts.get(name, default)
    runs = load_runs(arg("--history", DEFAULT_HISTORY), arg("--bodies", DEFAULT_BODIES))
    fixes = load_fixes(arg("--asks", DEFAULT_ASKS))
    flagged, resolved = detect(runs, fixes)
    citations = open_citations(runs)
    open_only = "--open-only" in flags
    shown = [f for f in flagged if f["open"]] if open_only else flagged
    if "--json" in flags:
        print(json.dumps({"flagged": shown, "resolved": resolved,
                          "citations": citations}, indent=1))
    else:
        for f in shown:
            print(f"⚠️ REPEAT {f['job']} ×{f['count']} {f['first']}..{f['last']}"
                  f"{' OPEN' if f['open'] else ''}: {f['warning']}")
        for c in citations:
            print(f"⚠️ CITATION {c['job']} {c['at']}: {c['note']} {c.get('reason')}"
                  + (f" {c['age_s']}s before report" if c.get("age_s") is not None else "")
                  + " -- cite via hq/cite_noema.py")
        for r in resolved:
            print(f"✅ resolved-by-fix {r['job']} ×{r['count']} {r['first']}..{r['last']}"
                  f" fix={r['fix']}: {r['warning']}")
        print(f"repeat_warn: {len(shown)} flagged"
              f"{' open' if open_only else ''} / {len(flagged)} total streaks, "
              f"{len(resolved)} resolved-by-fix, {sum(len(v) for v in runs.values())} runs scanned")
    rescued = []
    inbox_bad = False
    if open_only and "--json" not in flags and "--no-inbox-sync" not in flags \
            and not os.environ.get("SZ_NO_INBOX_SYNC"):
        try:
            lines, inbox_bad = inbox_sync_line()
            for l in lines: print(l)
        except Exception as e:
            print(f"⚠️ INBOX-FRESH gate failed: {e}"); inbox_bad = True
    if open_only and "--json" not in flags:
        commit = "--no-rescue" not in flags and not os.environ.get("SZ_MINT_NO_COMMIT")
        try:
            lines, rescued, _rc = unlanded_rescue(commit=commit)
            for l in lines: print(l)
        except Exception as e:
            print(f"⚠️ UNLANDED gate failed: {e}")
    return 1 if (open_only and (shown or rescued or citations or inbox_bad)) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
