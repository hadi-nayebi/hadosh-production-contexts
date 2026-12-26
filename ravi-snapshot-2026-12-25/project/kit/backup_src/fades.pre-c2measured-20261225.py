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

Curve: FIX1's compositor factor is smoothstep s(t) = t*t*(3-2t), t = (f-first)/(last-first). Two Bezier keys with FLAT
handles placed at exactly 1/3 and 2/3 of the span reproduce it EXACTLY (cubic Bernstein form: x(u) = u, y(u) = 3u^2-2u^3).
We set those handles explicitly (FREE) instead of relying on AUTO_CLAMPED, whose handle length is Blender's choice.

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


def fade_value(events, f):
    """Evaluated sz_fade of a control at frame f from its events [(first, last, kind)], mirroring the curve key_fade
    writes (flat holds between events, smoothstep inside). Before the first event: the value the first event starts at."""
    ev = sorted(events)
    if not ev:
        return 0.0
    v = 0.0 if ev[0][2] == 'exit' else 1.0
    for a, b, k in ev:
        if f < a:
            return v
        s = smoothstep((f - a) / float(b - a))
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
        if g.get('curve') != 'smoothstep':
            p.append('%s: curve must be smoothstep (FIX1 compositor curve)' % gid)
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
    return p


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
            rows.append(dict(id='F-%04d-%s' % (a, r.split('|')[-1].strip().replace(' ', '_')[:24]), control=r,
                             members=sorted(mem), kind=k, first=a, last=b, curve='smoothstep', hide_after=True,
                             asset_type='TODO', reason='TODO (ExitPlan reason)'))
    return rows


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


def _write_fade_curve(ctl, events):
    import bpy
    ad = ctl.animation_data or ctl.animation_data_create()
    if ad.action is None:
        ad.action = bpy.data.actions.new(ctl.name + ' Action')
    fc = ad.action.fcurves.find(PATH, index=0) or ad.action.fcurves.new(PATH, index=0)
    keys = []
    for a, b, k in sorted(events):
        v0, v1 = (0.0, 1.0) if k == 'exit' else (1.0, 0.0)
        h = (b - a) / 3.0
        keys += [(a, v0, a - h, a + h), (b, v1, b - h, b + h)]
    kp = fc.keyframe_points
    kp.clear(); kp.add(len(keys))

    def setk(p, f, v, hl, hr):
        p.co = (float(f), v); p.interpolation = 'BEZIER'
        p.handle_left_type = 'FREE'; p.handle_right_type = 'FREE'
        p.handle_left = (float(hl), v); p.handle_right = (float(hr), v)   # flat, 1/3 span: exact smoothstep
    for p, k in zip(kp, keys):
        setk(p, *k)
    fc.extrapolation = 'CONSTANT'
    fc.update()
    for p, k in zip(sorted(kp, key=lambda p: p.co[0]), keys):   # update() must not move stored handles
        setk(p, *k)
    return fc


def key_fade(ctl, first, last, kind='exit', hide_after=True, carriers=None):
    """Key one fade event on a group CONTROL: 2 Bezier keys on ctl['sz_fade'] (+ events of earlier calls, merged,
    overlap refused) and presence through asset_place.add_presence on each carrier (default: the control itself,
    right for an instancer empty; pass the members for a driven local group, since hide_render isn't inherited).
    exit: shown through the fade, hidden from last+1.  enter: hidden until first-1, shown from first."""
    import asset_place as AP
    assert kind in KINDS and int(first) < int(last), (ctl.name, first, last, kind)
    first, last = int(first), int(last)
    ev = events_from(ctl.get(EVENTS, []))
    for a, b, _ in ev:
        assert last < a or first > b, ('fade events overlap on one control', ctl.name, (a, b), (first, last))
    ev.append((first, last, kind))
    ev.sort()
    if ctl.get(PROP) is None:
        ctl[PROP] = 0.0
    ctl[EVENTS] = [x for a, b, k in ev for x in (a, b, 1 if k == 'enter' else 0)]
    _write_fade_curve(ctl, ev)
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
        key_fade(ctl, g['first'], g['last'], g['kind'], g.get('hide_after', True), carriers=carriers)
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
        for n in list(nt.nodes):
            if (n.type == 'R_LAYERS' and n is not kept) or n.type in ('MIX_RGB', 'ALPHAOVER', 'MIX'):
                nt.nodes.remove(n); comp += 1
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
