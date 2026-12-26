"""One render-progress number for every panel, rule and role (DASH-FIX-RATE-WIP,
REV-DASH-V2 S1, Dec 25 2026).

- Done frame: the same test as unit1-build/render/assemble_u1.py: file over
  1000 bytes that PIL verifies AND fully decodes at the expected size. Decode
  results are cached by (absolute path, size, mtime) so a 5-minute hook does not
  re-decode 1,356 PNGs (first pass ~20 ms/frame, later passes only new frames).
- Rate: whole-run mean s/frame since the first done frame, ignoring pauses
  (an interval longer than PAUSE_X x the median interval, e.g. a resume after a
  stop). Range: 10th-90th percentile of 60-frame window rates. Finish = last
  done frame + rate x frames left, labelled ESTIMATE, with a lo-hi range.
  Reason: a rolling 20-frame rate swung 6.1-9.9 s/frame on this render
  (+-70 min on the finish); the whole-run mean agrees with a 120-frame window
  within 0.05 s.
"""
import glob, json, os, statistics, time

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
TARGET = dict(unit="U1", folder=os.path.join(PROJ, "unit1-final/render-gen"), pattern="f_*.png",
              total=1356, size=(1280, 720))
MIN_BYTES = 1000          # assemble_u1.py: getsize(p) <= 1000 -> bad
WINDOW = 60               # frames per window for the range
PAUSE_X = 5.0             # interval > 5x median = a pause, not render time
CACHE = os.path.join(HERE, "render-frames-cache.json")


def frame_done(path, size=None):
    """True when the frame passes assemble_u1.py's test (size, verify, decode)."""
    try:
        if not os.path.isfile(path) or os.path.getsize(path) <= MIN_BYTES:
            return False
        from PIL import Image
        with Image.open(path) as im:
            im.verify()
        with Image.open(path) as im:
            im.load()
            return size is None or tuple(im.size) == tuple(size)
    except Exception:
        return False


def _load_cache(path):
    try:
        return json.load(open(path))
    except (OSError, ValueError):
        return {}


def done_frames(folder, pattern, size=None, cache_path=CACHE):
    """[(mtime, path)] of done frames, sorted by mtime. Cache key: absolute path, size, mtime."""
    cache = _load_cache(cache_path) if cache_path else {}
    out, changed = [], False
    paths = [os.path.abspath(p) for p in glob.glob(os.path.join(folder, pattern))]
    prefix = os.path.abspath(folder) + os.sep
    stale = [k for k in cache if k.startswith(prefix) and k not in set(paths)]
    for k in stale:          # files gone from this folder (e.g. a test dir) leave the cache
        del cache[k]
        changed = True
    for p in paths:
        try:
            st = os.stat(p)
        except OSError:
            continue
        key = p
        sig = [st.st_size, round(st.st_mtime, 3)]
        c = cache.get(key)
        if c and c[:2] == sig:
            ok = c[2]
        else:
            ok = frame_done(p, size)
            # never cache a too-small file: it may be a placeholder still being written
            if st.st_size > MIN_BYTES:
                cache[key] = sig + [ok]
                changed = True
        if ok:
            out.append((st.st_mtime, p))
    if cache_path and changed:
        tmp = cache_path + ".tmp"
        with open(tmp, "w") as f:
            json.dump(cache, f)
        os.replace(tmp, cache_path)
    return sorted(out)


def _pct(xs, q):
    xs = sorted(xs)
    if not xs:
        return None
    k = (len(xs) - 1) * q
    lo, hi = int(k), min(int(k) + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (k - lo)


def stats_from_mtimes(mt, total, window=WINDOW):
    """Pure function (tested): mtimes of done frames -> rate, range, finish."""
    mt = sorted(mt)
    done = len(mt)
    r = dict(done=done, total=total, s_per_frame=None, rate_lo=None, rate_hi=None,
             finish=None, finish_lo=None, finish_hi=None, pauses=0, method="whole-run mean")
    if done >= total and done:
        r.update(finish=mt[-1], finish_lo=mt[-1], finish_hi=mt[-1])
        return r
    if done < 3:
        return r
    iv = [b - a for a, b in zip(mt, mt[1:])]
    med = statistics.median(iv)
    keep = [x for x in iv if med <= 0 or x <= PAUSE_X * med]
    r["pauses"] = len(iv) - len(keep)
    rate = sum(keep) / len(keep) if keep else None
    if not rate or rate <= 0:
        return r
    wins = []
    if len(keep) >= window:
        s = sum(keep[:window])
        wins.append(s / window)
        for i in range(window, len(keep)):
            s += keep[i] - keep[i - window]
            wins.append(s / window)
    lo = _pct(wins, 0.10) if wins else rate
    hi = _pct(wins, 0.90) if wins else rate
    left = total - done
    r.update(s_per_frame=rate, rate_lo=min(lo, rate), rate_hi=max(hi, rate),
             finish=mt[-1] + rate * left, finish_lo=mt[-1] + min(lo, rate) * left,
             finish_hi=mt[-1] + max(hi, rate) * left)
    return r


def progress(target=None, cache_path=CACHE):
    t = dict(TARGET, **(target or {}))
    fr = done_frames(t["folder"], t["pattern"], t.get("size"), cache_path)
    r = stats_from_mtimes([m for m, _ in fr], t["total"])
    r["last_frame_t"] = fr[-1][0] if fr else None
    r["unit"] = t["unit"]
    r["eta"] = r["finish"] if r["done"] < r["total"] else None   # old key, same number
    return r


if __name__ == "__main__":
    t0 = time.time()
    print(json.dumps(progress(), indent=1), f"\n({time.time() - t0:.2f} s)")
