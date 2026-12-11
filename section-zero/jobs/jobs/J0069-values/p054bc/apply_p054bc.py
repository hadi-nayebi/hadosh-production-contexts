#!/usr/bin/env python3
"""apply_p054bc.py SCENES_DIR  -- EXECUTE PLN-P054b (B026-B027 direction) + PLN-P054c (B029-B030 alike) as ONE picture.

Deterministic and idempotent: running it twice gives byte-identical files (canonical layout json indent=1,
ensure_ascii=False, trailing newline). Re-run it on a fresh live head (combine job J0069); nothing here is a hand edit.

Inputs (beside this script):
  onsets_p054bc.json   stressed-syllable onsets, FILE-relative, waveform-measured (STANDARDS §1)
  assets_p054bc/       the three ink word tags (P048 ink recipe, make_ink_p054bc.py regenerates them)
SCENES_DIR = the dir holding section-zero-b001-035.final.json (root) and section-zero/*.json (fragments).

Steps (each one a function below):
 0 unhold_film()      The P051 time inserts (B027 +7.7 s at 170.9, B030 +2.79 s at 202.4) were made as HOLDS in the
                      /film clock, so EVERY node froze while the new narration played (B027 is almost all inside
                      hold 1; "alike / in size / in history" inside hold 2). Nothing keyed in film time could move there.
                      Fix (structure only, frames identical): the holds move from /film down into hold wrappers
                      around every /film subtree that must stay frozen; the b026-030 plane groups that this job animates
                      (arrows, pulses, value-marks, word-tags) run on the un-held film clock (their old keys are
                      shifted by the same insert amounts, exact because no key segment crosses an insert point).
 1 cues               w27-*, w29-*, w30-* scene cues = clip time[0] + file onset; L-<cue> = film-local alias for the
                      un-held subtrees, O-<cue> = old-local alias for the held subtrees (offsets computed from the clocks
                      at run time and asserted constant over each window). Re-snap to the clone = change cue numbers only.
 2 assets             copy + register the 3 ink tags (w, h, sha256).
 3 P054b nodes        origin dot (E1), word tags (E2), galleon value marks (E3, E4, E9), arrow draws (E5, E7, E8),
                      underline (E6); tags follow their arrows.
 4 P054c nodes        yacht components (2a), ghost drops + chevron + size-line echo (2b), pair pulse, pair ring,
                      pair components + amber bars (2c). Shares ONE vocabulary and node family with P054b:
                      dashed brown components (#604e2d 2.6 px, dash 6 4), amber ticks/bars (arrow-amber style).
 5 dim_history_axis_and_labels()  P054c E4 dims, keyed on node ids LOOKED UP at run time (P048 label nodes once merged).
 6 beats              visual.layers + on_screen_text.
"""
import hashlib, json, os, pathlib, re, shutil, sys

HERE = pathlib.Path(__file__).resolve().parent
BIG = 1e8
ROUND = 6

# ---------------------------------------------------------------- io
def load(p):
    return json.loads(pathlib.Path(p).read_text())

def dump(p, d):
    txt = json.dumps(d, ensure_ascii=False, indent=1) + '\n'
    p = pathlib.Path(p)
    if not p.exists() or p.read_text() != txt:
        p.write_text(txt)

def r6(x):
    return round(float(x), ROUND)

# ---------------------------------------------------------------- clocks
def map_clock(cl, t):
    if not cl: return t
    if t <= cl[0][0]: return cl[0][1] + (t - cl[0][0])
    for (a, b), (c, d) in zip(cl, cl[1:]):
        if t <= c: return b + (t - a) * (d - b) / (c - a)
    a, b = cl[-1]; return b + (t - a)

def holds_of(cl):
    """[(T_scene, local_at_T, N)] for every hold in a clock."""
    out = []
    for (a, b), (c, d) in zip(cl, cl[1:]):
        if abs(d - b) < 1e-9 and c > a: out.append((a, b, c - a))
    return out

# ---------------------------------------------------------------- plane geometry (tray floor homography, P048 / J0065)
SRC = [(0, 0), (9.4, 0), (9.4, 10), (0, 10)]
DST = [(302.94, 244.81), (1113.59, 245.02), (1220.02, 620.04), (209.78, 620.41)]
def _solve(A, b):
    n = len(b); M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(M[r][i])); M[i], M[p] = M[p], M[i]
        for r in range(n):
            if r != i:
                f = M[r][i] / M[i][i]
                for c in range(i, n + 1): M[r][c] -= f * M[i][c]
    return [M[i][n] / M[i][i] for i in range(n)]
def _fit():
    A, b = [], []
    for (x, y), (u, v) in zip(SRC, DST):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); b.append(v)
    h = _solve(A, b) + [1.0]; return [h[0:3], h[3:6], h[6:9]]
HM = _fit()
def P(u, v):
    x = HM[0][0] * u + HM[0][1] * v + HM[0][2]; y = HM[1][0] * u + HM[1][1] * v + HM[1][2]; w = HM[2][0] * u + HM[2][1] * v + HM[2][2]
    return (x / w, y / w)
def Pinv(x, y):
    # 2x2 Newton on P (well conditioned on the tray)
    u, v = 4.7, 5.0
    for _ in range(30):
        px, py = P(u, v); e = 1e-5
        ax, ay = P(u + e, v); bx, by = P(u, v + e)
        j = [[(ax - px) / e, (bx - px) / e], [(ay - py) / e, (by - py) / e]]
        det = j[0][0] * j[1][1] - j[0][1] * j[1][0]
        dx, dy = x - px, y - py
        u += (j[1][1] * dx - j[0][1] * dy) / det; v += (-j[1][0] * dx + j[0][0] * dy) / det
    return (u, v)

# plane coordinates (cells) of the axes and of each boat's point (read off the registered pins / arrow tips)
U_HIST = Pinv(687.95, 489.2)[0]          # history axis u (vertical line through the origin dot)
V_SIZE = Pinv(687.95, 489.2)[1]          # size axis v
POINTS = {                                # screen px of each boat's point on the plane (pins as built in b021-030)
    'galleon': (961.8, 333.0),            # galleon pin = top of size-column-solid-up (b021-025)
    'yacht': (997.54, 542.0),             # yacht pin = foot of size-column-solid-down (b021-025)
    'canoe': (463.92, 400.68),            # canoe-pin ring centre after the B028 rise (b026-030)
    'kayak': (398.5, 396.24),             # kayak-pin ring centre after the B028 rise (b026-030)
}
UV = {k: Pinv(*p) for k, p in POINTS.items()}

# ---------------------------------------------------------------- style vocabulary (one family for P054b + P054c)
DASH = [{"color": "#604e2d", "width": 2.6, "dash": "6 4", "cap": "butt"}]        # SPACE3D arrow-ray colour, dashed
AMBER = [{"color": "#965a2d", "width": 6.5, "opacity": 0.55, "blur": 2, "cap": "round"},
         {"color": "#803a18", "width": 3, "cap": "butt"}]                         # SPACE3D arrow-amber halo + core
INK = "rgb(34,24,13)"                                                            # P048 handwriting ink
PIN = [{"color": "rgb(55,68,46)", "width": 2}]                                   # the boats' pin ring stroke
ECHO = [{"color": "rgb(98,80,46)", "width": 4, "cap": "butt"}]                  # b021-025 size-line style
RING = [{"color": "#965a2d", "width": 6.5, "opacity": 0.55, "blur": 2, "cap": "round"},
        {"color": "#604e2d", "width": 2.6, "cap": "butt"}]

MY_CUE = re.compile(r'^(L-|O-)?w(27|29|30)-')

def is_mine(key):
    t = key[0]
    return isinstance(t, list) and isinstance(t[0], str) and MY_CUE.match(t[0]) is not None


class Film:
    def __init__(self, sd):
        self.sd = pathlib.Path(sd)
        self.root_p = self.sd / 'section-zero-b001-035.final.json'
        self.f26_p = self.sd / 'section-zero/b026-030.json'
        self.f21_p = self.sd / 'section-zero/b021-025.json'
        self.root = load(self.root_p); self.f26 = load(self.f26_p); self.f21 = load(self.f21_p)
        self.cues = {}

    def save(self):
        dump(self.root_p, self.root); dump(self.f26_p, self.f26); dump(self.f21_p, self.f21)

    # ------------------------------------------------------------ step 0
    def unhold_film(self):
        film = self.root['root']
        assert film.get('id') == 'film'
        hs = holds_of(film['clock'])
        if hs:
            # local (old) clock of the held subtrees, in UN-HELD film time
            pts = film['clock']; keep = []; acc = 0.0; i = 0
            hold_local = []   # (film_local_start, N, old_local)
            while i < len(pts):
                a, b = pts[i]
                if i + 1 < len(pts) and abs(pts[i + 1][1] - b) < 1e-9 and pts[i + 1][0] > a:
                    N = pts[i + 1][0] - a
                    keep.append([a, r6(b + acc) if acc else b]); hold_local.append((r6(b + acc) if acc else b, N, b)); acc += N; i += 2
                    continue
                keep.append([a, r6(b + acc) if acc else b]); i += 1
            # drop collinear (slope 1) points after the last bend
            clean = [keep[0]]
            for k, p in enumerate(keep[1:], 1):
                prev = clean[-1]; nxt = keep[k + 1] if k + 1 < len(keep) else None
                slope_in = (p[1] - prev[1]) / (p[0] - prev[0]) if p[0] != prev[0] else None
                if nxt is not None:
                    slope_out = (nxt[1] - p[1]) / (nxt[0] - p[0])
                    if slope_in is not None and abs(slope_in - 1) < 1e-9 and abs(slope_out - 1) < 1e-9: continue
                elif slope_in is not None and abs(slope_in - 1) < 1e-9: continue
                clean.append(p)
            H = []
            for fl, N, old in hold_local:
                H += [[fl, old], [r6(fl + N), old]]
            self.H = H
            film['clock'] = clean
            film['clock_why'] = ('un-held film clock (p054bc): the P051 inserts are holds INSIDE the held-* wrappers, so the '
                                 'b026-030 plane groups animated by P054b/P054c can move during the new narration')
            self._wrap_film(H)
            self._shift_animated_groups(H)
        else:
            w = self._find(film, 'held-opening')
            assert w is not None, 'film clock has no holds and no held-* wrappers: unexpected head'
            self.H = w['clock']

    def _hold_wrapper(self, wid, kids, H, what):
        return {"id": wid, "type": "group", "clock": H,
                "why": ("hold wrapper (p054bc): keeps " + what + " frozen while the inserted Ravi narration plays "
                        "(P051 inserts: holds at film-local " + ", ".join(f"{H[i][0]} for {r6(H[i+1][0]-H[i][0])} s" for i in range(0, len(H), 2)) +
                        "); frames are exactly the pre-insert frames shifted, as time_insert made them"),
                "children": kids}

    def _wrap_film(self, H):
        film = self.root['root']; kids = film['children']
        ti = next(i for i, c in enumerate(kids) if c.get('id') == 'two-numbers')
        before, tn, after = kids[:ti], kids[ti], kids[ti + 1:]
        film['children'] = ([self._hold_wrapper('held-opening', before, H, 'the opening, tray and teaching subtrees')] + [tn] +
                            ([self._hold_wrapper('held-after-two-numbers', after, H, 'the later film subtrees')] if after else []))
        out = []; run = []; n = 0
        for c in tn['children']:
            if c.get('$include', '').endswith('b026-030.json#/nodes/in-two-numbers-2'):
                if run: n += 1; out.append(self._hold_wrapper(f'held-plane-{n}', run, H, 'the plane, labels and vessels')); run = []
                out.append(c)
            else:
                run.append(c)
        if run: n += 1; out.append(self._hold_wrapper(f'held-plane-{n}', run, H, 'the plane, labels and vessels'))
        tn['children'] = out

    def _g(self, H):
        """old-local -> un-held film-local."""
        hs = [(H[i][1], H[i + 1][0] - H[i][0]) for i in range(0, len(H), 2)]
        def g(t):
            if not isinstance(t, (int, float)) or abs(t) >= BIG: return t
            s = 0.0
            for T, N in hs:
                if t > T + 1e-9: s += N
                elif abs(t - T) <= 1e-9: raise SystemExit(f'key exactly at an insert point {t}: ambiguous')
            return r6(t + s) if s else t
        return g

    def _shift_animated_groups(self, H):
        g = self._g(H)
        # tracks that build() replaces wholesale with cue keys (the old measured B027 draws ran THROUGH insert 1)
        REKEYED = {(f'arrow-{b}-{p}', k) for b in ('galleon', 'yacht', 'runabout') for p, k in (('shaft', 'draw'), ('head', 'x'))}
        REKEYED |= {('origin-dot', 'scale'), ('origin-dot', 'opacity')}
        def visit(n):
            if 'time' in n: n['time'] = [g(x) for x in n['time']]
            for k, tr in (n.get('tracks') or {}).items():
                if (n.get('id'), k) in REKEYED: continue
                if isinstance(tr, list) and tr and isinstance(tr[0], list):
                    for key in tr:
                        if isinstance(key[0], (int, float)): key[0] = g(key[0])
            assert 'clock' not in n
            for c in n.get('children', []): visit(c)
        for grp in self.f26['nodes']['in-two-numbers-2']:
            visit(grp)

    # ------------------------------------------------------------ helpers
    def _find(self, n, nid):
        if isinstance(n, dict):
            if n.get('id') == nid: return n
            for c in n.get('children', []):
                r = self._find(c, nid)
                if r is not None: return r
        elif isinstance(n, list):
            for c in n:
                r = self._find(c, nid)
                if r is not None: return r
        return None

    def node26(self, nid):
        r = self._find(self.f26['nodes']['in-two-numbers-2'], nid) or self._find(self.f26['nodes']['in-vessels-2'], nid)
        assert r is not None, nid; return r

    def film_local(self, scene):
        return map_clock(self.root['root']['clock'], scene)

    def old_local(self, scene):
        return map_clock(self.H, self.film_local(scene))

    def resolve(self, t):
        """key time -> number in its own domain (for sorting / checks)."""
        if isinstance(t, (int, float)): return t
        name, off = (t[0], t[1]) if isinstance(t, list) else (t, 0)
        v = self.cues[name]
        return self.resolve(v) + off if not isinstance(v, (int, float)) else v + off

    def merge(self, tracks, key, mine, base=None):
        """Replace this job's cue keys in tracks[key] by `mine` (idempotent); other keys kept, sorted by time."""
        tr = tracks.get(key, base)
        if tr is None or isinstance(tr, (int, float)):
            const = 1.0 if tr is None else tr
            keep = []
            if const != mine[0][1]: keep = [[-1.0, const]]   # never happens in this job (values start at the base)
        else:
            keep = [k for k in tr if not is_mine(k)]
        allk = keep + mine
        allk.sort(key=lambda k: self.resolve(k[0]))
        tracks[key] = allk

    def sample(self, tr, t):
        """numeric keys only (the base track), smooth/linear/hold segments like player.sample."""
        keys = [k for k in tr if not is_mine(k)] if isinstance(tr, list) else tr
        if isinstance(keys, (int, float)): return keys
        if t <= keys[0][0]: return keys[0][1]
        for (t0, v0, *_), (t1, v1, *m) in zip(keys, keys[1:]):
            if t <= t1:
                u = (t - t0) / (t1 - t0); mode = m[0] if m else 'smooth'
                e = u if mode == 'linear' else (1.0 if u >= 1 else 0.0) if mode == 'hold' else u * u * (3 - 2 * u)
                return v0 + (v1 - v0) * e
        return keys[-1][1]

    # ------------------------------------------------------------ step 1
    def make_cues(self):
        on = load(HERE / 'onsets_p054bc.json')
        clips = {c['id']: c for c in self.f26['audio_runs']['audio-6']}
        cues = {}
        for beat, tag in (('B027', 'w27'), ('B029', 'w29'), ('B030', 'w30')):
            spec = on[beat]; c = clips[spec['clip']]
            rv = (c.get('voices') or {}).get('ravi')       # J0128: after voice variants the clip's default may be Hadi's take
            if isinstance(rv, dict) and rv.get('asset') == spec['asset']: c = dict(c, **rv)
            t0 = c['time'][0]
            assert c['asset'] == spec['asset'] or (c.get('voices') or {}).get('ravi') == spec['asset'], (beat, c['asset'])
            for word, (off, _why) in spec['onsets'].items():
                cues[f'{tag}-{word}'] = r6(t0 + off)
        out = {}
        for name, sc in cues.items():
            # film-local alias (un-held groups) and old-local alias (held subtrees); constant over +-1.2 s
            dl = [self.film_local(sc + d) - (sc + d) for d in (-1.2, 0, 1.2)]
            assert max(dl) - min(dl) < 1e-6, ('film clock bends near', name)
            out[name] = sc
            out['L-' + name] = [name, r6(dl[1])]
            do = [self.old_local(sc + d) - (sc + d) for d in (-0.8, 0, 0.8)]
            if max(do) - min(do) < 1e-6:
                out['O-' + name] = [name, r6(do[1])]
        others = {k: v for k, v in self.f26.get('cues', {}).items() if not MY_CUE.match(k)}
        others.update(out); self.f26['cues'] = dict(sorted(others.items()))
        self.cues = dict(self.root.get('cues', {})); self.cues.update(self.f26['cues'])
        self.sc = cues

    # ------------------------------------------------------------ step 2
    def assets(self):
        info = {b['id']: b for b in load(HERE / 'assets_p054bc/ink_boxes_J0069.json')}
        dst = self.sd / 'assets/opening/muse/b026-030'; dst.mkdir(parents=True, exist_ok=True)
        self.tag_box = {}
        for word in ('galleon', 'yacht', 'runabout'):
            f = HERE / 'assets_p054bc' / f'J0069-ink-{word}.webp'
            data = f.read_bytes(); sha = hashlib.sha256(data).hexdigest()
            out = dst / f.name
            if not out.exists() or out.read_bytes() != data: shutil.copyfile(f, out)
            from PIL import Image
            w, h = Image.open(f).size
            self.f26['assets'][f'j0069-ink-{word}'] = {
                "src": f"assets/opening/muse/b026-030/{f.name}", "w": w, "h": h, "sha256": sha,
                "why": f"P054b word tag '{word}' handwritten in P048's ink (Kalam Bold, ink {INK}), lying on the tray plane "
                       f"(homography + depth elongation, MUTCD §3B.20); made by p054bc/assets_p054bc/make_ink_p054bc.py, 4x display size"}
            self.tag_box[word] = info[word]['box']

    # ------------------------------------------------------------ geometry builders
    def seg_node(self, nid, a, b, strokes, why, reveal=None, pad=6):
        x0, y0 = min(a[0], b[0]) - pad, min(a[1], b[1]) - pad
        w, h = abs(a[0] - b[0]) + 2 * pad, abs(a[1] - b[1]) + 2 * pad
        d = f"M {a[0]-x0:.2f} {a[1]-y0:.2f} L {b[0]-x0:.2f} {b[1]-y0:.2f}"
        return {"id": nid, "type": "path", "box": [round(x0, 2), round(y0, 2), round(w, 2), round(h, 2)],
                "path": {"d": d, "strokes": strokes}, "why": why, "tracks": {}}

    def comp(self, nid, boat, axis, why):
        u, v = UV[boat]
        a = P(u, v); b = P(u, V_SIZE) if axis == 'size' else P(U_HIST, v)
        n = self.seg_node(nid, a, b, DASH, why)
        if axis == 'size': n['_rev'] = 'revealDown' if b[1] > a[1] else 'revealUp'
        else: n['_rev'] = 'revealRight' if b[0] > a[0] else 'revealLeft'
        return n

    def tick(self, nid, at_uv, axis, why, half=0.2):
        u, v = at_uv
        a, b = (P(u, v - half), P(u, v + half)) if axis == 'size' else (P(u - half, v), P(u + half, v))
        return self.seg_node(nid, a, b, AMBER, why)

    def bar(self, nid, axis, why, pad=0.12):
        if axis == 'size':
            us = [UV['kayak'][0], UV['canoe'][0]]; a, b = P(min(us) - pad, V_SIZE), P(max(us) + pad, V_SIZE)
        else:
            vs = [UV['kayak'][1], UV['canoe'][1]]; a, b = P(U_HIST, min(vs) - pad), P(U_HIST, max(vs) + pad)
        return self.seg_node(nid, a, b, AMBER, why)

    # ------------------------------------------------------------ steps 3 + 4
    def build(self):
        L = lambda c, o=0.0: [f'L-{c}', r6(o)]
        K = lambda c, o, v, e=None: ([L(c, o), v] + ([e] if e else []))
        tn2 = self.f26['nodes']['in-two-numbers-2']
        arrows = self._find(tn2, 'arrows'); pulses = self._find(tn2, 'pulses')

        # --- E1 origin dot
        od = self._find(arrows, 'origin-dot')
        od['time'] = [L('w27-center', -0.5), 1000000000.0]
        od['tracks']['scale'] = [K('w27-center', -0.5, 0.35), K('w27-center', -0.2, 1.0, 'decelerate')]
        od['tracks']['opacity'] = [K('w27-center', -0.5, 0.0), K('w27-center', -0.2, 1.0, 'decelerate')]
        od['why'] = ('the centre every arrow starts from; appears as "from the CEN-ter" is said (P054b E1: one eased '
                     'scale+fade 0.30 s, settled 0.20 s before the word)')

        # --- arrows E5, E7, E8 (+ P054c dims at B030 "one number")
        def rekey_arrow(gid, c0, o0, c1, o1, why):
            grp = self._find(arrows, gid)
            grp['time'] = [L(c0, o0), 1000000000.0]
            shaft = self._find(grp, gid + '-shaft'); head = self._find(grp, gid + '-head')
            end = head['tracks']['x'][-1][1] if isinstance(head['tracks']['x'], list) else head['tracks']['x']
            shaft['tracks']['draw'] = [K(c0, o0, 0), K(c1, o1, 1, 'standard')]
            head['tracks']['x'] = [K(c0, o0, -16), K(c1, o1, end, 'standard')]
            head['tracks']['opacity'] = [K(c0, o0, 0.0), K(c0, o0 + 0.067, 1.0, 'linear')]
            shaft['why'] = why + ' Shaft: one eased draw (standard 0.4,0,0.2,1).'
            head['why'] = 'arrow head locked to the shaft tip (same keys, same ease); hidden for the first 2 frames, so it never pops ahead of the shaft'
            grp['why'] = why
            return grp, shaft, head
        rekey_arrow('arrow-galleon', 'w27-start', -0.15, 'w27-direction', -0.05,
                    'galleon arrow grows out of its two numbers: starts on "START to point", lands on "di-REC-tion" (P054b E5); dims at B029, fades at the B031 lead-in.')
        g_y, s_y, h_y = rekey_arrow('arrow-yacht', 'w27-meanings', -0.30, 'w27-meanings', 0.30,
                    'yacht arrow: a second word gets its direction on "MEAN-ings" (P054b E7); dims at B029, comes back with the yacht again.')
        rekey_arrow('arrow-runabout', 'w27-meanings', 0.40, 'w27-meanings', 1.00,
                    'runabout arrow: every word now points somewhere ("better than", P054b E8), ends before the value marks step back.')
        # P054c E4/E7: the bright arrows step back while one number is shown; the pair comes back on "di-REC-tion"
        # every bright arrow steps back to 55 % of its current opacity on "ONE number" and comes back on "di-REC-tion"
        # (keys written as values of the existing track at those times, so the step is one eased move from wherever it is)
        def dim_group(grp, f):
            base = [list(k) for k in grp['tracks'].get('opacity', []) if not is_mine(k)] or [[0.0, 1.0]]
            ts = [('w30-one', -0.20, 1), ('w30-one', 0.25, f), ('w30-direction', -0.47, f), ('w30-direction', -0.02, 1)]
            ks = []
            for i, (c, o, m) in enumerate(ts):
                v = round(self.sample(base, self.resolve([f'L-{c}', o])) * m, 4)
                ks.append(K(c, o, v) if i in (0, 2) else K(c, o, v, 'standard'))
            self.merge(grp['tracks'], 'opacity', ks)
        for gid in ('arrow-kayak', 'arrow-canoe', 'arrow-yacht-again', 'arrow-yacht', 'arrow-galleon', 'arrow-runabout'):
            dim_group(self._find(arrows, gid), 0.55)

        # --- value-marks group (P054b E3/E4/E9 + P054c 2a/2b/2c), BEFORE the arrows (lines under arrows)
        vm = []
        cgs = self.comp('comp-galleon-size', 'galleon', 'size',
                        "the galleon's FIRST number: dashed drop to the size axis, drawn on \"a SIN-gle number\" (P054b E3); steps back on \"single VAL-ue\" (E9)")
        cgs['tracks'] = {cgs.pop('_rev'): [K('w27-single', -0.65, 0), K('w27-single', -0.20, 1, 'decelerate')],
                         'opacity': [K('w27-value', -0.20, 1.0), K('w27-value', 0.30, 0.0, 'decelerate')]}
        cgh = self.comp('comp-galleon-history', 'galleon', 'history',
                        "the galleon's SECOND number: dashed line across to the history axis, drawn on \"TWO numbers\" (P054b E4); steps back on \"VAL-ue\" (E9)")
        cgh['tracks'] = {cgh.pop('_rev'): [K('w27-two', -0.65, 0), K('w27-two', -0.20, 1, 'decelerate')],
                         'opacity': [K('w27-value', -0.20, 1.0), K('w27-value', 0.30, 0.0, 'decelerate')]}
        # shared size-column tick (galleon and yacht share the size column): E3 in, E9 out, B029 "LAR-ger" in, out before the yacht arrow
        ya = self._find(arrows, 'arrow-yacht-again')
        ya_draw0 = self.resolve(self._find(ya, 'arrow-yacht-again-shaft')['tracks']['draw'][0][0])   # film-local
        F1 = r6(ya_draw0 - 0.03); F0 = r6(F1 - 0.37)
        # values as amber RUNS from the centre along each axis (the yacht's hull covers the size axis at the galleon/yacht
        # column, so a tick there is hidden); ONE node carries the shared size column: galleon in B027, yacht in B029
        o = P(U_HIST, V_SIZE)
        tsc = self.seg_node('run-size-col', o, P(UV['galleon'][0], V_SIZE), AMBER,
                            'amber run on the size axis from the centre to the size column the galleon and the yacht share: the galleon\'s single value on "a SIN-gle number" (P054b E3), the yacht\'s on "It\'s LAR-ger" (P054c 2a); one node, same column')
        tsc['tracks'] = {'draw': [K('w27-single', -0.50, 0), K('w27-single', -0.20, 1, 'decelerate'),
                                  K('w29-larger', -0.45, 0, 'hold'), K('w29-larger', -0.32, 0), K('w29-larger', -0.02, 1, 'decelerate')],
                         'opacity': [K('w27-value', -0.20, 1.0), K('w27-value', 0.30, 0.0, 'decelerate'),
                                     K('w29-larger', -0.44, 0.0), K('w29-larger', -0.33, 1.0, 'linear'),
                                     [F0, 1.0], [F1, 0.0, 'accelerate']]}
        tgh = self.seg_node('run-galleon-history', o, P(U_HIST, UV['galleon'][1]), AMBER,
                            'amber run on the history axis from the centre to the galleon\'s history: its second value on "TWO numbers" (P054b E4)')
        tgh['tracks'] = {'draw': [K('w27-two', -0.50, 0), K('w27-two', -0.20, 1, 'decelerate')],
                         'opacity': [K('w27-value', -0.20, 1.0), K('w27-value', 0.30, 0.0, 'decelerate')]}
        # yacht components: B029 setup, reused as the yacht's ghost drop in B030
        cys = self.comp('comp-yacht-size', 'yacht', 'size',
                        "the yacht's size component: drawn on \"It's LAR-ger\" (P054c 2a step 1), gone before its arrow redraws; reused as the yacht's ghost drop on \"ONE number\" (2b)")
        r = cys.pop('_rev')
        stg = {'canoe': 0.0, 'kayak': 0.067, 'yacht': 0.134}
        e4 = lambda b, o: K('w30-one', -0.20 + stg[b] + o, None)
        def drop_keys(b, pre=0.0):   # E4 ghost drop in, E7 back (reveal of the component tracks the ghost exactly: same ease/times)
            s = -0.20 + stg[b]
            return [K('w30-one', s - pre, 0, 'hold'), K('w30-one', s, 0), K('w30-one', s + 0.45, 1, 'standard'),
                    K('w30-direction', -0.47, 1), K('w30-direction', -0.02, 0, 'standard')]
        # the yacht's line was faded out (opacity) after B029; it is reset to an undrawn reveal first, then made opaque
        # while still undrawn, so its B030 drop is the same single eased draw as the canoe's and kayak's (no pop)
        sy = -0.20 + stg['yacht']
        cys['why'] = "the yacht's size component (its drop onto the size line with its ghost on \"ONE number\", P054c 2b)"
        cys['tracks'] = {r: drop_keys('yacht'), 'opacity': [K('w30-one', sy - 0.25, 0.0), K('w30-one', sy - 0.02, 1.0, 'linear')]}
        cyh = self.comp('comp-yacht-history', 'yacht', 'history',
                        "the yacht's history component: dashed line from its pin across to the history axis on \"more RE-cent\" (P054c 2a step 2), gone before its arrow redraws")
        cyh['tracks'] = {cyh.pop('_rev'): [K('w29-recent', -0.32, 0), K('w29-recent', -0.02, 1, 'decelerate')],
                         'opacity': [[F0, 1.0], [F1, 0.0, 'accelerate']]}
        tyh = self.seg_node('run-yacht-history', o, P(U_HIST, UV['yacht'][1]), AMBER,
                            'amber run on the history axis from the centre to the yacht\'s history: "more RE-cent" = toward More recent designs (P054c 2a step 2); gone before its arrow redraws')
        tyh['tracks'] = {'draw': [K('w29-recent', -0.32, 0), K('w29-recent', -0.02, 1, 'decelerate')],
                         'opacity': [[F0, 1.0], [F1, 0.0, 'accelerate']]}
        # size-line echo: the 1D line comes back while "one number" is said
        echo = {"id": "size-line-echo", "type": "path", "path": {"d": "M 285.00 489.50 L 1090.00 489.50", "strokes": ECHO},
                "why": 'the old one-number size line (B009-B020 picture, b021-025 size-line style) comes back on "With ONE number" and leaves on "di-REC-tion" (P054c 2b step 4/7)',
                "tracks": {"opacity": [K('w30-one', -0.20, 0.0), K('w30-one', 0.25, 1.0, 'standard'),
                                       K('w30-direction', -0.47, 1.0), K('w30-direction', -0.02, 0.0, 'standard')]}}
        # pair components (size: reused as ghost drops in B030 s1, then the "in SIZE" payoff; history: "in HIS-tory")
        pair = []
        for b in ('canoe', 'kayak'):
            cs = self.comp(f'comp-{b}-size', b, 'size',
                           f"the {b}'s size component: drops with its ghost on \"ONE number\" (P054c 2b), goes back on \"di-REC-tion\", draws again on \"in SIZE\" (2c step 10)")
            r = cs.pop('_rev')
            cs['tracks'] = {r: drop_keys(b) + [K('w30-size', -0.40, 0), K('w30-size', -0.15, 1, 'decelerate')],
                            'opacity': [K('w30-end', 0.0, 1.0), K('w30-end', 0.4, 0.0, 'accelerate')]}
            ch = self.comp(f'comp-{b}-history', b, 'history',
                           f"the {b}'s history component: draws on \"in HIS-tory\" (P054c 2c step 11)")
            r = ch.pop('_rev')
            ch['tracks'] = {r: [K('w30-history', -0.40, 0), K('w30-history', -0.15, 1, 'decelerate')],
                            'opacity': [K('w30-end', 0.0, 1.0), K('w30-end', 0.4, 0.0, 'accelerate')]}
            pair += [cs, ch]
        bs = self.bar('bar-pair-size', 'size', 'amber bar on the size axis spanning where the canoe and kayak land: short, their sizes are close; full on "in SIZE" (P054c 2c step 10), dims to 60 % as the history bar lands')
        bs['path']['d'] = bs['path']['d']
        bs['tracks'] = {'draw': [K('w30-size', -0.25, 0), K('w30-size', -0.02, 1, 'decelerate')],
                        'opacity': [K('w30-history', -0.25, 1.0), K('w30-history', -0.02, 0.6, 'standard'),
                                    K('w30-end', 0.0, 0.6), K('w30-end', 0.4, 0.0, 'accelerate')]}
        bh = self.bar('bar-pair-history', 'history', 'amber bar on the history axis spanning where the canoe and kayak land (both long history); full on "in HIS-tory" (P054c 2c step 11)')
        bh['tracks'] = {'draw': [K('w30-history', -0.25, 0), K('w30-history', -0.02, 1, 'decelerate')],
                        'opacity': [K('w30-end', 0.0, 1.0), K('w30-end', 0.4, 0.0, 'accelerate')]}
        # ghosts (copies of the pin ring) drop onto the size axis and rise back
        ghosts = []
        for b in ('canoe', 'kayak', 'yacht'):
            a = POINTS[b] if b != 'yacht' else POINTS['yacht']
            u, v = UV[b]; dst = P(u, V_SIZE); s = -0.20 + stg[b]
            gnode = {"id": f"ghost-{b}", "type": "path", "box": [0, 0, 1, 1],
                     "path": {"d": "M -5.50 0.00 a 5.50 2.60 0 1 0 11.00 0 a 5.50 2.60 0 1 0 -11.00 0", "strokes": PIN},
                     "why": f"ghost of the {b}'s pin: drops straight onto the size axis on \"ONE number\" (only order on a line is left), rises back on \"di-REC-tion\" (P054c 2b step 4, 2c step 7)",
                     "tracks": {"x": [K('w30-one', s, round(a[0], 2)), K('w30-one', s + 0.45, round(dst[0], 2), 'standard'),
                                      K('w30-direction', -0.47, round(dst[0], 2)), K('w30-direction', -0.02, round(a[0], 2), 'standard')],
                                "y": [K('w30-one', s, round(a[1], 2)), K('w30-one', s + 0.45, round(dst[1], 2), 'standard'),
                                      K('w30-direction', -0.47, round(dst[1], 2)), K('w30-direction', -0.02, round(a[1], 2), 'standard')],
                                "opacity": [K('w30-one', s - 0.15, 0.0), K('w30-one', s, 0.6, 'linear'),
                                            K('w30-direction', -0.02, 0.6), K('w30-direction', 0.13, 0.0, 'linear')]}}
            ghosts.append(gnode)
        # chevron: order on the line is all one number can say
        xa = (P(UV['kayak'][0], V_SIZE)[0] + P(UV['canoe'][0], V_SIZE)[0]) / 2; xb = P(UV['yacht'][0], V_SIZE)[0]; yc = P(UV['yacht'][0], V_SIZE)[1] - 14
        chev = {"id": "order-chevron", "type": "path", "box": [0, 0, 1, 1], "origin": [0, 0],
                "path": {"d": "M -9.00 -6.00 L -2.00 0.00 L -9.00 6.00 M -1.00 -6.00 L 6.00 0.00 L -1.00 6.00", "strokes": AMBER},
                "why": 'amber double chevron on the size line: slides right on "BIG-ger", flips and slides left on "SMALL-er" (P054c 2b steps 5-6)',
                "tracks": {"x": [K('w30-bigger', -0.52, round(xa, 2)), K('w30-bigger', -0.02, round(xb, 2), 'standard'),
                                 K('w30-smaller', -0.52, round(xb, 2)), K('w30-smaller', -0.02, round(xa, 2), 'standard')],
                           "y": round(yc, 2),
                           "stretchX": [K('w30-smaller', -0.70, 1), K('w30-smaller', -0.55, -1, 'standard')],
                           "opacity": [K('w30-bigger', -0.52, 0.0), K('w30-bigger', -0.32, 1.0, 'decelerate'),
                                       K('w30-direction', -0.47, 1.0), K('w30-direction', -0.02, 0.0, 'accelerate')]}}
        vm = [echo, cgs, cgh, cys, cyh] + pair + [tsc, tgh, tyh, bs, bh] + ghosts + [chev]
        for n in vm: n.pop('_rev', None)
        vgroup = {"id": "value-marks", "type": "group",
                  "why": ("P054b+P054c one vocabulary: a point on the plane = one value on each axis. Dashed brown components "
                          "(#604e2d 2.6 px, dash 6 4) and amber ticks/bars (arrow-amber). B027 shows it once for the galleon "
                          "(single number -> two numbers -> arrow), B029 for the yacht (larger / more recent), B030 loses one "
                          "number (ghosts on the size line) and gets both back for the canoe and kayak (in size, in history). "
                          "Runs on the un-held film clock (cue keys L-w2x-*)."),
                  "children": vm}

        # --- word tags (E2, E6), AFTER the arrows
        tb = self.tag_box
        def tag(word, k, why, follow):
            s = -0.584 + 0.067 * k
            op = [K('w27-word', s, 0.0), K('w27-word', s + 0.35, 1.0, 'decelerate')] + follow
            return {"id": f"tag-{word}", "type": "image", "asset": f"j0069-ink-{word}", "box": tb[word], "why": why,
                    "tracks": {"opacity": op, "revealRight": [K('w27-word', s, 0.0), K('w27-word', s + 0.35, 1.0, 'decelerate')]}}
        def numeric(tr): return [list(k) for k in tr if not is_mine(k)]
        fg = numeric(self._find(arrows, 'arrow-galleon')['tracks']['opacity'])
        fr = numeric(self._find(arrows, 'arrow-runabout')['tracks']['opacity'])
        fk = [k for k in numeric(self._find(arrows, 'arrow-kayak')['tracks']['opacity'])]
        tags = [tag('galleon', 0, 'the word "galleon" written on the tray beside its boat, on "to each WORD" (P054b E2: left-to-right wipe 0.35 s, 67 ms stagger); follows its arrow (B029 dim, B031 fade)', fg),
                tag('yacht', 1, 'the word "yacht" on the tray beside its boat (P054b E2); stays readable through B029-B030 (the yacht is talked about), fades at the B031 lead-in', fk),
                tag('runabout', 2, 'the word "runabout" on the tray above its boat (J0128: moved off the \"More recent designs\" label), clear of the canoe/kayak rise (P054b E2, V6); follows its arrow (B029 dim, B031 fade)', fr)]
        ux0 = tb['galleon'][0] + tb['galleon'][2] + 2; uy = tb['galleon'][1] + tb['galleon'][3] - 6
        und = {"id": "underline-galleon", "type": "path",
               "path": {"d": f"M {ux0:.2f} {uy:.2f} Q {(ux0 + tb['galleon'][0]) / 2:.2f} {uy + 5:.2f} {tb['galleon'][0] + 4:.2f} {uy + 2.5:.2f}",
                        "strokes": [{"color": INK, "width": 2, "cap": "round"}]},
               "why": 'ink underline drawn from the arrow tip under "galleon" on "fits WORDS": the direction belongs to the word (P054b E6); follows the galleon tag',
               "tracks": {"draw": [K('w27-words', -0.45, 0), K('w27-words', -0.10, 1, 'decelerate')],
                          "opacity": [K('w27-words', -0.45, 1.0)] + fg}}
        wgroup = {"id": "word-tags", "type": "group",
                  "why": 'P054b: "to each WORD" made literal: each boat is a word on the tray (P048 ink, no plaque). Un-held film clock.',
                  "children": tags + [und]}

        # place groups: value-marks before arrows, word-tags after arrows (before pulses)
        rest = [g for g in tn2 if g.get('id') not in ('value-marks', 'word-tags')]
        ia = next(i for i, g in enumerate(rest) if g.get('id') == 'arrows')
        rest = rest[:ia] + [vgroup, rest[ia], wgroup] + rest[ia + 1:]
        tn2[:] = rest

        # --- pulses: one pulse on the pair (onsets 0.387 s apart < 0.5 s), ring restyle
        pulses['children'] = [c for c in pulses['children'] if c.get('id') not in ('pulse-kayak', 'pulse-canoe')]
        ring = self._find(pulses, 'pair-ellipse')
        cx, cy, rx, ry = 433.0, 375.0, 160.0, 40.0
        ring.clear(); ring.update({
            "id": "pair-ellipse", "type": "path", "time": [L('w30-alike', -0.38), 1000000000.0],
            "path": {"d": f"M {cx - rx:.2f} {cy:.2f} a {rx:.2f} {ry:.2f} 0 1 0 {2 * rx:.2f} 0 a {rx:.2f} {ry:.2f} 0 1 0 {-2 * rx:.2f} 0", "strokes": RING},
            "why": ('the canoe and the kayak, boats and pins, ringed together on "a-LIKE" (P054c 2c step 9): dark ray colour + '
                    'amber halo, swept on in 0.36 s (starts after the pair pulse settles), holds to the B031 lead-in'),
            "tracks": {"draw": [K('w30-alike', -0.38, 0), K('w30-alike', -0.02, 1, 'decelerate')]}})
        self.f26['signals']['p054c-pulse-pair'] = {
            "type": "pulse", "at": ["w30-kayak", -0.17], "amount": 0.1, "attack": 0.15, "release": 0.2,
            "mention": "B030 \"the canoe and KAY-ak\": ca-NOE /n/ and KAY /k/ are 0.387 s apart (< 0.5 s), so ONE pulse on the pair at KAY-ak (PLN-P054c step 8 fallback); replaces the simultaneous pulse-kayak + pulse-canoe rings",
            "sync": "peak = at + attack = kayak onset - 20 ms"}
        for bid, base in (('kayak', None), ('canoe', None)):
            im = self.node26(bid)
            sc = im['tracks']['scale']
            b0 = sc['base'] if isinstance(sc, dict) else sc
            gain = b0[-1][1] if isinstance(b0, list) else b0          # settled scale: pulse = +10 % of it
            im['tracks']['scale'] = {"base": b0, "add": [{"signal": "p054c-pulse-pair", "out": "scale", "gain": gain}]}

        # vessels (root, inside held-plane wrapper: old-local O- keys): boats dim to 55 % while one number is shown
        vessels = self._find(self.root['root'], 'vessels')
        O = lambda c, o, v, e=None: ([[f'O-{c}', r6(o)], v] + ([e] if e else []))
        self.merge(vessels['tracks'], 'opacity', [O('w30-one', -0.20, 1.0), O('w30-one', 0.25, 0.55, 'standard'),
                                                   O('w30-direction', -0.47, 0.55), O('w30-direction', -0.02, 1.0, 'standard')])
        self.O = O

    # ------------------------------------------------------------ step 5 (separate: P048 retarget)
    def dim_history_axis_and_labels(self):
        """P054c E4/E7: history axis + its two labels to 35 % on "ONE number", back on "di-REC-tion".
        Node ids are LOOKED UP at run time inside the b021-025 plane, so this targets P048's handwritten label nodes
        once they merge (any id with longer/history/recent in it, excluding axis-size nodes)."""
        O = self.O
        keys = [O('w30-one', -0.20, 1.0), O('w30-one', 0.25, 0.35, 'standard'),
                O('w30-direction', -0.47, 0.35), O('w30-direction', -0.02, 1.0, 'standard')]
        used = []
        def walk(n):
            if isinstance(n, list):
                for c in n: walk(c)
                return
            if not isinstance(n, dict): return
            nid = n.get('id', '')
            hit = nid == 'history-axis' or (re.search(r'(longer|history|recent)', nid) and
                                            re.search(r'^(label|ink|hand|tray-label|p048)', nid) and n.get('type') in ('image', 'path', 'group'))
            if hit:
                n.setdefault('tracks', {})
                self.merge(n['tracks'], 'opacity', [list(k) for k in keys])
                used.append(nid); return
            for c in n.get('children', []): walk(c)
        for k in ('in-two-numbers-3', 'in-two-numbers-1'):
            walk(self.f21['nodes'].get(k, []))
        self.dim_ids = used
        return used

    # ------------------------------------------------------------ step 6
    def beats(self):
        B = {b['id']: b for b in self.f26['beats']}
        def setl(beat, entry):
            ls = [l for l in B[beat]['visual']['layers'] if l.get('by') != 'p054bc']
            B[beat]['visual']['layers'] = ls + entry
        setl('B027', [
            {"layer": "two-numbers", "by": "p054bc", "why": "P054b: centre named -> words written on the tray -> the galleon's single value, then its second value -> its arrow grows out of the two numbers on 'direction' -> underline ties word and arrow -> yacht and runabout arrows -> the value marks step back on 'single value'",
             "props": ["arrows/origin-dot", "word-tags/tag-galleon", "word-tags/tag-yacht", "word-tags/tag-runabout",
                       "value-marks/comp-galleon-size", "value-marks/run-size-col", "value-marks/comp-galleon-history",
                       "value-marks/run-galleon-history", "arrows/arrow-galleon", "word-tags/underline-galleon",
                       "arrows/arrow-yacht", "arrows/arrow-runabout"]}])
        held = {"layer": "held-opening", "by": "p054bc", "why": "hold wrapper: the opening/tray subtrees stay frozen while the inserted narration plays (P051 insert, made explicit by p054bc)"}
        held2 = dict(held, layer="held-after-two-numbers", why="hold wrapper: the later film subtrees stay frozen while the inserted narration plays (P051 inserts)")
        B['B027']['visual']['layers'] += [held, held2]
        B['B027']['written']['on_screen_text'] = ["galleon", "yacht", "runabout"]
        B['B027']['written']['on_screen_text_note'] = "word tags handwritten on the tray in P048 ink (p054bc); no other text"
        setl('B029', [
            {"layer": "two-numbers", "by": "p054bc", "why": "P054c 2a: the yacht's two values as amber runs from the centre (size on 'larger', history on 'more recent') + its dashed history component, gone before its arrow redraws",
             "props": ["value-marks/run-size-col", "value-marks/comp-yacht-history", "value-marks/run-yacht-history"]}])
        setl('B030', [held, held2,
            {"layer": "two-numbers", "by": "p054bc", "why": "P054c 2b-2c: 'one number' = ghosts drop onto the size line (history axis, boats and bright arrows step back), chevron right on 'bigger' and left on 'smaller'; 'direction' restores the plane; one pulse on the pair at 'kayak'; ring on 'alike'; size components + amber bar on 'size'; history components + amber bar on 'history'",
             "props": ["value-marks/size-line-echo", "value-marks/ghost-canoe", "value-marks/ghost-kayak", "value-marks/ghost-yacht",
                       "value-marks/comp-canoe-size", "value-marks/comp-kayak-size", "value-marks/comp-yacht-size", "value-marks/order-chevron",
                       "signal p054c-pulse-pair (kayak, canoe)", "pulses/pair-ellipse", "value-marks/bar-pair-size",
                       "value-marks/comp-canoe-history", "value-marks/comp-kayak-history", "value-marks/bar-pair-history"]}])
        for b in ('B029', 'B030'):
            for l in B[b]['visual']['layers']:
                if l.get('by') != 'p054bc' and 'props' in l:
                    l['props'] = [p for p in l['props'] if p not in ('pulses/pulse-kayak', 'pulses/pulse-canoe')]


def main(sd):
    f = Film(sd)
    f.unhold_film()
    # w30-end: 1.2 s landing hold after "HIS-tory" settles (STANDARDS §2), fade 0.4 s, before the B031 fade
    f.make_cues()
    hist = f.sc['w30-history']
    f.f26['cues']['w30-end'] = r6(hist + 1.2)
    off = r6(f.film_local(hist + 1.2) - (hist + 1.2))
    f.f26['cues']['L-w30-end'] = ['w30-end', off]
    f.f26['cues'] = dict(sorted(f.f26['cues'].items()))
    f.cues.update(f.f26['cues'])
    f.assets()
    f.build()
    used = f.dim_history_axis_and_labels()
    f.beats()
    f.save()
    print(json.dumps({"held_clock": f.H, "film_clock": f.root['root']['clock'], "dim_ids": used,
                      "cues": {k: v for k, v in f.f26['cues'].items() if not k.startswith(('L-', 'O-'))}}, indent=1))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '.')
