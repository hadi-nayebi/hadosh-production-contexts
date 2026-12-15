#!/usr/bin/env python3
"""clock.py — the ONE source of time for anything a Ravi lane writes (Dashboard, 2026-12-12 14:10 EST,
FIX-FUTURESTAMP-1410). 12 of 42 dashboard flags today were future/out-of-order stamps (r-105 12:07 read 12:04,
t-024, r-117, L-254 12:28 read 12:21, dispatcher LOG 09:46 line written 09:39 ...). Every one was a writer
TYPING a time. Each flag was closed when the clock caught up; the source was never fixed.

Rule: never type a time. Take it from here at write time.

  python3 clock.py            -> 2026-12-12 14:10 EST     (the `at` value for HQ messages)
  python3 clock.py hm         -> 14:10                    (LOG line prefix)
  python3 clock.py line <file> "<text>"
                              -> appends "- HH:MM <text>" to <file> with the real clock time
                                 (dispatcher LOG, any lane LOG). Any leading "- HH:MM " the writer typed is
                                 replaced; a typed time that differs by >1 min is kept as "(claimed HH:MM)".
                                 A typed "at=HH:MM" >2 min from New York now (the UTC STATUS stamp,
                                 row 40811) is corrected to New York time, never written as typed.
  python3 clock.py cycle <file> <slots> <busy> "<text>"
                              -> THE dispatcher LOG writer: appends the "- HH:MM <text>" cycle line AND
                                 "STATUS slots=<slots> busy=<busy> at=HH:MM" in one write, both stamped
                                 America/New_York. Never echo/date a STATUS line by hand (VM clock is UTC).
  python3 clock.py status <file> <slots> <busy>
                              -> appends only the STATUS line, America/New_York.
  python3 clock.py touch <rowfile>
                              -> rewrites the front-matter updated: of a job row to New York now
                                 (claim stamps; never type updated: from the VM/UTC clock).
  python3 clock.py --test     -> planted UTC stamp corrected + STATUS/touch stamps are New York.

Library: from clock import now, at_str, stamp(msg)
"""
import datetime as dt, re, sys
from zoneinfo import ZoneInfo

TZ = ZoneInfo('America/New_York')


def now():
    return dt.datetime.now(TZ)


def at_str(t=None):
    t = t or now()
    return t.strftime('%Y-%m-%d %H:%M ') + (t.tzname() or 'EST')


def parse(s):
    m = re.search(r'(\d{4}-\d\d-\d\d)[ T](\d\d:\d\d)', str(s or ''))
    if not m:
        return None
    try:
        return dt.datetime.strptime(m.group(1) + ' ' + m.group(2), '%Y-%m-%d %H:%M').replace(tzinfo=TZ)
    except ValueError:
        return None


def stamp(msg, field='at'):
    """Set msg[field] from the clock. Keep a writer-typed value as claimed_at only when it differs >1 min
    (or is unparseable). Returns msg."""
    real = now()
    typed = msg.get(field)
    if typed:
        tp = parse(typed)
        if tp is None or abs((tp - real.replace(second=0, microsecond=0)).total_seconds()) > 60:
            msg['claimed_at'] = typed
    msg[field] = at_str(real)
    return msg


def _fix_at(text, real):
    """Row 40811: a typed at=HH:MM from the UTC VM clock (STATUS at=10:28 at
    05:28 EST) is corrected to America/New_York now when >2 min off."""
    def sub(m):
        h, mi = int(m.group(1)), int(m.group(2))
        diff = (h * 60 + mi) - (real.hour * 60 + real.minute)
        diff = (diff + 720) % 1440 - 720
        return 'at=' + real.strftime('%H:%M') if abs(diff) > 2 else m.group(0)
    return re.sub(r'at=(\d\d):(\d\d)\b', sub, text)


def _cycle_text(text, real):
    m = re.match(r'^\s*-?\s*(\d\d:\d\d)\s+', text)
    claimed = ''
    if m:
        text = text[m.end():]
        h, mi = map(int, m.group(1).split(':'))
        typed = real.replace(hour=h, minute=mi, second=0, microsecond=0)
        if abs((typed - real.replace(second=0, microsecond=0)).total_seconds()) > 60:
            claimed = f' (claimed {m.group(1)})'
    return f"- {real.strftime('%H:%M')}{claimed} {_fix_at(text.rstrip(), real)}\n"


def line(path, text):
    out = _cycle_text(text, now())
    with open(path, 'a', encoding='utf-8') as f:
        f.write(out)
    return out


def status(path, slots, busy):
    out = f"STATUS slots={int(slots)} busy={int(busy)} at={now().strftime('%H:%M')}\n"
    with open(path, 'a', encoding='utf-8') as f:
        f.write(out)
    return out


def cycle(path, slots, busy, text):
    """One write, one New York timestamp: cycle line + STATUS line (row 40811)."""
    real = now()
    out = _cycle_text(text, real) + \
        f"STATUS slots={int(slots)} busy={int(busy)} at={real.strftime('%H:%M')}\n"
    with open(path, 'a', encoding='utf-8') as f:
        f.write(out)
    return out


def touch(path):
    """Claim stamp: front-matter updated: := America/New_York now (row 40811)."""
    txt = open(path, encoding='utf-8').read()
    new, n = re.subn(r'^updated:.*$', f'updated: "{at_str()}"', txt, count=1, flags=re.M)
    if not n:
        raise SystemExit(f'touch REFUSED: no updated: line in {path}')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(new)
    return at_str()


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a:
        print(at_str())
    elif a[0] == 'hm':
        print(now().strftime('%H:%M'))
    elif a[0] == 'line' and len(a) >= 3:
        print(line(a[1], ' '.join(a[2:])), end='')
    elif a[0] == 'status' and len(a) == 4:
        print(status(a[1], a[2], a[3]), end='')
    elif a[0] == 'cycle' and len(a) >= 5:
        print(cycle(a[1], a[2], a[3], ' '.join(a[4:])), end='')
    elif a[0] == 'touch' and len(a) == 2:
        print(touch(a[1]))
    elif a[0] == '--test':
        import os, tempfile
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, 'LOG.md')
            utc = dt.datetime.now(dt.timezone.utc).strftime('%H:%M')
            out = cycle(p, 4, 3, f'dispatcher cron: planted STATUS slots=4 busy=3 at={utc}')
            ny = now().strftime('%H:%M')
            assert f'STATUS slots=4 busy=3 at={ny}' in out, out
            assert f'at={utc}' not in out or utc == ny, out
            # row 65275: typed check-time at= (+12m) corrected; cycle prefix == STATUS at
            chk = (now() + dt.timedelta(minutes=12)).strftime('%H:%M')
            out = cycle(p, 4, 4, f'dispatcher cron: x Check: refill by {chk} STATUS slots=4 busy=4 at={chk}')
            m = re.match(r'- (\d\d:\d\d) ', out)
            assert m and f'STATUS slots=4 busy=4 at={m.group(1)}' in out, out
            assert f'at={chk}' not in out, out
            r = os.path.join(td, '1.md')
            open(r, 'w').write('---\nstatus: claimed\nupdated: "2026-12-14 10:25 EST"\n---\n')
            touch(r)
            assert '10:25' not in open(r).read() and at_str()[:16] in open(r).read()
            print(f'clock --test PASS: planted UTC at={utc} corrected, STATUS at={ny} America/New_York, touch updated={at_str()}')
    else:
        print(__doc__)
        sys.exit(2)
