#!/usr/bin/env python3
"""One file per job with YAML front matter (Hadi 2026-12-11 15:19).
Reads CTX_JOBLIST.md rows + STATS.csv, writes plans/jobs/ctx/<row>.md.
Front matter is the single source of truth for job state; jobstats.py reads only it.
Re-runnable: never overwrites a job file that already exists unless --force."""
import csv, os, re, sys
P = os.path.expanduser('~/workspace/section-zero/polish/plans/')
OUT = P + 'jobs/ctx/'
os.makedirs(OUT, exist_ok=True)
force = '--force' in sys.argv
stats = {}
for r in csv.DictReader(open(P + 'context/STATS.csv')):
    stats.setdefault(r['job'], r)
STAGE = {'REVIEW': 'verify', 'PLAN': 'plan', 'EXEC': 'execute', 'CONDENSE': 'condense'}
def status_of(s):
    w = s.split()[0] if s else 'pending'
    return {'done': 'done', 'done-partial': 'done-unreviewed', 'done-skip': 'skipped',
            'duplicate-done': 'duplicate', 'skip-nobeat': 'skipped', 'RUNNING': 'running',
            'pending': 'pending'}.get(w, w)
n = 0
for line in open(P + 'CTX_JOBLIST.md'):
    m = re.match(r'^\| (\d{4}) \| ([^|]*) \| ([^|]*) \| (.*) \|\s*$', line)
    if not m: continue
    row, beat, fam, state = [x.strip() for x in m.groups()]
    path = f'{OUT}{row}.md'
    if os.path.exists(path) and not force: continue
    ids = re.findall(r'\b((?:CTX|REVIEW|CLOSE|CPT|CLK|G\d?|SRCMAP|FIX)-[A-Za-z0-9-]+)', state)
    jid = ids[0] if ids else f'CTX-{fam}-{beat}'
    t = re.search(r'\b(\d{1,2}:\d{2})\b', state)
    st = status_of(state)
    s = stats.get(jid) or stats.get(jid.replace('REVIEW-', ''))
    rev = ''
    if s and st != 'running':
        rev = (f"review:\n  reviewer: {s['reviewer']}\n  ok: {s['verified_ok'] or 0}\n"
               f"  wrong: {s['verified_wrong'] or 0}\n  effective: {s['effective']}\n"
               f"  sourced_items: {s['sourced_items'] or 0}\n  minutes: {s['minutes']}\n")
    fm = (f"---\nid: {jid}\nrow: {row}\nbeat: \"{beat}\"\nfamily: {fam}\n"
          f"stage: {STAGE.get(fam, 'observe')}\nstatus: {st}\n"
          f"owner: {'ravi' if st in ('running','done','done-unreviewed') else ''}\n"
          f"updated: \"2026-12-11 {t.group(1) if t else ''}\"\nattempts: {state.count('timed-out') + (1 if st != 'pending' else 0)}\n"
          f"report: {'plans/context/reports/' + jid + '.md' if os.path.exists(P + 'context/reports/' + jid + '.md') else ''}\n"
          f"{rev}---\n")
    open(path, 'w').write(fm + f"\n{state}\n")
    n += 1
print('wrote', n, 'job files to', OUT)
