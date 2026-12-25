"""Fades (dissolve exits / entrances) in ONE view layer: shared material alpha driven by one control per fade group.
U2-FADES-KIT, Dec 25 2026. Method: unit2-build/DISSOLVE-METHOD.md (reviewed research U2-DISSOLVE-RESEARCH).

Why: FIX1's dissolve (opening/dissolve.py) rendered a second view layer of 594 'Clear plate' copies on all 2,748 frames
and mixed it in the compositor; it also keyed hide_viewport and per-object colour alpha. That is the shortcut.
Right way (sources in DISSOLVE-METHOD.md):
  - Blender 4.3 manual, Attribute node: type INSTANCER reads a custom property on the instancer, falling back to the
    object itself -> the instancing empty (or the object) carries ONE property `sz_fade` (0 solid, 1 gone).
  - Each fadeable material mixes its surface with a white Transparent BSDF, factor = clamp(attr + 0). A missing
    property reads 0 -> solid, so every unit without the property renders unchanged (same ADD-0 exposure idea as the
    CRT inputs, kit/asset_place.expose_param).
  - Cycles treats a partly transparent surface as letting that share of shadow rays through, so the contact shadow
    fades with the object: no second layer needed.
  - Presence only through asset_place.add_presence (keyed CONSTANT hide_render), never hide_viewport, never scale.
  - The shot keys only the control (rig_control precedent): 2 keys per event; members are instanced (Attribute
    Instancer) or driven 1:1 from the control (same driven-object-property path as the dictionary curve channels).

Curve (U2-FADES-C2-MEASURED, Dec 25 2026; corrected after REV-U2-FADES): the shipped Unit 2 was drawn by the FAST
renderer (opening/fast/__init__.py), which reads per-object colour alpha o.color[3]; motifs.fade() keyed that alpha as
2 Bezier keys with AUTO_CLAMPED handles. The compositor smoothstep in dissolve.py only fed the Cycles two-layer route, so
smoothstep is NOT the reference. Both shapes are one family: 2 keys with FLAT handles whose x-length is a ratio h of the
span (h = 1/3 is exactly smoothstep: x(u) = u, y(u) = 3u^2-2u^3; Blender's auto-clamped length is believed ~0.39 but that
formula is unverified, so it is never assumed). The ratio is FITTED from the measured FIX1 alpha in the evaluated dump
(fit_handle; export_fades_input writes the per-frame values) and stored per group in the spec (curve 'bezier_flat',
handle, handle_source). We set the handles explicitly (FREE), never AUTO_CLAMPED. check_fades C2 compares GEN against the
measured per-frame FIX1 alpha, never against a formula. Partial-amplitude fades (not 1<->0) are refused, not modelled.
Two same-kind events in a row on one control (exit, exit) are refused: the curve would ramp across the hold between them.

Spec members: 'children_recursive' = the control itself + every descendant (check_fades uses the same rule); an
explicit list names every faded object, including the control when it renders. Paths: 'instancer' (control instances
a linked collection; materials read sz_fade from it; presence on the empty) or 'driver' (members get 1:1 drivers;
presence on every renderable member, since hide_render is not inherited through parents).

Plain-Python parts (no bpy): SCHEMA, check_spec(), smoothstep(), fade_value(), events_from(), groups_from_fix1().
Blender parts import bpy lazily: ensure_fade_material(), key_fade(), drive_members(), apply_spec(), strip_old_dissolve().
"""
SCHEMA = 'sz-fades/1'
PROP = 'sz_fade'
PATH = '["%s"]' % PROP
EVENTS = 'sz_fade_events'          # flat int triplets [first, last, enter, ...] on the control (rebuilds its curve)
KINDS = ('exit', 'enter')
NODE = {'attr': 'SZ fade | attr', 'add': 'SZ fade | add0', 'mix': 'SZ fade | mix', 'tr': 'SZ fade | transparent'}


# ------------------------------------------------------------------ plain Python
def smoothstep(t):
    t = 0.0 if t < 0 else 1.0 if t > 1 else t
    return t * t * (3 - 2 * t)


HANDLE_SMOOTHSTEP = 1.0 / 3.0
HANDLE_RANGE = (0.02, 0.5)          # x-handle ratio; <= 0.5 keeps x(u) monotonic (Blender also clamps overlapping handles)


def bezier_flat(t, h=HANDLE_SMOOTHSTEP):
    """Normalised progress 0..1 of a 2-key Bezier with flat handles of x-length h*span at both keys, at time fraction t.
    x(u) = 3h u(1-u)^2 + 3(1-h) u^2(1-u) + u^3, y(u) = 3u^2 - 2u^3; solved for u by bisection (x monotonic for h<=0.5)."""
    t = 0.0 if t < 0 else 1.0 if t > 1 else t
    if abs(h - HANDLE_SMOOTHSTEP) < 1e-12:
        return smoothstep(t)
    lo, hi = 0.0, 1.0
    for _ in range(60):
        u = 0.5 * (lo + hi)
        x = 3 * h * u * (1 - u) ** 2 + 3 * (1 - h) * u * u * (1 - u) + u ** 3
        if x < t:
            lo = u
        else:
            hi = u
    u = 0.5 * (lo + hi)
    return 3 * u * u - 2 * u ** 3


def curve_handle(g):
    """Handle ratio of a spec group: 'smoothstep' = 1/3; 'bezier_flat' = its measured 'handle'."""
    return HANDLE_SMOOTHSTEP if g.get('curve', 'smoothstep') == 'smoothstep' else float(g['handle'])


def normalise_measured(alpha, kind):
    """Measured FIX1 opacity per span frame -> progress 0..1 (exit: 1 - alpha, enter: alpha). Refuses partial amplitude."""
    a0, a1 = float(alpha[0]), float(alpha[-1])
    want = (1.0, 0.0) if kind == 'exit' else (0.0, 1.0)
    assert abs(a0 - want[0]) < 1e-3 and abs(a1 - want[1]) < 1e-3, \
        ('partial-amplitude fade: levels %.4f -> %.4f, %s needs %s (not modelled; decide in U2-DISSOLVE)' % (a0, a1, kind, want))
    return [1.0 - a if kind == 'exit' else a for a in alpha]


def fit_handle(progress):
    """Least-max-error fit of the flat-handle ratio h to measured progress samples p[0..n] at t = i/n (span frames
    first..last). Returns (h, max_abs_residual). Grid then golden refine; derived from data, never from notes."""
    n = len(progress) - 1
    assert n >= 2, 'a fade span needs at least 3 frames to fit'
    ts = [i / float(n) for i in range(n + 1)]
    err = lambda h: max(abs(bezier_flat(t, h) - p) for t, p in zip(ts, progress))
    lo, hi = HANDLE_RANGE
    grid = [lo + (hi - lo) * i / 96.0 for i in range(97)]
    h0 = min(grid, key=err)
    a, b = max(lo, h0 - (hi - lo) / 96.0), min(hi, h0 + (hi - lo) / 96.0)
    g = (5 ** 0.5 - 1) / 2
    for _ in range(40):
        c, d = b - g * (b - a), a + g * (b - a)
        if err(c) < err(d):
            b = d
        else:
            a = c
    h = 0.5 * (a + b)
    return h, err(h)


def fade_value(events, f):
    """Evaluated sz_fade of a control at frame f from its events [(first, last, kind[, handle])], mirroring the curve
    key_fade writes (flat holds between events, flat-handle Bezier inside; handle default 1/3 = smoothstep). Before the
    first event: the value the first event starts at."""
    ev = sorted(events)
    if not ev:
        return 0.0
    v = 0.0 if ev[0][2] == 'exit' else 1.0
    for e in ev:
        a, b, k = e[:3]
        h = e[3] if len(e) > 3 else HANDLE_SMOOTHSTEP
        if f < a:
            return v
        s = bezier_flat((f - a) / float(b - a), h)
        if f <= b:
            return s if k == 'exit' else 1.0 - s
        v = 1.0 if k == 'exit' else 0.0
    return v


def events_from(flat):
    """[first, last, enter, ...] -> [(first, last, 'exit'|'enter')]  (FIX1 'dissolves' triplets use the same layout)."""
    flat = list(flat)
    assert len(flat) % 3 == 0, ('triplets expected', flat)
    return [(int(flat[i]), int(flat[i + 1]), 'enter' if int(flat[i + 2]) else 'exit') for i in range(0, len(flat), 3)]


def check_spec(spec):
    """Schema check of unit*-build/spec/fades.json. Returns list of problems (empty = OK)."""
    p = []
    if spec.get('schema') != SCHEMA:
        p.append('schema %r != %s' % (spec.get('schema'), SCHEMA))
    if spec.get('property', PROP) != PROP:
        p.append('property must be %s' % PROP)
    seen = set(); spans = {}
    for g in spec.get('groups', []):
        gid = g.get('id')
        if not gid or gid in seen:
            p.append('group id missing or duplicate: %r' % gid)
        seen.add(gid)
        for k in ('control', 'members', 'kind', 'first', 'last', 'curve', 'asset_type', 'reason'):
            if k not in g:
                p.append('%s: missing %s' % (gid, k))
        if g.get('kind') not in KINDS:
            p.append('%s: kind %r not exit|enter' % (gid, g.get('kind')))
        if not (isinstance(g.get('first'), int) and isinstance(g.get('last'), int) and g['first'] < g['last']):
            p.append('%s: first < last (ints) required' % gid)
        if g.get('curve') not in ('smoothstep', 'bezier_flat'):
            p.append('%s: curve must be bezier_flat (measured handle) or smoothstep (= handle 1/3)' % gid)
        if g.get('curve') == 'bezier_flat':
            h = g.get('handle')
            if not (isinstance(h, (int, float)) and HANDLE_RANGE[0] <= h <= HANDLE_RANGE[1]):
                p.append('%s: bezier_flat needs a numeric handle in %s' % (gid, HANDLE_RANGE))
            if len(str(g.get('handle_source', '')).strip()) < 8:
                p.append('%s: handle must say where it was measured (handle_source)' % gid)
        if len(str(g.get('reason', '')).strip()) < 8:
            p.append('%s: every fade needs its own reason (ExitPlan rule)' % gid)
        m = g.get('members')
        if not (m == 'children_recursive' or (isinstance(m, list) and m)):
            p.append('%s: members must be children_recursive or a non-empty list (from the dump)' % gid)
        if g.get('path', 'auto') not in ('auto', 'instancer', 'driver'):
            p.append('%s: path must be auto|instancer|driver' % gid)
        if isinstance(g.get('first'), int) and isinstance(g.get('last'), int):
            for a, b, other in spans.get(g.get('control'), []):
                if not (g['last'] < a or g['first'] > b):
                    p.append('%s: overlaps %s on the same control' % (gid, other))
            spans.setdefault(g.get('control'), []).append((g['first'], g['last'], gid))
    kinds = {}
    for g in spec.get('groups', []):
        if isinstance(g.get('first'), int) and g.get('kind') in KINDS:
            kinds.setdefault(g.get('control'), []).append((g['first'], g['kind'], g.get('id')))
    for c, ev in kinds.items():
        ev.sort()
        for (_, k0, i0), (_, k1, i1) in zip(ev, ev[1:]):
            if k0 == k1:
                p.append('%s then %s: two %s fades in a row on control %s (curve would ramp across the hold)' % (i0, i1, k0, c))
    return p


def same_kind_in_row(events):
    """[(first, last, kind, ...)] -> list of adjacent same-kind pairs (refused everywhere)."""
    ev = sorted(events)
    return [(x, y) for x, y in zip(ev, ev[1:]) if x[2] == y[2]]


def groups_from_fix1(objects):
    """Derive spec rows from a FIX1 dump {name: {'dissolves': [...], 'parent': name|None}}: group by event
    (first, last, kind) then by top-most ancestor that is itself faded by the same event (else the object).
    Rows still need asset_type/reason from the ExitPlan; nothing here is guessed beyond the dump."""
    by_ev = {}
    for n, o in objects.items():
        for e in events_from(o.get('dissolves', [])):
            by_ev.setdefault(e, set()).add(n)
    rows = []
    for (a, b, k), names in sorted(by_ev.items()):
        roots = {}
        for n in sorted(names):
            r = n; q = objects[n].get('parent')
            while q is not None and q in names:
                r = q; q = objects[q].get('parent')
            roots.setdefault(r, []).append(n)
        for r, mem in sorted(roots.items()):
            row = dict(id='F-%04d-%s' % (a, r.split('|')[-1].strip().replace(' ', '_')[:24]), control=r,
                       members=sorted(mem), kind=k, first=a, last=b, curve='TODO measured (bezier_flat)', hide_after=True,
                       asset_type='TODO', reason='TODO (ExitPlan reason)')
            fit = fit_group(objects, mem, (a, b, k))
            if fit:
                row.update(fit)
            rows.append(row)
    return rows


def measured_of(o, ev):
    """Measured per-frame FIX1 opacity [first..last] of one object for event (first, last, kind), or None."""
    for m in o.get('measured') or []:
        if (m['first'], m['last'], m['kind']) == tuple(ev):
            return m['alpha']
    return None


def fit_group(objects, members, ev):
    """Fit one handle ratio for a group from every member's measured alpha (pooled max error). None if any member
    lacks a measured curve or the fade is partial (the draft then keeps curve TODO and check_spec refuses it)."""
    curves = [measured_of(objects[n], ev) for n in members]
    if not curves or any(c is None for c in curves):
        return None
    try:
        prog = [normalise_measured(c, ev[2]) for c in curves]
    except AssertionError:
        return None
    h, _ = fit_handle(prog[0])
    n = len(prog[0]) - 1
    worst = max(abs(bezier_flat(i / float(n), h) - p[i]) for p in prog for i in range(n + 1))
    return dict(curve='bezier_flat', handle=round(h, 6),
                handle_source='fit to measured FIX1 alpha of %d member(s), max residual %.5f' % (len(prog), worst))


# ------------------------------------------------------------------ Blender (bpy imported lazily)
def ensure_fade_material(mat):
    """Idempotent. Insert Attribute(INSTANCER, sz_fade) -> Math ADD 0 (clamped) -> Mix Shader(surface, white
    Transparent) before the active Material Output's Surface. For LIBRARY materials run it in the asset library
    file (backup first), never per shot. Returns 'added' | 'present' | 'no-surface'."""
    nt = mat.node_tree
    if NODE['mix'] in nt.nodes:
        return 'present'
    out = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL' and getattr(n, 'is_active_output', True)), None)
    if out is None or not out.inputs['Surface'].links:
        return 'no-surface'
    link = out.inputs['Surface'].links[0]
    src = link.from_socket
    nt.links.remove(link)
    at = nt.nodes.new('ShaderNodeAttribute'); at.name = NODE['attr']
    at.attribute_type = 'INSTANCER'; at.attribute_name = PROP
    ad = nt.nodes.new('ShaderNodeMath'); ad.name = NODE['add']
    ad.operation = 'ADD'; ad.use_clamp = True; ad.inputs[1].default_value = 0.0
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); tr.name = NODE['tr']
    tr.inputs['Color'].default_value = (1.0, 1.0, 1.0, 1.0)
    mx = nt.nodes.new('ShaderNodeMixShader'); mx.name = NODE['mix']
    nt.links.new(at.outputs['Fac'], ad.inputs[0])
    nt.links.new(ad.outputs['Value'], mx.inputs['Fac'])
    nt.links.new(src, mx.inputs[1])            # Fac 0 -> the surface (solid)
    nt.links.new(tr.outputs['BSDF'], mx.inputs[2])  # Fac 1 -> transparent (gone)
    nt.links.new(mx.outputs['Shader'], out.inputs['Surface'])
    return 'added'


def _write_fade_curve(ctl, events, handles=None):
    import bpy
    ad = ctl.animation_data or ctl.animation_data_create()
    if ad.action is None:
        ad.action = bpy.data.actions.new(ctl.name + ' Action')
    fc = ad.action.fcurves.find(PATH, index=0) or ad.action.fcurves.new(PATH, index=0)
    keys = []
    ev = sorted(events)
    hs = list(handles) if handles is not None else [HANDLE_SMOOTHSTEP] * len(ev)
    assert len(hs) == len(ev), ('one handle ratio per event', ctl.name)
    for (a, b, k), r in zip(ev, hs):
        v0, v1 = (0.0, 1.0) if k == 'exit' else (1.0, 0.0)
        h = (b - a) * float(r)
        keys += [(a, v0, a - h, a + h), (b, v1, b - h, b + h)]
    kp = fc.keyframe_points
    kp.clear(); kp.add(len(keys))

    def setk(p, f, v, hl, hr):
        p.co = (float(f), v); p.interpolation = 'BEZIER'
        p.handle_left_type = 'FREE'; p.handle_right_type = 'FREE'
        p.handle_left = (float(hl), v); p.handle_right = (float(hr), v)   # flat, ratio h of span (1/3 = smoothstep)
    for p, k in zip(kp, keys):
        setk(p, *k)
    fc.extrapolation = 'CONSTANT'
    fc.update()
    for p, k in zip(sorted(kp, key=lambda p: p.co[0]), keys):   # update() must not move stored handles
        setk(p, *k)
    return fc


HANDLES = 'sz_fade_handles'        # float handle ratio per event, parallel to the sorted sz_fade_events


def key_fade(ctl, first, last, kind='exit', hide_after=True, carriers=None, handle=HANDLE_SMOOTHSTEP):
    """Key one fade event on a group CONTROL: 2 Bezier keys on ctl['sz_fade'] (+ events of earlier calls, merged,
    overlap refused) and presence through asset_place.add_presence on each carrier (default: the control itself,
    right for an instancer empty; pass the members for a driven local group, since hide_render isn't inherited).
    exit: shown through the fade, hidden from last+1.  enter: hidden until first-1, shown from first."""
    import asset_place as AP
    assert kind in KINDS and int(first) < int(last), (ctl.name, first, last, kind)
    first, last = int(first), int(last)
    assert HANDLE_RANGE[0] <= float(handle) <= HANDLE_RANGE[1], ('handle ratio out of range', ctl.name, handle)
    old = events_from(ctl.get(EVENTS, []))
    oh = list(ctl.get(HANDLES, [])) or [HANDLE_SMOOTHSTEP] * len(old)
    ev = [(a, b, k, float(h)) for (a, b, k), h in zip(sorted(old), oh)]
    for a, b, _, _h in ev:
        assert last < a or first > b, ('fade events overlap on one control', ctl.name, (a, b), (first, last))
    ev.append((first, last, kind, float(handle)))
    ev.sort()
    bad = same_kind_in_row(ev)
    assert not bad, ('two same-kind fades in a row on one control (curve would ramp across the hold)', ctl.name, bad)
    if ctl.get(PROP) is None:
        ctl[PROP] = 0.0
    ctl[EVENTS] = [x for a, b, k, _h in ev for x in (a, b, 1 if k == 'enter' else 0)]
    ctl[HANDLES] = [h for *_x, h in ev]
    _write_fade_curve(ctl, [e[:3] for e in ev], [e[3] for e in ev])
    if hide_after:
        keys = [(first, 0), (last + 1, 1)] if kind == 'exit' else [(first - 1, 1), (first, 0)]
        for c in (carriers if carriers is not None else [ctl]):
            AP.add_presence(c, keys)
    return first, last


def drive_members(ctl, members):
    """1:1 driver member['sz_fade'] <- ctl['sz_fade'] for members not reached through the instancer (unit-local
    objects, overrides of rigged parts made editable). Members carry NO sz_fade keys."""
    out = []
    for m in members:
        if m is ctl:
            continue
        assert m.library is None, ('driver target not editable (linked original)', m.name)
        if m.override_library is not None and m.override_library.is_system_override:
            m.override_library.is_system_override = False
        if m.get(PROP) is None:
            m[PROP] = 0.0
        ad = m.animation_data
        if ad is not None and ad.action is not None:
            fc = ad.action.fcurves.find(PATH, index=0)
            assert fc is None, ('member must not carry its own sz_fade keys', m.name)
        d = m.driver_add(PATH)
        drv = d.driver; drv.type = 'AVERAGE'
        while drv.variables:
            drv.variables.remove(drv.variables[0])
        v = drv.variables.new(); v.name = 'f'; v.type = 'SINGLE_PROP'
        v.targets[0].id_type = 'OBJECT'; v.targets[0].id = ctl; v.targets[0].data_path = PATH
        out.append(m.name)
    return out


def _members(ctl, g, resolve):
    if g['members'] == 'children_recursive':
        return list(getattr(ctl, 'children_recursive', []))
    return [resolve(n) for n in g['members']]


def apply_spec(spec, resolve):
    """Apply every group of a fades.json. resolve(name) -> object. path 'auto': instancer if the control instances
    a collection, else driver. Returns a report list."""
    probs = check_spec(spec)
    assert not probs, probs
    rep = []
    for g in spec['groups']:
        ctl = resolve(g['control'])
        path = g.get('path', 'auto')
        if path == 'auto':
            path = 'instancer' if getattr(ctl, 'instance_type', 'NONE') == 'COLLECTION' else 'driver'
        mem = _members(ctl, g, resolve)
        driven = drive_members(ctl, mem) if path == 'driver' else []
        carriers = [ctl] if path == 'instancer' else ([ctl] if getattr(ctl, 'type', 'EMPTY') != 'EMPTY' else []) + \
            [m for m in mem if m is not ctl and getattr(m, 'type', 'MESH') != 'EMPTY']
        key_fade(ctl, g['first'], g['last'], g['kind'], g.get('hide_after', True), carriers=carriers, handle=curve_handle(g))
        rep.append(dict(id=g['id'], path=path, members=len(mem), driven=len(driven), carriers=len(carriers)))
    return rep


def strip_old_dissolve(scene, keep_layer=None):
    """Guard for a scene DERIVED from FIX1 (build_unit makes a fresh scene, where this is a no-op): remove extra view
    layers, 'Clear plate |' copies, compositor Render Layers of removed layers (relinking the kept one to Composite),
    and per-object color[3] / hide_viewport F-curves. Returns counts."""
    import bpy
    keep = scene.view_layers[keep_layer] if keep_layer else scene.view_layers[0]
    gone = [vl.name for vl in list(scene.view_layers) if vl.name != keep.name]
    for n in gone:
        scene.view_layers.remove(scene.view_layers[n])
    plates = [o for o in list(scene.objects) if o.name.startswith('Clear plate |')]
    for o in plates:
        bpy.data.objects.remove(o, do_unlink=True)
    comp = 0
    nt = scene.node_tree if getattr(scene, 'use_nodes', False) else None
    if nt is not None:
        rl = [n for n in nt.nodes if n.type == 'R_LAYERS']
        kept = next((n for n in rl if n.layer == keep.name), None)
        dead = [n for n in rl if n is not kept]
        dead_names = {n.name for n in dead}
        # only mix nodes fed (directly) by a removed layer's Render Layers node; grade mixes etc. stay (REV-U2-FADES)
        mixes = [n for n in nt.nodes if n.type in ('MIX_RGB', 'ALPHAOVER', 'MIX') and any(
            l.from_node.name in dead_names for i in n.inputs for l in i.links)]
        # Bypass, don't just delete (REV-U2-FADES-2): each removed mix hands its KEPT input (the source that is not a
        # removed node) to every socket the mix fed, e.g. a colour-grade mix that feeds Composite. Chains of removed
        # mixes resolve through to the surviving source. Then the nodes go (Blender drops their links).
        # IMAGE inputs only (REV-U2-STRIP): MixRGB/AlphaOver input 0 is Fac, Mix's is Factor; a linked Fac (Value/Time
        # node) is a normal way to animate a mix and must never be wired into Composite as the picture. A socket
        # carries the picture iff it is not Fac/Factor and, when Blender reports a type, that type is RGBA.
        removed = {n.name for n in dead + mixes}
        mix_by = {n.name: n for n in mixes}
        def image_input(i):
            return i.name not in ('Fac', 'Factor') and getattr(i, 'type', 'RGBA') == 'RGBA'
        def kept_src(m, seen=()):
            for i in m.inputs:
                if not image_input(i):
                    continue
                for l in i.links:
                    fn = l.from_node
                    if fn.name not in removed:
                        return l.from_socket
                    if fn.name in mix_by and fn.name not in seen:
                        r = kept_src(fn, seen + (m.name,))
                        if r is not None:
                            return r
            return None
        rewire = []
        for m in mixes:
            outs = [l.to_socket for l in list(nt.links)
                    if l.from_node is m and l.to_node.name not in removed]
            if not outs:
                continue
            src = kept_src(m)
            if src is None:      # never drop a surviving link silently; raise before any node is removed
                raise ValueError('strip_old_dissolve: dissolve mix %r feeds %s but no image source survives '
                                 '(both image inputs come from removed nodes); refusing to drop the link'
                                 % (m.name, ', '.join(sorted({d.node.name for d in outs}))))
            rewire += [(src, dst) for dst in outs]
        for n in dead + mixes:
            nt.nodes.remove(n); comp += 1
        for src, dst in rewire:
            nt.links.new(src, dst)
        cmp_ = next((n for n in nt.nodes if n.type == 'COMPOSITE'), None)
        if kept is not None and cmp_ is not None and not cmp_.inputs['Image'].links:
            nt.links.new(kept.outputs['Image'], cmp_.inputs['Image'])
    curves = 0
    for o in scene.objects:
        ad = o.animation_data
        if ad is None or ad.action is None:
            continue
        for fc in list(ad.action.fcurves):
            if (fc.data_path == 'color' and fc.array_index == 3) or fc.data_path == 'hide_viewport':
                ad.action.fcurves.remove(fc); curves += 1
    return dict(view_layers_removed=gone, clear_plates=len(plates), compositor_nodes=comp, curves_removed=curves)
