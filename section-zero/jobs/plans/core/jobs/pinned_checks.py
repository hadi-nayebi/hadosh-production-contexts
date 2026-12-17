#!/usr/bin/env python3
"""ENGPIN (2026-12-17, cross-review evidence XREV-0651): two engine faults.

1. Checks read the WORKING file, not the pin. PDF-FRESH-CHECK-U13 R6 (both
   sides) passed its deliverable checks against the STANDARDS.draft.json it was
   minted on (sha256 b0420790…), then failed at HEAD after V44 was added — any
   later standards edit broke every sealed copy and every receiver-side rerun.
   run_checks() now resolves every `source:` pin {path, sha} to the pinned bytes
   (live file if it still matches, else local pin cache, else git history of that
   path in the mirror) and runs each deliverable check in an overlay root where
   only the pinned paths are swapped; everything else is the live tree via
   symlinks. A pin that cannot be resolved fails closed (UNRESOLVED), never
   silently falls back to the live file.

2. Seal went SUBMITTED with outputs never committed. PDF-LEGIBILITY-U8-noema-R6
   sealed with all five page renders present only on the maker VM: the engine's
   seal auto-commit carried the instance .md only. seal_manifest() lists every
   output file the seal owns (deliverables under job_instances/<iid>/ and
   <iid>.files/, render prefixes expanded, the <iid>-submit.md note); jobs.py's
   seal CLI puts them in the seal's commit manifest and restores the pre-seal
   instance if the queue refuses, so lifecycle never says SUBMITTED for outputs
   that are not queued for git.

Usage:
  pinned_checks.py run <instance-id> [--live]     rerun deliverable checks (pinned by default)
  pinned_checks.py manifest <instance-id>          seal manifest + missing outputs
  pinned_checks.py --selftest
"""
import glob, hashlib, os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
POLISH = os.path.abspath(os.path.join(HERE, "..", "..", ".."))   # jobs root (holds plans/)
MIRROR = os.environ.get("SZ_MIRROR") or os.path.expanduser("~/workspace/section-zero/repo")
GIT_PREFIX = os.environ.get("SZ_GIT_PREFIX", "section-zero/jobs/")
GIT_REF = os.environ.get("SZ_PIN_REF", "FETCH_HEAD")
CACHE = os.environ.get("SZ_PINCACHE") or os.path.join(POLISH, ".pincache")
HIST_DEPTH = 400        # commits of one path searched for a sha256 pin (mirror fetch depth is 1500)
CHECK_TIMEOUT = 180     # same bound review_deadline.run_checks uses
# ENGFIX2-1528: the PDF-FRESH-CHECK blind gate (pdf_fresh_check.py blind) parses every instance in
# the registry (~1,000+ files) and ran past 180 s, so a green check timed out (rc 124) on loaded lane
# VMs. Source, measured 2026-12-17 (n=9 blind runs): session-log step times 86 s (Context 02:23:02->
# 02:24:28), 42 s (Production 05:12:29->05:13:11), 27 s (Production 06:12:10->06:12:37); lane wakeup
# reports TestB 14:10 "blind registry scan ~6 min" (360 s) and TestB 14:40 "~2.9 min" (174 s); local
# in-process runs 15:45 EST on U14-noema-R100 / U12-ravi-R101 / U10-ravi-R14 / U11-ravi-R18 =
# 29.4 / 35.5 / 38.2 / 38.4 s. p95 (nearest rank, n=9) = 360 s; +25% margin = 450 s. Only the blind
# command gets the longer bound; every other check keeps CHECK_TIMEOUT.
BLIND_CHECK_TIMEOUT = 450
BLIND_CHECK_RX = re.compile(r"pdf_fresh_check\.py\s+blind\b")


def check_timeout(cmd):
    """Timeout (s) for one deliverable check command."""
    return BLIND_CHECK_TIMEOUT if BLIND_CHECK_RX.search(str(cmd or "")) else CHECK_TIMEOUT


# ---------- digests / cache ----------
def digest(data, sha):
    """Hash `data` the way `sha` was computed: 64 hex = sha256 of bytes,
    40 hex = git blob sha1. Other shapes -> None (not a content pin)."""
    s = str(sha or "").strip().lower()
    if re.fullmatch(r"[0-9a-f]{64}", s): return hashlib.sha256(data).hexdigest()
    if re.fullmatch(r"[0-9a-f]{40}", s):
        return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
    return None

def is_pin(sha): return digest(b"", sha) is not None

def cache_put(data, cache=None):
    cache = cache or CACHE
    try:
        os.makedirs(cache, exist_ok=True)
        for k in (hashlib.sha256(data).hexdigest(), hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()):
            fp = os.path.join(cache, k)
            if not os.path.exists(fp):
                tmp = fp + ".tmp%d" % os.getpid()
                with open(tmp, "wb") as fh: fh.write(data)
                os.replace(tmp, fp)
        return True
    except OSError:
        return False

def cache_get(sha, cache=None):
    fp = os.path.join(cache or CACHE, str(sha).lower())
    try:
        data = open(fp, "rb").read()
    except OSError:
        return None
    return data if digest(data, sha) == str(sha).lower() else None

def cache_sources(fm, root=None, cache=None):
    """Called at mint/claim: store the bytes of every source whose live file
    still matches its pin, so a later rerun resolves the pin locally even after
    the working file moves on. Best effort; returns count cached."""
    root = root or os.getcwd(); n = 0
    for path, sha in pins(fm):
        try:
            data = open(os.path.join(root, path), "rb").read()
        except OSError:
            continue
        if digest(data, sha) == sha.lower() and cache_put(data, cache): n += 1
    return n


# ---------- git history resolution ----------
def _git(args, inp=None, repo=None):
    return subprocess.run(["git", "-C", repo or MIRROR, *args], input=inp, capture_output=True, timeout=120)

def git_resolve(path, sha, repo=None, ref=None, depth=HIST_DEPTH, runner=None):
    """Pinned bytes of `path` from git, or None. 40-hex = blob id read directly.
    64-hex = walk the path's history (commits/trees are local in the blob:none
    mirror), read candidate blobs in one cat-file --batch, match sha256."""
    run = runner or (lambda a, i=None: _git(a, i, repo))
    sha = str(sha).lower(); gp = GIT_PREFIX + path
    try:
        if len(sha) == 40:
            r = run(["cat-file", "blob", sha])
            return r.stdout if r.returncode == 0 and digest(r.stdout, sha) == sha else None
        r = run(["log", "--format=%H", "-n", str(depth), ref or GIT_REF, "--", gp])
        if r.returncode != 0: return None
        commits = [c for c in r.stdout.decode().split() if c]
        if not commits: return None
        r = run(["cat-file", "--batch"], "".join(f"{c}:{gp}\n" for c in commits).encode())
        if r.returncode != 0: return None
        buf = r.stdout; i = 0
        while i < len(buf):
            nl = buf.index(b"\n", i); head = buf[i:nl].split(); i = nl + 1
            if len(head) == 3 and head[1] == b"blob":
                size = int(head[2]); data = buf[i:i + size]; i += size + 1
                if hashlib.sha256(data).hexdigest() == sha: return data
    except (OSError, ValueError, subprocess.SubprocessError):
        return None
    return None


# ---------- pins / overlay ----------
_SRC_STR = re.compile(r"^\s*(\S+)\s+@([0-9a-fA-F]{40}|[0-9a-fA-F]{64})\s*$")

def check_pins(cmd):
    """Pins a check command carries itself: `--X <path> … --X-sha <sha>`
    (video-json, panels, transcript) and `--pdf <path> … --sha <sha>`."""
    try:
        import shlex; t = shlex.split(str(cmd or ""))
    except ValueError:
        t = str(cmd or "").split()
    flags = {t[i]: t[i + 1] for i in range(len(t) - 1) if t[i].startswith("--")}
    out = []
    for f, v in flags.items():
        if not is_pin(v): continue
        base = "--pdf" if f == "--sha" else (f[:-4] if f.endswith("-sha") else None)
        p = flags.get(base) if base else None
        if p and p.startswith("plans/"): out.append((p, v.lower()))
    return out

def pins(fm):
    """Every (path, sha) content pin: source entries as dicts {path, sha|sha256}
    or strings 'path @sha', plus pins the deliverable checks pass themselves."""
    out = []
    for s in fm.get("source") or []:
        if isinstance(s, dict):
            sha = s.get("sha") or s.get("sha256")
            if s.get("path") and is_pin(sha): out.append((str(s["path"]), str(sha).lower()))
        elif isinstance(s, str) and (m := _SRC_STR.match(s)):
            out.append((m.group(1), m.group(2).lower()))
    for d in fm.get("deliverables") or []:
        if isinstance(d, dict): out += check_pins(d.get("check"))
    seen, res = set(), []
    for x in out:
        if x not in seen: seen.add(x); res.append(x)
    return res

def resolve_pins(fm, root=None, cache=None, git=git_resolve):
    """{path: bytes} overrides for pins whose live file differs, plus
    [(path, sha)] unresolved. Live match -> no override (live is the pin)."""
    root = root or os.getcwd(); over, unresolved = {}, []
    for path, sha in pins(fm):
        try:
            live = open(os.path.join(root, path), "rb").read()
        except OSError:
            live = None
        if live is not None and digest(live, sha) == sha: continue
        data = cache_get(sha, cache)
        if data is None:
            data = git(path, sha)
            if data is not None: cache_put(data, cache)
        if data is None: unresolved.append((path, sha))
        else: over[path] = data
    return over, unresolved

def _expand(dst, src):
    """dst is a symlink to dir src (or absent): make it a real dir whose
    entries are symlinks to src's entries."""
    if os.path.islink(dst): os.unlink(dst)
    os.makedirs(dst, exist_ok=True)
    if os.path.isdir(src):
        for n in os.listdir(src):
            t = os.path.join(dst, n)
            if not os.path.lexists(t): os.symlink(os.path.join(src, n), t)

def build_overlay(root, overrides):
    """Temp root mirroring `root` by symlink, with each override path written
    as a real file (only its ancestor dirs are expanded)."""
    tmp = tempfile.mkdtemp(prefix="engpin-", dir=os.environ.get("SZ_OVERLAY_TMP") or None)
    _expand(tmp, root)
    for rel, data in overrides.items():
        parts = rel.split("/"); cur_t, cur_s = tmp, root
        for p in parts[:-1]:
            cur_t, cur_s = os.path.join(cur_t, p), os.path.join(cur_s, p)
            if os.path.islink(cur_t) or not os.path.exists(cur_t): _expand(cur_t, cur_s)
        fp = os.path.join(cur_t, parts[-1])
        if os.path.lexists(fp): os.unlink(fp)
        with open(fp, "wb") as fh: fh.write(data)
    return tmp

def run_checks(fm, root=None, live=False, runner=subprocess.run, cache=None, git=git_resolve):
    """Rerun every deliverable check. Returns (green, lines). Pinned mode
    (default): checks see the pinned bytes of every source pin; an unresolved
    pin fails closed. live=True keeps the old working-tree behaviour (named)."""
    root = os.path.abspath(root or os.getcwd()); lines, green = [], True
    over, unresolved = ({}, []) if live else resolve_pins(fm, root, cache, git)
    for path, sha in unresolved:
        green = False; lines.append(f"UNRESOLVED pin {path}@{sha[:12]}: no live match, not in pin cache, not in git history — fail closed")
    for path in sorted(over): lines.append(f"pinned {path} (working file differs from pin; check reads the pinned bytes)")
    if live: lines.append("mode live: checks read the working tree, not the pins")
    cwd = build_overlay(root, over) if over else root
    try:
        for d in fm.get("deliverables") or []:
            if not isinstance(d, dict) or not str(d.get("check") or "").strip(): continue
            cmd = str(d["check"])
            if "$BEFORE_DIR" in cmd or "$AFTER_DIR" in cmd:
                lines.append(f"skip {d.get('kind')}: needs before/after dirs, not rerun receiver-side"); continue
            try:
                r = runner(cmd, shell=True, cwd=cwd, capture_output=True, text=True, timeout=check_timeout(cmd))
                rc, tail = r.returncode, ((r.stdout or "") + (r.stderr or "")).strip()[-300:]
            except subprocess.TimeoutExpired:
                rc, tail = 124, f"timeout {check_timeout(cmd)}s"
            lines.append(f"check {d.get('kind')} exit {rc}")
            if rc != 0: green = False; lines.append(tail)
    finally:
        if cwd != root: shutil.rmtree(cwd, ignore_errors=True)
    return green, lines


# ---------- seal manifest ----------
def owned_prefixes(iid):
    b = "plans/job_instances/"
    return (f"{b}{iid}/", f"{b}{iid}.files/")

def deliverable_files(path, root):
    """Files a deliverable path stands for: the file, every file under a dir,
    or every <path>-* file of a render prefix (non-empty only)."""
    ap = os.path.join(root, path); out = []
    if os.path.isfile(ap):
        return [path] if os.path.getsize(ap) > 0 else []
    if os.path.isdir(ap):
        for r, _, fs in os.walk(ap):
            for f in sorted(fs):
                fp = os.path.join(r, f)
                if os.path.getsize(fp) > 0: out.append(os.path.relpath(fp, root).replace(os.sep, "/"))
        return out
    for fp in sorted(glob.glob(glob.escape(ap) + "-*")):
        if os.path.isfile(fp) and os.path.getsize(fp) > 0:
            out.append(os.path.relpath(fp, root).replace(os.sep, "/"))
    return out

def seal_manifest(fm, root=None):
    """(files, missing): every output file this seal owns, and owned
    deliverables with no file. Owned = under job_instances/<iid>/ or
    <iid>.files/, or the <iid>-submit.md note. Deliverables that point at
    another instance's output (pdf_binding inputs) are not this seal's to
    commit; they are checked for presence only (jobs.seal)."""
    root = os.path.abspath(root or os.getcwd()); iid = fm.get("instance_id", "")
    pre = owned_prefixes(iid); files, missing = [], []
    for d in fm.get("deliverables") or []:
        if not isinstance(d, dict) or not d.get("path"): continue
        p = str(d["path"])
        owned = p.startswith(pre) or os.path.basename(p) == f"{iid}-submit.md"
        if not owned: continue
        got = deliverable_files(p, root)
        if got: files += got
        elif not (p.endswith("-submit.md") or p == f"{pre[1]}submit.md" or p.endswith(f"/{iid}.files/submit.md")): missing.append(p)   # submit note (legacy inbox or MINTGATE contract path): lane writes it from the stamp
    # A-320: an owned target_file that is not a deliverable (PANEL-IMAGE
    # P9-mask.png) was left out of the seal commit, so the binary set landed
    # split. Every existing, non-empty owned target_file rides the seal.
    for p in fm.get("target_files") or []:
        p = str(p)
        if p.startswith(pre) and os.path.isfile(os.path.join(root, p)) \
                and os.path.getsize(os.path.join(root, p)) > 0:
            files.append(p)
    sd = os.path.join(root, pre[1])
    if os.path.isdir(sd):
        for r, _, fs in os.walk(sd):
            files += [os.path.relpath(os.path.join(r, f), root).replace(os.sep, "/") for f in sorted(fs)]
    seen, out = set(), []
    for f in files:
        if f not in seen: seen.add(f); out.append(f)
    return out, missing


# ---------- selftest ----------
def selftest():
    import json
    ok = []; T = lambda name, cond: ok.append((name, bool(cond)))
    with tempfile.TemporaryDirectory() as d:
        root = os.path.join(d, "root"); cache = os.path.join(d, "cache")
        os.makedirs(os.path.join(root, "plans/context")); os.makedirs(os.path.join(root, "plans/job_instances/X-1"))
        old, new = b'{"V44": null}\n', b'{"V44": "PatrickHand"}\n'
        std = os.path.join(root, "plans/context/STANDARDS.draft.json")
        open(std, "wb").write(new)
        open(os.path.join(root, "plans/context/other.txt"), "w").write("sibling")
        pin = hashlib.sha256(old).hexdigest()
        chk = "grep -q '\"V44\": null' plans/context/STANDARDS.draft.json && test -f plans/context/other.txt"
        fm = {"instance_id": "X-1", "source": [{"path": "plans/context/STANDARDS.draft.json", "sha": pin}],
              "deliverables": [{"kind": "file", "path": "plans/job_instances/X-1/out.json", "check": chk}]}
        hist = {pin: old}
        fake_git = lambda path, sha: hist.get(sha)
        # 1 planted: working file moved on after mint -> live rerun fails (the U13 fault) ...
        g, _ = run_checks(fm, root, live=True, cache=cache, git=fake_git); T("live rerun fails after standards edit", not g)
        # 2 ... pinned rerun reads the pinned bytes from git history and passes; siblings still visible
        g, ls = run_checks(fm, root, cache=cache, git=fake_git); T("pinned rerun passes from git history", g and any("pinned plans/context" in l for l in ls))
        T("working file untouched by overlay", open(std, "rb").read() == new)
        # 3 resolved pin was cached: resolves with git unavailable
        g, _ = run_checks(fm, root, cache=cache, git=lambda p, s: None); T("pin cache serves later rerun", g)
        # 4 unresolvable pin fails closed, never falls back to the live file
        fm2 = dict(fm, source=[{"path": "plans/context/STANDARDS.draft.json", "sha": "ab" * 32}])
        g, ls = run_checks(fm2, root, cache=cache, git=lambda p, s: None); T("unresolved pin fails closed", not g and "UNRESOLVED" in ls[0])
        # 5 live match: no overlay, check runs in root
        fm3 = dict(fm, source=[{"path": "plans/context/STANDARDS.draft.json", "sha": hashlib.sha256(new).hexdigest()}],
                   deliverables=[{"kind": "f", "path": "x", "check": "grep -q PatrickHand plans/context/STANDARDS.draft.json"}])
        g, ls = run_checks(fm3, root, cache=cache, git=fake_git); T("live-matching pin runs unchanged", g and not any(l.startswith("pinned") for l in ls))
        # 5b string-form source pins and check-flag pins are read
        fs = {"source": ["plans/context/STANDARDS.draft.json @" + pin],
              "deliverables": [{"check": "x --panels plans/a.json --panels-sha " + "cd" * 32 + " --pdf plans/b.pdf --sha " + "ef" * 32}]}
        T("string + check-flag pins", pins(fs) == [("plans/context/STANDARDS.draft.json", pin), ("plans/a.json", "cd" * 32), ("plans/b.pdf", "ef" * 32)])
        # 6 git blob sha1 pins resolve too
        blob = hashlib.sha1(b"blob %d\0" % len(old) + old).hexdigest()
        T("blob sha1 digest", digest(old, blob) == blob)
        # 7 cache_sources stores matching sources at claim
        c2 = os.path.join(d, "c2"); T("cache_sources at claim", cache_sources(fm3, root, c2) == 1 and cache_get(fm3["source"][0]["sha"], c2) == new)
        # 8 real git history walk (temp repo, prefix-less)
        g2 = os.path.join(d, "g")
        os.makedirs(os.path.join(g2, "plans/context"))
        q = lambda *a: subprocess.run(["git", "-C", g2, *a], capture_output=True)
        q("init", "-q"); q("config", "user.email", "t@t"); q("config", "user.name", "t")
        for content in (old, new):
            open(os.path.join(g2, "plans/context/STANDARDS.draft.json"), "wb").write(content)
            q("add", "-A"); q("commit", "-qm", "c")
        global GIT_PREFIX
        _gp = GIT_PREFIX; GIT_PREFIX = ""
        try:
            data = git_resolve("plans/context/STANDARDS.draft.json", pin, repo=g2, ref="HEAD")
        finally:
            GIT_PREFIX = _gp
        T("git history walk finds sha256 pin", data == old)
        # seal manifest
        inst = os.path.join(root, "plans/job_instances/X-1")
        open(os.path.join(inst, "checklist.json"), "w").write("{}")
        for i in (1, 2): open(os.path.join(inst, f"render-{i}.png"), "wb").write(b"\x89PNG" + bytes(20))
        os.makedirs(os.path.join(root, "plans/job_instances/X-1.files"))
        open(os.path.join(root, "plans/job_instances/X-1.files/submit.md"), "w").write("result: done\n")
        fmm = {"instance_id": "X-1", "deliverables": [
            {"kind": "checklist", "path": "plans/job_instances/X-1/checklist.json"},
            {"kind": "render_set", "path": "plans/job_instances/X-1/render"},
            {"kind": "pdf_binding", "path": "plans/job_instances/OTHER/unit.pdf"},
            {"kind": "hq_note", "path": "plans/hq/inbox_noema/X-1-submit.md"}]}
        files, missing = seal_manifest(fmm, root)
        T("manifest carries render prefix files", "plans/job_instances/X-1/render-1.png" in files and "plans/job_instances/X-1/render-2.png" in files)
        T("manifest carries sidecar submit + checklist", "plans/job_instances/X-1.files/submit.md" in files and "plans/job_instances/X-1/checklist.json" in files)
        T("manifest skips other instance's input", not any("OTHER" in f for f in files) and not missing)
        for i in (1, 2): os.unlink(os.path.join(inst, f"render-{i}.png"))
        _, missing = seal_manifest(fmm, root)
        T("missing renders reported (the LEGIBILITY-U8 fault)", missing == ["plans/job_instances/X-1/render"])
        os.unlink(os.path.join(root, "plans/job_instances/X-1.files/submit.md"))
        fmc = {"instance_id": "X-1", "deliverables": [{"kind": "hq_note", "path": "plans/job_instances/X-1.files/submit.md"}]}
        T("MINTGATE contract submit not yet written is not 'missing'", seal_manifest(fmc, root)[1] == [])
        os.makedirs(os.path.join(root, "plans/job_instances/M-1"), exist_ok=True)
        open(os.path.join(root, "plans/job_instances/M-1/P9.png"), "wb").write(b"png")
        open(os.path.join(root, "plans/job_instances/M-1/P9-mask.png"), "wb").write(b"mask")
        fmk = {"instance_id": "M-1", "deliverables": [{"kind": "file", "path": "plans/job_instances/M-1/P9.png"}],
               "target_files": ["plans/job_instances/M-1.md", "plans/job_instances/M-1/P9.png",
                                "plans/job_instances/M-1/P9-mask.png", "plans/job_instances/M-1/absent.png",
                                "plans/context/other.txt"]}
        _mf = seal_manifest(fmk, root)[0]
        T("A-320 owned non-deliverable target_file (mask) rides the seal; absent/foreign do not",
          "plans/job_instances/M-1/P9-mask.png" in _mf and "plans/job_instances/M-1/absent.png" not in _mf
          and "plans/context/other.txt" not in _mf and _mf.count("plans/job_instances/M-1/P9.png") == 1)
    T("ENGFIX2-1528 blind gate gets the measured 450 s bound", check_timeout("python3 plans/core/jobs/pdf_fresh_check.py blind plans/job_instances/X.md --instances-dir plans/job_instances") == 450)
    T("ENGFIX2-1528 other checks keep 180 s", check_timeout("python3 plans/core/jobs/pdf_fresh_check.py report r.md") == 180 and check_timeout("sha256sum x") == 180)
    bad = [n for n, c in ok if not c]
    print(f"pinned_checks selftest {len(ok) - len(bad)}/{len(ok)}" + (" FAIL: " + "; ".join(bad) if bad else " PASS"))
    return not bad


def _load(iid):
    sys.path.insert(0, HERE); import jobs
    os.chdir(POLISH); return jobs.read(jobs.inst_path(iid))[0]

def main(argv):
    if not argv or argv[0] in ("-h", "--help"): print(__doc__); return 2
    if argv[0] == "--selftest": return 0 if selftest() else 1
    if argv[0] == "run" and len(argv) >= 2:
        g, ls = run_checks(_load(argv[1]), POLISH, live="--live" in argv)
        print("\n".join(ls)); print("CHECKS GREEN" if g else "CHECKS FAIL"); return 0 if g else 1
    if argv[0] == "manifest" and len(argv) >= 2:
        files, missing = seal_manifest(_load(argv[1]), POLISH)
        print("\n".join(files)); print(f"MISSING {missing}" if missing else "MANIFEST OK"); return 1 if missing else 0
    print(__doc__); return 2

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
