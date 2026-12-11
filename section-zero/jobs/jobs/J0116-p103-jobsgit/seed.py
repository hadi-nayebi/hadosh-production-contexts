#!/usr/bin/env python3
"""P103 seed: create orphan branch muse/sz-jobs with the job system's text history in meaningful commits.
Text only (inline tree content, no blob POSTs), paced to stay far under GitHub's content-creation limits."""
import json, os, re, sys, time, datetime as dt, pathlib, importlib.util
from zoneinfo import ZoneInfo
NY = ZoneInfo('America/New_York')
H = pathlib.Path.home()
spec = importlib.util.spec_from_file_location('gh', str(H / 'workspace/custom-connectors/custom.github-pat/bin/gh.py'))
gh = importlib.util.module_from_spec(spec); spec.loader.exec_module(gh)
REPO = '/repos/hadi-nayebi/hadosh-production-contexts'; BR = 'muse/sz-jobs'; PFX = 'section-zero/jobs/'
POL = H / 'workspace/section-zero/polish'; PL = POL / 'plans'
EXTRA = {'log/TIMINGS.md': POL / 'TIMINGS.md', 'log/AGENT_LOG.md': POL / 'tldr/AGENT_LOG.md', 'DECISIONS.md': POL / 'DECISIONS.md'}
EX = re.compile(r'/(system|tools|basetree|base|new|wt\d*|wt_[^/]*|render_queue|frames|out|tmp|cache|__pycache__|try|old|pristine|scenes|site|test|applied|work)/')
EXT = ('.md', '.json', '.py', '.sh', '.txt', '.csv', '.yaml')
STATE = PL / '.sz_jobs_sync.json'
LOG = PL / 'jobs/J0116-p103-jobsgit/seed.log'

def keep(rel, size):
    if not rel.endswith(EXT) or EX.search('/' + rel): return False
    if rel.startswith(('render_queue/', 'locks/')) or rel.endswith('.lock'): return False
    if rel.endswith('.json') and size > 100_000: return False
    return size <= 300_000

def collect():
    out = {}
    for p in PL.rglob('*'):
        if p.is_file():
            rel = p.relative_to(PL).as_posix()
            if rel.startswith('.') : continue
            if keep(rel, p.stat().st_size): out[rel] = p
    for d in (PL / 'locks').glob('*'):
        if (d / 'owner').is_file(): out[f'locks/{d.name}/owner'] = d / 'owner'
    for r, p in EXTRA.items():
        if p.is_file(): out[r] = p
    return out

def api(m, path, body=None):
    for i in range(4):
        st, r = gh.call(m, REPO + path, body)
        if st == 429 or (st == 403 and 'rate' in json.dumps(r).lower()):
            sys.exit(f'rate limited {st}: hard stop')
        if st in (200, 201): return r
        if st >= 500: time.sleep(5); continue
        sys.exit(f'{m} {path} -> {st} {json.dumps(r)[:300]}')
    sys.exit('server errors')

def ledger_starts():
    s = {}
    for l in (PL / 'JOBS.md').read_text().splitlines():
        c = [x.strip() for x in l.strip().strip('|').split('|')]
        if c and re.match(r'J\d{4}$', c[0]) and len(c) > 6: s[c[0]] = (c[6], c[5], c[3])
    return s

head = None; files_sha = {}
def commit(paths, files, msg, date=None):
    global head
    tree = []
    for r in paths:
        try: txt = files[r].read_text()
        except UnicodeDecodeError: continue
        tree.append({'path': PFX + r, 'mode': '100644', 'type': 'blob', 'content': txt})
    if not tree: return
    body = {'tree': tree}
    if head: body['base_tree'] = api('GET', f'/git/commits/{head}')['tree']['sha']
    t = api('POST', '/git/trees', body)
    c = {'message': msg, 'tree': t['sha'], 'parents': [head] if head else []}
    if date:
        c['author'] = {'name': 'Muse (Ravi)', 'email': 'muse-ravi@users.noreply.github.com', 'date': date}
    nc = api('POST', '/git/commits', c)
    if head: api('PATCH', f'/git/refs/heads/{BR}', {'sha': nc['sha'], 'force': False})
    else: api('POST', '/git/refs', {'ref': f'refs/heads/{BR}', 'sha': nc['sha']})
    head = nc['sha']
    with open(LOG, 'a') as fh: fh.write(f'{head[:7]} {len(tree)} {msg.splitlines()[0]}\n')
    time.sleep(1.5)

def iso(s):
    try: return dt.datetime.strptime(s, '%Y-%m-%d %H:%M:%S').replace(tzinfo=NY).isoformat()
    except Exception: return None

def main():
    files = collect(); done = set()
    def take(pred): 
        ps = sorted(r for r in files if r not in done and pred(r)); done.update(ps); return ps
    top = lambda r: '/' not in r
    LEDGER = {'JOBS.md', 'QUEUE.md', 'LESSONS.md', 'JOBMGMT_LOG.md', 'log/TIMINGS.md', 'log/AGENT_LOG.md', 'DECISIONS.md', 'INDEX.md'}
    commit(take(lambda r: r == 'README.md'), files, 'seed: README — what the job system is, how a second Muse joins, commit conventions\n\nP103 (Hadi 2026-12-11 04:31–04:38 EST): jobs on GitHub, heavy files on Drive.')
    commit(take(lambda r: r in ('DISPATCH.md', 'ALLOCATION.md', 'STANDARDS.md', 'BRIEF.md', 'CONTEXT.md', 'PIPELINE_LESSONS.md')), files, 'seed: rules — DISPATCH, ALLOCATION (the nine lanes), STANDARDS, BRIEF, CONTEXT, PIPELINE_LESSONS')
    commit(take(lambda r: r.startswith('playbooks/')), files, 'seed: playbooks — one per job category, with targets, medians and lessons (P090 composition)')
    commit(take(lambda r: r.startswith('knowledge/')), files, 'seed: knowledge — condensed standards the playbooks load')
    commit(take(lambda r: top(r) and re.match(r'B\d{3}-\d{3}\.md$', r)), files, 'seed: beat plans per stretch (B021–B107)')
    for d, what in (('observe/', 'OBSERVE documents'), ('plan/', 'PLAN documents'), ('execute/', 'EXECUTE notes'),
                    ('verify/', 'VERIFY verdicts'), ('condensed/', 'CONDENSE reports'), ('ending/', 'ending plans'),
                    ('music-ext/', 'music extension plan'), ('b016-020/', 'B016–020 stretch notes')):
        commit(take(lambda r, d=d: r.startswith(d)), files, f'seed: {what} ({d})')
    commit(take(lambda r: top(r) and r not in LEDGER), files, 'seed: remaining plan documents (tools specs, cross-review, pulse retime)')
    commit(take(lambda r: r in LEDGER), files, 'seed: ledgers — JOBS, QUEUE, LESSONS, JOBMGMT_LOG, TIMINGS, AGENT_LOG, DECISIONS, INDEX (state at 04:4x EST 2026-12-11)')
    st = ledger_starts()
    jdirs = sorted({r.split('/')[1] for r in files if r.startswith('jobs/') and r.count('/') >= 2 and not r.startswith('jobs/pending/')})
    for jd in jdirs:
        jid = jd.split('-')[0]; info = st.get(jid)
        date = iso(info[0]) if info else None
        if not date:
            m = min((files[r].stat().st_mtime for r in files if r.startswith(f'jobs/{jd}/')), default=None)
            date = dt.datetime.fromtimestamp(m, NY).isoformat() if m else None
        pid = re.search(r'\bP\d{3}[\w-]*', info[1]).group(0) if info and re.search(r'\bP\d{3}', info[1]) else ''
        title = f'{jid} doc {pid} {info[2]}: {info[1]}' if info else f'{jd} doc: job documents'
        commit(take(lambda r, jd=jd: r.startswith(f'jobs/{jd}/')), files, f'{title[:150]}\n\nseed: job documents of {jd} (author date = job start).', date)
    commit(take(lambda r: r.startswith('jobs/pending/')), files, 'seed: pending job objectives P001–P103 (jobs/pending)')
    commit(take(lambda r: r.startswith('locks/')), files, 'seed: locks held at cut-over (one owner per fragment)')
    commit(take(lambda r: True), files, 'seed: remaining job-system text files')
    print('head', head)

if __name__ == '__main__': main()
