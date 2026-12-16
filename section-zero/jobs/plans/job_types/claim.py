#!/usr/bin/env python3
"""Code-enforced claim gate for type work (Ravi + Noema streams wrote the same review/fix twice
on 2026-12-15 even with prose claim files; Noema 13:08: "claim partition needs enforcement in code").

  claim.py take    <TYPE> <review|fix> <ravi|noema> <stream> [--git] [--ttl MIN]
  claim.py release <TYPE> <review|fix> <ravi|noema> <stream>
  claim.py list    [--git]
  claim.py holds   <TYPE> <review|fix> <ravi|noema> [--git]   exit 0 if that lead holds/held it at the current version
  claim.py --selftest

Lock = job_types/_claims/locks/<TYPE>.<kind>.v<N>.lock, N read from the type file's `version:` line,
created with O_EXCL (first writer wins; no stream can overwrite another). Per type+kind+version, so a
version bump frees the next round by itself.
  exit 0 = yours   exit 3 = already held (holder printed)   exit 2 = usage / unknown type
Expiry: a lock older than --ttl (default 30) minutes may be taken over: under a create-only
mutex the stale lock is re-read and deleted, then O_EXCL create (only one contender wins). The
takeover is printed; no .expired-<ts> file is left behind (PAPER-2015), the new lock overwrites
the same path in git.
Release renames the lock to .released-<ts> (kept as the record of who did the round).
--git: fetch muse/sz-jobs (depth 1500, never truncating the shared mirror the dashboard reads) into ~/workspace/section-zero/repo and refuse if the OTHER lead
holds the same lock in FETCH_HEAD (section-zero/jobs/plans/job_types/_claims/locks/) and it is not expired.
Repo dir elsewhere (Noema's VM has no ~/workspace/section-zero/repo): set CLAIM_REPO=<path to a clone>
(and CLAIM_BRANCH / CLAIM_GIT_PREFIX if the layout differs). A missing repo dir exits 2 naming the
expected path and CLAIM_REPO, never a traceback or a stale-head read.
Never calls the GitHub API. Locks reach git through context/jobcommit.py like any other file.
"""
import datetime as dt, json, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
LOCKS = os.environ.get("CLAIM_LOCKS") or os.path.join(HERE, "_claims", "locks")
REPO = os.environ.get("CLAIM_REPO") or os.path.expanduser("~/workspace/section-zero/repo")
BRANCH = os.environ.get("CLAIM_BRANCH") or "muse/sz-jobs"
GITDIR = os.environ.get("CLAIM_GIT_PREFIX") or "section-zero/jobs/plans/job_types/_claims/locks"
TTL = 30
SKEW_MIN = 2.0          # an `at` more than this far in the future is corrupt -> expired-eligible
FIXES = True            # selftest flips this off to prove each planted hole fails without the fix
INF = float("inf")


class FetchError(Exception):
    pass
KINDS, LEADS = ("review", "fix"), ("ravi", "noema")


def now():
    return dt.datetime.now(dt.timezone.utc).astimezone()


def type_version(tid, root=None):
    root = root or os.environ.get("CLAIM_TYPES") or HERE
    for g in os.listdir(root):
        p = os.path.join(root, g, f"{tid}.md")
        if not g.startswith("_") and os.path.isfile(p):
            m = re.search(r"^version:\s*(\d+)", open(p, encoding="utf-8").read(), re.M)
            if m:
                return int(m.group(1))
    return None


def lock_name(tid, kind, ver):
    return f"{tid}.{kind}.v{ver}.lock"


def parse(txt):
    try:
        return json.loads(txt)
    except Exception:
        return {}


def age_min(info, path=None):
    """Lock age in minutes. Holes found by Noema n-1808 (2026-12-15): a future `at` gave a negative
    age (never expired) and an unparseable lock gave 0 (never expired). Now: future beyond SKEW_MIN
    = corrupt = INF (expired-eligible); unparseable/missing `at` ages by file mtime, or INF when there
    is no file (a git copy)."""
    try:
        a = (now() - dt.datetime.fromisoformat(info["at"])).total_seconds() / 60
    except Exception:
        if not FIXES:
            return 0.0
        if path:
            try:
                m = (now().timestamp() - os.path.getmtime(path)) / 60
            except OSError:
                return INF
            return INF if m < -SKEW_MIN else max(m, 0.0)
        return INF
    if FIXES and a < -SKEW_MIN:
        return INF
    return max(a, 0.0) if FIXES else a


def require_repo():
    """--git needs a clone at REPO; absent (e.g. Noema's VM) must say where + how to repoint, exit 2."""
    if not os.path.isdir(REPO):
        raise FetchError(f"repo dir {REPO} does not exist; --git needs a clone/mirror with branch "
                         f"{BRANCH} there — clone it, or point CLAIM_REPO=<path-to-clone> "
                         f"(CLAIM_BRANCH / CLAIM_GIT_PREFIX if the layout differs)")
    if not os.path.exists(os.path.join(REPO, ".git")):
        raise FetchError(f"repo dir {REPO} exists but is not a git repo (no .git); --git needs a "
                         f"clone/mirror with branch {BRANCH} — or point CLAIM_REPO=<path-to-clone>")


def git_fetch():
    """Fetch muse/sz-jobs; a failure stops the claim (exit 2), never reads a stale FETCH_HEAD."""
    require_repo()
    try:
        r = subprocess.run(["git", "-C", REPO, "fetch", "-q", "--depth", "1500", "origin", BRANCH],
                           capture_output=True, text=True, timeout=120)
        rc, err = r.returncode, (r.stderr or "").strip().splitlines()[-1:] or [""]
    except Exception as e:          # timeout, missing git
        rc, err = -1, [repr(e)]
    if rc != 0 and FIXES:
        raise FetchError(f"git fetch origin {BRANCH} in {REPO} failed (rc {rc}): {err[0]}")


def pinned_head():
    """FETCH_HEAD as a sha, resolved once. A parallel fetch landing between
    an ls-tree and its shows mixed heads (r-910 fetch race); every multi-read
    path pins first and reads that one head."""
    r = subprocess.run(["git", "-C", REPO, "rev-parse", "--verify", "FETCH_HEAD^{commit}"],
                       capture_output=True, text=True)
    if r.returncode != 0:
        if FIXES:
            raise FetchError(f"cannot resolve FETCH_HEAD in {REPO}: {(r.stderr or '').strip()}")
        return "FETCH_HEAD"  # selftest FIXES-off: reproduce the stale-head hole
    return r.stdout.strip()


def git_lock(name, fetch=True, ref=None):
    """Lock content held at ref (default FETCH_HEAD), or None."""
    require_repo()
    if fetch:
        git_fetch()
        ref = ref or pinned_head()
    r = subprocess.run(["git", "-C", REPO, "show", f"{ref or 'FETCH_HEAD'}:{GITDIR}/{name}"],
                       capture_output=True, text=True)
    return parse(r.stdout) if r.returncode == 0 else None


def git_list(fetch=True, ref=None):
    require_repo()
    if fetch:
        git_fetch()
        ref = ref or pinned_head()
    r = subprocess.run(["git", "-C", REPO, "ls-tree", "--name-only", f"{ref or 'FETCH_HEAD'}:{GITDIR}"],
                       capture_output=True, text=True)
    return [x for x in r.stdout.split() if x.endswith(".lock")] if r.returncode == 0 else []


def git_type_version(tid, ref):
    """Version of tid in the pinned git head, or None (tldr0604, agreed
    r-1005/n-2093: fresh-git version authoritative, local fallback).
    A stale local tree otherwise mints a lock for a superseded version
    while the other lead claims the current one — both 'win'."""
    types_root = os.path.dirname(os.path.dirname(GITDIR))
    r = subprocess.run(["git", "-C", REPO, "ls-tree", "-r", "--name-only",
                        f"{ref}:{types_root}"], capture_output=True, text=True)
    if r.returncode != 0:
        return None
    for rel in r.stdout.split():
        parts = rel.split("/")
        if parts[-1] == f"{tid}.md" and not any(p.startswith("_") for p in parts[:-1]):
            s = subprocess.run(["git", "-C", REPO, "show", f"{ref}:{types_root}/{rel}"],
                               capture_output=True, text=True)
            if s.returncode == 0:
                m = re.search(r"^version:\s*(\d+)", s.stdout, re.M)
                if m:
                    return int(m.group(1))
            return None
    return None


def take(tid, kind, lead, stream, use_git=False, ttl=TTL, fetch=True):
    ver = type_version(tid)
    if ver is None:
        print(f"claim: unknown type {tid}"); return 2
    name = lock_name(tid, kind, ver)
    if use_git:
        try:
            require_repo()
            if fetch:
                git_fetch()
            ref = pinned_head()
            gver = git_type_version(tid, ref)
            if gver is None:
                print(f"claim: WARNING {tid} version unreadable in fresh git; "
                      f"falling back to local v{ver}")
            elif gver != ver:
                print(f"claim: WARNING local {tid} v{ver} != fresh git v{gver}; "
                      f"claiming v{gver} (sync your tree)")
                ver = gver; name = lock_name(tid, kind, ver)
            g = git_lock(name, fetch=False, ref=ref)
        except FetchError as e:
            print(f"claim: {e} -- refusing on a possibly stale head"); return 2
        if g and g.get("lead") != lead and age_min(g) < ttl:
            print(f"HELD in git {name} by {g.get('lead')}/{g.get('stream')} at {g.get('at')}"); return 3
    os.makedirs(LOCKS, exist_ok=True)
    path = os.path.join(LOCKS, name)
    body = json.dumps({"type": tid, "kind": kind, "version": ver, "lead": lead, "stream": stream,
                       "at": now().isoformat(timespec="seconds")})
    for attempt in range(2):
        try:
            fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o660)
        except FileExistsError:
            try:
                info = parse(open(path, encoding="utf-8").read())
            except FileNotFoundError:
                continue
            if attempt == 0 and age_min(info, path) >= ttl:
                # takeover under a create-only mutex, re-reading the lock inside it, so two
                # contenders holding the same stale read can never both rename and both win
                mtx = path + ".takeover"
                try:
                    if os.path.exists(mtx) and (now().timestamp() - os.path.getmtime(mtx)) > 120:
                        os.rename(mtx, f"{mtx}.dead-{now().strftime('%Y%m%dT%H%M%S%f')}")
                    mfd = os.open(mtx, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o660)
                except (FileExistsError, FileNotFoundError):
                    print(f"HELD {name} (another stream is taking it over)"); return 3
                try:
                    os.close(mfd)
                    try:
                        cur = parse(open(path, encoding="utf-8").read())
                    except FileNotFoundError:
                        cur = None
                    if cur is not None:
                        if age_min(cur, path) < ttl:
                            print(f"HELD {name} by {cur.get('lead')}/{cur.get('stream')} at {cur.get('at')}")
                            return 3
                        aged = age_min(cur, path)
                        # PAPER-2015: release the expired lock by deleting it (inside the mutex);
                        # the new lock overwrites the same path in git. No .expired-<ts> file is
                        # left to be committed as paperwork. The takeover line below is the record.
                        os.unlink(path)
                        print(f"TAKEOVER {name}: expired lock of {cur.get('lead')}/{cur.get('stream')} "
                              f"({aged:.0f} min old)")
                    try:
                        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o660)
                    except FileExistsError:
                        print(f"HELD {name} (lost the takeover race)"); return 3
                    with os.fdopen(fd, "w") as fh:
                        fh.write(body + "\n")
                    print(f"CLAIMED {path}"); return 0
                finally:
                    try:
                        os.unlink(mtx)
                    except FileNotFoundError:
                        pass
            print(f"HELD {name} by {info.get('lead')}/{info.get('stream')} at {info.get('at')}"); return 3
        with os.fdopen(fd, "w") as fh:
            fh.write(body + "\n")
        print(f"CLAIMED {path}"); return 0
    print(f"HELD {name} (lost the takeover race)"); return 3


def release(tid, kind, lead, stream):
    ver = type_version(tid)
    path = os.path.join(LOCKS, lock_name(tid, kind, ver)) if ver else ""
    if not path or not os.path.exists(path):
        print("claim: nothing to release"); return 2
    info = parse(open(path, encoding="utf-8").read())
    if info.get("lead") != lead or info.get("stream") != stream:
        print(f"claim: held by {info.get('lead')}/{info.get('stream')}, not yours"); return 3
    dst = f"{path}.released-{now().strftime('%Y%m%dT%H%M%S')}"
    os.rename(path, dst); print(f"RELEASED {dst}"); return 0


def holds(tid, kind, lead, ver=None, use_git=True, fetch=False):
    """True if `lead` holds (or held and released) the lock at version ver, locally or in FETCH_HEAD."""
    ver = ver or type_version(tid)
    if ver is None:
        return False
    name = lock_name(tid, kind, ver)
    cands = []
    if os.path.isdir(LOCKS):
        for f in os.listdir(LOCKS):
            if f == name or f.startswith(name + ".released-"):
                cands.append(parse(open(os.path.join(LOCKS, f), encoding="utf-8").read()))
    if use_git:
        require_repo()
        if fetch:
            git_fetch()
        ref = pinned_head()  # ls-tree + shows read one head (r-910)
        r = subprocess.run(["git", "-C", REPO, "ls-tree", "--name-only", f"{ref}:{GITDIR}"],
                           capture_output=True, text=True)
        for f in r.stdout.split():
            if f == name or f.startswith(name + ".released-"):
                cands.append(git_lock(f, fetch=False, ref=ref) or {})
    return any(c.get("lead") == lead for c in cands)


def list_locks(use_git=False):
    rows = []
    if os.path.isdir(LOCKS):
        for f in sorted(os.listdir(LOCKS)):
            if f.endswith(".lock"):
                i = parse(open(os.path.join(LOCKS, f), encoding="utf-8").read())
                rows.append(("local", f, i, os.path.join(LOCKS, f)))
    if use_git:
        git_fetch(); ref = pinned_head()  # one head for list + shows (r-910)
        for f in git_list(fetch=False, ref=ref):
            rows.append(("git", f, git_lock(f, fetch=False, ref=ref) or {}, None))
    for where, f, i, fp in rows:
        print(f"{where}\t{f}\t{i.get('lead')}/{i.get('stream')}\t{i.get('at')}\t{age_min(i, fp):.0f}min")
    return 0


# ---------------------------------------------------------------- selftest
def selftest():
    global LOCKS, REPO, GITDIR
    import multiprocessing as mp
    d = tempfile.mkdtemp(dir=os.path.expanduser("~/workspace/scratch") if os.path.isdir(os.path.expanduser("~/workspace/scratch")) else None)
    types = os.path.join(d, "types"); os.makedirs(os.path.join(types, "pdf"))
    tf = os.path.join(types, "pdf", "X-ONE.md")
    open(tf, "w").write("---\ntype_id: X-ONE\nversion: 2\n---\n")
    os.environ["CLAIM_TYPES"] = types
    LOCKS = os.path.join(d, "locks")
    ok, total = 0, 0

    def case(label, cond):
        nonlocal ok, total
        total += 1; ok += bool(cond); print(("PASS " if cond else "FAIL ") + label)

    # 1. concurrent takes: exactly one wins (16 processes racing)
    with mp.get_context("fork").Pool(16) as pool:
        rcs = pool.starmap(_race, [(LOCKS, types, i) for i in range(16)])
    case(f"16 concurrent takes -> exactly one exit 0 (got {rcs.count(0)} winners, {rcs.count(3)} held)",
         rcs.count(0) == 1 and rcs.count(3) == 15)
    case("second take of same type/kind/version refused exit 3",
         take("X-ONE", "review", "noema", "s2", fetch=False) == 3)
    case("other kind (fix) on same type is independent", take("X-ONE", "fix", "noema", "s2") == 0)
    # 2. version bump frees
    open(tf, "w").write("---\ntype_id: X-ONE\nversion: 3\n---\n")
    case("version bump v2->v3 frees the next review round", take("X-ONE", "review", "noema", "s3") == 0)
    case("v3 now held", take("X-ONE", "review", "ravi", "s4") == 3)
    # 3. expiry takeover
    p = os.path.join(LOCKS, lock_name("X-ONE", "review", 3))
    info = parse(open(p).read()); info["at"] = (now() - dt.timedelta(minutes=45)).isoformat(timespec="seconds")
    open(p, "w").write(json.dumps(info))
    case("45-min-old lock taken over", take("X-ONE", "review", "ravi", "s5") == 0
         and parse(open(p).read()).get("lead") == "ravi"
         and not any(".expired-" in f for f in os.listdir(LOCKS)))
    case("takeover leaves exactly one file for that lock (no .expired/.takeover paperwork)",
         [f for f in os.listdir(LOCKS) if f.startswith(lock_name("X-ONE", "review", 3))] == [lock_name("X-ONE", "review", 3)])
    case("fresh lock (0 min) not taken over", take("X-ONE", "review", "noema", "s6") == 3)
    # release then holds
    case("release by non-holder refused", release("X-ONE", "review", "noema", "s6") == 3)
    case("release by holder ok", release("X-ONE", "review", "ravi", "s5") == 0)
    case("released round still counts as ravi's (holds, local only)",
         holds("X-ONE", "review", "ravi", use_git=False) and not holds("X-ONE", "review", "noema", use_git=False))
    # 4. cross-lead git refusal (planted local git repo standing in for muse/sz-jobs FETCH_HEAD)
    g = os.path.join(d, "git"); os.makedirs(g)
    sub = "section-zero/jobs/plans/job_types/_claims/locks"
    run = lambda *a: subprocess.run(["git", "-C", g, *a], capture_output=True, text=True)
    run("init", "-q"); os.makedirs(os.path.join(g, sub))
    open(os.path.join(g, sub, "Y-TWO.review.v1.lock"), "w").write(json.dumps(
        {"type": "Y-TWO", "kind": "review", "version": 1, "lead": "noema", "stream": "qP3",
         "at": now().isoformat(timespec="seconds")}))
    run("add", "-A"); run("-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "x")
    run("update-ref", "FETCH_HEAD", "HEAD")
    open(os.path.join(types, "pdf", "Y-TWO.md"), "w").write("---\ntype_id: Y-TWO\nversion: 1\n---\n")
    REPO = g
    case("ravi take refused: noema holds it in git FETCH_HEAD",
         take("Y-TWO", "review", "ravi", "s7", use_git=True, fetch=False) == 3)
    case("refused git take left no local lock behind",
         not os.path.exists(os.path.join(LOCKS, "Y-TWO.review.v1.lock")))
    case("noema (the holder) is not refused by her own git lock",
         take("Y-TWO", "review", "noema", "qP3", use_git=True, fetch=False) == 0)
    case("holds() sees noema's lock in git, not ravi's",
         holds("Y-TWO", "review", "noema", fetch=False) and not holds("Y-TWO", "review", "ravi", fetch=False))
    # r-910 fetch race: pin, then FETCH_HEAD moves (lock removed) — pinned reads stay on the old head
    pin = pinned_head()
    os.unlink(os.path.join(g, sub, "Y-TWO.review.v1.lock"))
    run("add", "-A"); run("-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "z")
    run("update-ref", "FETCH_HEAD", "HEAD")
    case("pinned head still sees the lock after FETCH_HEAD moves",
         (git_lock("Y-TWO.review.v1.lock", fetch=False, ref=pin) or {}).get("lead") == "noema"
         and git_lock("Y-TWO.review.v1.lock", fetch=False) is None)
    # stale git lock (expired) does not block
    open(os.path.join(g, sub, "Y-TWO.fix.v1.lock"), "w").write(json.dumps(
        {"lead": "noema", "stream": "old", "at": (now() - dt.timedelta(minutes=90)).isoformat(timespec="seconds")}))
    run("add", "-A"); run("-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "y")
    run("update-ref", "FETCH_HEAD", "HEAD")
    case("expired git lock of other lead does not block", take("Y-TWO", "fix", "ravi", "s8", use_git=True, fetch=False) == 0)
    # tldr0604 fresh-git version: git says Y-TWO v5, local tree stale v1 ->
    # lock must be v5 with a warning, never a v1 lock beside the real round
    import io as _io, contextlib as _cl
    os.makedirs(os.path.join(g, "section-zero/jobs/plans/job_types/pdf"), exist_ok=True)
    open(os.path.join(g, "section-zero/jobs/plans/job_types/pdf/Y-TWO.md"), "w").write(
        "---\ntype_id: Y-TWO\nversion: 5\n---\n")
    run("add", "-A"); run("-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "v5")
    run("update-ref", "FETCH_HEAD", "HEAD")
    _buf = _io.StringIO()
    with _cl.redirect_stdout(_buf):
        _rc = take("Y-TWO", "review", "ravi", "s8b", use_git=True, fetch=False)
    case("fresh-git v5 beats stale local v1 (lock v5 + warning)",
         _rc == 0 and os.path.exists(os.path.join(LOCKS, "Y-TWO.review.v5.lock"))
         and "fresh git v5" in _buf.getvalue())
    open(os.path.join(types, "pdf", "W-THREE.md"), "w").write("---\ntype_id: W-THREE\nversion: 2\n---\n")
    _buf = _io.StringIO()
    with _cl.redirect_stdout(_buf):
        _rc = take("W-THREE", "review", "ravi", "s8c", use_git=True, fetch=False)
    case("type absent in git falls back to local version + warning",
         _rc == 0 and os.path.exists(os.path.join(LOCKS, "W-THREE.review.v2.lock"))
         and "falling back to local v2" in _buf.getvalue())
    # concurrent takeover of one expired lock: exactly one contender wins
    pz = os.path.join(LOCKS, lock_name("X-ONE", "fix", 3))
    open(tf, "w").write("---\ntype_id: X-ONE\nversion: 3\n---\n")
    open(pz, "w").write(json.dumps({"lead": "noema", "stream": "dead",
                                    "at": (now() - dt.timedelta(minutes=60)).isoformat(timespec="seconds")}))
    with mp.get_context("fork").Pool(12) as pool:
        rcs = pool.starmap(_race, [(LOCKS, types, i, "fix") for i in range(12)])
    case(f"12 concurrent takeovers of one expired lock -> exactly one winner (got {rcs.count(0)})",
         rcs.count(0) == 1)
    case("unknown type exit 2", take("NOPE-X", "review", "ravi", "s9") == 2)
    # --- holes planted by Noema n-1808; each case runs with FIXES off (must reproduce the hole) and on
    global FIXES
    open(os.path.join(types, "pdf", "Z-H.md"), "w").write("---\ntype_id: Z-H\nversion: 1\n---\n")
    pf = os.path.join(LOCKS, lock_name("Z-H", "review", 1))
    def plant(body, mtime_age_min=None):
        for f in os.listdir(LOCKS):
            if f.startswith("Z-H.review.v1.lock"):
                os.unlink(os.path.join(LOCKS, f))
        open(pf, "w").write(body)
        if mtime_age_min is not None:
            t = now().timestamp() - mtime_age_min * 60; os.utime(pf, (t, t))
    future = json.dumps({"lead": "noema", "stream": "skew",
                         "at": (now() + dt.timedelta(days=365)).isoformat(timespec="seconds")})
    FIXES = False; plant(future); off = take("Z-H", "review", "ravi", "h1", ttl=0)
    FIXES = True; plant(future); on = take("Z-H", "review", "ravi", "h1")
    case(f"future-dated lock (+365 d) is takeover-eligible (fix off rc {off} held, on rc {on})", off == 3 and on == 0)
    near = json.dumps({"lead": "noema", "stream": "skew1", "at": (now() + dt.timedelta(seconds=60)).isoformat(timespec="seconds")})
    plant(near); case("lock 1 min in the future (within skew) still held", take("Z-H", "review", "ravi", "h1b") == 3)
    FIXES = False; plant("not json {{{", 45); off = take("Z-H", "review", "ravi", "h2")
    FIXES = True; plant("not json {{{", 45); on = take("Z-H", "review", "ravi", "h2")
    plant("not json {{{", 1); fresh = take("Z-H", "review", "ravi", "h2b")
    case(f"corrupt lock ages by mtime: 45-min taken over, 1-min held (off {off}, on {on}, fresh {fresh})",
         off == 3 and on == 0 and fresh == 3)
    plant("not json {{{", -60 * 24 * 365)
    case("corrupt lock with future mtime (+365 d) is takeover-eligible",
         take("Z-H", "review", "ravi", "h2c") == 0)
    REPO = os.path.join(d, "nofetch"); os.makedirs(REPO)
    subprocess.run(["git", "-C", REPO, "init", "-q"], capture_output=True)
    subprocess.run(["git", "-C", REPO, "update-ref", "FETCH_HEAD", subprocess.run(
        ["git", "-C", g, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()], capture_output=True)
    subprocess.run(["git", "-C", REPO, "fetch", "-q", g, "HEAD"], capture_output=True)  # stale head present, no origin
    open(os.path.join(types, "pdf", "Y-TWO.md"), "w").write("---\ntype_id: Y-TWO\nversion: 1\n---\n")
    for f in os.listdir(LOCKS):
        if f.startswith("Y-TWO.review"):
            os.unlink(os.path.join(LOCKS, f))
    FIXES = False; off = take("Y-TWO", "review", "ravi", "h3", use_git=True, fetch=True)
    for f in os.listdir(LOCKS):
        if f.startswith("Y-TWO.review"):
            os.unlink(os.path.join(LOCKS, f))
    FIXES = True; on = take("Y-TWO", "review", "ravi", "h3", use_git=True, fetch=True)
    case(f"--git fetch failure exits 2, never reads stale head (fix off rc {off}, on rc {on})",
         off != 2 and on == 2 and not os.path.exists(os.path.join(LOCKS, "Y-TWO.review.v1.lock")))
    # missing repo dir (Noema's VM): clear CLAIM_REPO message + exit 2, no traceback, no local lock
    import io, contextlib
    REPO = os.path.join(d, "no-such-repo")
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = take("Y-TWO", "review", "ravi", "h4", use_git=True, fetch=True)
    case(f"--git with missing repo dir exits 2 naming path + CLAIM_REPO (rc {rc})",
         rc == 2 and "CLAIM_REPO" in buf.getvalue() and REPO in buf.getvalue()
         and not os.path.exists(os.path.join(LOCKS, "Y-TWO.review.v1.lock")))
    try:
        holds("Y-TWO", "review", "ravi", use_git=True, fetch=False); msg = ""
    except FetchError as e:
        msg = str(e)
    case("holds --git with missing repo dir raises FetchError naming CLAIM_REPO",
         "CLAIM_REPO" in msg and REPO in msg)
    REPO = os.path.join(d, "not-a-repo"); os.makedirs(REPO)
    try:
        git_fetch(); msg = ""
    except FetchError as e:
        msg = str(e)
    case("repo dir without .git raises FetchError naming CLAIM_REPO",
         "not a git repo" in msg and "CLAIM_REPO" in msg)
    print(f"claim selftest {ok}/{total}")
    return 0 if ok == total else 1


def _race(locks, types, i, kind="review"):
    global LOCKS
    LOCKS = locks; os.environ["CLAIM_TYPES"] = types
    import io, contextlib
    with contextlib.redirect_stdout(io.StringIO()):
        return take("X-ONE", kind, "ravi" if i % 2 else "noema", f"s{i}", fetch=False)


def main():
    a = sys.argv[1:]
    use_git = "--git" in a
    ttl = TTL
    if "--ttl" in a:
        ttl = float(a[a.index("--ttl") + 1]); del a[a.index("--ttl"):a.index("--ttl") + 2]
    a = [x for x in a if x != "--git"]
    if a[:1] == ["--selftest"]:
        sys.exit(selftest())
    if a[:1] == ["list"]:
        sys.exit(list_locks(use_git))
    if len(a) >= 4 and a[0] in ("take", "holds") and a[2] in KINDS and a[3] in LEADS:
        if a[0] == "holds":
            sys.exit(0 if holds(a[1], a[2], a[3], use_git=use_git, fetch=use_git) else 3)
        if len(a) == 5:
            sys.exit(take(a[1], a[2], a[3], a[4], use_git, ttl))
    if len(a) == 5 and a[0] == "release" and a[2] in KINDS and a[3] in LEADS:
        sys.exit(release(*a[1:5]))
    print(__doc__); sys.exit(2)


if __name__ == "__main__":
    try:
        main()
    except FetchError as e:
        print(f"claim: {e}"); sys.exit(2)
