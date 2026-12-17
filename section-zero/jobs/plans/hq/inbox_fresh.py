#!/usr/bin/env python3
"""inbox_fresh.py -- A-311: make the local Noema inbox fresh before reading it.

Root cause (2026-12-17 05:43, A-311): local inbox_noema stopped at n-2441
while n-2442..n-2453 had landed on muse/sz-jobs, so main claimed "no new
notes" from a stale directory. Pull-down only happened inside a pusher
cycle, and that morning every cycle was refused before fetching
(fetch_gate >=50 remote blobs pre-refusal, since removed by A-335; hybrid
local-object reads since PUSHFIX-1429). Residual hole: pull-down still
rides the pusher cycle (60s floor, content-pace/rate deferrals), so a wake
that reads the local dir can still read stale.

This helper closes it at read time, with no GitHub API: git fetch the
mirror repo (depth 1500), compare FETCH_HEAD's inbox_noema against local,
materialise missing notes create-only from git objects (never overwrite a
differing local file), and print the measured lag. Run before claiming
anything about the newest n-note; repeat_warn.py --open-only runs it too.

  inbox_fresh.py [--repo DIR] [--inbox DIR] [--no-fetch] [--json]
  exit 0 = local == FETCH_HEAD after sync; 1 = still behind/conflict;
  2 = fetch/read failure (lag unknown -- say so, never claim fresh).
--selftest plants a temp repo: missing note materialised, differing local
file untouched and reported, already-fresh is a no-op.
"""
import argparse, datetime, fcntl, hashlib, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PLANS = os.path.dirname(HERE)
REPO = os.path.expanduser("~/workspace/section-zero/repo")
INBOX = os.path.join(HERE, "inbox_noema")
PRE = "section-zero/jobs/plans/hq/inbox_noema/"


def git(repo, *args, binary=False):
    r = subprocess.run(["git", "-C", repo, *args], capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args[:2])} exit {r.returncode}: "
                           + r.stderr.decode(errors="replace")[:200])
    return r.stdout if binary else r.stdout.decode(errors="replace")


def newest(names):
    ns = [int(m.group(1)) for n in names
          for m in [re.match(r"n-(\d+)", os.path.basename(n))] if m]
    return max(ns) if ns else 0


def sync(repo=REPO, inbox=INBOX, fetch=True):
    """Returns dict: head, head_at, remote_newest, local_before, local_after,
    materialised[], conflicts[], lag_notes (remote-local before)."""
    if fetch:
        lock = os.path.join(repo, ".git", "inbox_fresh.lock")
        with open(lock, "a+") as lf:
            fcntl.flock(lf, fcntl.LOCK_EX)
            git(repo, "fetch", "-q", "--depth", "1500", "origin", "muse/sz-jobs")
    # pin the sha: FETCH_HEAD moves under concurrent fetches (pusher), and a
    # mid-sync move made `git show FETCH_HEAD:...` fail invalid-object.
    head = git(repo, "rev-parse", "FETCH_HEAD").strip()
    head_at = git(repo, "log", "-1", "--format=%cI", head).strip()
    # ls-tree with blob shas: compare locally by hash, `git show` only the
    # missing files (a show per note over ~2600 notes took >60s).
    remote = {}
    for line in git(repo, "ls-tree", "-r", head, PRE).splitlines():
        meta, _, path = line.partition("\t")
        parts = meta.split()
        if len(parts) == 3 and path.startswith(PRE):
            rel = path[len(PRE):]
            if re.match(r"(n-\d+[^/]*\.md|_alloc/n-\d+\.lock)$", rel):
                remote[rel] = parts[2]
    local_before = newest(os.listdir(inbox)) if os.path.isdir(inbox) else 0
    materialised, conflicts = [], []
    for rel in sorted(remote):
        dst = os.path.join(inbox, rel)
        if os.path.exists(dst):
            d = open(dst, "rb").read()
            if hashlib.sha1(b"blob %d\0" % len(d) + d).hexdigest() != remote[rel]:
                conflicts.append(rel)   # never overwrite local work
            continue
        data = git(repo, "show", f"{head}:{PRE}{rel}", binary=True)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        try:
            fd = os.open(dst, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o660)
        except FileExistsError:
            continue
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        materialised.append(rel)
    local_after = newest(os.listdir(inbox)) if os.path.isdir(inbox) else 0
    return {"head": head, "head_at": head_at,
            "remote_newest": newest(list(remote)), "local_before": local_before,
            "local_after": local_after, "materialised": materialised,
            "conflicts": conflicts,
            "lag_notes": max(0, newest(list(remote)) - local_before)}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=REPO)
    ap.add_argument("--inbox", default=INBOX)
    ap.add_argument("--no-fetch", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        r = sync(a.repo, a.inbox, fetch=not a.no_fetch)
    except Exception as e:
        print(f"⚠️ INBOX-FRESH unknown: {e} (do not claim inbox is fresh)")
        return 2
    if a.json:
        print(json.dumps(r))
    else:
        print(f"inbox_fresh: remote newest n-{r['remote_newest']} "
              f"(head {r['head'][:9]} {r['head_at']}), local "
              f"n-{r['local_before']} -> n-{r['local_after']}, "
              f"lag was {r['lag_notes']} note(s), materialised "
              f"{len(r['materialised'])}, conflicts {len(r['conflicts'])}")
        for c in r["conflicts"]:
            print(f"⚠️ INBOX-FRESH conflict (local differs, untouched): {c}")
    return 1 if (r["conflicts"] or r["local_after"] < r["remote_newest"]) else 0


def selftest():
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        repo, inbox = os.path.join(td, "repo"), os.path.join(td, "inbox_noema")
        os.makedirs(os.path.join(repo, PRE)); os.makedirs(inbox)
        env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t",
                   GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
        subprocess.run(["git", "init", "-q", repo], check=True)
        for name, body in (("n-1-a.md", "one\n"), ("n-2-b.md", "two\n")):
            open(os.path.join(repo, PRE, name), "w").write(body)
        os.makedirs(os.path.join(repo, PRE, "_alloc"))
        open(os.path.join(repo, PRE, "_alloc", "n-2.lock"), "w").write("n-2\n")
        subprocess.run(["git", "-C", repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", repo, "commit", "-qm", "t"], check=True, env=env)
        sha = subprocess.run(["git", "-C", repo, "rev-parse", "HEAD"],
                             capture_output=True, text=True).stdout.strip()
        open(os.path.join(repo, ".git", "FETCH_HEAD"), "w").write(f"{sha}\t\tbranch 'x'\n")
        open(os.path.join(inbox, "n-1-a.md"), "w").write("one\n")
        r = sync(repo, inbox, fetch=False)          # lagging local: n-2 pulled down
        assert r["lag_notes"] == 1 and r["local_after"] == 2, r
        assert open(os.path.join(inbox, "n-2-b.md")).read() == "two\n"
        assert os.path.exists(os.path.join(inbox, "_alloc", "n-2.lock"))
        r = sync(repo, inbox, fetch=False)          # fresh: no-op
        assert r["lag_notes"] == 0 and r["materialised"] == [], r
        open(os.path.join(inbox, "n-2-b.md"), "w").write("local edit\n")
        r = sync(repo, inbox, fetch=False)          # differing local: untouched, named
        assert r["conflicts"] == ["n-2-b.md"], r
        assert open(os.path.join(inbox, "n-2-b.md")).read() == "local edit\n"
    print("inbox_fresh selftest 3/3 OK")
    return 0


if __name__ == "__main__":
    sys.exit(selftest() if sys.argv[1:] == ["--selftest"] else main())
