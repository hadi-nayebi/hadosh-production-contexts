#!/usr/bin/env python3
"""render_runner.py — ASYNC render requests (P100, Hadi 04:16 EST 2026-12-11: a job waiting on a render must not hold a worker).

A job that needs renders does NOT sit in render_slot waiting. It drops requests and pauses:

    tools/render_request.sh J0123 [--lane fast|heavy] [--cwd DIR] -- CMD ARGS...      (one per render, prints the request id)
    sz_job.py job pause J0123 --wait render --resume "step 7: compare frames in work/fc"   then the worker ENDS.

One runner (this file, started OUTSIDE any render slot, restart-safe) works the requests FIFO through the canonical queue
tools/render_slot.sh (so tickets, lanes, the 120 s fast cap and the hold log stay the one source of truth):
  - one fast-lane thread and two heavy-lane threads (render_slot decides whether the 2nd heavy slot may run: free mem);
  - a warm_png/capture2 request with --only longer than CHUNK (20) frames is split into ≤20-frame holds, so no browser
    screenshot run holds a lock for minutes (P059: shoot runs held the heavy lock 5–8 min);
  - output of each request -> plans/render_requests/logs/<id>.log, result -> done/<id>.json {rc, held_s, waited_s};
  - when a job has no pending/running requests left, it is marked READY in JOBS.md (sz_job.py job ready) so the main
    chat hands it to the next free worker, who resumes from the job doc's RESUME step.
Restart-safe: requests live as files in pending/ running/ done/; on start, running/ entries whose runner is gone go back to
pending/ (their chunks restart; outputs are files so a re-run overwrites them).

    python3 tools/render_runner.py start      # daemonize (setsid, fds 8/9 closed); no-op if one is alive
    python3 tools/render_runner.py status     # queue + runner pid
    python3 tools/render_runner.py stop
"""
import json, os, pathlib, signal, subprocess, sys, threading, time

POLISH = pathlib.Path(os.environ.get('SZ_POLISH') or pathlib.Path.home() / 'workspace/section-zero/polish')
Q = pathlib.Path(os.environ.get('RENDER_REQ_DIR') or POLISH / 'plans/render_requests')
SLOT = os.environ.get('RENDER_SLOT_SH') or str(POLISH / 'tools/render_slot.sh')
SZJOB = os.environ.get('SZ_JOB_PY') or str(POLISH / 'pipeline/wt/tools/sz_job.py')
CHUNK = int(os.environ.get('RENDER_CHUNK', '20'))
PID = Q / 'runner.pid'
_take = threading.Lock()


from datetime import datetime
from zoneinfo import ZoneInfo
def est(): return datetime.now(ZoneInfo('America/New_York')).strftime('%Y-%m-%d %H:%M:%S')


def log(m):
    with open(Q / 'runner.log', 'a') as f: f.write(f'{est()} {m}\n')


def alive(pid, pattern=None):
    """pid exists (and, with pattern, its command line contains it: after a VM restart the old pid file can point at a
    reused pid, P133)."""
    try: os.kill(int(pid), 0)
    except Exception: return False
    if not pattern: return True
    try: return pattern in pathlib.Path(f'/proc/{int(pid)}/cmdline').read_bytes().replace(b'\0', b' ').decode(errors='replace')
    except Exception: return False


def chunks(cmd):
    """split --only a,b,c,... into ≤CHUNK-frame commands (warm_png.py / capture2.py style); else one command"""
    if '--only' not in cmd or cmd.index('--only') + 1 >= len(cmd): return [cmd]
    i = cmd.index('--only'); fr = [x for x in cmd[i + 1].split(',') if x]
    if len(fr) <= CHUNK: return [cmd]
    return [cmd[:i + 1] + [','.join(fr[k:k + CHUNK])] + cmd[i + 2:] for k in range(0, len(fr), CHUNK)]


def take(lane):
    with _take:
        for p in sorted((Q / 'pending').glob('*.json')):
            r = _read(p)
            if not r or r.get('lane', 'heavy') != lane: continue
            dst = Q / 'running' / p.name
            try: p.rename(dst)
            except FileNotFoundError: continue
            r['runner'] = os.getpid(); r['started'] = est(); _write(dst, r)
            return dst, r
    return None, None


def _read(p):
    try: return json.loads(p.read_text())
    except Exception: return None          # moved by another thread, or (never, now: atomic writes) half-written


def _write(p, r):
    t = p.with_suffix('.tmp'); t.write_text(json.dumps(r)); os.replace(t, p)


def job_left(job):
    with _take:
        return any((_read(p) or {}).get('job') == job for d in ('pending', 'running') for p in (Q / d).glob('*.json'))


def run(path, r):
    rid = path.stem; rc = 0; t0 = time.time()
    with open(Q / 'logs' / f'{rid}.log', 'a') as out:
        try:                                   # every request ends in done/ and the READY check always runs (review J0123)
            env = dict(os.environ, RENDER_LANE=r.get('lane', 'heavy'))
            for k, c in enumerate(chunks(r['cmd'])):
                if '--only' in c and c.index('--only') + 1 < len(c): env['RENDER_FRAMES'] = str(len(c[c.index('--only') + 1].split(',')))
                out.write(f'--- {est()} chunk {k + 1}: {" ".join(c)[:300]}\n'); out.flush()
                rc = subprocess.call([SLOT] + c, cwd=r.get('cwd') or None, env=env, stdout=out, stderr=subprocess.STDOUT)
                if rc: break
        except Exception as e:
            out.write(f'--- {est()} runner error {e!r}\n'); rc = 99
    r.update(rc=rc, finished=est(), took_s=round(time.time() - t0, 1))
    _write(Q / 'done' / path.name, r); path.unlink(missing_ok=True)
    log(f'{rid} {r.get("job")} rc={rc} {r["took_s"]}s')
    job = r.get('job')
    if job and not job_left(job):
        subprocess.call([sys.executable, SZJOB, 'job', 'ready', job, '--note', f'renders done ({rid} rc={rc}); see plans/render_requests/logs'],
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        log(f'{job} -> READY')


def lane_loop(lane):
    while True:
        try:
            p, r = take(lane)
            if p: run(p, r)
            else: time.sleep(2)
        except Exception as e:
            log(f'{lane} thread error {e!r}'); time.sleep(5)


def recover():
    for p in (Q / 'running').glob('*.json'):
        r = _read(p) or {}
        if not alive(r.get('runner', 0), 'render_runner.py') or r.get('runner') == os.getpid():
            p.rename(Q / 'pending' / p.name); log(f'recovered {p.stem} to pending')


def serve():
    for d in ('pending', 'running', 'done', 'logs'): (Q / d).mkdir(parents=True, exist_ok=True)
    PID.write_text(str(os.getpid())); recover(); log(f'runner started pid {os.getpid()}')
    signal.signal(signal.SIGTERM, lambda *a: (log('runner stopped'), os._exit(0)))
    for lane, n in (('fast', 1), ('heavy', 2)):
        for _ in range(n): threading.Thread(target=lane_loop, args=(lane,), daemon=True).start()
    while True: time.sleep(60)


def main(a):
    cmd = a[0] if a else 'status'
    Q.mkdir(parents=True, exist_ok=True)
    cur = PID.read_text().strip() if PID.exists() else ''
    if cmd == 'serve': return serve()
    if cmd == 'start':
        if cur and alive(cur, 'render_runner.py'): print('runner already running', cur); return
        subprocess.Popen([sys.executable, __file__, 'serve'], start_new_session=True, close_fds=True,
                         stdin=subprocess.DEVNULL, stdout=open(Q / 'runner.out', 'a'), stderr=subprocess.STDOUT)
        time.sleep(1); print('runner started', PID.read_text().strip() if PID.exists() else '?')
    elif cmd == 'stop':
        if cur and alive(cur, 'render_runner.py'): os.kill(int(cur), signal.SIGTERM); print('stopped', cur)
    else:
        n = {d: len(list((Q / d).glob('*.json'))) for d in ('pending', 'running', 'done')}
        print(json.dumps({'runner': cur if cur and alive(cur, 'render_runner.py') else None, **n}))


if __name__ == '__main__':
    main(sys.argv[1:])
