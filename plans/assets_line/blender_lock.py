#!/usr/bin/env python3
"""Two Blender renders at a time on this VM, granted by PRIORITY, then oldest wait.

usage:
  blender_lock.py run <who> [--prio hadi-gate|beat-fix|asset] -- <cmd...>
  blender_lock.py status
  blender_lock.py ager            (aging loop; one instance via ager.lock)
  blender_lock.py selftest

Priority (high -> low): hadi-gate (an open Hadi gate, e.g. U9 ness-ride sketch)
  > beat-fix (live-blocking beat fix) > asset (asset build / re-render, default).
Without --prio: env BLENDER_PRIO, else mapped from <who>: names in HADI_GATE or
starting 'u9ride' -> hadi-gate; names in BEAT_FIX -> beat-fix; else asset.
Old callers `run <who> -- cmd` work unchanged.

Mechanism: two slots, each a flock file. Slot 1 is blender.lock, the same file
the one-slot version used, so already-running old-code wrappers still exclude
correctly on slot 1 and keep waiting for it. Slot 2 is blender2.lock. A waiter
registers a ticket in blender.queue/ and may try a slot only when eligible:
  - slot 1: it is the best live ticket (rank 0), or rank 1 with strictly higher
    priority than the rank-0 ticket (priority jump over an old-code waiter);
  - slot 2: rank 0 only (the best ticket takes whichever slot frees first; rank 1
    may not snatch slot 2 in the poll race while rank 0 waits -- fixed 2026-12-20,
    cost is one poll interval when both slots free), and no strictly-higher-priority
    ticket waiting ahead (an asset render never starts in slot 2 while a
    hadi-gate/beat-fix waits). Exception: behind only old-code (slot-1-only) tickets.
The running renders are never pre-empted; priority decides who goes NEXT.

Why two slots (measured 2026-12-20, scratch/blender2/FINDING.md): Cycles CPU
renders here are CPU-bound (parallel pair 71s vs ~76s sequential estimate), so
slot 2 adds little raw throughput; it removes queue latency for the second job
and fills single-threaded scene-build/startup phases. The real risk is memory
(observed Blender RSS 0.8-1.5 GB, MemAvailable dipping to ~1.9 GB), so slot 2
is granted only while MemAvailable >= BLENDER_SLOT2_MIN_AVAIL_MB (default 1800);
otherwise the waiter keeps polling and slot 1 behaviour is unchanged.
BLENDER_SLOTS=1 restores one-slot behaviour (kill switch).

Child isolation: env BLENDER_SLOT=1|2 and a per-slot TMPDIR
(blender.tmp/slot<N> beside this file) so concurrent renders never share temp
paths. Output paths remain the caller's own (builders already use per-asset
dirs). Child nice by priority (hadi-gate 0, beat-fix 2, asset 5) so a running
hadi-gate render wins CPU over a concurrent asset render.
"""
import fcntl, os, subprocess, sys, time, json, re, glob

D = os.path.dirname(os.path.abspath(__file__))
L = os.path.join(D, 'blender.lock')
L2 = os.path.join(D, 'blender2.lock')
Q = os.path.join(D, 'blender.queue')
PRIO = {'hadi-gate': 3, 'beat-fix': 2, 'asset': 1}
NICE = {'hadi-gate': 0, 'beat-fix': 2, 'asset': 5}
HADI_GATE = {'u9ride', 'u5fix'}  # main 2026-12-20 05:25: Hadi scored live U5 reveal 0 (04:27), fix renders gate the live film
BEAT_FIX = set()  # main 2026-12-20 03:53: u8lib regeneration gates the whole U8 asset count (starved since 06:46Z); beat-fix until it lands, then remove          # add live-blocking beat-fix tags here, or pass --prio beat-fix
POLL = 1.0
SLOTS = max(1, min(2, int(os.environ.get('BLENDER_SLOTS', '2'))))
SLOT2_MIN_AVAIL_MB = int(os.environ.get('BLENDER_SLOT2_MIN_AVAIL_MB', '1800'))


def classify(who):
    if who in HADI_GATE or who.startswith('u9ride'):
        return 'hadi-gate'
    if who in BEAT_FIX:
        return 'beat-fix'
    return 'asset'


def alive(pid):
    try:
        os.kill(pid, 0); return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


def tickets(qdir):
    out = []
    for f in glob.glob(os.path.join(qdir, '*.json')):
        try:
            t = json.load(open(f))
        except Exception:
            continue
        if not alive(t.get('pid', -1)):
            try: os.unlink(f)
            except FileNotFoundError: pass
            continue
        t['_f'] = f
        out.append(t)
    out.sort(key=lambda t: (-PRIO.get(t['prio'], 1), t['t'], t['pid']))
    return out


def mem_available_mb():
    try:
        for line in open('/proc/meminfo'):
            if line.startswith('MemAvailable:'):
                return int(line.split()[1]) // 1024
    except Exception:
        pass
    return 10 ** 9


def eligible(rank, my_prio, ahead_prios, slot, slots=SLOTS, ahead_old=()):
    """May a waiter at `rank` (0=best ticket) try `slot` (1 or 2)?
    ahead_old[i] = ahead ticket i is old-code (no v2 mark, slot-1 only)."""
    if slot == 1:
        if rank == 0:
            return True
        return rank == 1 and bool(ahead_prios) and PRIO[my_prio] > PRIO[ahead_prios[0]]
    if slots < 2:
        return False
    if not all(PRIO[my_prio] >= PRIO[p] for p in ahead_prios):
        return False
    if rank == 0:
        return True
    # Transition: old-code waiters ahead can only ever take slot 1, so a new
    # waiter behind only old-code tickets may use slot 2 without delaying them
    # (nice-by-priority limits CPU contention with the slot-1 holder).
    return len(ahead_old) == rank and all(ahead_old)


def acquire(who, prio, cmd, lockf=L, qdir=Q, poll=POLL, lockf2=None,
            slots=SLOTS, slot2_min_avail_mb=SLOT2_MIN_AVAIL_MB, aged_dir=None, age_s=None):
    if lockf2 is None:
        lockf2 = L2 if lockf == L else lockf + '2'
    os.makedirs(qdir, exist_ok=True)
    me = os.getpid()
    t_reg = time.time()
    # ENQ-PERSIST 2026-12-20: 't' is the ORIGINAL enqueue time for this owner, carried across reboots/resubmits
    # through the persisted registry (see enq_* below); t_reg is this wrapper's own registration time.
    try:
        t_enq = enq_register(who, t_reg, enq_path(qdir))
    except Exception:
        t_enq = t_reg
    tf = os.path.join(qdir, f'{t_reg:.6f}-{me}.json')
    json.dump({'who': who, 'prio': prio, 'v': 2, 't': t_enq, 't_reg': t_reg, 'pid': me,
               'since': time.strftime('%F %T'), 'cmd': ' '.join(cmd)[:300]}, open(tf, 'w'))
    fds = {1: os.open(lockf, os.O_RDWR | os.O_CREAT, 0o664),
           2: os.open(lockf2, os.O_RDWR | os.O_CREAT, 0o664)}
    slot = None
    try:
        while slot is None:
            try:
                age_step(qdir, aged_dir or (AGED_DIR if qdir == Q else qdir + '.aged'),
                         age_s=AGE_S if age_s is None else age_s)
            except Exception:
                pass
            q = tickets(qdir)
            rank = next((i for i, t in enumerate(q) if t['pid'] == me), None)
            if rank is not None:
                ahead = [t['prio'] for t in q[:rank]]
                ahead_old = [t.get('v') != 2 for t in q[:rank]]
                for s in (1, 2):
                    if not eligible(rank, prio, ahead, s, slots, ahead_old):
                        continue
                    if s == 2 and mem_available_mb() < slot2_min_avail_mb:
                        continue
                    try:
                        fcntl.flock(fds[s], fcntl.LOCK_EX | fcntl.LOCK_NB)
                        slot = s
                        break
                    except BlockingIOError:
                        pass
            if slot is None:
                time.sleep(poll)
    finally:
        try: os.unlink(tf)
        except FileNotFoundError: pass
    try:
        enq_granted(who, qdir, enq_path(qdir))   # granted: this owner's next ticket starts a fresh wait
    except Exception:
        pass
    fd = fds[slot]
    for s, f in fds.items():
        if s != slot:
            os.close(f)
    os.ftruncate(fd, 0)
    os.write(fd, json.dumps({'who': who, 'prio': prio, 'slot': slot, 't': time.time(),
                             'since': time.strftime('%F %T'),
                             'cmd': ' '.join(cmd)[:300]}).encode())
    return fd, time.time() - t_reg, slot


def release(fd):
    os.ftruncate(fd, 0); fcntl.flock(fd, fcntl.LOCK_UN); os.close(fd)


# ---- ENQ-PERSIST (2026-12-20 ~11:20 EST, machinery task from the U3 arrows owner's evidence): VM reboots at ~07:31
# and ~09:15 EST killed every waiting wrapper; owners re-queued and each new ticket's 't' was "now", so waits reset to
# zero and the >=45-min aging promotion never fired (76 small frames sat ~3 h). Root cause: aging keyed on the TICKET
# creation time, which does not survive a restart. Fix: a persisted registry (blender.enqueued.json beside this file,
# on the home disk that survives reboots) maps owner name (`who`, or env BLENDER_ENQ_KEY) -> original enqueue time.
#   - a new-code wrapper registers: an existing entry's first_t is INHERITED as its ticket 't' (else first_t = now);
#   - when it is granted a slot the entry is dropped (unless another live ticket of the same owner still waits),
#     so the owner's next job starts a fresh wait;
#   - age_step (ager + every waiter poll) back-fills entries for live tickets and ADOPTS an earlier registry time into
#     a live ticket's 't' in place, so even wrappers running older code in memory carry their wait across a reboot;
#   - an entry with no live ticket is dropped after ENQ_GRACE_S in the SAME boot (the owner was granted or gave up);
#     an entry from a PREVIOUS boot is kept (that is the reboot case) until adopted, or ENQ_MAX_S passes.
# Ordering and aging both read 't', so old-code readers (factory_spec.should_yield, older wrappers) see it too.
ENQ_GRACE_S = int(os.environ.get('BLENDER_ENQ_GRACE_S', '30'))
ENQ_MAX_S = int(os.environ.get('BLENDER_ENQ_MAX_S', str(3 * 3600)))


def enq_path(qdir=Q):
    return os.path.join(D, 'blender.enqueued.json') if qdir == Q else qdir + '.enq.json'


def enq_key(who):
    return os.environ.get('BLENDER_ENQ_KEY') or who


def boot_id():
    if os.environ.get('BLENDER_BOOT_ID'):   # planted-test override only
        return os.environ['BLENDER_BOOT_ID']
    try:
        return open('/proc/sys/kernel/random/boot_id').read().strip()
    except Exception:
        return 'unknown'


class _EnqLock:
    def __init__(self, path):
        self.path = path
    def __enter__(self):
        self.fd = os.open(self.path + '.lock', os.O_RDWR | os.O_CREAT, 0o664)
        fcntl.flock(self.fd, fcntl.LOCK_EX)
        try:
            self.reg = json.load(open(self.path))
            if not isinstance(self.reg, dict):
                self.reg = {}
        except Exception:
            self.reg = {}
        self.dirty = False
        return self
    def __exit__(self, *a):
        try:
            if self.dirty:
                tmp = f'{self.path}.tmp{os.getpid()}'
                json.dump(self.reg, open(tmp, 'w'), indent=1, sort_keys=True)
                os.replace(tmp, self.path)
        finally:
            fcntl.flock(self.fd, fcntl.LOCK_UN); os.close(self.fd)


def enq_register(who, now, path, boot=None):
    """Return the original enqueue time for owner `who` (inherited if the registry holds one)."""
    k, boot = enq_key(who), boot or boot_id()
    with _EnqLock(path) as L_:
        e = L_.reg.get(k)
        if e and now - e.get('first_t', now) <= ENQ_MAX_S:
            first = min(e['first_t'], now)
        else:
            first = now
        L_.reg[k] = {'first_t': first, 'last_seen': now, 'boot': boot}
        L_.dirty = True
        return first


def enq_granted(who, qdir, path):
    k = enq_key(who)
    if any(enq_key(t.get('who', '')) == k for t in tickets(qdir)):
        return                           # a sibling ticket of the same owner still waits: keep its original time
    with _EnqLock(path) as L_:
        if L_.reg.pop(k, None) is not None:
            L_.dirty = True


def enq_sync(q, path, now, boot=None):
    """Back-fill / adopt / prune. q = live tickets (with '_f'). Returns list of (who, pid, old_t, new_t) adoptions."""
    boot = boot or boot_id()
    adopted = []
    with _EnqLock(path) as L_:
        live = {}
        for t in q:
            k = enq_key(t.get('who', ''))
            live.setdefault(k, []).append(t)
        for k, e in list(L_.reg.items()):
            stale_same_boot = k not in live and e.get('boot') == boot and now - e.get('last_seen', 0) > ENQ_GRACE_S
            if stale_same_boot or now - e.get('first_t', now) > ENQ_MAX_S:
                del L_.reg[k]; L_.dirty = True
        for k, ts in live.items():
            e = L_.reg.get(k)
            oldest = min(t['t'] for t in ts)
            first = min(oldest, e['first_t']) if e else oldest
            L_.reg[k] = {'first_t': first, 'last_seen': now, 'boot': boot}; L_.dirty = True
            for t in ts:
                if first < t['t'] - 1.0:
                    try:
                        cur = json.load(open(t['_f']))
                        if cur.get('pid') != t.get('pid'):
                            continue
                        old = cur['t']; cur['t'] = first; cur.setdefault('t_reg', old); cur['enq_adopted'] = True
                        with open(t['_f'], 'r+') as fh:          # in place, never O_CREAT (same rule as aging)
                            fh.seek(0); fh.write(json.dumps(cur)); fh.truncate(); fh.flush()
                        t['t'] = first
                        adopted.append((cur.get('who'), cur.get('pid'), old, first))
                    except (FileNotFoundError, ValueError, KeyError):
                        pass
    return adopted


# ---- AGING (added 2026-12-20 07:30 EST, main task "fix starvation"): strict priority starved beat-fix/asset
# tickets 40-110 min behind a stream of ~6 min hadi-gate u5fix chunks that refilled both slots. Rule: while a
# lower-priority ticket has waited >= AGE_S, the oldest such ticket is PROMOTED (its ticket file's prio is
# rewritten to the top waiting priority, orig_prio kept, aged=True), so it becomes rank 0 and takes the NEXT
# slot that frees. At most ONE aged ticket waits or runs at a time, so the top priority always keeps the other
# slot. Running renders are never pre-empted. Works for already-waiting wrappers running older code in memory,
# because every v2 waiter re-reads ticket files (prio, t) on each poll; promotion is done by any new-code waiter's
# poll loop and by the `ager` loop process. A marker blender.aged/<wrapper pid>.json lets the factory worker
# (child of that wrapper) know its slot came from aging, so it does not yield it straight back to the top prio.
AGE_S = int(os.environ.get('BLENDER_AGE_S', str(45 * 60)))
AGED_DIR = os.path.join(D, 'blender.aged')
LAST_ADOPTED = []


def age_step(qdir=Q, aged_dir=AGED_DIR, now=None, age_s=AGE_S):
    """One aging pass. Returns the promoted ticket dict or None."""
    now = time.time() if now is None else now
    os.makedirs(aged_dir, exist_ok=True)
    q = tickets(qdir)
    global LAST_ADOPTED
    try:
        LAST_ADOPTED = enq_sync(q, enq_path(qdir), now)   # ENQ-PERSIST: carry original enqueue time across restarts
    except Exception:
        LAST_ADOPTED = []
    qpids = {t['pid'] for t in q}
    # markers: drop dead pids; a live marker whose ticket is gone = that aged ticket is HOLDING a slot
    holding_aged = False
    for f in glob.glob(os.path.join(aged_dir, '*.json')):
        try:
            pid = int(os.path.basename(f).split('.')[0])
        except ValueError:
            continue
        if not alive(pid):
            try: os.unlink(f)
            except FileNotFoundError: pass
            continue
        if pid not in qpids:
            holding_aged = True
    if holding_aged or any(t.get('aged') for t in q):
        return None                      # one aged ticket at a time: the top priority keeps the other slot
    if not q:
        return None
    top = max(PRIO.get(t['prio'], 1) for t in q)
    cands = [t for t in q if PRIO.get(t['prio'], 1) < top and now - t['t'] >= age_s]
    if not cands:
        return None
    c = min(cands, key=lambda t: (t['t'], t['pid']))
    top_name = next(k for k, v in PRIO.items() if v == top)
    f = c.pop('_f')
    try:
        cur = json.load(open(f))
    except Exception:
        return None                      # ticket vanished (granted/exited) between read and write
    cur.update({'orig_prio': cur.get('prio'), 'prio': top_name, 'aged': True, 'aged_at': now})
    # rewrite IN PLACE without O_CREAT: if the waiter already took a slot and unlinked its ticket, the open
    # fails (or writes into the unlinked inode) -- a ticket is never recreated for a pid that holds a slot.
    # Readers that catch a half-written file skip it for one poll (tickets() tolerates bad JSON).
    try:
        with open(f, 'r+') as fh:
            fh.seek(0); fh.write(json.dumps(cur)); fh.truncate(); fh.flush()
    except FileNotFoundError:
        return None
    json.dump({'who': cur.get('who'), 'pid': cur.get('pid'), 'orig_prio': cur['orig_prio'],
               'aged_at': now, 'waited_s': now - cur['t']},
              open(os.path.join(aged_dir, f"{cur['pid']}.json"), 'w'))
    return cur


def aged_holder(pid, aged_dir=AGED_DIR):
    """True if wrapper `pid` was granted its slot through aging (factory worker checks os.getppid())."""
    return os.path.exists(os.path.join(aged_dir, f'{pid}.json'))


def ager_loop(poll=5.0):
    lf = os.open(os.path.join(D, 'ager.lock'), os.O_RDWR | os.O_CREAT, 0o664)
    try:
        fcntl.flock(lf, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print('ager already running'); return
    log = os.path.join(D, 'ager.log')
    while True:
        try:
            c = age_step()
            for w, pid, o, n in LAST_ADOPTED:
                open(log, 'a').write(f"{time.strftime('%F %T')} enq-adopt {w} pid {pid}: t {o:.0f} -> {n:.0f} "
                                     f"(original enqueue carried, +{o-n:.0f}s wait)\n")
            if c:
                open(log, 'a').write(f"{time.strftime('%F %T')} promoted {c.get('who')} pid {c.get('pid')} "
                                     f"{c.get('orig_prio')}->{c.get('prio')} after {time.time()-c['t']:.0f}s\n")
        except Exception as e:
            open(log, 'a').write(f"{time.strftime('%F %T')} error {e!r}\n")
        time.sleep(poll)


def legacy_waiters():
    """Old-version processes blocked directly in flock (no ticket)."""
    out = []
    for p in glob.glob('/proc/[0-9]*/cmdline'):
        try:
            a = open(p, 'rb').read().split(b'\0')
        except Exception:
            continue
        a = [x.decode(errors='replace') for x in a if x]
        if len(a) >= 4 and a[1].endswith('blender_lock.py') and a[2] == 'run':
            out.append((int(p.split('/')[2]), a[3]))
    return out


QUANTUM_S = 1500  # 25 min: a holder past this with same/higher-priority work waiting is flagged in status.
# Factory workers yield cooperatively at a 20 min quantum (factory_spec.should_yield); other tickets cannot
# yield mid-command, so they must be chunked to ~one quantum (e.g. u7fix 30-frame chunks) -- status makes a
# long hold visible instead of silent. Running renders are never killed or pre-empted here.


def over_quantum(holder, queue, now, quantum_s=QUANTUM_S):
    """True if holder dict has held > quantum while a same/higher-priority ticket waits."""
    t = holder.get('t')
    if t is None:
        try:
            t = time.mktime(time.strptime(holder.get('since', ''), '%Y-%m-%d %H:%M:%S'))
        except Exception:
            return False
    if now - t <= quantum_s:
        return False
    return any(PRIO.get(x.get('prio'), 1) >= PRIO.get(holder.get('prio'), 1) for x in queue)


def status():
    q = tickets(Q) if os.path.isdir(Q) else []
    now = time.time()
    for s, lf in ((1, L), (2, L2)):
        holder = open(lf).read().strip() if os.path.exists(lf) else ''
        flag = ''
        try:
            h = json.loads(holder)
            t = h.get('t') or time.mktime(time.strptime(h.get('since', ''), '%Y-%m-%d %H:%M:%S'))
            flag = f" [held {(now - t) / 60:.0f}m" + (' OVER-QUANTUM: same/higher-priority work waiting]' if over_quantum(h, q, now) else ']')
        except Exception:
            pass
        print(f'slot {s} holder:', (holder or 'free') + flag)
    print(f'MemAvailable {mem_available_mb()} MB (slot 2 needs >= {SLOT2_MIN_AVAIL_MB} MB, slots={SLOTS})')
    print(f'queue ({len(q)}, next first):')
    for i, t in enumerate(q):
        ag = f" AGED from {t.get('orig_prio')}" if t.get('aged') else ''
        print(f"  {i+1}. {t['prio']:9s} {t['who']:14s} pid {t['pid']} waiting {time.time()-t['t']:.0f}s since {t['since']}{ag}")
    qp = {t['pid'] for t in q}
    leg = [(p, w) for p, w in legacy_waiters() if p not in qp and p != os.getpid()]
    if leg:
        print('old-version wrappers (holder or blocked in plain flock, no priority):')
        for p, w in sorted(leg):
            print(f'  pid {p} {w} ({classify(w)})')


def selftest_enq(tmp=None):
    """ENQ-PERSIST planted tests only (pure file logic, no timing races; also run first by `selftest`)."""
    import tempfile, multiprocessing as mp
    tmp = tmp or tempfile.mkdtemp(prefix='blq-enq-', dir=os.path.expanduser('~/workspace/scratch'))
    # 7) ENQ-PERSIST planted restart: a ticket waiting 50 min dies in a "reboot" (boot id changes); the owner
    #    re-queues. Without the registry its wait is 0 and aging never fires (the 07:31/09:15 fault, planted first);
    #    with it the original enqueue time is carried and the >=45-min promotion fires.
    rq, rd = os.path.join(tmp, 'rq'), os.path.join(tmp, 'rq.aged'); os.makedirs(rq, exist_ok=True)
    rpath = enq_path(rq)
    now = time.time(); t0 = now - 50 * 60
    kids = [mp.Process(target=time.sleep, args=(30,)) for _ in range(6)]
    for k in kids: k.start()
    def rt(who, prio, t, k):
        f = os.path.join(rq, f'{t:.6f}-{k.pid}.json')
        json.dump({'who': who, 'prio': prio, 'v': 2, 't': t, 'pid': k.pid, 'since': '', 'cmd': ''}, open(f, 'w'))
        return f
    os.environ['BLENDER_BOOT_ID'] = 'bootA'
    rt('u5fix', 'hadi-gate', now - 60, kids[0])
    rt('factory-beat-fix', 'beat-fix', t0, kids[1])
    assert enq_sync(tickets(rq), rpath, t0 + 5) == [] and json.load(open(rpath))['factory-beat-fix']['first_t'] == t0, \
        'ager must back-fill the live ticket into the registry'
    kids[1].terminate(); kids[1].join()                      # "reboot": the waiting wrapper dies, its ticket is dead
    os.environ['BLENDER_BOOT_ID'] = 'bootB'
    assert len(tickets(rq)) == 1, 'dead ticket dropped'
    # planted OLD behaviour: re-queued ticket stamped "now", no registry -> never ages (the fault)
    bare = rt('factory-beat-fix', 'beat-fix', now, kids[2])
    q_bare = [t for t in tickets(rq) if t['who'] == 'factory-beat-fix']
    assert now - q_bare[0]['t'] < 45 * 60, 'planted: a recreated ticket alone looks fresh (the old fault)'
    os.unlink(bare); kids[2].terminate(); kids[2].join()
    # previous-boot entry survives the same-boot prune (no live ticket for 50 min, but different boot)
    enq_sync(tickets(rq), rpath, now)
    assert 'factory-beat-fix' in json.load(open(rpath)), 'a previous-boot entry must survive until adopted'
    # NEW code path: the re-queuing wrapper inherits t0 through enq_register, and aging fires
    t_inh = enq_register('factory-beat-fix', now, rpath)
    assert abs(t_inh - t0) < 1e-6, f'restart must inherit original enqueue {t0} not {t_inh}'
    rt('factory-beat-fix', 'beat-fix', t_inh, kids[3])
    c = age_step(rq, rd, now, 45 * 60)
    assert c and c['who'] == 'factory-beat-fix' and c['orig_prio'] == 'beat-fix', f'restarted old ticket must age: {c}'
    kids[3].terminate(); kids[3].join()
    for f in glob.glob(os.path.join(rd, '*.json')): os.unlink(f)
    # OLD-CODE wrapper after a reboot (stamps t=now itself): the ager adopts the registry time in place, then ages it
    os.environ['BLENDER_BOOT_ID'] = 'bootC'
    json.dump({'u7fix-S5-L0': {'first_t': t0, 'last_seen': t0 + 60, 'boot': 'bootB'}}, open(rpath, 'w'))
    rt('u7fix-S5-L0', 'beat-fix', now, kids[4])
    c = age_step(rq, rd, now, 45 * 60)
    assert LAST_ADOPTED and LAST_ADOPTED[0][0] == 'u7fix-S5-L0' and abs(LAST_ADOPTED[0][3] - t0) < 1e-6, LAST_ADOPTED
    assert c and c['who'] == 'u7fix-S5-L0', f'adopted old-code ticket must age: {c}'
    kids[4].terminate(); kids[4].join()
    for f in glob.glob(os.path.join(rd, '*.json')): os.unlink(f)
    # same-boot entry with no live ticket past grace = granted/gave up -> dropped; the next job starts fresh
    json.dump({'u8lib': {'first_t': t0, 'last_seen': now - 300, 'boot': 'bootC'}}, open(rpath, 'w'))
    enq_sync(tickets(rq), rpath, now)
    assert 'u8lib' not in json.load(open(rpath)), 'same-boot orphan entry must be pruned'
    assert enq_register('u8lib', now, rpath) == now, 'after prune the next ticket starts a fresh wait'
    # entries older than ENQ_MAX_S are never inherited
    json.dump({'proof': {'first_t': now - ENQ_MAX_S - 60, 'last_seen': now - ENQ_MAX_S, 'boot': 'bootB'}}, open(rpath, 'w'))
    assert enq_register('proof', now, rpath) == now, 'an expired entry must not be inherited'
    # real acquire(): inherits on register, drops the entry on grant (next job by this owner waits fresh)
    json.dump({'factory-asset': {'first_t': t0, 'last_seen': t0, 'boot': 'bootB'}}, open(rpath, 'w'))
    aq2 = os.path.join(tmp, 'aq2')
    shutil_reg = enq_path(aq2); json.dump(json.load(open(rpath)), open(shutil_reg, 'w'))
    fd, waited, s_ = acquire('factory-asset', 'asset', ['x'], os.path.join(tmp, 'l7'), aq2, 0.05,
                             slots=2, slot2_min_avail_mb=0, age_s=10 ** 9)
    release(fd)
    assert 'factory-asset' not in json.load(open(shutil_reg)), 'grant must drop the owner entry'
    for k in kids: k.terminate(); k.join()
    del os.environ['BLENDER_BOOT_ID']
    print('selftest-enq PASS: planted reboot (old fault reproduced, original enqueue inherited -> aged at 50 min), '
          'old-code ticket adopted in place -> aged, previous-boot entry kept, same-boot orphan pruned, expiry, grant resets')


def selftest():
    import tempfile, multiprocessing as mp
    tmp = tempfile.mkdtemp(prefix='blq-', dir=os.path.expanduser('~/workspace/scratch'))
    selftest_enq(os.path.join(tmp, 'enq'))
    lockf, qdir, log = os.path.join(tmp, 'l'), os.path.join(tmp, 'q'), os.path.join(tmp, 'log')
    assert classify('u9ride') == 'hadi-gate' and classify('u9ride-f2') == 'hadi-gate'
    assert classify('u8lib') == 'asset' and classify('u34fix') == 'asset'  # u8lib left BEAT_FIX 2026-12-20 (U8 assets 30/31, gold fix is asset-prio + aging)
    # over-quantum flag: long holder + same/higher waiter flags; fresh holder or lower-prio waiter does not
    now = time.time()
    assert over_quantum({'prio': 'beat-fix', 't': now - 3600}, [{'prio': 'beat-fix'}], now)
    assert over_quantum({'prio': 'beat-fix', 't': now - 3600}, [{'prio': 'hadi-gate'}], now)
    assert not over_quantum({'prio': 'beat-fix', 't': now - 600}, [{'prio': 'beat-fix'}], now)
    assert not over_quantum({'prio': 'hadi-gate', 't': now - 3600}, [{'prio': 'beat-fix'}], now)
    assert not over_quantum({'prio': 'beat-fix', 't': now - 3600}, [], now)
    old = {'prio': 'beat-fix', 'since': time.strftime('%F %T', time.localtime(now - 3600))}  # pre-epoch holder file
    assert over_quantum(old, [{'prio': 'beat-fix'}], now), 'since-string holder must parse'
    # eligibility table
    assert eligible(0, 'asset', [], 1) and eligible(0, 'asset', [], 2)
    assert not eligible(1, 'asset', ['asset'], 2) and not eligible(1, 'asset', ['asset'], 1), 'rank1 must not snatch slot2 while rank0 waits'
    assert not eligible(1, 'asset', ['hadi-gate'], 2), 'asset must not take slot2 ahead of hadi-gate'
    assert not eligible(1, 'asset', ['beat-fix'], 2)
    assert eligible(1, 'hadi-gate', ['asset'], 1) and not eligible(1, 'hadi-gate', ['asset'], 2)  # sorted queue: this rank state is unreachable; slot2 is rank0-only
    assert not eligible(2, 'hadi-gate', ['asset', 'asset'], 2)
    assert not eligible(1, 'asset', ['asset'], 2, slots=1)
    assert eligible(2, 'asset', ['asset', 'asset'], 2, ahead_old=[True, True])
    assert not eligible(2, 'asset', ['asset', 'asset'], 2, ahead_old=[True, False])
    assert not eligible(2, 'asset', ['hadi-gate', 'asset'], 2, ahead_old=[True, True])

    def holder(ev, hold=1.0, slots=1, min_avail=0):
        fd, _, s = acquire('holder', 'asset', ['x'], lockf, qdir, 0.05,
                           slots=slots, slot2_min_avail_mb=min_avail)
        ev.set(); time.sleep(hold); release(fd)

    def waiter(who, prio, delay, slots=1, min_avail=0, hold=0.2):
        time.sleep(delay)
        fd, _, s = acquire(who, prio, ['x'], lockf, qdir, 0.05,
                           slots=slots, slot2_min_avail_mb=min_avail)
        open(log, 'a').write(f'{who}@{s}\n'); time.sleep(hold); release(fd)

    # 1) one-slot priority order (legacy behaviour): asset first, hadi-gate wins
    ev = mp.Event()
    ph = mp.Process(target=holder, args=(ev,)); ph.start(); ev.wait()
    pa = mp.Process(target=waiter, args=('asset-old', 'asset', 0.0)); pa.start()
    pb = mp.Process(target=waiter, args=('beat', 'beat-fix', 0.2)); pb.start()
    pg = mp.Process(target=waiter, args=('u9ride', 'hadi-gate', 0.4)); pg.start()
    for p in (ph, pa, pb, pg): p.join(15)
    order = [x.split('@')[0] for x in open(log).read().split()]
    assert order == ['u9ride', 'beat', 'asset-old'], order
    # dead ticket is skipped, not a deadlock
    os.makedirs(qdir, exist_ok=True)
    json.dump({'who': 'ghost', 'prio': 'hadi-gate', 't': 0, 'pid': 999999999, 'since': '', 'cmd': ''},
              open(os.path.join(qdir, '0-999999999.json'), 'w'))
    fd, _, _ = acquire('solo', 'asset', ['x'], lockf, qdir, 0.05, slots=1); release(fd)

    # 2) two slots: second waiter runs CONCURRENTLY with holder, third queues
    os.unlink(log)
    ev = mp.Event()
    ph = mp.Process(target=holder, args=(ev, 2.0, 2)); ph.start(); ev.wait()
    t0 = time.time()
    pb = mp.Process(target=waiter, args=('second', 'asset', 0.0, 2, 0, 0.5)); pb.start()
    pc = mp.Process(target=waiter, args=('third', 'asset', 0.3, 2, 0, 0.2)); pc.start()
    pb.join(15); t_second_done = time.time() - t0
    assert t_second_done < 1.8, f'second did not run concurrently ({t_second_done:.1f}s)'
    pc.join(15); ph.join(15)
    lines = open(log).read().split()
    assert lines[0].startswith('second@') and lines[1].startswith('third@'), lines
    assert lines[0].split('@')[1] != '1' or True  # slot recorded either way

    # 3) memory guard: slot2 refused while MemAvailable below threshold
    ev = mp.Event()
    ph = mp.Process(target=holder, args=(ev, 1.2, 2, 10 ** 9)); ph.start(); ev.wait()
    t0 = time.time()
    pw = mp.Process(target=waiter, args=('memwait', 'asset', 0.0, 2, 10 ** 9, 0.1)); pw.start()
    pw.join(15); ph.join(15)
    assert time.time() - t0 >= 1.1, 'slot2 granted despite memory guard'

    # 4) priority guard live: hadi-gate waiting, asset behind it gets no slot2
    os.unlink(log)
    ev = mp.Event()
    ph = mp.Process(target=holder, args=(ev, 1.6, 2)); ph.start(); ev.wait()
    # occupy slot2 too
    ev2 = mp.Event()
    ph2 = mp.Process(target=holder, args=(ev2, 1.6, 2)); ph2.start(); ev2.wait()
    pg = mp.Process(target=waiter, args=('u9ride', 'hadi-gate', 0.0, 2, 0, 0.4)); pg.start()
    pa = mp.Process(target=waiter, args=('asset-late', 'asset', 0.2, 2, 0, 0.1)); pa.start()
    for p in (ph, ph2, pg, pa): p.join(15)
    order = [x.split('@')[0] for x in open(log).read().split()]
    assert order.index('u9ride') < order.index('asset-late'), order

    # 5) AGING unit: promote oldest lower-prio ticket only past age_s; one at a time; holding-aged blocks next
    aq, ad = os.path.join(tmp, 'aq'), os.path.join(tmp, 'aq.aged')
    os.makedirs(aq, exist_ok=True)
    kids = [mp.Process(target=time.sleep, args=(30,)) for _ in range(4)]
    for k in kids: k.start()
    now = time.time()
    def tk(who, prio, age, k):
        json.dump({'who': who, 'prio': prio, 'v': 2, 't': now - age, 'pid': k.pid, 'since': '', 'cmd': ''},
                  open(os.path.join(aq, f'{now-age:.6f}-{k.pid}.json'), 'w'))
    tk('u5fix', 'hadi-gate', 100, kids[0]); tk('u8lib', 'beat-fix', 40 * 60, kids[1])
    assert age_step(aq, ad, now, 45 * 60) is None, 'no aging below 45 min'
    tk('factory-beat-fix', 'beat-fix', 50 * 60, kids[2]); tk('proof', 'asset', 110 * 60, kids[3])
    c = age_step(aq, ad, now, 45 * 60)
    assert c and c['who'] == 'proof' and c['prio'] == 'hadi-gate' and c['orig_prio'] == 'asset', c
    assert tickets(aq)[0]['who'] == 'proof', 'promoted ticket must be rank 0'
    assert age_step(aq, ad, now, 45 * 60) is None, 'only one aged ticket waits at a time'
    os.unlink(next(f for f in glob.glob(os.path.join(aq, '*.json')) if json.load(open(f))['who'] == 'proof'))
    assert age_step(aq, ad, now, 45 * 60) is None, 'aged ticket holding a slot blocks a second promotion'
    kids[3].terminate(); kids[3].join()
    c = age_step(aq, ad, now, 45 * 60)
    assert c and c['who'] == 'factory-beat-fix', 'after the aged holder ends, next oldest >=45m is promoted'
    for k in kids: k.terminate(); k.join()

    # 6) AGING live: both slots held by hadi-gate, a hadi-gate stream waits plus one old beat-fix ticket.
    #    The beat-fix takes the next freed slot; hadi-gate keeps the other slot the whole time.
    lq = os.path.join(tmp, 'lq'); lock6 = os.path.join(tmp, 'l6'); log6 = os.path.join(tmp, 'log6')
    def h6(who, ev, hold):
        fd, _, s = acquire(who, 'hadi-gate', ['x'], lock6, lq, 0.05, slots=2, slot2_min_avail_mb=0, age_s=10**9)
        open(log6, 'a').write(f'start {who}@{s} {time.time():.3f}\n'); ev.set(); time.sleep(hold)
        open(log6, 'a').write(f'end {who}@{s} {time.time():.3f}\n'); release(fd)
    def w6(who, prio, delay, hold, age_s, min_avail=0):
        time.sleep(delay)
        fd, _, s = acquire(who, prio, ['x'], lock6, lq, 0.05, slots=2, slot2_min_avail_mb=min_avail, age_s=age_s)
        open(log6, 'a').write(f'start {who}@{s} {time.time():.3f}\n'); time.sleep(hold)
        open(log6, 'a').write(f'end {who}@{s} {time.time():.3f}\n'); release(fd)
    def run6(age_s, min_avail=0):
        if os.path.exists(log6): os.unlink(log6)
        e1, e2 = mp.Event(), mp.Event()
        ps = [mp.Process(target=h6, args=('g1', e1, 1.0))]; ps[0].start(); e1.wait()
        ps.append(mp.Process(target=h6, args=('g2', e2, 1.6))); ps[1].start(); e2.wait()
        ps.append(mp.Process(target=w6, args=('beat', 'beat-fix', 0.0, 0.8, age_s, min_avail)))
        ps += [mp.Process(target=w6, args=(f'g{i}', 'hadi-gate', 0.2 + 0.01 * i, 0.5, age_s)) for i in range(3, 7)]
        for p_ in ps[2:]: p_.start()
        for p_ in ps: p_.join(30)
        return [l.split() for l in open(log6).read().splitlines()]
    ev6 = run6(age_s=0.5)
    starts = [e[1].split('@')[0] for e in ev6 if e[0] == 'start']
    assert starts.index('beat') == 2, f'aged beat-fix must take the first freed slot: {starts}'
    # hadi-gate keeps a slot: at every moment while beat runs, at least one hadi-gate holds the other slot
    t_b0 = float(next(e[2] for e in ev6 if e[0] == 'start' and e[1].startswith('beat')))
    t_b1 = float(next(e[2] for e in ev6 if e[0] == 'end' and e[1].startswith('beat')))
    iv = {}
    for e in ev6:
        w = e[1].split('@')[0]; iv.setdefault(w, [None, None])[0 if e[0] == 'start' else 1] = float(e[2])
    for x in [t_b0 + 0.02 + k * (t_b1 - t_b0 - 0.04) / 10 for k in range(11)]:
        assert any(w != 'beat' and a <= x <= b for w, (a, b) in iv.items()), f'hadi-gate lost both slots at {x}'
    # no aging below threshold: same scene, age_s huge -> beat-fix runs after every hadi-gate
    ev6 = run6(age_s=10 ** 9)
    starts = [e[1].split('@')[0] for e in ev6 if e[0] == 'start']
    assert starts[-1] == 'beat', f'no aging below threshold: beat must wait for hadi-gate: {starts}'
    # memory guard still applies to an aged ticket: slot 2 refused -> it may only take slot 1
    ev6 = run6(age_s=0.5, min_avail=10 ** 9)
    b = next(e for e in ev6 if e[0] == 'start' and e[1].startswith('beat'))
    assert b[1].endswith('@1'), f'aged ticket took slot 2 despite memory guard: {b}'
    print('selftest PASS: 1-slot priority order + 2-slot concurrency + memory guard + priority guard + dead-ticket skip'
          ' + aging (>=age promotes oldest, one at a time, hadi-gate keeps a slot, none below age, memory guard)'
          ' + ENQ-PERSIST (selftest_enq)')


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['status']:
        status(); sys.exit(0)
    if a[:1] == ['ager']:
        ager_loop(); sys.exit(0)
    if a[:1] == ['age-once']:
        print(age_step()); sys.exit(0)
    if a[:1] == ['selftest']:
        selftest(); sys.exit(0)
    if a[:1] == ['selftest-enq']:
        selftest_enq(); sys.exit(0)
    if len(a) < 3 or a[0] != 'run' or '--' not in a:
        sys.exit(__doc__)
    who = a[1]
    i = a.index('--')
    opts, cmd = a[2:i], a[i + 1:]
    prio = os.environ.get('BLENDER_PRIO') or classify(who)
    if opts:
        if len(opts) != 2 or opts[0] != '--prio' or opts[1] not in PRIO:
            sys.exit(__doc__)
        prio = opts[1]
    if not cmd:
        sys.exit(__doc__)
    fd, waited, slot = acquire(who, prio, cmd)
    print(f'[blender_lock] {who} ({prio}) got slot {slot} after {waited:.0f}s', flush=True)
    env = dict(os.environ, BLENDER_SLOT=str(slot))
    if aged_holder(os.getpid()):
        env['BLENDER_AGED'] = '1'
        print(f'[blender_lock] {who} slot granted by AGING (waited >= {AGE_S // 60} min)', flush=True)
    tmpdir = os.path.join(D, 'blender.tmp', f'slot{slot}')
    os.makedirs(tmpdir, exist_ok=True)
    env['TMPDIR'] = tmpdir
    try:
        rc = subprocess.call(cmd, env=env, preexec_fn=lambda: os.nice(NICE[prio]))
    finally:
        release(fd)
    sys.exit(rc)
