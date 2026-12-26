"""Role 1 -- render wrangler (H132, Dec 25 2026). Studio render wranglers watch the
queue, catch failed/stalled/slow jobs and keep the farm busy (torchora.com
render-wrangler spec; Swaybox Lead Render Wrangler posting). Here: one machine,
one Blender slot. Plain Python, no agent; run by a hook every 5 min.

Wakes Ravi only when a condition becomes true that was not true on the last poll:
  dead       a render job for the target unit is RUNNING in jobs.json (explicit
             job state, Flamenco/Deadline-style; render-target.json names the
             job), the render is unfinished, and NO blender/flock/timeout
             process for the target .blend exists: wakes on the FIRST poll,
             no 2-poll wait, and re-wakes every ~30 min while still dead.
             Expectation comes from the register, not frames on disk
             (REV-RENDER-RECOVER flags 1-3): death before the first done
             frame wakes, a stale target with no running render job orders
             nothing, and a process merely naming the .blend (sha256sum, an
             editor) does not mask it. Dec 25 03:08 EST the VM was replaced
             mid-render (Unit 1 killed at frame 626, 0-byte placeholder
             left); no rule fired and only the auditor's generic idle-slot
             finding caught it. The order names deleting placeholder/partial
             PNGs first (the no-overwrite+placeholder resume would skip
             them, leaving holes), then the exact restart_cmd from
             render-target.json, and says when the VM boot time changed
             (deployment/replacement).
  stalled    Blender alive, render unfinished, no new done frame for
             > max(3 x whole-run s/frame, 180 s)
  slot_idle  no Blender process while in-focus BLENDER work waits
             (waiting_blender_admission, or a ready render/blender-session job);
             code-only reviews and kit work never count (REV-ROLES defect 9)
  slow       the recent 120-frame rate sits outside the p10-p90 band of the
             earlier run on 2 consecutive polls (level shift the whole-run mean
             hides; REV-ROLES defect 1)
  contention last-60-frame rate > 25% slower than the whole-run mean on 2
             consecutive polls; CPU attribution is accumulated from
             /proc/[pid]/stat utime+stime deltas between polls (identity =
             pid + starttime, so PID reuse cannot inherit CPU time), kept
             as small interval records beside the wrangler state, and the
             wake names the top non-render consumers over the last-60
             window with CPU-seconds and whether they (or an ancestor)
             held render-slot/cpu.lock at a sampled poll (/proc/locks
             FLOCK owner + device/inode). A single ps snapshot missed the
             offender at 15:01 Dec 25 after the render slowed 5.3 -> 9.4
             s/frame; interval records still name a process that has since
             exited. Python in any invocation (script/-m/heredoc/-c) and
             children of worker bash/flock wrappers classify as workers;
             hatch/hatch-execd/systemd never do (system identity is
             argv0/comm only, never a cmdline mention). A material
             consumer neither worker nor system is named unclassified
             material, never no_worker, and outranking the material
             worker it takes the decision. No material worker consumer reads plainly
             as no worker process seen at sampled polls; CPU share/frame
             complexity, never an order to stop a system daemon.
  drift      the finish an estimate tracks (drift_check._estimate_meas:
             tracks=render is the full finish -- recent projection while a
             level shift lasts, else whole-run; tracks=render-pass-a is
             the odd-frame pass-A ETA/finish from renderstat parity)
             differs from the time told to Hadi by > 15 min on 2
             consecutive polls, judged only for an OPEN estimate bound
             to the live render target's job (drift_check._estimate_judged,
             the SYS-ESTIMATE-DONE-PROMISE predicate): a done/closed estimate
             is history and another job's estimate tracks another render, so
             neither wakes (E-0155-U1RENDER, done, woke falsely against the
             Unit 2 rate; the Unit 2 preview estimate told 16:15 was judged
             against the ~18:00 full finish before render-pass-a existed).
             An open render estimate naming no job, an unknown render-*
             tracks spelling, a target naming no job, an unparseable
             told_finish, and a malformed promises container/entry wake
             once, named, instead of silently never being judged.
  finished   every frame of the render target is done (assemble next)
Done frame and rate come from ops/renderstat.py (same numbers as the
dashboard). Target: ops/roles/render-target.json if present, else renderstat.TARGET.

Usage: render_wrangler.py [--state FILE] [--dry] [--now EPOCH] -> one JSON line
       render_wrangler.py --health [--now EPOCH] -> freshness JSON, exit 0 ok / 1 fault
  (state default $HATCH_HOOK_STATE_DIR/render-wrangler.json, else ~/hooks/state/)
  {"decision": "wake"|"silent", "reason": str, "payload": {...}}
"""
import json, math, os, sys, tempfile, time

ROLES = os.path.dirname(os.path.abspath(__file__))
OPS = os.path.dirname(ROLES)
sys.path.insert(0, OPS)
import renderstat, focus, render_policy  # noqa: E402
from drift_check import (clock, blender_live, _estimate_judged,  # noqa: E402
                         _estimate_candidate, _estimate_tracks, _estimate_meas,
                         _told_epoch, _job_name, _is_render_job)

DRIFT_MIN, DRIFT_POLLS, STALL_X, STALL_MIN_S = 15, 2, 3.0, 180
CONTENTION_X, SHIFT_POLLS = 1.25, 2
CPU_ATTRIB_KEEP_S = 1800      # interval records retained beside wrangler state
CPU_ATTRIB_MIN_S = 0.05       # per-interval consumer floor (state stays small)
CPU_ATTRIB_TOP = 20           # consumers retained per interval
CPU_LOCK_PATH = os.path.expanduser(
    "~/workspace/projects/section-zero-blender/render-slot/cpu.lock")
DEAD_REWAKE_S = 1800          # still dead -> re-wake (Alertmanager repeat interval)


# ---- SYS-WRANGLER-STATE-PATH (Dec 25 2026 19:31) ----------------------------
# Fault 1: readers looked for the wrangler state in ops (roles/state/), but the
# hook keeps it at $HATCH_HOOK_STATE_DIR/render-wrangler.json (Muse hook
# contract; ~/hooks/state/). One resolver for writer and readers; the ops-local
# default is gone. Freshness is judged from the hook LOG (every live poll appends
# one entry), so a missing state file is a fault only when the hook is also
# silent (no live poll within 2 x interval).
HOOK_ID = "section-zero-render-wrangler"
STATE_NAME = "render-wrangler.json"
POLL_S = 300
STALE_X = 2


def state_path(env=None):
    env = os.environ if env is None else env
    d = env.get("HATCH_HOOK_STATE_DIR")
    base = d if d else os.path.join(os.path.expanduser("~"), "hooks", "state")
    return os.path.join(base, STATE_NAME)


def hook_log_path():
    return os.path.join(os.path.expanduser("~"), "hooks", "logs", HOOK_ID + ".jsonl")


def _last_live_log_entry(path, max_bytes=262144):
    """Newest non-dry entry of the hook log, or None. Reads only the tail."""
    try:
        with open(path, "rb") as f:
            f.seek(0, 2)
            size = f.tell()
            f.seek(max(0, size - max_bytes))
            lines = f.read().decode("utf-8", "replace").splitlines()
    except OSError:
        return None
    for line in reversed(lines):
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if isinstance(e, dict) and not e.get("dry_run") and isinstance(e.get("finished_at_ms"), (int, float)) \
                and not isinstance(e.get("finished_at_ms"), bool):
            return e
    return None


def health(now, sp=None, log=None):
    """Wrangler freshness for the coordinator/dashboard: verdict ok/fault.
    ok when the hook made a live poll within STALE_X x POLL_S (state file
    present or not); fault when the hook is silent, naming whether the state
    file is missing or stale too."""
    sp = sp or state_path()
    log = log or hook_log_path()
    st = _load(sp, None)
    st_t = st.get("t") if isinstance(st, dict) else None
    st_age = (now - st_t) if isinstance(st_t, (int, float)) and not isinstance(st_t, bool) else None
    e = _last_live_log_entry(log)
    poll_age = (now - e["finished_at_ms"] / 1000.0) if e else None
    limit = STALE_X * POLL_S
    hook_fresh = poll_age is not None and -60 <= poll_age <= limit
    out = dict(state_file=sp, state_present=st is not None, state_age_s=None if st_age is None else round(st_age, 1),
               hook_log=log, last_poll_age_s=None if poll_age is None else round(poll_age, 1),
               last_outcome=e.get("outcome") if e else None, limit_s=limit)
    if hook_fresh:
        out.update(verdict="ok", text=f"render wrangler fresh: last poll {poll_age / 60:.1f} min ago ({out['last_outcome']})"
                   + ("" if st is not None else "; state file not written yet"))
    else:
        why = "no live poll in the hook log" if poll_age is None else f"last live poll {poll_age / 60:.1f} min ago (limit {limit / 60:.0f})"
        stf = "state file missing" if st is None else ("state file stale" if st_age is None or st_age > limit else "state file fresh")
        out.update(verdict="fault", text=f"render wrangler silent: {why}; {stf} ({sp}). "
                   "DO NOW: Ravi check the render-wrangler hook and rerun it. Done when its output is fresh.")
    return out


def render_status(rp, reg, render_proc, finished, dead):
    """What the render target is doing now -- 'running' only from a live
    render process for the target .blend, never from frames or a rate:
      finished          every frame done
      running           a blender process for the target .blend is alive
      dead              register says running, no process (DEAD rule)
      queued_for_final  not running; a held final-queue render exists for
                        the unit (render_policy.is_final_queued)
      stopped           not running; the target's register job is not
                        running (done/superseded/held, frames incomplete)
      not_running       anything else without a process"""
    if finished:
        return "finished"
    if render_proc:
        return "running"
    if dead:
        return "dead"
    unit = rp.get("unit")
    jobs = reg.get("jobs") if isinstance(reg, dict) and isinstance(reg.get("jobs"), list) else []
    for j in jobs:
        if isinstance(j, dict) and j.get("unit") == unit and render_policy.is_final_queued(j, reg):
            return "queued_for_final"
    tj = rp.get("job")
    for j in jobs:
        if isinstance(j, dict) and j.get("id") == tj and j.get("status") != "running":
            return "stopped"
    return "not_running"


def blender_slot(proc="/proc"):
    """Blender processes holding the slot now: [{pid, what}] where what is
    the .blend or script argument. Identity by command position (same
    wrapper grammar as is_render_cmdline), never a mention."""
    out = []
    try:
        names = os.listdir(proc)
    except OSError:
        return out
    for n in names:
        if not n.isdigit():
            continue
        try:
            raw = open(os.path.join(proc, n, "cmdline"), "rb").read()
        except OSError:
            continue
        toks = [t for t in raw.decode("utf-8", "replace").split("\0") if t]
        i = _wrapper_prefix(toks) if toks else None
        if i is None or i >= len(toks) or os.path.basename(toks[i]) != "blender":
            continue
        args = toks[i + 1:]
        what = next((os.path.basename(a) for a in args if a.endswith(".blend")), None) \
            or next((os.path.basename(a) for a in args if a.endswith(".py")), None) or "blender"
        out.append({"pid": int(n), "what": what})
    return sorted(out, key=lambda x: x["pid"])


def slot_text(slot):
    if not slot:
        return "slot free"
    return "; ".join(f"Blender pid {b['pid']}: {b['what']}" for b in slot[:3])


STALE_FIELDS = ("s_per_frame", "last60", "recent120", "level_shift", "finish",
                "finish_effective", "finish_range")


def shape_payload(payload, rp, rstate, slot):
    """Pure: add render_unit/render_state/slot and blank every rate/finish
    field unless the target render is running (a stopped or queued render
    has no pace and no finish -- never a stale ETA)."""
    out = dict(payload, render_unit=rp.get("unit"), render_state=rstate,
               slot=slot_text(slot), slot_pids=[b["pid"] for b in slot])
    if rstate != "running":
        for k in STALE_FIELDS:
            out[k] = None
    return out


def _load(p, d):
    try:
        return json.load(open(p))
    except (OSError, ValueError):
        return d


def target():
    return renderstat.load_target()   # one target: roles/render-target.json


def proc_cmdlines(proc="/proc"):
    """Every process cmdline (space-joined), for the DEAD check. A render that
    is merely queued still shows: its timeout/flock wrapper cmdline names the
    .blend. Unreadable entries are skipped, never fatal."""
    out = []
    try:
        names = os.listdir(proc)
    except OSError:
        return out
    for n in names:
        if not n.isdigit():
            continue
        try:
            raw = open(os.path.join(proc, n, "cmdline"), "rb").read()
        except OSError:
            continue
        if raw:
            out.append(raw.replace(b"\0", b" ").decode("utf-8", "replace"))
    return out


def boot_time(proc_stat="/proc/stat"):
    """VM boot epoch (btime), None if unreadable. A change between polls means
    the VM was replaced/rebooted under the render (deployment)."""
    try:
        for line in open(proc_stat):
            if line.startswith("btime "):
                return int(line.split()[1])
    except (OSError, ValueError, IndexError):
        pass
    return None


def _wrapper_prefix(toks):
    """Index of the first token after a valid wrapper prefix, or None.
    Wrappers, in any nesting order our launches use: setsid/nohup, a shell
    `-c`, timeout <dur>, flock [opts] <lockfile>, nice, env VAR=val. Anything
    else in command position (grep, vim, sha256sum) is not a wrapper."""
    i = 0
    while i < len(toks):
        base = os.path.basename(toks[i])
        if base in ("setsid", "nohup"):
            i += 1
            while i < len(toks) and toks[i].startswith("-"):
                i += 1
        elif base in ("bash", "sh"):
            if i + 1 >= len(toks) or toks[i + 1] != "-c":
                return None
            i += 2
        elif base == "timeout":
            i += 1
            while i < len(toks) and toks[i].startswith("-"):
                i += 2 if toks[i] in ("-k", "--kill-after", "-s", "--signal") else 1
            i += 1                       # the duration token
        elif base == "flock":
            i += 1
            while i < len(toks) and toks[i].startswith("-"):
                i += 2 if toks[i] in ("-w", "--timeout", "-E", "--conflict-exit-code") else 1
            i += 1                       # the lockfile token
            if i < len(toks) and toks[i] == "-c":
                i += 1
        elif base == "nice":
            i += 1
            if i < len(toks) and toks[i] == "-n":
                i += 2
        elif base == "env":
            i += 1
            while i < len(toks) and "=" in toks[i] and not toks[i].startswith("-"):
                i += 1
        else:
            return i
    return None


def is_render_cmdline(cmd, blend_base):
    """True when a process cmdline is the render (or its queued wrapper) for
    this .blend: the blender binary sits in command position — argv0, or
    after a flock/timeout/bash -c wrapper sequence — and the .blend is one
    of its arguments. Identity by argv0/sequence, never by a token anywhere
    in the line: `grep blender <blend>` merely mentions both words and must
    not mask DEAD (REV-WRANGLER-DEAD-EXPECT flag 1; cf. pgrep -x vs -f)."""
    if not blend_base:
        return False
    toks = [t.strip("'\"") for t in cmd.split()]
    i = _wrapper_prefix(toks)
    if i is None or i >= len(toks):
        return False
    if os.path.basename(toks[i]) != "blender":
        return False
    return any(os.path.basename(t) == blend_base for t in toks[i + 1:])


def _bounded_int(v, lo=0, hi=2 ** 63 - 1):
    return v if isinstance(v, int) and not isinstance(v, bool) and lo <= v <= hi else None


def _finite_num(v, lo=None, hi=None):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    try:
        x = float(v)
    except (OverflowError, ValueError):
        return None
    if not math.isfinite(x) or (lo is not None and x < lo) or (hi is not None and x > hi):
        return None
    return x


def parse_proc_stat(text):
    """One /proc/[pid]/stat record, or None. comm (field 2) may contain
    spaces and parentheses, so fields after it are read after the LAST
    ')': state/ppid are rest[0]/rest[1], utime/stime (fields 14/15)
    rest[11]/rest[12], starttime (field 22) rest[19]. Times are clock
    ticks (proc_pid_stat(5)); identity is pid + starttime."""
    if not isinstance(text, str):
        return None
    lp, rp = text.find("("), text.rfind(")")
    if lp <= 0 or rp <= lp:
        return None
    try:
        pid = int(text[:lp].strip())
    except ValueError:
        return None
    rest = text[rp + 1:].split()
    if pid <= 0 or len(rest) < 20 or len(rest[0]) != 1:
        return None
    try:
        ppid, utime, stime, start = int(rest[1]), int(rest[11]), int(rest[12]), int(rest[19])
    except ValueError:
        return None
    if _bounded_int(ppid) is None or _bounded_int(utime) is None \
            or _bounded_int(stime) is None or _bounded_int(start) is None:
        return None
    return {"pid": pid, "comm": text[lp + 1:rp][:64], "state": rest[0],
            "ppid": ppid, "cpu_ticks": utime + stime, "start_ticks": start}


def _lock_identity(path):
    try:
        st = os.stat(path)
    except OSError:
        return None
    return (os.major(st.st_dev), os.minor(st.st_dev), st.st_ino)


def parse_proc_lock_records(text):
    """[(pid, (major, minor, inode))] for FLOCK holders in /proc/locks.
    Blocked waiters ('->') and POSIX/OFD locks are excluded."""
    out = []
    if not isinstance(text, str):
        return out
    for line in text.splitlines():
        toks = line.split()
        if len(toks) < 6 or toks[1] != "FLOCK" \
                or toks[2] not in ("ADVISORY", "MANDATORY") \
                or toks[3] not in ("READ", "WRITE"):
            continue
        try:
            pid = int(toks[4])
            major, minor, inode = toks[5].split(":")
            ident = (int(major, 16), int(minor, 16), int(inode))
        except ValueError:
            continue
        if pid > 0:
            out.append((pid, ident))
    return out


def parse_proc_locks(text, identity):
    """PIDs holding a FLOCK on exactly identity=(major, minor, inode).
    /proc/locks fields are type, advisory/mandatory, READ/WRITE, owner
    PID, major:minor:inode (major/minor in hex)."""
    if not identity:
        return set()
    return {pid for pid, ident in parse_proc_lock_records(text)
            if ident == tuple(identity)}


def _mount_devices(proc, path):
    """Devices of the longest-prefix mounts containing path, from
    /proc/self/mountinfo. Stacked mounts share a mountpoint, so all
    devices at the longest prefix are candidates."""
    try:
        lines = open(os.path.join(proc, "self", "mountinfo")).read().splitlines()
    except OSError:
        return set()
    path = os.path.abspath(path)
    best, devices = -1, set()
    for line in lines:
        fields = line.split(" - ")[0].split()
        if len(fields) < 5:
            continue
        mount = fields[4].replace("\\040", " ").replace("\\011", "\t") \
            .replace("\\012", "\n").replace("\\134", "\\")
        if path != mount and not path.startswith(mount.rstrip("/") + "/"):
            continue
        try:
            major, minor = fields[2].split(":")
            device = (int(major), int(minor))
        except ValueError:
            continue
        if len(mount) > best:
            best, devices = len(mount), {device}
        elif len(mount) == best:
            devices.add(device)
    return devices


def _pid_holds_path(proc, pid, path, identity):
    """True/False from /proc/[pid]/fd links, None when unreadable.
    This is the lsof-free exact check: through overlayfs, stat(path)
    reports the overlay device while /proc/locks reports the underlying
    filesystem device for the same inode (live Dec 25: stat 0:96,
    locks 00:3a = 0:58, inode identical), so device equality alone
    misses the real cpu.lock holder."""
    fd_dir = os.path.join(proc, str(pid), "fd")
    try:
        names = os.listdir(fd_dir)
    except OSError:
        return None
    target = os.path.abspath(path)
    for name in names:
        fd = os.path.join(fd_dir, name)
        try:
            link = os.readlink(fd)
        except OSError:
            continue
        if link.removesuffix(" (deleted)") == target:
            return True
        try:
            st = os.stat(fd)
        except OSError:
            continue
        if identity and (os.major(st.st_dev), os.minor(st.st_dev), st.st_ino) == tuple(identity):
            return True
    return False


def _cpu_lock_holders(proc, lock_path):
    """(holder pids, known?) for lock_path: /proc/locks FLOCK records
    with the file's inode, verified by holder fd where readable, with
    stat/mountinfo device candidates as fallback."""
    identity = _lock_identity(lock_path) if lock_path else None
    if not identity:
        return [], False
    try:
        records = parse_proc_lock_records(open(os.path.join(proc, "locks")).read())
    except OSError:
        return [], False
    devices = {(identity[0], identity[1])} | _mount_devices(proc, lock_path)
    holders = set()
    for pid, ident in records:
        if ident[2] != identity[2]:
            continue
        verified = _pid_holds_path(proc, pid, lock_path, identity)
        if verified is True or (verified is None and ident[:2] in devices):
            holders.add(pid)
    return sorted(holders), True


def sample_processes(proc="/proc", lock_path=CPU_LOCK_PATH, now=None, clk_tck=None):
    """Cheap one-pass /proc sample for CPU attribution. Unreadable or
    exiting processes are skipped; no ps subprocess and no lock taken."""
    t = _finite_num(now, 0, 4102444800) if now is not None else time.time()
    if t is None:
        t = time.time()
    clk = _bounded_int(clk_tck, 1, 1000000) if clk_tck is not None else None
    if clk is None:
        try:
            clk = int(os.sysconf("SC_CLK_TCK"))
        except (OSError, ValueError, AttributeError):
            clk = 100
        if _bounded_int(clk, 1, 1000000) is None:
            clk = 100
    lock_pids, lock_known = _cpu_lock_holders(proc, lock_path)
    procs = {}
    try:
        names = os.listdir(proc)
    except OSError:
        names = []
    for name in names:
        if not name.isdigit():
            continue
        base = os.path.join(proc, name)
        try:
            rec = parse_proc_stat(open(os.path.join(base, "stat")).read())
        except OSError:
            continue
        if rec is None or rec["pid"] != int(name):
            continue
        try:
            raw = open(os.path.join(base, "cmdline"), "rb").read()
            cmd = " ".join(x.decode("utf-8", "replace")
                           for x in raw.split(b"\0") if x)
        except OSError:
            cmd = ""
        rec["cmd"] = (cmd or rec["comm"])[:512]
        procs[f"{rec['pid']}:{rec['start_ticks']}"] = rec
    return {"t": t, "boot_t": boot_time(os.path.join(proc, "stat")),
            "clk_tck": clk, "lock_pids": lock_pids,
            "lock_known": lock_known, "procs": procs}


def _sample_maps(sample):
    procs = sample.get("procs") if isinstance(sample, dict) else None
    by_key, by_pid = {}, {}
    if isinstance(procs, dict):
        for key, p in procs.items():
            if not isinstance(key, str) or not isinstance(p, dict):
                continue
            pid = _bounded_int(p.get("pid"), 1)
            start = _bounded_int(p.get("start_ticks"))
            cpu = _bounded_int(p.get("cpu_ticks"))
            ppid = _bounded_int(p.get("ppid"))
            if pid is None or start is None or cpu is None or ppid is None \
                    or key != f"{pid}:{start}":
                continue
            rec = dict(p, pid=pid, start_ticks=start, cpu_ticks=cpu, ppid=ppid,
                       cmd=str(p.get("cmd") or p.get("comm") or "")[:512],
                       comm=str(p.get("comm") or "")[:64])
            by_key[key] = rec
            by_pid.setdefault(pid, key)
    return by_key, by_pid


def _ancestor_pids(pid, by_key, by_pid):
    out, seen, cur = [], set(), pid
    for _ in range(32):
        key = by_pid.get(cur)
        if key is None or key in seen:
            break
        seen.add(key)
        ppid = by_key[key]["ppid"]
        if ppid <= 0 or ppid == cur:
            break
        out.append(ppid)
        cur = ppid
    return out


def _render_keys(sample, blend_base):
    """Render process, its wrappers/ancestors and descendants: none of
    these is a competing consumer."""
    by_key, by_pid = _sample_maps(sample)
    roots = {k for k, p in by_key.items() if is_render_cmdline(p["cmd"], blend_base)}
    out = set(roots)
    children = {}
    for k, p in by_key.items():
        children.setdefault(p["ppid"], []).append(k)
    for key in roots:
        for pid in _ancestor_pids(by_key[key]["pid"], by_key, by_pid):
            if pid in by_pid:
                out.add(by_pid[pid])
        stack = list(children.get(by_key[key]["pid"], []))
        while stack:
            k = stack.pop()
            if k not in out:
                out.add(k)
                stack.extend(children.get(by_key[k]["pid"], []))
    return out


_SYSTEM_COMMS = ("hatch", "hatch-execd", "systemd", "systemd-journal",
                 "init", "kthreadd")


def _is_system_process(cmd, comm):
    """Daemon/systemd processes that must never be ordered stopped.
    hatch/hatch-execd ancestry alone never makes a worker, and these
    processes themselves are never workers whatever they spawn.
    Identity is argv0/comm only, never a cmdline substring
    (WRANGLER-CMDLINE-ARGV0; REV-SYS-CONTENTION-ATTRIB-2): live
    `bash -c` wrappers carry full script text, so a worker merely
    mentioning hatch-execd/systemd read as system and drew a
    do-not-stop order. With comm present it must name a system
    process AND argv0 must agree (basename in the list, or the
    untruncated name comm was cut from, systemd-journald); either
    alone is spoofable (exec -a, prctl rename). Legacy records with
    no comm derive from argv0 basename only."""
    toks = [t.strip("'\"") for t in str(cmd or "").split()]
    argv0 = os.path.basename(toks[0]).lower() if toks else ""
    comm = str(comm or "").lower()
    if comm:
        return comm in _SYSTEM_COMMS and (
            not argv0 or argv0 in _SYSTEM_COMMS or argv0.startswith(comm))
    return argv0 in _SYSTEM_COMMS


def _is_worker_process(cmd, comm, lock_held, ancestors=()):
    """Our worker/heavy-step processes, as opposed to the hatch daemon
    and other system processes that must never be ordered stopped.
    Python is a worker in ANY invocation (script, -m, stdin heredoc
    `python3 -`, -c): live agent steps are mostly heredoc/-c, and the
    .py/-m-only rule read a 200 CPU-s heredoc offender as no_worker
    (REV-SYS-CONTENTION-ATTRIB). A child of a worker bash/flock (or
    python/ffmpeg) wrapper inherits worker; hatch/hatch-execd/systemd
    ancestry alone never does."""
    cmd = str(cmd or "")
    low = cmd.lower()
    if _is_system_process(cmd, comm):
        return False
    if lock_held is True:
        return True
    markers = ("/workspace/", "~/workspace/", "section-zero", "hidden_files/ops",
               "render-slot/cpu.lock", "unit2-build", "unit3-build", "kit/")
    if any(m in low for m in markers):
        return True
    toks = [t.strip("'\"") for t in cmd.split()]
    argv0 = os.path.basename(toks[0]).lower() if toks else ""
    if argv0 in ("ffmpeg", "blender"):
        return True
    if argv0.startswith("python"):
        return True
    if argv0 in ("bash", "sh", "flock") and any(
            x in low for x in ("ffmpeg", "python", "test_", "selftest", "flock")):
        return True
    return any(_is_worker_process(a_cmd, a_comm, None)
               for a_cmd, a_comm in ancestors)


def interval_consumers(prev, cur, blend_base):
    """CPU-seconds consumed between two samples, or None when the pair
    cannot be compared (boot/clock change, stale or backwards poll).
    A process born inside the interval counts its whole CPU time; a
    process first seen but born before the interval is only a baseline
    (its earlier CPU is never attributed to this window)."""
    if not isinstance(prev, dict) or not isinstance(cur, dict):
        return None
    t0 = _finite_num(prev.get("t"), 0, 4102444800)
    t1 = _finite_num(cur.get("t"), 0, 4102444800)
    if t0 is None or t1 is None or not 0 < t1 - t0 <= CPU_ATTRIB_KEEP_S:
        return None
    if prev.get("boot_t") is not None and cur.get("boot_t") is not None \
            and prev.get("boot_t") != cur.get("boot_t"):
        return None
    clk = _bounded_int(cur.get("clk_tck"), 1, 1000000)
    if clk is None or _bounded_int(prev.get("clk_tck"), 1, 1000000) != clk:
        return None
    prev_by_key, prev_by_pid = _sample_maps(prev)
    cur_by_key, cur_by_pid = _sample_maps(cur)
    render = _render_keys(prev, blend_base) | _render_keys(cur, blend_base)
    prev_holders = {p for p in prev.get("lock_pids", [])
                    if _bounded_int(p, 1) is not None} \
        if isinstance(prev.get("lock_pids"), list) else set()
    cur_holders = {p for p in cur.get("lock_pids", [])
                   if _bounded_int(p, 1) is not None} \
        if isinstance(cur.get("lock_pids"), list) else set()
    boot = _finite_num(cur.get("boot_t"), 0, 4102444800)
    consumers, total, worker_total = [], 0.0, 0.0
    for key, p in cur_by_key.items():
        if key in render:
            continue
        old = prev_by_key.get(key)
        if old is not None:
            delta = p["cpu_ticks"] - old["cpu_ticks"]
            if delta < 0:
                continue
        else:
            start_epoch = boot + p["start_ticks"] / clk if boot is not None else None
            delta = p["cpu_ticks"] if start_epoch is not None and start_epoch >= t0 - 1 else 0
        cpu_s = delta / clk
        chain = {p["pid"], *_ancestor_pids(p["pid"], cur_by_key, cur_by_pid)}
        if old is not None:
            chain.update(_ancestor_pids(p["pid"], prev_by_key, prev_by_pid))
        if chain & cur_holders or (old is not None and chain & prev_holders):
            lock_held = True
        elif cur.get("lock_known") is True and (old is None or prev.get("lock_known") is True):
            lock_held = False
        else:
            lock_held = None
        anc = []
        for apid in _ancestor_pids(p["pid"], cur_by_key, cur_by_pid):
            akey = cur_by_pid.get(apid)
            if akey is not None:
                anc.append((cur_by_key[akey]["cmd"], cur_by_key[akey]["comm"]))
        if old is not None:
            for apid in _ancestor_pids(p["pid"], prev_by_key, prev_by_pid):
                akey = prev_by_pid.get(apid)
                if akey is not None:
                    anc.append((prev_by_key[akey]["cmd"],
                                prev_by_key[akey]["comm"]))
        worker = _is_worker_process(p["cmd"], p["comm"], lock_held, anc)
        total += cpu_s
        if worker:
            worker_total += cpu_s
        if cpu_s >= CPU_ATTRIB_MIN_S:
            consumers.append({"key": key, "pid": p["pid"], "cmd": p["cmd"],
                              "comm": p["comm"],
                              "cpu_s": round(cpu_s, 3), "lock_held": lock_held,
                              "worker": worker,
                              "system": _is_system_process(p["cmd"], p["comm"])})
    consumers.sort(key=lambda c: (-c["cpu_s"], c["pid"], c["cmd"]))
    return {"t0": t0, "t1": t1, "consumers": consumers[:CPU_ATTRIB_TOP],
            "total_nonrender_cpu_s": round(total, 3),
            "total_worker_cpu_s": round(worker_total, 3)}


def update_cpu_attribution(state, sample, blend_base):
    """Rolling attribution state: last /proc sample + interval records
    for the last CPU_ATTRIB_KEEP_S. Returns (new_state, interval|None)."""
    state = state if isinstance(state, dict) else {}
    prev = state.get("last_sample") if isinstance(state.get("last_sample"), dict) else None
    interval = interval_consumers(prev, sample, blend_base) if prev else None
    now = _finite_num(sample.get("t"), 0, 4102444800) if isinstance(sample, dict) else None
    intervals = []
    raw = state.get("intervals") if isinstance(state.get("intervals"), list) else []
    for iv in raw:
        if not isinstance(iv, dict):
            continue
        t0, t1 = _finite_num(iv.get("t0"), 0, 4102444800), _finite_num(iv.get("t1"), 0, 4102444800)
        if t0 is None or t1 is None or not t0 < t1 or now is None \
                or t1 <= now - CPU_ATTRIB_KEEP_S or t1 > now + 60:
            continue
        intervals.append(iv)
    if interval:
        intervals.append(interval)
    intervals.sort(key=lambda iv: iv["t1"])
    return {"version": 1, "last_sample": sample, "intervals": intervals[-36:]}, interval


def aggregate_cpu_attribution(state, now, window_s):
    """Top non-render consumers over the window ending now. Interval
    CPU is prorated by overlap; malformed records contribute nothing."""
    now = _finite_num(now, 0, 4102444800)
    window_s = _finite_num(window_s, 1, CPU_ATTRIB_KEEP_S)
    empty = {"available": False, "window_s": window_s, "covered_s": 0.0,
             "consumers": [], "material_worker": None,
             "material_unclassified": None, "threshold_cpu_s": None,
             "total_nonrender_cpu_s": 0.0, "total_worker_cpu_s": 0.0}
    if now is None or window_s is None or not isinstance(state, dict):
        return empty
    start, covered, agg = now - window_s, 0.0, {}
    total = worker_total = 0.0
    seen_intervals = set()
    raw = state.get("intervals") if isinstance(state.get("intervals"), list) else []
    valid = []
    for iv in raw:
        if not isinstance(iv, dict):
            continue
        t0, t1 = _finite_num(iv.get("t0"), 0, 4102444800), _finite_num(iv.get("t1"), 0, 4102444800)
        if t0 is None or t1 is None or not t0 < t1 or (t0, t1) in seen_intervals:
            continue
        seen_intervals.add((t0, t1))
        valid.append((t0, t1, iv))
    cursor = start
    for t0, t1, iv in sorted(valid):
        # Clip overlaps: corrupt/duplicate interval records can never
        # count the same wall-clock span (or its CPU) twice.
        overlap_start, overlap_end = max(t0, cursor), min(t1, now)
        overlap = overlap_end - overlap_start
        if overlap <= 0:
            continue
        cursor = overlap_end
        frac = overlap / (t1 - t0)
        covered += overlap
        for field in ("total_nonrender_cpu_s", "total_worker_cpu_s"):
            v = _finite_num(iv.get(field), 0, (t1 - t0) * 64)
            if v is not None:
                if field.startswith("total_nonrender"):
                    total += v * frac
                else:
                    worker_total += v * frac
        consumers = iv.get("consumers") if isinstance(iv.get("consumers"), list) else []
        valid_consumers = []
        for c in consumers:
            if not isinstance(c, dict):
                continue
            pid = _bounded_int(c.get("pid"), 1)
            cpu = _finite_num(c.get("cpu_s"), 0, (t1 - t0) * 64)
            cmd = c.get("cmd")
            if pid is None or cpu is None or not isinstance(cmd, str) or not cmd.strip():
                continue
            valid_consumers.append((c, pid, cpu, cmd))
        if sum(cpu for _c, _pid, cpu, _cmd in valid_consumers) > (t1 - t0) * 64:
            valid_consumers = []   # physically impossible record: fabricates nothing
        for c, pid, cpu, cmd in valid_consumers:
            key = c.get("key") if isinstance(c.get("key"), str) and c.get("key") else f"pid:{pid}:{cmd}"
            rec = agg.setdefault(key, {"key": key, "pid": pid, "cmd": cmd[:512],
                                       "comm": "", "cpu_s": 0.0, "lock_held": False,
                                       "lock_unknown": False, "worker": False,
                                       "system": True})
            rec["cpu_s"] += cpu * frac
            rec["worker"] = rec["worker"] or c.get("worker") is True
            # System identity is re-derived from argv0/comm, never
            # trusted from the stored flag: a forged/legacy system=True
            # on a python record must not draw a do-not-stop order
            # (REV-SYS-CONTENTION-ATTRIB-2 probe J).
            comm = c.get("comm") if isinstance(c.get("comm"), str) else ""
            if comm and not rec.get("comm"):
                rec["comm"] = comm[:64]
            rec["system"] = rec["system"] and _is_system_process(cmd, comm)
            if c.get("lock_held") is True:
                rec["lock_held"] = True
            elif c.get("lock_held") is not False:
                rec["lock_unknown"] = True
    consumers = []
    for rec in agg.values():
        rec["cpu_s"] = round(rec["cpu_s"], 3)
        rec["lock_held"] = True if rec["lock_held"] else (None if rec["lock_unknown"] else False)
        rec.pop("lock_unknown", None)
        consumers.append(rec)
    consumers.sort(key=lambda c: (-c["cpu_s"], c["pid"], c["cmd"]))
    covered = min(covered, window_s)
    threshold = max(5.0, 0.02 * covered) if covered else None
    material = next((c for c in consumers
                     if c["worker"] and threshold is not None and c["cpu_s"] >= threshold), None)
    # A material consumer that is neither worker nor known system must
    # never read as no_worker/do-not-stop (REV-SYS-CONTENTION-ATTRIB):
    # it is named unclassified material instead.
    unclassified = next((c for c in consumers
                         if not c["worker"] and not c["system"]
                         and threshold is not None and c["cpu_s"] >= threshold), None)
    return {"available": covered > 0, "window_s": window_s,
            "covered_s": round(covered, 1), "consumers": consumers[:CPU_ATTRIB_TOP],
            "material_worker": material, "material_unclassified": unclassified,
            "threshold_cpu_s": threshold,
            "total_nonrender_cpu_s": round(total, 3),
            "total_worker_cpu_s": round(worker_total, 3)}


def attribution_decision(attribution):
    """Precedence by attributed CPU, not by class alone: a material
    unclassified consumer that outranks the material worker is the
    decision (identify it first), never offender-only naming the
    smaller worker (REV-SYS-CONTENTION-ATTRIB-2 mixed material).
    A tie keeps offender; the text still names the unclassified."""
    if not isinstance(attribution, dict) or attribution.get("available") is not True:
        return "unavailable"
    worker = attribution.get("material_worker")
    unc = attribution.get("material_unclassified")
    if isinstance(unc, dict) and (not isinstance(worker, dict)
                                  or (_finite_num(unc.get("cpu_s"), 0) or 0)
                                  > (_finite_num(worker.get("cpu_s"), 0) or 0)):
        return "unclassified"
    if isinstance(worker, dict):
        return "offender"
    if isinstance(unc, dict):
        return "unclassified"
    return "no_worker"


def _consumer_text(c):
    cmd = " ".join(str(c.get("cmd") or "").split())[:110]
    lock = ("held cpu.lock at sampled polls" if c.get("lock_held") is True else
            "cpu.lock not held at sampled polls" if c.get("lock_held") is False else
            "cpu.lock unknown")
    return f"{cmd} (pid {c.get('pid')}) {c.get('cpu_s', 0):.1f} CPU-s, {lock}"


def contention_text(unit, l60, rate, streak, cpu, attribution):
    """Contention wake text: interval attribution, never a ps snapshot."""
    pressure = "?" if cpu is None else f"{cpu:.0f}%"
    head = (f"Render {unit} contention: last 60 frames {l60:.1f} s/frame vs whole-run {rate:.1f} "
            f"(+{100 * (l60 / rate - 1):.0f}%), {streak} checks in a row; CPU pressure {pressure}; ")
    decision = attribution_decision(attribution)
    if decision == "unavailable":
        detail = "CPU attribution unavailable (no prior /proc sample interval yet)"
        order = ("check the next wrangler poll's CPU attribution before stopping anything; "
                 "do not name an offender from a single process snapshot")
    else:
        top = attribution.get("consumers", [])[:4]
        listed = "; ".join(_consumer_text(c) for c in top) or \
            "none above 0.05 CPU-s in a sampled interval"
        detail = (f"CPU attribution over the last {attribution['window_s'] / 60:.1f} min "
                  f"(covered {attribution['covered_s'] / 60:.1f} min), top non-render: {listed}")
        offender = attribution.get("material_worker")
        unc = attribution.get("material_unclassified")
        def _offender_order(off):
            name = " ".join(str(off.get("cmd") or "").split())[:110]
            if off.get("lock_held") is True:
                return (f"stop or serialise {name} (pid {off.get('pid')}); it already held "
                        "render-slot/cpu.lock at sampled polls, so launch no other heavy step beside it")
            if off.get("lock_held") is False:
                return (f"stop or serialise {name} (pid {off.get('pid')}) under "
                        "render-slot/cpu.lock; it consumed the attributed CPU without holding cpu.lock")
            return (f"stop or serialise {name} (pid {off.get('pid')}) under "
                    "render-slot/cpu.lock and verify its lock status")
        def _unc_order(u):
            uname = " ".join(str(u.get("cmd") or "").split())[:110]
            return (f"identify unclassified material consumer {uname} (pid {u.get('pid')}) "
                    "before stopping it; if it is worker/heavy work, stop or serialise "
                    "it under render-slot/cpu.lock; never assume CPU share/frame complexity "
                    "while it is unclassified")
        if isinstance(unc, dict):
            uname = " ".join(str(unc.get("cmd") or "").split())[:110]
            detail += (f"; unclassified material consumer {uname} (pid {unc.get('pid')}) "
                       f"{(_finite_num(unc.get('cpu_s'), 0) or 0):.1f} CPU-s, "
                       "neither worker nor known system")
        if decision == "offender":
            order = _offender_order(offender)
            if isinstance(unc, dict):
                # Mixed material: the smaller unclassified consumer is
                # still named with its own identify order, never
                # silently dropped behind the worker order.
                order += f"; also {_unc_order(unc)}"
        elif decision == "unclassified":
            order = _unc_order(unc)
            if isinstance(offender, dict):
                order += f"; also {_offender_order(offender)}"
        else:
            # Bounded claim: /proc sampling cannot see a process that
            # starts and exits between polls (REV-SYS-CONTENTION-ATTRIB).
            detail += (f"; no worker process seen at sampled polls above "
                       f"{attribution['threshold_cpu_s']:.1f} CPU-s; no worker process seen "
                       "at sampled polls; CPU share/frame complexity (a process starting "
                       "and exiting between polls is invisible to /proc sampling)")
            order = ("do not stop a named system/other process; watch whether the last-60 rate "
                     "recovers and correct Hadi's finish if the drift persists")
    return (f"{head}{detail}. DO NOW: Ravi {order}. "
            "Done when the 60-frame rate is within 25% of the mean.")


def running_render_job(reg, unit, job_id=None):
    """The register record that says a render for this unit should be alive:
    status running, unit matches, and it is the job render-target.json names
    (else the RENDER-* convention focus.blender_waiting uses). Expectation
    from explicit job state, never inferred from frames on disk
    (REV-RENDER-RECOVER flag 2)."""
    for j in reg.get("jobs", []):
        if j.get("status") != "running" or j.get("unit") != unit:
            continue
        if job_id:
            if j.get("id") == job_id:
                return j
        elif str(j.get("id", "")).upper().startswith("RENDER") or _is_render_job(j):
            return j  # one render identity (SYS-DRAFT-POLICY-3)
    return None


def _streak(state, key, cond):
    """Consecutive-poll count, capped like drift r_estimate: a streak is
    a run count, so anything outside int 0..10**6 (bool/float/str/
    negative/huge/digit-limit) is malformed state and resets -- it
    never bypasses the 2-poll hysteresis and never crashes formatting
    the wake text (REV-SYS-WRANGLER-ESTIMATE-BIND)."""
    if not cond:
        return 0
    raw = state.get("streaks") if isinstance(state, dict) else None
    prev = raw.get(key, 0) if isinstance(raw, dict) else 0
    prev = prev if isinstance(prev, int) and not isinstance(prev, bool) and 0 <= prev <= 10 ** 6 else 0
    return prev + 1


def _label(v):
    """Short safe name for an estimate id/what/told_finish in a wake text:
    repr truncated, and a value whose str() itself fails (an int past
    Python's digit limit) reads as its type, never an unnamed crash."""
    try:
        s = repr(v)
    except Exception:
        return f"<{type(v).__name__}>"
    return s if len(s) <= 80 else s[:77] + "..."


def _finite_count(v):
    """Frame count as a number, None for bool/non-number/non-finite/absurd:
    renderstat always writes ints, and a malformed rp must not crash a
    comparison (done < total) unnamed in any branch; None compares as
    'not proven', never as 0 done."""
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    if isinstance(v, int):
        return v if abs(v) < 10 ** 9 else None
    return v if v == v and abs(v) != float("inf") else None


def evaluate(now, live, rp, reg, promises, state, sysinfo=None):
    """Pure: returns (active {key: text}, new_state_fields). sysinfo =
    {"cpu_some_avg60": float|None,
     "cpu_attribution_state": rolling /proc interval state,
     "cmdlines": [str, ...] (all process cmdlines, for DEAD),
     "boot_t": epoch|None}. Without cmdlines, DEAD falls back to `live`."""
    sysinfo = sysinfo or {}
    state = state if isinstance(state, dict) else {}   # malformed state file: reset, never crash
    _streak_raw = state.get("drift_streak", {})
    active, streak = {}, dict(_streak_raw) if isinstance(_streak_raw, dict) else {}
    streaks = {}
    done, total = rp.get("done", 0), rp.get("total", 0)
    done_n, total_n = _finite_count(done), _finite_count(total)
    unfinished = done_n is not None and total_n is not None and done_n < total_n
    finished = bool(total_n) and done_n is not None and done_n >= total_n
    rate, last = rp.get("s_per_frame"), rp.get("last_frame_t")
    unit = rp.get("unit", "?")
    blend = rp.get("blend") or ""
    cmds = sysinfo.get("cmdlines")
    if cmds is not None and blend:
        render_proc = any(is_render_cmdline(c, os.path.basename(blend)) for c in cmds)
    else:
        render_proc = live
    expect = running_render_job(reg, unit, rp.get("job"))
    # Render policy (H143, SYS-DRAFT-POLICY): a final render of an unlocked
    # unit under the pass_a exception stops after pass A. Pass A complete:
    # a live process is pass B (stop it); a dead process is the policy stop,
    # never DEAD (a DEAD order would restart final-quality pass B).
    passb = bool(expect and render_policy.render_kind(expect) == "final"
                 and render_policy.pass_a_exception(expect)
                 and render_policy.job_unit(expect) not in render_policy.locked_units(reg)
                 and render_policy.pass_a_complete(expect, rp))
    if passb:
        jid = expect.get("id")
        active[f"policy:passb:{unit}"] = (
            f"Render {unit} pass A (preview) complete: {jid} is a final-quality render of an unlocked unit "
            + ("and pass B is running. DO NOW: Ravi stop the render after the current frame (frames kept "
               "for the final), assemble the preview and set " if render_proc else
               "and no render process runs. Do not restart it. DO NOW: Ravi assemble the preview and set ")
            + f"{jid} done with pass A only through jobsdb. Done when no blender process runs for it and its status is done.")
    dead = bool(unfinished and expect and not render_proc and not passb)
    dead_wake, rewake = {}, []
    if dead:
        key = f"dead:{unit}"
        prev_active = set(state.get("active", []))
        last_wake = (state.get("dead_wake") or {}).get(key)
        if key in prev_active and (last_wake is None or now - last_wake >= DEAD_REWAKE_S):
            rewake.append(key)          # restart failed silently / wake missed: say it again
            dead_wake[key] = now
        elif key in prev_active:
            dead_wake[key] = last_wake  # already woken; repeat only after DEAD_REWAKE_S
        else:
            dead_wake[key] = now        # first poll: main() wakes on the new key
        boot, prev_boot = sysinfo.get("boot_t"), state.get("boot_t")
        boot_note = (f" VM boot time changed (now booted {clock(boot)}; deployment/replacement killed it)."
                     if boot and prev_boot and boot != prev_boot else "")
        again = " Still dead (re-wake)." if rewake else ""
        n_ph = rp.get("placeholders")
        active[key] = (
            f"Render {unit} DEAD:{again} job {expect.get('id')} is running in the register, "
            f"{done} of {total} frames done, no blender process for {blend or 'the target .blend'}."
            f"{boot_note} DO NOW: Ravi delete placeholder/partial PNGs (≤1000 bytes or fail decode) in "
            f"{rp.get('folder', 'the render folder')}"
            f"{'' if n_ph is None else f' ({n_ph} present now)'} — the no-overwrite+placeholder resume would "
            f"skip them and leave holes in the film — then restart exactly: {rp.get('restart_cmd') or 'the render command in render-target.json'}. "
            f"Done when a blender process for {os.path.basename(blend) if blend else 'the target .blend'} is running and new frames appear.")
    if finished:
        active[f"finished:{unit}"] = f"Render {unit} finished: {done} of {total} frames done. Assemble now."
    elif live and last and render_proc:   # stall needs THIS render's blender alive; another Blender (e.g. a dump) during a final-queue pause is not a stall
        limit = max(STALL_X * (rate or 0), STALL_MIN_S)
        if now - last > limit:
            active[f"stalled:{unit}"] = (f"Render {unit} stalled: no new done frame for {(now - last) / 60:.1f} min "
                                         f"(limit {limit / 60:.1f} min), {done} of {total} done.")
    if not live and not dead:   # DEAD's order already admits the restart; no generic duplicate
        need = [j["id"] for j in focus.blender_waiting(reg)
                if not render_policy.held_by_policy(j, reg)]
        if need:
            active["slot_idle"] = f"Blender slot idle while {len(need)} in-focus Blender jobs wait (e.g. {', '.join(need[:3])})."
    if render_proc and unfinished and rate:   # slow/contention judge THIS render only; any other Blender (a dump) is not it (RW-STALL-OTHER-BLENDER)
        shift = rp.get("level_shift") == "slow"
        streaks["slow"] = _streak(state, "slow", shift)
        if streaks["slow"] >= SHIFT_POLLS:
            active[f"slow:{unit}"] = (f"Render {unit} slowed: recent {rp.get('recent_s_per_frame', 0):.1f} s/frame vs earlier band "
                                      f"{rp.get('base_lo', 0):.1f}-{rp.get('base_hi', 0):.1f}; finish at recent pace ~{clock(rp.get('finish_recent'))} "
                                      f"(whole-run ~{clock(rp.get('finish'))}).")
        l60 = rp.get("last60_s_per_frame")
        cont = bool(l60 and l60 > CONTENTION_X * rate)
        streaks["contention"] = _streak(state, "contention", cont)
        if streaks["contention"] >= SHIFT_POLLS:
            window_s = min(CPU_ATTRIB_KEEP_S, max(300.0, 60.0 * l60))
            attribution = aggregate_cpu_attribution(
                sysinfo.get("cpu_attribution_state"), now, window_s)
            active[f"contention:{unit}"] = contention_text(
                unit, l60, rate, streaks["contention"],
                sysinfo.get("cpu_some_avg60"), attribution)
    # Estimate drift (SYS-WRANGLER-ESTIMATE-BIND, SYS-PREVIEW-ESTIMATE-PASS):
    # same judged predicate and same measured finish as
    # drift_check.r_estimate -- open + bound to the live target's job,
    # tracks=render against the full finish, tracks=render-pass-a
    # against the odd-frame pass-A ETA/finish.
    seen = set()
    items = promises.get("items") if isinstance(promises, dict) else None
    if not isinstance(items, list):
        # {} / items None included, exactly like drift r_estimate: a
        # corrupt promises.json (_load default {}) must wake named,
        # never read silent and unjudged (REV-SYS-WRANGLER-ESTIMATE-BIND).
        active["estimate:promises.json"] = (
            "Estimate check: promises.json items is not a list; render estimates cannot be judged. "
            "DO NOW: Ravi fix promises.json so items is a list of promise objects. "
            "Done when the wrangler judges the open render estimates.")
        items = []
    target_job = _job_name(rp.get("job"))
    for i, p in enumerate(items or []):
        if not isinstance(p, dict):
            active[f"estimate:items[{i}]"] = (
                f"Estimate check: promises.json items[{i}] is not an object; it cannot be judged. "
                "DO NOW: Ravi fix promises.json so every items entry is a promise object. "
                "Done when the wrangler judges the open render estimates.")
            continue
        if not _estimate_candidate(p):
            continue   # promise, done/closed estimate, or not render-tracked: silent
        pid = p.get("id") or p.get("what") or "unnamed estimate"
        if _estimate_tracks(p) is None:
            active[f"estimate:{_label(pid)}"] = (
                f"Estimate check: open render estimate {_label(pid)} tracks "
                f"{_label(p.get('tracks'))} is not a known render pass; it cannot be judged. "
                "DO NOW: Ravi set its tracks in promises.json to render or render-pass-a. "
                "Done when the estimate tracks a known render pass.")
            continue
        if _job_name(p.get("job")) is None:
            active[f"estimate:{_label(pid)}"] = (
                f"Estimate check: open render estimate {_label(pid)} names no job; "
                "it cannot be bound to the live render. DO NOW: Ravi set job on it in "
                "promises.json to the render job it tracks. Done when the estimate names its render job.")
            continue
        if target_job is None:
            active[f"estimate:{_label(pid)}"] = (
                f"Estimate check: open render estimate {_label(pid)} cannot be judged: "
                "the live render target names no job. DO NOW: Ravi set job in "
                "roles/render-target.json to the running render job. Done when the render target names its job.")
            continue
        if not _estimate_judged(p, target_job):
            continue   # bound to another render job: judged when that render is the target
        if render_policy.estimate_frozen(target_job, reg) or (passb and _estimate_tracks(p) == "render"):
            continue   # final queued / stopped by policy after pass A: never a late estimate
        told_raw = p.get("told_finish")
        told = _told_epoch(told_raw)   # shared guarded parse (huge int named below)
        if told is None:
            active[f"estimate:{_label(pid)}"] = (
                f"Estimate check: open render estimate {_label(pid)} told_finish "
                f"{_label(told_raw)} is not a parseable time; drift cannot be judged. "
                "DO NOW: Ravi write its told_finish in promises.json as an ISO time. "
                "Done when told_finish parses and the wrangler judges it.")
            continue
        # Key shape unchanged for plain strings (live streak state carries
        # over); non-string id/told go through _label (digit-limit safe).
        # Pass-A streaks key apart: correcting tracks render ->
        # render-pass-a never inherits the full-finish streak.
        tracks = _estimate_tracks(p)
        key = (f"drift:{pid if isinstance(pid, str) else _label(pid)}"
               f"{'@pass-a' if tracks == 'render-pass-a' else ''}"
               f"@{told_raw if isinstance(told_raw, str) else _label(told_raw)}")[:160]
        if key in seen:
            continue   # duplicate entry: one poll advances a streak once
        seen.add(key)
        fin, basis, lo, hi = _estimate_meas(p, rp, now)
        if fin and unfinished and abs(fin - told) / 60 > DRIFT_MIN:
            prev = streak.get(key, 0)
            # cap like drift r_estimate: past a plausible run count is
            # malformed state and resets (10**9 woke on poll 1, 10**5000
            # crashed formatting the wake -- REV-SYS-WRANGLER-ESTIMATE-BIND)
            prev = prev if isinstance(prev, int) and not isinstance(prev, bool) and 0 <= prev <= 10 ** 6 else 0
            streak[key] = prev + 1
            if streak[key] >= DRIFT_POLLS:
                rng = f" ({clock(lo)}-{clock(hi)})" if lo and hi else ""
                active[key] = (f"Finish drift: told Hadi ~{clock(told)}, {basis} now ~{clock(fin)}"
                               f"{rng}, {streak[key]} polls in a row.")
        else:
            streak[key] = 0
    streak = {k: v for k, v in streak.items() if k in seen and v}
    upd = {"drift_streak": streak, "streaks": {k: v for k, v in streaks.items() if v},
           "dead_wake": dead_wake, "rewake": rewake}
    upd["render_state"] = render_status(rp, reg, render_proc, finished, dead)
    if sysinfo.get("boot_t"):
        upd["boot_t"] = sysinfo["boot_t"]
    elif state.get("boot_t"):
        upd["boot_t"] = state["boot_t"]
    return active, upd


def _cpu_state_path(state_path):
    return state_path[:-5] + "-cpu.json" if state_path.endswith(".json") \
        else state_path + ".cpu.json"


def _write_json_atomic(path, obj):
    folder = os.path.dirname(path) or "."
    os.makedirs(folder, exist_ok=True)
    tmp = tempfile.NamedTemporaryFile("w", dir=folder, prefix=".cpu-attrib.",
                                      suffix=".tmp", delete=False)
    try:
        json.dump(obj, tmp)
        tmp.write("\n")
        tmp.flush()
        os.fsync(tmp.fileno())
        tmp.close()
        os.replace(tmp.name, path)
    except BaseException:
        tmp.close()
        if os.path.exists(tmp.name):
            os.unlink(tmp.name)
        raise


def main(argv):
    sp = argv[argv.index("--state") + 1] if "--state" in argv else state_path()
    now = float(argv[argv.index("--now") + 1]) if "--now" in argv else time.time()
    if "--health" in argv:
        h = health(now, sp)
        print(json.dumps(h))
        return 0 if h["verdict"] == "ok" else 1
    dry = "--dry" in argv
    t0 = time.time()
    state = _load(sp, {})
    rp = renderstat.progress(target())
    reg = _load(os.path.join(OPS, "jobs.json"), {"jobs": []})
    cmds = proc_cmdlines()
    live = any("blender-4.3.2/blender" in c for c in cmds) or blender_live()
    cpu_sp = _cpu_state_path(sp)
    sample_t0 = time.monotonic()
    sample = sample_processes(now=now)
    sample_s = time.monotonic() - sample_t0
    cpu_state, _interval = update_cpu_attribution(
        _load(cpu_sp, {}), sample, os.path.basename(rp.get("blend") or ""))
    sysinfo = {"cpu_some_avg60": renderstat.cpu_pressure(),
               "cpu_attribution_state": cpu_state,
               "cmdlines": cmds, "boot_t": sample.get("boot_t") or boot_time()}
    active, upd = evaluate(now, live, rp, reg, _load(os.path.join(OPS, "promises.json"), {}), state, sysinfo)
    l60 = rp.get("last60_s_per_frame")
    attrib_window = min(CPU_ATTRIB_KEEP_S, max(300.0, 60.0 * l60)) \
        if isinstance(l60, (int, float)) and not isinstance(l60, bool) and l60 > 0 else 900.0
    attribution = aggregate_cpu_attribution(cpu_state, now, attrib_window)
    new = sorted((set(active) - set(state.get("active", [])))
                 | (set(upd.get("rewake", [])) & set(active)))
    payload = dict(new=new, active=active, done=rp.get("done"), total=rp.get("total"),
                   s_per_frame=rp.get("s_per_frame"), last60=rp.get("last60_s_per_frame"),
                   recent120=rp.get("recent_s_per_frame"), level_shift=rp.get("level_shift"),
                   cpu_some_avg60=sysinfo["cpu_some_avg60"], finish=clock(rp.get("finish")),
                   finish_effective=clock(rp.get("finish_effective")),
                   finish_range=f"{clock(rp.get('finish_lo'))}-{clock(rp.get('finish_hi'))}",
                   placeholders=rp.get("placeholders"), boot_t=sysinfo["boot_t"],
                   cpu_attribution=dict(attribution, decision=attribution_decision(attribution),
                                        sample_s=round(sample_s, 3),
                                        state_file=os.path.basename(cpu_sp)),
                   run_s=round(time.time() - t0, 2))
    # Only a live render has a rate/finish worth showing; a stopped/queued
    # target never reports slow or a stale finish (SYS-WRANGLER-STATE-PATH).
    rstate = upd.pop("render_state", "not_running")
    slot = blender_slot()
    payload = shape_payload(payload, rp, rstate, slot)
    if not dry:
        try:
            _write_json_atomic(cpu_sp, cpu_state)
        except OSError as e:
            payload["cpu_attribution_state_error"] = f"{type(e).__name__}: {e}"
        os.makedirs(os.path.dirname(sp), exist_ok=True)
        json.dump(dict(state, active=sorted(active), t=now, **upd), open(sp, "w"))
    if new:
        print(json.dumps(dict(decision="wake", reason=" | ".join(active[k] for k in new), payload=payload)))
    else:
        print(json.dumps(dict(decision="silent", reason=(f"no new condition ({len(active)} still active); render "
                                                         f"{rp.get('unit', '?')} {rstate.replace('_', ' ')}; {slot_text(slot)}"),
                              payload=payload)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
