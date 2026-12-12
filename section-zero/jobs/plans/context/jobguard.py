#!/usr/bin/env python3
"""jobguard.py — newest-wins guard for job files (FIX-OVERWRITE-0151, 2026-12-12 01:55 EST).

Found 01:51: jobs_repair.py --from-list (the 15:26 "transition bridge", run by every
jobviews.py refill) compared only HH:MM, never the date, so yesterday-evening list lines
("pending 20:05", "pending 15:26") looked NEWER than today's 01:10 file state. It reset
3093 (01:12:56) and 2161 (01:43:54) to pending and replaced the whole body with one list
line (objective stripped). import_stats() in the same bridge re-attached the placeholder
STATS row SKEL-B097a to 3576 on every refill (restored 3x).

Rule: a stale copy never overwrites a newer local job file. `updated` is compared as a full
date+time; a copy whose date is unknown (time-only / missing) never beats a dated local file;
a body that carried an `Objective:` line is never replaced by one without it.
"""
import datetime, os, re

LOG = os.path.expanduser('~/workspace/goals/section-zero-polish-through-language-space/hidden_files/fixes/jobguard.log')


def fm(t, k):
    m = re.search(rf'^{k}: ?"?([^"\n]*)', t or '', re.M)
    return m.group(1).strip() if m else ''


def ts(t):
    """Full datetime of the `updated` key, or None when the date is unknown."""
    v = fm(t, 'updated').replace(' EST', '').replace('T', ' ').strip()
    m = re.match(r'^(\d{4}-\d{2}-\d{2}) (\d{1,2}):(\d{2})(?::(\d{2}))?', v)
    if not m:
        return None
    d, h, mi, s = m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4) or 0)
    try:
        return datetime.datetime.strptime(d, '%Y-%m-%d').replace(hour=h, minute=mi, second=s)
    except ValueError:
        return None


def has_objective(t):
    return bool(re.search(r'^(Objective:|[A-Z][A-Z0-9-]+-[A-Za-z0-9-]+: \S)', t.split('\n---', 2)[-1] if t else '', re.M))


def incoming_wins(local, incoming):
    """True only when `incoming` may replace `local`."""
    if local is None:
        return True
    tl, ti = ts(local), ts(incoming)
    if tl is not None and (ti is None or ti <= tl):
        return False                      # stale or undated copy never beats a dated local file
    if has_objective(local) and not has_objective(incoming):
        return False                      # body never stripped
    return True


def log(msg):
    try:
        os.makedirs(os.path.dirname(LOG), exist_ok=True)
        from zoneinfo import ZoneInfo; now = datetime.datetime.now(ZoneInfo('America/New_York')).strftime('%Y-%m-%d %H:%M:%S EST')
        open(LOG, 'a').write(f'{now} {msg}\n')
    except Exception:
        pass


def guarded_write(path, incoming, who):
    """Write `incoming` to `path` only if it wins; returns True when written."""
    local = open(path, encoding='utf-8', errors='replace').read() if os.path.exists(path) else None
    if not incoming_wins(local, incoming):
        log(f'REFUSED {who} {os.path.basename(path)}: local updated={fm(local, "updated")!r} '
            f'status={fm(local, "status")} vs incoming updated={fm(incoming, "updated")!r} status={fm(incoming, "status")}')
        return False
    open(path, 'w', encoding='utf-8').write(incoming)
    return True
