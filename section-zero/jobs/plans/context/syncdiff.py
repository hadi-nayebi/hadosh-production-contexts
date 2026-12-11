#!/usr/bin/env python3
"""Is muse/sz-jobs an exact online copy of the local TEXT working state in plans/?

  syncdiff.py                 per-folder counts: same / different / missing (local vs GitHub)
  syncdiff.py --list          also print every differing / missing path
  syncdiff.py --push [--id SWEEP-SYNC] [--author ravi|noema] [--dry] [--max-files N]
                              push every differing + missing file in ONE commit (Git Data API,
                              non-force). A differing file whose LAST REMOTE COMMIT is newer than
                              the local file's mtime is NOT overwritten (someone else wrote it
                              after us, e.g. Noema) - it is reported as REMOTE-NEWER and kept.
                              --max-files N caps the push to the N oldest drift files (by mtime);
                              the rest drains on the next run. A file edited after the last branch
                              commit skips the per-file lookup (one call saved per file).
  syncdiff.py --json          machine output (for TLDR / dashboard)

Scope (text only; heavy files belong on Drive):
  jobs/ctx/  context/ (+ context/reports/)  playbooks/  knowledge/  hq/  plan/  condensed/
  and top-level *.md in plans/.  Extensions: md json csv py txt yaml yml.  Files > 1 MB skipped.
  Excluded: locks, logs, __pycache__, bak-corrupt*, .sz_jobs*, _archive-*, frames/, observe/,
  review/, verify/, music-ext/, jobs/<other>/ (render/frame folders).
Commit author AND committer are 'Muse (Ravi)' / 'Muse (Noema)' - never the token owner.
Exit: 0 in sync (or push ok), 4 drift remains, 1 error.
"""
import sys, os, re, json, glob, base64, hashlib, datetime
sys.path.insert(0, os.path.expanduser('~/workspace/custom-connectors/custom.github-pat/bin'))
import gh

R = '/repos/hadi-nayebi/hadosh-production-contexts'
BR = 'muse/sz-jobs'
L = os.path.expanduser('~/workspace/section-zero/polish/plans/')
PRE = 'section-zero/jobs/plans/'
FOLDERS = ['jobs/ctx/', 'context/', 'playbooks/', 'knowledge/', 'hq/', 'plan/', 'condensed/']
EXT = {'.md', '.json', '.csv', '.py', '.txt', '.yaml', '.yml'}
MAXB = 1_000_000
AUTH = {'ravi': ('Muse (Ravi)', 'ravi@muse.local'), 'noema': ('Muse (Noema)', 'noema@muse.local')}


def blob_sha(data): return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()


def included(rel):
    base = os.path.basename(rel)
    if base.startswith('.') or '__pycache__' in rel or 'bak-corrupt' in rel: return False
    if os.path.splitext(base)[1].lower() not in EXT: return False
    if base.endswith('.lock'): return False
    return True


def local_files():
    out = {}
    for f in FOLDERS:
        for p in glob.glob(L + f + '**/*', recursive=True):
            if not os.path.isfile(p): continue
            rel = os.path.relpath(p, L)
            if included(rel) and os.path.getsize(p) <= MAXB: out[rel] = p
    for p in glob.glob(L + '*.md'):
        if os.path.getsize(p) <= MAXB: out[os.path.basename(p)] = p
    return out


def folder_of(rel):
    for f in FOLDERS:
        if rel.startswith(f): return f
    return '(top)'


def remote_tree():
    st, ref = gh.call('GET', R + '/git/ref/heads/' + BR)
    if st != 200: raise SystemExit(f'syncdiff: cannot read {BR} ({st})')
    head = ref['object']['sha']
    st, c = gh.call('GET', R + '/git/commits/' + head)
    st, t = gh.call('GET', R + '/git/trees/' + c['tree']['sha'] + '?recursive=1')
    if st != 200 or t.get('truncated'): raise SystemExit('syncdiff: tree read failed or truncated')
    rem = {e['path'][len(PRE):]: e['sha'] for e in t['tree'] if e['type'] == 'blob' and e['path'].startswith(PRE)}
    return head, c['tree']['sha'], rem


def compare():
    head, tree, rem = remote_tree()
    loc = local_files()
    res = {}
    diff, miss = [], []
    for rel, p in sorted(loc.items()):
        f = folder_of(rel); r = res.setdefault(f, {'local': 0, 'same': 0, 'different': 0, 'missing': 0})
        r['local'] += 1
        if rel not in rem: r['missing'] += 1; miss.append(rel)
        elif rem[rel] == blob_sha(open(p, 'rb').read()): r['same'] += 1
        else: r['different'] += 1; diff.append(rel)
    return head, tree, rem, loc, res, diff, miss


def last_remote_commit_time(rel):
    st, cs = gh.call('GET', R + f'/commits?sha={BR}&path={PRE + rel}&per_page=1')
    if st != 200 or not cs: return None, None
    c = cs[0]
    t = c['commit']['committer']['date']
    if c['commit']['message'].startswith('SWEEP'):   # our own sync wrote it (maybe from an older read): not someone else's newer work
        return None, c['sha'][:7]
    return datetime.datetime.fromisoformat(t.replace('Z', '+00:00')).timestamp(), c['sha'][:7]


def push(head, base_tree, loc, diff, miss, job_id, author, dry, settle=120):
    kept, send = [], []
    now_ts = datetime.datetime.now().timestamp()
    inflight = [r for r in diff + miss if now_ts - os.path.getmtime(loc[r]) < settle]
    for rel in inflight: kept.append((rel, '-', 'in-flight', f'touched <{settle}s ago; its own job commits it'))
    diff = [r for r in diff if r not in inflight]; miss = [r for r in miss if r not in inflight]
    # One call: last branch commit time. A local file edited after it is newer than
    # anything remote can hold, so it needs no per-file lookup (ACT-1825: 18:17 run
    # timed out at 400s doing one lookup per drift file).
    head_t = None
    st, hc = gh.call('GET', R + '/git/commits/' + head)
    if st == 200:
        head_t = datetime.datetime.fromisoformat(hc['committer']['date'].replace('Z', '+00:00')).timestamp()
    for rel in diff:
        mt = os.path.getmtime(loc[rel])
        if head_t and mt > head_t + 1:
            send.append(rel); continue
        rt, rsha = last_remote_commit_time(rel)
        if rt and rt > mt + 1:
            kept.append((rel, rsha, datetime.datetime.fromtimestamp(rt, datetime.timezone.utc).strftime('%H:%M:%SZ'),
                         datetime.datetime.fromtimestamp(mt, datetime.timezone.utc).strftime('%H:%M:%SZ')))
        else: send.append(rel)
    send += miss
    if dry or not send:
        return None, send, kept
    items = []
    for rel in send:
        data = open(loc[rel], 'rb').read()
        st, b = gh.call('POST', R + '/git/blobs', {'content': base64.b64encode(data).decode(), 'encoding': 'base64'})
        if st != 201: raise SystemExit(f'syncdiff: blob failed {rel} {st}')
        items.append({'path': PRE + rel, 'mode': '100644', 'type': 'blob', 'sha': b['sha']})
    name, email = AUTH[author]
    for attempt in range(8):
        if attempt:   # branch moved (other jobs commit every few seconds): re-base on the new head;
            st, ref = gh.call('GET', R + '/git/ref/heads/' + BR); new = ref['object']['sha']
            st, cmp = gh.call('GET', R + f'/compare/{head}...{new}')
            moved = {f['filename'] for f in cmp.get('files', [])} if st == 200 else None
            if moved is None: raise SystemExit('syncdiff: cannot compare moved branch; re-run')
            for it in list(items):           # someone committed this path after our snapshot: theirs wins
                if it['path'] in moved:
                    items.remove(it); rel = it['path'][len(PRE):]; send.remove(rel)
                    kept.append((rel, new[:7], 'meanwhile', 'local'))
            st, cc = gh.call('GET', R + '/git/commits/' + new)
            head, base_tree = new, cc['tree']['sha']
        if not items: return None, send, kept
        trees = []
        for i in range(0, len(items), 400):          # chain trees in chunks to stay under payload limits
            st, t = gh.call('POST', R + '/git/trees', {'base_tree': (trees[-1] if trees else base_tree), 'tree': items[i:i + 400]})
            if st != 201: raise SystemExit(f'syncdiff: tree failed {st} {t}')
            trees.append(t['sha'])
        now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        by = {}
        for rel in send: by[folder_of(rel)] = by.get(folder_of(rel), 0) + 1
        msg = (f'{job_id} sync/done: push local drift to GitHub - {len(send)} files ' +
               ' '.join(f'{k}{v}' for k, v in sorted(by.items())) +
               f'\n\njob: {job_id}\nauthor-agent: {author}\nremote-newer kept: {len(kept)}\n')
        st, c = gh.call('POST', R + '/git/commits', {'message': msg, 'tree': trees[-1], 'parents': [head],
                                                      'author': {'name': name, 'email': email, 'date': now},
                                                      'committer': {'name': name, 'email': email, 'date': now}})
        if st != 201: raise SystemExit(f'syncdiff: commit failed {st} {c}')
        st, r = gh.call('PATCH', R + '/git/refs/heads/' + BR, {'sha': c['sha'], 'force': False})
        if st == 200: break
    else:
        raise SystemExit('syncdiff: ref update kept failing (branch moving); re-run')
    st, chk = gh.call('GET', R + '/git/commits/' + c['sha'])
    a = chk['author']['name']; cm = chk['committer']['name']
    if 'Hadi' in a or 'Hadi' in cm: raise SystemExit(f'syncdiff: AUTHOR WRONG {a}/{cm}')
    return (c['sha'], a, cm), send, kept


def main(a):
    if '--push' in a and '--i-know-direct' not in a:
        print('syncdiff: --push is DISABLED (GITQ-1837). The pusher (context/pusher.py) sweeps drift every cycle; '
              'agents enqueue via jobcommit.py. Read-only modes still work.'); return 1
    head, tree, rem, loc, res, diff, miss = compare()
    if '--push' in a:
        job_id = a[a.index('--id') + 1] if '--id' in a else 'SWEEP-SYNC'
        author = a[a.index('--author') + 1] if '--author' in a else 'ravi'
        if '--max-files' in a:   # ACT-1825: cap the batch so the push fits the 400s cron cap;
            n = int(a[a.index('--max-files') + 1])   # oldest drift first, rest drains next run
            capped = sorted(diff + miss, key=lambda r: os.path.getmtime(loc[r]))[:n]
            diff = [r for r in capped if r in diff]; miss = [r for r in capped if r in miss]
            print(f'push: capped to {n} oldest drift files this run')
        done, send, kept = push(head, tree, loc, diff, miss, job_id, author, '--dry' in a)
        print(f'push: {"DRY " if "--dry" in a else ""}{len(send)} files' + (f' -> commit {done[0][:7]} author {done[1]} committer {done[2]}' if done else ''))
        for k in kept: print(f'  KEPT REMOTE: {k[0]} ({k[1]} {k[2]} | {k[3]})')
        if done: head, tree, rem, loc, res, diff, miss = compare()
    if '--json' in a:
        print(json.dumps({'head': head, 'folders': res, 'different': diff, 'missing': miss})); return 0 if not (diff or miss) else 4
    print(f'muse/sz-jobs @ {head[:7]} vs local plans/  (text only)')
    print(f'{"folder":14} {"local":>6} {"same":>6} {"diff":>6} {"miss":>6}')
    for f, r in sorted(res.items()):
        print(f'{f:14} {r["local"]:6} {r["same"]:6} {r["different"]:6} {r["missing"]:6}')
    tot = {k: sum(r[k] for r in res.values()) for k in ('local', 'same', 'different', 'missing')}
    print(f'{"TOTAL":14} {tot["local"]:6} {tot["same"]:6} {tot["different"]:6} {tot["missing"]:6}')
    if '--list' in a:
        for p in diff: print('  DIFF', p)
        for p in miss: print('  MISS', p)
    return 0 if not (diff or miss) else 4


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
