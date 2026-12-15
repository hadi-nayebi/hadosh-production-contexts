#!/usr/bin/env python3
"""Generated views from job files (HQ order hq-20261211-1524, Hadi 15:19).
The job FILE (plans/jobs/ctx/*.md front matter) is the only state. This script regenerates
  plans/CTX_JOBLIST.md   (one row per job file with a row number, ordered by row)
  plans/context/STATS.csv (one row per review: block with effective yes/no, all 19 columns;
  the block counts wherever it sits — front matter, body, inline {..}, or review: effective: —
  FIXR-STATS-2237: fm-only parsing dropped 81 blocks, so STATS drifted below the review count)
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

def _clean(v):
    return str(v).strip().strip(',').strip().replace('\\', '').strip('"\'').strip()

def _eff(v):
    w = _clean(v).lower().split()
    return {'yes': 'yes', 'no': 'no', 'true': 'yes', 'false': 'no'}.get(w[0]) if w else None

def _inline(inner):
    d, parts, cur, q, depth = {}, [], '', None, 0
    for ch in inner:
        if q:
            cur += ch
            if ch == q: q = None
        elif ch in '"\'': q = ch; cur += ch
        elif ch in '[{': depth += 1; cur += ch
        elif ch in ']}': depth -= 1; cur += ch
        elif ch == ',' and depth == 0: parts.append(cur); cur = ''
        else: cur += ch
    if cur.strip(): parts.append(cur)
    for part in parts:
        k, sep, v = part.partition(':')
        if not sep: continue
        v = v.strip()
        if v.startswith('['):  # wrong: [] / ["a", "b"] counts as its length downstream
            d[_clean(k)] = re.findall(r'"[^"]*"|\'[^\']*\'', v) or ([v] if v.strip('[] ').strip() else [])
        else: d[_clean(k)] = _clean(v)
    return d

def review_block(text):
    """Last structured review verdict in the file, wherever it was written.
    Forms seen in jobs/ctx: indented block under `review:` in front matter OR body
    (60 files), inline `review: {..effective: yes..}` (21), `review: effective: yes`
    (19), effective true / \\"yes\\" (5). Prose `## REVIEW` sections and shorthand
    `review: yes` / top-level `effective:` are not blocks and stay out of STATS."""
    blocks, lines = [], text.splitlines()
    for i, l in enumerate(lines):
        if re.match(r'^review:\s*$', l):
            d, sub = {}, None
            for l2 in lines[i + 1:]:
                if not l2.strip(): continue
                if l2[0] not in ' \t': break
                ls = l2.strip()
                if ls.startswith('- ') and sub is not None:
                    if isinstance(d.get(sub), list): d[sub].append(_clean(ls[2:]))
                    continue
                k, sep, v = ls.partition(':')
                if not sep: continue
                if v.strip() == '': d[_clean(k)] = []; sub = _clean(k)
                else: d[_clean(k)] = _clean(v); sub = None
            if _eff(d.get('effective', '')): d['effective'] = _eff(d['effective']); blocks.append(d)
            continue
        m = re.match(r'^review:\s*\{(.*)\}\s*$', l)
        if m:
            d = _inline(m.group(1))
            if _eff(d.get('effective', '')): d['effective'] = _eff(d['effective']); blocks.append(d)
            continue
        m = re.match(r'^review:\s*effective:\s*(\S+)', l)
        if m and _eff(m.group(1)): blocks.append({'effective': _eff(m.group(1))})
    return blocks[-1] if blocks else None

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
    jobs = [parse(p) + (os.path.basename(p), open(p, errors='replace').read()) for p in sorted(glob.glob(D + '*.md'))]
    rows, stats = [], []
    for fm, body, name, text in jobs:
        if fm.get('row', 'none') not in ('', 'none'):
            if fm['row'].isdigit():
                rows.append((int(fm['row']), f"| {fm['row'].zfill(4)} | {fm.get('beat', '')} | {fm.get('family', '')} | {state_text(fm, body)} |"))
            else:  # one malformed row must not crash the views (23:37: row=REVIEW-CTX-AUD-B108 froze STATS 53 min)
                print(f"WARN non-numeric row {fm['row']!r} in {name} (id={fm.get('id','')}) — skipped from joblist, fix front matter")
        r = review_block(text)
        if r:
            s = {k: (len(v) if isinstance(v, list) else v) for k, v in ((k, r.get(k, '')) for k in COLS)}
            s['job'] = r.get('job') or fm.get('id', '')
            _ok = r.get('verified_ok', r.get('ok', '')); s['verified_ok'] = len(_ok) if isinstance(_ok, list) else _ok
            _wr = r.get('verified_wrong', r.get('wrong', '')); s['verified_wrong'] = len(_wr) if isinstance(_wr, list) else _wr
            s['beat'] = s['beat'] or fm.get('beat', ''); s['pass'] = s['pass'] or fm.get('family', '')
            stats.append({k: str(v) for k, v in s.items()})  # list lengths are ints; CSV round-trip is str, key compare must match
    rows.sort()
    head = ('# CTX job list — GENERATED VIEW of plans/jobs/ctx/*.md by context/jobviews.py '
            f"({datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M')} UTC). Do not edit; edit the job file.\n"
            '| # | beat | pass | state |\n|---|---|---|---|\n')
    jl = head + '\n'.join(r for _, r in rows) + '\n'
    stats.sort(key=lambda s: (s['start'] or '99', s['job']))
    buf = io.StringIO(); w = csv.DictWriter(buf, fieldnames=COLS, quoting=csv.QUOTE_MINIMAL, lineterminator='\n')
    w.writeheader(); w.writerows(stats)
    return jl, buf.getvalue(), rows, stats

def _newer_verdict(text):
    """Latest verdict a job file itself carries, structured or prose:
    fm effective:/verdict:, '## REVIEW ... effective: yes', '- Review ... effective: no'.
    Returns 'yes'/'no'/None. Used only to tell a superseded STATS row from a lost one."""
    hits = []
    for m in re.finditer(r'^(?:effective|verdict):\s*"?effective:?\s*(yes|no)\b', text, re.M | re.I):
        hits.append((m.start(), m.group(1).lower()))
    for m in re.finditer(r'^(?:## REVIEW|- Review)\b[^\n]*?effective:\s*(yes|no)\b', text, re.M | re.I):
        hits.append((m.start(), m.group(1).lower()))
    return max(hits)[1] if hits else None

def lost_stats(old_stats, stats, text_by_id):
    """GATE-JOBVIEWS-GHOST-2112 (62075): a STATS row is LOST only if its review
    vanished. DASH-GHOST-1731 (56352) froze regen: old STATS eff-no (rev1808),
    file later re-reviewed eff-yes in prose (rev1958) with an empty fm review:
    block, so build() emits no row and the only-old key refused every regen.
    A job file still present carrying a newer verdict (eff differs from the old
    STATS row, or status done with that verdict) supersedes the old row: drop
    it named, never refuse. No file / no newer verdict = still lost, refused.
    Returns (lost_keys, superseded_keys)."""
    key = lambda s: (s['job'], s['effective'], s['verified_ok'], s['verified_wrong'], s['minutes'])
    _norm = lambda j: str(j).strip().strip('"\'').replace('>', '-')
    new_jobs = {_norm(n['job']) for n in stats}
    lost, superseded = [], []
    for r in old_stats:
        k = key(r)
        if _norm(k[0]) in new_jobs:
            continue
        text = text_by_id.get(_norm(k[0]))
        nv = _newer_verdict(text) if text else None
        if text and nv and nv != str(r.get('effective', '')).strip().lower():
            superseded.append(k)
        else:
            lost.append(k)
    return lost, superseded

def selftest():
    old = [dict(job='DASH-GHOST-1731', effective='no', verified_ok='3', verified_wrong='2', minutes='0'),
           dict(job='GONE-1', effective='yes', verified_ok='5', verified_wrong='0', minutes='3'),
           dict(job='SAME-1', effective='no', verified_ok='3', verified_wrong='2', minutes='0')]
    ghost = ('---\nid: DASH-GHOST-1731\nstatus: done\neffective: yes\nreview:\n---\n'
             '## REVIEW rev1958 effective: yes (5 ok / 0 wrong)\n')
    same = '---\nid: SAME-1\nstatus: done\n## REVIEW rev1 effective: no\n'
    lost, sup = lost_stats(old, [], {'DASH-GHOST-1731': ghost, 'SAME-1': same})
    ok = ([k[0] for k in sup] == ['DASH-GHOST-1731']
          and sorted(k[0] for k in lost) == ['GONE-1', 'SAME-1'])
    # good case: same job present in new stats -> neither lost nor superseded
    lost2, sup2 = lost_stats(old[:1], [dict(job='DASH-GHOST-1731', effective='yes',
                                           verified_ok='5', verified_wrong='0', minutes='3')],
                             {'DASH-GHOST-1731': ghost})
    ok = ok and lost2 == [] and sup2 == []
    print('GATE-JOBVIEWS-GHOST-2112', 'PASS' if ok else 'FAIL', 'lost=', lost, 'superseded=', sup)
    return 0 if ok else 1


def main():
    # TRANSITION BRIDGE (remove once no worker briefed before 15:26 is alive): pull old-style
    # list flips and STATS rows into the job files before regenerating the views.
    # FIX-OVERWRITE-0151 (2026-12-12 01:55 EST): the 15:26 TRANSITION BRIDGE (jobs_repair --from-list
    # --import-stats) is removed: it reset newer job files from stale list lines (HH:MM compare, no date)
    # and re-attached placeholder STATS rows. The views are generated FROM the files, never back into them.
    jl, sc, rows, stats = build()
    old_rows = set(l.strip() for l in open(P + 'CTX_JOBLIST.md') if re.match(r'^\|\s*\d+\s*\|', l))  # rows passed 9999; \d{3,4} undercounted old joblist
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
    _norm = lambda j: str(j).strip().strip('"\'').replace('>', '-')  # renamed id (B108>B109 -> B108-B109) is not a lost review
    _text_by_id = {}
    for _p in sorted(glob.glob(D + '*.md')):
        _fm0, _ = parse(_p)
        if _fm0.get('id'):
            _text_by_id[_norm(_fm0['id'])] = open(_p, errors='replace').read()
    _lost_all, _superseded = lost_stats(old_stats, stats, _text_by_id)  # 62075 ghost: superseded verdict drops named, not refused
    if _superseded:
        print('dropping superseded STATS rows (newer verdict in job file):', _superseded[:10])
    lost = [k for k in _lost_all if k[0] not in _phjobs]
    if _phjobs - {n[0] for n in sn}: print('dropping placeholder STATS rows:', sorted(_phjobs - {n[0] for n in sn})[:10])
    if lost or len(rows) < len(old_rows):
        # FIX-STATS-LOSS-1827: name the owner of each lost STATS row (from its job
        # file front matter) so the refusal is actionable, not an anonymous tuple.
        _owners = {}
        if lost:
            _want = {_norm(k[0]) for k in lost}
            for _p in sorted(glob.glob(D + '*.md')):
                _fm, _ = parse(_p)
                if _norm(_fm.get('id', '')) in _want:
                    _owners[_norm(_fm.get('id', ''))] = (
                        f"owner={_fm.get('owner') or 'none'} row={_fm.get('row', '?')} "
                        f"file=plans/jobs/ctx/{os.path.basename(_p)}")
        _named = [f"{k[0]} ({_owners.get(_norm(k[0]), 'owner=unknown, no job file with this id')})"
                  for k in lost[:5]]
        print('REFUSING to write: STATS rows would be lost or job rows lost; fix job files first',
              _named, f'joblist rows old={len(old_rows)} new={len(rows)}'); sys.exit(1)
    os.makedirs(BACK, exist_ok=True); ts = datetime.datetime.now(datetime.timezone.utc).strftime('%H%M%S')  # UTC, row 2333: no naive now() stamps
    shutil.copy(P + 'CTX_JOBLIST.md', f'{BACK}CTX_JOBLIST-{ts}.md'); shutil.copy(P + 'context/STATS.csv', f'{BACK}STATS-{ts}.csv')
    open(P + 'CTX_JOBLIST.md', 'w').write(jl); open(P + 'context/STATS.csv', 'w').write(sc)
    # FIXR-STATS-2237: no body-note rewrite loop. The views are generated FROM the job
    # files, never back into them (FIX-OVERWRITE-0151 above); the old loop rewrote the
    # first body line of hundreds of job files on every regeneration (attribution sweep).
    print('wrote both views')

if __name__ == '__main__':
    sys.exit(selftest()) if '--test' in sys.argv else main()
