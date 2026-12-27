"""Drawn opacity: the ONE visibility model every picture check consumes
(KIT-DRAWN-OPACITY, Dec 26 2026; redesign after REV-U3-TEXT-OVERLAP-CHECK-2).

Why: check_text_overlap kept a private model, open = min(scale/full,
object-colour alpha). GEN dissolves do not use object-colour alpha --
kit/fades.py drives material alpha from the `sz_fade` property (keying
per-object colour alpha was the retired shortcut) -- and measured on the
live dumps, object-colour alpha is constant 1.0 on every present frame of
all 16 Unit 2 GEN texts and all 182 v6 FONT objects. So a text dissolving
via sz_fade read fully drawn (false overlap/ordering fail) and a card
dissolved out under a still-visible text read open (false pass,
screenshot-11 class). check_label_inframe had the same gap (presence
only). One shared function, built from the pipeline's own sources, so a
new fade mechanism changes this file, not every check:

  drawn_opacity = presence x scale_fraction x (1 - clamp(sz_fade))

  presence        dump pres (keyed CONSTANT hide_render, asset_place
                  .add_presence): 1 shown, 0 hidden. 255 (key absent
                  that frame) is refused by name, never read as either.
  scale_fraction  min(|mw column X| / full_x, |mw column Y| / full_y):
                  BOTH axes (a y-only card grow is read), full_* the
                  SETTLED world scale per axis -- the modal present-frame
                  scale in the dump, never the pulse peak (Unit 2 'twice'
                  pulses to 1.042; full_scale=max made its settled open
                  0.96 while its card read 1.0). A caller may declare
                  full_scale (its settled size from the spec) instead of
                  deriving it; a pulse peak declared as full is then the
                  caller's stated input, not a silent default.
  sz_fade         the fade group's CONTROL value, read from the evaluated
                  dump channel look|obj-prop|<control>|["sz_fade"]|0
                  (gen_proof_dump --look auto). Member -> control comes
                  from the kit/fades spec (spec/fades.json groups; the
                  control itself maps to itself; 'children_recursive'
                  expands through a caller-supplied parents map and is
                  refused by name without one -- the dump records no
                  parents). An element in a fade group whose control
                  channel is absent from the dump is refused by name,
                  never read as solid. A judged element carrying its own
                  sz_fade channel but declared in no fade group is also
                  refused by name: something fades it that the spec does
                  not declare, so its opacity cannot be judged from the
                  declared source. The material clamps sz_fade to [0, 1]
                  (kit/fades ensure_fade_material: Math ADD use_clamp),
                  so the factor is 1 - clamp(sz_fade, 0, 1).

Object-colour alpha (col.f32) is deliberately NOT an input: the GEN
renderer does not fade through it. A dump whose fades live only in
colour alpha (FIX1-style) is not a GEN dump and must not be judged by
these checks; that is a named limit, not a silent read.

Not covered (job boundary): compositor-level fades, true half_extents.
check_screen_floors and gate_u3_gen still read colour alpha directly;
moving them onto this module is a between-units job, not wired here
(pipeline freeze, Hadi Dec 25 21:19: nothing new in front of Blender,
the build, the draft or delivery mid-unit).

Plain Python + numpy only for DumpOpacity series extraction. Consumers:
unit3-build/check_text_overlap.py (table builder),
unit3-build/check_label_inframe.py (drawn/readable/full-size frames),
unit2-build/check_fades.py (C2 opacity), unit2-build/gate_u2_gen.py
(channel naming + measured opacity).
"""
import math

PROP = 'sz_fade'


class DrawnOpacityError(ValueError):
    """Opacity cannot be judged from the declared sources; named, never
    silently read as solid or as gone."""


def channel_name(control):
    """Evaluated-dump channel carrying a fade control's sz_fade."""
    return 'look|obj-prop|%s|["%s"]|0' % (control, PROP)


def _num(v):
    return (isinstance(v, (int, float)) and not isinstance(v, bool)
            and math.isfinite(float(v)))


def fade_opacity(sz_fade, name='element', frame=None):
    """Material opacity factor of an sz_fade value: 1 - clamp(v, 0, 1),
    mirroring the clamped ADD node in kit/fades.ensure_fade_material.
    Non-finite / bool / non-numeric refuses by name (abs(nan) comparisons
    are False, so a NaN must never slip through as solid)."""
    if not _num(sz_fade):
        raise DrawnOpacityError(
            '%s%s: sz_fade %r (%s) is not a finite number'
            % (name, '' if frame is None else ' f%s' % frame, sz_fade,
               type(sz_fade).__name__))
    return 1.0 - min(1.0, max(0.0, float(sz_fade)))


def fade_control_map(spec, parents=None):
    """{element name: fade control name} from a kit/fades spec dict.
    The control maps to itself; explicit members map to their control;
    'children_recursive' = control + every descendant in `parents`
    ({name: parent name|None}), refused by name when parents is absent.
    An element claimed by two different controls refuses by name (one
    driver wins in Blender; the spec must say which). spec=None -> {}
    (no declared fades; DumpOpacity then refuses any judged element
    that carries an sz_fade channel)."""
    if spec is None:
        return {}
    if not isinstance(spec, dict) or not isinstance(spec.get('groups'),
                                                     list):
        raise DrawnOpacityError(
            'fades spec %r is not an object with a groups list'
            % (type(spec).__name__,))
    out = {}
    for g in spec['groups']:
        if not isinstance(g, dict):
            raise DrawnOpacityError('fade group %r is not an object' % (g,))
        gid, control, members = g.get('id'), g.get('control'), \
            g.get('members')
        if not (isinstance(control, str) and control.strip()):
            raise DrawnOpacityError(
                'fade group %r: control %r is not a non-empty string'
                % (gid, control))
        if members == 'children_recursive':
            if not isinstance(parents, dict):
                raise DrawnOpacityError(
                    'fade group %r (%s): members children_recursive needs '
                    'a parents map to expand; the dump records no parents, '
                    'refusing to guess membership' % (gid, control))
            names = [control]
            for n in parents:
                q, seen = parents.get(n), set()
                while q is not None and q not in seen:
                    if q == control:
                        names.append(n)
                        break
                    seen.add(q)
                    q = parents.get(q)
        elif isinstance(members, list) and members and all(
                isinstance(m, str) and m.strip() for m in members):
            names = list(members)
        else:
            raise DrawnOpacityError(
                'fade group %r (%s): members %r is not children_recursive '
                'or a non-empty list of names' % (gid, control, members))
        for n in [control] + names:
            prev = out.get(n)
            if prev is not None and prev != control:
                raise DrawnOpacityError(
                    '%r is in fade groups of two controls (%r and %r): '
                    'one sz_fade driver wins in Blender, the spec must '
                    'declare which' % (n, prev, control))
            out[n] = control
    return out


def settled_scale(values):
    """Settled scale from present-frame scale values: the modal value
    (largest cluster within 0.5% relative; ties take the larger cluster
    median, the full size reached), never the pulse peak and never a
    mean a long grow drags down. Returns 0.0 when no positive value."""
    vals = sorted(float(v) for v in values
                  if _num(v) and float(v) > 0)
    if not vals:
        return 0.0
    clusters = [[vals[0]]]
    for v in vals[1:]:
        if v <= clusters[-1][-1] * 1.005:
            clusters[-1].append(v)
        else:
            clusters.append([v])
    best = max(clusters, key=lambda c: (len(c), c[len(c) // 2]))
    return best[len(best) // 2]


def _full_pair(full_scale, name):
    if _num(full_scale):
        pair = (float(full_scale), float(full_scale))
    elif (isinstance(full_scale, (list, tuple)) and len(full_scale) == 2
          and all(_num(v) for v in full_scale)):
        pair = (float(full_scale[0]), float(full_scale[1]))
    else:
        raise DrawnOpacityError(
            '%s: full_scale %r is not a positive number or [full_x, '
            'full_y]' % (name, full_scale))
    if pair[0] < 0 or pair[1] < 0 or (pair[0] == 0 and pair[1] == 0):
        raise DrawnOpacityError(
            '%s: full_scale %r has no positive axis' % (name, full_scale))
    return pair


def scale_fraction(scales, full_scale, name='element', frame=None):
    """min(sx/full_x, sy/full_y): both axes, so a y-only grow reads.
    An axis whose settled scale is 0 (a flat element, present scale 0
    on every frame) does not constrain; a present scale above a zero
    settled axis refuses by name (the settled derivation missed it)."""
    if not (isinstance(scales, (list, tuple)) and len(scales) == 2
            and all(_num(v) and float(v) >= 0 for v in scales)):
        raise DrawnOpacityError(
            '%s%s: scales %r are not two finite non-negative numbers'
            % (name, '' if frame is None else ' f%s' % frame, scales))
    fx, fy = _full_pair(full_scale, name)
    ratios = []
    for axis, s, f in (('x', float(scales[0]), fx),
                       ('y', float(scales[1]), fy)):
        if f == 0:
            if s > 0:
                raise DrawnOpacityError(
                    '%s%s: %s scale %g but settled full_%s is 0'
                    % (name, '' if frame is None else ' f%s' % frame,
                       axis, s, axis))
            continue
        ratios.append(s / f)
    return min(ratios) if ratios else 0.0


_ELEMENT_KEYS = {'name', 'pres', 'scales', 'full_scale', 'scale_fraction',
                 'sz_fade'}


def drawn_opacity(element, frame):
    """Drawn opacity of one element on one frame.

    element: {'name': str, 'pres': 0|1,
              'scales': (sx, sy) + 'full_scale': scalar|[fx, fy]
              -- or 'scale_fraction': float (already both-axes),
              'sz_fade': float|None (None = no fade group)}
    Unknown keys refuse by name: object-colour alpha ('alpha',
    'col_alpha') is not an input of the GEN pipeline and must not
    re-enter as a private visibility model. frame is the frame number,
    named in refusals."""
    if not isinstance(element, dict):
        raise DrawnOpacityError('element %r is not an object' % (element,))
    name = element.get('name')
    if not (isinstance(name, str) and name.strip()):
        raise DrawnOpacityError('element name %r is not a non-empty '
                                'string' % (name,))
    unknown = sorted(set(element) - _ELEMENT_KEYS)
    if unknown:
        raise DrawnOpacityError(
            '%s f%s: unknown element keys %r (drawn opacity reads '
            'presence, both-axes scale and sz_fade only; object-colour '
            'alpha is not a GEN fade source)' % (name, frame, unknown))
    pres = element.get('pres')
    if isinstance(pres, bool) or pres not in (0, 1):
        raise DrawnOpacityError(
            '%s f%s: pres %r is not 0 or 1 (255 = key absent that frame '
            'is not presence)' % (name, frame, pres))
    if pres == 0:
        return 0.0
    if 'scale_fraction' in element:
        frac = element['scale_fraction']
        if not _num(frac) or float(frac) < 0:
            raise DrawnOpacityError(
                '%s f%s: scale_fraction %r is not a finite non-negative '
                'number' % (name, frame, frac))
        frac = float(frac)
    elif 'scales' in element and 'full_scale' in element:
        frac = scale_fraction(element['scales'], element['full_scale'],
                              name, frame)
    else:
        raise DrawnOpacityError(
            '%s f%s: element declares neither scale_fraction nor '
            'scales+full_scale; scale is part of drawn opacity, refusing '
            'to assume full size' % (name, frame))
    sz = element.get('sz_fade')
    factor = 1.0 if sz is None else fade_opacity(sz, name, frame)
    return frac * factor


class DumpOpacity:
    """Drawn-opacity series for named elements of an evaluated dump
    (gen_proof_dump format), resolving sz_fade through the fades spec.

    DumpOpacity(header, arrays, fades_spec=None, parents=None):
      header: parsed LABEL.json (keys, frames, channels, ...)
      arrays: {'pres': (F,N), 'mw': (F,N,12)|(F,N,3,4), 'ch': (F,C)}
    or DumpOpacity(dump) with dump a dict carrying keys/frames/channels
    plus mw/pres/ch arrays (check_label_inframe.load_dump shape).
    """

    def __init__(self, header, arrays=None, fades_spec=None,
                 parents=None):
        if arrays is None:
            arrays = {k: header.get(k) for k in ('pres', 'mw', 'ch')}
        keys = header.get('keys')
        if not (isinstance(keys, list) and keys
                and all(isinstance(k, str) and k for k in keys)):
            raise DrawnOpacityError('dump keys is not a non-empty list '
                                    'of names')
        if len(set(keys)) != len(keys):
            raise DrawnOpacityError('dump keys contain duplicates; an '
                                    'element could read the wrong copy')
        frames = header.get('frames')
        if not (isinstance(frames, list) and len(frames) == 2
                and all(isinstance(f, int) and not isinstance(f, bool)
                        for f in frames) and frames[0] <= frames[1]):
            raise DrawnOpacityError('dump frames %r is not [start, end]'
                                    % (frames,))
        channels = header.get('channels')
        if not (isinstance(channels, list)
                and all(isinstance(c, str) for c in channels)):
            raise DrawnOpacityError('dump channels is not a list of '
                                    'names')
        if len(set(channels)) != len(channels):
            raise DrawnOpacityError('dump channels contain duplicates')
        self.keys = keys
        self.index = {k: i for i, k in enumerate(keys)}
        self.channels = {c: i for i, c in enumerate(channels)}
        self.f0, self.f1 = frames
        self.n_frames = self.f1 - self.f0 + 1
        self.arrays = arrays
        self.controls = fade_control_map(fades_spec, parents)
        self.has_spec = fades_spec is not None

    def _column(self, field, i):
        """One object's column, read in sequential frame chunks (column
        slicing a frame-major memmap thrashes; measured 117 s)."""
        import numpy as np
        arr = self.arrays.get(field)
        if arr is None:
            raise DrawnOpacityError('dump arrays lack %r' % field)
        shape = np.shape(arr)
        if field == 'mw':
            if shape == (self.n_frames, len(self.keys), 12):
                arr = arr.reshape(self.n_frames, len(self.keys), 3, 4)
            elif shape != (self.n_frames, len(self.keys), 3, 4):
                raise DrawnOpacityError(
                    'dump mw shape %s != (%d, %d, 12|3x4)'
                    % (shape, self.n_frames, len(self.keys)))
        elif shape != (self.n_frames, len(self.keys)):
            raise DrawnOpacityError(
                'dump %s shape %s != (%d, %d)'
                % (field, shape, self.n_frames, len(self.keys)))
        out = np.empty((self.n_frames, 3, 4), dtype=np.float64) \
            if field == 'mw' else np.empty(self.n_frames, dtype=np.int64)
        for s in range(0, self.n_frames, 256):
            e = min(self.n_frames, s + 256)
            out[s:e] = np.asarray(arr[s:e], dtype=out.dtype)[:, i] \
                if field == 'mw' else np.asarray(arr[s:e])[:, i]
        return out

    def _channel(self, chan):
        import numpy as np
        arr = self.arrays.get('ch')
        if arr is None:
            raise DrawnOpacityError('dump arrays lack %r' % 'ch')
        if np.shape(arr) != (self.n_frames, len(self.channels)):
            raise DrawnOpacityError(
                'dump ch shape %s != (%d, %d)'
                % (np.shape(arr), self.n_frames, len(self.channels)))
        j = self.channels[chan]
        out = np.empty(self.n_frames, dtype=np.float64)
        for s in range(0, self.n_frames, 256):
            e = min(self.n_frames, s + 256)
            out[s:e] = np.asarray(arr[s:e], dtype=np.float64)[:, j]
        return out

    def series(self, name, full_scale=None):
        """(opacity, settled_full_scale [fx, fy], pres) per dump frame.

        full_scale None derives the settled (modal) scale per axis from
        present frames; a declared full_scale is the caller's settled
        size. Refuses by name: element absent, pres outside {0,1},
        non-finite matrix/sz_fade on present frames, fade-group element
        whose control channel is missing, element with an sz_fade
        channel declared in no fade group."""
        import numpy as np
        if name not in self.index:
            raise DrawnOpacityError('%r not in dump keys' % (name,))
        i = self.index[name]
        pres = self._column('pres', i)
        bad = np.where((pres != 0) & (pres != 1))[0]
        if len(bad):
            j = int(bad[0])
            raise DrawnOpacityError(
                '%r pres f%d is %d, not 0/1 (255 = key absent that '
                'frame is not presence)' % (name, self.f0 + j, pres[j]))
        mw = self._column('mw', i)               # (F,3,4)
        on = pres == 1
        if on.any() and not np.all(np.isfinite(mw[on])):
            j = int(np.argmax(~np.isfinite(mw[on]).all(axis=(1, 2))))
            raise DrawnOpacityError(
                '%r matrix has non-finite values on present frames '
                '(first f%d)' % (name, self.f0 + int(np.where(on)[0][j])))
        scales = np.linalg.norm(mw[:, :, :2], axis=1)   # (F,2) |col X|,|col Y|
        if full_scale is None:
            full = [settled_scale(scales[on, 0]),
                    settled_scale(scales[on, 1])]
            if full == [0.0, 0.0]:
                # Present only at scale 0 (or never present): drawn
                # opacity is 0 on every frame whatever full size is.
                return [0.0] * self.n_frames, full, [int(p) for p in pres]
        else:
            full = list(_full_pair(full_scale, name))
        control = self.controls.get(name)
        sz = None
        if control is not None:
            chan = channel_name(control)
            if chan not in self.channels:
                raise DrawnOpacityError(
                    '%r is in fade group of control %r but the dump has '
                    'no channel %r: refusing to read a faded element as '
                    'solid' % (name, control, chan))
            sz = self._channel(chan)
            if on.any() and not np.all(np.isfinite(sz[on])):
                j = int(np.where(on)[0][
                    int(np.argmax(~np.isfinite(sz[on])))])
                raise DrawnOpacityError(
                    '%r sz_fade (control %r) is not finite at f%d'
                    % (name, control, self.f0 + j))
        elif channel_name(name) in self.channels:
            raise DrawnOpacityError(
                '%r carries sz_fade channel %r but is declared in no '
                'fade group%s: something fades it that the declared '
                'source does not name, refusing to judge its opacity'
                % (name, channel_name(name),
                   '' if self.has_spec else
                   ' (no fades spec was supplied)'))
        opacity = []
        for j in range(self.n_frames):
            opacity.append(drawn_opacity(
                {'name': name, 'pres': int(pres[j]),
                 'scales': (float(scales[j, 0]), float(scales[j, 1])),
                 'full_scale': full,
                 'sz_fade': None if sz is None else float(sz[j])},
                self.f0 + j))
        return opacity, full, [int(p) for p in pres]
