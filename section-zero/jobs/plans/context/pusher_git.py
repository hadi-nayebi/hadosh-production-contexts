#!/usr/bin/env python3
"""GIT-TRANSPORT-0010: run the ONE pusher (pusher.py, unchanged) over plain git.

  pusher_git.py --transport git    [pusher.py args...]   reads: git fetch; writes: git push (0 REST calls)
  pusher_git.py --transport hybrid [pusher.py args...]   reads: git fetch; writes: REST tree+commit+PATCH
  pusher_git.py --transport rest   [pusher.py args...]   = pusher.py exactly (the old path, the fallback)
  pusher_git.py --selftest                                 offline selftests (gittransport + this wiring)

Why a wrapper and not an edit to pusher.py: pusher_supervise.sh restarts the live loop whenever
pusher.py's mtime changes, and a restarted loop calls GitHub at once (rate_limit + ref read) -- it
would hit the account while it is rate-limited. The wrapper changes nothing until the supervisor
is pointed at it. Queue format, plan_batch gates, merge/conflict/drop logs, ledger and
verify-after-push (tree re-read + git ls-remote sha check) are pusher.py's own code paths.

Every REST object the pusher builds (API) stays available as GitAPI.rest, so a failed git fetch
falls back to a REST ref read for that call only (logged as GIT-TRANSPORT fallback).
"""
import os, sys, time
HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, HERE)


def install(transport, repo=None, url=None):
    import pusher, gittransport
    if transport == 'rest': return pusher
    write = 'push' if transport == 'git' else 'rest'
    RealAPI = pusher.API

    class _Fallback(gittransport.GitAPI):
        _fallback_logged_at = 0.0
        def fetch(self, force=False):
            try: return super().fetch(force=force)
            except gittransport.GitError as ex:
                if self.rest is None: raise
                code, ref = self.rest('GET', pusher.R + '/git/ref/heads/' + pusher.BR)
                self.n = getattr(self.rest, 'n', self.n)
                # One log line per backoff window, not one per GET (17 lines, 2026-12-17 01:01).
                if time.time() - self._fallback_logged_at >= self.fail_backoff:
                    self._fallback_logged_at = time.time()
                    pusher.log_line(f'GIT-TRANSPORT fallback: fetch failed ({str(ex)[:120]}), REST ref read {code}')
                if code != 200: raise
                return ref['object']['sha']

    def factory(st):
        return _Fallback(repo=repo or gittransport.DEFAULT_REPO, url=url or gittransport.DEFAULT_URL,
                         branch=pusher.BR, write=write, rest=RealAPI(st), log=pusher.log_line)
    pusher.API = factory
    if transport == 'git':
        # Pure git: the REST pool is not spent, so its floor/burn guard/content pace must not stall
        # pushes. /rate_limit is not called; the cycle sees a labelled synthetic budget instead.
        class _GH:
            def __getattr__(self, k): return getattr(pusher.gh, k)
            def call(self, method, path, body=None):
                if path == '/rate_limit':
                    return 200, {'resources': {'core': {'remaining': 4999, 'reset': int(time.time()) + 3600,
                                                         'synthetic': 'git transport: REST not used'}}}
                return pusher.gh.call(method, path, body)
        pusher.gh = _GH()
        pusher.content_pace = lambda times, now, **kw: (True, 'git transport: no REST content creation')
    pusher.TRANSPORT = transport
    return pusher


def selftest():
    import gittransport, tempfile, shutil
    rc = gittransport.selftest()
    ok = rc == 0
    tmp = tempfile.mkdtemp(prefix='pg-selftest-')
    try:
        import pusher
        saved = (pusher.API, pusher.gh, pusher.content_pace)
        p = install('git', repo=os.path.join(tmp, 'r.git'), url=os.path.join(tmp, 'nowhere.git'))
        a = p.API({'calls': []})
        c1 = isinstance(a, gittransport.GitAPI) and a.write == 'push' and a.rest is not None
        code, rl = p.gh.call('GET', '/rate_limit')
        c2 = code == 200 and rl['resources']['core'].get('synthetic')
        c3 = p.content_pace([], time.time())[0] is True
        pusher.API, pusher.gh, pusher.content_pace = saved
        p2 = install('hybrid', repo=os.path.join(tmp, 'r.git'), url=os.path.join(tmp, 'nowhere.git'))
        b = p2.API({'calls': []})
        c4 = b.write == 'rest' and p2.gh is saved[1] and p2.content_pace is saved[2]
        pusher.API, pusher.gh, pusher.content_pace = saved
        for n, c in (('wiring git: GitAPI push + REST fallback object', c1), ('wiring git: /rate_limit not called (synthetic, labelled)', c2),
                     ('wiring git: content pace bypassed', c3), ('wiring hybrid: REST writes, real rate gates kept', c4)):
            print(('PASS ' if c else 'FAIL ') + n); ok &= bool(c)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('selftest-pusher-git', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1


def main(argv):
    if '--selftest' in argv: return selftest()
    transport = 'git'
    if '--transport' in argv:
        i = argv.index('--transport'); transport = argv[i + 1]; argv = argv[:i] + argv[i + 2:]
    if transport not in ('git', 'hybrid', 'rest'):
        print('transport must be git|hybrid|rest'); return 2
    p = install(transport)
    if '--loop' in argv: p.log_line(f'START transport {transport} (GIT-TRANSPORT-0010)')
    return p.main(argv)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
