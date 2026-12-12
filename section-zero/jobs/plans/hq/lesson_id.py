#!/usr/bin/env python3
"""Collision-proof lesson ids for plans/hq/LESSONS.md (Dashboard, 2026-12-12 12:35 EST,
flag dash-flag-20261212-0744-3: four lanes picked the same "next free" L-id at the same minute,
L-203/L-212/L-242/L-247 each existed twice).

  lesson_id.py append <entry.md>   entry text uses the literal token L-NEXT in its heading
                                   (e.g. "## L-NEXT · 2026-12-12 12:40 EST · Context — ...").
                                   Under an exclusive lock: reads the max L-id in LESSONS.md AND
                                   LESSONS_ARCHIVE.md at append time, replaces every L-NEXT with
                                   max+1, appends the text to the END of LESSONS.md, prints the id.
                                   The heading time is set from the clock at append time (write
                                   TIME-NOW, or any typed stamp: off by >1 min it is replaced).
  lesson_id.py next                prints max+1 (informational only; use append to take it).
  lesson_id.py check               lists duplicate heading ids in LESSONS.md; exit 1 if any.
  lesson_id.py renumber            under the same lock: renumbers every later duplicate
                                   heading to max+1, max+2, ... and prints old->new.
                                   (sz-dash 2026-12-12 18:33: the jobcommit LESSON GATE
                                   told writers to renumber via this tool, but no such
                                   command existed, so L-338 stayed duplicated and every
                                   LESSONS.md commit was refused.)

Never pick an id by reading the file yourself and typing max+1: two lanes doing that in the same
minute is exactly how the duplicates happened.
"""
import os, re, sys, fcntl
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'context'))
from clock import now as _now, parse as _parse  # FIX-FUTURESTAMP-1410

STAMP = re.compile(r'\d{4}-\d\d-\d\d \d\d:\d\d(?: E[SD]T)?')


def clock_heading(text):
    """FIX-FUTURESTAMP-1410 (L-254 was stamped 12:28 and read at 12:21): the heading time of the new
    entry comes from the clock at append time. TIME-NOW is replaced everywhere; a typed heading stamp
    that differs >1 min is replaced and kept as '(claimed ...)'."""
    real = _now()
    nowtxt = real.strftime('%Y-%m-%d %H:%M ') + (real.tzname() or 'EST')
    # 14:17 L-281 was written '2026-12-12 TIME-NOW EST' -> doubled date and zone; absorb both around the token.
    text = re.sub(r'(?:\d{4}-\d{2}-\d{2} )?TIME-NOW(?: E[SD]T)?', nowtxt, text)
    out = []
    for ln in text.split('\n'):
        if 'L-NEXT' in ln and ln.lstrip().startswith(('#', '-')):
            m = STAMP.search(ln)
            if m:
                tp = _parse(m.group(0))
                if tp is None or abs((tp - real.replace(second=0, microsecond=0)).total_seconds()) > 60:
                    ln = ln[:m.start()] + nowtxt + f' (claimed {m.group(0)})' + ln[m.end():]
            else:
                ln = ln.replace('L-NEXT', 'L-NEXT · ' + nowtxt, 1)
        out.append(ln)
    return '\n'.join(out)

HERE = os.path.dirname(os.path.abspath(__file__))
LES = os.path.join(HERE, 'LESSONS.md')
ARC = os.path.join(HERE, 'LESSONS_ARCHIVE.md')
LOCK = os.path.join(HERE, '.lessons.lock')
HEAD = re.compile(r'^(?:#+ |- )\**L-(\d+)\b', re.M)


def ids(path):
    try:
        return [int(x) for x in HEAD.findall(open(path, encoding='utf-8').read())]
    except FileNotFoundError:
        return []


def max_id():
    return max(ids(LES) + ids(ARC) + [0])


def dups():
    seen, d = set(), []
    for i in ids(LES):
        if i in seen and i not in d:
            d.append(i)
        seen.add(i)
    return d


HEAD_LINE = re.compile(r'^(?:#+ |- )\**(L-(\d+))\b')


def renumber_text(text, start):
    """Renumber later duplicate L-### headings in text, allocating from start.
    Returns (new_text, [(old_id, new_id), ...]). First occurrence keeps its id."""
    seen, moves, out, nxt = set(), [], [], start
    for ln in text.split('\n'):
        m = HEAD_LINE.match(ln)
        if m:
            n = int(m.group(2))
            if n in seen:
                new = 'L-%03d' % nxt; nxt += 1
                ln = ln[:m.start(1)] + new + ln[m.end(1):]
                moves.append((m.group(1), new))
                seen.add(nxt - 1)
            else:
                seen.add(n)
        out.append(ln)
    return '\n'.join(out), moves


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'check'
    if cmd == 'next':
        print('L-%03d' % (max_id() + 1)); return 0
    if cmd == 'check':
        d = dups()
        print('duplicates: ' + (', '.join('L-%03d' % i for i in d) or 'none'))
        return 1 if d else 0
    if cmd == 'renumber':
        with open(LOCK, 'w') as lk:
            fcntl.flock(lk, fcntl.LOCK_EX)
            text = open(LES, encoding='utf-8').read()
            new_text, moves = renumber_text(text, max_id() + 1)
            if moves:
                with open(LES, 'w', encoding='utf-8') as f:
                    f.write(new_text)
            print('renumbered: ' + (', '.join('%s->%s' % m for m in moves) or 'none'))
            return 0
    if cmd == 'append':
        text = open(sys.argv[2], encoding='utf-8').read()
        if 'L-NEXT' not in text:
            print('refused: entry must use the token L-NEXT for its id', file=sys.stderr); return 2
        with open(LOCK, 'w') as lk:
            fcntl.flock(lk, fcntl.LOCK_EX)
            nid = 'L-%03d' % (max_id() + 1)
            text = clock_heading(text)
            text = text.replace('L-NEXT', nid)
            with open(LES, 'a', encoding='utf-8') as f:
                f.write(('\n' if not text.startswith('\n') else '') + text.rstrip('\n') + '\n')
        print(nid); return 0
    print(__doc__); return 2


if __name__ == '__main__':
    sys.exit(main())
