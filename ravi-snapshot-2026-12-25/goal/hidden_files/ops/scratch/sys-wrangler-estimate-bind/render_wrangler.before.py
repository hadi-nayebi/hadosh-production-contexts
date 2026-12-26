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
             consecutive polls; names the competing processes and CPU pressure
             (Dec 25 02:20-02:37: parallel self-tests took 8.5 -> 13 s/frame)
  drift      the finish (recent projection while a level shift lasts, else the
             whole-run finish) differs from the time told to Hadi
             (promises.json kind=estimate tracks=render) by > 15 min on 2
             consecutive polls
  finished   every frame of the render target is done (assemble next)
Done frame and rate come from ops/renderstat.py (same numbers as the
dashboard). Target: ops/roles/render-target.json if present, else renderstat.TARGET.

Usage: render_wrangler.py --state FILE [--dry] [--now EPOCH] -> one JSON line
  {"decision": "wake"|"silent", "reason": str, "payload": {...}}
"""
import json, os, sys, time

ROLES = os.path.dirname(os.path.abspath(__file__))
OPS = os.path.dirname(ROLES)
sys.path.insert(0, OPS)
import renderstat, focus  # noqa: E402
from drift_check import parse_t, clock, blender_live  # noqa: E402

DRIFT_MIN, DRIFT_POLLS, STALL_X, STALL_MIN_S = 15, 2, 3.0, 180
CONTENTION_X, SHIFT_POLLS = 1.25, 2
DEAD_REWAKE_S = 1800          # still dead -> re-wake (Alertmanager repeat interval)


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
        elif str(j.get("id", "")).upper().startswith("RENDER"):
            return j
    return None


def _streak(state, key, cond):
    n = (int(state.get("streaks", {}).get(key, 0)) + 1) if cond else 0
    return n


def evaluate(now, live, rp, reg, promises, state, sysinfo=None):
    """Pure: returns (active {key: text}, new_state_fields). sysinfo =
    {"cpu_some_avg60": float|None, "procs": [(pct, cmd), ...],
     "cmdlines": [str, ...] (all process cmdlines, for DEAD),
     "boot_t": epoch|None}. Without cmdlines, DEAD falls back to `live`."""
    sysinfo = sysinfo or {}
    active, streak = {}, dict(state.get("drift_streak", {}))
    streaks = {}
    done, total = rp.get("done", 0), rp.get("total", 0)
    rate, last = rp.get("s_per_frame"), rp.get("last_frame_t")
    unit = rp.get("unit", "?")
    blend = rp.get("blend") or ""
    cmds = sysinfo.get("cmdlines")
    if cmds is not None and blend:
        render_proc = any(is_render_cmdline(c, os.path.basename(blend)) for c in cmds)
    else:
        render_proc = live
    expect = running_render_job(reg, unit, rp.get("job"))
    dead = bool(total and done < total and expect and not render_proc)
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
    if total and done >= total:
        active[f"finished:{unit}"] = f"Render {unit} finished: {done} of {total} frames done. Assemble now."
    elif live and last:
        limit = max(STALL_X * (rate or 0), STALL_MIN_S)
        if now - last > limit:
            active[f"stalled:{unit}"] = (f"Render {unit} stalled: no new done frame for {(now - last) / 60:.1f} min "
                                         f"(limit {limit / 60:.1f} min), {done} of {total} done.")
    if not live and not dead:   # DEAD's order already admits the restart; no generic duplicate
        need = [j["id"] for j in focus.blender_waiting(reg)]
        if need:
            active["slot_idle"] = f"Blender slot idle while {len(need)} in-focus Blender jobs wait (e.g. {', '.join(need[:3])})."
    if live and total and done < total and rate:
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
            procs = "; ".join(f"{c} ({p:.0f}%)" for p, c in (sysinfo.get("procs") or [])[:4]) or "none found above 5% CPU"
            cpu = sysinfo.get("cpu_some_avg60")
            active[f"contention:{unit}"] = (f"Render {unit} contention: last 60 frames {l60:.1f} s/frame vs whole-run {rate:.1f} "
                                            f"(+{100 * (l60 / rate - 1):.0f}%), {streaks['contention']} checks in a row; CPU pressure "
                                            f"{'?' if cpu is None else f'{cpu:.0f}%'}; competing: {procs}. DO NOW: Ravi stop or serialise "
                                            f"those processes under render-slot/cpu.lock. Done when the 60-frame rate is within 25% of the mean.")
    seen = set()
    for p in promises.get("items", []):
        if p.get("kind") != "estimate" or p.get("tracks") != "render" or p.get("status") == "closed":
            continue
        told, fin = parse_t(p.get("told_finish")), rp.get("finish_effective") or rp.get("finish")
        key = f"drift:{p.get('id')}@{p.get('told_finish')}"
        seen.add(key)
        if told and fin and done < total and abs(fin - told) / 60 > DRIFT_MIN:
            streak[key] = streak.get(key, 0) + 1
            if streak[key] >= DRIFT_POLLS:
                active[key] = (f"Finish drift: told Hadi ~{clock(told)}, {'recent-pace' if rp.get('level_shift') else 'whole-run'} finish now ~{clock(fin)} "
                               f"({clock(rp.get('finish_lo'))}-{clock(rp.get('finish_hi'))}), {streak[key]} polls in a row.")
        else:
            streak[key] = 0
    streak = {k: v for k, v in streak.items() if k in seen and v}
    upd = {"drift_streak": streak, "streaks": {k: v for k, v in streaks.items() if v},
           "dead_wake": dead_wake, "rewake": rewake}
    if sysinfo.get("boot_t"):
        upd["boot_t"] = sysinfo["boot_t"]
    elif state.get("boot_t"):
        upd["boot_t"] = state["boot_t"]
    return active, upd


def main(argv):
    sp = argv[argv.index("--state") + 1] if "--state" in argv else os.path.join(ROLES, "state", "render-wrangler.json")
    now = float(argv[argv.index("--now") + 1]) if "--now" in argv else time.time()
    dry = "--dry" in argv
    t0 = time.time()
    state = _load(sp, {})
    rp = renderstat.progress(target())
    reg = _load(os.path.join(OPS, "jobs.json"), {"jobs": []})
    cmds = proc_cmdlines()
    live = any("blender-4.3.2/blender" in c for c in cmds) or blender_live()
    sysinfo = {"cpu_some_avg60": renderstat.cpu_pressure(), "procs": renderstat.competing_processes() if live else [],
               "cmdlines": cmds, "boot_t": boot_time()}
    active, upd = evaluate(now, live, rp, reg, _load(os.path.join(OPS, "promises.json"), {}), state, sysinfo)
    new = sorted((set(active) - set(state.get("active", [])))
                 | (set(upd.get("rewake", [])) & set(active)))
    payload = dict(new=new, active=active, done=rp.get("done"), total=rp.get("total"),
                   s_per_frame=rp.get("s_per_frame"), last60=rp.get("last60_s_per_frame"),
                   recent120=rp.get("recent_s_per_frame"), level_shift=rp.get("level_shift"),
                   cpu_some_avg60=sysinfo["cpu_some_avg60"], finish=clock(rp.get("finish")),
                   finish_effective=clock(rp.get("finish_effective")),
                   finish_range=f"{clock(rp.get('finish_lo'))}-{clock(rp.get('finish_hi'))}",
                   placeholders=rp.get("placeholders"), boot_t=sysinfo["boot_t"],
                   run_s=round(time.time() - t0, 2))
    if not dry:
        os.makedirs(os.path.dirname(sp), exist_ok=True)
        json.dump(dict(state, active=sorted(active), t=now, **upd), open(sp, "w"))
    if new:
        print(json.dumps(dict(decision="wake", reason=" | ".join(active[k] for k in new), payload=payload)))
    else:
        print(json.dumps(dict(decision="silent", reason=f"no new condition ({len(active)} still active)", payload=payload)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
