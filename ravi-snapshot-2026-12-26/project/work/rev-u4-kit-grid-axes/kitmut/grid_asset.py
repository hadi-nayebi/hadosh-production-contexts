"""One stored, linked origin-grid asset (Hadi, Dec 24, 2026 23:06; storage method: origin-grid/stability/GRID-METHOD.md;
look restored per origin-grid/stability/REV-KIT-GRID.md, job RD-KIT-GRID, Dec 25 2026).

  "create one object with all its grid line and axes as one object that you can carry and define it in
   multiple different location ... only adjusting what needs to be adjusted like its absolute location or its
   absolute relative size"

LIBRARY  kit/assets/grid.blend (built once by `build_library()`; edit here, rebuild, never edit grids in a unit)
  collection `GridAsset`   ONE mesh `GridAsset | lines`: the 36 lines + 2 principal axes as EDGE polylines
                           (unit size L = 1, hub at 0, world axes). Point attributes:
                             fade      brightness x soft oval fade (env base alpha is per occurrence)
                             principal 1 on the two principal axes, else 0
                             col, col_build  rest / build colour (linear)
                             reveal    0..1 open-clock value at which this point appears (centre-out build,
                                       per-line ease and stagger of the Unit 4 source, origin_grid.state)
                             wtarget, taper  target on-screen width px (1.5 line / 2.6 principal) and the
                                       source width taper fall**1.48
  collection `GridRing`    the pulse ring (own instance per occurrence; its radius animates)
  collection `GridZ_spindle` workshop Z axis: brass rod + cone (origin-grid RESEARCH.md sec.1: r .009,
                           length 2.38 at L 1.29)
  node group `GridAsset | screen width`  Geometry Nodes: Collection Info -> Realize -> Mesh to Curve ->
                           radius = 0.5 * max(floor_px, wtarget*taper) * depth / focal_px / own scale ->
                           Curve to Mesh (6-sided circle) -> material. Depth from the camera object
                           (Object Info, Relative), focal_px = lens/sensor*res_x (lens follows the camera by
                           driver). Same camera-data method as FA-J32 dashes and Blender 4.3's official
                           replacement for screen-space thickness (4.3 release notes, Grease Pencil).
  node group `SZ Screen Dash`  FA-J32's dashed-line group (computer-space Z ruler variant), stored here so
                           every unit links one copy (origin-grid/stability/dashes/gn_screen_dash.py).
  materials `GridAsset | emission`, `GridRing | emission`, `GridZ | brass`, `GridZ | ruler`.

IN A UNIT (one apply session): `link_asset()` links (never appends). Per occurrence `place()` makes
  `Origin grid | <name>`: one object on its Hub (identity parent inverse, no rotation, constant scale = size)
  carrying the screen-width modifier. Per occurrence only: size, `grid_alpha` (2 eased keys in, 2 out) and
  `grid_reveal` (open clock, 2 keys). Z axis per environment: workshop -> one `GridZ_spindle` collection
  instance; computer -> two FA-J32 dash objects (+Z / -Z) from the Hub to end empties whose height and the
  dash radius are DRIVEN (no keys). Ring per pulse as before. `color[3]` of every grid object is a driver
  reading its occurrence's `grid_alpha` (ONE keyed source; the gate's colour-alpha reader still sees it).
  Shaders read the values with the Attribute node, type Instancer (falls back to Object when the object is not
  instanced; Blender manual, Attribute node).
LAYERING `setup_layers()` writes the professional recipe: view layer `grid+background` (set + grids, Env pass)
  under view layer `foreground` (grids excluded, set as holdout), Film Transparent, Alpha Over in the
  compositor (Blender manual: View Layers, Passes > Environment, Alpha Over). Render cost: speed test.

Pure-Python mirrors (`Occurrence.*`, `reveal_value`, `reveal_visible`, `width_px`, `radius_local`, `z_end`,
`interp_ease`) evaluate the same keys, attributes and formulas, so fixes are proven without Blender.
"""
from math import sqrt, pi, cos, sin, ceil
import os, sys
KIT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, KIT)
import origin_grid as og

LIB_PATH = os.path.join(KIT, 'assets', 'grid.blend')
DASH_DIR = os.path.join(os.path.dirname(KIT), 'origin-grid', 'stability', 'dashes')
PREFIX = 'Origin grid'
COLL_GRID, COLL_RING, COLL_SPINDLE = 'GridAsset', 'GridRing', 'GridZ_spindle'
MESH_GRID, MESH_RING, MESH_SPINDLE = 'GridAsset | lines', 'GridRing | ring', 'GridZ | spindle'
MAT, MAT_RING, MAT_BRASS, MAT_RULER = 'GridAsset | emission', 'GridRing | emission', 'GridZ | brass', 'GridZ | ruler'
GN_WIDTH, GN_DASH = 'GridAsset | screen width', 'SZ Screen Dash'
MOD_WIDTH = 'Grid screen width'
DS = .02                        # sampling step along a line (normalised units): fade / reveal resolution
LINE_PX, PRINCIPAL_PX = 2 * og.LINE_HALF_PX, 2 * og.PRINCIPAL_HALF_PX      # 1.5 / 2.6 px full width
FLOOR_PX = 1.5                  # Hadi Dec 24 23:02: solid lines never below ~1.5 px
ZAXIS_HALF_PX = og.ZAXIS_HALF_PX
RULER_DASH_PX, RULER_GAP_PX = 20., 16.      # Z ruler dash/gap, constant on screen (FA-J32 method)
NEAR = .01
RING_IN = .80
# open clock = origin_grid.state line build. principal: eased A+1 -> A+39; line k: eased A+lag+1 -> A+lag+GROW
PRINCIPAL_GROW = 39
REVEAL_T = max(round(abs(l[2]) * og.LAG_PER_L) for l in og.LINES if not l[5]) + og.GROW   # frames to fully open
REVEAL_SOFT = 1.5 / REVEAL_T    # 1.5-frame soft front (anti-aliased line tip, no pop)
Z_GROW = 30                     # Z axis grows with the first lines (origin_grid.state: A -> A+30)
COLOUR_RAMP = (30. / REVEAL_T, 1.)          # build colour -> rest colour (source A+30 .. A+60)
SPINDLE_R, SPINDLE_LEN = .009 / og.U4_L, 2.38 / og.U4_L
CONE_LEN, CONE_R = 3 * 3.2 * .009 / og.U4_L, 2.6 * .009 / og.U4_L
ALPHA_IN = 6                    # grid_alpha rise (frames); the build itself is the reveal, as in the source
DEFAULT_EXIT = 24
ENVS = ('computer', 'workshop')


def _lin(h):
    return tuple(og.srgb_to_linear(h))


def inv_ease(y):
    """Inverse of og.ease (smoothstep) on [0, 1] (bisection; monotone)."""
    y = min(1., max(0., y)); lo, hi = 0., 1.
    for _ in range(50):
        mid = (lo + hi) / 2
        if og.ease(mid) < y: lo = mid
        else: hi = mid
    return (lo + hi) / 2


def reveal_value(along, off, s, principal):
    """Open-clock value (0..1, x REVEAL_T frames after appear) at which point s of a line appears.
    Mirrors origin_grid.state: grow eased from A+lag+1 to A+lag+GROW; a point at |s| is drawn once
    grow >= |s| / half_extent (each line grows from its centre; outer lines later by lag)."""
    he = og.half_extent(along, off)
    frac = abs(s) / he if he > 0 else 1.
    if principal:
        f = 1 + (PRINCIPAL_GROW - 1) * inv_ease(frac)
    else:
        lag = round(abs(off) * og.LAG_PER_L)
        f = lag + 1 + (og.GROW - 1) * inv_ease(frac)
    return min(1., f / REVEAL_T)


def reveal_visible(grid_reveal, reveal, soft=REVEAL_SOFT):
    """Shader mask (Map Range, clamped): 1 once the clock passed the point, soft front below it."""
    return min(1., max(0., (grid_reveal - reveal + soft) / soft))


def width_px(wtarget, taper, floor=FLOOR_PX):
    """Full on-screen width a grid line is drawn at (GN group): constant on screen, never under the floor."""
    return max(floor, wtarget * taper)


def focal_px(lens=35., sensor=36., res_x=1280.):
    return lens / sensor * res_x


def radius_local(wtarget, taper, depth, focal, scale, floor=FLOOR_PX):
    """Curve radius the GN group writes, in the occurrence object's local units."""
    return .5 * width_px(wtarget, taper, floor) * max(depth, NEAR) / focal / scale


def z_end(grid_reveal, sign, size):
    """Height of a Z-ruler end empty (driver mirror): grows with the first lines over Z_GROW frames."""
    length = og.Z_POS_LEN if sign > 0 else og.Z_NEG_LEN
    k = min(1., max(0., grid_reveal * REVEAL_T / Z_GROW))
    return sign * length * size * k


# ------------------------------------------------------------------ geometry (pure python)
def build_mesh_data():
    """ONE mesh of edge polylines with per-point attributes. Unit size, hub at origin, world axes. No Z axis
    (it is a separate stored variant per environment)."""
    V, E = [], []
    A = dict(fade=[], principal=[], col=[], col_build=[], reveal=[], wtarget=[], taper=[])
    for lid, along, off, k, n, principal in og.LINES:
        he = og.half_extent(along, off)
        m = max(2, int(ceil(2 * he / DS)))
        base = len(V)
        for i in range(m + 1):
            s = -he + 2 * he * i / m
            V.append((s, off, 0.) if along == 'x' else (off, s, 0.))
            bright = 1. if principal else (.85 - .66 * (k / n) ** 1.25) / .85
            A['fade'].append(bright * og.fade_of_rho(og._rho(along, off, s)))
            A['principal'].append(1. if principal else 0.)
            A['col'].append(_lin(og.C_P_REST if principal else og.C_REST))
            A['col_build'].append(_lin(og.C_P_BUILD if principal else og.C_BUILD))
            A['reveal'].append(reveal_value(along, off, s, principal))
            A['wtarget'].append(PRINCIPAL_PX if principal else LINE_PX)
            A['taper'].append(og.taper(along, off, s))
        E.extend((base + i, base + i + 1) for i in range(m))
    return dict(verts=V, edges=E, **A)


def ring_mesh_data():
    v, f, N = [], [], 64
    for j in range(N):
        a = 2 * pi * j / N
        v += [(cos(a), sin(a), 0.), (RING_IN * cos(a), RING_IN * sin(a), 0.)]
    for j in range(N):
        a, b = 2 * j, 2 * ((j + 1) % N)
        f.append((a, b, b + 1, a + 1))
    return dict(verts=v, faces=f)


def spindle_mesh_data(sides=16):
    """Brass rod along +Z from the hub with a cone head (RESEARCH.md sec.1), unit size L = 1."""
    v, f = [], []
    rod_top = SPINDLE_LEN - CONE_LEN
    for z in (0., rod_top):
        for j in range(sides):
            a = 2 * pi * j / sides
            v.append((SPINDLE_R * cos(a), SPINDLE_R * sin(a), z))
    for j in range(sides):
        a, b = j, (j + 1) % sides
        f.append((a, b, b + sides, a + sides))
    f.append(tuple(reversed(range(sides))))
    c0 = len(v)
    for j in range(sides):
        a = 2 * pi * j / sides
        v.append((CONE_R * cos(a), CONE_R * sin(a), rod_top))
    v.append((0., 0., SPINDLE_LEN))
    tip = len(v) - 1
    for j in range(sides):
        f.append((c0 + j, c0 + (j + 1) % sides, tip))
    f.append(tuple(reversed(range(c0, c0 + sides))))
    return dict(verts=v, faces=f)


# ------------------------------------------------------------------ keys (pure python, Blender-exact)
def bezier_segment(p0, p1, p2, p3, t):
    return ((1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t * t * p2 + t ** 3 * p3)


def interp_ease(keys, f):
    """Blender evaluation of BEZIER keys whose handles are flat and at 1/3 of each neighbouring gap:
    x(t) is then linear in t and y(t) = smoothstep -> exactly og.ease per segment. Constant extrapolation."""
    if f <= keys[0][0]: return keys[0][1]
    if f >= keys[-1][0]: return keys[-1][1]
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if a <= f <= b:
            return va if b == a else va + (vb - va) * og.ease((f - a) / (b - a))
    return keys[-1][1]


def interp_linear(keys, f):
    if f <= keys[0][0]: return keys[0][1]
    if f >= keys[-1][0]: return keys[-1][1]
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if a <= f <= b:
            return va if b == a else va + (vb - va) * (f - a) / (b - a)
    return keys[-1][1]


def _clean(keys):
    out = []
    for f, v in sorted(keys):
        if out and abs(out[-1][0] - f) < 1e-9: out[-1] = (f, v)
        else: out.append((f, v))
    return out


# ---- AXES window (U4-KIT-GRID-AXES, Dec 26 2026; Unit 4 decision NE-1) ----
# An occurrence may give its two principal ('Major axis') lines their own lifetime, separate from the other grid lines:
#   axes = {"leave": <frame the axis lines are gone>, "exit": "shrink", "exit_len": <frames, default 14>, "reason": str}
# Built as a SECOND object on the same hub from the SAME linked master (mesh, GN width group, material): one master
# grid asset; only per-object properties differ (grid object grid_base_principal 0; axes object grid_base_line 0).
# The axes build exactly as the grid does (same open clock) and leave by SHRINK: their open clock runs backwards,
# so each axis retracts into the hub along the same per-point ease it grew with (the mirror of its entrance).
# No library change; absent axes -> one object, keys and properties exactly as before.
AXES_EXITS = ('shrink',)
AXES_KEYS = ('leave', 'exit', 'exit_len', 'reason')
AXES_SHRINK_LEN = 14             # motion.U1_SHRINK_FRAMES (Unit 1 FINAL shrink), the kit exit-shrink family
PRINCIPAL_FULL = PRINCIPAL_GROW / REVEAL_T + REVEAL_SOFT   # open clock at which every principal point is fully drawn


def _axes_window(name, appear, full, axes):
    assert isinstance(axes, dict), (name, 'axes must be an object {leave, exit, exit_len, reason}', axes)
    bad = sorted(set(axes) - set(AXES_KEYS))
    assert not bad, (name, 'unknown axes keys', bad, 'allowed', AXES_KEYS)
    lv, ex, n, why = axes.get('leave'), axes.get('exit', 'shrink'), axes.get('exit_len', AXES_SHRINK_LEN), axes.get('reason')
    assert isinstance(lv, int) and not isinstance(lv, bool), (name, 'axes.leave must be an int frame', lv)
    assert ex in AXES_EXITS, (name, 'axes.exit must be one of', AXES_EXITS, ex)
    assert isinstance(n, int) and not isinstance(n, bool) and n >= 2, (name, 'axes.exit_len must be an int >= 2', n)
    assert isinstance(why, str) and len(why.strip()) >= 8, (name, 'axes.reason: every exit needs its own reason')
    assert lv - n >= full, (name, 'axes exit starts before the axes have finished building', lv - n, full)
    return dict(leave=lv, exit=ex, exit_len=n, clock0=lv - n, reason=why)


class Occurrence:
    """One grid event on one Hub. size = grid scale (median arrow length L, world units); level = calm cap
    (constant for the whole event); env picks base alphas and the Z-axis variant. No rotation input: axes
    are the world axes, always. The grid stays full size and fixed in world space for the whole event."""

    def __init__(self, name, hub, hub_point, size, appear, leave, open_len=REVEAL_T, exit_len=DEFAULT_EXIT,
                 pulses=(), pulse_len=og.DEFAULT_PULSE_LEN, peak_after=og.DEFAULT_PEAK_AFTER_WORD, level=1.,
                 env='computer', z_axis=True, reason='', axes=None):
        assert env in ENVS, (name, 'env must be one of', ENVS)
        assert leave > appear, (name, 'leave must be after appear')
        assert open_len + exit_len <= leave - appear, (name, 'open + exit longer than the event')
        self.name, self.hub, self.hub_point = name, hub, tuple(float(c) for c in hub_point)
        self.size, self.appear, self.leave = float(size), int(appear), int(leave)
        self.open_len, self.exit_len, self.level, self.reason = int(open_len), int(exit_len), float(level), reason
        self.env, self.z_axis = env, bool(z_axis)
        self.pulses = [dict(ring0=int(w) + peak_after - 5, ring1=int(w) + peak_after - 5 + pulse_len) for w in pulses]
        for p in self.pulses:
            assert appear <= p['ring0'] and p['ring1'] <= leave, (name, 'pulse outside the event', p)
        self.axes = None if axes is None else _axes_window(name, self.appear, self.full, axes)

    @property
    def full(self): return self.appear + self.open_len

    @property
    def exit0(self): return self.leave - self.exit_len

    def window(self): return (self.full, self.exit0)

    def alpha_keys(self):
        """grid_alpha, BEZIER eased: 2 keys in (short rise; the build itself is the reveal), 2 keys out
        (alpha dissolve, no scale snap)."""
        A, X, L = self.appear, self.leave, self.level
        return _clean([(A, 0.), (A + min(ALPHA_IN, self.open_len), L), (self.exit0, L), (X, 0.)])

    def reveal_keys(self):
        """grid_reveal open clock, 2 LINEAR keys: 0 at appear -> 1 at appear + open_len. Linear on purpose: it is
        a clock; each line's ease and stagger live in the per-point `reveal` attribute, so the open matches the
        Unit 4 source frame for frame when open_len == REVEAL_T."""
        return [(self.appear, 0.), (self.full, 1.)]

    def ring_keys(self):
        """(scale keys in world units, grid_alpha keys) for the ring instance (pulse look unchanged)."""
        rk, ak = [(self.appear - 1, 0.)], [(self.appear - 1, 0.)]
        for p in self.pulses:
            S, T = p['ring0'], p['ring1']
            rk += [(S - 1, 0.), (S, 0.), (S + 5, .089 / og.U4_L * self.size), (T - 10, 1.75 / og.U4_L * self.size),
                   (T, 2.05 / og.U4_L * self.size), (T + 1, 0.)]
            ak += [(S - 1, 0.), (S, self.level), (T - 10, self.level), (T, 0.)]
        return _clean(rk), _clean(ak)

    def base_alpha(self):
        b = og.BASE_ALPHA[self.env]
        return b['line'], b['principal'], b['z']

    def transform_at(self, f):
        return self.hub_point, ((1., 0., 0.), (0., 1., 0.), (0., 0., 1.)), self.size

    def alpha_at(self, f):
        return interp_ease(self.alpha_keys(), f)

    def reveal_at(self, f):
        return interp_linear(self.reveal_keys(), f)

    def point_alpha(self, f, fade, principal, reveal):
        """Final shader alpha of one grid point at frame f (pure mirror of `GridAsset | emission`) on the GRID
        object. With an axes window the grid object carries grid_base_principal 0 (its principal lines are drawn by
        the axes object instead); without one this is exactly the pre-AXES formula."""
        bl, bp, _ = self.base_alpha()
        if self.axes is not None: bp = 0.
        base = bl + (bp - bl) * principal
        return min(1., fade * base * self.alpha_at(f) * reveal_visible(self.reveal_at(f), reveal))

    # ---- axes window (U4-KIT-GRID-AXES, Dec 26 2026): the two principal lines on their own lifetime
    def axes_alpha_keys(self):
        """grid_alpha of the axes object, BEZIER eased: same rise as the grid; held at level until one frame
        before the axes leave; 0 at leave (the lines have retracted into the hub by then)."""
        a = self.axes; A, L = self.appear, self.level
        return _clean([(A, 0.), (A + min(ALPHA_IN, self.open_len), L), (a['leave'] - 1, L), (a['leave'], 0.)])

    def axes_reveal_keys(self):
        """grid_reveal of the axes object, LINEAR: the same open clock as the grid (identical centre-out build),
        held at 1, then run backwards to 0 so the principal lines retract into the hub -- the mirror of their build
        (per-point ease from the `reveal` attribute) -- reaching the hub exactly at leave."""
        a = self.axes; c0 = a['clock0']
        keys = [(self.appear, 0.), (self.full, 1.)]
        if c0 - 1 > self.full: keys.append((c0 - 1, 1.))
        # 1 -> PRINCIPAL_FULL in one frame changes nothing drawn (every principal point is fully shown at both);
        # from there the clock runs back to 0 over exit_len, so the shrink uses its whole length.
        return _clean(keys + [(c0, min(1., PRINCIPAL_FULL)), (a['leave'], 0.)])

    def axes_alpha_at(self, f):
        return interp_ease(self.axes_alpha_keys(), f)

    def axes_reveal_at(self, f):
        return interp_linear(self.axes_reveal_keys(), f)

    def axes_point_alpha(self, f, fade, principal, reveal):
        """Shader alpha of one point on the AXES object (grid_base_line 0: only principal points draw)."""
        if self.axes is None: return 0.
        _, bp, _ = self.base_alpha()
        base = bp * principal
        return min(1., fade * base * self.axes_alpha_at(f) * reveal_visible(self.axes_reveal_at(f), reveal))

    def drawn_alpha(self, f, fade, principal, reveal):
        """What the viewer sees at one grid point: the grid object's alpha, or (principal points with an axes
        window) the axes object's. principal is exactly 0 or 1 per point, so exactly one object draws a point."""
        if self.axes is not None and principal >= .5:
            return self.axes_point_alpha(f, fade, principal, reveal)
        return self.point_alpha(f, fade, principal, reveal)

    def width_report(self, depth_at, focal, frames, data=None, floor=FLOOR_PX, step=25):
        """(frame, point, px) wherever the drawn width would be under the floor (expected: none, by construction)."""
        d = data or build_mesh_data()
        bad = []
        for f in frames:
            if not (self.appear <= f <= self.leave): continue
            dep = depth_at(f)
            for i in range(0, len(d['verts']), step):
                r = radius_local(d['wtarget'][i], d['taper'][i], dep, focal, self.size, floor)
                px = 2 * r * self.size * focal / max(dep, NEAR)
                if px < floor - 1e-9: bad.append((f, i, px))
        return bad


def from_spec(sp, hub, hub_point, level=1., reason=''):
    """origin_grid.Spec -> Occurrence. Refuses camera-derived/moving origins or axes, non-world axes and an origin
    off its hub: those are the defects being fixed, never carried over."""
    import film_frame as ff
    assert not callable(sp.origin) and not callable(sp.axes), (sp.name, 'camera-derived/moving origin or axes')
    ax = [tuple(float(c) for c in a) for a in sp.axes]
    assert ff.basis_ok(*ax), (sp.name, 'axes are not the film frame', ax)
    d = sqrt(sum((float(a) - float(b)) ** 2 for a, b in zip(sp.origin, hub_point)))
    assert d <= ff.TOL_POS, (sp.name, 'spec origin is not on the hub', d)
    words = [p['word'] for p in sp.pulses]
    ex = sp.exit_thin + sp.exit_retract
    return Occurrence(sp.name, hub, hub_point, sp.L, sp.appear, sp.leave,
                      open_len=min(REVEAL_T, sp.leave - sp.appear - ex), exit_len=ex, pulses=words,
                      pulse_len=(sp.pulses[0]['ring1'] - sp.pulses[0]['ring0']) if sp.pulses else og.DEFAULT_PULSE_LEN,
                      peak_after=(sp.pulses[0]['peak'] - sp.pulses[0]['word']) if sp.pulses else og.DEFAULT_PEAK_AFTER_WORD,
                      level=level, env=sp.env, z_axis=bool(sp.z_axis), reason=reason)


def check_occurrences(occs, hub_points, frames, tol=1e-9):
    """Pure proof: every frame origin == hub, axes == world, scale == size (never animated);
    alpha constant through the hold; reveal complete through the hold."""
    out = []
    for o in occs:
        hp = hub_points[o.hub]
        for f in frames:
            org, axes, s = o.transform_at(f)
            d = sqrt(sum((a - b) ** 2 for a, b in zip(org, hp)))
            if d > tol: out.append((o.name, f, 'origin-off-hub', d))
            if axes != ((1., 0., 0.), (0., 1., 0.), (0., 0., 1.)): out.append((o.name, f, 'axes-not-world'))
            if abs(s - o.size) > tol: out.append((o.name, f, 'scale-not-constant'))
        a0, b0 = o.window()
        if len({round(o.alpha_at(f), 12) for f in range(a0, b0 + 1)}) != 1: out.append((o.name, 'alpha-varies-in-hold'))
        if any(o.reveal_at(f) < 1. for f in range(a0, b0 + 1)): out.append((o.name, 'reveal-incomplete-in-hold'))
        if o.axes is not None:   # AXES window: axis lines full and steady from full build to the shrink start
            c0 = o.axes['clock0']
            if len({round(o.axes_alpha_at(f), 12) for f in range(o.full, c0 + 1)}) != 1:
                out.append((o.name, 'axes-alpha-varies-in-hold'))
            if any(o.axes_reveal_at(f) < PRINCIPAL_FULL - 1e-12 for f in range(o.full, c0 + 1)):
                out.append((o.name, 'axes-reveal-incomplete-in-hold'))
    return out


# ------------------------------------------------------------------ Blender: library build (once)
def _nodes(mat):
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    return nt, nt.nodes.new, nt.links.new


def _attr(new, name, typ):
    a = new('ShaderNodeAttribute'); a.attribute_type = typ; a.attribute_name = name
    return a


def _math(new, link, op, a, b=None, clamp=False):
    m = new('ShaderNodeMath'); m.operation = op; m.use_clamp = clamp
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): m.inputs[i].default_value = v
        else: link(v, m.inputs[i])
    return m.outputs[0]


def _maprange(new, link, value, fmin, fmax, smooth=False):
    m = new('ShaderNodeMapRange'); m.clamp = True
    if smooth: m.interpolation_type = 'SMOOTHSTEP'
    link(value, m.inputs['Value'])
    m.inputs['From Min'].default_value, m.inputs['From Max'].default_value = fmin, fmax
    m.inputs['To Min'].default_value, m.inputs['To Max'].default_value = 0., 1.
    return m.outputs['Result']


def _finish(new, link, colour, alpha, mat, front=True):
    if front:   # front faces only: a tube's far side never adds light (Geometry > Backfacing), kept from KIT-GRID
        geo = new('ShaderNodeNewGeometry')
        alpha = _math(new, link, 'MULTIPLY', alpha, _math(new, link, 'SUBTRACT', 1., geo.outputs['Backfacing']), True)
    em = new('ShaderNodeEmission'); tr = new('ShaderNodeBsdfTransparent'); mix = new('ShaderNodeMixShader')
    out = new('ShaderNodeOutputMaterial')
    link(colour, em.inputs['Color']); link(alpha, mix.inputs['Fac'])
    link(tr.outputs[0], mix.inputs[1]); link(em.outputs[0], mix.inputs[2]); link(mix.outputs[0], out.inputs['Surface'])
    if hasattr(mat, 'surface_render_method'): mat.surface_render_method = 'BLENDED'


def _mat_lines():
    """emission = mix(col_build, col, ramp(grid_reveal)); alpha = fade x base(principal) x grid_alpha x reveal mask."""
    import bpy
    m = bpy.data.materials.get(MAT) or bpy.data.materials.new(MAT)
    nt, new, link = _nodes(m)
    gr = _attr(new, 'grid_reveal', 'INSTANCER').outputs['Fac']
    ga = _attr(new, 'grid_alpha', 'INSTANCER').outputs['Fac']
    bl = _attr(new, 'grid_base_line', 'INSTANCER').outputs['Fac']
    bp = _attr(new, 'grid_base_principal', 'INSTANCER').outputs['Fac']
    fade = _attr(new, 'fade', 'GEOMETRY').outputs['Fac']
    pr = _attr(new, 'principal', 'GEOMETRY').outputs['Fac']
    rv = _attr(new, 'reveal', 'GEOMETRY').outputs['Fac']
    col = _attr(new, 'col', 'GEOMETRY').outputs['Color']
    cb = _attr(new, 'col_build', 'GEOMETRY').outputs['Color']
    base = new('ShaderNodeMix'); base.data_type = 'FLOAT'
    link(pr, base.inputs['Factor']); link(bl, base.inputs[2]); link(bp, base.inputs[3])
    mask = _maprange(new, link, _math(new, link, 'SUBTRACT', gr, rv), -REVEAL_SOFT, 0.)
    a = _math(new, link, 'MULTIPLY', _math(new, link, 'MULTIPLY', fade, base.outputs[0]),
              _math(new, link, 'MULTIPLY', ga, mask), True)
    cm = new('ShaderNodeMix'); cm.data_type = 'RGBA'
    link(_maprange(new, link, gr, COLOUR_RAMP[0], COLOUR_RAMP[1], smooth=True), cm.inputs['Factor'])
    link(cb, cm.inputs[6]); link(col, cm.inputs[7])
    _finish(new, link, cm.outputs[2], a, m)
    return m


def _mat_ring():
    import bpy
    m = bpy.data.materials.get(MAT_RING) or bpy.data.materials.new(MAT_RING)
    nt, new, link = _nodes(m)
    ga = _attr(new, 'grid_alpha', 'INSTANCER').outputs['Fac']
    bring = _attr(new, 'grid_base_ring', 'INSTANCER').outputs['Fac']
    rgb = new('ShaderNodeRGB'); rgb.outputs[0].default_value = _lin(og.C_RING[1]) + (1.,)
    _finish(new, link, rgb.outputs[0], _math(new, link, 'MULTIPLY', ga, bring, True), m, front=False)
    return m


def _mat_brass():
    """Workshop spindle: brass colour ramp with the open clock; grows with the first lines by a height mask
    (object-space Z, Texture Coordinate > Object), so no key or scale change is needed."""
    import bpy
    m = bpy.data.materials.get(MAT_BRASS) or bpy.data.materials.new(MAT_BRASS)
    nt, new, link = _nodes(m)
    gr = _attr(new, 'grid_reveal', 'INSTANCER').outputs['Fac']
    ga = _attr(new, 'grid_alpha', 'INSTANCER').outputs['Fac']
    tc = new('ShaderNodeTexCoord'); sep = new('ShaderNodeSeparateXYZ'); link(tc.outputs['Object'], sep.inputs[0])
    zf = _math(new, link, 'DIVIDE', sep.outputs['Z'], SPINDLE_LEN)
    clock = _math(new, link, 'MULTIPLY', gr, REVEAL_T / float(Z_GROW))
    mask = _maprange(new, link, _math(new, link, 'SUBTRACT', clock, zf), -REVEAL_SOFT, 0.)
    rgbs = []
    for h in og.C_BRASS[:3]:
        n = new('ShaderNodeRGB'); n.outputs[0].default_value = _lin(h) + (1.,); rgbs.append(n.outputs[0])
    m1 = new('ShaderNodeMix'); m1.data_type = 'RGBA'
    link(_maprange(new, link, gr, 0., 40. / REVEAL_T, True), m1.inputs['Factor'])
    link(rgbs[0], m1.inputs[6]); link(rgbs[1], m1.inputs[7])
    m2 = new('ShaderNodeMix'); m2.data_type = 'RGBA'
    link(_maprange(new, link, gr, 40. / REVEAL_T, 1., True), m2.inputs['Factor'])
    link(m1.outputs[2], m2.inputs[6]); link(rgbs[2], m2.inputs[7])
    _finish(new, link, m2.outputs[2], _math(new, link, 'MULTIPLY', ga, mask, True), m, front=False)
    return m


def _mat_ruler():
    """Computer-space Z ruler dashes: Units 5-6 ruler colour; alpha = base z x weight x grid_alpha."""
    import bpy
    m = bpy.data.materials.get(MAT_RULER) or bpy.data.materials.new(MAT_RULER)
    nt, new, link = _nodes(m)
    ga = _attr(new, 'grid_alpha', 'INSTANCER').outputs['Fac']
    w = _attr(new, 'z_weight', 'INSTANCER').outputs['Fac']
    rgb = new('ShaderNodeRGB'); rgb.outputs[0].default_value = _lin(og.C_ZAXIS) + (1.,)
    a = _math(new, link, 'MULTIPLY', _math(new, link, 'MULTIPLY', ga, w), og.BASE_ALPHA['computer']['z'], True)
    _finish(new, link, rgb.outputs[0], a, m)
    return m


def _sock(nt, name, typ, default=None, minv=None):
    s = nt.interface.new_socket(name, in_out='INPUT', socket_type=typ)
    if default is not None: s.default_value = default
    if minv is not None and hasattr(s, 'min_value'): s.min_value = minv
    return s


def build_width_group():
    """GN group: screen-constant line width with a floor (REV-KIT-GRID item 3)."""
    import bpy
    old = bpy.data.node_groups.get(GN_WIDTH)
    if old and not old.library: bpy.data.node_groups.remove(old)
    nt = bpy.data.node_groups.new(GN_WIDTH, 'GeometryNodeTree')
    nt.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    _sock(nt, 'Geometry', 'NodeSocketGeometry')
    _sock(nt, 'Grid', 'NodeSocketCollection'); _sock(nt, 'Camera', 'NodeSocketObject')
    _sock(nt, 'Lens', 'NodeSocketFloat', 35.); _sock(nt, 'Sensor', 'NodeSocketFloat', 36.)
    _sock(nt, 'Res X', 'NodeSocketFloat', 1280.); _sock(nt, 'Floor px', 'NodeSocketFloat', FLOOR_PX, 0.)
    _sock(nt, 'Material', 'NodeSocketMaterial')
    N, L = nt.nodes, nt.links
    gi, go = N.new('NodeGroupInput'), N.new('NodeGroupOutput')

    def math(op, a, b=None):
        m = N.new('ShaderNodeMath'); m.operation = op
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): m.inputs[i].default_value = v
            else: L.new(v, m.inputs[i])
        return m.outputs[0]

    def named(name):
        r = N.new('GeometryNodeInputNamedAttribute'); r.data_type = 'FLOAT'; r.inputs['Name'].default_value = name
        return r.outputs['Attribute']

    ci = N.new('GeometryNodeCollectionInfo'); ci.transform_space = 'ORIGINAL'
    L.new(gi.outputs['Grid'], ci.inputs['Collection'])
    real = N.new('GeometryNodeRealizeInstances'); L.new(ci.outputs[0], real.inputs[0])
    m2c = N.new('GeometryNodeMeshToCurve'); L.new(real.outputs[0], m2c.inputs['Mesh'])
    # depth of each point in front of the camera (world units): Relative camera transform = camera in local space
    cam = N.new('GeometryNodeObjectInfo'); cam.transform_space = 'RELATIVE'; L.new(gi.outputs['Camera'], cam.inputs['Object'])
    inv = N.new('FunctionNodeInvertMatrix'); L.new(cam.outputs['Transform'], inv.inputs[0])
    tp = N.new('FunctionNodeTransformPoint')
    L.new(N.new('GeometryNodeInputPosition').outputs[0], tp.inputs['Vector'])
    L.new(inv.outputs[0], tp.inputs['Transform'])
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(tp.outputs[0], sep.inputs[0])
    depth = math('MAXIMUM', math('MULTIPLY', sep.outputs['Z'], -1.), NEAR)
    # own world scale (Self Object + Object Info, Original = relative to the world origin)
    me = N.new('GeometryNodeObjectInfo'); me.transform_space = 'ORIGINAL'
    L.new(N.new('GeometryNodeSelfObject').outputs[0], me.inputs['Object'])
    sx = N.new('ShaderNodeSeparateXYZ'); L.new(me.outputs['Scale'], sx.inputs[0])
    focal = math('MULTIPLY', math('DIVIDE', gi.outputs['Lens'], gi.outputs['Sensor']), gi.outputs['Res X'])
    px = math('MAXIMUM', gi.outputs['Floor px'], math('MULTIPLY', named('wtarget'), named('taper')))
    rad = math('DIVIDE', math('DIVIDE', math('MULTIPLY', math('MULTIPLY', px, .5), depth), focal), sx.outputs['X'])
    scr = N.new('GeometryNodeSetCurveRadius'); L.new(m2c.outputs[0], scr.inputs['Curve']); L.new(rad, scr.inputs['Radius'])
    st = N.new('GeometryNodeStoreNamedAttribute'); st.data_type = 'FLOAT'; st.domain = 'POINT'
    st.inputs['Name'].default_value = 'sz_px'; L.new(scr.outputs[0], st.inputs['Geometry']); L.new(px, st.inputs['Value'])
    circ = N.new('GeometryNodeCurvePrimitiveCircle'); circ.inputs['Resolution'].default_value = 6
    circ.inputs['Radius'].default_value = 1.
    c2m = N.new('GeometryNodeCurveToMesh'); L.new(st.outputs[0], c2m.inputs['Curve'])
    L.new(circ.outputs['Curve'], c2m.inputs['Profile Curve'])
    if 'Scale' in c2m.inputs:          # 4.5+: profile scale is an explicit input instead of the implicit radius
        rr = N.new('GeometryNodeInputRadius'); L.new(rr.outputs[0], c2m.inputs['Scale'])
    if 'Fill Caps' in c2m.inputs: c2m.inputs['Fill Caps'].default_value = False
    sm = N.new('GeometryNodeSetMaterial'); L.new(c2m.outputs[0], sm.inputs['Geometry'])
    L.new(gi.outputs['Material'], sm.inputs['Material'])
    L.new(sm.outputs[0], go.inputs[0])
    nt.use_fake_user = True
    return nt


def _mesh(name, d, mat):
    import bpy
    me = bpy.data.meshes.get(name)
    if me: bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(name); me.from_pydata(d['verts'], d.get('edges', []), d.get('faces', [])); me.update()
    for key in ('fade', 'principal', 'reveal', 'wtarget', 'taper'):
        if key in d:
            a = me.attributes.new(key, 'FLOAT', 'POINT'); a.data.foreach_set('value', d[key])
    for key in ('col', 'col_build'):
        if key in d:
            c = me.attributes.new(key, 'FLOAT_COLOR', 'POINT'); flat = []
            for r, g, b in d[key]: flat += [r, g, b, 1.]
            c.data.foreach_set('color', flat)
    me.materials.append(mat)
    return me


def build_library(path=LIB_PATH):
    """Build kit/assets/grid.blend from scratch (factory-startup session). Run once; edit here, never in units."""
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sys.path.insert(0, DASH_DIR)
    import gn_screen_dash as gd
    gd.build_group().use_fake_user = True                   # computer-space Z ruler variant (FA-J32 method)
    build_width_group()
    _mat_ruler().use_fake_user = True
    for cname, mname, d, mat in ((COLL_GRID, MESH_GRID, build_mesh_data(), _mat_lines()),
                                 (COLL_RING, MESH_RING, ring_mesh_data(), _mat_ring()),
                                 (COLL_SPINDLE, MESH_SPINDLE, spindle_mesh_data(), _mat_brass())):
        coll = bpy.data.collections.new(cname); bpy.context.scene.collection.children.link(coll)
        ob = bpy.data.objects.new(mname, _mesh(mname, d, mat)); coll.objects.link(ob)
        ob.visible_shadow = False; ob['flat'] = True
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
    return path


# ------------------------------------------------------------------ Blender: link + place (unit apply sessions)
def link_asset(path=LIB_PATH):
    """Link (never append) collections, node groups and the ruler material. Returns {name: linked ID}."""
    import bpy

    def mine(idb):
        return idb.library and os.path.samefile(bpy.path.abspath(idb.library.filepath), path)
    want = ((bpy.data.collections, 'collections', (COLL_GRID, COLL_RING, COLL_SPINDLE)),
            (bpy.data.node_groups, 'node_groups', (GN_WIDTH, GN_DASH)),
            (bpy.data.materials, 'materials', (MAT_RULER,)))
    with bpy.data.libraries.load(path, link=True) as (src, dst):
        for coll, attr, names in want:
            setattr(dst, attr, [n for n in names if not any(i.name == n and mine(i) for i in coll)])
    out = {}
    for coll, attr, names in want:
        for n in names:
            ids = [i for i in coll if i.name == n and mine(i)]
            assert ids, (n, 'not linked from', path)
            assert ids[0].library is not None, (n, 'asset must be linked, not appended')
            out[n] = ids[0]
    return out


def _key_fc(id_data, path, index, keys, interp):
    """Write keys; BEZIER keys get FREE flat handles at 1/3 of each neighbouring gap (= og.ease per segment)."""
    import bpy
    ad = id_data.animation_data or id_data.animation_data_create()
    if ad.action is None: ad.action = bpy.data.actions.new(id_data.name + ' | keys')
    act = ad.action
    fc = act.fcurves.find(path, index=index)
    if fc: act.fcurves.remove(fc)
    fc = act.fcurves.new(path, index=index)
    fc.keyframe_points.add(len(keys))
    for i, (kp, (f, v)) in enumerate(zip(fc.keyframe_points, keys)):
        kp.co = (f, v); kp.interpolation = interp
        if interp == 'BEZIER':
            kp.handle_left_type = kp.handle_right_type = 'FREE'
            dl = (f - keys[i - 1][0]) / 3. if i > 0 else 1.
            dr = (keys[i + 1][0] - f) / 3. if i + 1 < len(keys) else 1.
            kp.handle_left = (f - dl, v); kp.handle_right = (f + dr, v)
    fc.extrapolation = 'CONSTANT'
    fc.update()
    return fc


def _driver(id_data, path, index, expr, variables):
    """variables: list of (name, type, spec). SINGLE_PROP spec = (id_type, id, data_path);
    LOC_DIFF spec = (obj_a, obj_b)."""
    fc = id_data.driver_add(path, index) if index is not None else id_data.driver_add(path)
    d = fc.driver; d.type = 'SCRIPTED'
    for v in list(d.variables): d.variables.remove(v)
    for name, typ, spec in variables:
        var = d.variables.new(); var.name = name; var.type = typ
        if typ == 'SINGLE_PROP':
            var.targets[0].id_type, var.targets[0].id, var.targets[0].data_path = spec
        else:
            var.targets[0].id, var.targets[1].id = spec
    d.expression = expr
    return fc


def _alpha_driver(ob, src=None):
    """color[3] = grid_alpha of `src` (default: itself). One source: keys live only on the occurrence's grid_alpha."""
    _driver(ob, 'color', 3, 'a', [('a', 'SINGLE_PROP', ('OBJECT', src or ob, '["grid_alpha"]'))])


def _copy_driver(ob, src, prop):
    ob[prop] = 0.
    _driver(ob, '["%s"]' % prop, None, 'v', [('v', 'SINGLE_PROP', ('OBJECT', src, '["%s"]' % prop))])


def _out_coll(out_coll=None):
    import bpy
    sc = bpy.context.scene
    out_coll = out_coll or bpy.data.collections.get(PREFIX) or bpy.data.collections.new(PREFIX)
    if out_coll.name not in [c.name for c in sc.collection.children_recursive]:
        sc.collection.children.link(out_coll)
    return out_coll


def _parent(ob, hub_obj, out_coll):
    if ob.name not in out_coll.objects: out_coll.objects.link(ob)
    ob.parent = hub_obj; ob.matrix_parent_inverse.identity()
    ob.location = (0, 0, 0); ob.rotation_mode = 'XYZ'; ob.rotation_euler = (0, 0, 0)
    ob['grid_asset'] = True


def _ident(nt, name):
    for it in nt.interface.items_tree:
        if getattr(it, 'in_out', None) == 'INPUT' and it.name == name: return it.identifier
    raise KeyError(name)


def _grid_object(name, occ, hub_obj, out_coll, linked, camera, sc, bl, bp, alpha_keys, reveal_keys):
    """One occurrence object drawing the linked master grid through the GN width modifier (what place() always
    made; factored out unchanged so the AXES object is built the same way)."""
    import bpy
    ob = bpy.data.objects.get(name)
    if ob is None:
        ob = bpy.data.objects.new(name, bpy.data.meshes.new(name + ' base'))      # empty base; GN builds the grid
    _parent(ob, hub_obj, out_coll)
    ob.scale = (occ.size,) * 3                                                   # constant: never keyed
    ob.visible_shadow = False
    ob['reason'] = occ.reason; ob['env'] = occ.env
    ob['grid_alpha'] = 0.; ob['grid_reveal'] = 0.
    ob['grid_base_line'], ob['grid_base_principal'] = bl, bp
    md = ob.modifiers.get(MOD_WIDTH) or ob.modifiers.new(MOD_WIDTH, 'NODES')
    nt = linked[GN_WIDTH]; md.node_group = nt
    rx = sc.render.resolution_x * sc.render.resolution_percentage / 100.
    for k, v in {'Grid': linked[COLL_GRID], 'Camera': camera, 'Lens': float(camera.data.lens),
                 'Sensor': float(camera.data.sensor_width), 'Res X': float(rx), 'Floor px': FLOOR_PX,
                 'Material': linked[COLL_GRID].all_objects[0].active_material}.items():
        md[_ident(nt, k)] = v
    _driver(ob, 'modifiers["%s"]["%s"]' % (MOD_WIDTH, _ident(nt, 'Lens')), None, 'lens',
            [('lens', 'SINGLE_PROP', ('CAMERA', camera.data, 'lens'))])
    _key_fc(ob, '["grid_alpha"]', 0, alpha_keys, 'BEZIER')
    _key_fc(ob, '["grid_reveal"]', 0, reveal_keys, 'LINEAR')
    _alpha_driver(ob)
    return ob


def place(occ, hub_obj, linked, camera, out_coll=None):
    """Occurrence objects on the Hub. `linked` = link_asset() result; `camera` = the scene camera object.
    Returns {'grid': ob, 'z': [...], 'ring': ob} (+ 'axes': ob when the occurrence has an AXES window)."""
    import bpy
    sc = bpy.context.scene
    hm = hub_obj.matrix_world
    assert abs(hm.to_scale().x - 1) < 1e-6 and hm.to_quaternion().angle < 1e-6, (hub_obj.name, 'hub must be translation only')
    out_coll = _out_coll(out_coll)
    made = {}
    name = '%s | %s' % (PREFIX, occ.name)
    bl, bp, bz = occ.base_alpha()
    rx = sc.render.resolution_x * sc.render.resolution_percentage / 100.
    ax = occ.axes is not None
    ob = _grid_object(name, occ, hub_obj, out_coll, linked, camera, sc, bl, 0. if ax else bp,
                      occ.alpha_keys(), occ.reveal_keys())
    made['grid'] = ob
    if ax:   # AXES window: the principal lines on their own object, same linked master, own alpha/reveal keys
        aob = _grid_object(name + ' | axes', occ, hub_obj, out_coll, linked, camera, sc, 0., bp,
                           occ.axes_alpha_keys(), occ.axes_reveal_keys())
        aob['axes_leave'] = occ.axes['leave']; aob['axes_exit'] = occ.axes['exit']
        aob['axes_reason'] = occ.axes['reason']
        made['axes'] = aob
    if occ.z_axis and occ.env == 'workshop':
        sp = bpy.data.objects.get(name + ' | z spindle') or bpy.data.objects.new(name + ' | z spindle', None)
        sp.instance_type = 'COLLECTION'; sp.instance_collection = linked[COLL_SPINDLE]
        _parent(sp, hub_obj, out_coll); sp.scale = (occ.size,) * 3
        for p in ('grid_alpha', 'grid_reveal'): _copy_driver(sp, ob, p)
        _alpha_driver(sp)
        made['z'] = [sp]
    elif occ.z_axis:
        sys.path.insert(0, DASH_DIR)
        import gn_screen_dash as gd
        rulers = []
        for sign, weight, tag in ((1, .95, 'z+'), (-1, .57, 'z-')):
            en = '%s | %s end' % (name, tag)
            end = bpy.data.objects.get(en) or bpy.data.objects.new(en, None)
            _parent(end, hub_obj, out_coll)
            length = og.Z_POS_LEN if sign > 0 else og.Z_NEG_LEN
            _driver(end, 'location', 2, '%d*%r*%r*min(1.0,max(0.0,r*%r))' % (sign, length, occ.size, REVEAL_T / float(Z_GROW)),
                    [('r', 'SINGLE_PROP', ('OBJECT', ob, '["grid_reveal"]'))])
            dn = '%s | %s ruler' % (name, tag)
            dl = bpy.data.objects.get(dn)
            if dl is None:
                dl = gd.make_dash_line(dn, start=hub_obj, end=end, camera=camera, dash_px=RULER_DASH_PX,
                                       gap_px=RULER_GAP_PX, radius=.001, material=linked[MAT_RULER],
                                       collection=out_coll, res_x=rx)
            # occurrence objects sit ON the hub (KIT-MULTI-HUB-ZFIX, Blender proof 15:17): make_dash_line
            # leaves its object at world identity, so parent it like the ends. Geometry is unchanged:
            # the dash group reads Start/End with RELATIVE object info, so local geometry shifts by
            # -hub exactly as matrix_world gains +hub (measured: evaluated bbox identical before/after).
            _parent(dl, hub_obj, out_coll)
            dl['grid_asset'] = True; dl['z_weight'] = weight; dl.visible_shadow = False
            _copy_driver(dl, ob, 'grid_alpha')
            _alpha_driver(dl)
            # dash radius constant on screen: camera <-> hub distance driver (RD-J26 method)
            dmd = dl.modifiers['Screen dash']
            _driver(dl, 'modifiers["Screen dash"]["%s"]' % _ident(dmd.node_group, 'Radius'), None,
                    '%r*d/(lens/%r*%r)' % (ZAXIS_HALF_PX, float(camera.data.sensor_width), float(rx)),
                    [('d', 'LOC_DIFF', (camera, hub_obj)), ('lens', 'SINGLE_PROP', ('CAMERA', camera.data, 'lens'))])
            rulers += [end, dl]
        made['z'] = rulers
    if occ.pulses:
        ring = bpy.data.objects.get(name + ' | ring') or bpy.data.objects.new(name + ' | ring', None)
        ring.instance_type = 'COLLECTION'; ring.instance_collection = linked[COLL_RING]
        _parent(ring, hub_obj, out_coll)
        ring['grid_alpha'] = 0.; ring['grid_base_ring'] = og.BASE_ALPHA[occ.env]['ring']
        rk, rak = occ.ring_keys()
        for i in range(3): _key_fc(ring, 'scale', i, rk, 'LINEAR')
        _key_fc(ring, '["grid_alpha"]', 0, rak, 'LINEAR')
        _alpha_driver(ring)
        made['ring'] = ring
    return made


def setup_layers(scene, background_colls=(), grid_coll=PREFIX, fg_layer='foreground', bg_layer='grid+background'):
    """Grid below every subject by compositing, not geometry (REV-KIT-GRID item 4; Blender manual: View Layers,
    Passes > Environment, Compositor Alpha Over). Writes the setup; render cost is measured in the speed test.
      bg_layer: background collections + grids only (+ Environment pass for the world background).
      fg_layer: everything else; grids excluded, background collections as holdout (keeps depth occlusion).
      Film Transparent; compositor: Env -> Alpha Over(bg image) -> Alpha Over(fg image) -> existing chain."""
    sc = scene
    sc.render.film_transparent = True
    fg = sc.view_layers.get(fg_layer) or sc.view_layers[0]
    fg.name = fg_layer
    bg = sc.view_layers.get(bg_layer) or sc.view_layers.new(bg_layer)
    bg.use_pass_environment = True
    keep_bg = set(background_colls) | {grid_coll}

    def walk(lc):
        yield lc
        for c in lc.children: yield from walk(c)
    for lc in walk(fg.layer_collection):
        if lc.name == grid_coll: lc.exclude = True
        elif lc.name in background_colls: lc.holdout = True
    for lc in bg.layer_collection.children:
        lc.exclude = lc.name not in keep_bg
    sc.use_nodes = True
    nt = sc.node_tree; N, L = nt.nodes, nt.links
    rl_old = [n for n in N if n.type == 'R_LAYERS' and n.layer in (fg_layer, 'ViewLayer')]
    rl_fg = rl_old[0] if rl_old else N.new('CompositorNodeRLayers')
    rl_fg.layer = fg_layer
    rl_bg = N.get('RL ' + bg_layer) or N.new('CompositorNodeRLayers'); rl_bg.layer = bg_layer; rl_bg.name = 'RL ' + bg_layer
    downstream = [(lk.to_node, lk.to_socket) for lk in rl_fg.outputs['Image'].links]
    ao1 = N.get('Grid over background') or N.new('CompositorNodeAlphaOver'); ao1.name = 'Grid over background'
    ao2 = N.get('Foreground over grid') or N.new('CompositorNodeAlphaOver'); ao2.name = 'Foreground over grid'
    downstream = [(n, s) for n, s in downstream if n not in (ao1, ao2)]
    L.new(rl_bg.outputs['Env'], ao1.inputs[1]); L.new(rl_bg.outputs['Image'], ao1.inputs[2])
    L.new(ao1.outputs[0], ao2.inputs[1]); L.new(rl_fg.outputs['Image'], ao2.inputs[2])
    if not downstream:
        comp = next((n for n in N if n.type == 'COMPOSITE'), None) or N.new('CompositorNodeComposite')
        downstream = [(comp, comp.inputs['Image'])]
    for node, sock in downstream:
        for lk in list(sock.links): L.remove(lk)
        L.new(ao2.outputs[0], sock)
    return dict(fg=fg, bg=bg, nodes=(rl_bg, ao1, ao2))


def remove_baked(prefix=PREFIX):
    """Delete per-frame-baked grid objects (origin_grid.bake_objects output), their actions and meshes.
    Grid-asset objects (['grid_asset']) are kept. Call in the apply session before saving."""
    import bpy
    gone = [o for o in bpy.data.objects if o.name.startswith(prefix) and not o.get('grid_asset')
            and not o.library]
    acts = {o.animation_data.action for o in gone if o.animation_data and o.animation_data.action}
    meshes = {o.data for o in gone if o.type == 'MESH'}
    n = len(gone)
    for o in gone: bpy.data.objects.remove(o, do_unlink=True)
    for a in acts:
        if a.users == 0: bpy.data.actions.remove(a)
    for m in meshes:
        if m.users == 0: bpy.data.meshes.remove(m)
    return dict(objects=n, actions=len(acts), meshes=len(meshes))
