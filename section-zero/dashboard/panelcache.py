"""Per-file parse cache for the dashboard collector (v65, 2026-12-12).

collect.py re-read ~5,000 job files and re-scored 124 beat files every run:
panel_times tree 204s + stats 96s + beats 78s + jobfiles 40s + swarms 18s,
runtime 462s on a 1.5-CPU box, so the 150s refresh timed out twice and the
snapshot froze. The expensive step is parsing/scoring ONE file; aggregation
(time windows, counts) is cheap and must stay live. So cache the per-file
parse result keyed by (path, mtime_ns, size) plus the mtimes of the scorer
modules / authority files that decide it. A changed input is a cache miss,
never a stale value — no stale label needed. Aggregations recompute every
run from cached records, so last-hour windows stay exact.
"""
import atexit, json, os, signal, sys, time

_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.panel_cache')
_caches = {}   # name -> {key: value}
_dirty = set()
_seen = {}  # v108: keys touched this run; flush prunes unseen (83MB jobrec of dead mtime keys re-dumped every 10s = collect timeouts 05:28/05:32)
STATS = {}     # name -> {'hit': n, 'miss': n}

def _prune_newest_per_path(cache):
    # v109: extra key parts are scorer/collector mtimes, so every collector
    # edit minted a fresh key per file and old keys were never requested
    # again (jobrec 137,345 keys / 5,885 paths / 83MB; load 18s, flush dump
    # killed collect at 150s and 300s, 05:28-05:46). Keep only the newest
    # key per path; a dropped key only ever costs a recompute.
    best = {}
    for k in cache:
        try:
            a = json.loads(k)
            path, rank = a[0], max(x for x in a[1:] if isinstance(x, (int, float)))
        except Exception:
            continue
        if path not in best or rank > best[path][0]:
            best[path] = (rank, k)
    keep = {k for _r, k in best.values()}
    if len(keep) < len(cache):
        return {k: v for k, v in cache.items() if k in keep}, True
    return cache, False

def _load(name):
    if name not in _caches:
        try:
            with open(os.path.join(_DIR, name + '.json')) as fh:
                _caches[name] = json.load(fh)
        except Exception:
            _caches[name] = {}
        _caches[name], pruned = _prune_newest_per_path(_caches[name])
        if pruned:
            _dirty.add(name)
        STATS.setdefault(name, {'hit': 0, 'miss': 0})
    return _caches[name]

_flushing = [False]
def _flush():
    # v102: atexit flush of the 64MB jobrec cache outlived timeout 150 (collect
    # printed ok 01:58 runtime129.7, SIGTERM at 150s re-entered _flush and
    # re-dumped everything). One flush at a time; dirty cleared up front.
    if _flushing[0]:
        return
    _flushing[0] = True
    names = list(_dirty); _dirty.clear()
    try:
        _flush_names(names)
    finally:
        _flushing[0] = False

def _flush_names(names):
    for name in names:
        # v108: prune keys not seen this run (changed/deleted inputs) when the
        # run touched a real working set; unseen only ever costs a recompute.
        seen = _seen.get(name) or set()
        if len(seen) > 1000 and name in _caches:
            _caches[name] = {k: v for k, v in _caches[name].items() if k in seen}
        try:
            os.makedirs(_DIR, exist_ok=True)
            tmp = os.path.join(_DIR, name + '.json.tmp')
            with open(tmp, 'w') as fh:
                json.dump(_caches[name], fh)
            os.replace(tmp, os.path.join(_DIR, name + '.json'))
        except Exception:
            pass

atexit.register(_flush)

# v67 (13:30): flush only at exit meant a `timeout 150` SIGTERM threw away every
# miss computed so far — after any scorer edit (completeness.py 13:21) the cache
# was cold on every run and every run timed out (13:28, 13:31 x2). Flush every
# 10 s of new misses and on SIGTERM, so a killed run still warms the next one.
_last_flush = [time.time()]

def _on_term(signum, frame):
    if not _flushing[0]:
        _flush()
    sys.exit(128 + signum)

try:
    signal.signal(signal.SIGTERM, _on_term)
except Exception:
    pass

def file_key(path, extra=()):
    """Cache key for one input file + deciding files (scorer, authority)."""
    try:
        st = os.stat(path)
        key = [path, st.st_mtime_ns, st.st_size]
    except Exception:
        return None
    for e in extra:
        try:
            key.append(os.stat(e).st_mtime_ns)
        except Exception:
            key.append(None)
    return json.dumps(key)

def cached(name, key, fn):
    """Return cached JSON-able value for key, else fn() and store it."""
    if key is None:
        return fn()
    c = _load(name)
    _seen.setdefault(name, set()).add(key)
    if key in c:
        STATS[name]['hit'] += 1
        return c[key]
    STATS[name]['miss'] += 1
    val = fn()
    c[key] = val
    _dirty.add(name)
    if time.time() - _last_flush[0] > 120:  # v108: was 10s — full 83MB dump each time; SIGTERM/atexit still flush
        _flush(); _last_flush[0] = time.time()
    return val

def stats():
    return {k: dict(v) for k, v in STATS.items()}
