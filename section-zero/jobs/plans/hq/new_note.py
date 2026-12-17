#!/usr/bin/env python3
"""Atomic create-only inbox note allocator (gate for r-number collisions seen 3x on 2026-12-15:
r-775/r-780, r-782, r-784/r-785 overwritten by a parallel stream writing the same number).
Usage: new_note.py <inbox_dir> <prefix r|n> <body_file> [--wake <run-id>]  -> prints the path it created.
Takes the next number above every existing note (local dir + optional mirror listing) and
creates it with O_EXCL; on collision it retries the next number, so no stream can overwrite another.
--wake: one note per wake (Hadi 2026-12-15 14:39: structural fix, not a reminder). The wake lock
(.wake/<prefix>-<run-id>) stores the body hash and the allocated note name BEFORE the note file is
created, so a retry after a crash/timeout is idempotent: same wake + identical body prints the same
path and exits 0 (creating the recorded note first if the crash came before it landed); same wake +
different body exits 4. Legacy empty wake locks (pre-hash) still refuse with exit 4.
--selftest runs planted cases."""
import datetime, fcntl, hashlib, json, os, re, sys, tempfile
def wake_key(wake, today=None):
    """Date-scope an undated HHMM wake id (A-296): tldr-0512 on two days is two
    wakes, not one. Already-dated ids pass through unchanged."""
    if re.fullmatch(r'[a-z]+-\d{4}', wake):
        day = today if isinstance(today, str) else (today or datetime.date.today()).strftime('%Y%m%d')
        return f'{day}-{wake}'
    return wake
def nxt(d, p):
    mx = 0
    names = list(os.listdir(d))
    ad = os.path.join(d, '_alloc')   # reserve locks count as taken ids (n-2028 mirror, wake0207)
    if os.path.isdir(ad): names += os.listdir(ad)
    for f in names:
        # any prefix counts: batch_gate refuses r-N colliding with n-N in the
        # same inbox (r-1587 vs Dec-14 n-1587 in inbox_ravi, sprint 0331)
        m = re.match(r'^[rn]-(\d+)', f)
        if m: mx = max(mx, int(m.group(1)))
    return mx + 1
def rendered(p, n, body):
    return re.sub(rf'^# {p}-(\d+|NEXT)', f'# {p}-{n}', body, count=1, flags=re.M)
def create_at(d, p, n, body):
    """O_EXCL-create note n; return path, or None if that number is already taken."""
    # alloc lock first (mirror of inbox_alloc --lock-out, n-2028): pure
    # function of prefix+id, O_EXCL, lands in same commit as the note;
    # two streams allocating one id from one head collide on this path.
    ad = os.path.join(d, '_alloc'); os.makedirs(ad, exist_ok=True)
    try:
        lfd = os.open(os.path.join(ad, f'{p}-{n}.lock'), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o660)
        with os.fdopen(lfd, 'w') as fh: fh.write(f'{p}-{n}\n')
    except FileExistsError: return None
    path = os.path.join(d, f'{p}-{n}.md')
    try: fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o660)
    except FileExistsError: return None
    with os.fdopen(fd, 'w') as fh: fh.write(rendered(p, n, body))
    return path
def create(d, p, body):
    n = nxt(d, p)
    for _ in range(50):
        path = create_at(d, p, n, body)
        if path: return path
        n += 1
    raise SystemExit('new_note: 50 collisions, refusing')
def _write_lock(lock, info):
    tmp = f'{lock}.tmp{os.getpid()}'
    with open(tmp, 'w') as fh: fh.write(json.dumps(info) + '\n')
    os.replace(tmp, lock)
def wake_create(d, p, body, wake):
    """One note per wake, idempotent on identical-body retry. Exit 4 on a different second body."""
    h = hashlib.sha256(body.encode()).hexdigest()
    wd = os.path.join(d, '.wake'); os.makedirs(wd, exist_ok=True)
    lock = os.path.join(wd, f'{p}-{wake_key(wake)}')
    # flock serializes same-wake callers; a crash releases it, so a retry never waits on a dead holder
    with open(lock + '.mutex', 'a+') as mtx:
        fcntl.flock(mtx, fcntl.LOCK_EX)
        info = None
        if os.path.exists(lock):
            try: info = json.loads(open(lock).read())
            except Exception: info = {}
            if info.get('hash') != h:
                sys.stderr.write(f'new_note: wake {wake} already wrote its one note'
                                 f' ({info.get("note") or "legacy lock, no body hash"});'
                                 ' a different body is refused — add to that note instead\n')
                raise SystemExit(4)
            note = info.get('note')
            if note:
                n = int(re.match(rf'^{p}-(\d+)\.md$', note).group(1))
                path = os.path.join(d, note)
                if os.path.exists(path) and open(path).read() == rendered(p, n, body):
                    return path                      # retry of a landed note: same path, exit 0
                if not os.path.exists(path) and create_at(d, p, n, body):
                    return path                      # crash after allocation, before the file landed
                # recorded number was taken by other content: fall through and allocate a fresh one
        else:
            fd = os.open(lock, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o660)
            with os.fdopen(fd, 'w') as fh: fh.write(json.dumps({'hash': h, 'note': None}) + '\n')
        n = nxt(d, p)
        for _ in range(50):
            _write_lock(lock, {'hash': h, 'note': f'{p}-{n}.md'})   # record BEFORE creating the file
            path = create_at(d, p, n, body)
            if path: return path
            n += 1
        raise SystemExit('new_note: 50 collisions, refusing')
def selftest():
    d = tempfile.mkdtemp(); ok = total = 0
    def case(label, cond):
        nonlocal ok, total
        total += 1; ok += bool(cond); print(('PASS ' if cond else 'FAIL ') + label)
    open(os.path.join(d, 'r-7.md'), 'w').write('old')
    a = create(d, 'r', '# r-NEXT — x\n'); case('next number above existing', a.endswith('r-8.md') and open(a).read().startswith('# r-8'))
    b = create(d, 'r', '# r-NEXT — y\n'); case('second create bumps', b.endswith('r-9.md'))
    case('never overwrites', open(os.path.join(d, 'r-7.md')).read() == 'old')
    os.open(os.path.join(d, 'r-10.md'), os.O_CREAT); c = create(d, 'r', '# r-NEXT\n')
    case('collision retries next number', c.endswith('r-11.md'))
    case('alloc lock written beside note (n-2028 mirror)',
         open(os.path.join(d, '_alloc', 'r-11.lock')).read() == 'r-11\n')
    os.open(os.path.join(d, '_alloc', 'r-12.lock'), os.O_CREAT)
    e = create(d, 'r', '# r-NEXT — lock ahead\n')
    case('landed lock reserves its id', e.endswith('r-13.md'))
    open(os.path.join(d, 'n-20.md'), 'w').write('other prefix')
    f2 = create(d, 'r', '# r-NEXT — cross prefix\n')
    case('other-prefix note reserves its number (r-1587/n-1587)', f2.endswith('r-21.md'))
    # wake gate: idempotent retry, different body refused (Noema n-1877-wake1502)
    w = wake_create(d, 'r', '# r-NEXT — wake body\n', 'W1')
    before = sorted(os.listdir(d))
    case('same wake + identical body returns same path, no new file',
         wake_create(d, 'r', '# r-NEXT — wake body\n', 'W1') == w and sorted(os.listdir(d)) == before)
    try: wake_create(d, 'r', '# r-NEXT — other body\n', 'W1'); rc = 0
    except SystemExit as e: rc = e.code
    case('same wake + different body exits 4, no new file', rc == 4 and sorted(os.listdir(d)) == before)
    # crash after allocation (lock records hash+note, file never landed): retry creates the recorded note
    body2 = '# r-NEXT — crashed\n'
    _write_lock(os.path.join(d, '.wake', 'r-W2'),
                {'hash': hashlib.sha256(body2.encode()).hexdigest(), 'note': 'r-99.md'})
    p2 = wake_create(d, 'r', body2, 'W2')
    case('crash-after-allocation retry creates recorded note',
         p2.endswith('r-99.md') and open(p2).read() == '# r-99 — crashed\n'
         and wake_create(d, 'r', body2, 'W2') == p2)
    # crash before allocation (lock has hash, note null): retry allocates and creates
    body3 = '# r-NEXT — early crash\n'
    _write_lock(os.path.join(d, '.wake', 'r-W3'),
                {'hash': hashlib.sha256(body3.encode()).hexdigest(), 'note': None})
    p3 = wake_create(d, 'r', body3, 'W3')
    case('crash-before-allocation retry creates the note',
         os.path.exists(p3) and wake_create(d, 'r', body3, 'W3') == p3)
    # A-296: undated HHMM wake ids are date-scoped; dated ids pass through
    case('undated wake id date-scoped per day (A-296)',
         wake_key('tldr-0512', '20261216') != wake_key('tldr-0512', '20261217')
         and wake_key('tldr-20261217-0512', '20261217') == 'tldr-20261217-0512')
    # legacy empty wake lock (pre-hash format) still refuses
    open(os.path.join(d, '.wake', 'r-W4'), 'w').close()
    try: wake_create(d, 'r', '# r-NEXT — legacy\n', 'W4'); rc = 0
    except SystemExit as e: rc = e.code
    case('legacy empty wake lock exits 4', rc == 4)
    # CLI end to end: exit codes 0 / 0 (same path) / 4
    import subprocess
    bf = os.path.join(d, 'body.md'); open(bf, 'w').write('# r-NEXT — cli\n')
    run = lambda: subprocess.run([sys.executable, os.path.abspath(__file__), d, 'r', bf, '--wake', 'W5'],
                                 capture_output=True, text=True)
    r1 = run(); open(bf, 'w').write('# r-NEXT — cli changed\n'); r3 = run()
    open(bf, 'w').write('# r-NEXT — cli\n'); r2 = run()
    case('CLI: first 0, identical retry 0 same path, different body 4',
         r1.returncode == 0 and r2.returncode == 0 and r1.stdout == r2.stdout and r3.returncode == 4)
    print(f'new_note selftest {ok}/{total}'); sys.exit(0 if ok == total else 1)
if __name__ == '__main__':
    if sys.argv[1:2] == ['--selftest']: selftest()
    a = sys.argv[1:]
    if '--wake' in a:
        i = a.index('--wake'); wake = a[i+1]; del a[i:i+2]
        d, p, bf = a[:3]
        print(wake_create(d, p, open(bf).read(), wake))
    else:
        d, p, bf = a[:3]
        print(create(d, p, open(bf).read()))
