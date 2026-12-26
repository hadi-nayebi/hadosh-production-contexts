#!/usr/bin/env python3
"""Serial queue runner for the single Blender render slot (job SLOT, Dec 24, 2026).

queue.json: {"steps": [ {id, unit, cmd, depends_on, after, est_min, self_lock, wait_s, timeout_min,
                          status, slot_acquired, started, finished, rc, log, note} ]}
- Ravi appends steps (status "pending"). After each step the runner re-reads the file and takes the first
  pending step whose depends_on are all "done" and whose "after" steps are finished (any status).
- A step whose dependency failed/skipped is marked "skipped".
- Each step takes the render-slot flock with ONE bounded wait (wait_s), unless self_lock (the cmd locks itself).
- rc != 0 -> failed; the log keeps the failing assert; never retried here.
- A watchdog writes to QUEUE.md when a step passes 2x est_min (frames/progress evidence from the log tail).
- Exits when nothing is pending and no new step has appeared for 10 minutes (bounded idle wait).
"""
import json, os, subprocess, time, fcntl, threading, re
from datetime import datetime
from zoneinfo import ZoneInfo
ROOT = '/home/hatch/workspace/projects/section-zero-blender'
RS = ROOT + '/render-slot'
Q = RS + '/queue.json'; MD = RS + '/QUEUE.md'; LOCK = RS + '/blender.lock'
TZ = ZoneInfo('America/New_York')
now = lambda: datetime.now(TZ).strftime('%Y-%m-%d %H:%M:%S %Z')

def load():
    with open(Q) as f: return json.load(f)
def save(q):
    tmp = Q + '.tmp'
    with open(tmp, 'w') as f: json.dump(q, f, indent=1)
    os.replace(tmp, Q)
def update(sid, **kw):
    # re-read so Ravi's appends are never lost
    with open(Q + '.edit.lock', 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        q = load()
        for s in q['steps']:
            if s['id'] == sid: s.update(kw)
        save(q)
def md(line):
    with open(MD, 'a') as f: f.write(line + '\n')

def pick(q):
    st = {s['id']: s['status'] for s in q['steps']}
    for s in q['steps']:
        if s['status'] != 'pending': continue
        deps = s.get('depends_on', []); after = s.get('after', [])
        if any(st.get(d) in ('failed', 'skipped') for d in deps):
            bad = [d for d in deps if st.get(d) in ('failed', 'skipped')]
            update(s['id'], status='skipped', note=f'skipped: dependency {bad} not done', finished=now())
            md(f'- {now()} SKIPPED {s["id"]}: dependency {bad} not done')
            return 'again'
        if all(st.get(d) == 'done' for d in deps) and all(st.get(a) in ('done', 'failed', 'skipped') for a in after):
            return s
    return None

def watchdog(s, proc, t_start_box, stop):
    warned = False
    while not stop.is_set():
        stop.wait(30)
        t0 = t_start_box[0]
        if t0 is None or warned: continue
        el = (time.time() - t0) / 60
        if el > 2 * s['est_min']:
            tail = ''
            try:
                with open(s['log']) as f: lines = f.readlines()
                prog = [l.strip() for l in lines if re.search(r'progress|frame|Fra:|BAKE|\[origin_grid', l)]
                tail = ' | '.join(prog[-3:])[-600:] or ''.join(lines[-3:]).strip()[-400:]
            except Exception as e: tail = f'(log unreadable {e})'
            md(f'- {now()} OVER 2x: {s["id"]} running {el:.1f} min vs est {s["est_min"]} (work time since slot acquired). '
               f'Evidence from log: {tail}')
            warned = True

def run(s):
    log = f'{RS}/logs/{s["id"]}.log'
    update(s['id'], status='waiting-slot', log=log, queued=now())
    env = dict(os.environ, STEP_CMD=s['cmd'], STEP_LOG=log, STEP_START=f'{RS}/logs/{s["id"]}.start')
    try: os.remove(env['STEP_START'])
    except FileNotFoundError: pass
    to = int(s.get('timeout_min', max(10, 4 * s['est_min'])) * 60)
    inner = (f'echo "SLOT ACQUIRED $(TZ=America/New_York date "+%F %T %Z")"; date +%s > "$STEP_START"; '
             f'cd {ROOT} && timeout {to} bash -c "$STEP_CMD"; rc=$?; '
             f'echo "STEP END rc=$rc $(TZ=America/New_York date "+%F %T %Z")"; exit $rc')
    if s.get('self_lock'):
        argv = ['bash', '-c', inner]
    else:
        argv = ['flock', '-w', str(s.get('wait_s', 3600)), '-E', '75', LOCK, 'bash', '-c', inner]
    t_box = [None]; stop = threading.Event()
    with open(log, 'a') as lf:
        lf.write(f'QUEUED {now()} cmd: {s["cmd"]}\n'); lf.flush()
        p = subprocess.Popen(argv, stdout=lf, stderr=subprocess.STDOUT, env=env)
        th = threading.Thread(target=watchdog, args=(s | {'log': log}, p, t_box, stop), daemon=True); th.start()
        acquired = False
        while p.poll() is None:
            time.sleep(5)
            if not acquired and os.path.exists(env['STEP_START']):
                acquired = True; t_box[0] = time.time()
                update(s['id'], status='running', slot_acquired=now(), started=now())
        rc = p.returncode
        if not acquired and os.path.exists(env['STEP_START']):
            acquired = True; update(s['id'], slot_acquired=now(), started=now())
        stop.set()
    work = round((time.time() - t_box[0]) / 60, 1) if t_box[0] else None
    note = ''
    if rc == 75 and not acquired:
        note = 'slot wait timed out (exit 75); nothing ran'
    elif rc != 0:
        with open(log) as f: lines = f.readlines()
        hits = [l.strip() for l in lines if re.search(r'AssertionError|Error|Traceback|FAIL|INFRAME|assert', l)]
        note = ('failing: ' + ' || '.join(hits[-4:]))[:1200] if hits else 'rc %d; tail: %s' % (rc, ''.join(lines[-3:])[-400:])
    status = 'done' if rc == 0 else 'failed'
    update(s['id'], status=status, rc=rc, finished=now(), work_min=work, note=note)
    md(f'- {now()} {status.upper()} {s["id"]} rc={rc} work {work} min (est {s["est_min"]}). {note}')
    if work and work > 2 * s['est_min']:
        md(f'  - {s["id"]} took {work} min > 2x est {s["est_min"]}; see watchdog line above for the measured cause.')

def main():
    md(f'\n## Runner started {now()} (pid {os.getpid()})')
    idle_since = None; seen = len(load()['steps'])
    while True:
        q = load()
        s = pick(q)
        if s == 'again': continue
        if s:
            idle_since = None; run(s); continue
        n = len(q['steps'])
        if n != seen: seen = n; idle_since = None
        if any(x['status'] == 'pending' for x in q['steps']):
            # pending but blocked: only possible if an 'after'/dep is still running elsewhere; bounded idle applies
            pass
        idle_since = idle_since or time.time()
        if time.time() - idle_since > 600:
            md(f'## Runner stopped {now()}: no runnable step and no new step for 10 min'); return
        time.sleep(20)

if __name__ == '__main__':
    main()
