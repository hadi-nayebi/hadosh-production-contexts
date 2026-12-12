#!/usr/bin/env python3
"""Generated views from job files (HQ order hq-20261211-1524, Hadi 15:19).
The job FILE (plans/jobs/ctx/*.md front matter) is the only state. This script regenerates
  plans/CTX_JOBLIST.md   (one row per job file with a row number, ordered by row)
  plans/context/STATS.csv (one row per review: block, all 19 columns)
so the dashboard keeps working until the Space collector reads jobstats.py --json.
Nobody edits those two files by hand any more.
  --check  : compare with the current files, print differences, write nothing
  (default): write both views (backs up the old ones under hidden_files/ctx-views-backup/)"""
import csv, glob, io, os, re, sys, shutil, datetime
P = os.path.expanduser('~/workspace/section-zero/polish/plans/')
D = P + 'jobs/ctx/'
COLS = ['job', 'beat', 'pass', 'start', 'end', 'minutes', 'new_items', 'sourced_items', 'verified_ok',
        'verified_wrong', 'duplicates', 'playbook_defects', 'effective', 'reviewer', 'json_writes',
        'events_added', 'gaps_closed', 'plan_ready', 'authority_read']
BACK = os.path.expanduser('~/workspace/goals/section-zero-polish-through-language-space/hidden_files/ctx-views-backup/')
WORD = {'done': 'done', 'done-unreviewed': 'done-partial', 'skipped': 'done-skip', 'duplicate': 'duplicate-done',
        'running': 'RUNNING', 'claimed': 'claimed', 'pending': 'pending', 'deferred': 'deferred'}

def parse(path):
    t = open(path).read()
    m = re.match(r'^---\n(.*?)\n---\n?(.*)$', t, re.S)
    fm, cur, sub = {}, None, None
    for l in (m.group(1).splitlines() if m else []):
        ls = l.strip()
        if ls.startswith('- ') and cur and sub is not None:
            v = ls[2:].strip().strip('"')
            if isinstance(fm[cur].get(sub), list): fm[cur][sub].append(v)
            else: fm[cur][sub] = [v]
            continue
        if l.startswith('  ') and cur:
            k, _, v = l.strip().partition(':'); v = v.strip().strip('"')
            if v == '': fm[cur][k] = []; sub = k
            else: fm[cur][k] = v; sub = None
        else:
            k, _, v = l.partition(':'); v = v.strip().strip('"')
            if v == '' and k in ('review',): fm[k] = {}; cur = k
            else: fm[k] = v; cur = None
            sub = None
    return fm, (m.group(2) if m else t)

def state_text(fm, body):
    note = next((l.strip() for l in body.splitlines() if l.strip()), '')
    st = fm.get('status', 'pending')
    first = note.split()[0] if note else ''
    want = WORD.get(st, st)
    if note and (first == want or (st == 'skipped' and first.startswith('skip')) or
                 (st == 'pending' and first == 'pending')):
        return note
    hhmm = (fm.get('updated') or '')[-5:]
    return f"{want} {hhmm} {fm.get('id', '')}".replace('  ', ' ').strip()

def build():
    jobs = [parse(p) + (os.path.basename(p),) for p in sorted(glob.glob(D + '*.md'))]
    rows, stats = [], []
    for fm, body, name in jobs:
        if fm.get('row', 'none') not in ('', 'none'):
            if fm['row'].isdigit():
                rows.append((int(fm['row']), f"| {fm['row'].zfill(4)} | {fm.get('beat', '')} | {fm.get('family', '')} | {state_text(fm, body)} |"))
            else:  # one malformed row must not crash the views (23:37: row=REVIEW-CTX-AUD-B108 froze STATS 53 min)
                print(f"WARN non-numeric row {fm['row']!r} in {name} (id={fm.get('id','')}) — skipped from joblist, fix front matter")
        r = fm.get('review')
        if isinstance(r, dict) and r.get('effective'):
            s = {k: (len(v) if isinstance(v, list) else v) for k, v in ((k, r.get(k, '')) for k in COLS)}
            s['job'] = r.get('job') or fm.get('id', '')
            _ok = r.get('verified_ok', r.get('ok', '')); s['verified_ok'] = len(_ok) if isinstance(_ok, list) else _ok
            _wr = r.get('verified_wrong', r.get('wrong', '')); s['verified_wrong'] = len(_wr) if isinstance(_wr, list) else _wr
            s['beat'] = s['beat'] or fm.get('beat', ''); s['pass'] = s['pass'] or fm.get('family', '')
            stats.append(s)
    rows.sort()
    head = ('# CTX job list — GENERATED VIEW of plans/jobs/ctx/*.md by context/jobviews.py '
            f"({datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M')} UTC). Do not edit; edit the job file.\n"
            '| # | beat | pass | state |\n|---|---|---|---|\n')
    jl = head + '\n'.join(r for _, r in rows) + '\n'
    stats.sort(key=lambda s: (s['start'] or '99', s['job']))
    buf = io.StringIO(); w = csv.DictWriter(buf, fieldnames=COLS, quoting=csv.QUOTE_MINIMAL, lineterminator='\n')
    w.writeheader(); w.writerows(stats)
    return jl, buf.getvalue(), rows, stats

def main():
    # TRANSITION BRIDGE (remove once no worker briefed before 15:26 is alive): pull old-style
    # list flips and STATS rows into the job files before regenerating the views.
    # FIX-OVERWRITE-0151 (2026-12-12 01:55 EST): the 15:26 TRANSITION BRIDGE (jobs_repair --from-list
    # --import-stats) is removed: it reset newer job files from stale list lines (HH:MM compare, no date)
    # and re-attached placeholder STATS rows. The views are generated FROM the files, never back into them.
    jl, sc, rows, stats = build()
    old_rows = set(l.strip() for l in open(P + 'CTX_JOBLIST.md') if re.match(r'^\|\s*\d{3,4}\s*\|', l))
    old_stats = [dict(r) for r in csv.DictReader(open(P + 'context/STATS.csv'))]
    key = lambda s: (s['job'], s['effective'], s['verified_ok'], s['verified_wrong'], s['minutes'])
    so, sn = sorted(map(key, old_stats)), sorted(map(key, stats))
    rn = set(r for _, r in rows)
    print(f'joblist rows: old {len(old_rows)} new {len(rows)} · state text changed {len(rn - old_rows)}')
    print(f'STATS rows: old {len(old_stats)} new {len(stats)} · identical key fields: {so == sn}')
    if so != sn:
        print('  only old:', [k for k in so if k not in sn][:10]); print('  only new:', [k for k in sn if k not in so][:10])
    if '--check' in sys.argv: return
    def _ph(r):  # placeholder STATS row (template block of a reviewer who died, L-045): allowed to drop
        z = lambda v: str(v or '0').strip().strip('"\'') in ('0', '0.0', '')
        if 'provisional' in str(r.get('reviewer', '')).lower(): return True  # SWEEP-0135-C removed provisional blocks; never resurrect
        return z(r.get('minutes')) and z(r.get('verified_ok')) and z(r.get('verified_wrong')) and z(r.get('new_items'))
    _phjobs = {r['job'] for r in old_stats if _ph(r)}
    lost = [k for k in so if k[0] not in {n[0] for n in sn} and k[0] not in _phjobs]
    if _phjobs - {n[0] for n in sn}: print('dropping placeholder STATS rows:', sorted(_phjobs - {n[0] for n in sn})[:10])
    if lost or len(rows) < len(old_rows):
        print('REFUSING to write: STATS rows would be lost or job rows lost; fix job files first', lost[:5]); sys.exit(1)
    os.makedirs(BACK, exist_ok=True); ts = datetime.datetime.now().strftime('%H%M%S')
    shutil.copy(P + 'CTX_JOBLIST.md', f'{BACK}CTX_JOBLIST-{ts}.md'); shutil.copy(P + 'context/STATS.csv', f'{BACK}STATS-{ts}.csv')
    open(P + 'CTX_JOBLIST.md', 'w').write(jl); open(P + 'context/STATS.csv', 'w').write(sc)
    # keep each file's body note equal to its view line, so the bridge never mistakes a stale
    # view line for a newer state (front matter always wins)
    for path in glob.glob(D + '*.md'):
        t = open(path).read(); m = re.match(r'^(---\n.*?\n---\n?)(.*)$', t, re.S)
        if not m: continue
        fm, body = parse(path); line = state_text(fm, body)
        lines = body.splitlines(); i = next((k for k, l in enumerate(lines) if l.strip()), None)
        if i is None: open(path, 'w').write(m.group(1) + f'\n{line}\n'); continue
        if lines[i].strip() == line: continue
        # replace ONLY a status-note first line; a body that starts with an objective keeps it and gets the note prepended
        if re.match(r'^(done|done-partial|done-skip|duplicate-done|RUNNING|claimed|pending|deferred|skip-\S+)\b', lines[i].strip()):
            lines[i] = line
        else:
            lines = [line, ''] + lines
        open(path, 'w').write(m.group(1) + '\n' + '\n'.join(lines).lstrip('\n') + '\n')
    print('wrote both views')

if __name__ == '__main__':
    main()
