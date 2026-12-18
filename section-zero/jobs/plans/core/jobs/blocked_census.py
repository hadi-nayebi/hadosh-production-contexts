#!/usr/bin/env python3
"""Blocked/escalated census gate (2026-12-18 sprint/manifesto discrepancy).

Root cause: sprint 03:12 reported ESCALATED 7 from a pre-03:08 local
snapshot; manifesto had already flipped the 7 local ESCALATED pool
instances to HELD (converging to landed git truth, ESCALATED 0 in git
throughout). A census without a surface + sha + time stamp is not
evidence.

This gate reads BOTH surfaces -- local plans/job_instances and fresh
git (FETCH_HEAD of the mirror, caller fetches first) -- and refuses
(exit 1) when BLOCKED/ESCALATED ids diverge between them, so a report
can never silently carry a stale local count as current truth.
Output always stamps git sha + UTC time.

Usage: blocked_census.py [--repo PATH] [--plans PATH] [--selftest]
"""
import collections, glob, io, os, subprocess, sys, tarfile, time

STATES = ("BLOCKED", "ESCALATED")

def lifecycle_of(text):
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    for ln in lines[1:]:
        if ln.strip() == "---":
            break
        if ln.startswith("lifecycle:"):
            return ln.split(":", 1)[1].strip().strip("'\"")
    return None

def census_local(plans):
    out = {}
    for p in sorted(glob.glob(os.path.join(plans, "job_instances", "*.md"))):
        lc = lifecycle_of(open(p, encoding="utf-8", errors="replace").read())
        if lc:
            out[os.path.basename(p)[:-3]] = lc
    return out

def census_git(repo, sha):
    proc = subprocess.run(
        ["git", "-C", repo, "archive", sha, "section-zero/jobs/plans/job_instances"],
        capture_output=True)
    if proc.returncode != 0:
        raise SystemExit(f"git archive failed rc={proc.returncode}: {proc.stderr[:300]!r}")
    out = {}
    with tarfile.open(fileobj=io.BytesIO(proc.stdout)) as tf:
        for m in tf.getmembers():
            if not (m.isfile() and m.name.endswith(".md")):
                continue
            rel = m.name.split("job_instances/", 1)[-1]
            if "/" in rel:
                continue
            lc = lifecycle_of(tf.extractfile(m).read().decode("utf-8", "replace"))
            if lc:
                out[rel[:-3]] = lc
    return out

def divergence(local, git):
    """Ids BLOCKED/ESCALATED on exactly one surface, or in different states."""
    bad = {}
    for i in sorted(set(local) | set(git)):
        l, g = local.get(i), git.get(i)
        if l == g:
            continue
        if l in STATES or g in STATES:
            bad[i] = (l, g)
    return bad

def main(argv):
    if "--selftest" in argv:
        return selftest()
    repo = os.path.expanduser("~/workspace/section-zero/repo")
    plans = os.path.expanduser("~/workspace/section-zero/polish/plans")
    for i, a in enumerate(argv):
        if a == "--repo":
            repo = argv[i + 1]
        if a == "--plans":
            plans = argv[i + 1]
    sha = subprocess.run(["git", "-C", repo, "rev-parse", "FETCH_HEAD"],
                         capture_output=True, text=True).stdout.strip()
    if not sha:
        print("REFUSE: no FETCH_HEAD in mirror; fetch muse/sz-jobs first")
        return 2
    local, git = census_local(plans), census_git(repo, sha)
    stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    for label, data in (("git", git), ("local", local)):
        c = collections.Counter(data.values())
        print(f"{label} @{sha[:10]} {stamp} total={len(data)} "
              + " ".join(f"{s}={c.get(s, 0)}" for s in STATES + ("HELD", "DONE")))
        for s in STATES:
            for i in sorted(k for k, v in data.items() if v == s):
                print(f"  {label} {s} {i}")
    bad = divergence(local, git)
    if bad:
        print(f"REFUSE: BLOCKED/ESCALATED divergence local-vs-git @{sha[:10]} "
              f"(stale snapshot? re-fetch/re-read before reporting):")
        for i, (l, g) in bad.items():
            print(f"  {i}: local={l} git={g}")
        return 1
    print("OK: BLOCKED/ESCALATED agree local == git")
    return 0

def selftest():
    n = 0
    def eq(a, b, msg):
        nonlocal n
        assert a == b, f"{msg}: {a!r} != {b!r}"
        n += 1
    eq(lifecycle_of("---\nlifecycle: HELD\n---\nbody"), "HELD", "parse")
    eq(lifecycle_of("---\nlifecycle: 'ESCALATED'\n---\n"), "ESCALATED", "quoted")
    eq(lifecycle_of("no front matter\nlifecycle: HELD"), None, "no fm")
    eq(lifecycle_of("---\ntitle: x\n---\nlifecycle: HELD"), None, "body not fm")
    # planted: the 03:12 fault -- local ESCALATED 7, git HELD
    local = {f"SEG-IMAGE-U{u}-pool-PROD": "ESCALATED" for u in range(7)}
    local["CAL2"] = "BLOCKED"
    git = {k: "HELD" for k in local}
    git["CAL2"] = "BLOCKED"
    eq(len(divergence(local, git)), 7, "stale local escalated refused")
    eq(divergence(git, git), {}, "agreeing surfaces pass")
    eq(divergence({"A": "DONE"}, {"A": "CLAIMABLE"}), {}, "non-blocked drift ignored")
    eq(divergence({"A": "BLOCKED"}, {}), {"A": ("BLOCKED", None)}, "missing in git")
    print(f"blocked_census selftest PASS {n}/{n}")
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
