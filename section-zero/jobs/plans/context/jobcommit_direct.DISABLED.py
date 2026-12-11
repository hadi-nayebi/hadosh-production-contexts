#!/usr/bin/env python3
raise SystemExit("jobcommit_direct is DISABLED (GITQ-1837): use jobcommit.py, which enqueues for the pusher")
"""One commit per job step on muse/sz-jobs, under the JOB id (Hadi 15:40-15:44: git is the workplace).

  jobcommit.py <JOB-ID> "<what changed>" [--files plans/context/B036.md ...] [--author ravi|noema]

Commits, in ONE commit, straight to the shared branch (GitHub git-data API, non-force):
  * the job file  plans/jobs/ctx/<row>.md  whose front matter `id:` == JOB-ID
  * the beat file(s) named in the job's `beat:` field (B036 / B036-B039) when changed
  * any --files you pass (paths relative to plans/ or absolute under it)
Message:  <JOB-ID> <stage>/<status>: <what> (+A -D lines <files>)
          trailer lines `beat-bytes: B036.md 12034->12890` (read by jobgrowth.py)
Call it at CLAIM, after EVERY write, and at END. Noema sees each step at once.

Concurrency: if the branch moved, re-base on the new head. A job file that someone else
claimed in between is NOT overwritten (first commit wins): their copy is written locally and
the step is reported LOST. A beat file changed remotely is 3-way merged (union of both sides'
added lines), so nobody's sourced lines are lost. Never touches any other branch.
Before committing it runs the jobviews body-note and beat_fm front-matter rewrites for this job's
files, so helper rewrites land in the job's own commit (no local-only drift).
Exit 0 = committed (prints sha), 2 = nothing changed, 3 = lost to first-commit-wins, 1 = failed,
4 = refused: two or more job files share this id.
"""
import sys, os, re, glob, base64, hashlib, difflib, subprocess, tempfile, datetime
sys.path.insert(0, os.path.expanduser('~/workspace/custom-connectors/custom.github-pat/bin'))
import gh
from zoneinfo import ZoneInfo

R = '/repos/hadi-nayebi/hadosh-production-contexts'
BR = 'muse/sz-jobs'
L = os.path.expanduser('~/workspace/section-zero/polish/plans/')
PRE = 'section-zero/jobs/plans/'
LOG = L + 'context/jobcommit.log'


def blob_sha(data): return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()

def fmval(t, k):
    m = re.search(rf'^{k}: ?"?([^"\n]*)', t, re.M); return m.group(1).strip() if m else ''

def find_jobs(job_id):
    hits = [p for p in sorted(glob.glob(L + 'jobs/ctx/*.md')) if fmval(open(p).read(3000), 'id') == job_id]
    if not hits:
        p = L + 'jobs/ctx/' + job_id + '.md'
        if os.path.exists(p): hits = [p]
    return hits

def find_job(job_id):
    h = find_jobs(job_id); return h[0] if h else None

def normalize(job_path, beat_paths):
    """Run the helper rewrites (jobviews body note, beat_fm front matter) for THIS job's files
    before committing, so they land in the job's own commit instead of drifting locally."""
    sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
    try:
        import jobviews
        t = open(job_path).read(); m = re.match(r'^(---\n.*?\n---\n?)(.*)$', t, re.S)
        if m:
            fm, body = jobviews.parse(job_path); line = jobviews.state_text(fm, body)
            lines = body.splitlines(); i = next((k for k, l in enumerate(lines) if l.strip()), None)
            if i is None: new = m.group(1) + f'\n{line}\n'
            elif lines[i].strip() == line: new = t
            else:
                if re.match(r'^(done|done-partial|done-skip|duplicate-done|RUNNING|claimed|pending|deferred|skip-\S+)\b', lines[i].strip()):
                    lines[i] = line
                else:
                    lines = [line, ''] + lines
                new = m.group(1) + '\n' + '\n'.join(lines).lstrip('\n') + '\n'
            if new != t: open(job_path, 'w').write(new)
    except Exception as e:
        print(f'jobcommit: jobviews normalize skipped ({e})')
    try:
        import beat_fm
        from zoneinfo import ZoneInfo as _Z
        for bp in beat_paths:
            if '-ALT-' in bp or not re.match(r'B\d', os.path.basename(bp)): continue
            v, t, b = beat_fm.compute(bp)
            m = re.match(r'^---\n(.*?)\n---\n', t, re.S)
            cur = {}
            if m:
                for l in m.group(1).splitlines():
                    k, _, x = l.partition(':'); cur[k.strip()] = x.strip().strip('"')
            if all(str(cur.get(k)) == str(x) for k, x in v.items()): continue  # only refresh on a real change
            now = datetime.datetime.now(_Z('America/New_York')).strftime('%Y-%m-%d %H:%M')
            fm = '---\n' + '\n'.join(f'{k}: {x}' for k, x in v.items()) + f'\nupdated: "{now}"\n---\n'
            tmp = bp + '.fmtmp'; open(tmp, 'w').write(fm + b); os.replace(tmp, bp)
    except Exception as e:
        print(f'jobcommit: beat_fm normalize skipped ({e})')

def beat_files(beat):
    out = []
    m = re.findall(r'B(\d{3})([a-z]?)', beat or '')
    if len(m) == 2 and not m[0][1] and not m[1][1] and '-' in beat:
        rng = ['B%03d' % i for i in range(int(m[0][0]), int(m[1][0]) + 1)]
    else:
        rng = ['B%s%s' % x for x in m]
    for b in rng:
        p = L + 'context/' + b + '.md'
        if os.path.exists(p): out.append(p)
    return out

def head_state():
    st, ref = gh.call('GET', R + '/git/ref/heads/' + BR)
    if st != 200: raise SystemExit(f'jobcommit: cannot read {BR} ({st})')
    head = ref['object']['sha']
    st, c = gh.call('GET', R + '/git/commits/' + head)
    return head, c['tree']['sha']

def remote_file(path, ref):
    st, b = gh.call('GET', R + '/contents/' + path + '?ref=' + ref)
    if st != 200: return None
    return base64.b64decode(b['content'])

def merge3(local, base, remote):
    with tempfile.TemporaryDirectory() as d:
        for n, v in (('l', local), ('b', base), ('r', remote)):
            open(os.path.join(d, n), 'wb').write(v)
        p = subprocess.run(['git', 'merge-file', '-p', '--union', os.path.join(d, 'l'), os.path.join(d, 'b'),
                            os.path.join(d, 'r')], capture_output=True)
        return p.stdout

def counts(old, new):
    a = d = 0
    for l in difflib.unified_diff((old or b'').decode(errors='replace').splitlines(),
                                  new.decode(errors='replace').splitlines(), lineterm='', n=0):
        if l.startswith('+') and not l.startswith('+++'): a += 1
        elif l.startswith('-') and not l.startswith('---'): d += 1
    return a, d

def main(argv):
    if len(argv) < 2 or argv[0].startswith('-'):
        print(__doc__); return 1
    job_id, what = argv[0], argv[1]
    extra, author = [], 'ravi'
    i = 2
    while i < len(argv):
        if argv[i] == '--files':
            i += 1
            while i < len(argv) and not argv[i].startswith('--'):
                f = argv[i]; f = f if f.startswith('/') else (L + f[len('plans/'):] if f.startswith('plans/') else L + f)
                extra.append(os.path.realpath(f)); i += 1
            continue
        if argv[i] == '--author': author = argv[i + 1]; i += 2; continue
        i += 1
    hits = find_jobs(job_id)
    if not hits: print(f'jobcommit: no job file with id {job_id}'); return 1
    if len(hits) > 1:
        print(f'jobcommit: REFUSED - {len(hits)} job files share id {job_id}: '
              + ', '.join(os.path.relpath(h, L) for h in hits) + ' - give one a unique id first'); return 4
    jp = hits[0]
    normalize(jp, beat_files(fmval(open(jp).read(), 'beat')))
    jt = open(jp).read()
    stage, status = fmval(jt, 'stage') or '?', fmval(jt, 'status') or '?'
    paths = [jp] + beat_files(fmval(jt, 'beat')) + [p for p in extra if os.path.exists(p)]
    seen, files = set(), []
    for p in paths:
        p = os.path.realpath(p)
        if p in seen or not p.startswith(os.path.realpath(L)): continue
        seen.add(p); files.append(p)

    head, base_tree = head_state()
    base_head = head
    changes = {}          # repo path -> (local bytes, base bytes or None)
    for p in files:
        rel = PRE + os.path.relpath(p, os.path.realpath(L))
        data = open(p, 'rb').read()
        rd = remote_file(rel, head)
        if rd is not None and blob_sha(rd) == blob_sha(data): continue
        changes[rel] = (data, rd)
    if not changes: print(f'jobcommit: {job_id} nothing changed'); return 2

    lost = False
    for attempt in range(6):
        if attempt:
            st, ref = gh.call('GET', R + '/git/ref/heads/' + BR); new = ref['object']['sha']
            st, cmp = gh.call('GET', R + f'/compare/{head}...{new}')
            moved = {f['filename'] for f in cmp.get('files', [])} if st == 200 else set(changes)
            for rel in list(changes):
                if rel not in moved: continue
                data, rd_base = changes[rel]
                rnew = remote_file(rel, new) or b''
                if '/jobs/ctx/' in rel:
                    rt, lt = rnew.decode(), data.decode()
                    if fmval(rt, 'owner') and fmval(rt, 'owner') != fmval(lt, 'owner') and \
                            fmval(rt, 'status') in ('claimed', 'running', 'done', 'done-unreviewed'):
                        open(os.path.join(os.path.realpath(L), rel[len(PRE):]), 'wb').write(rnew)
                        print(f'jobcommit: LOST {rel} - {fmval(rt, "owner")} committed first ({fmval(rt, "status")}); kept theirs')
                        del changes[rel]; lost = True; continue
                    changes[rel] = (data, rnew)   # same owner: our newer state wins
                else:
                    merged = merge3(data, rd_base or b'', rnew)
                    open(os.path.join(os.path.realpath(L), rel[len(PRE):]), 'wb').write(merged)
                    changes[rel] = (merged, rnew)
            if not changes: return 3
            st, nc = gh.call('GET', R + '/git/commits/' + new); head, base_tree = new, nc['tree']['sha']
        tot_a = tot_d = 0; names = []; trailers = []
        for rel, (data, rd) in changes.items():
            a, d = counts(rd, data); tot_a += a; tot_d += d; names.append(os.path.basename(rel))
            if '/context/' in rel and rel.endswith('.md'):
                trailers.append(f'beat-bytes: {os.path.basename(rel)} {len(rd or b"")}->{len(data)} +{a} -{d}')
        msg = (f'{job_id} {stage}/{status}: {what} (+{tot_a} -{tot_d} lines {" ".join(sorted(names))})\n\n'
               + '\n'.join(trailers + [f'job: {job_id}', f'author-agent: {author}']))
        tree = [{'path': rel, 'mode': '100644', 'type': 'blob', 'content': data.decode()} for rel, (data, rd) in changes.items()]
        st, t = gh.call('POST', R + '/git/trees', {'base_tree': base_tree, 'tree': tree})
        if st not in (200, 201): print('jobcommit: tree failed', st); return 1
        now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        who = {'name': author, 'email': f'{author}@muse.section-zero', 'date': now}
        st, c = gh.call('POST', R + '/git/commits', {'message': msg, 'tree': t['sha'], 'parents': [head],
                                                     'author': who, 'committer': who})
        if st not in (200, 201): print('jobcommit: commit failed', st); return 1
        st, r = gh.call('PATCH', R + '/git/refs/heads/' + BR, {'sha': c['sha'], 'force': False})
        if st == 200:
            last = L + 'jobs/.last_pull'
            if os.path.exists(last) and open(last).read().strip() == base_head:
                open(last, 'w').write(c['sha'])
            line = f'{datetime.datetime.now(ZoneInfo("America/New_York")):%Y-%m-%d %H:%M:%S} {c["sha"][:7]} {msg.splitlines()[0]}'
            open(LOG, 'a').write(line + '\n'); print(line)
            return 3 if lost else 0
    print('jobcommit: FAILED - branch kept moving (6 tries)'); return 1

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
