#!/usr/bin/env python3
"""unlanded_mints.py — local job instances older than N minutes that are not on muse/sz-jobs.

MINT-0005 (Hadi 2026-12-17 00:05 root cause): a mint worker wrote ~28
instances from 23:31 and committed none until 00:02, so lanes saw nothing
for ~30 min. jobs.py mint now queues its own commit; this gate catches any
instance written by another path (hand edit, older minter, failed queue).

Reads the EXISTING FETCH_HEAD of the local mirror (never fetches: the sprint
fetches; this stays off the GitHub budget). Compares by file name.

  python3 plans/core/jobs/unlanded_mints.py [--minutes 10] [--repo DIR] [--inst DIR]
  python3 plans/core/jobs/unlanded_mints.py --selftest
exit 0 = none unlanded, 1 = unlanded listed, 2 = cannot read FETCH_HEAD,
bad --minutes (must be finite, > 0), or unreadable instance dir.
"""
import os, sys, time, subprocess, tempfile, shutil, argparse, math

HERE = os.path.dirname(os.path.abspath(__file__))
PLANS = os.path.normpath(os.path.join(HERE, "..", ".."))
REPO = os.path.expanduser("~/workspace/section-zero/repo")
TREE = "section-zero/jobs/plans/job_instances/"


def remote_names(repo, tree=TREE, run=subprocess.run, sleep=time.sleep, attempts=12):
    # TLDR-1140d (2026-12-18 11:40): FETCH_HEAD in the shared mirror is
    # rewritten by concurrent fetches (pusher 60s cycle + sprint fetch +
    # inbox_fresh sync inside repeat_warn itself); a mid-rewrite ls-tree
    # fails once and this gate reported "cannot read FETCH_HEAD" right
    # after a successful fetch, then read clean minutes later. Same race
    # demand_stat.pin_ref (BACKLOG-W13) and lane_wake ASKSW2 already
    # retry. Retry with short backoff; still None (fail closed) if every
    # attempt fails.
    for rnd in range(2):
        tries = attempts if rnd == 0 else 3
        for i in range(tries):
            r = run(["git", "-C", repo, "ls-tree", "--name-only", "FETCH_HEAD", tree],
                    capture_output=True, text=True)
            if not r.returncode:
                return {os.path.basename(l) for l in r.stdout.splitlines() if l.strip()}
            if i + 1 < tries:
                sleep(min(0.1 * 2 ** i, 1.0))  # TLDR-1249g: ~8.5s window, 1.5s lost to a depth-1500 fetch
        if rnd == 0:
            # TLDR-1249g: FETCH_HEAD can be left empty (0 bytes) by a dead
            # concurrent fetch; retry alone never heals it. Refetch once.
            run(["git", "-C", repo, "fetch", "-q", "--depth", "1500",
                 "origin", "muse/sz-jobs"], capture_output=True, text=True)
    return None


def fetch_head_age_min(repo):
    p = os.path.join(repo, ".git", "FETCH_HEAD")
    return (time.time() - os.path.getmtime(p)) / 60 if os.path.exists(p) else None


def unlanded(inst, names, minutes, now=None):
    # objquest124: a NaN/inf threshold compares False against every age,
    # so --minutes nan silently reported zero unlanded forever; a
    # non-positive threshold flags fresh files. Refuse, never guess.
    if isinstance(minutes, bool) or not isinstance(minutes, (int, float)) \
            or not math.isfinite(minutes) or minutes <= 0:
        raise ValueError(f"bad --minutes {minutes!r}: must be finite and > 0")
    now = now or time.time(); out = []
    for f in sorted(os.listdir(inst)):
        path = os.path.join(inst, f)
        if not f.endswith(".md") or os.path.islink(path) or not os.path.isfile(path):
            continue  # a directory/symlink named *.md is not an instance
        age = (now - os.path.getmtime(os.path.join(inst, f))) / 60
        if age >= minutes and f not in names:
            out.append((f[:-3], round(age)))
    return out


def selftest():
    ok = 0; d = tempfile.mkdtemp()
    try:
        repo = os.path.join(d, "repo"); inst = os.path.join(d, "inst"); os.makedirs(inst)
        subprocess.run(["git", "init", "-q", repo], check=True)
        os.makedirs(os.path.join(repo, TREE))
        open(os.path.join(repo, TREE, "LANDED-1.md"), "w").write("x")
        env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
        subprocess.run(["git", "-C", repo, "add", "-A"], check=True)
        subprocess.run(["git", "-C", repo, "commit", "-qm", "t"], check=True, env=env)
        sha = subprocess.run(["git", "-C", repo, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        open(os.path.join(repo, ".git", "FETCH_HEAD"), "w").write(f"{sha}\t\tbranch 'x'\n")
        names = remote_names(repo); assert names == {"LANDED-1.md"}, names; ok += 1
        old = time.time() - 30 * 60
        for n in ("LANDED-1", "LOCAL-OLD", "LOCAL-NEW"):
            open(os.path.join(inst, n + ".md"), "w").write("x")
        os.utime(os.path.join(inst, "LANDED-1.md"), (old, old))
        os.utime(os.path.join(inst, "LOCAL-OLD.md"), (old, old))
        os.makedirs(os.path.join(inst, "LOCAL-OLD.files"))          # sidecar dirs ignored
        u = unlanded(inst, names, 10)
        assert [x[0] for x in u] == ["LOCAL-OLD"], u; ok += 1     # planted unlanded caught, landed + fresh skipped
        assert unlanded(inst, names | {"LOCAL-OLD.md"}, 10) == []; ok += 1
        assert remote_names(os.path.join(d, "nope"), sleep=lambda s: None) is None; ok += 1  # unreadable -> None -> exit 2
        # TLDR-1140d plant: mid-rewrite FETCH_HEAD fails twice, then reads -> names, not None;
        # persistent failure still fails closed after all attempts
        class _R:
            def __init__(s_, rc, out=""): s_.returncode, s_.stdout = rc, out
        calls = {"n": 0}
        def flaky(cmd, **k):
            calls["n"] += 1
            return _R(128) if calls["n"] < 3 else _R(0, TREE + "LANDED-1.md\n")
        assert remote_names(repo, run=flaky, sleep=lambda s: None) == {"LANDED-1.md"} \
            and calls["n"] == 3; ok += 1
        calls["n"] = 0
        assert remote_names(repo, run=lambda c, **k: (calls.__setitem__("n", calls["n"] + 1), _R(128))[1],
                            sleep=lambda s: None) is None and calls["n"] == 16; ok += 1  # TLDR-1249g 12+fetch+3
        for bad in (float("nan"), float("inf"), -5, 0, True, "10"):
            try:
                unlanded(inst, names, bad); raise AssertionError(bad)
            except ValueError:
                pass
        ok += 1  # objquest124: non-finite/non-positive threshold refused, not silent zero
        os.makedirs(os.path.join(inst, "DIR.md")); os.utime(os.path.join(inst, "DIR.md"), (old, old))
        assert [x[0] for x in unlanded(inst, names, 10)] == ["LOCAL-OLD"]; ok += 1  # dir named *.md ignored
    finally:
        shutil.rmtree(d)
    print(f"selftest PASS {ok}/{ok}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--minutes", type=float, default=10)
    ap.add_argument("--repo", default=REPO)
    ap.add_argument("--inst", default=os.path.join(PLANS, "job_instances"))
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    names = remote_names(a.repo)
    if names is None:
        print(f"UNLANDED-MINTS cannot read FETCH_HEAD in {a.repo}"); sys.exit(2)
    age = fetch_head_age_min(a.repo)
    try:
        u = unlanded(a.inst, names, a.minutes)
    except (ValueError, OSError) as e:
        print(f"UNLANDED-MINTS cannot check {a.inst}: {e}"); sys.exit(2)
    print(f"FETCH_HEAD age {age:.0f}m" if age is not None else "FETCH_HEAD age ?")
    for iid, m in u:
        print(f"UNLANDED {iid} local {m}m")
    print(f"UNLANDED-MINTS {len(u)} (older than {a.minutes:g}m, absent from FETCH_HEAD)")
    sys.exit(1 if u else 0)


if __name__ == "__main__":
    main()
