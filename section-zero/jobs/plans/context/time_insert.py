#!/usr/bin/env python3
"""time_insert.py: RETIRED for beat-compartment films (2026-12-13, JSON_COMPARTMENTS.md): film time is
derived from ordered beat compartments, so an insert is a pause VALUE (tools/audio_layout.py --pause),
never a shift of stored seconds. This tool refuses any root with "sequence". It remains only for
pre-compartment scenes. Original: insert (or remove) N seconds of scene time at time T in a muse-scene/2 film.
Generic and video-agnostic: it knows the muse-scene/2 format (player.js / audio.js headers), nothing about a film.
Works on a split film (ROOT + $include fragments, any stretch size) IN PLACE: every value is edited in the file
that owns it, files keep their layout (json indent=1, ensure_ascii=False, trailing newline), untouched files are
not rewritten. Beat ids never change (only beat start/end move).

  time_insert.py ROOT.json --at T --delta N            insert N s at T (N < 0 removes the window [T, T+|N|])
      [--snap none|beats|bars] [--bar-s S --beat-s S]  round N up to whole beats/bars (grid from spec.music.grid
                                                       if present, else these flags)
      [--extend-audio REGEX]                           audio clips (id or asset) spanning T that may be extended
                                                       by N (e.g. a music bed: it plays on; never a voice line)
      [--force]                                        write even when flags were raised (they are still printed)
      [--dry-run]                                      report only, write nothing
      [--report FILE]                                  write the JSON report there too

What happens (time domains follow the player: a node's `time` and `clock` first column are in its PARENT's
time; its tracks/frames/children are in its LOCAL time after `clock`):
  * GLOBAL scene time >= T moves by N: audio clip time/gainKeys, music edits/fadeOut, signal `at`, grade keys,
    camera/warp clocks (or their tracks when they have no clock), beat/unit start/end, cues used only in
    global time, shared tracks used only in global time, `duration`.
  * Render tree: a node in global time WITH a clock gets an exact HOLD inserted in its clock
    ([T, f(T)] .. [T+N, f(T)], later points +N), so nothing inside it is rewritten (exact: frames after T+N equal
    the old frames at t-N, frames in [T, T+N) equal the old frame at T). A node in global time WITHOUT a clock has
    its time span, track keys and sequence frames shifted, and its children are visited the same way.
  * Anything that would play THROUGH the inserted time is flagged, never silently stretched: a key segment moving
    across T (allowed only if static or a 'hold'), a signal swell in progress at T, a video spanning T, an audio
    clip spanning T (unless --extend-audio matches it), a music edit spanning T when N is not whole bars, motion
    frozen mid-move inside a held subtree, cues/shared tracks used in both global and local time.
  * Removal (N < 0) is the exact inverse: points/keys inside (T, T+|N|) are flagged (allowed only if they are
    the hold an insert created), later ones move back, redundant hold points at T are dropped.
  * 3D spaces (`spaces.<name>`): camera tracks, lens keys and keyed points move with scene time (TIMEINSERT-SPACES-FIX).
Insert followed by the matching removal returns the same files byte for byte (self-test: plans/context/tests/test_time_insert_spaces.py).
Canonical copy: plans/context/time_insert.py (was scattered: J0069, work/5893, work/6150).
"""
import argparse, json, math, os, pathlib, re, sys, tempfile
from decimal import Decimal

INC = '$include'
EPS = 1e-9


# ------------------------------------------------------------------ files + live includes
_NUM = re.compile(r'"(?:[^"\\]|\\.)*"|(-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?)|true|false|null')
def _flat(o, out):
    if isinstance(o, dict):
        out.append(('{', tuple(o.keys())))
        for v in o.values(): _flat(v, out)
    elif isinstance(o, list):
        out.append(('[', len(o)))
        for v in o: _flat(v, out)
    elif isinstance(o, bool) or o is None or isinstance(o, str): out.append(('s', o))
    else: out.append(('n', o))
    return out
def surgical(txt, new):
    """Layout-preserving write for hand-formatted files: replace only number tokens whose value changed.
    Structure must be unchanged (same keys, list lengths, strings)."""
    old = json.loads(txt); fo, fn = _flat(old, []), _flat(new, [])
    if len(fo) != len(fn) or any(a[0] != b[0] or (a[0] != 'n' and a != b) for a, b in zip(fo, fn)):
        raise SystemExit('surgical write: structure changed in a hand-formatted file')
    nums_new = [b[1] for a, b in zip(fo, fn) if a[0] == 'n']; nums_old = [a[1] for a in fo if a[0] == 'n']
    toks = [m for m in _NUM.finditer(txt) if m.group(1) is not None]
    if len(toks) != len(nums_old): raise SystemExit('surgical write: token count mismatch')
    out, last = [], 0
    for m, ov, nv in zip(toks, nums_old, nums_new):
        if float(m.group(1)) != ov: raise SystemExit('surgical write: token/value mismatch')
        if nv != ov or type(nv) != type(ov):
            out.append(txt[last:m.start(1)]); out.append(json.dumps(nv)); last = m.end(1)
    out.append(txt[last:]); r = ''.join(out)
    assert json.loads(r) == new
    return r


def _all_tracks(n):
    """node tracks + space3d prim tracks (prims evaluate on the node's clock, same domain as node tracks) - row 6150"""
    out = list((n.get('tracks') or {}).items())
    for k, p in enumerate(n.get('prims') or []):
        if isinstance(p, dict):
            out += [(f"prim{k}.{tk}", tv) for tk, tv in (p.get('tracks') or {}).items()]
    return out


class Film:
    def __init__(self, root):
        self.root_path = pathlib.Path(root).resolve(); self.files = {}; self.dirty = set(); self.noncanon = set()
        self.root = self.load(self.root_path)

    def load(self, p):
        p = pathlib.Path(p).resolve()
        if p not in self.files:
            txt = p.read_text(); self.files[p] = json.loads(txt)
            self.layout = getattr(self, 'layout', {})
            for ind in (1, 2, None, 0, 3, 4):
              for ea in (False, True):
                for nl in ('\n', ''):
                  if txt == json.dumps(self.files[p], ensure_ascii=ea, indent=ind) + nl:
                    self.layout[p] = (ind, ea, nl); break
                if p in self.layout: break
              if p in self.layout: break
            if p not in self.layout: self.orig_txt = getattr(self, 'orig_txt', {}); self.orig_txt[p] = txt
        return self.files[p]

    def load_all(self):
        todo = [self.root]
        while todo:
            v = todo.pop()
            if isinstance(v, list): todo.extend(v)
            elif isinstance(v, dict):
                if INC in v:
                    for r in (v[INC] if isinstance(v[INC], list) else [v[INC]]):
                        fp = (self.root_path.parent / str(r).split('#')[0]).resolve()
                        if fp not in self.files: todo.append(self.load(fp))
                todo.extend(x for k, x in v.items() if k != INC)
        return self

    def target(self, ref):
        """Live object at file#pointer (edits land in the owning file)."""
        ref = str(ref); fp = (self.root_path.parent / ref.split('#')[0]).resolve()
        v = self.load(fp); ptr = ref.split('#', 1)[1] if '#' in ref else ''
        for part in ptr.split('/')[1:]:
            k = part.replace('~1', '/').replace('~0', '~')
            v = v[int(k)] if isinstance(v, list) else v[k]
        return fp, v

    def owner_of(self, obj, fp):
        return fp

    def elems(self, lst, fp):
        """(file, element) for a list, includes spliced in place (live)."""
        for e in lst:
            if isinstance(e, dict) and INC in e and len(e) == 1:
                f2, g = self.target(e[INC])
                yield from self.elems(g, f2)
            else:
                yield fp, e

    def entries(self, d, fp):
        """(file, owner dict, key, value) for a dict, object includes merged (live)."""
        for k, v in d.items():
            if k != INC: yield fp, d, k, v
        if INC in d:
            for r in (d[INC] if isinstance(d[INC], list) else [d[INC]]):
                f2, g = self.target(r)
                yield from self.entries(g, f2)

    def get(self, d, fp, key, default=None):
        for f, own, k, v in self.entries(d, fp):
            if k == key: return f, own, v
        return fp, None, default

    def write(self):
        out = []
        for p in sorted(self.dirty):
            if p in getattr(self, 'orig_txt', {}):
                txt = surgical(self.orig_txt[p], self.files[p])
            else:
                ind, ea, nl = self.layout.get(p, (1, False, '\n'))
                txt = json.dumps(self.files[p], ensure_ascii=ea, indent=ind) + nl
            fd, tmp = tempfile.mkstemp(dir=str(p.parent), prefix='.ti-')
            with os.fdopen(fd, 'w') as f: f.write(txt)
            os.replace(tmp, p)          # new inode: hard-linked copies of the old file stay untouched
            out.append(str(p))
        return out


def fmt_check(film):
    """Every file must already be in the canonical layout, or rewriting it would change unrelated bytes."""
    return sorted(str(p) for p in film.noncanon)


# ------------------------------------------------------------------ number helpers
def ndec(x):
    if isinstance(x, int): return 0
    s = repr(float(x))
    if 'e' in s or 'E' in s: return 12
    return len(s.split('.')[1]) if '.' in s else 0


class Shift:
    def __init__(self, T, N):
        self.T, self.N = T, N; self.nd = max(6, ndec(T), ndec(N))
        self.lo, self.hi = (T, T + N) if N > 0 else (T, T - N)   # removal window (lo, hi)

    def num(self, x):
        y = _exact_add(x, self.N)
        if float(y).is_integer() and abs(y) < 1e15 and isinstance(x, int): return int(y)
        return y

    def ins(self): return self.N > 0


def _exact_add(x, n):
    """x + n as a decimal sum (173.585, never 173.58499999999998). The removal subtracts the same way, which gives
    every value with up to 16 significant digits back exactly; the rest (int spelling, 17-digit floats) is put back
    exactly from the insert report's journal (`--undo`)."""
    return float(Decimal(repr(float(x))) + Decimal(repr(float(n))))


def journal(old, new, n, ptr=''):
    """[pointer, original] for every changed number the plain removal would not restore bit for bit."""
    out = []
    if isinstance(old, dict) and isinstance(new, dict):
        for k in old:
            if k in new: out += journal(old[k], new[k], n, ptr + '/' + str(k).replace('~', '~0').replace('/', '~1'))
    elif isinstance(old, list) and isinstance(new, list) and len(old) == len(new):
        for i, (a, b) in enumerate(zip(old, new)): out += journal(a, b, n, f'{ptr}/{i}')
    elif isinstance(old, (int, float)) and not isinstance(old, bool) and isinstance(new, (int, float)) and old != new:
        back = _exact_add(new, -n)
        if back != old or type(back) is not type(old): out.append([ptr, old])
    return out


def apply_undo(film, spots):
    """Put back the journalled originals (only where the current value is that original to within 1e-9 s)."""
    n = 0
    for fname, items in spots.items():
        p = (film.root_path.parent / fname).resolve()
        if p not in film.files: continue
        for ptr, orig in items:
            parts = [x.replace('~1', '/').replace('~0', '~') for x in ptr.split('/')[1:]]
            v = film.files[p]
            try:
                for k in parts[:-1]: v = v[int(k)] if isinstance(v, list) else v[k]
                last = int(parts[-1]) if isinstance(v, list) else parts[-1]
                cur = v[last]
                if isinstance(cur, (int, float)) and abs(cur - orig) < 1e-9 and (cur != orig or type(cur) is not type(orig)):
                    v[last] = orig; n += 1; film.dirty.add(p)
            except (KeyError, IndexError, ValueError, TypeError): pass
    return n


# ------------------------------------------------------------------ the editor
class Editor:
    def __init__(self, film, T, N, extend_audio=None):
        self.f = film; self.s = Shift(T, N); self.T, self.N = T, N
        self.flags = []; self.warnings = []; self.changes = {}
        self.extend = re.compile(extend_audio) if extend_audio else None
        spec = film.root; fp = film.root_path
        self.cues = {}
        cf, co, cv = film.get(spec, fp, 'cues', None)
        if isinstance(cv, dict):
            for f, own, k, v in film.entries(cv, cf): self.cues[k] = (f, own)
        self.shared = {}
        sf, so, sv = film.get(spec, fp, 'tracks', None)
        if isinstance(sv, dict):
            for f, own, k, v in film.entries(sv, sf): self.shared[k] = (f, own)
        self.cue_dom = {}; self.track_dom = {}
        self.off = 0.0; self.T0 = T; self.dtag = 'g'

    # ---- offset domains (5893): local = global - off, slope 1 over the removed window -> values shift like global ones
    def enter(self, off):
        prev = (self.s, self.T, self.off, self.dtag)
        self.off = off; self.T = self.T0 - off; self.s = Shift(self.T, self.N)
        self.dtag = 'g' if abs(off) < 1e-9 else 'o%.6f' % off
        return prev
    def leave(self, prev): self.s, self.T, self.off, self.dtag = prev

    # ---- bookkeeping
    def flag(self, kind, where, detail): self.flags.append({'kind': kind, 'where': where, 'detail': detail})
    def warn(self, kind, where, detail): self.warnings.append({'kind': kind, 'where': where, 'detail': detail})

    def touch(self, fp, what):
        self.f.dirty.add(fp); k = str(fp.name); self.changes.setdefault(k, {}); self.changes[k][what] = self.changes[k].get(what, 0) + 1

    def is_cue_ref(self, v):
        return isinstance(v, str) or (isinstance(v, list) and len(v) == 2 and isinstance(v[0], str) and isinstance(v[1], (int, float)))

    def cue_val(self, v, seen=()):
        if isinstance(v, (int, float)) and not isinstance(v, bool): return float(v)
        if not self.is_cue_ref(v): raise ValueError('not a time: ' + repr(v)[:40])
        name, off = (v if isinstance(v, list) else [v, 0])
        if name not in self.cues or name in seen: raise ValueError('unresolved cue ' + str(name))
        f, own = self.cues[name]
        return self.cue_val(own[name], seen + (name,)) + off

    def note_cue(self, v, dom):
        if self.is_cue_ref(v):
            name = v if isinstance(v, str) else v[0]
            if dom in self.cue_dom.get(name, set()): return
            self.cue_dom.setdefault(name, set()).add(dom)
            if name in self.cues:
                f, own = self.cues[name]; inner = own[name]
                if self.is_cue_ref(inner): self.note_cue(inner, dom)

    # ---- one GLOBAL time value (numbers move; cue refs are handled by the cue pass)
    def mv(self, x, start=True):
        """start=True: moves when x >= T (window end on removal); start=False (a span END): only when x > T."""
        if not isinstance(x, (int, float)) or isinstance(x, bool): return x
        edge = self.T if self.s.ins() else self.s.hi
        return self.s.num(x) if (x >= edge if start else x > edge) else x

    def in_window(self, x):
        return isinstance(x, (int, float)) and not self.s.ins() and self.s.lo + EPS < x < self.s.hi - EPS

    # ---- keys [[t, v, mode?], ...] in global time
    def static(self, keys, i):
        """the segment ARRIVING at keys[i] shows no change (same value, or a 'hold' that jumps only at its end)"""
        if i <= 0 or i >= len(keys): return True
        return keys[i][1] == keys[i - 1][1] or (len(keys[i]) > 2 and keys[i][2] == 'hold')

    def keys(self, keys, fp, where, what='keys'):
        if not isinstance(keys, list) or not keys or not all(isinstance(k, list) and k for k in keys): return
        ts = []
        for k in keys:
            self.note_cue(k[0], self.dtag)
            try: ts.append(self.cue_val(k[0]))
            except ValueError: ts.append(None)
        T = self.T
        for i, t in enumerate(ts):
            if t is None: continue
            if self.s.ins():
                if i > 0 and ts[i - 1] is not None and ts[i - 1] < T - EPS and t > T + EPS and not self.static(keys, i):
                    self.flag('moving-across-T', where, f'segment {ts[i-1]}->{t} changes value across T')
                exact = abs(t - T) < EPS
                if exact and not self.static(keys, i) and not self.static(keys, i + 1):
                    self.flag('moving-across-T', where, f'motion arrives and leaves at key {t} = T')
                # a key exactly at T moves with the later content unless only the segment after it is static
                shift = t > T + EPS or (exact and (self.static(keys, i) or not self.static(keys, i + 1)))
            else:
                if self.in_window(t): self.flag('key-inside-removed-window', where, f'key at {t}')
                shift = t >= self.s.hi - EPS
            if shift and isinstance(keys[i][0], (int, float)):
                keys[i][0] = self.s.num(keys[i][0]); self.touch(fp, what)

    def space_keys(self, sp, fp, where):
        """every time key of one space: camera.tracks.*, camera.lens.*, points.* ({keys:[...]} or [[t,[x,y,z]],...])"""
        cam = sp.get('camera') or {}
        for sec in ('tracks', 'lens'):
            for tk, tv in (cam.get(sec) or {}).items():
                if isinstance(tv, dict) and isinstance(tv.get('keys'), list): self.keys(tv['keys'], fp, f'{where}:{sec}.{tk}', 'space keys')
                elif isinstance(tv, list): self.track(tv, fp, f'{where}:{sec}.{tk}')
                elif isinstance(tv, dict): self.track(tv, fp, f'{where}:{sec}.{tk}')
        for pk, pv in (sp.get('points') or {}).items():
            if isinstance(pv, dict) and isinstance(pv.get('keys'), list): self.keys(pv['keys'], fp, f'{where}:points.{pk}', 'space keys')
            elif isinstance(pv, list) and pv and all(isinstance(x, list) and len(x) >= 2 and isinstance(x[1], list) for x in pv):
                self.keys(pv, fp, f'{where}:points.{pk}', 'space keys')

    def track(self, v, fp, where):
        if isinstance(v, list): self.keys(v, fp, where, 'track keys')
        elif isinstance(v, dict):
            if 'use' in v: self.track_dom.setdefault(v['use'], set()).add(self.dtag)
            if 'base' in v: self.track(v['base'], fp, where)

    def local_track(self, v):
        if isinstance(v, list):
            for k in v:
                if isinstance(k, list) and k: self.note_cue(k[0], 'l')
        elif isinstance(v, dict):
            if 'use' in v: self.track_dom.setdefault(v['use'], set()).add('l')
            if 'base' in v: self.local_track(v['base'])

    # ---- piecewise-linear clock [[T_parent, t_local], ...]: exact hold
    def clock(self, cl, fp, where):
        for p in cl: self.note_cue(p[0], self.dtag)
        if any(not isinstance(a, (int, float)) for a, _ in cl):
            self.flag('clock-uses-cue', where, 'clock points named by cues are not edited'); return None
        pts = [[float(a), b] for a, b in cl]
        if self.s.ins():
            T = self.T; u = _map(pts, T); out = []; added = False
            for a, b in cl:
                if a < T - EPS: out.append([a, b])
                elif abs(a - T) < EPS:
                    out.append([a, b]); out.append([self.s.num(a), b]); added = True
                else:
                    if not added: out += [[T, _r(u)], [self.s.num(T), _r(u)]]; added = True
                    out.append([self.s.num(a), b])
            if not added: out += [[T, _r(u)], [self.s.num(T), _r(u)]]
            cl[:] = out; self.touch(fp, 'clock holds')
            return u
        lo, hi = self.s.lo, self.s.hi
        if abs((_map(pts, hi) - _map(pts, lo)) - (hi - lo)) < 1e-6 and not any(lo + EPS < a < hi - EPS for a, _ in pts):
            ml, mh = _map(pts, lo), _map(pts, hi); newoff = self.off + (lo - ml); n = 0
            for p in cl:
                a, b = p
                sa, sb = a >= hi - EPS, b >= mh - EPS
                if sa != sb and not (a < lo + EPS and b < ml + EPS): self.flag('clock-key-straddles', where, f'{p}')
                if sa: p[0] = self.s.num(a); n += 1
                if sb: p[1] = Shift(ml, self.N).num(b); n += 1
            if n: self.touch(fp, 'clock offset shift')
            return ('offset', newoff)
        if where in os.environ.get('STATIC_OK', '').split(',') and abs(_map(pts, lo) - _map(pts, hi)) > 1e-6:
            ins = [p for p in cl if lo + EPS < p[0] < hi - EPS]
            ml, mh = _map(pts, lo), _map(pts, hi)
            out = [p for p in cl if p[0] < lo - EPS] + [[lo, _r(ml)], [_r(lo + 0.001), _r(mh)]] + [[self.s.num(a), b] for a, b in cl if a >= hi - EPS]
            self.warn('static-jump', where, f'subtree verified static over local [{ml}, {mh}]: clock {ins} -> jump at {lo} (1 ms, no frame inside)')
            cl[:] = out; self.touch(fp, 'clock static jump'); return None
        if abs(_map(pts, lo) - _map(pts, hi)) > 1e-6:
            self.flag('removal-cuts-content', where, f'clock is not held over [{lo}, {hi}]')
        out = []
        for a, b in cl:
            if lo + EPS < a < hi - EPS: continue                       # points inside the held window
            if abs(a - hi) < EPS and out and abs(out[-1][0] - lo) < EPS and abs(out[-1][1] - b) < 1e-9: continue
            out.append([self.s.num(a), b] if a >= hi - EPS else [a, b])
        for i, (a, b) in enumerate(out):                             # drop the hold start if it is now redundant
            if abs(a - lo) < EPS:
                prv = out[i - 1] if i > 0 else None; nxt = out[i + 1] if i + 1 < len(out) else None
                sl = lambda p, q: (q[1] - p[1]) / (q[0] - p[0])
                si = sl(prv, out[i]) if prv else 1.0; so = sl(out[i], nxt) if nxt else 1.0
                if abs(si - so) < 1e-9 and (prv or nxt): out.pop(i)
                break
        cl[:] = out; self.touch(fp, 'clock holds')
        return _map(pts, lo)

    # ---- render tree
    def kids(self, n, fp):
        return list(self.f.elems(n.get('children') or [], fp))

    def node(self, n, fp, where, dom_global):
        here = where + '/' + str(n.get('id', '?'))
        if not dom_global:          # local time inside a held clock: nothing is rewritten, usage domains recorded
            for v in (n.get('time') or []): self.note_cue(v, 'l')
            for p in (n.get('clock') or []): self.note_cue(p[0], 'l')
            for k, v in _all_tracks(n): self.local_track(v)
            for fr in (n.get('frames') or []): self.note_cue(fr[0], 'l')
            for f2, c in self.kids(n, fp): self.node(c, f2, here, False)
            return
        if isinstance(n.get('time'), list) and len(n['time']) == 2:
            for v in n['time']: self.note_cue(v, self.dtag)
            a, b = n['time']
            if self.in_window(a) or self.in_window(b): self.flag('span-edge-inside-removed-window', here, str(n['time']))
            na, nb = self.mv(a, True), self.mv(b, False)
            if [na, nb] != [a, b]: n['time'] = [na, nb]; self.touch(fp, 'node spans')
            if n.get('type') == 'video':
                try:
                    a0, b0 = (self.cue_val(x) for x in (a, b))
                    if a0 < self.T < b0: self.flag('video-spans-T', here, 'a playing video would jump')
                except ValueError: pass
        if isinstance(n.get('clock'), list):
            u = self.clock(n['clock'], fp, here)
            if isinstance(u, tuple):
                prev = self.enter(u[1])
                for k, v in _all_tracks(n): self.track(v, fp, here + ':' + k)
                if isinstance(n.get('frames'), list): self.keys(n['frames'], fp, here + ':frames', 'sequence frames')
                for f2, c in self.kids(n, fp): self.node(c, f2, here, True)
                self.leave(prev); return
            for f2, c in self.kids(n, fp): self.node(c, f2, here, False)
            for k, v in _all_tracks(n): self.local_track(v)
            for fr in (n.get('frames') or []): self.note_cue(fr[0], 'l')
            if self.s.ins(): self.scan_local(n, fp, here, u, own=True)
            return
        for k, v in _all_tracks(n): self.track(v, fp, here + ':' + k)
        if isinstance(n.get('frames'), list): self.keys(n['frames'], fp, here + ':frames', 'sequence frames')
        for f2, c in self.kids(n, fp): self.node(c, f2, here, True)

    def scan_local(self, n, fp, where, u, own=False):
        """Inside a held subtree: flag motion the hold would freeze mid-move (u = the subtree's local time of T)."""
        if u is None: return
        if not own:
            if isinstance(n.get('time'), list) and len(n['time']) == 2:
                try:
                    a, b = (self.cue_val(x) for x in n['time'])
                    if not (a <= u < b): return
                except ValueError: pass
            if n.get('type') == 'video': self.flag('video-frozen-by-hold', where, f'local {u:.4f}')
            if isinstance(n.get('clock'), list):
                try: u = _map([[self.cue_val(a), b] for a, b in n['clock']], u)
                except ValueError: return
        for k, v in _all_tracks(n):
            keys = self.resolve_track(v)
            if keys: self.moving_at(keys, u, where + ':' + k)
        for f2, c in self.kids(n, fp): self.scan_local(c, f2, where + '/' + str(c.get('id', '?')), u)

    def resolve_track(self, v, depth=0):
        if depth > 8: return None
        if isinstance(v, list): return v
        if isinstance(v, dict):
            if 'use' in v and v['use'] in self.shared:
                f, own = self.shared[v['use']]; return self.resolve_track(own[v['use']], depth + 1)
            if 'base' in v: return self.resolve_track(v['base'], depth + 1)
        return None

    def moving_at(self, keys, u, where):
        try: ts = [self.cue_val(k[0]) for k in keys]
        except (ValueError, TypeError): return
        for i in range(1, len(ts)):
            if ts[i - 1] < u < ts[i] and not self.static(keys, i):
                self.flag('frozen-mid-move', where, f'local {u:.4f} inside moving segment {ts[i-1]}->{ts[i]}'); return

    # ---- signals (always scene time)
    def signal(self, sp, fp, where):
        at = sp.get('at')
        lst = at if (isinstance(at, list) and not self.is_cue_ref(at)) else [at]
        for v in lst: self.note_cue(v, 'g')
        try: times = [self.cue_val(v) for v in lst]
        except ValueError: times = []
        for t in times:
            if sp.get('type') == 'pulse':
                L = (0.08 if sp.get('attack') is None else sp['attack']) + (0.35 if sp.get('release') is None else sp['release'])
            elif sp.get('type') == 'bounce': L = _bounce_len(sp)
            else: L = 0
            if self.s.ins() and t < self.T < t + L: self.flag('signal-active-at-T', where, f'swell {t}..{t+L:.3f}')
            if not self.s.ins() and (self.in_window(t) or t < self.s.lo < t + L): self.flag('signal-in-removed-window', where, str(t))
        if isinstance(at, list) and not self.is_cue_ref(at):
            new = [self.mv(v) for v in at]
            if new != at: sp['at'] = new; self.touch(fp, 'signals')
        elif isinstance(at, (int, float)):
            nv = self.mv(at)
            if nv != at: sp['at'] = nv; self.touch(fp, 'signals')

    def bed(self, c):
        return bool(self.extend) and bool(self.extend.search(str(c.get('id', ''))) or self.extend.search(str(c.get('asset', ''))))

    # ---- everything
    def run(self):
        F = self.f; spec = F.root; fp = F.root_path; T, N = self.T, self.N
        if isinstance(spec.get('duration'), (int, float)) and spec['duration'] > T:
            spec['duration'] = self.s.num(spec['duration']); self.touch(fp, 'duration')
        gf, go, g = F.get(spec, fp, 'grade')
        if isinstance(g, dict) and isinstance(g.get('keys'), list): self.keys(g['keys'], gf, 'grade', 'grade keys')
        # audio clips
        af, ao, alist = F.get(spec, fp, 'audio', [])
        for f2, c in F.elems(alist or [], af):
            where = 'audio/' + str(c.get('id', c.get('asset', '?'))); a, b = c['time']
            if self.s.ins() and a < T < b:
                if self.bed(c): c['time'] = [a, self.s.num(b)]; self.touch(f2, 'audio extended')
                else: self.flag('audio-spans-T', where, f'{a}-{b} would play through the insert (use --extend-audio for a bed)')
            elif not self.s.ins() and (self.in_window(a) or self.in_window(b) or (a < self.s.lo and b > self.s.hi)):
                if a < self.s.lo and b > self.s.hi and self.bed(c): c['time'] = [a, self.s.num(b)]; self.touch(f2, 'audio extended')
                else: self.flag('audio-in-removed-window', where, f'{a}-{b}')
            else:
                na, nb = self.mv(a, True), self.mv(b, False)
                if [na, nb] != [a, b]: c['time'] = [na, nb]; self.touch(f2, 'audio clips')
            # AUDIO-BASE-100 (Hadi 2026-12-13 15:52/15:55): a voice-mode variant may carry its own absolute window
            # (voices.<key>.time). It must move exactly like its clip, or that mode's narration drifts off its picture
            # (live v95: B016-B031 Ravi variants stayed put while their clips moved +6.0/+8.3 s -> overlap at 1:24).
            for vk, vv in (c.get('voices') or {}).items():
                if isinstance(vv, dict) and isinstance(vv.get('time'), list) and len(vv['time']) == 2:
                    va, vb = vv['time']
                    nva, nvb = self.mv(va, True), self.mv(vb, False)
                    if [nva, nvb] != [va, vb]: vv['time'] = [nva, nvb]; self.touch(f2, 'voice variant windows')
            ks = c.get('gainKeys')
            if isinstance(ks, list):
                for i, k in enumerate(ks):
                    if self.s.ins():
                        if i and ks[i - 1][0] < T < k[0] and ks[i - 1][1] != k[1] and a < T < b:
                            self.warn('gain-ramp-across-T', where, f'{ks[i-1][0]}->{k[0]} ramp gets {N} s longer (slow level automation)')
                        if k[0] >= T: k[0] = self.s.num(k[0]); self.touch(f2, 'gain keys')
                    else:
                        if self.in_window(k[0]): self.flag('gain-key-in-removed-window', where, str(k[0]))
                        elif k[0] >= self.s.hi - EPS: k[0] = self.s.num(k[0]); self.touch(f2, 'gain keys')
        # music bus (audio.js spec.music)
        mf, mo, m = F.get(spec, fp, 'music')
        if isinstance(m, dict):
            grid = m.get('grid') or {}; bar = grid.get('bar_s')
            for i, e in enumerate(m.get('edits') or []):
                a0 = e['at']; end = a0 + (e['bars'][1] - e['bars'][0] + 1) * bar
                nb = abs(N) / bar if bar else None; whole = nb and abs(nb - round(nb)) < 1e-6
                if self.s.ins() and a0 < T < end:
                    if whole: e['bars'][1] += int(round(nb)); self.touch(mf, 'music bars extended')
                    else: self.flag('music-edit-spans-T', f'music/edit{i}', f'insert {N} s is not whole bars ({bar} s): use --snap bars')
                elif not self.s.ins() and a0 < self.s.lo and end > self.s.hi:
                    if whole: e['bars'][1] -= int(round(nb)); self.touch(mf, 'music bars shortened')
                    else: self.flag('music-edit-spans-window', f'music/edit{i}', 'removal is not whole bars')
                elif self.in_window(a0): self.flag('music-edit-in-removed-window', f'music/edit{i}', str(a0))
                else:
                    na = self.mv(a0)
                    if na != a0: e['at'] = na; self.touch(mf, 'music edits')
            fo = m.get('fadeOut')
            if isinstance(fo, dict) and isinstance(fo.get('at'), (int, float)):
                na = self.mv(fo['at'])
                if na != fo['at']: fo['at'] = na; self.touch(mf, 'music fadeOut')
        # signals
        sf, so, sv = F.get(spec, fp, 'signals')
        if isinstance(sv, dict):
            for f2, own, k, sp in F.entries(sv, sf): self.signal(sp, f2, 'signals/' + k)
        # cameras / warps: clock -> hold; no clock -> their tracks are scene time
        for sec in ('cameras', 'warps'):
            cf, co, cv = F.get(spec, fp, sec)
            if not isinstance(cv, dict): continue
            for f2, own, k, sp in F.entries(cv, cf):
                if not isinstance(sp, dict): continue
                where = f'{sec}/{k}'
                if isinstance(sp.get('clock'), list):
                    u = self.clock(sp['clock'], f2, where)
                    if isinstance(u, tuple):
                        prev = self.enter(u[1])
                        for tk, tv in (sp.get('tracks') or {}).items(): self.track(tv, f2, where + ':' + tk)
                        if 'pose' in sp: self.track(sp['pose'], f2, where + ':pose')
                        self.leave(prev); continue
                    tr = dict(sp.get('tracks') or {});  tr.update({'pose': sp['pose']} if 'pose' in sp else {})
                    for tk, tv in tr.items():
                        self.local_track(tv)
                        keys = self.resolve_track(tv)
                        if keys and self.s.ins() and u is not None: self.moving_at(keys, u, where + ':' + tk)
                else:
                    for tk, tv in (sp.get('tracks') or {}).items(): self.track(tv, f2, where + ':' + tk)
                    if 'pose' in sp: self.track(sp['pose'], f2, where + ':pose')
        # 3D spaces (spaces.<name>, space3d): camera tracks, lens keys and keyed points are SCENE time unless the
        # space has its own clock (then an exact hold like cameras). Before TIMEINSERT-SPACES-FIX (row 9221,
        # 2026-12-13) this pass did not exist: inserts left every `spaces` key behind, so the B036 camera drop
        # played 5.6 s early on staging. A space key the insert cannot place is flagged, never skipped.
        spf, spo, spv = F.get(spec, fp, 'spaces')
        if isinstance(spv, dict):
            for f2, own, k, sp in F.entries(spv, spf):
                if k in ('_readme', 'why') or not isinstance(sp, dict): continue
                where = f'spaces/{k}'
                if isinstance(sp.get('clock'), list):
                    u = self.clock(sp['clock'], f2, where)
                    if isinstance(u, tuple):
                        prev = self.enter(u[1]); self.space_keys(sp, f2, where); self.leave(prev)
                    continue
                self.space_keys(sp, f2, where)
        # beats / units (editorial times in scene seconds; ids never change)
        for sec in ('beats', 'units'):
            bf, bo, bl = F.get(spec, fp, sec, [])
            for f2, b in F.elems(bl or [], bf):
                if not isinstance(b, dict): continue
                for key, start in (('start', True), ('end', False)):
                    if isinstance(b.get(key), (int, float)):
                        if self.in_window(b[key]): self.flag(f'{sec[:-1]}-{key}-in-removed-window', str(b.get('id')), str(b[key]))
                        nv = self.mv(b[key], start)
                        if nv != b[key]: b[key] = nv; self.touch(f2, f'{sec} times')
        # render tree
        rf, ro, rn = F.get(spec, fp, 'root')
        if isinstance(rn, dict): self.node(rn, rf, '', True)
        # cues: a cue moves only when every use is in scene time (an unused cue is a named scene time)
        for name, (f2, own) in self.cues.items():
            dom = self.cue_dom.get(name, {'g'}); v = own[name]
            if 'l' not in dom and len(dom) >= 1 and dom != {'g'}:
                offs = sorted(0.0 if d == 'g' else float(d[1:]) for d in dom)
                if isinstance(v, (int, float)):
                    mv = [v >= self.T0 - o + abs(N) - EPS for o in offs]; stay = [v < self.T0 - o + EPS for o in offs]
                    if all(mv) or all(stay):
                        prev = self.enter(offs[0])
                        if self.in_window(v): self.flag('cue-in-removed-window', 'cues/' + name, str(v))
                        nv = self.mv(v); self.leave(prev)
                        if nv != v: own[name] = nv; self.touch(f2, 'cues')
                    else: self.flag('cue-ambiguous-offsets', 'cues/' + name, f'{v} offs {offs}')
                else:
                    base = v[0] if isinstance(v, list) else v; off = v[1] if isinstance(v, list) else 0
                    if len(offs) == 1 and abs(off + offs[0]) < 1e-6 and self.cue_dom.get(base, {'g'}) <= {'g', 'o%.6f' % offs[0]}:
                        self.warn('cue-ref-follows-base', 'cues/' + name, f'{v} in offset {offs[0]} moves with its base')
                    else: self.flag('cue-ref-in-offset-domain', 'cues/' + name, str(v))
                continue
            if dom == {'g'}:
                if isinstance(v, (int, float)):
                    if self.in_window(v): self.flag('cue-in-removed-window', 'cues/' + name, str(v))
                    nv = self.mv(v)
                    if nv != v: own[name] = nv; self.touch(f2, 'cues')
                else:
                    try:
                        old = self.cue_val(v); base = self.cue_val(v[0] if isinstance(v, list) else v)
                        if (old >= T) != (base >= T): self.flag('cue-offset-crosses-T', 'cues/' + name, 'base and offset straddle T')
                    except ValueError: pass
            elif dom == {'g', 'l'}:
                try:
                    if self.cue_val(v) >= T: self.flag('cue-used-in-two-time-domains', 'cues/' + name, 'used in scene and local time')
                except ValueError: pass
        for name, (f2, own) in self.shared.items():
            dom = self.track_dom.get(name, set())
            if len(dom) == 1 and next(iter(dom)).startswith('o'):
                prev = self.enter(float(next(iter(dom))[1:])); self.track(own[name], f2, 'tracks/' + name); self.leave(prev); continue
            if len(dom) > 1 and 'l' not in dom:
                self.flag('shared-track-in-two-offset-domains', 'tracks/' + name, str(sorted(dom))); continue
            if dom == {'g'}: self.track(own[name], f2, 'tracks/' + name)
            elif dom == {'g', 'l'}: self.flag('shared-track-in-two-time-domains', 'tracks/' + name, 'used in scene and local time')
        return self


def _r(x): return round(x, 9)


def _map(pts, t):
    if t <= pts[0][0]: return pts[0][1] + (t - pts[0][0])
    for i in range(1, len(pts)):
        a, b = pts[i - 1]; c, d = pts[i]
        if t <= c: return b + (t - a) * (d - b) / (c - a)
    a, b = pts[-1]; return b + (t - a)


def _bounce_len(p):
    g = p.get('gravity') or 2400; ratio = 0.3 if p.get('ratio') is None else p['ratio']; hops = 2 if p.get('hops') is None else p['hops']
    dwell = 0.04 if p.get('dwell') is None else p['dwell']; H = p.get('height', 0); L = 0
    for i in range(hops):
        L += dwell + 2 * math.sqrt(2 * H / g); H *= ratio
    return max(L, p.get('squashTime') or 0.09)


def grid_of(film, bar_s, beat_s):
    m = film.get(film.root, film.root_path, 'music')[2]
    g = (m or {}).get('grid') or {}
    return g.get('bar_s', bar_s), g.get('beat_s', beat_s)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('root'); ap.add_argument('--at', type=float, required=True); ap.add_argument('--delta', type=float, required=True)
    ap.add_argument('--snap', choices=['none', 'beats', 'bars'], default='none')
    ap.add_argument('--bar-s', type=float); ap.add_argument('--beat-s', type=float)
    ap.add_argument('--extend-audio'); ap.add_argument('--force', action='store_true'); ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--report'); ap.add_argument('--undo', help='report of the insert being reverted (restores int spellings)')
    a = ap.parse_args(argv)
    import json as _json
    if _json.load(open(a.root)).get('sequence'):
        raise SystemExit('time_insert: RETIRED for beat-compartment films -- an insert is a pause value: '
                         'tools/audio_layout.py ROOT --pause <beat> <s> (plans/context/JSON_COMPARTMENTS.md)')
    film = Film(a.root).load_all()
    N = a.delta
    if a.snap != 'none':
        bar, beat = grid_of(film, a.bar_s, a.beat_s); unit = bar if a.snap == 'bars' else beat
        if not unit: sys.exit('--snap needs a grid: spec.music.grid or --bar-s / --beat-s')
        n = math.ceil(abs(N) / unit - 1e-9); N = math.copysign(round(n * unit, 6), N)
    if N == 0: sys.exit('delta is 0')
    # load every file reachable through includes before checking layout
    import copy
    old = {p: copy.deepcopy(j) for p, j in film.files.items()}
    ed = Editor(film, a.at, N, a.extend_audio).run()
    for p in list(film.files):
        if p not in old: old[p] = None
    spots = {}
    for p in film.dirty:
        if old.get(p) is not None:
            sp = journal(old[p], film.files[p], N)
            if sp: spots[str(p.relative_to(film.root_path.parent))] = sp
    undone = apply_undo(film, json.loads(pathlib.Path(a.undo).read_text()).get('journal', {})) if a.undo else 0
    bad = fmt_check(film)
    rep = {'at': a.at, 'delta': N, 'requested_delta': a.delta, 'snap': a.snap, 'flags': ed.flags, 'warnings': ed.warnings, 'changes': ed.changes,
           'files_changed': sorted(str(p.name) for p in film.dirty), 'non_canonical_files': bad,
           'journal': spots, 'journal_restored': undone}
    wrote = []
    if bad and film.dirty & {pathlib.Path(b) for b in bad}:
        rep['error'] = 'files not in canonical layout would be rewritten'; print(json.dumps(rep, indent=1)); sys.exit(3)
    if ed.flags and not a.force:
        rep['written'] = False; rep['why_not_written'] = f'{len(ed.flags)} flag(s); fix the insert point or pass --force'
    elif not a.dry_run:
        wrote = film.write(); rep['written'] = True
    else: rep['written'] = False
    out = json.dumps(rep, indent=1, ensure_ascii=False)
    if a.report: pathlib.Path(a.report).write_text(out + '\n')
    print(out)
    sys.exit(2 if (ed.flags and not a.force) else 0)


if __name__ == '__main__':
    main()
