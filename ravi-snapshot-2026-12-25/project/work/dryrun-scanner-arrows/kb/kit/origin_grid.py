"""Local origin grid: one look for every local origin in the film (Hadi, Dec 23, 2026 19:20).

Whenever a local origin is shown, it gets its own XY grid plus a Z axis, fading out from the
origin, with the pulse ring(s) declared for that event (zero, one or more) - the vocabulary of Unit 4's speed-reference grid
(work/cut16/opening/lattice.py: thread(), wave(), axes()). Research and numbers:
origin-grid/RESEARCH.md. Usage: kit/ORIGIN_GRID.md.

Structure
- `Spec`        one grid event (origin, local axes, median arrow length L, appear / pulses / leave).
                Timing numbers are per-event declarations; module values below are overridable defaults only.
- `state(f,sp)` pure function, no bpy: every element's grow, gauge, colour and alpha at frame f.
- Adapter 1 `bake_objects(scene, specs, ...)`: keyed objects inside an existing .blend. Works for
  the baked Unit 5-6 scenes (light.Renderer reads object colour + alpha, `flat`, `bloom`) and for
  object/Cycles scenes (the material is Object-Info emission with alpha, like stage.material()).
- Adapter 2 `stage_draw(f, sp, s, ...)`: per-frame draw calls for the authoring modules that build
  Units 5-6 frame by frame through stage.py (s.mesh / s.put / s.project / s.depth).
Both adapters draw the same meshes from the same `state()` numbers.

Numbers (normalised by L; Unit 4 star median arrow = 1.29 units):
- lines 7 + 7 parallel to X (pitch .293/1.29 L), 11 + 11 parallel to Y (pitch .279/1.29 L), 2 principal axes
- fade ellipse 3.36/1.29 = 2.60 L by 2.35/1.29 = 1.82 L; width taper fall**1.48; brightness .85-.66(k/n)**1.25
- build: each line grows from its centre over 30 frames, lag round(|offset|/L*10) (~24 f outermost), ~55 f total
- colours: build #296763 -> rest #91CBC4/#93D3CC, principal #064949 -> #BCF9EA, exit #607875 / #6F8984
- pulse look (shared): cream #FFF0C2, radius 0 -> .069 L (+5 f); pulse count, words and length are per grid
  (defaults only: 54 frames, peak 4 frames after the declared word)
  -> 1.357 L (stop-10) -> 1.589 L (stop); thickness .98 -> .41 -> 0 so the edge thins as it widens
- exit look (shared): thin to .48 and dim, then outer lines retract first (default lengths 18 f + 24 f,
  overridable per grid)
Calm rules: behind arrows and labels (alpha-only, emission, no shadow), every grid element's
luminance x alpha capped below the dimmest arrow shaft on screen, alpha -> 0 inside label cards,
never pulses inside a quiet range (question pause / deliberate still).
"""
from math import sqrt, pi, sin, cos, asin, degrees

# ---------------------------------------------------------------- constants (from lattice.py)
U4_L = 1.29
PITCH_XLINES = .293 / U4_L      # spacing of lines parallel to X (offsets along Y)
PITCH_YLINES = .279 / U4_L      # spacing of lines parallel to Y (offsets along X)
N_XLINES, N_YLINES = 7, 11
EX, EY = 3.36 / U4_L, 2.35 / U4_L
TAPER = 1.48
GROW = 30
LAG_PER_L = 10
FADE_START = .35                # oval radius (0 centre .. 1 edge) where a line starts to fade: outer 65%
FADE_SEGS = 96                  # equal-brightness steps per side across the fade (Hadi 19:51 + fade review:
                                # light.Renderer has no per-vertex alpha - geometry is xyz+faces, material is
                                # object colour - so the fade is 96 constant-alpha pieces/side, step = peak/96)
INNER_SEGS = 12                 # equal pieces per side inside the fade (label masks stay local)
MAX_PIECE = .06                 # longest piece (normalised units): mask step <= MAX_PIECE / MASK_RAMP ~ 0.11
PIECES_PER_SIDE = 140           # >= FADE_SEGS + max half extent / MAX_PIECE, so both limits hold on every line
SEGMENTS = 2 * PIECES_PER_SIDE
MASK_RAMP = 1.65                # a label/head mask ramps over this distance (normalised units) EVERYWHERE along a line
RING_PIECES = 64
# Timing defaults ONLY (Hadi Dec 24 11:55: the grid is a concept; duration, pulses, open/leave, size and
# orientation are decided per grid). A declared per-event Spec value always wins over every default below.
# None of these numbers may move, shorten, lengthen or refuse an event: min_hold / settle_after produce
# advisory notes only, and the other defaults merely fill in a timing detail the event did not declare.
DEFAULT_PULSE_LEN = 54
DEFAULT_PEAK_AFTER_WORD = 4
DEFAULT_EXIT_THIN, DEFAULT_EXIT_RETRACT, DEFAULT_RETRACT_LEN = 18, 24, 14
DEFAULT_OPEN_TO_FULL = 36   # descriptive default for the centre-out build (notes / held-time reporting)
DEFAULT_MIN_HOLD = 60       # advisory only, never a guard
DEFAULT_SETTLE_AFTER = 20   # advisory only, never a guard
# Back-compatible aliases for old callers/scripts. Treat as defaults, not rules.
PULSE_LEN, PEAK_AFTER_WORD = DEFAULT_PULSE_LEN, DEFAULT_PEAK_AFTER_WORD
EXIT_THIN, EXIT_RETRACT, RETRACT_LEN = DEFAULT_EXIT_THIN, DEFAULT_EXIT_RETRACT, DEFAULT_RETRACT_LEN
OPEN_TO_FULL = DEFAULT_OPEN_TO_FULL
MIN_HOLD, SETTLE_AFTER = DEFAULT_MIN_HOLD, DEFAULT_SETTLE_AFTER

C_BUILD, C_REST1, C_REST, C_EXIT = '#296763', '#91CBC4', '#93D3CC', '#607875'
C_P_BUILD, C_P_REST, C_P_EXIT = '#064949', '#BCF9EA', '#6F8984'
C_RING = ['#8EC9C2', '#FFF0C2', '#A0E1D4', '#627F7A']
C_ZAXIS = '#FFD592'             # Units 5-6 speed ruler colour (computer environment)
C_BRASS = ['#AA5A21', '#E39A42', '#F5B865', '#646156']   # workshop spindle

# on-screen widths (half widths, px at the origin's depth). Unit 4 lines read 1-2 px at 1280.
LINE_HALF_PX, PRINCIPAL_HALF_PX, RING_HALF_PX, ZAXIS_HALF_PX = .75, 1.3, 2.0, .9
# luminance x alpha caps, as a fraction of the dimmest arrow shaft on screen
CAP_LINE, CAP_PRINCIPAL, CAP_RING, CAP_Z = .55, .9, .95, .85
BASE_ALPHA = dict(computer=dict(line=.34, principal=.6, ring=.95, z=.8),
                  workshop=dict(line=.9, principal=1., ring=1., z=1.))
MASK_PAD, MASK_SOFT = 4., 12.   # px: label rect padding, soft edge of the alpha mask
EDGE_ON_DEG = 15.


# ---------------------------------------------------------------- small maths (pure python)
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def ramp(t, a, b): return ease((t - a) / (b - a)) if b != a else float(t >= b)
def lerp(a, b, k): return a + (b - a) * k

def keys(t, *pts):
    """Eased piecewise curve through (frame, value) points; values may be tuples."""
    if t <= pts[0][0]: return pts[0][1]
    for (a, x), (b, y) in zip(pts, pts[1:]):
        if t <= b:
            k = ramp(t, a, b)
            return tuple(lerp(p, q, k) for p, q in zip(x, y)) if isinstance(x, tuple) else lerp(x, y, k)
    return pts[-1][1]

def srgb_to_linear(h):
    h = h.lstrip('#')
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)
    return tuple(out)

def lum(rgb): return .2126 * rgb[0] + .7152 * rgb[1] + .0722 * rgb[2]

def colkeys(t, *pts):
    return keys(t, *[(f, srgb_to_linear(c)) for f, c in pts])


# ---------------------------------------------------------------- the event spec
class Spec:
    """One grid event at one local origin.

    origin      world point, or callable f -> point (mathutils.Vector or 3-tuple)
    axes        (x, y, z) unit vectors of the local frame, or callable f -> axes.
                Units 5-6: x = size, y = history, z = speed of the local map.
    L           median arrow length of the star on screen (world units)
    appear      declared first frame of the grid
    pulse_word  declared word frame for a single pulse, or None for no pulse. Ignored if pulses is given.
    pulses      declared pulses for THIS grid: () for none, [word_frame, ...], or
                [dict(word=..., peak_after_word=..., pulse_len=...), ...]. Zero, one or more.
    leave       declared frame the grid is fully gone
    env         'computer' (Units 5-7: dashed ruler Z axis) or 'workshop' (brass spindle Z)
    z_axis      False when the scene already draws its own axis through this origin
    quiet       [(a, b), ...] frame ranges with no pulse allowed (question pauses, deliberate stills)
    name        short tag used in object names and reports
    words       optional [(start, end), ...] spoken word frames around this grid; the exit may not start
                inside a word (objective fault). Duration, pulses, size and angle are decided per grid.
    sentence_end, min_hold, settle_after
                advisory reporting only. Defaults are DEFAULT_MIN_HOLD / DEFAULT_SETTLE_AFTER; pass a
                per-event value (or None) to override. They never change or refuse declared timing.
    open_to_full, peak_after_word, pulse_len, exit_thin, exit_retract, retract_len
                per-event timing details; module DEFAULT_* values fill only what the event leaves unset.
    cap         'event' (default): one luminance cap for the whole event, from the dimmest shaft over the held
                frames, so the grid body keeps one contrast while it is on. 'frame': legacy per-frame cap.
    role        'local' or 'common': which origin's space this grid belongs to (reports and review).
    allow_long, short_hold
                accepted for old callers. short_hold is kept as the builder's stated reason in notes;
                there is no length limit for it to excuse.
    """
    def __init__(self, origin, axes, L, appear, pulse_word, leave, env='computer', z_axis=True,
                 quiet=(), name='grid', allow_long=False, sentence_end=None, short_hold=None, words=(),
                 pulses=None, open_to_full=None, min_hold=DEFAULT_MIN_HOLD,
                 settle_after=DEFAULT_SETTLE_AFTER, peak_after_word=None, pulse_len=None,
                 exit_thin=None, exit_retract=None, retract_len=None, cap='event', role='local'):
        self.origin, self.axes, self.L = origin, axes, float(L)
        self.appear, self.leave = int(appear), int(leave)
        self.env, self.z_axis, self.quiet, self.name = env, z_axis, list(quiet), name
        self.allow_long = allow_long
        self.cap = cap      # 'event': one brightness cap for the whole event (steady contrast, Hadi 12:09); 'frame': old per-frame cap
        self.role = role    # 'local' or 'common' (which origin this grid belongs to; reporting only)
        self.sentence_end = None if sentence_end is None else int(sentence_end)
        self.short_hold = short_hold
        self.words = [(int(a), int(b)) for a, b in words]
        self.open_to_full = DEFAULT_OPEN_TO_FULL if open_to_full is None else int(open_to_full)
        self.min_hold = None if min_hold is None else int(min_hold)
        self.settle_after = None if settle_after is None else int(settle_after)
        self._exit_explicit = exit_thin is not None or exit_retract is not None
        self.exit_thin = DEFAULT_EXIT_THIN if exit_thin is None else int(exit_thin)
        self.exit_retract = DEFAULT_EXIT_RETRACT if exit_retract is None else int(exit_retract)
        self.retract_len = DEFAULT_RETRACT_LEN if retract_len is None else int(retract_len)
        if not self._exit_explicit and self.leave - (self.exit_thin + self.exit_retract) < self.appear:
            # A default exit length must not force a longer event than the builder declared.
            total = max(0, self.leave - self.appear)
            self.exit_thin = round(total * DEFAULT_EXIT_THIN / (DEFAULT_EXIT_THIN + DEFAULT_EXIT_RETRACT))
            self.exit_retract = total - self.exit_thin
            self.retract_len = min(self.retract_len, self.exit_retract)
        default_peak_after = DEFAULT_PEAK_AFTER_WORD if peak_after_word is None else int(peak_after_word)
        default_pulse_len = DEFAULT_PULSE_LEN if pulse_len is None else int(pulse_len)
        if pulses is None:
            declared = [] if pulse_word is None else [pulse_word]
        else:
            declared = list(pulses)
        self.pulses = []
        for item in declared:
            if isinstance(item, dict):
                word = item.get('word', item.get('pulse_word'))
                peak_after = item.get('peak_after_word', default_peak_after)
                plen = item.get('pulse_len', default_pulse_len)
                peak_explicit = 'peak_after_word' in item or peak_after_word is not None
                len_explicit = 'pulse_len' in item or pulse_len is not None
            else:
                word, peak_after, plen = item, default_peak_after, default_pulse_len
                peak_explicit = peak_after_word is not None
                len_explicit = pulse_len is not None
            if word is None:
                raise ValueError('%s: declared pulse has no word frame' % self.name)
            word, peak_after, plen = int(word), int(peak_after), int(plen)
            peak = word + peak_after
            ring0, ring1 = peak - 8, peak - 8 + plen
            # Defaults fit inside the declared event; only explicitly declared pulse timing can conflict.
            if not peak_explicit and ring0 < self.appear: ring0 = self.appear
            if not len_explicit and ring1 > self.leave: ring1 = self.leave
            self.pulses.append(dict(word=word, peak=peak, ring0=ring0, ring1=ring1,
                                    peak_after_word=peak_after, pulse_len=ring1 - ring0,
                                    _peak_explicit=peak_explicit, _len_explicit=len_explicit))
        self.pulse_word = self.pulses[0]['word'] if self.pulses else None
        self.peak = self.pulses[0]['peak'] if self.pulses else None
        self.ring0 = self.pulses[0]['ring0'] if self.pulses else None
        self.ring1 = self.pulses[0]['ring1'] if self.pulses else None
        self.full_at = self.appear + self.open_to_full
        self.exit0 = self.leave - (self.exit_thin + self.exit_retract)
        self.check()

    def at(self, f):
        o = self.origin(f) if callable(self.origin) else self.origin
        a = self.axes(f) if callable(self.axes) else self.axes
        return o, a

    def check(self):
        """Refuse only objective faults. Declared timing is never adjusted to a default.

        Advisory defaults (min_hold / settle_after) add notes for the builder/reviewer; they do not
        raise, move appear/leave, add/remove a pulse, or otherwise force this event's timing.
        """
        notes = []
        if self.env not in ('computer', 'workshop'):
            raise ValueError('env must be computer or workshop')
        if self.L <= 0: raise ValueError('L must be positive')
        if self.leave <= self.appear:
            raise ValueError('%s: leave f%d is not after appear f%d' % (self.name, self.leave, self.appear))
        if min(self.open_to_full, self.exit_thin, self.exit_retract, self.retract_len) < 0:
            raise ValueError('%s: declared timing lengths must not be negative' % self.name)
        if self.exit0 < self.appear:
            raise ValueError('%s: exit starts f%d before the grid appears f%d' % (self.name, self.exit0, self.appear))
        for pulse in self.pulses:
            if pulse['pulse_len'] <= 0:
                raise ValueError('%s: declared pulse length must be positive' % self.name)
            if pulse['word'] < self.appear:
                raise ValueError('%s: pulse word f%d is spoken before the grid appears (f%d)' % (self.name, pulse['word'], self.appear))
            if pulse['_peak_explicit'] and pulse['ring0'] < self.appear:
                raise ValueError('%s: pulse starts (f%d) before the grid appears (f%d)' % (self.name, pulse['ring0'], self.appear))
            if pulse['_len_explicit'] and pulse['ring1'] > self.leave:
                raise ValueError('%s: pulse ends (f%d) after the grid has left (f%d)' % (self.name, pulse['ring1'], self.leave))
            bright = (pulse['ring0'], max(pulse['ring0'], pulse['ring1'] - 14))
            for a, b in self.quiet:
                if bright[0] <= b and a <= bright[1]:
                    raise ValueError('%s: pulse f%d-%d falls inside quiet range f%d-%d' % (self.name, bright[0], bright[1], a, b))
        for a, b in self.words:
            if a < self.exit0 < b:
                raise ValueError('%s: exit starts f%d inside a spoken word (f%d-%d)' % (self.name, self.exit0, a, b))
        self.hold = self.exit0 - self.full_at
        pulse_text = ', '.join('word f%d' % p['word'] for p in self.pulses) or 'no pulse'
        notes.append('%s: full at ~f%d, held %d f (%.1f s), %s' % (self.name, self.full_at, self.hold, self.hold / 30, pulse_text))
        if self.min_hold is not None and self.hold < self.min_hold:
            notes.append('%s: advisory only: held %d f is below the overridable default min_hold %d f; declared timing kept%s' %
                         (self.name, self.hold, self.min_hold, (' (%s)' % self.short_hold) if self.short_hold else ''))
        if self.sentence_end is not None and self.settle_after is not None:
            settle_until = self.sentence_end + self.settle_after
            if self.exit0 < settle_until:
                notes.append('%s: advisory only: exit starts f%d before sentence_end+settle_after f%d '
                             '(settle_after %d f is an overridable default); declared timing kept' %
                             (self.name, self.exit0, settle_until, self.settle_after))
        if self.short_hold and not (self.min_hold is not None and self.hold < self.min_hold):
            notes.append('%s: builder reason: %s' % (self.name, self.short_hold))
        self.notes = notes
        return notes


# ---------------------------------------------------------------- geometry layout (normalised, L = 1)
def layout():
    """Every line of the grid: (id, along, offset, k, n, principal). along 'x' = parallel to local X."""
    out = []
    for along, n, pitch in (('x', N_XLINES, PITCH_XLINES), ('y', N_YLINES, PITCH_YLINES)):
        out.append(('P%s' % along, along, 0., 0, n, True))
        for k in range(1, n + 1):
            for sign in (-1, 1):
                out.append(('%s%+d' % (along, sign * k), along, sign * k * pitch, k, n, False))
    return out

LINES = layout()
MAX_OFF = max(abs(l[2]) for l in LINES)

def half_extent(along, off):
    """Half length of a line before the ellipse fade takes it to zero."""
    e_along, e_off = (EX, EY) if along == 'x' else (EY, EX)
    q = 1 - (off / e_off) ** 2
    return e_along * sqrt(max(q, 0.))

def taper(along, off, s):
    """Width factor (0..1) at position s along the line (normalised units)."""
    x, y = (s, off) if along == 'x' else (off, s)
    fall = max(0., 1 - (x / EX) ** 2 - (y / EY) ** 2)
    return fall ** TAPER

def fade_of_rho(rho):
    """Brightness factor along a line by oval radius: 1 inside FADE_START, smoothstep to exactly 0 at the
    oval edge (rho = 1). Together with the width taper the line dissolves; it never ends at a step."""
    return 1. - ease((rho - FADE_START) / (1. - FADE_START))

def _rho(along, off, s):
    x, y = (s, off) if along == 'x' else (off, s)
    return sqrt((x / EX) ** 2 + (y / EY) ** 2)

def _s_at_rho(along, off, rho):
    e_along, e_off = (EX, EY) if along == 'x' else (EY, EX)
    q = rho * rho - (off / e_off) ** 2
    return e_along * sqrt(max(q, 0.))

def _fade_rho_at(level):
    """Inverse of fade_of_rho on [FADE_START, 1] (bisection; monotone)."""
    lo, hi = FADE_START, 1.
    for _ in range(40):
        mid = (lo + hi) / 2
        if fade_of_rho(mid) > level: lo = mid
        else: hi = mid
    return (lo + hi) / 2

_SEG_CACHE = {}
def _segments(along, off):
    """[(lo, hi, alpha)] from -h to +h, PIECES_PER_SIDE constant-alpha pieces per side.
    Cuts fall at equal steps of M(s) = FADE_SEGS * (1 - f(s)/a0) + s / MAX_PIECE, so every piece is at once
    (a) at most one brightness step a0/FADE_SEGS darker than its inner neighbour (the soft edge) and
    (b) at most MAX_PIECE long, so a label/head mask ramping over MASK_RAMP never steps more than
    MAX_PIECE/MASK_RAMP between neighbours (Dec 23 mask-step fix; replaces long first-fade/inner pieces).
    Each piece takes the brightness at its outer end, so the last piece is exactly 0."""
    key = (along, round(off, 9))
    if key in _SEG_CACHE: return _SEG_CACHE[key]
    h = half_extent(along, off)
    f = lambda s: fade_of_rho(_rho(along, off, s))
    a0 = f(0.)
    N = 4000
    ss = [h * j / N for j in range(N + 1)]
    M = [FADE_SEGS * (1 - (f(x) / a0 if a0 > 0 else 0.)) + x / MAX_PIECE for x in ss]
    for j in range(1, N + 1):
        if M[j] < M[j - 1]: M[j] = M[j - 1]
    cuts = [0.]; j = 0
    for i in range(1, PIECES_PER_SIDE):
        t = M[-1] * i / PIECES_PER_SIDE
        while j < N and M[j + 1] < t: j += 1
        m0, m1 = M[j], M[min(j + 1, N)]
        u = 0. if m1 <= m0 else (t - m0) / (m1 - m0)
        cuts.append(ss[j] + u * (ss[min(j + 1, N)] - ss[j]))
    cuts.append(h)
    right = [(cuts[i], cuts[i + 1], (f(cuts[i + 1]) if i + 1 < PIECES_PER_SIDE else 0.)) for i in range(PIECES_PER_SIDE)]
    left = [(-b, -a, al) for a, b, al in reversed(right)]
    out = left + right
    _SEG_CACHE[key] = out
    return out

def soft_masks(ms, centres=None):
    """Hard per-piece masks -> masks ramping over MASK_RAMP normalised units, everywhere along the line."""
    import numpy as np
    ms = np.asarray(ms, dtype='f8'); n = len(ms)
    masked = np.nonzero(ms < 1)[0]
    if not len(masked): return ms.tolist()
    c = np.asarray(centres if centres is not None else range(n), dtype='f8')
    dist = np.abs(c[:, None] - c[masked][None, :])
    cand = ms[masked][None, :] + (1 - ms[masked][None, :]) * np.minimum(dist / MASK_RAMP, 1.)
    return np.minimum(ms, cand.min(axis=1)).tolist()

def seg_fade(along, off, i):
    """Brightness factor of segment i (equal small steps across the outer fade, 0 at the edge)."""
    return _segments(along, off)[i][2]

def segment_bounds(along, off):
    return [(a, b) for a, b, _ in _segments(along, off)]


# ---------------------------------------------------------------- the pure state function
def state(f, sp):
    """Everything the grid shows at frame f, in normalised local units (multiply lengths by sp.L).

    Returns None outside the event, else dict:
      lines: {id: dict(grow, gauge, rgb, alpha, along, off, principal)}
      ring:  dict(radius, thick, rgb, alpha) or None
      z:     dict(grow, rgb, alpha, style) or None
    alpha here is before the shaft cap and label mask (adapters apply those).
    """
    A, X = sp.appear, sp.leave
    if f < A or f > X: return None
    base = BASE_ALPHA[sp.env]
    thin0, thin1 = sp.exit0, X - sp.exit_retract
    lines = {}
    for lid, along, off, k, n, principal in LINES:
        if principal:
            grow = keys(f, (A, 0.), (A + 1, .002), (A + 39, 1.))
            r_start = X - sp.retract_len
            rgb = colkeys(f, (A, C_P_BUILD), (A + 30, C_P_BUILD), (A + 60, C_P_REST), (thin0, C_P_REST), (thin1, C_P_EXIT))
            bright = 1.
            a0 = base['principal']
        else:
            lag = round(abs(off) * LAG_PER_L)
            grow = keys(f, (A + lag, 0.), (A + lag + 1, .001), (A + lag + GROW, 1.))
            out_lag = round((1 - abs(off) / MAX_OFF) * max(0, sp.exit_retract - sp.retract_len))
            r_start = X - sp.exit_retract + out_lag
            rgb = colkeys(f, (A, C_BUILD), (A + 30, C_BUILD), (A + 48, C_REST1), (A + 60, C_REST), (thin0, C_REST), (thin1, C_EXIT))
            bright = (.85 - .66 * (k / n) ** 1.25) / .85
            a0 = base['line']
        if f >= r_start:
            grow *= 1 - ramp(f, r_start, r_start + RETRACT_LEN)
        gauge = keys(f, (thin0, 1.), (thin1, .48))
        alpha = a0 * bright * (1 - ramp(f, X - 3, X))
        lines[lid] = dict(grow=grow, gauge=gauge, rgb=rgb, alpha=alpha, along=along, off=off, principal=principal)
    ring = None
    for pulse in sp.pulses:
        S, T = pulse['ring0'], pulse['ring1']
        if S <= f <= T:
            radius = keys(f, (S, 0.), (S + 5, .089 / U4_L), (T - 10, 1.75 / U4_L), (T, 2.05 / U4_L))
            thick = keys(f, (S, 0.), (S + 5, .98), (T - 10, .41), (T, 0.))
            rgb = colkeys(f, (S, C_RING[0]), (S + 8, C_RING[1]), (T - 14, C_RING[2]), (T, C_RING[3]))
            candidate = dict(radius=radius, thick=thick, rgb=rgb,
                             alpha=base['ring'] * (1 - ramp(f, T - 2, T)))
            if ring is None or candidate['alpha'] >= ring['alpha']:
                ring = candidate
    z = None
    if sp.z_axis:
        zg = keys(f, (A, 0.), (A + 1, .002), (A + 30, 1.))
        if sp.env == 'workshop':
            rgb = colkeys(f, (A, C_BRASS[0]), (A + 40, C_BRASS[1]), (A + 70, C_BRASS[2]), (thin0, C_BRASS[2]), (X, C_BRASS[3]))
        else:
            rgb = srgb_to_linear(C_ZAXIS)
        za = base['z'] * (1 - ramp(f, thin1, X))
        z = dict(grow=zg, rgb=rgb, alpha=za, style='spindle' if sp.env == 'workshop' else 'ruler')
    return dict(lines=lines, ring=ring, z=z)


# ---------------------------------------------------------------- Z axis geometry (normalised)
Z_POS_LEN, Z_NEG_LEN = 1.10, .95      # x L; Unit 5 rulers: negative side .86 of positive
Z_POS_DASHES, Z_NEG_DASHES = 13, 10
def z_dashes(grow):
    """Dashed ruler (Units 5-6 axis style): [(lo, hi, weight)] in normalised units along +Z / -Z."""
    out = []
    for sign, length, count, weight in ((1, Z_POS_LEN, Z_POS_DASHES, .95), (-1, Z_NEG_LEN, Z_NEG_DASHES, .57)):
        step = length / count
        for j in range(count):
            lo, hi = (j + .28) * step, min((j + .90) * step, grow * length)
            out.append((sign, j, lo, hi if hi > lo else lo, weight))
    return out


# ---------------------------------------------------------------- screen helpers (need mathutils)
def _cam_frame(cam, scene):
    import mathutils
    mw = cam.matrix_world.normalized()
    C = mw.translation.copy()
    q = mw.to_quaternion()
    Lx, Uy, Bz = q @ mathutils.Vector((1, 0, 0)), q @ mathutils.Vector((0, 1, 0)), q @ mathutils.Vector((0, 0, 1))
    rx = scene.render.resolution_x * scene.render.resolution_percentage / 100
    ry = scene.render.resolution_y * scene.render.resolution_percentage / 100
    F = rx * cam.data.lens / cam.data.sensor_width
    return C, Lx, Uy, Bz, F, rx, ry

def _project(p, cf):
    C, Lx, Uy, Bz, F, rx, ry = cf
    d = p - C
    z = -d.dot(Bz)
    if z <= 1e-9: return None
    return (rx / 2 + F * d.dot(Lx) / z, ry / 2 - F * d.dot(Uy) / z, z)

def edge_on_angle(origin, zaxis, cam_pos):
    """Degrees between the camera ray and the grid plane at the origin (0 = edge-on)."""
    v = (origin - cam_pos).normalized()
    return degrees(asin(min(1., abs(v.dot(zaxis.normalized())))))

def _seg_rect_dist(a, b, rect):
    """Pixel distance between screen segment a-b and rect (x0, y0, x1, y1); 0 if they touch."""
    x0, y0, x1, y1 = rect
    best = 1e9
    for i in range(9):
        t = i / 8
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        dx = max(x0 - x, 0, x - x1); dy = max(y0 - y, 0, y - y1)
        best = min(best, sqrt(dx * dx + dy * dy))
        if best == 0: break
    return best

def label_mask(a, b, rects):
    if not rects or a is None or b is None: return 1.
    d = min(_seg_rect_dist(a, b, (x0 - MASK_PAD, y0 - MASK_PAD, x1 + MASK_PAD, y1 + MASK_PAD)) for x0, y0, x1, y1 in rects)
    return ramp(d, 0., MASK_SOFT)

HEAD_PATTERNS = ('Head', 'head', 'Tip', 'tip', 'Cone', 'cone', 'Arrowhead')
HEAD_PAD, HEAD_SOFT = 2., 6.

def scene_head_rects(scene, cf, patterns=HEAD_PATTERNS, skip_prefix='Origin grid'):
    """(x0, y0, x1, y1, depth) of visible arrowheads; grid pieces in FRONT of a head fade out over it,
    so the grid never draws over (or appears to resize) an arrowhead."""
    import mathutils
    out = []
    for o in scene.objects:
        if o.name.startswith(skip_prefix) or o.type != 'MESH': continue
        if not any(p in o.name for p in patterns): continue
        if o.hide_render or o.color[3] < .05 or o.matrix_world.to_scale().length < 1e-9: continue
        pts = [_project(o.matrix_world @ mathutils.Vector(c), cf) for c in o.bound_box]
        pts = [p for p in pts if p]
        if not pts: continue
        xs, ys, zs = [p[0] for p in pts], [p[1] for p in pts], [p[2] for p in pts]
        out.append((min(xs), min(ys), max(xs), max(ys), max(zs)))
    return out

def head_mask(a, b, heads):
    """1 unless the screen piece a-b passes in front of an arrowhead (depth from _project's z)."""
    if not heads or a is None or b is None: return 1.
    zmid = (a[2] + b[2]) / 2
    m = 1.
    for x0, y0, x1, y1, zfar in heads:
        if zmid >= zfar: continue            # piece is behind the whole head: the head hides it
        d = _seg_rect_dist(a, b, (x0 - HEAD_PAD, y0 - HEAD_PAD, x1 + HEAD_PAD, y1 + HEAD_PAD))
        m = min(m, ramp(d, 0., HEAD_SOFT))
    return m

LABEL_PATTERNS = ('Tag |', 'Axis word', 'porcelain', 'lettering', 'Label', 'label', 'pill', 'Pill', 'card', 'Card', 'drum', 'Drum')
SHAFT_PATTERNS = ('Ray', 'ray', 'Vector', 'shaft', 'Shaft', 'Arrow', 'arrow', 'Bend', 'bend')

def scene_label_rects(scene, cf, patterns=LABEL_PATTERNS, skip_prefix='Origin grid'):
    """Screen rects (x0, y0, x1, y1) of visible label-like objects at the current frame."""
    import mathutils
    rects = []
    for o in scene.objects:
        if o.name.startswith(skip_prefix) or o.type not in {'MESH', 'FONT', 'CURVE'}: continue
        if not any(p in o.name for p in patterns): continue
        if o.hide_render or o.color[3] < .06 or o.matrix_world.to_scale().length < 1e-9: continue
        pts = [_project(o.matrix_world @ mathutils.Vector(c), cf) for c in o.bound_box]
        pts = [p for p in pts if p]
        if not pts: continue
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        if max(xs) < 0 or min(xs) > cf[5] or max(ys) < 0 or min(ys) > cf[6]: continue
        rects.append((min(xs), min(ys), max(xs), max(ys)))
    return rects

def scene_shaft_floor(scene, patterns=SHAFT_PATTERNS, skip_prefix='Origin grid', default=.25):
    """Luminance x alpha of the dimmest visible arrow shaft at the current frame."""
    vals = []
    for o in scene.objects:
        if o.name.startswith(skip_prefix) or o.type != 'MESH': continue
        if not any(p in o.name for p in patterns): continue
        if o.hide_render or o.color[3] < .05 or o.matrix_world.to_scale().length < 1e-9: continue
        vals.append(lum(o.color[:3]) * o.color[3])
    return min(vals) if vals else default

def capped(rgb, alpha, cap_frac, floor):
    """Alpha so that luminance x alpha <= cap_frac x floor."""
    l = lum(rgb)
    if l <= 0: return alpha
    return min(alpha, cap_frac * floor / l)


# ---------------------------------------------------------------- meshes (shared by both adapters)
TUBE_SIDES = 6
def tube_verts(xs, radii):
    """Round tube along local X through xs with radii (normalised cross-section). Returns verts, faces."""
    v, fcs = [], []
    for x, r in zip(xs, radii):
        for j in range(TUBE_SIDES):
            a = 2 * pi * j / TUBE_SIDES
            v.append((x, r * cos(a), r * sin(a)))
    for i in range(len(xs) - 1):
        for j in range(TUBE_SIDES):
            a, b = i * TUBE_SIDES + j, i * TUBE_SIDES + (j + 1) % TUBE_SIDES
            fcs.append((a, b, b + TUBE_SIDES, a + TUBE_SIDES))
    return v, fcs

def segment_mesh_data(along, off, i, principal=False):
    """Tapered tube for segment i of a line: x in normalised line units, radius = taper (1 at centre),
    tapering to zero width at the tip (no floor, no blunt cap; fade review)."""
    lo, hi = segment_bounds(along, off)[i]
    xs = [lo + (hi - lo) * j / 8 for j in range(9)]
    radii = [max(taper(along, off, x), 1e-4) for x in xs]
    return tube_verts(xs, radii)

def rod_mesh_data():
    return tube_verts([0., 1.], [1., 1.])

def cone_mesh_data():
    v = [(0., cos(2 * pi * j / 16), sin(2 * pi * j / 16)) for j in range(16)] + [(1., 0., 0.)]
    fcs = [(j, (j + 1) % 16, 16) for j in range(16)] + [tuple(reversed(range(16)))]
    return v, fcs


# ---------------------------------------------------------------- adapter 1: keyed objects in a .blend
def _material(name='Origin grid • object emission'):
    """Object-Info emission with alpha (the stage.material() recipe): reads in light.Renderer and Cycles."""
    import bpy
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; n.clear(); link = m.node_tree.links.new
    out = n.new('ShaderNodeOutputMaterial'); info = n.new('ShaderNodeObjectInfo')
    e = n.new('ShaderNodeEmission'); tr = n.new('ShaderNodeBsdfTransparent'); mix = n.new('ShaderNodeMixShader')
    link(info.outputs['Color'], e.inputs[0]); link(tr.outputs[0], mix.inputs[1]); link(e.outputs[0], mix.inputs[2])
    link(info.outputs['Alpha'], mix.inputs[0]); link(mix.outputs[0], out.inputs[0])
    return m

def _mk(scene, coll, name, data, bloom, mat):
    import bpy
    me = bpy.data.meshes.get(name)
    if me is None:
        me = bpy.data.meshes.new(name); me.from_pydata(data[0], [], data[1]); me.update(); me.materials.append(mat)
    o = bpy.data.objects.get(name)
    if o is None:
        o = bpy.data.objects.new(name, me); coll.objects.link(o)
    o.rotation_mode = 'QUATERNION'; o['flat'] = True; o['bloom'] = bloom
    o.visible_shadow = False
    return o

def _rot_x_to(d, up):
    """Quaternion turning local X to direction d, local Z toward up (projected)."""
    import mathutils
    d = d.normalized()
    z = up - d * up.dot(d)
    if z.length < 1e-8:
        z = d.orthogonal()
    z.normalize(); y = z.cross(d)
    return mathutils.Matrix((d, y, z)).transposed().to_quaternion()

def bake_objects(scene, specs, prefix='Origin grid', rects=None, shaft_floor=None, report=None, heads=None,
                 fast=False, progress_every=50, rect_cache=False):
    """Build (once) and key the grid objects for every spec in `specs` inside the open scene.

    rects:       callable(f, cf) -> [(x0,y0,x1,y1)] label rects, default scene_label_rects
    shaft_floor: float, or callable(f) -> float, default scene_shaft_floor at each frame
    report:      list to receive per-event dicts (edge-on angle, caps, masked segments)
    Keys are linear; outside every event each object has alpha 0 and near-zero scale.
    Calls scene.frame_set for each event frame (camera, labels and arrows must be evaluated there).
    fast:        opt-in fast path (J39, Dec 24, 2026; default False keeps the old behaviour byte for byte):
                 frames clamped to the scene range, held frames (identical camera, origin, axes, state,
                 floor, label and head rects) reuse the previous frame's result instead of re-projecting,
                 rows kept as compact numpy arrays, progress printed every `progress_every` frames.
                 Same keyed values on every frame frame_start..frame_end (line colour within the existing
                 .25/255 simplify tolerance). See ORIGIN_GRID.md "Fast bake".
    rect_cache:  opt-in, fast path only (K1, Dec 24, 2026; default False = J39 fast path unchanged):
                 (a) default label/head/shaft scans walk a candidate list built ONCE from the scene by
                 name/type (grid objects excluded) instead of all scene objects every frame; hidden,
                 zero-alpha and zero-scale candidates are still skipped per frame exactly as before;
                 (b) label rects, head rects and shaft floor are computed once per frame number and reused
                 by every spec and by the cap='event' floor sampling (custom callables are memoised by
                 frame, so they must depend only on the frame); (c) a label/head mask skips any rect whose
                 screen box is at least PAD+SOFT px from the piece's box (its mask term is exactly 1).
                 Same keyed values as rect_cache=False. Prints a timing line for rect/floor work.
    """
    import bpy, mathutils
    import numpy as np
    specs = list(specs)
    names = {s.name for s in specs}
    if len(names) != len(specs): raise ValueError('spec names must be unique')
    coll = bpy.data.collections.get(prefix) or bpy.data.collections.new(prefix)
    if coll.name not in scene.collection.children: scene.collection.children.link(coll)
    mat = _material()
    objs = {}
    for lid, along, off, k, n, principal in LINES:
        pn = '%s | line %s' % (prefix, lid)
        par = bpy.data.objects.get(pn)
        if par is None:
            par = bpy.data.objects.new(pn, None); coll.objects.link(par)
        par.rotation_mode = 'QUATERNION'; par.empty_display_size = .01
        objs[('lineparent', lid)] = par
        for i in range(SEGMENTS):
            nm = '%s | line %s | seg %d' % (prefix, lid, i)
            o = _mk(scene, coll, nm, segment_mesh_data(along, off, i, principal), .04, mat)
            o.parent = par; o.matrix_parent_inverse.identity()
            o.location = (0, 0, 0); o.rotation_quaternion = (1, 0, 0, 0); o.scale = (1, 1, 1)
            objs[('line', lid, i)] = o
    rod = rod_mesh_data()
    for i in range(RING_PIECES):
        objs[('ring', i)] = _mk(scene, coll, '%s | ring | %02d' % (prefix, i), rod, .07, mat)
    for sign, j, lo, hi, w in z_dashes(1.):
        objs[('z', sign, j)] = _mk(scene, coll, '%s | Z %s | %02d' % (prefix, '+' if sign > 0 else '-', j), rod, .07, mat)
    objs[('zhead',)] = _mk(scene, coll, '%s | Z head' % prefix, cone_mesh_data(), .07, mat)
    tracks = {key: [] for key in objs}
    reports = report if report is not None else []
    user_rects, user_heads = rects is not None, heads is not None
    rects = rects or (lambda f, cf: scene_label_rects(scene, cf, skip_prefix=prefix))
    heads = heads or (lambda f, cf: scene_head_rects(scene, cf, skip_prefix=prefix))
    if fast:
        _bake_fast(scene, specs, objs, prefix, rects, heads, shaft_floor, reports, progress_every,
                   rect_cache=rect_cache, user_rects=user_rects, user_heads=user_heads)
        return reports
    for sp in specs:
        rep = dict(name=sp.name, appear=sp.appear, peak=sp.peak, leave=sp.leave, edge_on_min=90., masked=0, floor_min=1e9,
                   cap=getattr(sp, 'cap', 'frame'), role=getattr(sp, 'role', 'local'))
        def _floor_at(f):
            return shaft_floor(f) if callable(shaft_floor) else (shaft_floor if shaft_floor is not None else scene_shaft_floor(scene, skip_prefix=prefix))
        event_floor = None
        if getattr(sp, 'cap', 'frame') == 'event':
            h0 = min(max(sp.full_at, sp.appear), sp.leave); h1 = max(min(sp.exit0, sp.leave), h0)
            fl = []
            for f in sorted(set(list(range(h0, h1 + 1, 3)) + [h1])):
                scene.frame_set(f); fl.append(_floor_at(f))
            event_floor = min(fl) if fl else _floor_at(sp.appear)
            rep['event_floor'] = event_floor; rep['event_floor_frames'] = (h0, h1)
            rep['frames_floor_below_event'] = 0
        for f in range(sp.appear, sp.leave + 1):
            scene.frame_set(f)
            cam = scene.camera
            cf = _cam_frame(cam, scene)
            origin, (ax, ay, az) = sp.at(f)
            origin = mathutils.Vector(origin); ax, ay, az = (mathutils.Vector(v).normalized() for v in (ax, ay, az))
            st = state(f, sp)
            floor = _floor_at(f)
            rep['floor_min'] = min(rep['floor_min'], floor)
            if event_floor is not None:
                if floor < event_floor - 1e-6: rep['frames_floor_below_event'] += 1
                floor = event_floor
            ang = edge_on_angle(origin, az, cf[0]); rep['edge_on_min'] = min(rep['edge_on_min'], ang)
            depth = max(-(origin - cf[0]).dot(cf[3]), 1e-6)
            px = depth / cf[4]                      # world units per pixel at the origin
            rr = rects(f, cf)
            hh = heads(f, cf)
            L = sp.L
            for lid, along, off, k, n, principal in LINES:
                ln = st['lines'][lid]
                d, side = (ax, ay) if along == 'x' else (ay, ax)
                q = _rot_x_to(d, az)
                base = origin + side * (off * L)
                half = (PRINCIPAL_HALF_PX if principal else LINE_HALF_PX) * px * ln['gauge']
                a = capped(ln['rgb'], ln['alpha'], CAP_PRINCIPAL if principal else CAP_LINE, floor)
                g = ln['grow']
                ms = []
                for i, (lo, hi) in enumerate(segment_bounds(along, off)):
                    pa = _project(base + d * (lo * L * g), cf); pb = _project(base + d * (hi * L * g), cf)
                    m = label_mask(pa, pb, rr) * head_mask(pa, pb, hh)
                    if m < 1: rep['masked'] += 1
                    ms.append(m)
                ms = soft_masks(ms, [(a + b) / 2 for a, b in segment_bounds(along, off)])
                tracks[('lineparent', lid)].append((f, *base, *q, max(L * g, 1e-6), half, half, 1., 1., 1., 1.))
                for i in range(SEGMENTS):
                    tracks[('line', lid, i)].append((f, 0., 0., 0., 1., 0., 0., 0., 1., 1., 1., *ln['rgb'], a * ms[i] * seg_fade(along, off, i)))
            rg = st['ring']
            for i in range(RING_PIECES):
                if rg is None or rg['radius'] <= 0 or rg['alpha'] <= 0:
                    continue
                t0, t1 = 2 * pi * i / RING_PIECES, 2 * pi * (i + 1) / RING_PIECES
                R = rg['radius'] * L
                p0 = origin + (ax * cos(t0) + ay * sin(t0)) * R
                p1 = origin + (ax * cos(t1) + ay * sin(t1)) * R
                q = _rot_x_to(p1 - p0, az)
                half = RING_HALF_PX * px * rg['thick']
                a = capped(rg['rgb'], rg['alpha'], CAP_RING, floor)
                q0, q1 = _project(p0, cf), _project(p1, cf)
                m = label_mask(q0, q1, rr) * head_mask(q0, q1, hh)
                tracks[('ring', i)].append((f, *p0, *q, max((p1 - p0).length * 1.02, 1e-6), half, half, *rg['rgb'], a * m))
            zz = st['z']
            if zz is not None:
                half = ZAXIS_HALF_PX * px * (1.6 if zz['style'] == 'spindle' else 1.)
                for sign, j, lo, hi, w in z_dashes(zz['grow']):
                    if zz['style'] == 'spindle':
                        if sign < 0 or j: continue
                        lo, hi = 0., zz['grow'] * Z_POS_LEN * 1.6
                    if hi <= lo: continue
                    p0 = origin + az * (sign * lo * L)
                    q = _rot_x_to(az * sign, ax)
                    a = capped(zz['rgb'], zz['alpha'] * w, CAP_Z, floor)
                    q0, q1 = _project(p0, cf), _project(origin + az * (sign * hi * L), cf)
                    m = label_mask(q0, q1, rr) * head_mask(q0, q1, hh)
                    tracks[('z', sign, j)].append((f, *p0, *q, (hi - lo) * L, half, half, *zz['rgb'], a * m))
                if zz['style'] == 'spindle' and zz['grow'] > .05:
                    tip = origin + az * (zz['grow'] * Z_POS_LEN * 1.6 * L)
                    q = _rot_x_to(az, ax)
                    hl = 9 * half * 2
                    a = capped(zz['rgb'], zz['alpha'], CAP_Z, floor)
                    tracks[('zhead',)].append((f, *tip, *q, hl, hl * .4, hl * .4, *zz['rgb'], a))
        reports.append(rep)
    end = scene.frame_end
    for key, rows in tracks.items():
        if key[0] == 'lineparent': _bake_rows(objs[key], rows, end, props=('location', 'rotation_quaternion', 'scale'))
        elif key[0] == 'line': _bake_rows(objs[key], rows, end, props=('color',), tol=.25 / 255)
        else: _bake_rows(objs[key], rows, end)
    return reports

# ---------------------------------------------------------------- fast bake (opt-in, J39 Dec 24, 2026)
def bake_frame_range(sp, frame_start, frame_end):
    """Frames the fast bake visits for one spec: the event clamped to the scene range (may be empty)."""
    return max(sp.appear, frame_start), min(sp.leave, frame_end)

def _freeze(x):
    """Hashable, exact snapshot of nested state / camera data (used to detect held frames)."""
    if isinstance(x, dict): return tuple((k, _freeze(x[k])) for k in sorted(x))
    if isinstance(x, (list, tuple)): return tuple(_freeze(v) for v in x)
    if isinstance(x, (str, bool, type(None))): return x
    if isinstance(x, (int, float)): return float(x)
    try: return tuple(float(v) for v in x)         # mathutils.Vector / numpy rows
    except TypeError: return x

def state_change_frames(sp, frame_start, frame_end):
    """Frames inside the clamped range where state() differs from the frame before (plus the first frame).
    With a static camera and static labels this is exactly the number of frames the fast bake computes;
    camera or label motion adds frames on top. Pure python, no bpy - use it for estimates."""
    a, b = bake_frame_range(sp, frame_start, frame_end)
    n, prev = 0, object()
    for f in range(a, b + 1):
        cur = _freeze(state(f, sp))
        if cur != prev: n += 1
        prev = cur
    return n

def bake_timeout(frames_left, s_per_frame, factor=1.5, floor_s=60.):
    """Seconds to allow a bake: frames still to compute x measured seconds per computed frame x 1.5."""
    return max(floor_s, frames_left * s_per_frame * factor)

_Z_KEYS = None
def _z_keys():
    global _Z_KEYS
    if _Z_KEYS is None: _Z_KEYS = [(sign, j) for sign, j, lo, hi, w in z_dashes(1.)]
    return _Z_KEYS

def _fast_frame(sp, f, st, origin, ax, ay, az, cf, floor, rr, hh, rep, label_mask=label_mask, head_mask=head_mask):
    """One computed frame -> dict of numpy arrays (same maths as the per-frame loop in bake_objects)."""
    import numpy as np
    nl = len(LINES)
    lp = np.zeros((nl, 14)); seg = np.zeros((nl * SEGMENTS, 4), dtype='f4')
    ang = edge_on_angle(origin, az, cf[0]); rep['edge_on_min'] = min(rep['edge_on_min'], ang)
    depth = max(-(origin - cf[0]).dot(cf[3]), 1e-6)
    px = depth / cf[4]
    L = sp.L
    masked = 0
    for li, (lid, along, off, k, n, principal) in enumerate(LINES):
        ln = st['lines'][lid]
        d, side = (ax, ay) if along == 'x' else (ay, ax)
        q = _rot_x_to(d, az)
        base = origin + side * (off * L)
        half = (PRINCIPAL_HALF_PX if principal else LINE_HALF_PX) * px * ln['gauge']
        a = capped(ln['rgb'], ln['alpha'], CAP_PRINCIPAL if principal else CAP_LINE, floor)
        g = ln['grow']
        ms = []
        bounds = segment_bounds(along, off)
        for i, (lo, hi) in enumerate(bounds):
            pa = _project(base + d * (lo * L * g), cf); pb = _project(base + d * (hi * L * g), cf)
            m = label_mask(pa, pb, rr) * head_mask(pa, pb, hh)
            if m < 1: masked += 1
            ms.append(m)
        ms = soft_masks(ms, [(a_ + b_) / 2 for a_, b_ in bounds])
        lp[li] = (*base, *q, max(L * g, 1e-6), half, half, 1., 1., 1., 1.)
        r0 = li * SEGMENTS
        for i in range(SEGMENTS):
            seg[r0 + i] = (*ln['rgb'], a * ms[i] * seg_fade(along, off, i))
    ring = np.zeros((RING_PIECES, 14)); ring_on = np.zeros(RING_PIECES, dtype=bool)
    rg = st['ring']
    for i in range(RING_PIECES):
        if rg is None or rg['radius'] <= 0 or rg['alpha'] <= 0: continue
        t0, t1 = 2 * pi * i / RING_PIECES, 2 * pi * (i + 1) / RING_PIECES
        R = rg['radius'] * L
        p0 = origin + (ax * cos(t0) + ay * sin(t0)) * R
        p1 = origin + (ax * cos(t1) + ay * sin(t1)) * R
        q = _rot_x_to(p1 - p0, az)
        half = RING_HALF_PX * px * rg['thick']
        a = capped(rg['rgb'], rg['alpha'], CAP_RING, floor)
        q0, q1 = _project(p0, cf), _project(p1, cf)
        m = label_mask(q0, q1, rr) * head_mask(q0, q1, hh)
        ring[i] = (*p0, *q, max((p1 - p0).length * 1.02, 1e-6), half, half, *rg['rgb'], a * m); ring_on[i] = True
    zk = _z_keys(); zix = {key: i for i, key in enumerate(zk)}
    z = np.zeros((len(zk), 14)); z_on = np.zeros(len(zk), dtype=bool)
    zh = np.zeros((1, 14)); zh_on = np.zeros(1, dtype=bool)
    zz = st['z']
    if zz is not None:
        half = ZAXIS_HALF_PX * px * (1.6 if zz['style'] == 'spindle' else 1.)
        for sign, j, lo, hi, w in z_dashes(zz['grow']):
            if zz['style'] == 'spindle':
                if sign < 0 or j: continue
                lo, hi = 0., zz['grow'] * Z_POS_LEN * 1.6
            if hi <= lo: continue
            p0 = origin + az * (sign * lo * L)
            q = _rot_x_to(az * sign, ax)
            a = capped(zz['rgb'], zz['alpha'] * w, CAP_Z, floor)
            q0, q1 = _project(p0, cf), _project(origin + az * (sign * hi * L), cf)
            m = label_mask(q0, q1, rr) * head_mask(q0, q1, hh)
            zi = zix[(sign, j)]; z[zi] = (*p0, *q, (hi - lo) * L, half, half, *zz['rgb'], a * m); z_on[zi] = True
        if zz['style'] == 'spindle' and zz['grow'] > .05:
            tip = origin + az * (zz['grow'] * Z_POS_LEN * 1.6 * L)
            q = _rot_x_to(az, ax)
            hl = 9 * half * 2
            a = capped(zz['rgb'], zz['alpha'], CAP_Z, floor)
            zh[0] = (*tip, *q, hl, hl * .4, hl * .4, *zz['rgb'], a); zh_on[0] = True
    return dict(lp=lp, seg=seg, ring=ring, ring_on=ring_on, z=z, z_on=z_on, zh=zh, zh_on=zh_on, masked=masked)

def _bake_fast(scene, specs, objs, prefix, rects, heads, shaft_floor, reports, progress_every=50,
               rect_cache=False, user_rects=True, user_heads=True):
    import mathutils, time
    import numpy as np
    timer = _RectTimer()
    if rect_cache:
        idx = _SceneIndex(scene, prefix)
        rects = timer.memo('label', rects if user_rects else idx.label_rects)
        heads = timer.memo('head', heads if user_heads else idx.head_rects)
        if callable(shaft_floor):
            shaft_floor = timer.memo('floor', lambda f, cf, fn=shaft_floor: fn(f))
            _sf = shaft_floor; shaft_floor = lambda f: _sf(f, None)
        elif shaft_floor is None:
            _sf = timer.memo('floor', lambda f, cf: idx.shaft_floor())
            shaft_floor = lambda f: _sf(f, None)
        lm, hm = label_mask_culled, head_mask_culled
        print('[origin_grid rects] cache on: %d label, %d head, %d shaft candidates of %d scene objects (index %.2f s)'
              % (len(idx.labels), len(idx.heads), len(idx.shafts), idx.n_scene, idx.build_s), flush=True)
    else:
        rects = timer.wrap('label', rects); heads = timer.wrap('head', heads)
        if callable(shaft_floor):
            _sf = timer.wrap('floor', lambda f, cf, fn=shaft_floor: fn(f)); shaft_floor = lambda f: _sf(f, None)
        elif shaft_floor is None:
            _sf = timer.wrap('floor', lambda f, cf: scene_shaft_floor(scene, skip_prefix=prefix)); shaft_floor = lambda f: _sf(f, None)
        lm, hm = label_mask, head_mask
    fs, fe = scene.frame_start, scene.frame_end
    states = []                       # [f_first, f_last, arrays]; f_last grows while frames are held
    t_all = time.time()
    total = sum(max(0, b - a + 1) for a, b in (bake_frame_range(sp, fs, fe) for sp in specs))
    done = computed = 0
    for sp in specs:
        rep = dict(name=sp.name, appear=sp.appear, peak=sp.peak, leave=sp.leave, edge_on_min=90., masked=0, floor_min=1e9,
                   cap=getattr(sp, 'cap', 'frame'), role=getattr(sp, 'role', 'local'), fast=True)
        def _floor_at(f):
            return shaft_floor(f) if callable(shaft_floor) else (shaft_floor if shaft_floor is not None else scene_shaft_floor(scene, skip_prefix=prefix))
        event_floor = None
        if getattr(sp, 'cap', 'frame') == 'event':
            # identical to the default path (sampled over the declared hold, even past frame_end) so the cap matches
            h0 = min(max(sp.full_at, sp.appear), sp.leave); h1 = max(min(sp.exit0, sp.leave), h0)
            fl = []
            for f in sorted(set(list(range(h0, h1 + 1, 3)) + [h1])):
                scene.frame_set(f); fl.append(_floor_at(f))
            event_floor = min(fl) if fl else _floor_at(sp.appear)
            rep['event_floor'] = event_floor; rep['event_floor_frames'] = (h0, h1)
            rep['frames_floor_below_event'] = 0
        a0, a1 = bake_frame_range(sp, fs, fe)
        rep['bake_frames'] = (a0, a1); rep['frames_computed'] = 0; rep['frames_held'] = 0
        prev_sig = None; prev_masked = 0; cur = None
        for f in range(a0, a1 + 1):
            scene.frame_set(f)
            cf = _cam_frame(scene.camera, scene)
            origin, (ax, ay, az) = sp.at(f)
            origin = mathutils.Vector(origin); ax, ay, az = (mathutils.Vector(v).normalized() for v in (ax, ay, az))
            st = state(f, sp)
            floor = _floor_at(f)
            rep['floor_min'] = min(rep['floor_min'], floor)
            if event_floor is not None:
                if floor < event_floor - 1e-6: rep['frames_floor_below_event'] += 1
                floor = event_floor
            rr = rects(f, cf); hh = heads(f, cf)
            sig = (_freeze(cf), _freeze(origin), _freeze((ax, ay, az)), _freeze(st), float(floor), _freeze(rr), _freeze(hh))
            if cur is not None and sig == prev_sig and cur[1] == f - 1:
                cur[1] = f; rep['frames_held'] += 1; rep['masked'] += prev_masked
            else:
                t_fr = time.time(); arrs = _fast_frame(sp, f, st, origin, ax, ay, az, cf, floor, rr, hh, rep, lm, hm); timer.frame_s += time.time() - t_fr
                prev_masked = arrs.pop('masked'); rep['masked'] += prev_masked
                cur = [f, f, arrs]; states.append(cur); rep['frames_computed'] += 1; computed += 1
            prev_sig = sig; done += 1
            if progress_every and (done % progress_every == 0 or done == total):
                el = time.time() - t_all
                print('[origin_grid fast] %s f%d  %d/%d frames (%d computed, %d held)  %.0f s  %.2f s/computed frame'
                      % (prefix, f, done, total, computed, done - computed, el, el / max(computed, 1)), flush=True)
        reports.append(rep)
    t_keys = time.time()
    _bake_states(objs, states, fe, fs)
    if reports:
        reports[-1]['key_write_s'] = round(time.time() - t_keys, 2)
    el = time.time() - t_all
    print('[origin_grid fast] %s done: %d frames, %d computed, %.0f s (%.2f s/computed frame)'
          % (prefix, done, computed, el, el / max(computed, 1)), flush=True)
    print('[origin_grid rects] %s cache=%s: %s; projection+mask work in computed frames %.1f s (%.3f s/computed frame)'
          % (prefix, 'on' if rect_cache else 'off', timer.summary(), timer.frame_s, timer.frame_s / max(computed, 1)), flush=True)
    if reports: reports[-1]['rect_timing'] = timer.as_dict(computed)

# ---------------------------------------------------------------- rect cache (opt-in, K1 Dec 24, 2026)
class _RectTimer:
    """Seconds and call counts for label/head/floor work; memo() caches by frame number."""
    def __init__(self):
        self.t = {}; self.n = {}; self.hit = {}; self.frame_s = 0.
    def wrap(self, key, fn):
        import time
        def g(f, cf):
            t = time.time(); r = fn(f, cf); self.t[key] = self.t.get(key, 0.) + time.time() - t
            self.n[key] = self.n.get(key, 0) + 1; return r
        return g
    def memo(self, key, fn):
        cache = {}; inner = self.wrap(key, fn)
        def g(f, cf):
            if f in cache: self.hit[key] = self.hit.get(key, 0) + 1; return cache[f]
            r = cache[f] = inner(f, cf); return r
        return g
    def summary(self):
        return ', '.join('%s %.1f s / %d calls%s' % (k, self.t[k], self.n[k], (' (+%d cache hits)' % self.hit[k]) if self.hit.get(k) else '')
                         for k in sorted(self.t)) or 'no rect work'
    def as_dict(self, computed):
        return dict(seconds={k: round(v, 2) for k, v in self.t.items()}, calls=dict(self.n), cache_hits=dict(self.hit),
                    frame_work_s=round(self.frame_s, 2), computed=computed)

class _SceneIndex:
    """Candidate objects for the default label/head/shaft scans, filtered ONCE by name and type
    (in scene.objects order, grid objects excluded). Per-frame checks (hide_render, alpha, scale)
    stay in the scan, so results equal scene_label_rects / scene_head_rects / scene_shaft_floor."""
    def __init__(self, scene, prefix, label_patterns=None, head_patterns=None, shaft_patterns=None):
        import time
        t = time.time()
        lp, hp, sp_ = label_patterns or LABEL_PATTERNS, head_patterns or HEAD_PATTERNS, shaft_patterns or SHAFT_PATTERNS
        self.labels, self.heads, self.shafts = [], [], []
        n = 0
        for o in scene.objects:
            n += 1
            nm = o.name
            if nm.startswith(prefix): continue
            ty = o.type
            if ty in {'MESH', 'FONT', 'CURVE'} and any(p in nm for p in lp): self.labels.append(o)
            if ty == 'MESH' and any(p in nm for p in hp): self.heads.append(o)
            if ty == 'MESH' and any(p in nm for p in sp_): self.shafts.append(o)
        self.n_scene = n; self.build_s = time.time() - t
    def label_rects(self, f, cf):
        import mathutils
        rects = []
        for o in self.labels:
            if o.hide_render or o.color[3] < .06 or o.matrix_world.to_scale().length < 1e-9: continue
            pts = [_project(o.matrix_world @ mathutils.Vector(c), cf) for c in o.bound_box]
            pts = [p for p in pts if p]
            if not pts: continue
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            if max(xs) < 0 or min(xs) > cf[5] or max(ys) < 0 or min(ys) > cf[6]: continue
            rects.append((min(xs), min(ys), max(xs), max(ys)))
        return rects
    def head_rects(self, f, cf):
        import mathutils
        out = []
        for o in self.heads:
            if o.hide_render or o.color[3] < .05 or o.matrix_world.to_scale().length < 1e-9: continue
            pts = [_project(o.matrix_world @ mathutils.Vector(c), cf) for c in o.bound_box]
            pts = [p for p in pts if p]
            if not pts: continue
            xs, ys, zs = [p[0] for p in pts], [p[1] for p in pts], [p[2] for p in pts]
            out.append((min(xs), min(ys), max(xs), max(ys), max(zs)))
        return out
    def shaft_floor(self, default=.25):
        vals = []
        for o in self.shafts:
            if o.hide_render or o.color[3] < .05 or o.matrix_world.to_scale().length < 1e-9: continue
            vals.append(lum(o.color[:3]) * o.color[3])
        return min(vals) if vals else default

def indexed_rect_fns(scene, label_patterns=None, head_patterns=None, shaft_patterns=None, skip_prefix='Origin grid'):
    """(rects, heads, floor) callables with custom patterns, scanning a candidate list built once.
    Pass rects/heads to bake_objects(..., rect_cache=True) to get both the index and the per-frame memo."""
    idx = _SceneIndex(scene, skip_prefix, label_patterns, head_patterns, shaft_patterns)
    return idx.label_rects, idx.head_rects, (lambda f: idx.shaft_floor())

def _box_gap(a, b, rect, pad):
    """Pixel gap between the screen box of segment a-b and rect padded by pad (as the masks pad it);
    never more than _seg_rect_dist to the same padded rect, because every sample lies inside the box."""
    x0, y0, x1, y1 = rect[0] - pad, rect[1] - pad, rect[2] + pad, rect[3] + pad
    dx = max(x0 - max(a[0], b[0]), 0., min(a[0], b[0]) - x1)
    dy = max(y0 - max(a[1], b[1]), 0., min(a[1], b[1]) - y1)
    return sqrt(dx * dx + dy * dy)

def label_mask_culled(a, b, rects):
    """label_mask, skipping rects whose padded box gap is >= MASK_SOFT (ramp gives exactly 1 there)."""
    if not rects or a is None or b is None: return 1.
    near = [r for r in rects if _box_gap(a, b, r, MASK_PAD) < MASK_SOFT]
    if not near: return 1.
    return label_mask(a, b, near)

def head_mask_culled(a, b, heads):
    """head_mask, skipping heads whose padded box gap is >= HEAD_SOFT (ramp gives exactly 1 there)."""
    if not heads or a is None or b is None: return 1.
    near = [h for h in heads if _box_gap(a, b, h, HEAD_PAD) < HEAD_SOFT]
    if not near: return 1.
    return head_mask(a, b, near)

def _bake_states(objs, states, frame_end, frame_start):
    """Key every object from the held-run states: a run [f0..f1] becomes keys at f0 and f1 joined by a
    hold (cont), so _bake_rows never mistakes a held stretch for an absence."""
    import numpy as np
    if not states:
        for key, o in objs.items():
            if key[0] == 'lineparent': _bake_rows(o, [], frame_end, props=('location', 'rotation_quaternion', 'scale'))
            elif key[0] == 'line': _bake_rows(o, [], frame_end, props=('color',), tol=.25 / 255)
            else: _bake_rows(o, [], frame_end)
        return
    fr, tix, cont = [], [], []
    for t, (f0, f1, _) in enumerate(states):
        fr.append(f0); tix.append(t); cont.append(f1 > f0)
        if f1 > f0: fr.append(f1); tix.append(t); cont.append(False)
    fr = np.asarray(fr, dtype='f8'); tix = np.asarray(tix); cont = np.asarray(cont, dtype=bool)
    LP = np.stack([s[2]['lp'] for s in states]); SEG = np.stack([s[2]['seg'] for s in states])
    RING = np.stack([s[2]['ring'] for s in states]); RON = np.stack([s[2]['ring_on'] for s in states])
    Z = np.stack([s[2]['z'] for s in states]); ZON = np.stack([s[2]['z_on'] for s in states])
    ZH = np.stack([s[2]['zh'] for s in states]); ZHON = np.stack([s[2]['zh_on'] for s in states])
    seg_const = np.array([0., 0., 0., 1., 0., 0., 0., 1., 1., 1.])
    def rows14(vals, mask=None):
        r = np.column_stack([fr, vals])
        if mask is None: return r, cont
        keep = mask[tix]
        return r[keep], cont[keep]
    zk = {key: i for i, key in enumerate(_z_keys())}
    for li, (lid, along, off, k, n, principal) in enumerate(LINES):
        r, c = rows14(LP[tix, li, :])
        _bake_rows(objs[('lineparent', lid)], r, frame_end, props=('location', 'rotation_quaternion', 'scale'), cont=c, frame_start=frame_start)
        for i in range(SEGMENTS):
            v = SEG[tix, li * SEGMENTS + i, :].astype('f8')
            r = np.column_stack([fr, np.broadcast_to(seg_const, (len(fr), 10)), v])
            _bake_rows(objs[('line', lid, i)], r, frame_end, props=('color',), tol=.25 / 255, cont=cont, frame_start=frame_start)
    for i in range(RING_PIECES):
        r, c = rows14(RING[tix, i, :], RON[:, i])
        _bake_rows(objs[('ring', i)], r, frame_end, cont=c, frame_start=frame_start)
    for key, zi in zk.items():
        r, c = rows14(Z[tix, zi, :], ZON[:, zi])
        _bake_rows(objs[('z',) + key], r, frame_end, cont=c, frame_start=frame_start)
    r, c = rows14(ZH[tix, 0, :], ZHON[:, 0])
    _bake_rows(objs[('zhead',)], r, frame_end, cont=c, frame_start=frame_start)

def _simplify(x, y, tol):
    """Keep-mask for linear keys: drop a key when linear interpolation between kept neighbours stays
    within tol of every original sample (iterative Douglas-Peucker on the curve)."""
    import numpy as np
    n = len(x); keep = np.zeros(n, dtype=bool); keep[0] = keep[-1] = True
    stack = [(0, n - 1)]
    while stack:
        a, b = stack.pop()
        if b - a < 2: continue
        t = (x[a + 1:b] - x[a]) / (x[b] - x[a])
        err = np.abs(y[a + 1:b] - (y[a] + t * (y[b] - y[a])))
        k = int(np.argmax(err))
        if err[k] > tol:
            m = a + 1 + k; keep[m] = True; stack += [(a, m), (m, b)]
    return keep

def _bake_rows(o, rows, frame_end, props=('location', 'rotation_quaternion', 'scale', 'color'), tol=0.,
               cont=None, frame_start=1):
    """Write rows (f, loc3, quat4, scale3, rgb3, alpha) as linear keys, zero outside the event(s).

    cont (fast path only): bool per row, True when row i and row i+1 are the first and last frame of
    one held run, so the frame gap between them is a HOLD, not an absence (no zero key is inserted)."""
    import numpy as np
    o.animation_data_clear()
    if rows is None or not len(rows):
        o.color = (0, 0, 0, 0); o.scale = (1e-9, 1e-9, 1e-9); return
    arr = np.asarray(rows, dtype='f8')
    order = np.argsort(arr[:, 0], kind='stable')
    arr = arr[order]
    held = np.zeros(len(arr), dtype=bool) if cont is None else np.asarray(cont, dtype=bool)[order]
    extra = []
    def zero(row, fr):
        x = row.copy(); x[0] = fr; x[8:11] = 1e-9; x[14] = 0; extra.append(x)
    if arr[0, 0] > frame_start: zero(arr[0], arr[0, 0] - 1)
    jumps = np.where((np.diff(arr[:, 0]) > 1) & ~held[:-1])[0]
    for i in jumps:
        zero(arr[i], arr[i, 0] + 1)
        if arr[i + 1, 0] > arr[i, 0] + 2: zero(arr[i + 1], arr[i + 1, 0] - 1)
    if arr[-1, 0] < frame_end: zero(arr[-1], arr[-1, 0] + 1)
    if extra:
        arr = np.vstack([arr, extra]); arr = arr[np.argsort(arr[:, 0], kind='stable')]
    # quaternion sign continuity
    for i in range(1, len(arr)):
        if np.dot(arr[i, 4:8], arr[i - 1, 4:8]) < 0: arr[i, 4:8] *= -1
    ad = o.animation_data_create()
    import bpy
    act = bpy.data.actions.new(o.name); ad.action = act
    if 'location' in props: o.location = arr[0, 1:4]
    if 'rotation_quaternion' in props: o.rotation_quaternion = arr[0, 4:8]
    if 'scale' in props: o.scale = arr[0, 8:11]
    if 'color' in props: o.color = tuple(arr[0, 11:15])
    for prop, j, count in (('location', 1, 3), ('rotation_quaternion', 4, 4), ('scale', 8, 3), ('color', 11, 4)):
        if prop not in props: continue
        for i in range(count):
            col = arr[:, j + i]
            if np.ptp(col) < 1e-12: 
                continue
            keep = np.ones(len(col), dtype=bool)
            if len(col) > 2:
                same = np.abs(np.diff(col)) < 1e-12
                keep[1:-1] = ~(same[1:] & same[:-1])
                if tol > 0:
                    keep = _simplify(arr[:, 0], col, tol)
            fc = act.fcurves.new(prop, index=i, action_group=prop)
            pts = fc.keyframe_points; sel = np.column_stack([arr[keep, 0], col[keep]])
            pts.add(len(sel)); pts.foreach_set('co', sel.astype('f4').ravel())
            pts.foreach_set('interpolation', np.ones(len(sel), dtype=np.int32))   # LINEAR
            fc.update()


# ---------------------------------------------------------------- adapter 2: per-frame stage draw (Units 5-6 authoring)
def stage_register(s, prefix='Origin grid'):
    """Register the grid meshes with a stage module (call once after importing stage)."""
    for lid, along, off, k, n, principal in LINES:
        for i in range(SEGMENTS):
            key = '%s | line %s | seg %d' % (prefix, lid, i)
            if key not in s.forms: s.mesh(key, *segment_mesh_data(along, off, i, principal))
    if prefix + ' | rod' not in s.forms: s.mesh(prefix + ' | rod', *rod_mesh_data())

def stage_draw(f, sp, s, rects=None, shaft_floor=.25, prefix='Origin grid', heads=None):
    """Draw the grid for frame f through stage.put (stage-local coordinates, stage decomposes).

    s is the stage module, after s.camera(...) for this frame (s.C, s.B, s.F, s.project are live).
    rects: [(x0,y0,x1,y1)] label rects for this frame (from s.rects: x,y centre, w,h).
    heads: [(x0,y0,x1,y1,depth)] arrowhead boxes for this frame (see scene_head_rects).
    s.project must return (x, y, depth) for the head mask; a 2-tuple project skips it.
    """
    st = state(f, sp)
    if st is None: return
    origin, (ax, ay, az) = sp.at(f)
    px = max(s.depth(origin), 1e-6) / s.F
    proj = lambda p: s.project(p)
    hm = (lambda a, b: head_mask(a, b, heads)) if heads else (lambda a, b: 1.)
    L = sp.L
    for lid, along, off, k, n, principal in LINES:
        ln = st['lines'][lid]
        d, side = (ax, ay) if along == 'x' else (ay, ax)
        q = _rot_x_to(d, az)
        base = origin + side * (off * L)
        half = (PRINCIPAL_HALF_PX if principal else LINE_HALF_PX) * px * ln['gauge']
        a = capped(ln['rgb'], ln['alpha'], CAP_PRINCIPAL if principal else CAP_LINE, shaft_floor)
        g = ln['grow']
        if g <= 0: continue
        ms = []
        for i, (lo, hi) in enumerate(segment_bounds(along, off)):
            pa, pb = proj(base + d * (lo * L * g)), proj(base + d * (hi * L * g))
            ms.append(label_mask(pa, pb, rects) * hm(pa, pb))
        ms = soft_masks(ms, [(a + b) / 2 for a, b in segment_bounds(along, off)])
        for i in range(SEGMENTS):
            s.put('%s | line %s | seg %d' % (prefix, lid, i), '%s | line %s | seg %d' % (prefix, lid, i),
                  base, q, (L * g, half, half), ln['rgb'], a * ms[i] * seg_fade(along, off, i), .04, True)
    rg = st['ring']
    if rg and rg['radius'] > 0:
        R = rg['radius'] * L
        for i in range(RING_PIECES):
            t0, t1 = 2 * pi * i / RING_PIECES, 2 * pi * (i + 1) / RING_PIECES
            p0 = origin + (ax * cos(t0) + ay * sin(t0)) * R
            p1 = origin + (ax * cos(t1) + ay * sin(t1)) * R
            half = RING_HALF_PX * px * rg['thick']
            q0, q1 = proj(p0), proj(p1)
            a = capped(rg['rgb'], rg['alpha'], CAP_RING, shaft_floor) * label_mask(q0, q1, rects) * hm(q0, q1)
            s.put('%s | ring | %02d' % (prefix, i), prefix + ' | rod', p0, _rot_x_to(p1 - p0, az),
                  ((p1 - p0).length * 1.02, half, half), rg['rgb'], a, .07, True)
    zz = st['z']
    if zz:
        half = ZAXIS_HALF_PX * px
        for sign, j, lo, hi, w in z_dashes(zz['grow']):
            if hi <= lo: continue
            p0 = origin + az * (sign * lo * L)
            a = capped(zz['rgb'], zz['alpha'] * w, CAP_Z, shaft_floor)
            s.put('%s | Z %s | %02d' % (prefix, '+' if sign > 0 else '-', j), prefix + ' | rod', p0, _rot_x_to(az * sign, ax),
                  ((hi - lo) * L, half, half), zz['rgb'], a, .07, True)

def stage_rects(s, f):
    """Label rects for frame f from stage's s.rects list (f, name, cx, cy, w, h, a)."""
    return [(x - w / 2, y - h / 2, x + w / 2, y + h / 2) for (ff, n, x, y, w, h, a) in s.rects if ff == f]
