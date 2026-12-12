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
import atexit, json, os

_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.panel_cache')
_caches = {}   # name -> {key: value}
_dirty = set()
STATS = {}     # name -> {'hit': n, 'miss': n}

def _load(name):
    if name not in _caches:
        try:
            with open(os.path.join(_DIR, name + '.json')) as fh:
                _caches[name] = json.load(fh)
        except Exception:
            _caches[name] = {}
        STATS.setdefault(name, {'hit': 0, 'miss': 0})
    return _caches[name]

def _flush():
    for name in list(_dirty):
        try:
            os.makedirs(_DIR, exist_ok=True)
            tmp = os.path.join(_DIR, name + '.json.tmp')
            with open(tmp, 'w') as fh:
                json.dump(_caches[name], fh)
            os.replace(tmp, os.path.join(_DIR, name + '.json'))
        except Exception:
            pass
    _dirty.clear()

atexit.register(_flush)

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
    if key in c:
        STATS[name]['hit'] += 1
        return c[key]
    STATS[name]['miss'] += 1
    val = fn()
    c[key] = val
    _dirty.add(name)
    return val

def stats():
    return {k: dict(v) for k, v in STATS.items()}
