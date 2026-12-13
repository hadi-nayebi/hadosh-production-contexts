#!/usr/bin/env python3
"""Reader budget for every GitHub GET that is NOT the pusher or the staging writer (FIX-2235,
Hadi 22:34: "are you incapable of fixing this?").

Readers (jobstats/jobgrowth, dashboard collect.py, hub.py, gh.py CLI GETs, build workers) share
ONE sliding-hour budget of 60 calls, with a cap per caller. When a caller is over its cap the
GET is NOT made: the last cached body is returned if one exists, else status 304 with a
GHBUDGET message (callers treat non-200 as "use local/cached data").
/rate_limit is free on GitHub and always allowed (cached 60 s in-process).

  import ghbudget; ghbudget.install('collect.py')     # patches gh.call in this process
  python3 ghbudget.py --status                         # calls per caller, last hour
"""
import os, re, json, time, fcntl, contextlib

HID = os.path.expanduser('~/workspace/goals/section-zero-polish-through-language-space/hidden_files/gitq/')
STATE = HID + 'readers.json'
LOCK = HID + 'readers.lock'
CACHE_DIR = HID + 'readers_cache/'
TOTAL = 60
CAPS = {'collect.py': 20, 'jobgrowth': 12, 'hub': 6, 'cli': 15, 'worker': 4}
TTL = {'collect.py': 1800, 'jobgrowth': 900, 'hub': 900, 'cli': 300, 'worker': 300}


@contextlib.contextmanager
def _locked():
    os.makedirs(HID, exist_ok=True)
    with open(LOCK, 'a') as lf:
        fcntl.flock(lf, fcntl.LOCK_EX)
        try: yield
        finally: fcntl.flock(lf, fcntl.LOCK_UN)


def _load():
    try: s = json.load(open(STATE))
    except Exception: s = {'calls': []}
    s['calls'] = [c for c in s['calls'] if c[0] > time.time() - 3600]
    return s


def norm(path):
    """Cache key: bucket since= to 10 min (5776 GHBUDGET-SINCE-KEY, L-041).
    Dropping since= made windows a day apart share one cached body (wrong
    oldest row); keeping it raw never hits. Floor the parsed instant to a
    600 s bucket: same bucket hits, different windows never collide."""
    from urllib.parse import unquote
    from datetime import datetime, timezone
    def bucket(m):
        raw = unquote(m.group(2))
        try:
            ts = datetime.fromisoformat(raw.replace('Z', '+00:00')).timestamp()
        except ValueError:
            try: ts = float(raw)
            except ValueError: return m.group(0)
        return f"{m.group(1)}since={int(ts // 600) * 600}"
    return re.sub(r'([?&])since=([^&]*)', bucket, path)


def _cpath(key):
    import hashlib
    return CACHE_DIR + hashlib.sha1(key.encode()).hexdigest() + '.json'


def cache_get(key):
    try:
        d = json.load(open(_cpath(key)))
        return d['ts'], d['st'], d['body']
    except Exception:
        return None


def cache_put(key, st, body):
    try:
        os.makedirs(CACHE_DIR, exist_ok=True)
        s = json.dumps({'ts': time.time(), 'st': st, 'body': body})
        if len(s) > 3_000_000: return
        tmp = _cpath(key) + '.tmp'; open(tmp, 'w').write(s); os.replace(tmp, _cpath(key))
    except Exception:
        pass


def group(caller):
    if caller in CAPS: return caller
    if re.match(r'^[A-Z]', caller or ''): return 'worker'      # job ids: SKEL-FIX-B044, EXEC-..., REVIEW-...
    return 'cli'


def allow(caller, pointer=False):
    """Reserve one call slot for this caller group, or refuse.
    pointer=True (mutable branch/ref/contents-by-branch, dash v129 2026-12-13):
    exempt from the per-caller cap, still counts toward TOTAL — a pointer read
    is the freshness check itself; serving it from cache hid live v97
    20:14.9 behind the 14:46 root (4:52.8) at snapshot 15:14."""
    g = group(caller)
    with _locked():
        s = _load()
        mine = sum(1 for c in s['calls'] if c[1] == g)
        if (mine >= CAPS.get(g, 8) and not pointer) or len(s['calls']) >= TOTAL:
            json.dump(s, open(STATE, 'w'))
            return False, mine, len(s['calls'])
        s['calls'].append([time.time(), g, bool(pointer)])  # 5777: pointer-exempt split, else collect 51/20 reads as cap breach
        json.dump(s, open(STATE, 'w'))
        return True, mine + 1, len(s['calls'])


def pusher_paused():
    try:
        return json.load(open(HID + 'state.json')).get('paused_until', 0) > time.time()
    except Exception:
        return False


def _expiry(calls, g=None):
    """Epoch when the oldest in-window call (for lane g, else all) leaves the sliding hour."""
    ts=[c[0] for c in calls if g is None or c[1]==g]
    return min(ts)+3600 if ts else None

def refusal_message(g, mine, tot, calls):
    """READER-CAP-ATTRIB 5777: a cap refusal names the lane, its count/cap and when a slot frees."""
    import datetime
    exp=_expiry(calls, g if mine>=CAPS.get(g,8) else None)
    when=datetime.datetime.fromtimestamp(exp).strftime('%H:%M:%S') if exp else '?'
    return (f'GHBUDGET: reader cap reached (lane={g} {mine}/{CAPS.get(g)}/h, '
            f'all readers {tot}/{TOTAL}/h, slot frees {when}); no call made, '
            f'use local plans/ or the pusher cache')

def _self_test():
    now=time.time()
    calls=[[now-3500,'cli']]*15+[[now-100,'collect.py']]*5
    m=refusal_message('cli',15,20,calls)
    assert 'lane=cli 15/15/h' in m and 'slot frees' in m, m
    assert _expiry(calls,'cli')==now-3500+3600
    assert group('REVIEW-X')=='worker' and group('collect.py')=='collect.py'
    print('ghbudget self-test PASS:',m)

def gated(raw, caller, ttl=None):
    g = group(caller)
    ttl = TTL.get(g, 300) if ttl is None else ttl
    rl = {}

    def call(method, path, body=None, *a, **k):
        if method != 'GET':
            return raw(method, path, body, *a, **k)
        if path.startswith('/rate_limit'):
            if rl and time.time() - rl['ts'] < 60: return rl['st'], rl['body']
            st, b = raw(method, path, body, *a, **k)
            rl.update(ts=time.time(), st=st, body=b); return st, b
        key = norm(path)
        hit = cache_get(key)
        pointer = ('/branches/' in path or '/git/ref/' in path
                   or ('/contents/' in path and 'ref=muse/' in path)
                   or '/commits?sha=muse/' in path)  # dash v136: live commits list is a mutable pointer; reader-cap 304 staled live panel 60m+ beside v99 landing
        ttl_eff = min(ttl, 240) if pointer else ttl  # v129 mutable pointer
        if hit and time.time() - hit[0] < ttl_eff:
            return hit[1], hit[2]
        if pusher_paused():
            return (hit[1], hit[2]) if hit else (304, {'message': 'GHBUDGET: quota floor, pusher paused; no call made, use local data'})
        ok, mine, tot = allow(caller, pointer=pointer)
        if not ok:
            return (hit[1], hit[2]) if hit else (304, {'message': refusal_message(g, mine, tot, _load()['calls'])})
        st, b = raw(method, path, body, *a, **k)
        if st == 200: cache_put(key, st, b)
        return st, b
    call._ghbudget = True
    return call


def install(caller, ttl=None):
    import sys
    sys.path.insert(0, os.path.expanduser('~/workspace/custom-connectors/custom.github-pat/bin'))
    import gh
    if getattr(gh.call, '_ghbudget', False): return gh
    if hasattr(gh, '_raw_call'):          # gh.py gates every non-writer GET itself (FIX-2235): just name the caller
        if os.environ.get('GH_CALLER') not in ('pusher', 'stage-writer'): os.environ['GH_CALLER'] = caller
        return gh
    gh.call = gated(gh.call, caller, ttl)
    return gh


if __name__ == '__main__':
    import sys
    if '--self-test' in sys.argv: _self_test(); sys.exit(0)
    s = _load()
    import collections
    c = collections.Counter(x[1] for x in s['calls'])
    import datetime as _dt
    lanes={g:{'calls':c.get(g,0),'pointer_calls':sum(1 for x in s['calls'] if x[1]==g and len(x)>2 and x[2]),'cap':CAPS[g],'slot_frees':(_dt.datetime.fromtimestamp(_expiry(s['calls'],g)).strftime('%H:%M:%S') if _expiry(s['calls'],g) else None)} for g in CAPS}
    print(json.dumps({'last_hour_total': len(s['calls']), 'cap_total': TOTAL, 'by_group': dict(c), 'caps': CAPS, 'lanes': lanes}, indent=1))
