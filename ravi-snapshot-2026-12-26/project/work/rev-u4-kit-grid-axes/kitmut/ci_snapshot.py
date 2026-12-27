"""CI run machinery: frozen snapshot of the tested tree + bounded cpu.lock wait (SYS-CI-SNAPSHOT,
Hadi's yes Dec 25 2026 18:32, structural change 2).

Why: on Dec 25 CI went red repeatedly from workers editing ops/kit files while a run was in flight
(ci-1704: 9 ops files changed mid-run) and from serial checks timing out while queued on
render-slot/cpu.lock (ci.py counted lock wait inside each check's timeout: arrow-staging
'TIMEOUT after 420s' in ci-1817 was mostly queue). Practice: a build tests one immutable input
(CI runs on a checked-out commit, never the live working tree -- Fowler, "Continuous
Integration"; Bazel sandboxes each action on a snapshot of its declared inputs) and queue time is
reported separately from execution time (CI systems report "queued" vs "running").

Snapshot layout: <base>/<stamp>/<name>/... mirrors each live root (default proj = project root,
ops = goal ops dir). Directories are recreated; small text/code files (<= COPY_MAX bytes, extension
not in LINK_EXT) are COPIED, so later live edits cannot reach them; large or binary files (renders,
PNG/MP4/blend, audio, dumps) are SYMLINKED to the live file -- they are read-only inputs and copying
50 GB per run is not viable. Stated boundary: a symlinked large/binary input is NOT frozen. Pruned
entirely: __pycache__/venv dirs. Each root's SKIP subdirs (proj: work/, which holds the snapshots
and CI scratch) are linked to the live dir, not walked. Symlinks in the live tree are recreated as the same link (relative links keep
resolving inside the snapshot). .git dirs are linked, not walked.
Plain Python 3.11-compatible (the in-Blender gate imports kit/ci.py).
"""
import errno, fcntl, os, shutil, time

COPY_MAX = 2_000_000
LINK_EXT = {'.png', '.mp4', '.blend', '.blend1', '.exr', '.jpg', '.jpeg', '.wav', '.flac', '.mp3',
            '.mov', '.mkv', '.npy', '.npz', '.zst', '.tar', '.gz', '.zip', '.webm', '.m4a', '.aac',
            '.pdf', '.ttf', '.otf', '.f32', '.woff', '.woff2', '.pkl', '.lock', '.u8', '.rgb', '.ppm',
            '.h264', '.ts', '.raw', '.bin', '.so', '.avi', '.tif', '.tiff', '.hdr', '.blend2'}
PRUNE = {'__pycache__', 'venv', '.venv', 'node_modules'}
LINK_DIRS = {'.git'}
KEEP_FAILED = 5          # newest failed snapshots kept for diagnosis (plus the 1-day age prune)
MAX_AGE_S = 86400
MIN_AGE_S = 4 * 3600     # longer than any CI run (worst serial run measured ~18 min; lock budget 30 min)


def _under(path, root):
    return path == root or path.startswith(root.rstrip(os.sep) + os.sep)


def take_snapshot(dest, roots, skip=None, full=None):
    """Mirror each live root into dest/<name>. roots: {name: live_dir}; skip: {name: [abs dirs]};
    full: {name: [abs dirs]} = dirs the checks consume (derived by ci.py from CHECKS + film closure):
    inside them EVERY non-binary file is copied whatever its size (SYS-CI-SNAPSHOT-2 / review hole 3:
    a size threshold silently unfreezes a growing text input such as jobs.json). Outside them the
    COPY_MAX threshold still applies: old-unit data dirs hold 4.2 GB of >2 MB JSON that no check
    reads, and copying it per run is not viable. Returns stats dict. dest must not exist."""
    skip = skip or {}
    full = full or {}
    os.makedirs(dest)
    st = dict(copied=0, linked=0, bytes=0)
    t0 = time.time()
    for name, live in roots.items():
        live = os.path.abspath(live)
        out_root = os.path.join(dest, name)
        skips = [os.path.abspath(s) for s in skip.get(name, ())]
        fulls = [os.path.abspath(s) for s in full.get(name, ())]
        for dp, dn, fn in os.walk(live):
            in_full = any(_under(dp, f) for f in fulls)
            rel = os.path.relpath(dp, live)
            od = out_root if rel == '.' else os.path.join(out_root, rel)
            os.makedirs(od, exist_ok=True)
            keep = []
            for d in dn:
                src = os.path.join(dp, d)
                if d in PRUNE:
                    continue
                if any(_under(src, s) for s in skips):
                    # skipped dir (work/: snapshots, CI scratch, fonts/data under work) stays LIVE: link it so
                    # paths built from __file__ or the HOME overlay still resolve, exactly as remap() leaves
                    # such paths live (SYS-CI-SNAPSHOT-2)
                    os.symlink(src, os.path.join(od, d)); st['linked'] += 1
                    continue
                if os.path.islink(src):
                    os.symlink(os.readlink(src), os.path.join(od, d)); st['linked'] += 1
                elif d in LINK_DIRS:
                    os.symlink(src, os.path.join(od, d)); st['linked'] += 1
                else:
                    keep.append(d)
            dn[:] = keep
            for f in fn:
                src, dst = os.path.join(dp, f), os.path.join(od, f)
                try:
                    if os.path.islink(src):
                        os.symlink(os.readlink(src), dst); st['linked'] += 1
                        continue
                    size = os.path.getsize(src)
                    if os.path.splitext(f)[1].lower() not in LINK_EXT and (in_full or size <= COPY_MAX):
                        shutil.copy2(src, dst); st['copied'] += 1; st['bytes'] += size
                    else:
                        os.symlink(src, dst); st['linked'] += 1
                except FileNotFoundError:
                    continue            # deleted mid-walk: absent from the snapshot, as at its moment
    st['seconds'] = round(time.time() - t0, 2)
    return st


def remap(path, snap, roots, skip=None):
    """Live absolute path -> its snapshot path, if under a snapshotted root (and not a skipped
    subdir); anything else unchanged. Longest root first (ops may sit outside or inside proj)."""
    if not isinstance(path, str) or not os.path.isabs(path):
        return path
    skip = skip or {}
    for name, live in sorted(roots.items(), key=lambda kv: -len(kv[1])):
        live = os.path.abspath(live)
        if _under(path, live):
            if any(_under(path, os.path.abspath(s)) for s in skip.get(name, ())):
                return path
            rel = os.path.relpath(path, live)
            return os.path.join(snap, name) if rel == '.' else os.path.join(snap, name, rel)
    return path


def remap_argv(argv, snap, roots, skip=None):
    out = []
    for a in argv:
        if isinstance(a, str) and a.startswith('-') and '=' in a:
            k, v = a.split('=', 1)
            out.append(k + '=' + remap(v, snap, roots, skip))
        else:
            out.append(remap(a, snap, roots, skip))
    return out


def _pid_of(dirname):
    try:
        return int(dirname.rsplit('-', 1)[1])
    except (IndexError, ValueError):
        return None


def _alive(pid):
    if not pid:
        return False
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


def prune(base, keep_failed=KEEP_FAILED, max_age_s=MAX_AGE_S, now=None, min_age_s=None):
    """Delete snapshots older than max_age_s, and all but the newest keep_failed. Never deletes a
    snapshot whose owning pid (name suffix -<pid>) is alive, nor one younger than min_age_s (the
    longest a CI run can last) - a concurrent run's snapshot is never pulled from under it
    (REV-SYS-CI-SNAPSHOT flag). Returns removed."""
    min_age_s = MIN_AGE_S if min_age_s is None else min_age_s
    if not os.path.isdir(base):
        return []
    now = time.time() if now is None else now
    ents = []
    for d in os.listdir(base):
        p = os.path.join(base, d)
        if os.path.isdir(p) and not os.path.islink(p):
            ents.append((os.path.getmtime(p), p))
    ents.sort(reverse=True)
    gone = []
    for i, (mt, p) in enumerate(ents):
        if _alive(_pid_of(os.path.basename(p))) or now - mt < min_age_s:
            continue
        if now - mt > max_age_s or i >= keep_failed:
            shutil.rmtree(p, ignore_errors=True); gone.append(p)
    return gone


def acquire_lock(path, max_wait, poll=0.25):
    """Exclusive flock(2) on path (same lock `flock <path> cmd` takes), waiting at most max_wait s.
    Returns (fd or None, waited_s). None = wait bound exceeded."""
    fd = os.open(path, os.O_RDWR | os.O_CREAT, 0o664)
    t0 = time.time()
    while True:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return fd, time.time() - t0
        except OSError as e:
            if e.errno not in (errno.EAGAIN, errno.EACCES, errno.EWOULDBLOCK):
                os.close(fd)
                raise
        if time.time() - t0 >= max_wait:
            os.close(fd)
            return None, time.time() - t0
        time.sleep(poll)


def release_lock(fd):
    if fd is not None:
        try:
            fcntl.flock(fd, fcntl.LOCK_UN)
        finally:
            os.close(fd)


# ---- HOME overlay + live-write guard (SYS-CI-SNAPSHOT-2, review holes 1 and 4) -------------------
# Hole 1: check files that build paths with expanduser('~/workspace/projects/section-zero-blender')
# read the LIVE tree from inside a snapshot. Instead of chasing spellings file by file (change 3:
# remove the bad state, don't detect it), every check runs with HOME pointing at an overlay home in
# which the project and ops dirs ARE the snapshot copies and every other entry of the real home is a
# symlink to the real thing (tools, skills, ~/.local site-packages). expanduser('~/...') in any
# check - film or report, present or future - then resolves into the frozen copy. Bazel's execroot is
# the same idea: the action sees a tree assembled from its declared inputs.
# Only an ABSOLUTE literal of the live path can still escape; ci.py refuses such a literal in a
# film-tier closure file by name (report tier: info).
# Hole 4: linked (binary) inputs are write-through. Python checks run with a sitecustomize audit hook
# that refuses any write/remove/rename whose real path lands in a live root outside the allowed dirs
# (work/ = snapshots + CI scratch, render-slot/ = coordination locks). Non-Python children (Blender,
# ffmpeg, shell) are not covered by the hook - stated boundary.

def make_home(dest_home, live_home, mounts):
    """Overlay home at dest_home. mounts: {live_abs_dir: replacement_abs_dir}. Each directory on the
    path to a mount is a real dir whose other entries are symlinks to the live entries; the mount
    point itself is a symlink to its replacement. Returns dest_home."""
    live_home = os.path.abspath(live_home)
    mounts = {os.path.abspath(k): os.path.abspath(v) for k, v in mounts.items()}

    def mirror(dst, live):
        os.makedirs(dst, exist_ok=True)
        for e in sorted(os.listdir(live)):
            lp, dp = os.path.join(live, e), os.path.join(dst, e)
            if lp in mounts:
                os.symlink(mounts[lp], dp)
            elif not os.path.islink(lp) and os.path.isdir(lp) and any(_under(m, lp) for m in mounts):
                mirror(dp, lp)
            else:
                os.symlink(lp, dp)

    mirror(dest_home, live_home)
    return dest_home


GUARD_SRC = r'''"""CI snapshot write guard (written by kit/ci_snapshot.py; do not edit)."""
import json as _j, os as _o, sys as _s
_cfg = _j.loads(_o.environ.get("CI_SNAP_GUARD") or "null")
if _cfg:
    _live = [_o.path.realpath(p) for p in _cfg["live"]]
    _allow = [_o.path.realpath(p) for p in _cfg["allow"]]
    _W = _o.O_WRONLY | _o.O_RDWR | _o.O_APPEND | _o.O_CREAT | _o.O_TRUNC

    def _u(p, r):
        return p == r or p.startswith(r.rstrip("/") + "/")

    def _bad(path, follow=True):
        if path is None or isinstance(path, int):
            return None
        try:
            fp = _o.fsdecode(path)
            # remove/rename act on the directory entry itself: a symlink is resolved through its parent
            # only (removing a link to a live file never touches the file)
            rp = _o.path.realpath(fp) if follow else \
                _o.path.join(_o.path.realpath(_o.path.dirname(_o.path.abspath(fp))), _o.path.basename(fp))
        except Exception:
            return None
        if any(_u(rp, l) for l in _live) and not any(_u(rp, a) for a in _allow):
            return rp
        return None

    def _hook(ev, args):
        if ev == "open":
            path, mode, flags = (tuple(args) + (None, None, None))[:3]
            w = (isinstance(mode, str) and any(c in mode for c in "wax+")) or \
                (isinstance(flags, int) and bool(flags & _W))
            paths = [path] if w else []
        elif ev in ("os.truncate", "os.chmod", "os.utime"):
            paths = [args[0]]
        elif ev in ("os.remove", "os.rmdir", "shutil.rmtree"):
            paths = [(args[0], False)]
        elif ev == "os.rename":
            paths = [(args[0], False), (args[1], False)]
        else:
            return
        for p in paths:
            rp = _bad(*p) if isinstance(p, tuple) else _bad(p)
            if rp:
                raise PermissionError("CI snapshot guard: write to the live tree refused (%s): %s" % (ev, rp))

    _s.addaudithook(_hook)
for _p in ("/usr/lib/python3.12/sitecustomize.py", "/usr/lib/python3/dist-packages/sitecustomize.py"):
    if _o.path.isfile(_p):
        try:
            exec(compile(open(_p).read(), _p, "exec"), {"__name__": "sitecustomize", "__file__": _p})
        except Exception:
            pass
        break
'''


def write_guard(guard_dir):
    os.makedirs(guard_dir, exist_ok=True)
    with open(os.path.join(guard_dir, 'sitecustomize.py'), 'w') as fh:
        fh.write(GUARD_SRC)
    return guard_dir


def guard_env(env, guard_dir, live_roots, allow, home=None):
    """env for a check: PYTHONPATH starts with the guard dir, CI_SNAP_GUARD names live roots and
    allowed dirs, HOME = overlay home (if given)."""
    import json
    e = dict(env)
    e['PYTHONPATH'] = guard_dir + ((os.pathsep + e['PYTHONPATH']) if e.get('PYTHONPATH') else '')
    e['CI_SNAP_GUARD'] = json.dumps({'live': list(live_roots), 'allow': list(allow)})
    if home:
        e['HOME'] = home
    return e


def main(argv):
    """python3 ci_snapshot.py take <json {dest, roots, skip, full}> -> prints stats JSON. ci.py runs
    the copy this way under `nice -n 15` so ~300 MB of snapshot IO never competes with a render at
    normal priority (REV-SYS-CI-SNAPSHOT flag)."""
    import json
    if len(argv) == 2 and argv[0] == 'take':
        a = json.loads(argv[1])
        print(json.dumps(take_snapshot(a['dest'], a['roots'], a.get('skip'), a.get('full'))))
        return 0
    print('usage: ci_snapshot.py take <json>')
    return 2


if __name__ == '__main__':
    import sys
    sys.exit(main(sys.argv[1:]))
