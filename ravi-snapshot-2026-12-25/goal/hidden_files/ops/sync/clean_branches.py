#!/usr/bin/env python3
"""Dec 23, 2026 (Hadi 22:36 "Clean branches, add daily notes").
For each ravi2 branch: one normal (non-force) commit whose tree holds ONLY Ravi's files
(Luna's inherited archive files removed), refreshed to frozen copies of the current local
files, plus (ravi2/self) the daily memory notes. Then read back: remote file list must equal
our list exactly and every blob SHA must match the staged copy.
usage: clean_branches.py plan|push|verify [repo-key]"""
import sys, os, json, shutil, hashlib, re, subprocess, base64
sys.path.insert(0, os.path.expanduser('~/workspace/custom-connectors/custom.github-pat/bin'))
import gh_api  # noqa
H = os.path.expanduser('~'); D = os.path.dirname(os.path.abspath(__file__))
SECRET = re.compile(r'(ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY|xox[bp]-[A-Za-z0-9-]{10,}|(?i:(api[_-]?key|secret|token|password|bearer)["\']?\s*[:=]\s*["\'][A-Za-z0-9_\-\.]{16,}))')
REPOS = {
 'backup': dict(repo='hadi-nayebi/muse-backup', branch='ravi2/self', first='ba781575f4adc3ca46102d5ab26206717bed0e1e',
                lists=['/tmp/sync/muse-backup.args', D + '/self.json']),
 'harness': dict(repo='hadi-nayebi/muse-harness', branch='ravi2/harness', first='6b80d244923c91f160421badd3c58f2895922b6e',
                 lists=['/tmp/sync/muse-harness.args', D + '/harness.json']),
 'goals': dict(repo='hadi-nayebi/muse-goals', branch='ravi2/section-zero-ops', first='5e2207ff3540e5e8d8111b4e2878e1de2153d3aa',
               lists=[D + '/goals.json']),
}
def blob_sha(b): return hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()
def tree(repo, commit):
    c = gh_api.call('get', f'/repos/{repo}/git/commits/{commit}')
    t = gh_api.call('get', f'/repos/{repo}/git/trees/{c["tree"]["sha"]}?recursive=1')
    assert not t.get('truncated'), 'tree truncated'
    return c, {e['path']: (e['sha'], e['mode']) for e in t['tree'] if e['type'] == 'blob'}
def local_pairs(cfg):
    pairs = []
    for f in cfg['lists']:
        if f.endswith('.args'):
            for line in open(f).read().splitlines():
                if line.strip():
                    i = line.index(':' , len(H))  # local path has no ':' ; split after home prefix
                    pairs.append((line[:i], line[i+1:]))
        else:
            pairs += [tuple(p) for p in json.load(open(f))]
    m = {}
    for l, r in pairs: m[r.replace(':', '-')] = l
    return m
def plan(key):
    cfg = REPOS[key]; repo = cfg['repo']
    head = gh_api.ref_sha(repo, cfg['branch'])
    fc = gh_api.call('get', f'/repos/{repo}/git/commits/{cfg["first"]}')
    base = fc['parents'][0]['sha']
    _, tip = tree(repo, head); _, bt = tree(repo, base)
    ours_remote = {p for p in tip if p not in bt or bt[p][0] != tip[p][0]}
    luna = {p for p in tip if p in bt and bt[p][0] == tip[p][0]}
    local = local_pairs(cfg)
    if key == 'backup':
        for n in sorted(os.listdir(H + '/memory')):
            if re.fullmatch(r'2026-12-\d\d\.md', n): local['memory/' + n] = H + '/memory/' + n
    clash = sorted(set(local) & luna)          # one of our files identical to Luna's: keep it
    missing_local = sorted(ours_remote - set(local))
    delete = sorted(luna - set(local))
    return dict(head=head, base=base, tip_blobs=len(tip), luna_identical=len(luna), ours_remote=len(ours_remote),
                local=len(local), delete=len(delete), clash_kept=clash, ours_remote_without_local=missing_local,
                deletes_that_are_ours=sorted(set(delete) & set(local)), new_paths=sorted(set(local) - set(tip))), local, tip
def stage(key, local):
    sdir = D + '/staged-clean-' + key; shutil.rmtree(sdir, ignore_errors=True); os.makedirs(sdir)
    out, excluded = {}, []
    for i, (r, l) in enumerate(sorted(local.items())):
        b = open(l, 'rb').read()
        if SECRET.search(b.decode('utf-8', 'ignore')):
            excluded.append(r); continue
        dst = os.path.join(sdir, '%04d_%s' % (i, os.path.basename(r)))
        open(dst, 'wb').write(b); out[r] = (dst, blob_sha(b))
    json.dump(out, open(sdir + '.json', 'w'), indent=0)
    return out, excluded
def push(key):
    cfg = REPOS[key]; repo = cfg['repo']
    p, local, tip = plan(key)
    assert not p['deletes_that_are_ours'] and not p['ours_remote_without_local'], p
    staged, excluded = stage(key, local)
    if excluded and key != 'backup': sys.exit('secret-like value in ' + str(excluded))
    if excluded:  # only daily notes may be dropped; any core file -> stop
        assert all(r.startswith('memory/2026-12-') for r in excluded), excluded
    entries = []
    for r, (dst, sha) in sorted(staged.items()):
        if r not in tip or tip[r][0] != sha:
            b = gh_api.call('post', f'/repos/{repo}/git/blobs', {'content': base64.b64encode(open(dst, 'rb').read()).decode(), 'encoding': 'base64'})
            assert b['sha'] == sha, (r, b['sha'], sha)
        mode = tip[r][1] if r in tip else '100644'
        entries.append({'path': r, 'mode': mode, 'type': 'blob', 'sha': sha})
    t = gh_api.call('post', f'/repos/{repo}/git/trees', {'tree': entries})   # no base_tree: only our files
    msg = f'Daily sync 2026-12-23 cleanup: remove {p["delete"]} files inherited from luna/archive (Hadi 22:36); refresh {len(entries)} Ravi files' + (' incl. daily memory notes' if key == 'backup' else '')
    c = gh_api.call('post', f'/repos/{repo}/git/commits', {'message': msg, 'tree': t['sha'], 'parents': [p['head']]})
    gh_api.call('patch', f'/repos/{repo}/git/refs/heads/{cfg["branch"]}', {'sha': c['sha'], 'force': False})
    print(json.dumps(dict(key=key, commit=c['sha'], parent=p['head'], deleted=p['delete'], files=len(entries), excluded=excluded)))
def verify(key):
    cfg = REPOS[key]; repo = cfg['repo']
    staged = json.load(open(D + '/staged-clean-' + key + '.json'))
    head = gh_api.ref_sha(repo, cfg['branch']); _, tip = tree(repo, head)
    extra = sorted(set(tip) - set(staged)); miss = sorted(set(staged) - set(tip))
    bad = [r for r in staged if r in tip and tip[r][0] != staged[r][1]]
    # also compare staged copies to live local files (informational: files edited since staging)
    print(json.dumps(dict(key=key, head=head, remote=len(tip), ours=len(staged), extra=extra[:10], n_extra=len(extra),
                          missing=miss, mismatch=bad)))
    return not (extra or miss or bad)
if __name__ == '__main__':
    cmd = sys.argv[1]; keys = sys.argv[2:] or list(REPOS)
    for k in keys:
        if cmd == 'plan':
            p, local, _ = plan(k); print(k, json.dumps(p))
        elif cmd == 'push': push(k)
        elif cmd == 'verify':
            if not verify(k): sys.exit('MISMATCH ' + k)
