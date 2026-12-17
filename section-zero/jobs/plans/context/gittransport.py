#!/usr/bin/env python3
"""GIT-TRANSPORT-0010 (Hadi 2026-12-17 00:07: "who the fuck has git as a bottleneck").

Root cause: the pusher spoke to muse/sz-jobs only through the GitHub REST API -- one GET per
ref/commit/tree/blob read plus POST tree/commit + PATCH ref per batch. Ravi and Noema share one
token, and at 00:03:36 EST the git-data GET pool hit 0 (CALLERS.log: GET remaining 1471 -> 0 in
~2 min while core still showed 4887), so the pusher paused ~50 min and every mint/commit waited.

GitAPI is a drop-in for pusher.API: same call shape api(method, path, body) -> (code, json), same
endpoints the pusher and branchsync use, but served from a dedicated local bare repo kept fresh
with plain `git fetch` (smart HTTP, public repo, anonymous: zero REST quota). Writes:

  write='push'  POST blobs/trees/commits build objects locally (git hash-object / temp index /
                commit-tree); PATCH refs = ONE `git push origin <sha>:refs/heads/<br>` (never
                forced; non-fast-forward -> 422 so the pusher's existing retry_on_moved rebases
                on the fresh head), then `git ls-remote` verifies the remote sha. 0 REST calls.
                Needs a git credential for github.com (see CREDENTIAL below).
  write='rest'  reads local as above, writes forwarded to the REST API object (pusher.API):
                POST tree (inline content on the fetched base_tree) + POST commit + PATCH =
                3 REST calls per batch (+1 per binary). Works with today's credential.

CREDENTIAL: the custom.github-pat surrogate is swapped in by the egress proxy only for
api.github.com / uploads.github.com (gh.py HOSTS). git smart-HTTP push goes to github.com, so
write='push' against GitHub needs that host added to the credential (a Hadi reconnect). This
module never reads, stores or prints a token, never puts one in a URL, file, log or env file;
push uses whatever git credential helper the repo config names, with prompts disabled.

Selftest (offline, local bare repo as remote, no network):  gittransport.py --selftest

GITX2 (2026-12-17 01:01 hybrid failure): the FIRST fetch into the empty bare repo is a seed
download (depth 1 still carries the whole tree's blobs: 110 MB tmp_pack in 180 s, 0 objects
indexed), so it needs a seed-sized timeout, not the incremental one. The 180 s timeout also
escaped as subprocess.TimeoutExpired (not GitError), killing the batch, and orphaned
shallow.lock, so every later fetch failed exit 128 and fell back to REST reads (17 in one
cycle) with no local objects. Fixes: timeout -> GitError with the whole process group killed;
orphan locks/tmp packs cleared when no live git process uses this repo; fetch success cached
briefly and fetch failure backed off (no spawn per GET); hybrid PATCH fast-forward pre-checked
against a fresh fetch so a moved head 422s locally instead of spending the REST PATCH.
"""
import os, sys, json, base64, subprocess, tempfile, shutil, re, signal, time, glob, hashlib

HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, HERE)
HID = os.path.expanduser('~/workspace/goals/section-zero-polish-through-language-space/hidden_files/gitq/')
DEFAULT_REPO = HID + 'git/sz-jobs.git'
DEFAULT_URL = 'https://github.com/hadi-nayebi/hadosh-production-contexts.git'
BR = 'muse/sz-jobs'
ZERO = '0' * 40
_GIT_ENV = {'GIT_TERMINAL_PROMPT': '0', 'GIT_ASKPASS': '/bin/false', 'SSH_ASKPASS': '/bin/false',
            'GIT_CONFIG_NOSYSTEM': '1', 'LC_ALL': 'C'}


class GitError(Exception): pass


class GitAPI:
    # Content-addressed blob cache, shared across cycles (a new GitAPI is built per cycle):
    # retry_on_moved re-lands the same binary items on every attempt, and each attempt
    # re-POSTed every blob (2026-12-17 01:12 batch: 12 POST blobs = 3 binaries x 4 attempts).
    _blob_post_cache = {}       # sha256(content+encoding) -> blob sha
    _blob_get_cache = {}        # blob sha -> response (immutable)
    _BLOB_CACHE_MAX = 512

    def __init__(self, repo=DEFAULT_REPO, url=DEFAULT_URL, branch=BR, write='push', rest=None,
                 depth=1, log=None, timeout=180, seed_timeout=900, cache_ttl=15, fail_backoff=60):
        if '@' in url.split('//', 1)[-1].split('/', 1)[0]:
            raise GitError('refusing a remote URL with embedded credentials')
        if write not in ('push', 'rest'): raise GitError(f'write must be push|rest, not {write}')
        if write == 'rest' and rest is None: raise GitError("write='rest' needs the REST api object")
        self.repo, self.url, self.br, self.write, self.rest = repo, url, branch, write, rest
        self.depth, self.timeout, self.log = depth, timeout, log or (lambda s: None)
        # seed_timeout source: measured 2026-12-17 00:58-01:01, first depth-1 fetch pulled a
        # 110 MB tmp_pack in 180 s without finishing; 900 s = 5x that partial download.
        self.seed_timeout, self.cache_ttl, self.fail_backoff = seed_timeout, cache_ttl, fail_backoff
        self.n = 0              # REST calls (what the rate pool sees) -- pusher summary reads .n
        # PUSHFIX-1429: GET blobs are served from local git objects (cat-file) after an
        # anonymous fetch: 0 REST calls. branchsync's per-cycle blob budget must cap only
        # REST fallbacks (object missing locally), never local reads -- capping local reads
        # at 30/cycle refused every cycle while Noema pushed ~10 blobs/min (queue 154).
        self.local_blob_free = True
        self.rest_blob_gets = 0  # GET blobs that fell back to REST (what the pool sees)
        self.git_ops = {'fetch': 0, 'push': 0, 'ls-remote': 0, 'local': 0}
        self.st = getattr(rest, 'st', None)
        self._fetch_ok_at, self._fetch_head = 0.0, None     # success cache (cache_ttl s)
        self._fetch_fail_at, self._fetch_fail_err = 0.0, None  # failure backoff (fail_backoff s)
        self._commit_parents = {}   # hybrid: POST commits sha -> parents, for the FF pre-check
        self.ensure_repo()

    # ---- plumbing -------------------------------------------------------------------------
    def git(self, *args, input=None, env=None, check=True, net=False, timeout=None):
        e = dict(os.environ); e.update(_GIT_ENV)
        if env: e.update(env)
        if not net: self.git_ops['local'] += 1
        t = self.timeout if timeout is None else timeout
        # Own session: a timeout must kill git-remote-https grandchildren too, or they keep
        # shallow.lock / tmp_pack alive after the parent dies (2026-12-17 01:01).
        p = subprocess.Popen(['git', '--git-dir', self.repo] + list(args), stdin=subprocess.PIPE,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=e,
                             start_new_session=True)
        try:
            out, err = p.communicate(input=input, timeout=t)
        except subprocess.TimeoutExpired:
            try: os.killpg(p.pid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError): pass
            p.communicate()
            raise GitError(f'git {args[0]} timeout after {t}s (process group killed)')
        p.stdout, p.stderr = out, err
        if check and p.returncode != 0:
            raise GitError(f'git {args[0]} exit {p.returncode}: {err.decode(errors="replace")[-300:]}')
        return p

    def _live_git_using_repo(self):
        """True if some other process's cmdline names this repo (its locks are not orphans)."""
        repo = os.path.realpath(self.repo)
        try: pids = os.listdir('/proc')
        except OSError: return True          # cannot tell: never clear a lock blind
        for pid in pids:
            if not pid.isdigit() or int(pid) == os.getpid(): continue
            try:
                with open(f'/proc/{pid}/cmdline', 'rb') as f: cmd = f.read().decode(errors='replace')
            except OSError: continue
            if repo in cmd and 'git' in cmd.split('\0')[0]: return True
        return False

    def clear_orphan_locks(self):
        """Remove lock files + tmp packs left by a killed fetch, only when no live git uses
        this repo. Returns the paths removed. A lock beside a live process is left alone."""
        locks = [os.path.join(self.repo, n) for n in
                 ('shallow.lock', 'config.lock', 'packed-refs.lock', 'FETCH_HEAD.lock')]
        locks += glob.glob(os.path.join(self.repo, 'refs', '**', '*.lock'), recursive=True)
        locks = [l for l in locks if os.path.exists(l)]
        tmps = glob.glob(os.path.join(self.repo, 'objects', 'pack', 'tmp_*'))
        if not locks and not tmps: return []
        if self._live_git_using_repo(): return []
        removed = []
        for path in locks + tmps:
            try: os.unlink(path); removed.append(path)
            except OSError: pass
        if removed:
            self.log('GIT-TRANSPORT cleared orphaned ' +
                     ', '.join(os.path.relpath(r, self.repo) for r in removed) +
                     ' (no live git process on this repo)')
        return removed

    def seeded(self):
        return os.path.exists(os.path.join(self.repo, 'refs', 'remotes', 'origin',
                                           *self.br.split('/'))) or \
            self.git('rev-parse', '-q', '--verify', f'refs/remotes/origin/{self.br}',
                     check=False).returncode == 0

    def fetch_timeout(self):
        return self.timeout if self.seeded() else max(self.timeout, self.seed_timeout)

    def ensure_repo(self):
        if os.path.isdir(self.repo) and os.path.exists(os.path.join(self.repo, 'HEAD')): return
        os.makedirs(os.path.dirname(self.repo.rstrip('/')), exist_ok=True)
        subprocess.run(['git', 'init', '-q', '--bare', self.repo], check=True, capture_output=True)
        self.git('remote', 'add', 'origin', self.url)
        self.git('config', 'gc.auto', '0')            # never a background gc/lock mid-cycle (A-122 class)

    def fetch(self, force=False):
        now = time.time()
        if not force and self._fetch_head and now - self._fetch_ok_at < self.cache_ttl:
            return self._fetch_head
        if not force and self._fetch_fail_err and now - self._fetch_fail_at < self.fail_backoff:
            raise GitError(self._fetch_fail_err + ' (backoff, not retried)')
        self.clear_orphan_locks()
        self.git_ops['fetch'] += 1
        args = ['fetch', '--quiet', '--no-tags']
        if self.depth: args += ['--depth', str(self.depth)]
        args += ['origin', f'+refs/heads/{self.br}:refs/remotes/origin/{self.br}']
        try:
            p = self.git(*args, check=False, net=True, timeout=self.fetch_timeout())
            if p.returncode != 0:
                raise GitError(f'fetch exit {p.returncode}: {p.stderr.decode(errors="replace")[-300:]}')
        except GitError as ex:
            self._fetch_fail_at, self._fetch_fail_err = time.time(), str(ex)
            self.clear_orphan_locks()       # a killed fetch must not poison the next one
            raise
        self._fetch_fail_at, self._fetch_fail_err = 0.0, None
        self._fetch_head = self.git('rev-parse', f'refs/remotes/origin/{self.br}').stdout.decode().strip()
        self._fetch_ok_at = time.time()
        return self._fetch_head

    def _invalidate_fetch_cache(self):
        self._fetch_ok_at, self._fetch_head = 0.0, None

    def has(self, sha):
        return self.git('cat-file', '-e', sha, check=False).returncode == 0

    def _need(self, sha):
        """Object missing locally (e.g. made by a REST write): one fetch, then REST fallback."""
        if self.has(sha): return True
        try: self.fetch()
        except GitError: pass
        return self.has(sha)

    def _rest(self, method, path, body=None):
        if method == 'GET' and '/git/blobs/' in path: self.rest_blob_gets += 1
        if self.rest is None: return 404, {'message': 'not found locally'}
        code, res = self.rest(method, path, body); self.n = getattr(self.rest, 'n', self.n + 1)
        return code, res

    # ---- REST-shaped endpoints ------------------------------------------------------------
    def __call__(self, method, path, body=None):
        p = path.split('?')[0]
        m = re.search(r'/git/(ref|refs|commits|trees|blobs)(?:/(.*))?$', p)
        if not m: return self._rest(method, path, body)
        kind, rest_ = m.group(1), m.group(2) or ''
        try:
            if method == 'GET' and kind == 'ref':
                return 200, {'ref': 'refs/' + rest_, 'object': {'sha': self.fetch(), 'type': 'commit'}}
            if method == 'GET' and kind == 'commits':
                if not self._need(rest_): return self._rest(method, path, body)
                raw = self.git('cat-file', 'commit', rest_).stdout.decode(errors='replace')
                tree = re.search(r'^tree (\w+)', raw, re.M).group(1)
                parents = re.findall(r'^parent (\w+)', raw, re.M)
                return 200, {'sha': rest_, 'tree': {'sha': tree}, 'parents': [{'sha': x} for x in parents]}
            if method == 'GET' and kind == 'trees':
                if not self._need(rest_): return self._rest(method, path, body)
                return 200, self._ls_tree(rest_, 'recursive=1' in path)
            if method == 'GET' and kind == 'blobs':
                if rest_ in self._blob_get_cache: return 200, self._blob_get_cache[rest_]
                if not self._need(rest_):
                    code, res = self._rest(method, path, body)
                    if code == 200:
                        if len(self._blob_get_cache) >= self._BLOB_CACHE_MAX:
                            self._blob_get_cache.pop(next(iter(self._blob_get_cache)))
                        self._blob_get_cache[rest_] = res
                    return code, res
                d = self.git('cat-file', 'blob', rest_).stdout
                return 200, {'sha': rest_, 'size': len(d), 'encoding': 'base64',
                             'content': base64.b64encode(d).decode()}
            if self.write == 'rest':                    # hybrid: writes go to GitHub REST
                if method == 'PATCH' and kind == 'refs':
                    return self._patch_rest(path, body or {})
                if method == 'POST' and kind == 'blobs':
                    key = hashlib.sha256(((body or {}).get('encoding', '') + '\0' +
                                          (body or {}).get('content', '')).encode()).hexdigest()
                    if key in self._blob_post_cache:
                        return 201, {'sha': self._blob_post_cache[key]}
                    code, res = self._rest(method, path, body)
                    if code in (200, 201) and isinstance(res, dict) and res.get('sha'):
                        if len(self._blob_post_cache) >= self._BLOB_CACHE_MAX:
                            self._blob_post_cache.pop(next(iter(self._blob_post_cache)))
                        self._blob_post_cache[key] = res['sha']
                    return code, res
                code, res = self._rest(method, path, body)
                if method == 'POST' and kind == 'commits' and code in (200, 201) \
                        and isinstance(res, dict) and res.get('sha'):
                    self._commit_parents[res['sha']] = list((body or {}).get('parents') or [])
                return code, res
            if method == 'POST' and kind == 'blobs':
                d = base64.b64decode(body['content']) if body.get('encoding') == 'base64' else body['content'].encode()
                return 201, {'sha': self._hash(d)}
            if method == 'POST' and kind == 'trees':
                return 201, {'sha': self._mktree(body.get('base_tree'), body.get('tree', []))}
            if method == 'POST' and kind == 'commits':
                return 201, self._commit(body)
            if method == 'PATCH' and kind == 'refs':
                return self._push(body['sha'], bool(body.get('force')))
        except GitError as ex:
            self.log(f'GIT-TRANSPORT {method} {kind}: {ex}')
            return 503, {'message': str(ex)}
        return 404, {'message': f'unsupported {method} {kind}'}

    def _patch_rest(self, path, body):
        """Hybrid PATCH: FF pre-check against a fresh fetch before spending the REST call.
        The batch commit's parent is the head it was built on; if the branch has moved off
        that parent the PATCH can only 422 (or, after a rewind, the pusher's retry rebases
        onto the rewound head and still lands), so answer 422 locally. Fetch failure or an
        unknown commit falls through to the old REST PATCH unchanged."""
        sha, parents = body.get('sha'), self._commit_parents.get(body.get('sha'))
        self._invalidate_fetch_cache()
        if parents:
            try: head = self.fetch(force=True)
            except GitError: head = None
            if head and head not in parents:
                self.log(f'GIT-TRANSPORT FF pre-check: head {head[:7]} moved off parent '
                         f'{parents[0][:7]}, 422 without REST PATCH')
                return 422, {'message': 'Update is not a fast forward'}
        code, res = self._rest('PATCH', path, body)
        self._invalidate_fetch_cache()
        return code, res

    def _ls_tree(self, sha, recursive):
        args = ['ls-tree', '-z', '--full-tree'] + (['-r', '-t'] if recursive else []) + [sha]
        out = []
        for rec in self.git(*args).stdout.decode(errors='surrogateescape').split('\0'):
            if not rec: continue
            meta, path = rec.split('\t', 1)
            mode, typ, s = meta.split()
            out.append({'path': path, 'mode': mode, 'type': typ, 'sha': s})
        return {'sha': sha, 'tree': out, 'truncated': False}

    def _hash(self, data):
        return self.git('hash-object', '-w', '--stdin', input=data).stdout.decode().strip()

    def _mktree(self, base_tree, items):
        fd, idx = tempfile.mkstemp(prefix='gt-index-'); os.close(fd); os.unlink(idx)
        env = {'GIT_INDEX_FILE': idx}
        try:
            if base_tree: self.git('read-tree', base_tree, env=env)
            else: self.git('read-tree', '--empty', env=env)
            lines = []
            for it in items:
                path = it['path']
                if '\n' in path or '\t' in path: raise GitError(f'bad path {path!r}')
                if 'content' in it and it.get('content') is not None:
                    s = self._hash(it['content'].encode() if isinstance(it['content'], str) else it['content'])
                    lines.append(f"{it.get('mode', '100644')} {s}\t{path}")
                elif it.get('sha') is None:
                    lines.append(f"0 {ZERO}\t{path}")                     # deletion
                else:
                    lines.append(f"{it.get('mode', '100644')} {it['sha']}\t{path}")
            if lines:
                self.git('update-index', '--index-info', input=('\n'.join(lines) + '\n').encode(), env=env)
            return self.git('write-tree', env=env).stdout.decode().strip()
        finally:
            try: os.unlink(idx)
            except OSError: pass

    def _commit(self, body):
        a, c = body.get('author') or {}, body.get('committer') or body.get('author') or {}
        env = {'GIT_AUTHOR_NAME': a.get('name', 'Muse (Ravi)'), 'GIT_AUTHOR_EMAIL': a.get('email', 'ravi@muse.section-zero'),
               'GIT_COMMITTER_NAME': c.get('name', 'Muse (Ravi)'), 'GIT_COMMITTER_EMAIL': c.get('email', 'ravi@muse.section-zero')}
        if a.get('date'): env['GIT_AUTHOR_DATE'] = a['date']
        if c.get('date'): env['GIT_COMMITTER_DATE'] = c['date']
        args = ['commit-tree', body['tree']]
        for par in body.get('parents', []): args += ['-p', par]
        sha = self.git(*args, input=body.get('message', '').encode(), env=env).stdout.decode().strip()
        return {'sha': sha, 'tree': {'sha': body['tree']},
                'author': {'name': env['GIT_AUTHOR_NAME']}, 'committer': {'name': env['GIT_COMMITTER_NAME']}}

    def _push(self, sha, force):
        if force: return 422, {'message': 'force push refused by gittransport'}
        self.git_ops['push'] += 1
        p = self.git('push', '--porcelain', 'origin', f'{sha}:refs/heads/{self.br}', check=False, net=True)
        txt = (p.stdout + p.stderr).decode(errors='replace')
        if p.returncode != 0:
            if re.search(r'non-fast-forward|fetch first|\[rejected\]|stale info|not a descendant', txt):
                return 422, {'message': 'Update is not a fast forward'}
            raise GitError(f'push exit {p.returncode}: {txt[-300:]}')
        self.git_ops['ls-remote'] += 1                      # verify-after-push: remote sha == ours
        lr = self.git('ls-remote', 'origin', f'refs/heads/{self.br}', check=False, net=True)
        got = lr.stdout.decode().split('\t')[0].strip() if lr.returncode == 0 else ''
        if got != sha:
            raise GitError(f'push verify: remote {self.br} is {got[:10] or "?"} not {sha[:10]}')
        self.git('update-ref', f'refs/remotes/origin/{self.br}', sha)
        self._invalidate_fetch_cache()
        return 200, {'ref': f'refs/heads/{self.br}', 'object': {'sha': sha, 'type': 'commit'}}


# ---- selftest (offline: local bare repo as remote) ---------------------------------------
def selftest():
    import importlib
    tmp = tempfile.mkdtemp(prefix='gt-selftest-')
    ok_all = True
    def chk(name, cond, extra=''):
        nonlocal ok_all
        ok_all &= bool(cond); print(f"{'PASS' if cond else 'FAIL'} {name}{(' ' + extra) if extra else ''}")
    def sh(*a, cwd=None, input=None):
        e = dict(os.environ); e.update(_GIT_ENV)
        e.update(GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@t', GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@t')
        return subprocess.run(list(a), cwd=cwd, input=input, env=e, capture_output=True, check=True).stdout.decode()
    try:
        PRE = 'section-zero/jobs/plans/'
        remote = os.path.join(tmp, 'remote.git'); sh('git', 'init', '-q', '--bare', remote)
        seed = os.path.join(tmp, 'seed'); sh('git', 'init', '-q', '-b', BR, seed)
        os.makedirs(os.path.join(seed, PRE, 'plan'))
        open(os.path.join(seed, PRE, 'a.md'), 'w').write('alpha\n')
        open(os.path.join(seed, PRE, 'plan', 'x.json'), 'w').write('{\n "v": 1\n}\n')
        sh('git', 'add', '-A', cwd=seed); sh('git', 'commit', '-qm', 'seed', cwd=seed)
        sh('git', 'push', '-q', remote, f'{BR}:refs/heads/{BR}', cwd=seed)
        import pusher, branchsync
        logs = []
        api = GitAPI(repo=os.path.join(tmp, 'pusher.git'), url=remote, write='push', log=logs.append)

        # 1. normal batch: read branch, land 2 files in ONE commit, ONE push, verified
        code, ref = api('GET', '/repos/x/y/git/ref/heads/' + BR); head = ref['object']['sha']
        code, c = api('GET', '/repos/x/y/git/commits/' + head); tree = c['tree']['sha']
        rem = branchsync.read_tree(api, tree)
        chk('read_tree via git', rem.get(PRE + 'a.md') == pusher.blob_sha(b'alpha\n'), str(len(rem)))
        code, b = api('GET', '/repos/x/y/git/blobs/' + rem[PRE + 'a.md'])
        chk('blob via git', base64.b64decode(b['content']) == b'alpha\n')
        items = {PRE + 'b.md': 'beta\n', PRE + 'img.bin': b'\x89PNG\x00\x01'}
        sha, tsha, _ = pusher.land(api, head, tree, items, 'batch 1')
        code, _r = api('PATCH', '/repos/x/y/git/refs/heads/' + BR, {'sha': sha, 'force': False})
        rhead = sh('git', '--git-dir', remote, 'rev-parse', f'refs/heads/{BR}').strip()
        chk('normal batch: one push lands commit', code == 200 and rhead == sha, f'code {code}')
        chk('normal batch: text + binary in tree',
            sh('git', '--git-dir', remote, 'show', f'{sha}:{PRE}b.md') == 'beta\n'
            and subprocess.run(['git', '--git-dir', remote, 'cat-file', 'blob', f'{sha}:{PRE}img.bin'], capture_output=True).stdout == b'\x89PNG\x00\x01')
        vr = branchsync.read_tree(api, tsha)
        chk('verify-after-push tree read', vr.get(PRE + 'b.md') == pusher.blob_sha(b'beta\n'))
        chk('REST calls = 0 in push mode', api.n == 0, str(api.git_ops))

        # 2. non-fast-forward: another writer moves the branch; our PATCH -> 422, retry_on_moved lands
        other = os.path.join(tmp, 'other'); sh('git', 'clone', '-q', '-b', BR, remote, other)
        open(os.path.join(other, PRE, 'c.md'), 'w').write('gamma\n')
        sh('git', 'add', '-A', cwd=other); sh('git', 'commit', '-qm', 'noema', cwd=other); sh('git', 'push', '-q', 'origin', BR, cwd=other)
        stale_head, stale_tree = sha, tsha
        items2 = {PRE + 'd.md': 'delta\n'}
        s2, t2, _ = pusher.land(api, stale_head, stale_tree, dict(items2), 'batch 2')
        code, _r = api('PATCH', '/repos/x/y/git/refs/heads/' + BR, {'sha': s2, 'force': False})
        chk('non-FF push refused as 422, never forced', code == 422, f'code {code}')
        notes = []
        rok, nhead, nrem, rsha, rtsha, tries = pusher.retry_on_moved(
            api, stale_head, dict(items2), 'batch 2', vr, notes,
            lambda n, t, i, m: pusher.land(api, n, t, i, m), pusher.merge_moved)
        rhead = sh('git', '--git-dir', remote, 'rev-parse', f'refs/heads/{BR}').strip()
        files = sh('git', '--git-dir', remote, 'ls-tree', '-r', '--name-only', rhead)
        chk('non-FF retry rebased on moved head', rok and rhead == rsha and PRE + 'c.md' in files and PRE + 'd.md' in files,
            f'tries {tries} {notes}')

        # 3. delete file: sha:null entry removes it, push lands
        code, ref = api('GET', '/repos/x/y/git/ref/heads/' + BR); h3 = ref['object']['sha']
        t3 = api('GET', '/repos/x/y/git/commits/' + h3)[1]['tree']['sha']
        s3, ts3, _ = pusher.land(api, h3, t3, {PRE + 'a.md': None}, 'delete a')
        code, _r = api('PATCH', '/repos/x/y/git/refs/heads/' + BR, {'sha': s3, 'force': False})
        files = sh('git', '--git-dir', remote, 'ls-tree', '-r', '--name-only', s3)
        chk('delete file lands', code == 200 and PRE + 'a.md' not in files and PRE + 'b.md' in files)

        # 4. conflict -> CONFLICTS.jsonl (branchsync reconcile fed by git blobs, sandboxed paths)
        sand = os.path.join(tmp, 'plans') + '/'; os.makedirs(sand + 'plan')
        saved = {k: getattr(branchsync, k) for k in ('L', 'CONFLICTS', 'BASE', 'CACHE')}
        try:
            branchsync.L, branchsync.CONFLICTS = sand, os.path.join(tmp, 'CONFLICTS.jsonl')
            branchsync.BASE, branchsync.CACHE = os.path.join(tmp, 'base.json'), os.path.join(tmp, 'cache') + '/'
            base_txt = b'{\n "v": 1\n}\n'
            open(sand + 'plan/x.json', 'wb').write(b'{\n "v": 2\n}\n')              # ours
            sh('git', 'pull', '-q', 'origin', BR, cwd=other)
            open(os.path.join(other, PRE, 'plan', 'x.json'), 'w').write('{\n "v": 3\n}\n')   # theirs
            sh('git', 'commit', '-qam', 'theirs', cwd=other); sh('git', 'push', '-q', 'origin', BR, cwd=other)
            code, ref = api('GET', '/repos/x/y/git/ref/heads/' + BR); h4 = ref['object']['sha']
            rem4 = branchsync.read_tree(api, api('GET', '/repos/x/y/git/commits/' + h4)[1]['tree']['sha'])
            rem4 = {k: v for k, v in rem4.items() if k == PRE + 'plan/x.json'}
            branchsync.save_base({PRE + 'plan/x.json': pusher.blob_sha(base_txt)})
            def gb(s):
                code, b = api('GET', '/repos/x/y/git/blobs/' + s)
                return base64.b64decode(b['content']) if code == 200 else None
            subprocess.run(['git', '--git-dir', api.repo, 'hash-object', '-w', '--stdin'], input=base_txt, capture_output=True)
            res = branchsync.reconcile(rem4, {'plan/x.json'}, gb)
            rows = [json.loads(l) for l in open(branchsync.CONFLICTS)] if os.path.exists(branchsync.CONFLICTS) else []
            chk('conflict -> CONFLICTS.jsonl + skipped', 'plan/x.json' in res['skip'] and any(r['path'] == 'plan/x.json' for r in rows),
                f"skip {sorted(res['skip'])} rows {len(rows)}")
            chk('conflict: local file untouched', open(sand + 'plan/x.json', 'rb').read() == b'{\n "v": 2\n}\n')
        finally:
            for k, v in saved.items(): setattr(branchsync, k, v)

        # 5. credential hygiene
        try: GitAPI(repo=os.path.join(tmp, 'bad.git'), url='https://user:tok@github.com/x/y.git'); bad = False
        except GitError: bad = True
        chk('URL with embedded credential refused', bad)
        cfg = open(os.path.join(api.repo, 'config')).read()
        chk('no credential written to repo config', 'credential' not in cfg and '@' not in cfg)

        # 6. hybrid mode: reads local, writes forwarded to the REST object
        calls = []
        class FakeRest:
            n = 0
            def __call__(self, m, p, b=None):
                FakeRest.n += 1; calls.append((m, p.split('/git/')[-1].split('/')[0])); return 201, {'sha': 'f' * 40}
        hy = GitAPI(repo=os.path.join(tmp, 'pusher.git'), url=remote, write='rest', rest=FakeRest())
        hy('GET', '/r/git/ref/heads/' + BR); hy('POST', '/r/git/trees', {'base_tree': None, 'tree': []})
        chk('hybrid: GET ref free, POST tree -> REST', calls == [('POST', 'trees')], str(calls))

        # 7. GITX2: the 2026-12-17 01:01 hybrid failure modes, planted
        # 7a. timeout is a GitError (batch survives), process group killed, no lock left
        t0 = time.time()
        try:
            api.git('-c', 'alias.zz=!sleep 30', 'zz', timeout=1, check=False); timed = False
        except GitError as ex: timed = 'timeout after 1s' in str(ex)
        except Exception: timed = False
        chk('git timeout -> GitError, not TimeoutExpired', timed and time.time() - t0 < 10,
            f'{time.time() - t0:.1f}s')
        # 7b. orphan shallow.lock + tmp_pack cleared, fetch then succeeds
        lock = os.path.join(api.repo, 'shallow.lock'); open(lock, 'w').write('deadbeef\n')
        tmp_pack = os.path.join(api.repo, 'objects', 'pack', 'tmp_pack_planted')
        open(tmp_pack, 'w').write('x' * 100)
        head7 = api.fetch(force=True)
        chk('orphan shallow.lock + tmp_pack cleared, fetch ok',
            bool(head7) and not os.path.exists(lock) and not os.path.exists(tmp_pack))
        # 7c. lock beside a live git process is NOT cleared
        open(lock, 'w').write('deadbeef\n')
        saved_live = api._live_git_using_repo
        api._live_git_using_repo = lambda: True
        removed = api.clear_orphan_locks(); api._live_git_using_repo = saved_live
        chk('lock with live git process left alone', removed == [] and os.path.exists(lock))
        os.unlink(lock)
        # 7d. fetch success cached within ttl; force bypasses
        n_fetch = api.git_ops['fetch']; api.fetch(); cached = api.git_ops['fetch'] == n_fetch
        api.fetch(force=True)
        chk('fetch cached within ttl, force refetches', cached and api.git_ops['fetch'] == n_fetch + 1)
        # 7e. fetch failure backs off: second call spawns no git
        bad = GitAPI(repo=os.path.join(tmp, 'badfetch.git'), url=os.path.join(tmp, 'nope.git'),
                     write='push')
        for _ in range(2):
            try: bad.fetch()
            except GitError: pass
        chk('fetch failure backoff: 1 spawn for 2 calls', bad.git_ops['fetch'] == 1,
            str(bad.git_ops))
        # 7f. seed fetch gets the long timeout, incremental the short one
        chk('seed timeout > incremental timeout',
            bad.fetch_timeout() == bad.seed_timeout and api.fetch_timeout() == api.timeout
            and bad.seed_timeout > api.timeout,
            f'seed {bad.fetch_timeout()} incr {api.fetch_timeout()}')
        # 7g. hybrid FF pre-check: head moved off parent -> 422, no REST PATCH spent
        calls.clear()
        code, ref = hy('GET', '/r/git/ref/heads/' + BR); parent = ref['object']['sha']
        code, cres = hy('POST', '/r/git/commits', {'tree': 't', 'parents': [parent], 'message': 'm'})
        sh('git', 'pull', '-q', 'origin', BR, cwd=other)
        open(os.path.join(other, PRE, 'e.md'), 'w').write('eps\n')
        sh('git', 'add', '-A', cwd=other); sh('git', 'commit', '-qm', 'move', cwd=other)
        sh('git', 'push', '-q', 'origin', BR, cwd=other)
        code, _r = hy('PATCH', '/r/git/refs/heads/' + BR, {'sha': cres['sha'], 'force': False})
        chk('hybrid FF pre-check: moved head 422, PATCH not spent',
            code == 422 and ('PATCH', 'refs') not in calls, f'code {code} calls {calls}')
        # 7h. hybrid FF pre-check passes when head == parent: PATCH forwarded
        calls.clear()
        code, ref = hy('GET', '/r/git/ref/heads/' + BR); parent = ref['object']['sha']
        code, cres = hy('POST', '/r/git/commits', {'tree': 't', 'parents': [parent], 'message': 'm'})
        code, _r = hy('PATCH', '/r/git/refs/heads/' + BR, {'sha': cres['sha'], 'force': False})
        chk('hybrid FF pre-check: unmoved head forwards PATCH',
            ('PATCH', 'refs') in calls, f'calls {calls}')
        # 7i. identical binary blob re-POSTed on retry costs one REST call, not one per attempt
        calls.clear(); GitAPI._blob_post_cache.clear()
        blob_body = {'content': base64.b64encode(b'\x89PNGretry').decode(), 'encoding': 'base64'}
        for _ in range(4): hy('POST', '/r/git/blobs', dict(blob_body))
        hy('POST', '/r/git/blobs', {'content': base64.b64encode(b'other').decode(),
                                    'encoding': 'base64'})
        chk('hybrid blob POST cached across retries',
            calls == [('POST', 'blobs'), ('POST', 'blobs')], f'calls {calls}')
    except Exception as ex:
        import traceback; traceback.print_exc(); ok_all = False
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('selftest-gittransport', 'PASS' if ok_all else 'FAIL')
    return 0 if ok_all else 1


if __name__ == '__main__':
    if '--selftest' in sys.argv: sys.exit(selftest())
    print(__doc__)
