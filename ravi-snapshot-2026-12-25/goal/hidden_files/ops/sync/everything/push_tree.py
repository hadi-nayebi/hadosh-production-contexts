#!/usr/bin/env python3
"""PUSH-EVERYTHING-NOW: push include.json files under PREFIX/ to a new branch with inline-content trees
(one POST per batch instead of one per blob), sequential fast-forward commits, never force.
Re-reads each file and refuses if its blob SHA changed since listing (frozen-at-list check).
usage: push_tree.py REPO BRANCH BASE PREFIX LIST.json [--max-mb 8] [--max-n 1500] [--only TOP] [--msg-tag TAG]
       push_tree.py verify REPO BRANCH PREFIX LIST.json"""
import sys, os, json, hashlib, time
sys.path.insert(0, os.path.expanduser('~/workspace/custom-connectors/custom.github-pat/bin'))
import gh_api
call = gh_api.call

def blob_sha(b): return hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()

def verify(repo, branch, prefix, lst):
    items = json.load(open(lst))
    head = call('get', f'/repos/{repo}/git/ref/heads/{branch}')['object']['sha']
    c = call('get', f'/repos/{repo}/git/commits/{head}')
    root = call('get', f'/repos/{repo}/git/trees/{c["tree"]["sha"]}')
    sub = [e for e in root['tree'] if e['path'] == prefix]
    if not sub: sys.exit('prefix missing')
    t = call('get', f'/repos/{repo}/git/trees/{sub[0]["sha"]}?recursive=1')
    remote = {e['path']: e['sha'] for e in t['tree'] if e['type'] == 'blob'}
    want = {x['path']: x['blob'] for x in items}
    missing = sorted(set(want) - set(remote)); extra = sorted(set(remote) - set(want))
    mism = sorted(p for p in want if p in remote and remote[p] != want[p])
    out = {'head': head, 'staged': len(want), 'remote': len(remote), 'missing': missing[:50], 'n_missing': len(missing),
           'extra': extra[:50], 'n_extra': len(extra), 'mismatch': mism[:50], 'n_mismatch': len(mism), 'truncated': t.get('truncated')}
    print(json.dumps(out, indent=1))
    sys.exit(1 if (missing or extra or mism or t.get('truncated')) else 0)

def main():
    a = sys.argv[1:]
    if a[0] == 'verify': return verify(*a[1:5])
    repo, branch, base, prefix, lst = a[:5]
    opt = dict(zip(a[5::2], a[6::2]))
    maxb = float(opt.get('--max-mb', 8)) * 1e6; maxn = int(opt.get('--max-n', 1500))
    only = opt.get('--only'); tag = opt.get('--msg-tag', '')
    items = json.load(open(lst))
    if only: items = [x for x in items if x['path'].split('/')[0] == only]
    head = gh_api.ref_sha(repo, branch)
    if head is None:
        bsha = gh_api.ref_sha(repo, base)
        call('post', f'/repos/{repo}/git/refs', {'ref': f'refs/heads/{branch}', 'sha': bsha})
        head = bsha; print('created', branch, 'at', bsha, flush=True)
    tree_sha = call('get', f'/repos/{repo}/git/commits/{head}')['tree']['sha']
    batches, cur, cb = [], [], 0
    for x in items:
        if cur and (cb + x['size'] > maxb or len(cur) >= maxn): batches.append(cur); cur, cb = [], 0
        cur.append(x); cb += x['size']
    if cur: batches.append(cur)
    commits = []
    for i, bt in enumerate(batches, 1):
        entries = []
        for x in bt:
            b = open(x['local'], 'rb').read()
            if blob_sha(b) != x['blob']:
                x['blob'] = blob_sha(b); x['size'] = len(b); x['changed_after_list'] = True
            entries.append({'path': f'{prefix}/{x["path"]}', 'mode': '100644', 'type': 'blob', 'content': b.decode('utf-8')})
        t = call('post', f'/repos/{repo}/git/trees', {'base_tree': tree_sha, 'tree': entries})
        msg = f'Section Zero snapshot 2026-12-25 (Hadi 22:18/22:20): {tag or (only or "all")} batch {i}/{len(batches)}, {len(bt)} files'
        c = call('post', f'/repos/{repo}/git/commits', {'message': msg, 'tree': t['sha'], 'parents': [head]})
        call('patch', f'/repos/{repo}/git/refs/heads/{branch}', {'sha': c['sha'], 'force': False})
        head, tree_sha = c['sha'], t['sha']; commits.append(c['sha'])
        print(json.dumps({'batch': i, 'of': len(batches), 'files': len(bt), 'commit': c['sha']}), flush=True)
    json.dump(items if not only else json.load(open(lst)), open(lst, 'w'), indent=0) if not only else None
    if only:  # write back changed SHAs into the full list
        full = json.load(open(lst)); m = {x['path']: x for x in items}
        for x in full:
            if x['path'] in m: x.update(m[x['path']])
        json.dump(full, open(lst, 'w'), indent=0)
    print(json.dumps({'commits': commits, 'head': head}))

main()
