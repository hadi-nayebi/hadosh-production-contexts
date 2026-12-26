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
import glob, json, math, os, re, statistics, time

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.expanduser("~/workspace/projects/section-zero-blender")
_DEFAULT_TARGET = dict(unit="U1", folder=os.path.join(PROJ, "unit1-final/render-gen"), pattern="f_*.png",
                       total=1356, size=(1280, 720))
TARGET_FILE = os.path.join(HERE, "roles", "render-target.json")


def load_target(path=TARGET_FILE):
    """ONE render target (REV-ROLES defect 2): roles/render-target.json, else the
    default. constraint_panel, drift_check and render_wrangler all import TARGET
    from here; for Unit 2 only the json changes."""
    t = dict(_DEFAULT_TARGET)
    try:
        t.update(json.load(open(path)))
    except (OSError, ValueError):
        pass
    if not os.path.isabs(t["folder"]):
        t["folder"] = os.path.join(PROJ, t["folder"])
    t["size"] = tuple(t["size"]) if t.get("size") else None
    return t


TARGET = load_target()
MIN_BYTES = 1000          # assemble_u1.py: getsize(p) <= 1000 -> bad
WINDOW = 60               # frames per window for the range
PAUSE_X = 5.0             # interval > 5x median = a pause, not render time
CACHE = os.path.join(HERE, "render-frames-cache.json")
CACHE_VERSION = 2         # v2 = mode check added; older cache entries are re-tested
RECENT = 120              # level-shift window (frames)
CONTENTION_WINDOW = 60    # contention window (frames)
MODES = ("RGB", "RGBA")   # assemble_u1.check_frames: im.mode not in ('RGB', 'RGBA') -> bad


def frame_done(path, size=None):
    """True when the frame passes assemble_u1.check_frames exactly: >1000 bytes,
    PIL verify + full decode, expected size, mode RGB or RGBA."""
    try:
        if not os.path.isfile(path) or os.path.getsize(path) <= MIN_BYTES:
            return False
        from PIL import Image
        with Image.open(path) as im:
            im.verify()
        with Image.open(path) as im:
            im.load()
            if im.mode not in MODES:
                return False
            return size is None or tuple(im.size) == tuple(size)
    except Exception:
        return False


def frame_decodes(path):
    """True when the file fully decodes as an image (any size/mode). The DEAD
    order's delete criteria are '≤1000 bytes or fail decode'; a wrong-size or
    wrong-mode frame decodes, so it is not a placeholder and must not be
    counted as one (REV-RENDER-RECOVER flag 4)."""
    try:
        from PIL import Image
        with Image.open(path) as im:
            im.verify()
        with Image.open(path) as im:
            im.load()
        return True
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
    if cache.get("__v") != CACHE_VERSION:
        cache = {"__v": CACHE_VERSION}
    out, changed = [], False
    paths = [os.path.abspath(p) for p in glob.glob(os.path.join(folder, pattern))]
    prefix = os.path.abspath(folder) + os.sep
    pset = set(paths)
    stale = [k for k in cache if k.startswith(prefix) and k not in pset]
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
             finish=None, finish_lo=None, finish_hi=None, pauses=0, method="whole-run mean",
             recent_s_per_frame=None, last60_s_per_frame=None, level_shift=None,
             finish_recent=None, finish_effective=None)
    _tv = _int_value(total)
    if _tv is None or _tv <= 0 or _tv > MAX_TOTAL:
        return r   # malformed/huge total: no rate/finish, never a crash
    total = _tv
    if done >= total and done:
        r.update(finish=mt[-1], finish_lo=mt[-1], finish_hi=mt[-1], finish_effective=mt[-1])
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
    # Level shift (REV-ROLES defect 1): the whole-run mean lags a lasting change.
    # Baseline band = p10-p90 of 60-frame windows BEFORE the recent 120 frames;
    # recent rate outside it -> level_shift slow/fast, finish_recent projected.
    rec = keep[-RECENT:] if len(keep) >= RECENT else None
    r["recent_s_per_frame"] = sum(rec) / len(rec) if rec else None
    c60 = keep[-CONTENTION_WINDOW:] if len(keep) >= CONTENTION_WINDOW else None
    r["last60_s_per_frame"] = sum(c60) / len(c60) if c60 else None
    base = wins[:max(0, len(wins) - RECENT)]
    r["level_shift"] = None
    if rec and len(base) >= window:
        blo, bhi = _pct(base, 0.10), _pct(base, 0.90)
        rr = r["recent_s_per_frame"]
        r["level_shift"] = "slow" if rr > bhi else ("fast" if rr < blo else None)
        r["base_lo"], r["base_hi"] = blo, bhi
    r["finish_recent"] = mt[-1] + r["recent_s_per_frame"] * left if rec else None
    r.update(s_per_frame=rate, rate_lo=min(lo, rate), rate_hi=max(hi, rate),
             finish=mt[-1] + rate * left, finish_lo=mt[-1] + min(lo, rate) * left,
             finish_hi=mt[-1] + max(hi, rate) * left)
    # the finish every promise check uses: recent projection while a level shift lasts
    r["finish_effective"] = r["finish_recent"] if r["level_shift"] else r["finish"]
    return r


def cpu_pressure(path="/proc/pressure/cpu"):
    """CPU pressure 'some' avg60 (percent), None if unreadable."""
    try:
        for line in open(path):
            if line.startswith("some"):
                return float(dict(kv.split("=") for kv in line.split()[1:])["avg60"])
    except (OSError, ValueError, KeyError):
        pass
    return None


def competing_processes(min_pct=5.0, limit=5):
    """Processes using CPU beside Blender (ps %cpu), biggest first: [(pct, cmd)]."""
    import subprocess
    try:
        out = subprocess.run(["ps", "-eo", "pcpu=,pid=,args="], capture_output=True, text=True, timeout=10).stdout
    except Exception:
        return []
    me, res = os.getpid(), []
    for line in out.splitlines():
        parts = line.split(None, 2)
        if len(parts) < 3:
            continue
        try:
            pct, pid = float(parts[0]), int(parts[1])
        except ValueError:
            continue
        cmd = parts[2]
        if pid == me or "blender" in cmd.split()[0] or pct < min_pct or cmd.startswith("ps "):
            continue
        res.append((pct, cmd[:80]))
    return sorted(res, reverse=True)[:limit]



MAX_TOTAL = 10 ** 9   # ~1 year of 30 fps frames; past this a total is malformed


def _int_value(v):
    """v as an int when it is an integer-valued non-bool number, else None.
    Ints pass through untouched (never float-converted): math.isfinite
    on a huge int (10**400, e.g. a long-digit filename) raises
    OverflowError unnamed (REV-SYS-DAILIES-TRIGGER-2)."""
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    if isinstance(v, int):
        return v
    return int(v) if math.isfinite(v) and v == int(v) else None


def parity_counts(frame_numbers, total):
    """(odd_done, even_done) counting DISTINCT frame numbers inside
    1..total only. Duplicate names for one frame (f_1.png + f_0001.png)
    count once and stale out-of-range frames (f_9999.png) count never:
    a parity count of files read pass A complete with real odd frames
    missing (REV-SYS-DAILIES-TRIGGER). Non-integer/bool/non-finite
    numbers count nothing; a total that is not a positive integer
    within MAX_TOTAL (huge ints included) counts nothing, never raises."""
    total = _int_value(total)
    if total is None or total <= 0 or total > MAX_TOTAL:
        return 0, 0
    seen = set()
    for n in frame_numbers or ():
        n = _int_value(n)
        if n is not None and 1 <= n <= total:
            seen.add(n)
    return (sum(1 for n in seen if n % 2 == 1),
            sum(1 for n in seen if n % 2 == 0))


def progress(target=None, cache_path=CACHE):
    t = dict(load_target(), **(target or {}))
    fr = done_frames(t["folder"], t["pattern"], t.get("size"), cache_path)
    r = stats_from_mtimes([m for m, _ in fr], t["total"])
    r["last_frame_t"] = fr[-1][0] if fr else None
    r["unit"] = t["unit"]
    # Two-pass parity (SYS-DAILIES-TRIGGER-2): pass A = odd frames (the
    # preview), pass B = even frames. Frame numbers come from the done
    # files' names (f_0001.png) and count DISTINCT in-range numbers only
    # (parity_counts): duplicates and stale out-of-range files never
    # complete a pass, and an unnumbered done file counts in neither.
    numbered = [(mt_, int(m.group(1))) for mt_, p in fr
                for m in [re.search(r"(\d+)(?=\.[^.]+$)", os.path.basename(p))] if m]
    nums = [n for _, n in numbered]
    r["odd_done"], r["even_done"] = parity_counts(nums, t["total"])
    # Last done frame time per pass (SYS-PREVIEW-ESTIMATE-PASS): a
    # completed pass A finished at its last odd frame, however many
    # pass-B frames land after it; last_frame_t alone would read the
    # preview later every poll. In-range numbers only, like the counts.
    _tv = _int_value(t["total"])
    for key, parity in (("odd_last_t", 1), ("even_last_t", 0)):
        ts = [mt_ for mt_, n in numbered
              if _tv is not None and 1 <= n <= _tv and n % 2 == parity]
        r[key] = max(ts) if ts else None
    _tot = _int_value(t["total"])
    _tot = _tot if _tot is not None and 0 < _tot <= MAX_TOTAL else 0
    r["odd_total"] = (_tot + 1) // 2
    r["even_total"] = _tot // 2
    # For the wrangler's DEAD order: where the frames are, which .blend, which
    # register job says the render should be alive, how to restart, and how
    # many placeholder/partial files sit in the folder. The count matches the
    # order's own delete criteria exactly (<=1000 bytes or fails decode,
    # REV-RENDER-RECOVER flag 4): done frames are known-good, so only the
    # non-done files get a decode check (usually just the frame writing).
    r["folder"], r["pattern"] = t["folder"], t["pattern"]
    r["blend"], r["restart_cmd"], r["job"] = t.get("blend"), t.get("restart_cmd"), t.get("job")
    done_paths = {os.path.abspath(p) for _, p in fr}   # abspath both sides of the test below
    n_ph = 0
    for p in glob.glob(os.path.join(t["folder"], t["pattern"])):
        if os.path.abspath(p) in done_paths:
            continue
        try:
            small = os.path.getsize(p) <= MIN_BYTES
        except OSError:
            continue
        if small or not frame_decodes(p):
            n_ph += 1
    r["placeholders"] = n_ph
    r["eta"] = r["finish"] if r["done"] < r["total"] else None   # old key, same number
    return r


if __name__ == "__main__":
    t0 = time.time()
    print(json.dumps(progress(), indent=1), f"\n({time.time() - t0:.2f} s)")
