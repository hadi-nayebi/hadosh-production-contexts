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


# STAMP-LOSS-ROOT (MAIN-BOTTLENECK-2212, 2026-12-13 22:20 EST). Root cause of rows 23870/12750/
# 13342/21888 losing teammates' stamp lines: job rows were reconciled WHOLE-FILE newest-`updated`
# wins (branchsync.reconcile both-changed + "local unchanged but remote not newer" kept-local,
# pusher.merge_moved). A teammate appends a body stamp (often without bumping `updated`, or with
# an older one) while a Ravi lane bumps `updated` on its own copy -> the Ravi copy wins whole and
# the batch pushes it, deleting her line. Fix: rows merge FIELD-WISE: front matter from the newer
# side, body = union of both sides' lines (3-way vs base when known), nothing either side added
# is ever dropped; objective guard kept.
def _split(t):
    m = re.match(r'^(---\n.*?\n---\n?)(.*)$', t or '', re.S)
    return (m.group(1), m.group(2)) if m else ('', t or '')


# FM-MERGE-2242 (ESC-FIRST-2240, 2026-12-13 22:42 EST; Noema n-1115..1118): the 22:20 body union kept
# stamp LINES but front matter still came whole from the newer-`updated` side, so 8 rev2218 status flips
# (done/reviewed) reverted to pending/done-unreviewed whenever a Ravi lane had only bumped `updated`.
# Front matter now merges FIELD BY FIELD: vs base, the side that changed a field wins it; both changed
# differently -> status by rank (done > done-unreviewed > running > claimed > pending, never regresses),
# `updated` = max, anything else from the newer side. No base: same rank/max rules, other fields newer side.
_STATUS_RANK = {'done': 6, 'done-unreviewed': 5, 'running': 4, 'claimed': 3, 'blocked': 2, 'pending': 1}

def _fm_fields(fmx):
    out, order = {}, []
    for line in (fmx or '').splitlines():
        m = re.match(r'^([A-Za-z_][\w-]*):\s?(.*)$', line)
        if m and m.group(1) not in out:
            out[m.group(1)] = line; order.append(m.group(1))
    return out, order

def _fm_val(line):
    return line.split(':', 1)[1].strip().strip('"') if line else None

def merge_fm(local, theirs, base=None):
    """Field-by-field front-matter merge of two row copies. Returns the --- block (or '')."""
    lfm, tfm = _split(local)[0], _split(theirs)[0]
    if not lfm and not tfm: return ''
    if not lfm: return tfm
    if not tfm: return lfm
    lf, lo = _fm_fields(lfm); tf, to = _fm_fields(tfm)
    bf, bo = _fm_fields(_split(base)[0]) if base else ({}, [])
    newer_is_theirs = incoming_wins(local, theirs)
    # ESC-FM-MERGE-0400 (2026-12-14): merge-reject for fm status. The base rules below let a
    # single-side change win a field, so a stale copy flipping status done->pending (or
    # done->done-unreviewed) beat an unchanged `done` side whenever its `updated` was the
    # same as or older than the done side's (planted cases F/G/I in test_stamp_loss.py).
    # A `done` side whose `updated` is same-or-newer than a done-unreviewed/pending side
    # (or dated while the other side is undated) now wins status outright. A strictly
    # newer pending/done-unreviewed still wins: that is a deliberate reopen/redo flip
    # after the done stamp, not a stale copy (planted case H).
    _ls, _tsv = _fm_val(lf.get('status')), _fm_val(tf.get('status'))
    _lt, _tt = ts(local), ts(theirs)
    def _done_wins(done_t, other_t):
        # ESC-FM-UNDATED-0440 (row 40211): terminal status wins when one side is
        # undated -- an undated done is not reopened/demoted by a dated pending or
        # done-unreviewed copy, and a dated done beats an undated regression.
        # Only a strictly newer dated regression reopens a dated done (case H).
        return not (done_t is not None and other_t is not None and other_t > done_t)
    _done_pick = None
    if _ls == 'done' and _tsv in ('done-unreviewed', 'pending') and _done_wins(_lt, _tt):
        _done_pick = lf.get('status')
    elif _tsv == 'done' and _ls in ('done-unreviewed', 'pending') and _done_wins(_tt, _lt):
        _done_pick = tf.get('status')
    keys = list(bo) + [k for k in lo if k not in bo] + [k for k in to if k not in bo and k not in lo]
    lines = []
    for k in keys:
        lv, tv, bv = _fm_val(lf.get(k)), _fm_val(tf.get(k)), _fm_val(bf.get(k))
        if k == 'status' and _done_pick:
            pick = _done_pick                     # ESC-FM-MERGE-0400: done beats stale regression
        elif lv == tv:
            pick = lf.get(k) or tf.get(k)
        elif base is not None and lv == bv:
            pick = tf.get(k)                      # only theirs changed it (rev2218 flip)
        elif base is not None and tv == bv:
            pick = lf.get(k)                      # only local changed it
        elif k == 'status':
            pick = lf[k] if _STATUS_RANK.get(lv, 0) >= _STATUS_RANK.get(tv, 0) else tf[k]
        elif k == 'updated':
            pick = lf[k] if (ts(local) or datetime.datetime.min) >= (ts(theirs) or datetime.datetime.min) else tf[k]
        elif lv is None:
            pick = tf.get(k)
        elif tv is None:
            pick = lf.get(k)
        else:
            pick = tf[k] if newer_is_theirs else lf[k]
        if pick: lines.append(pick)
    return '---\n' + '\n'.join(lines) + '\n---\n'

def merge_row(local, theirs, base=None):
    """Field-wise merge of two copies of one job row. Returns merged text."""
    if local is None: return theirs
    if theirs is None or local == theirs: return local
    newer_is_theirs = incoming_wins(local, theirs)
    lfm, lb = _split(local); tfm, tb = _split(theirs)
    fmx = merge_fm(local, theirs, base)
    first, second = (tb, lb) if newer_is_theirs else (lb, tb)
    bb = _split(base)[1] if base else None
    if bb is not None:
        import subprocess, tempfile
        with tempfile.TemporaryDirectory() as d:
            fs = []
            for n_, v in (('a', first), ('b', bb), ('c', second)):
                fp = os.path.join(d, n_); open(fp, 'w', encoding='utf-8').write(v); fs.append(fp)
            body = subprocess.run(['git', 'merge-file', '-p', '--union'] + fs, capture_output=True).stdout.decode('utf-8', 'replace')
    else:
        have = set(first.splitlines())
        extra = [l for l in second.splitlines() if l.strip() and l not in have]
        body = first.rstrip('\n') + ('\n' + '\n'.join(extra) if extra else '') + '\n'
    # never strip the objective
    if has_objective(local) and not has_objective(fmx + body): return local
    return fmx + body
