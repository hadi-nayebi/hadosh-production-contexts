"""Chapter 2. Bearings in one world, with a single identity per measured arrow.

The public model is tracks(). Integer time and fractional seeks use the chapter
clock. Every geometric coordinate, including the Bézier handles, is world space.
The evaluated tracks are disposable. Edit measurements, gestures or cue curves.
"""
import bisect
import json
import math
from pathlib import Path
from typing import NamedTuple

import numpy as np


def _read(name):
    return json.loads(Path(__file__).with_name(name + '.json').read_text(encoding='utf8'))


M = _read('measurements')
E = _read('events')
FLEET = _read('fleet')
COMMON = tuple(M['common'])
HOUSE = tuple(M['house'])
LOCAL = tuple(M['local'])
HOUSEBOAT = tuple(M['boats']['houseboat'])
HOUSE_DIRECTION = tuple(M['house_direction'])
RADIUS = M['distance']
FAR = tuple(np.array(COMMON) + RADIUS * np.array(M['far']))
BOATS = tuple(M['boats'])
HOMES = tuple(M['dwellings']['examples'])
CONCEPTS = tuple(M['sphere_directions'])
COPIES = tuple(E['grouping']['transport'])
LOCAL_STEPS = ('houseboat',) + COPIES
LAST = 11608
L, C, H = map(np.array, (LOCAL, COMMON, HOUSE))


def copy_progress(frame):
    """Distance travelled from local to shared origin, normalized to [0, 1]."""
    values = M['copy_progress']
    return np.interp(np.asarray(frame) - M['copy_start'], np.arange(len(values)), values)


def _length(v):
    return np.linalg.norm(v, axis=-1, keepdims=True)


def _unit(v):
    return v / np.maximum(_length(v), 1e-16)


def _ease(t, a, b):
    x = np.clip((t - a) / (b - a), 0, 1)
    return x*x*(3-2*x)


def _between(a, b, u):
    return a + (b - a) * np.asarray(u)[..., None]


def _channel(p, f):
    if not isinstance(p, list):
        return np.full(len(f), p, float)
    mode, knots = p
    k = np.asarray(knots, float)
    if mode == 'line':
        return np.interp(f, k[:, 0], k[:, 1])
    i = np.clip(np.searchsorted(k[:, 0], f, side='right') - 1, 0, len(k)-1)
    if mode == 'hold':
        return k[i, 1]
    i = np.minimum(i, len(k)-2)
    a, b = k[i], k[i+1]
    t = np.clip((f - a[:, 0]) / (b[:, 0] - a[:, 0]), 0, 1)
    if mode == 'ease':
        return a[:, 1] + (b[:, 1]-a[:, 1])*t*t*(3-2*t)
    if mode != 'curve':
        raise ValueError(mode)
    r = 1-t
    return r**3*a[:, 1] + 3*t*r*r*a[:, 3] + 3*t*t*r*b[:, 2] + t**3*b[:, 1]


class Key(NamedTuple):
    frame: int
    tail: tuple
    tip: tuple
    direction: tuple
    head_radius: float
    head_length: float
    shaft_radius: float
    color: tuple
    shaft_color: tuple
    visible: bool
    shaft_visible: bool
    bend: tuple | None

    @property
    def neck(self):
        return tuple(t-v*self.head_length for t, v in zip(self.tip, self.direction))


class Track:
    def __init__(self, name):
        self.name = name
        self.keys = []

    def at(self, frame):
        i = bisect.bisect_right(self.keys, frame, key=lambda x: x.frame)
        if i == 0:
            return self.keys[0]
        a = self.keys[i-1]
        if frame == a.frame or i == len(self.keys):
            return a
        b = self.keys[i]
        u = (frame-a.frame)/(b.frame-a.frame)

        def blend(x, y):
            return tuple((1-u)*i+u*j for i, j in zip(x, y))

        bend = a.bend
        if bend and b.bend:
            bend = tuple(blend(x, y) for x, y in zip(a.bend, b.bend))
        axis = _unit(np.asarray(blend(a.direction, b.direction)))
        return Key(frame, blend(a.tail, b.tail), blend(a.tip, b.tip), tuple(axis),
                   *blend(a[4:7], b[4:7]), blend(a.color, b.color),
                   blend(a.shaft_color, b.shaft_color), a.visible, a.shaft_visible, bend)


def _dwelling_map():
    """The two readings of the same twelve words share their wood coordinate."""
    settings = M['dwellings']
    basis = np.asarray(settings['basis'])
    records = settings['examples']
    scores = np.asarray([records[k][:3] for k in HOMES])
    associations = np.asarray([records[k][4:] + [records[k][2]] for k in HOMES])

    def project(values, scale):
        return ((values - values.mean(axis=0))*scale) @ basis.T

    xyz = project(scores, settings['scale'])
    material = project(associations, settings['material_scale'])
    xy = project(scores, settings['scale'][:2]+[0])
    bearing = {k: material[[row[3] == k for row in records.values()]].mean(axis=0)
               for k in ('wood', 'brick', 'stone')}
    return dict(zip(HOMES, zip(xy, xyz, material))), bearing


def _house_turn(tail, tip, height):
    """Two straight legs connected by one compact elbow at the house hub."""
    span = H-tail
    approach, axis = _unit(span), _unit(tip-H)
    neck = tip-axis*height[:, None]
    radius = np.minimum(.0041, np.minimum(.45*_length(span),.23*_length(neck-H)))
    left = H-approach*radius
    right = H+axis*radius
    arc = [tail,_between(tail,left,1/3),_between(tail,left,2/3),left,
           _between(left,H,2/3),_between(H,right,1/3),right,
           _between(right,neck,1/3),_between(right,neck,2/3),neck]
    return axis, np.stack(arc, axis=1)


def _fleet_turn(tail, tip, height, controls, f):
    strength = _channel(E['turn'], f)
    arc = np.array(controls['relaxed'])
    points = L+arc+(np.array(controls['turned'])-arc)*strength[:, None, None]
    v, w = _unit(tip-tail), _unit(tip-L)
    theta = np.arccos(np.clip(np.sum(v*w, axis=1), -1, 1))
    perp = _unit(w-v*np.cos(theta)[:, None])
    turn = theta*strength
    axis = v*np.cos(turn)[:, None]+perp*np.sin(turn)[:, None]
    # The original interpolation of the two poses could unseat the cone.
    neck = tip-axis*height[:, None]
    points[:, -2] += neck-points[:, -1]
    points[:, -1] = neck
    return axis, points


def _recall(f):
    phase = E['grouping']
    clock = np.asarray(phase['clock'])
    t = np.arange(round(45.03*30), round(57.77*30), 3)/30
    pulse = _ease(t, 45.03, 46.72)*(1-_ease(t, 53.68, 54.85))
    return np.interp(f, np.interp(t, *clock.T), .35+3.9*pulse)


def _group(f, n, directions):
    """Transport the local step and swing to its family and final sphere point.

    The gesture clock preserves the nonuniform pauses in the recorded speech.
    It has one monotone mapping into chapter frames.
    """
    phase = E['grouping']
    clock = np.asarray(phase['clock'])
    basis = np.asarray(M['sphere_frame'])

    def when(t):
        return np.interp(t, *clock.T)

    def orient(angle, z):
        q = math.radians(angle)
        return _unit(basis @ np.array((math.cos(q), math.sin(q), z)))

    def swing(v, w, k):
        a, b = v @ basis, w @ basis
        theta = np.arctan2(a[..., 1], a[..., 0])
        delta = (np.arctan2(b[1], b[0])-theta+np.pi) % (2*np.pi) - np.pi
        theta = theta+k*delta
        z = a[..., 2]+k*(b[2]-a[..., 2])
        r = np.sqrt(np.maximum(1-z*z, 0))
        return np.stack([r*np.cos(theta), r*np.sin(theta), z], axis=-1) @ basis.T

    def factor(t, a, b):
        return np.where(t*30 <= round(a*30)+1e-6, 0,
                        np.where(t*30 >= round(b*30)-1e-6, 1, _ease(t, a, b)))

    def samples(a, b, step=1):
        return np.unique(np.append(np.arange(round(a*30), round(b*30), step), round(b*30)))/30.

    def sample_curve(v, t):
        times = when(t)
        return np.stack([np.interp(f, times, y) for y in v.T], axis=1)

    short = n.startswith('step.')
    k = n.removeprefix('step.')
    origin = H if k in ('wood', 'brick', 'stone') else L
    v = _unit(directions[k]) if k in directions else orient(*phase['initial'][k])
    if short:
        x, y, length = phase['dilate'].get(k, phase['dilate']['activity'])
        if k in ('wood', 'stone'):
            begin = 29.56 if k == 'wood' else 37.74
            t = samples(begin, phase['transport'][k][0], 2)
            length = np.linalg.norm(directions[k]) + (length-np.linalg.norm(directions[k]))*_ease(t, x, y)
            return origin, sample_curve(origin+v*length[:, None], t)
        return origin, origin+v*length
    start, end, angle, z = phase['sort'][k]
    target = orient(angle, z)
    final = np.array(M['sphere_directions'][k])
    m, r = phase['returning']
    if k in COPIES:
        a, b = phase['transport'][k]
        length = phase['dilate'].get(k, phase['dilate']['activity'])[2]
        t = np.concatenate([samples(a, b), samples(start-.1, 86)])
        u = factor(t, a, b)
        tail = _between(origin, C, u)
        dt, left = np.rint(30*t)-round(30*a), round(30*b)-np.rint(30*t)
        scale = u.copy()
        # Keep the screen speed legible at the beginning and end of travel.
        if k in ('wood', 'stone', 'transport'):
            launch = factor((round(a*30)+9)/30, a, b)
            scale = np.where((dt > 0) & (dt < 9), launch*dt/9, scale)
        if k != 'patrol':
            settle = factor((round(b*30)-16)/30, a, b)
            scale = np.where((left > 0) & (left <= 15), 1-(1-settle)*left/16, scale)
        length = length+(RADIUS-length)*scale
    elif k in ('boat', 'house'):
        t = samples(start-.2, 86.1)
        tail = np.broadcast_to(C, (len(t), 3))
        length = np.full(len(t), RADIUS)
    else:
        a = phase['grow'][k]
        t = samples(a-.09, 86)
        tail = np.broadcast_to(C, (len(t), 3))
        length = RADIUS*(.006+.994*_ease(t, a-.087, a+.77))
    heading = swing(v, target, factor(t, start, end))
    heading = swing(heading, final, _ease(when(t), when(m), when(r)))
    point = tail + heading*length[:, None]
    if k in ('boat', 'house'):
        point[(t <= start) | (t >= r)] = L if k == 'boat' else H
    return sample_curve(tail, t), sample_curve(point, t)


def _english_length(f):
    # The floor-to-mean growth is paced in projection.
    t = (f-11282)/30
    return np.maximum(1.e-7, 1-(1-_ease(t, 0, 4.85))**1.32)


def _reduce(data, tolerance, mandatory):
    """Bounded linear simplification with fixed event and exposure edges."""
    y = data / tolerance
    marks = sorted(set([0, len(y)-1, *mandatory]))
    work = list(zip(marks, marks[1:]))
    while work:
        a, b = work.pop()
        if b-a <= 1:
            continue
        slope = (y[b]-y[a])/(b-a)
        error = np.abs(y[a+1:b]-y[a]-np.arange(1, b-a)[:, None]*slope)
        j = int(error.argmax())
        if error.flat[j] > 1:
            k = a+1+j//y.shape[1]
            marks.append(k)
            work.append((a, k))
            work.append((k, b))
    return sorted(marks)


class _Gesture:
    """An interval of continuous control on the one chapter clock."""
    def __init__(self, start, end, palette):
        self.f = np.arange(start, end+1)
        self.palette = palette
        self.cache = {}

    def read(self, p):
        if isinstance(p, str):
            if p not in self.cache:
                self.cache[p] = _channel(self.palette[p], self.f)
            return self.cache[p]
        if isinstance(p, list):
            return np.column_stack([self.read(t) for t in p])
        return np.full(len(self.f), p, float)

    def apply(self, track, event, tail, tip, *, turn=None, sphere=False,
              mean=False, full=False, axis=None):
        p = self.palette[track.name][event]
        f = self.f
        tail, tip = (np.broadcast_to(t, (len(f), 3)) for t in (tail, tip))
        color = self.read(p['head'])
        shaft = self.read(p.get('shaft', p['head']))
        show = self.read(p['hidden']) < .5
        line = self.read(p.get('off', p['hidden'])) < .5
        width = self.read(p['width'])*self.read(p.get('delta', 1))
        if sphere:
            height = RADIUS*np.maximum(self.read(p['height']), _channel(E['emerge'], f))
            radius = height*.3495145476564452*(1+.47*self.read(p['recall']))
            width = width*RADIUS
        else:
            boost = self.read(p.get('boost', 1))
            stretch = self.read(p['stretch']) if 'stretch' in p else boost**-3.2
            height = self.read(p['length'])*stretch
            radius = self.read(p['radius'])*boost
            if mean:
                height, radius, width = height*RADIUS, radius*RADIUS, width*RADIUS
                # While the English mean germinates the nominal head initially
                # outgrows the entire ray. Preserve its profile and seat it.
                available = .997*_length(tip-tail).ravel()
                fit = np.minimum(1., available/height)
                radius, height, width = radius*fit, height*fit, width*fit
        axis = _unit(tip-tail) if axis is None else axis
        flags = np.zeros(len(f), dtype=bool)
        bend = None
        if turn is not None:
            flags = self.read(p['hidden_turn']) < .5
            if flags.any():
                axis = axis.copy()
                axis[flags], bend = turn(tail[flags], tip[flags], height[flags], f[flags])
                width[flags] = self.read(p['thickness'])[flags]
                shaft[flags] = self.read(p['tint'])[flags]
                line = line | flags
        switch = np.flatnonzero(np.diff(show) | np.diff(line) | np.diff(flags))
        must = [*switch, *(switch+1)]
        # Preserve both sides of every boundary, including quiet holds and
        # identity changes that cannot be inferred from movement alone.
        fixed = (2806, 2807, 2808, 2809, 2810, 2811, 4459, 4460, 4699, 4700,
                 5152, 5153, 5154, 5155, 5156, 5157, 6311, 6312, 6377,
                 8312, 8313, 8314, 8315, 8316, 8317, 11439)
        must.extend(int(x-f[0]) for x in fixed if f[0] <= x <= f[-1])
        data = np.column_stack((tail, tip, axis, radius, height, width, color, shaft))
        if not np.isfinite(data).all():
            raise ValueError('nonfinite arrow '+track.name)
        # Keep every cubic handle on the turn. Outside the bend the neck
        # is recomputed directly from the control for the cone.
        if bend is not None:
            bends = np.flatnonzero(flags)
            must.extend(bends)
            origin = bends[0]
            assert (bends[-1]-origin)+1 == len(bends)
        else:
            origin = 0
        pos = 3e-7 if f[0] < 6500 else 1e-5
        size = 2.e-7 if f[0] < 6500 else 1e-5
        eps = np.array([pos]*6+[.00018]*3+[size]*3+[.00033]*8)
        # Distances are interpolated separately from object orientation in
        # Blender. Constrain both, including the ambiguous near-antipodal roll.
        rod = tip-axis*height[:, None]-tail
        unit = _unit(rod)
        rot = _unit(np.column_stack((1+unit[:, 2], -unit[:, 1], unit[:, 0])))
        support = np.column_stack((data, _length(rod), rot))
        extra = [pos] + ([1.5e-5]*3 if f[0] < 6500 else [7e-5]*3)
        indices = range(len(f)) if full else _reduce(support, np.r_[eps, extra], must)
        if not full:
            # A hidden shaft still owns the tip target. Keep its motion,
            # but avoid emitting keys for purely invisible material changes.
            locked = set(must) | {0, len(f)-1}
            hidden = ~(show | line)
            active = (np.any(np.diff(data[:, :6], axis=0) != 0, axis=1))
            indices = [i for i in indices if i in locked or not hidden[i]
                       or active[i-1] or active[i]]
        for i in indices:
            row = data[i].tolist()
            track.keys.append(Key(int(f[i]), tuple(row[:3]), tuple(row[3:6]), tuple(row[6:9]),
                                  *row[9:12], tuple(row[12:16]), tuple(row[16:20]),
                                  bool(show[i]), bool(line[i]),
                                  tuple(map(tuple, bend[i-origin].tolist())) if flags[i] else None))


def tracks(*, copy_scale=1.0, full=False):
    """Build the editable chapter bearings.

    copy_scale affects only the travelling houseboat step, with the source and
    landing pinned. full=True disables key reduction for verification.
    """
    if not math.isfinite(copy_scale) or copy_scale <= 0:
        raise ValueError('Positive finite copy_scale required')
    styles = {k: _read(k+'_style') for k in ('boat', 'home', 'concept', 'step')}
    arrows = {k: Track(k) for p in styles.values() for k in p if not k.startswith('$')}

    def gesture(kind, a, b):
        return _Gesture(a, b, styles[kind])

    selections = {k: np.asarray(v, dtype=np.float32).astype(float) for k, v in M['boats'].items()}
    homes, sources = _dwelling_map()
    sources.update(boat=L-C, house=H-C, patrol=selections['cutter']-L,
                   transport=selections['carrack']-L,
                   sport=np.mean([selections[k]-L for k in M['sport']], axis=0))

    # One family of measured boats. Their local displacements reappear when
    # the copy operation is applied to patrol, sport and transport.
    draw = gesture('boat', 1, 2808)
    measure = gesture('boat', 2809, 5154)
    recall = gesture('boat', 7057, 7302)
    leave = _channel(E['leave'], measure.f)/(C-L)[0]
    d_tail = _between(L, C, _channel(E['distance'], draw.f))
    m_tail = _between(L, C, leave)
    changes = np.stack([_ease(measure.f, a, b)
                        for a, b in ((3503, 3563), (3570, 3615), (3622, 3671))], axis=1)
    for n in BOATS:
        tr = arrows['boat.'+n]
        spec = FLEET[n]
        points = np.column_stack([_channel(a, draw.f) for a in spec['draw']])
        draw.apply(tr, 'draw', d_tail, points, full=full,
                   turn=lambda x, y, h, f: _fleet_turn(x, y, h, spec, f))
        adjusted = points[-1]+changes*(selections[n]-points[-1])
        measure.apply(tr, 'measure', m_tail, adjusted, full=full)
        recall.apply(tr, 'recall', L, _between(L, selections[n], _recall(recall.f)), full=full)

    # Local mean and its transported copy. All dependent controls use the
    # selected houseboat, including the passage over the moving tail.
    boat = arrows['concept.boat']
    house = arrows['concept.house']
    mean = gesture('concept', 2288, 2808)
    length = _channel(E['reach'], mean.f)/(L-C)[0]
    mean.apply(boat, 'mean', C, _between(C, L, length), full=full)
    gesture('concept', 2809, 5154).apply(boat, 'measure', C, L, full=full)
    gesture('step', 4248, 4879).apply(arrows['step.houseboat'], 'select', L,
                                      selections['houseboat'], full=full)
    carry = gesture('concept', M['copy_start'], 5154)
    u = copy_progress(carry.f)
    tail = _between(L, C, u)
    step = _between(selections['houseboat']-L, H-C, u)
    gain = 1+(copy_scale-1)*(16*u*u*(1-u)*(1-u))
    carry.apply(house, 'project', tail, tail+step*gain[:, None], full=full)

    # Dwellings spread from the same endpoint, acquire a third coordinate,
    # then replot by word associations. The tail moves independently of the tips.
    spread = gesture('home', 4893, 5154)
    words = gesture('home', 5155, 6960)
    distance = (_channel(E['retreat'], words.f)-C[0])/(H-C)[0]
    tail = _between(C, H, distance)
    for n, (xy, xyz, material) in homes.items():
        tr = arrows['home.'+n]
        gain = .02+.98*_ease(spread.f, 4893, 4965)
        spread.apply(tr, 'spread', C, H+xy*gain[:, None], full=full)
        raised = _between(xy, xyz, _ease(words.f, 6311.755615234375, 6376.7816162109375))
        position = H+_between(raised, material, _ease(words.f, 6491, 6603))
        words.apply(tr, 'associations', tail, position, full=full,
                    turn=lambda x, y, h, f: _house_turn(x, y, h))

    # The selected local steps and new concepts coexist with the fleet.
    for n in COPIES:
        phase = gesture('step', 6775, 7302)
        phase.apply(arrows['step.'+n], 'select', *_group(phase.f, 'step.'+n, sources), full=full)
    group = gesture('concept', 5155, 8314)
    sphere = gesture('concept', 8315, LAST)
    origin = _between(C, np.asarray(FAR), _channel(E['depth'], sphere.f))
    tips = {}
    for n in CONCEPTS:
        tr = arrows['concept.'+n]
        group.apply(tr, 'group', *_group(group.f, n, sources), full=full)
        tip = C+RADIUS*np.asarray(M['sphere_directions'][n])
        tips[n] = tip
        p = styles['concept'][tr.name]['sphere']
        retract = sphere.read(p['retract'])
        axis = _unit(tip-origin)
        sphere.apply(tr, 'sphere', _between(origin, tip, retract), tip, sphere=True,
                     full=full, axis=axis)

    english = gesture('concept', 11279, LAST)
    mean_tip = np.asarray(list(tips.values())).mean(axis=0)
    endpoint = _between(np.asarray(FAR), mean_tip, _english_length(english.f))
    english.apply(arrows['english'], 'mean', FAR, endpoint, mean=True, full=full)

    for tr in arrows.values():
        a, b = tr.keys[0], tr.keys[-1]
        if a.frame > 1:
            tr.keys.insert(0, a._replace(frame=1, visible=False, shaft_visible=False))
        if b.frame < LAST:
            tr.keys.append(b._replace(frame=LAST, visible=False, shaft_visible=False))
    return arrows
