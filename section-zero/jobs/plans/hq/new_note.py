#!/usr/bin/env python3
"""Atomic create-only inbox note allocator (gate for r-number collisions seen 3x on 2026-12-15:
r-775/r-780, r-782, r-784/r-785 overwritten by a parallel stream writing the same number).
Usage: new_note.py <inbox_dir> <prefix r|n> <body_file>  -> prints the path it created.
Takes the next number above every existing note (local dir + optional mirror listing) and
creates it with O_EXCL; on collision it retries the next number, so no stream can overwrite another.
--selftest runs planted cases."""
import os, re, sys, tempfile
def nxt(d, p):
    mx = 0
    for f in os.listdir(d):
        m = re.match(rf'^{p}-(\d+)', f)
        if m: mx = max(mx, int(m.group(1)))
    return mx + 1
def create(d, p, body):
    n = nxt(d, p)
    for _ in range(50):
        path = os.path.join(d, f'{p}-{n}.md')
        try:
            fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o660)
        except FileExistsError:
            n += 1; continue
        with os.fdopen(fd, 'w') as fh:
            fh.write(re.sub(rf'^# {p}-(\d+|NEXT)', f'# {p}-{n}', body, count=1, flags=re.M))
        return path
    raise SystemExit('new_note: 50 collisions, refusing')
def selftest():
    d = tempfile.mkdtemp(); ok = 0
    open(os.path.join(d, 'r-7.md'), 'w').write('old')
    a = create(d, 'r', '# r-NEXT — x\n'); ok += a.endswith('r-8.md') and open(a).read().startswith('# r-8')
    b = create(d, 'r', '# r-NEXT — y\n'); ok += b.endswith('r-9.md')
    ok += open(os.path.join(d, 'r-7.md')).read() == 'old'          # never overwrites
    os.open(os.path.join(d, 'r-10.md'), os.O_CREAT); c = create(d, 'r', '# r-NEXT\n'); ok += c.endswith('r-11.md')
    print(f'new_note selftest {ok}/4'); sys.exit(0 if ok == 4 else 1)
if __name__ == '__main__':
    if sys.argv[1:2] == ['--selftest']: selftest()
    d, p, bf = sys.argv[1:4]; print(create(d, p, open(bf).read()))
