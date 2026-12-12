#!/usr/bin/env python3
"""Repair the 15:19 migration (Context lane, 15:24 order hq-20261211-1524).
Found 15:22: (a) 9 job-list rows had no job file (rows written '|1716 |' or ending '...)|'
without a space, missed by the migrate regex); (b) 9 STATS rows attached to no job file
(id regex missed STYLE/SRCMAP/HAND ids, or the job's row was rewritten by a retry);
(c) 4 job ids carried their review in two files each (duplicate rows) = double count.
Result before repair: jobstats said reviewed 68 / effective 49 / wrong 13 vs STATS.csv 72 / 54 / 10.
This script: creates missing files, puts the FULL STATS row (all 19 columns) into exactly one
job file per STATS row (review: block), marks the extra duplicate rows status duplicate,
and writes a file x-<JOB>.md (row: none) for STATS rows whose job has no job-list row.
Idempotent. Never deletes a file."""
import csv, glob, os, re, sys
P = os.path.expanduser('~/workspace/section-zero/polish/plans/')
D = P + 'jobs/ctx/'
ROW = re.compile(r'^\|\s*(\d{3,4})\s*\|([^|]*)\|([^|]*)\|(.*?)\|?\s*$')
STAGE = {'REVIEW': 'verify', 'PLAN': 'plan', 'EXEC': 'execute', 'CONDENSE': 'condense'}
IDRE = re.compile(r'\b((?:CTX|REVIEW|CLOSE|CPT|CLK|STYLE|SRCMAP|HAND|G\d?|FIX)-[A-Za-z0-9>-]+|SRCMAP)\b')
STATS_COLS = None

def status_of(s):
    w = s.split()[0] if s.strip() else 'pending'
    return {'done': 'done', 'done-partial': 'done-unreviewed', 'done-skip': 'skipped',
            'duplicate-done': 'duplicate', 'skip-nobeat': 'skipped', 'skip-retired': 'skipped',
            'RUNNING': 'running', 'pending': 'pending'}.get(w, w)

def split(path):
    t = open(path).read()
    m = re.match(r'^---\n(.*?)\n---\n?(.*)$', t, re.S)
    return (m.group(1), m.group(2)) if m else ('', t)

def get(fmtext, key):
    m = re.search(rf'^{key}: ?(.*)$', fmtext, re.M)
    return m.group(1).strip().strip('"') if m else ''

def strip_review(fmtext):
    out, skip = [], False
    for l in fmtext.splitlines():
        if l.startswith('review:'): skip = True; continue
        if skip and l.startswith('  '): continue
        skip = False; out.append(l)
    return '\n'.join(out)

def set_key(fmtext, key, val):
    if re.search(rf'^{key}:', fmtext, re.M):
        return re.sub(rf'^{key}:.*$', f'{key}: {val}', fmtext, flags=re.M)
    return fmtext + f'\n{key}: {val}'

def review_block(s):
    lines = ['review:']
    for k in STATS_COLS:
        v = (s.get(k) or '').replace('\n', ' ').replace('"', "'")
        lines.append(f'  {k}: "{v}"')
    # short aliases jobstats.py already reads
    lines += [f'  ok: "{s.get("verified_ok") or 0}"', f'  wrong: "{s.get("verified_wrong") or 0}"']
    return '\n'.join(lines)

def write(path, fmtext, body):
    open(path, 'w').write('---\n' + fmtext.strip('\n') + '\n---\n' + body)

def main():
    global STATS_COLS
    rd = csv.DictReader(open(P + 'context/STATS.csv'))
    STATS_COLS = rd.fieldnames
    stats = list(rd)
    created = 0
    for line in open(P + 'CTX_JOBLIST.md'):
        m = ROW.match(line)
        if not m: continue
        row, beat, fam, state = [x.strip() for x in m.groups()]
        row = row.zfill(4)
        path = f'{D}{row}.md'
        if os.path.exists(path): continue
        ids = IDRE.findall(state)
        jid = ids[0] if ids else f'CTX-{fam}-{beat}'
        t = re.search(r'\b(\d{1,2}:\d{2})\b', state)
        st = status_of(state)
        fmt = (f'id: {jid}\nrow: {row}\nbeat: "{beat}"\nfamily: {fam}\nstage: {STAGE.get(fam, "observe")}\n'
               f'status: {st}\nowner: {"ravi" if st in ("running", "done", "done-unreviewed") else ""}\n'
               f'updated: "2026-12-11 {t.group(1) if t else ""}"\nattempts: {state.count("timed-out") + (1 if st != "pending" else 0)}\n'
               f'report: {"plans/context/reports/" + jid + ".md" if os.path.exists(P + "context/reports/" + jid + ".md") else ""}')
        write(path, fmt, f'\n{state}\n'); created += 1
    files = {}
    for p in sorted(glob.glob(D + '*.md')):
        fmt, body = split(p); files[p] = [fmt, body]
    # drop every review block, then re-attach exactly one per STATS row
    for p in files: files[p][0] = strip_review(files[p][0])
    used, attached, orphans, dups = set(), 0, [], []
    def worker_rows(job):
        exact = [p for p, (f, b) in files.items() if get(f, 'id') == job and p not in used]
        if exact: return exact
        return [p for p, (f, b) in files.items() if get(f, 'family') != 'REVIEW' and re.search(rf'(?<![\w-]){re.escape(job)}(?![\w-])', b) and p not in used]
    for s in stats:
        cands = worker_rows(s['job'])
        if s['job'].startswith('REVIEW-'):
            cands = cands or [p for p, (f, b) in files.items() if get(f, 'id') == s['job'][7:] and p not in used]
        if not cands:
            p = f"{D}x-{re.sub(r'[^A-Za-z0-9-]', '_', s['job'])}.md"
            fmt = (f'id: {s["job"]}\nrow: none\nbeat: "{s["beat"]}"\nfamily: {s["pass"]}\nstage: {"verify" if s["pass"] == "REVIEW" else "observe"}\n'
                   f'status: done\nowner: ravi\nupdated: "2026-12-11 {s["end"][:5]}"\nattempts: 1\n'
                   f'report: {"plans/context/reports/" + s["job"] + ".md" if os.path.exists(P + "context/reports/" + s["job"] + ".md") else ""}\n'
                   f'note: "STATS row with no job-list row (row rewritten by a retry or never added)"')
            files[p] = [fmt, '\n(created by jobs_repair.py 2026-12-11)\n']; cands = [p]; orphans.append(s['job'])
        p = cands[0]
        files[p][0] = files[p][0].rstrip('\n') + '\n' + review_block(s)
        if get(files[p][0], 'status') in ('done-unreviewed', 'running', 'pending', ''):
            files[p][0] = set_key(files[p][0], 'status', 'done')
        used.add(p); attached += 1
        # other rows with the same id that are plain done = duplicate rows of this job
        for q in cands[1:]:
            if get(files[q][0], 'id') == s['job'] and get(files[q][0], 'status') == 'done':
                files[q][0] = set_key(files[q][0], 'status', 'duplicate')
                files[q][0] = set_key(files[q][0], 'duplicate_of', f'"{get(files[p][0], "row")}"')
                dups.append(os.path.basename(q))
    for p, (f, b) in files.items(): write(p, f, b)
    print(f'created {created} missing row files · attached {attached}/{len(stats)} STATS rows · '
          f'orphan STATS files {len(orphans)} {orphans} · duplicates marked {len(dups)} {dups}')

def from_list():
    """RETIRED by FIX-OVERWRITE-0151 (2026-12-12 01:55 EST): this bridge compared only HH:MM
    (no date), so yesterday's list lines beat today's files and reset 3093 (01:12:56) and 2161
    (01:43:54) to pending with the body replaced by one list line. CTX_JOBLIST.md is a generated
    VIEW of the job files; it is never newer than a file. Kept only for the record."""
    print('from-list: RETIRED (FIX-OVERWRITE-0151) — the list is a view of the job files, never a source'); return
    """BRIDGE (until every writer uses job files): copy state changes made in CTX_JOBLIST.md
    since migration into the job files. Never removes a review block; a reviewed job stays done."""
    changed = []
    for line in open(P + 'CTX_JOBLIST.md'):
        m = ROW.match(line)
        if not m: continue
        row, beat, fam, state = [x.strip() for x in m.groups()]
        path = f'{D}{row.zfill(4)}.md'
        if not os.path.exists(path): continue
        fmt, body = split(path)
        note = next((l.strip() for l in body.splitlines() if l.strip()), '')
        if ' '.join(note.split()) == ' '.join(state.split()): continue
        st = status_of(state)
        if 'review:' in fmt and get(fmt, 'status') == 'done': continue
        # front matter wins: never let a list line override a Noema claim or a newer file state
        if get(fmt, 'owner') == 'noema': continue
        tl = re.search(r'\b(\d{1,2}:\d{2})\b', state)
        fu = get(fmt, 'updated').replace(' EST', '')[-5:]
        if not tl or (fu and tl.group(1).zfill(5) <= fu): continue
        ids = IDRE.findall(state)
        if ids and st in ('running', 'done', 'done-unreviewed'): fmt = set_key(fmt, 'id', ids[0])
        t = re.search(r'\b(\d{1,2}:\d{2})\b', state)
        fmt = set_key(fmt, 'status', st)
        if t: fmt = set_key(fmt, 'updated', f'"2026-12-11 {t.group(1).zfill(5)}"')
        if st == 'running': fmt = set_key(fmt, 'attempts', str(int(get(fmt, 'attempts') or 0) + 1))
        write(path, fmt, f'\n{state}\n'); changed.append(row)
    print(f'from-list: {len(changed)} job files updated {changed[:30]}')

def import_stats():
    """RETIRED by FIX-OVERWRITE-0151: re-attached placeholder STATS rows (SKEL-B097a -> 3576, 3x)
    after reviewers/TLDR removed them. Review blocks are written by reviewers into job files only."""
    print('import-stats: RETIRED (FIX-OVERWRITE-0151) — STATS.csv is a view, never a source'); return
    """BRIDGE: a STATS.csv row written the old way (by a worker briefed before 15:26) whose job
    has no review block in any job file gets attached. Never strips or overwrites a review block."""
    global STATS_COLS
    rd = csv.DictReader(open(P + 'context/STATS.csv')); STATS_COLS = rd.fieldnames
    files = {p: list(split(p)) for p in sorted(glob.glob(D + '*.md'))}
    have = set()
    for p, (f, b) in files.items():
        if 'review:' in f:
            m = re.search(r'^  job: "?([^"\n]*)', f, re.M); have.add(m.group(1) if m else get(f, 'id'))
    added = []
    for s in rd:
        if s['job'] in have: continue
        c = [p for p, (f, b) in files.items() if get(f, 'id') == s['job'] and 'review:' not in f] or \
            [p for p, (f, b) in files.items() if get(f, 'family') != 'REVIEW' and 'review:' not in f and re.search(rf'(?<![\w-]){re.escape(s["job"])}(?![\w-])', b)]
        if not c: print('import-stats: no job file for', s['job']); continue
        f, b = files[c[0]]
        f = f.rstrip('\n') + '\n' + review_block(s)
        if get(f, 'status') in ('done-unreviewed', 'running', 'pending', 'claimed', ''): f = set_key(f, 'status', 'done')
        write(c[0], f, b); files[c[0]] = [f, b]; have.add(s['job']); added.append(s['job'])
    print(f'import-stats: {len(added)} attached {added}')

if __name__ == '__main__':
    if '--from-list' in sys.argv: from_list()
    if '--import-stats' in sys.argv: import_stats()
    if not ({'--from-list', '--import-stats'} & set(sys.argv)):
        # FIX-OVERWRITE-0151: main() rewrites EVERY job file from the list/STATS views; one-off 15:19 migration only
        if '--force-migration' not in sys.argv: print('jobs_repair main: refused (one-off migration; pass --force-migration)'); sys.exit(1)
        main()
