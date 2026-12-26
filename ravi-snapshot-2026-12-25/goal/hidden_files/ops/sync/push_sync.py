#!/usr/bin/env python3
"""Daily sync helper (Dec 23, 2026). Stages a frozen copy of every file, then pushes the
staged copies with gh_api.py commit and verifies remote blob SHAs against the staged copies.
Fixes from the first sync: (1) lists are read as JSON / splitlines, so the last entry is never
dropped; (2) ':' in a path breaks gh_api's local:repo split, so staged local names and repo
paths replace ':' with '-'.
usage: push_sync.py REPO BRANCH BASE MSG LIST.json [--dry-run] | verify REPO BRANCH LIST.json"""
import sys, os, json, shutil, hashlib, re, subprocess
GH = os.path.expanduser('~/workspace/custom-connectors/custom.github-pat/bin/gh_api.py')
SECRET = re.compile(r'(gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY|xox[baprs]-[A-Za-z0-9-]{10,}|(?i:(api[_-]?key|secret|token|password)\s*[=:]\s*["\'][A-Za-z0-9_\-:.]{16,}["\']))')
def blob_sha(p):
    b = open(p, 'rb').read(); return hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()
def stage(pairs, sdir):
    os.makedirs(sdir, exist_ok=True); out = []
    for i, (local, rpath) in enumerate(pairs):
        rpath = rpath.replace(':', '-')
        dst = os.path.join(sdir, '%04d_%s' % (i, os.path.basename(local).replace(':', '-')))
        shutil.copyfile(local, dst)
        try:
            hit = SECRET.search(open(dst, encoding='utf-8', errors='ignore').read())
        except Exception: hit = None
        if hit: sys.exit('SECRET-LIKE VALUE in %s (pattern at offset %d) — stop' % (local, hit.start()))
        assert ':' not in dst and ':' not in rpath
        out.append((dst, rpath, blob_sha(dst)))
    return out
def main():
    a = sys.argv[1:]
    if a[0] == 'verify':
        repo, branch, lst = a[1:4]
        staged = json.load(open(lst))
        ref = json.loads(subprocess.check_output([sys.executable, GH, 'get', f'/repos/{repo}/git/ref/heads/{branch}']))
        head = ref['object']['sha']
        c = json.loads(subprocess.check_output([sys.executable, GH, 'get', f'/repos/{repo}/git/commits/{head}']))
        t = json.loads(subprocess.check_output([sys.executable, GH, 'get', f'/repos/{repo}/git/trees/{c["tree"]["sha"]}?recursive=1']))
        remote = {e['path']: e['sha'] for e in t['tree'] if e['type'] == 'blob'}
        bad = [(r, s, remote.get(r)) for _, r, s in staged if remote.get(r) != s]
        print(json.dumps({'head': head, 'checked': len(staged), 'mismatch': bad, 'tree_blobs': len(remote), 'truncated': t.get('truncated')}))
        sys.exit(1 if bad else 0)
    repo, branch, base, msg, lst = a[:5]; dry = '--dry-run' in a
    pairs = json.load(open(lst))
    sdir = os.path.join(os.path.dirname(os.path.abspath(lst)), 'staged-' + repo.split('/')[-1])
    shutil.rmtree(sdir, ignore_errors=True)
    staged = stage(pairs, sdir)
    json.dump(staged, open(sdir + '.json', 'w'), indent=0)
    cmd = [sys.executable, GH, 'commit', '--repo', repo, '--branch', branch, '--base', base, '-m', msg]
    for d, r, _ in staged: cmd += ['--file', f'{d}:{r}']
    print('files', len(staged), 'last', staged[-1][1], 'colon-mapped', [r for (l, r0), (_, r, _) in zip(pairs, staged) if ':' in r0])
    if dry: print('DRY RUN — not pushed'); return
    subprocess.check_call(cmd)
main()
