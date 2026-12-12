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


def line(path, text):
    real = now()
    m = re.match(r'^\s*-?\s*(\d\d:\d\d)\s+', text)
    claimed = ''
    if m:
        text = text[m.end():]
        h, mi = map(int, m.group(1).split(':'))
        typed = real.replace(hour=h, minute=mi, second=0, microsecond=0)
        if abs((typed - real.replace(second=0, microsecond=0)).total_seconds()) > 60:
            claimed = f' (claimed {m.group(1)})'
    out = f"- {real.strftime('%H:%M')}{claimed} {text.rstrip()}\n"
    with open(path, 'a', encoding='utf-8') as f:
        f.write(out)
    return out


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a:
        print(at_str())
    elif a[0] == 'hm':
        print(now().strftime('%H:%M'))
    elif a[0] == 'line' and len(a) >= 3:
        print(line(a[1], ' '.join(a[2:])), end='')
    else:
        print(__doc__)
        sys.exit(2)
