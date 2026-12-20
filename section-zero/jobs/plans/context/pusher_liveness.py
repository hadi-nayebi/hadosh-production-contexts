#!/usr/bin/env python3
"""A-1131: external liveness check for the pusher + its watchdog.

  pusher_liveness.py --check [--hid DIR]   prove both alive; write liveness.json stamp; exit 0/1
  pusher_liveness.py --selftest            planted fake-HID test (no GitHub, no real pusher)

Joint-death root cause (A-954, then again A-1131 2026-12-19 00:54-01:04 EST):
the pusher and its watchdog are both detached setsid/nohup processes with no
external supervisor -- systemd is deliberately not used (the service manager
cannot reach GitHub without copying egress-proxy credentials into a unit/env
file, which is forbidden; see pusher_supervise.sh). So the watchdog can only
restart the pusher while the watchdog itself lives, and nothing outside the
pair notices when both die together (VM/session/process-group kill, OOM,
reboot): queue 1 sat while direct pushes masked the outage until the hourly
manifesto restarted both by hand. ensure_watcher() only runs when some wake
invokes pusher_supervise.sh.

Fix: an independent path proves both alive. The watchdog stamps
watch.heartbeat every poll; the pusher already stamps heartbeat every cycle.
This checker (run by any wake/cron, wired into pusher_supervise.sh's wake
path) verifies, from outside both processes: pidfile pid alive, /proc cmdline
carries the expected marker, heartbeat fresh. It writes HID/liveness.json
{at, ok, pusher:{...}, watchdog:{...}} -- the stamp a cron reads; a stale or
ok=false stamp is the alarm, and pusher_supervise.sh (the wake path) is the
restart. Bounds mirror the watchdog's own: pusher heartbeat <=1200 s (paused
cycles heartbeat through the wait), watchdog stamp <=120 s (15 s poll)."""
import os, sys, json, time, shutil, subprocess, tempfile, datetime

HID_DEFAULT = os.path.expanduser(
    '~/workspace/goals/section-zero-polish-through-language-space/hidden_files/gitq')
PUSHER_HEARTBEAT_MAX_S = 1200
WATCH_HEARTBEAT_MAX_S = 120


def _pid(hid, name):
    try:
        return int(open(os.path.join(hid, name)).read().split()[0])
    except Exception:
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
    except Exception:
        return False


def _cmdline(pid):
    try:
        return open(f'/proc/{pid}/cmdline', 'rb').read().replace(b'\0', b' ').decode(errors='replace').strip()
    except Exception:
        return ''


def _age(path, now):
    try:
        return int(now - os.path.getmtime(path))
    except Exception:
        return None


def _one(hid, pidfile, heartbeat, markers, max_age, now):
    pid = _pid(hid, pidfile)
    alive = _alive(pid)
    cmd = _cmdline(pid) if alive else ''
    age = _age(os.path.join(hid, heartbeat), now)
    why = []
    if not pid:
        why.append(f'no pid in {pidfile}')
    elif not alive:
        why.append(f'pid {pid} dead')
    elif cmd and not any(m in cmd for m in markers):
        why.append(f'pid {pid} cmdline lacks {markers}: {cmd[:120]}')
    if age is None:
        why.append(f'no {heartbeat} stamp')
    elif age > max_age:
        why.append(f'{heartbeat} {age}s old > {max_age}s')
    return {'pid': pid, 'alive': alive, 'heartbeat_age_s': age,
            'cmdline': cmd[:200], 'ok': not why, 'why': why}


def check(hid=HID_DEFAULT, now=None, write_stamp=True):
    """Prove pusher AND watchdog alive from outside both. Returns stamp dict."""
    now = now or time.time()
    stamp = {
        'at': datetime.datetime.fromtimestamp(now, datetime.timezone.utc).isoformat(),
        'pusher': _one(hid, 'pusher.pid', 'heartbeat',
                       ('pusher.py', 'pusher_git.py'), PUSHER_HEARTBEAT_MAX_S, now),
        'watchdog': _one(hid, 'watch.pid', 'watch.heartbeat',
                         ('pusher_supervise.sh',), WATCH_HEARTBEAT_MAX_S, now),
    }
    # SPRINT-2041: pidfile lost under a live loop read as "pusher dead" for
    # 40 min. Name the loop-lock holder so the stamp says alive-but-unfiled,
    # still ok=false until the supervisor heals the pidfile.
    if stamp['pusher']['pid'] is None:
        lpid = _pid(hid, 'pusher-loop.lock')
        if lpid and _alive(lpid):
            stamp['pusher'].update(pid=lpid, alive=True,
                                   cmdline=_cmdline(lpid)[:200],
                                   why=['pusher.pid missing; loop-lock pid %d alive (heal owed)' % lpid])
    stamp['ok'] = stamp['pusher']['ok'] and stamp['watchdog']['ok']
    if write_stamp:
        os.makedirs(hid, exist_ok=True)
        with open(os.path.join(hid, 'liveness.json'), 'w') as f:
            json.dump(stamp, f, indent=1)
            f.write('\n')
    return stamp


def selftest():
    """Planted: fake HID, fake pusher+watchdog processes with marker cmdlines.
    (1) both alive + fresh stamps -> ok, stamp file written; (2) watchdog
    killed -> not ok, watchdog named; (3) pusher heartbeat stale -> not ok;
    (4) missing watch stamp -> not ok. Never touches the real HID."""
    scratch = os.path.expanduser('~/workspace/scratch')
    d = tempfile.mkdtemp(prefix='pusher-liveness-test.', dir=scratch if os.path.isdir(scratch) else None)
    procs, why = [], []
    try:
        def fake(marker):
            p = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)', marker],
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            procs.append(p)
            return p.pid
        ppid = fake('context/pusher_git.py --transport hybrid --loop adaptive')
        wpid = fake('context/pusher_supervise.sh --watch')
        open(os.path.join(d, 'pusher.pid'), 'w').write(str(ppid))
        open(os.path.join(d, 'watch.pid'), 'w').write(str(wpid))
        for n in ('heartbeat', 'watch.heartbeat'):
            open(os.path.join(d, n), 'w').write(str(time.time()))
        s = check(d)
        if not s['ok']:
            why.append(f'both-alive not ok: {s}')
        on_disk = json.load(open(os.path.join(d, 'liveness.json')))
        if on_disk.get('ok') is not True or on_disk['pusher']['pid'] != ppid or on_disk['watchdog']['pid'] != wpid:
            why.append(f'stamp file wrong: {on_disk}')
        # (2) watchdog dies: joint-death half the old setup could not see
        procs[1].kill(); procs[1].wait()
        s = check(d)
        if s['ok'] or s['watchdog']['ok'] or not s['pusher']['ok']:
            why.append(f'dead watchdog not caught: {s}')
        # (3) pusher heartbeat stale past the watchdog bound
        wpid2 = fake('context/pusher_supervise.sh --watch')
        open(os.path.join(d, 'watch.pid'), 'w').write(str(wpid2))
        old = time.time() - PUSHER_HEARTBEAT_MAX_S - 60
        os.utime(os.path.join(d, 'heartbeat'), (old, old))
        s = check(d)
        if s['ok'] or s['pusher']['ok']:
            why.append(f'stale pusher heartbeat not caught: {s}')
        # (4) watch stamp missing (pre-A-1131 watchdog shape)
        open(os.path.join(d, 'heartbeat'), 'w').write(str(time.time()))
        os.remove(os.path.join(d, 'watch.heartbeat'))
        s = check(d)
        if s['ok'] or s['watchdog']['ok']:
            why.append(f'missing watch stamp not caught: {s}')
        # (5) SPRINT-2041: pidfile lost, loop-lock holder alive -> named
        # alive-but-unfiled, still not ok (heal owed), never "dead".
        open(os.path.join(d, 'watch.heartbeat'), 'w').write(str(time.time()))
        os.remove(os.path.join(d, 'pusher.pid'))
        open(os.path.join(d, 'pusher-loop.lock'), 'w').write(str(ppid))
        s = check(d)
        if s['ok'] or not s['pusher']['alive'] or s['pusher']['pid'] != ppid \
                or not any('loop-lock' in w for w in s['pusher']['why']):
            why.append(f'lost pidfile not named via loop lock: {s}')
    finally:
        for p in procs:
            try:
                p.kill()
            except Exception:
                pass
        shutil.rmtree(d, ignore_errors=True)
    ok = not why
    print('pusher liveness selftest', 'PASS 6/6' if ok else 'FAIL ' + '; '.join(why))
    return 0 if ok else 1


def main(a):
    hid = HID_DEFAULT
    if '--hid' in a:
        hid = os.path.expanduser(a[a.index('--hid') + 1])
    if '--selftest' in a:
        return selftest()
    s = check(hid)
    for name in ('pusher', 'watchdog'):
        r = s[name]
        print(f"{name}: pid {r['pid']} alive={r['alive']} heartbeat_age={r['heartbeat_age_s']}s "
              f"{'OK' if r['ok'] else 'FAIL ' + '; '.join(r['why'])}")
    print('liveness', 'OK' if s['ok'] else 'FAIL', 'stamp', os.path.join(hid, 'liveness.json'))
    return 0 if s['ok'] else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
