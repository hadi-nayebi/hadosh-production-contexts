"""U2-SPEC round-trip proof: the layered Unit 2 spec reproduces FIX1 on every frame 1-2748,
except the differences listed in spec/intended-differences.json. Pure Python, no Blender.
Writes unit2-build/proof/roundtrip.json; exit 1 on FAIL.

Checks
 A. every spec anim/look/static channel vs its FIX1 F-curve, every frame (P1 build keys
    compared shifted; P1 keys must all sit in the retimed build window f15-43)
 B. composition: layout + anim world matrices vs evaluated dump mw, every frame, kept objects
 C. presence runs vs evaluated pres + world scale (run-encoding proof; P1 run STARTS shifted
    -24 f, run ends at FIX1 frames -- visible to f1511, hidden from f1512)
 D. dead colour alpha static values vs evaluated col alpha, every frame
 E. known-bads: a perturbed channel and a perturbed layout loc must FAIL A and B
 F. fades (U2-DISSOLVE): spec/fades.json is exactly the one real fade fades18.json
    classifies (walnut cover roll, 29 members, enter f1453-1468; the other 17 Fac
    intervals listed as no-GEN-fade, no second event), members = anim replaced_by
    owners = the control's layout children, path='driver' and hide_after=true exactly
    (REV-U2-DISSOLVE flag: the control is a plain EMPTY parent, not a collection
    instancer, and presence keys hidden until f1452 / shown from f1453), measured_alpha
    present with frames = the fade span, one finite alpha per frame, matching GEN
    opacity within 2e-6, and GEN opacity (1 - kit/fades.fade_value
    at the fitted handle) equals the evaluated dump colour alpha of every member on
    every frame 1-2748. Known-bads: a second fade event, frames shifted by 1, a
    dropped member, path instancer/auto/missing, hide_after false/missing, and
    measured_alpha perturbed/shifted/truncated/missing must all FAIL F. No
    fades-placeholder layer may remain.
 G. completeness by identity (REV-U2-SPEC item 3): every FIX1 object is exactly one of
    layout-kept / Clear-plate deleted / Unit-1-leftover deleted; every FIX1 F-curve is
    exactly one of spec anim/look/static / hide_render presence / Clear deleted / leftover
    deleted / compositor deleted, with no spec channel duplicated or invented; hide layer
    partitions the kept objects; assets group set == layout u2_props group set both ways
    (REV-U2-SPEC-2: deleting a whole group fails, not only a member) and every other
    layout group is accounted by name (static_set / rigged_assets:dictionary / unit_camera).
 I. flights (U2-FLIGHT-APEX + U2-FLIGHT-APEX-2): the 7 re-authored flights
    (flight_apex.FLIGHTS) rise >= 80 px above launch through the spec camera AND
    the whole element stays in frame: element top (origin y_px - head_px x grow
    factor, head_px = bound-box head at landing depth, depth-corrected per
    frame) >= 6 px on every flight frame (REV-U2-FLIGHT-APEX: origin-only
    measurement let 6 of 7 full-size cards clip the frame top). Scale 0.03 at
    launch and 1.0 at the apex, landing spot/frame = FIX1 evaluated, recorded
    gravity = smallest solve_arc gravity for that rise, launch world point =
    recorded origin_world, pre-launch held location = recorded origin_loc.
    A/B allow the difference only inside each flight window (location
    launch..land, scale launch-1..apex, composition launch..land-1 for the
    root subtree); pre-launch held origin moved by (origin_dy, origin_dz), so
    A/B shift the FIX1 reference by that recorded amount on pre-launch frames
    instead of excluding them. Outside the window FIX1 tolerance stands (so
    bounces after landing are proven unchanged). Companion objects (U2-12
    plaque, U2-FLIGHT-APEX-3) must fly rigid with their owner: world offset
    = parent-transformed rest_offset x grow factor within 1 px on every
    flight frame, companion scale = owner grow (REV-U2-FLIGHT-APEX-2: an
    independent companion arc slid the plaque 25 px against its print and
    the owner-only check passed it). Known-bads: dropping a flight
    from intended-differences, perturbing its gravity/head/origin shift,
    restoring the old origin-only arc (element top < 6 px), or restoring
    the independent-arc companion (rigidity error ~25 px) must FAIL.
 H. layer values vs reference: layout non-transform fields (type/parent/materials/modifiers/
    constraints/custom props/data/visibility flags) vs dump-FIX1, camera vs the FIX1 camera,
    render vs the FIX1 scene (one view layer + no compositor are the listed intended
    difference) and render layer/preset + assets layer/library/procedural vs their declared
    values in extract_spec.py (the builder links/renders/builds from exactly those fields),
    sound vs the U2-AUDIO kit proof, INDEX counts vs the layers.
 Known-bads G/H, each on a deep copy of the spec files as loaded: delete a channel, delete
    an object, perturb layout materials, camera lens, render fps, sound gain, delete an
    assets member, delete EACH assets group in turn, perturb assets library/procedural/
    layer and render preset/layer, delete/empty/perturb/string-type render
    scene_props (the field L0_render dereferences; U2-SPEC-RENDER-PROPS), delete a
    hide object, shift a P1 exit end -24 f, and delete/drop-a-group/perturb the
    assets animated_root (one override hierarchy at the asset root; without it
    per-group overrides duplicate shared ancestors, U2-BUILDER-DUP-OWNER, and
    every anim owner in an animated group must resolve to exactly one editable
    copy under check_expect.owner_resolution_problems)
    -- all must FAIL.
 Boundary: mpi/delta/rot_euler/instance_collection have no dump-FIX1 reference field, so H
    checks their shape/finiteness only; drivers/NLA are not in the keys dump and are not
    claimed here (dump acceptance covers compositor sources separately).
Tolerances: identity channels 1e-6 (float32 floor); decimated (U2-SPARSE-BAKED) 1e-5;
composition 5e-5 u (decimation 1e-5 through parent chains; ~0.01 px), P1 subtree excluded
on frames 1-100 (retime window). Vectorized F-curve evaluator proven against
kit/sparse_keys.eval_fcurve on sampled channels/frames before use.
"""
import copy, json, os, sys
import numpy as np

ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import sparse_keys as S  # noqa: E402
import fades as FD  # noqa: E402  (kit/fades.py plain-Python part)
import check_expect as X  # noqa: E402  (animated_root oracle + owner resolution)
import blend_census  # noqa: E402  (workshop-set census for the leftover rule)
import spec_eval as E  # noqa: E402  (hide plan, the builder's carrier set)
sys.path.insert(0, os.path.join(ROOT, 'unit2-build'))
import flight_apex as FA  # noqa: E402
import motion as MOT  # noqa: E402
P = lambda *a: os.path.join(ROOT, *a)
F0, F1 = 1, 2748
FR = np.arange(F0, F1 + 1, dtype=np.float64)
P1 = ['B009 | Traced baseline', 'Line | Datum', 'Line | Datum.001',
      'Registration | 2', 'Registration | 4', 'Registration | 8']
P1_SHIFT = -24
P1_BUILD_SPEC = (15, 43)   # retimed build window in spec frames (FIX1 f39-67)


def eval_keys(keys, frames=FR):
    """Vectorized Blender F-curve evaluation, CONSTANT extrapolation (all Unit 2 curves)."""
    if not keys:
        return np.zeros(len(frames))
    co = np.array([k['co'] for k in keys], float)
    hl = np.array([k['hl'] for k in keys], float)
    hr = np.array([k['hr'] for k in keys], float)
    ipo = [k['ipo'] for k in keys]
    out = np.empty(len(frames))
    idx = np.clip(np.searchsorted(co[:, 0], frames, side='right') - 1, 0, len(keys) - 1)
    out[:] = co[idx, 1]
    seg = (frames > co[0, 0]) & (frames < co[-1, 0]) & (idx < len(keys) - 1)
    if seg.any():
        i, f = idx[seg], frames[seg]
        x0, y0, x3, y3 = co[i, 0], co[i, 1], co[i + 1, 0], co[i + 1, 1]
        lin = np.array([ipo[j] == 'LINEAR' for j in i])
        con = np.array([ipo[j] == 'CONSTANT' for j in i])
        vals = y0.copy()
        if lin.any():
            vals[lin] = y0[lin] + (y3[lin] - y0[lin]) * (f[lin] - x0[lin]) / (x3[lin] - x0[lin])
        bez = ~(lin | con)
        if bez.any():
            j, fb = i[bez], f[bez]
            cx = np.stack([co[j, 0], hr[j, 0], hl[j + 1, 0], co[j + 1, 0]], 1)
            cy = np.stack([co[j, 1], hr[j, 1], hl[j + 1, 1], co[j + 1, 1]], 1)
            t = (fb - cx[:, 0]) / np.maximum(cx[:, 3] - cx[:, 0], 1e-12)
            for _ in range(12):  # Newton on cubic x(t); handles are x-monotone in this data
                mt = 1 - t
                x = mt**3 * cx[:, 0] + 3 * mt**2 * t * cx[:, 1] + 3 * mt * t**2 * cx[:, 2] + t**3 * cx[:, 3]
                dx = (3 * mt**2 * (cx[:, 1] - cx[:, 0]) + 6 * mt * t * (cx[:, 2] - cx[:, 1])
                      + 3 * t**2 * (cx[:, 3] - cx[:, 2]))
                t = np.clip(t - (x - fb) / np.where(np.abs(dx) < 1e-12, 1e-12, dx), 0, 1)
            mt = 1 - t
            vals[bez] = mt**3 * cy[:, 0] + 3 * mt**2 * t * cy[:, 1] + 3 * mt * t**2 * cy[:, 2] + t**3 * cy[:, 3]
        out[seg] = vals
    return out


def validate_fades(fades, f18, anim_owners, layout_children, intended, order):
    """F (structural part): problems list, empty = pass. Reference is fades18.json's
    classification (reviewed), never the spec's own claims."""
    p = list(FD.check_spec(fades))
    real = [iv for iv in f18['intervals'] if iv['status'] == 'real_fade']
    if len(real) != 1:
        p.append('fades18 classifies %d real fades, need exactly 1' % len(real))
        return p
    iv, groups = real[0], fades.get('groups', [])
    if len(groups) != 1:
        p.append('%d fade events in spec, need exactly 1 (the other 17 Fac intervals '
                 'get no GEN fade)' % len(groups))
        return p
    g = groups[0]
    if (g['first'], g['last'], g['kind']) != (iv['first'], iv['last'], iv['kind']):
        p.append('fade frames/kind %s != fades18 real fade %s'
                 % ((g['first'], g['last'], g['kind']), (iv['first'], iv['last'], iv['kind'])))
    if sorted(g['members']) != sorted(anim_owners):
        p.append('fade members != anim replaced_by=U2-DISSOLVE owners (%d vs %d)'
                 % (len(g['members']), len(anim_owners)))
    if sorted(g['members']) != sorted(layout_children.get(g['control'], [])):
        p.append('fade members != layout children of control %r' % g['control'])
    if len(g['members']) != iv['originals_with_alpha_fade']:
        p.append('%d fade members, fades18 measured %d originals with the alpha ramp'
                 % (len(g['members']), iv['originals_with_alpha_fade']))
    # REV-U2-DISSOLVE flag: builder-consumed fields validate_fades did not enforce.
    # path: control is a plain EMPTY parent of the 29 members (layout
    # instance_collection None), so members are driven 1:1; 'instancer' would
    # leave them undriven and 'auto'/missing leaves the choice undeclared.
    if g.get('path') != 'driver':
        p.append("fade path %r != 'driver' (control %r is not a collection instancer; "
                 'members must be driven 1:1)' % (g.get('path'), g['control']))
    # hide_after: enter presence is hidden until first-1, shown from first
    # (kit/fades.key_fade); false/missing must not silently change that.
    if g.get('hide_after') is not True:
        p.append('fade hide_after %r is not true (enter presence keys hidden until '
                 'f%d, shown from f%d)' % (g.get('hide_after'), iv['first'] - 1, iv['first']))
    # measured_alpha: the recorded measured ramp the handle was fitted to. Shape
    # exact, and values match the GEN opacity curve the builder draws within the
    # same 2e-6 float32 floor main F uses against the evaluated dump alpha, so
    # recorded measurement, spec curve and dump cannot drift apart pairwise.
    ma = fades.get('measured_alpha')
    if not isinstance(ma, dict):
        p.append('measured_alpha missing or not an object: %r' % (ma,))
    else:
        if ma.get('frames') != [iv['first'], iv['last']]:
            p.append('measured_alpha frames %r != fade span [%d, %d]'
                     % (ma.get('frames'), iv['first'], iv['last']))
        alpha = ma.get('alpha')
        span = iv['last'] - iv['first'] + 1
        if not (isinstance(alpha, list) and len(alpha) == span
                and all(isinstance(a, (int, float)) and not isinstance(a, bool)
                        and a == a and abs(a) != float('inf') and 0.0 <= a <= 1.0
                        for a in alpha)):
            p.append('measured_alpha alpha must be %d finite values in [0, 1], got %r'
                     % (span, alpha))
        else:
            ev = [(iv['first'], iv['last'], iv['kind'], FD.curve_handle(g))]
            worst = max(abs(a - (1.0 - FD.fade_value(ev, f)))
                        for f, a in zip(range(iv['first'], iv['last'] + 1), alpha))
            if worst > 2e-6:
                p.append('measured_alpha vs GEN opacity max diff %.3g (tol 2e-6)' % worst)
    want_no = [(x['first'], x['last'], x['kind'], x['status'])
               for x in f18['intervals'] if x['status'] != 'real_fade']
    got_no = [(x['first'], x['last'], x['kind'], x['status'])
              for x in fades.get('no_gen_fade', [])]
    if got_no != want_no:
        p.append('no_gen_fade list != the 17 non-real fades18 intervals')
    ids = {d['id']: d for d in intended['differences']}
    if ids.get('U2-DISSOLVE', {}).get('status') != 'applied':
        p.append('intended-differences has no applied U2-DISSOLVE entry')
    if any('PLACEHOLDER' in i for i in ids):
        p.append('intended-differences still carries a PLACEHOLDER entry')
    if 'fades' not in order or 'fades-placeholder' in order:
        p.append('INDEX order must list fades and not fades-placeholder: %s' % order)
    return p


def owner_map(inv):
    """Action -> (kind, owner, data), same derivation as extract_spec (dump-FIX1 inventory)."""
    owner = {}
    for o in inv['objects']:
        if o['anim']:
            owner[o['anim']['action']] = ('OBJECT', o['name'], None)
        dd = o['data'] or {}
        if dd.get('anim'):
            owner[dd['anim']['action']] = ('DATA', o['name'], dd.get('name'))
        sk = dd.get('shape_keys')
        if sk and sk.get('anim'):
            owner[sk['anim']['action']] = ('SHAPE_KEY', o['name'], dd.get('name'))
    for n, m in inv['materials'].items():
        if m['nodes']['anim']:
            owner[m['nodes']['anim']['action']] = ('MATERIAL', n, None)
    owner[inv['scene']['compositor_nodes']['anim']['action']] = ('COMPOSITOR', 'scene', None)
    return owner


def validate_spec(layers, inv, keys, audio, clear, leftover, census=None):
    """G/H: problems list, empty = pass. Reference is dump-FIX1 + keys-FIX1 + the audio proof,
    never the spec's own counts. layers = spec files as loaded (known-bads mutate copies).
    census = assets.library ID census for the channel-owner check; default is
    the spec contract census (check_expect.spec_contract_census: members +
    their layout materials). The live file census (kit/blend_census) is the
    build gate in kit/selftest_checks; the pre-fix live census (Size
    smaller/larger orphaned by extraction) is a known-bad below."""
    p = []
    anim, look, layout, hide = layers['anim'], layers['look'], layers['layout'], layers['hide']
    assets, camera, render, sound = layers['assets'], layers['camera'], layers['render'], layers['sound']
    objs = {o['name']: o for o in inv['objects']}
    kept = set(layout['objects'])
    # G objects: partition by identity, deleted categories named
    if kept & clear or kept & leftover or clear & leftover:
        p.append('object categories overlap')
    if kept | clear | leftover != set(objs):
        p.append('objects not accounted: missing %s extra %s'
                 % (sorted(set(objs) - kept - clear - leftover)[:5],
                    sorted(kept | clear | leftover - set(objs))[:5]))
    # H layout fields vs dump-FIX1 (non-transform included)
    for n, o in layout['objects'].items():
        ref = objs.get(n)
        if ref is None:
            continue
        for f in ('type', 'parent', 'parent_type', 'rot_mode', 'hide_render', 'hide_viewport',
                  'visible', 'cycles_vis', 'holdout', 'shadow_catcher', 'materials', 'mat_link',
                  'data', 'modifiers', 'constraints', 'custom_props'):
            if o.get(f) != ref.get(f):
                p.append('layout %s %s != FIX1' % (n, f))
        if o.get('collection') != ref['collections'][0][0]:
            p.append('layout %s collection != FIX1' % n)
        for f in ('loc', 'scale', 'color'):
            if max(abs(a - b) for a, b in zip(o[f], ref[f])) > 1e-6:
                p.append('layout %s %s != FIX1' % (n, f))
        mpi = o.get('mpi') or []
        if len(mpi) != 4 or any(len(r) != 4 or not all(np.isfinite(r)) for r in mpi):
            p.append('layout %s mpi not a finite 4x4' % n)
        if len(o.get('rot_euler') or []) != 3 or not all(np.isfinite(o['rot_euler'])):
            p.append('layout %s rot_euler bad' % n)
        if o.get('delta') is not None and sorted(o['delta']) != ['loc', 'rot', 'scale']:
            p.append('layout %s delta bad' % n)
        if o.get('instance_collection') is not None and not isinstance(o['instance_collection'], str):
            p.append('layout %s instance_collection bad' % n)
        if len(p) > 20:
            return p
    # G channels: every FIX1 curve exactly one category; spec identities exact, no duplicates
    owner = owner_map(inv)
    if set(owner) != set(keys['actions']):
        p.append('action owners incomplete vs keys dump')
    want_spec, cats = set(), dict(spec=0, presence=0, clear=0, leftover=0, compositor=0)
    for act, fcs in keys['actions'].items():
        kind, oname, _ = owner.get(act, ('?', '?', None))
        for fc in fcs:
            ident = (act, fc['path'], fc['index'])
            if kind == 'COMPOSITOR':
                cats['compositor'] += 1
            elif oname in clear:
                cats['clear'] += 1
            elif oname in leftover:
                cats['leftover'] += 1
            elif fc['path'] == 'hide_render':
                cats['presence'] += 1
            else:
                cats['spec'] += 1
                want_spec.add(ident)
    spec_chans = anim['channels'] + look['params'] + anim['static']
    got = [(c['action'], c['path'], c['index']) for c in spec_chans]
    if len(got) != len(set(got)):
        p.append('duplicate spec channels: %d entries, %d identities' % (len(got), len(set(got))))
    if set(got) != want_spec:
        p.append('spec channels != FIX1 accounted set: missing %s invented %s'
                 % (sorted(want_spec - set(got))[:5], sorted(set(got) - want_spec)[:5]))
    for c in spec_chans:
        if c.get('fix') == 'PACING-P1' and c.get('keys'):
            frames = [k['co'][0] for k in c['keys']]
            if not all(P1_BUILD_SPEC[0] <= f <= P1_BUILD_SPEC[1] for f in frames):
                p.append('P1 channel keys outside retimed build window %s: %s %s'
                         % (P1_BUILD_SPEC, c['owner'], frames))
    # G hide layer partitions kept; runs valid
    hide_names = set(hide['objects']) | set(hide.get('always_visible', [])) \
        | set(hide.get('always_hidden', []))
    if hide_names != kept:
        p.append('hide layer does not partition kept objects: missing %s extra %s'
                 % (sorted(kept - hide_names)[:5], sorted(hide_names - kept)[:5]))
    if len(hide['objects']) + len(hide.get('always_visible', [])) \
            + len(hide.get('always_hidden', [])) != len(hide_names):
        p.append('hide layer lists overlap')
    for n, v in hide['objects'].items():
        nxt = 1
        for a, b in v['runs']:
            if not (1 <= a <= b <= F1 and a >= nxt):
                p.append('hide runs bad for %s: %s' % (n, v['runs']))
                break
            nxt = b + 1
    # G assets groups == layout groups both ways (REV-U2-SPEC-2): the assets layer
    # carries exactly the u2_props:* layout groups; every other layout group is
    # accounted by name (static_set = sets layer, rigged_assets:dictionary =
    # assets.dictionary, unit_camera = camera layer), so deleting a whole group
    # or inventing one fails, not only deleting a member.
    by_group = {}
    for n, o in layout['objects'].items():
        by_group.setdefault(o['group'], set()).add(n)
    props_groups = {g for g in by_group if g.startswith('u2_props:')}
    if set(assets.get('groups', {})) != props_groups:
        p.append('assets group set != layout u2_props group set: missing %s extra %s'
                 % (sorted(props_groups - set(assets.get('groups', {}))),
                    sorted(set(assets.get('groups', {})) - props_groups)))
    if set(by_group) - props_groups != {'static_set', 'rigged_assets:dictionary',
                                         'unit_camera'}:
        p.append('layout groups outside assets not exactly static_set/dictionary/'
                 'unit_camera: %s' % sorted(set(by_group) - props_groups))
    animated_owners = {v[1] for v in owner.values() if v[0] == 'OBJECT'}
    for g, v in assets.get('groups', {}).items():
        if set(v['members']) != by_group.get(g, set()) \
                or len(v['members']) != len(set(v['members'])):
            p.append('assets group %s members != layout group' % g)
        # collection/animated are consumed by build_unit L2_assets (link target /
        # override-vs-link): compare both to their derivation (extract_spec layer 2),
        # or a perturbed collection links the wrong group and passes (REV-U2-SPEC-3).
        if v.get('collection') != 'U2 | ' + g.split(':', 1)[1].strip():
            p.append('assets group %s collection %r != derived' % (g, v.get('collection')))
        want_anim = sorted(n for n in by_group.get(g, set()) if n in animated_owners)
        if v.get('animated') != want_anim:
            p.append('assets group %s animated != members with actions' % g)
    if set(assets.get('dictionary', {}).get('members', [])) != by_group.get('rigged_assets:dictionary', set()):
        p.append('assets dictionary members != layout rigged group')
    # H assets builder inputs vs their declared values (extract_spec.py layer 2):
    # the builder links assets.library and builds every assets.procedural entry,
    # so a perturbed path or an invented procedural entry must fail here.
    for f, want in (('layer', 2), ('library', 'unit2-build/assets/u2_props.blend'),
                    ('procedural', [])):
        if assets.get(f) != want:
            p.append('assets %s != declared %r' % (f, want))
    if assets.get('dictionary', {}).get('library') != 'kit/assets/dictionary.blend':
        p.append('assets dictionary library != declared kit/assets/dictionary.blend')
    # G animated_root + owner resolution (U2-BUILDER-DUP-OWNER): build_unit
    # L2_assets overrides the declared root collection once; without it the
    # per-group overrides duplicate every shared ancestor (Printed surfaces
    # parents live in the 02.xx groups; GEN 08:02 Dec 25 2026 died on
    # 2 editable 'Assignment | canoe'). The declaration must name exactly
    # the animated groups (check_expect oracle, both ways) and every anim
    # owner in an animated group must resolve to exactly one editable copy
    # under the override model (members + layout ancestors per hierarchy).
    try:
        root_plan = X.animated_root_plan(assets)
    except AssertionError as e:
        root_plan = None
        p.append('assets animated_root declaration: %s' % (e,))
    if root_plan is None and 'animated_root' not in assets:
        p.append('assets animated_root missing: per-group overrides duplicate '
                 'shared ancestors')
    elif root_plan is not None and root_plan.get('collection') != 'U2 | props':
        p.append('assets animated_root collection %r != declared U2 | props'
                 % (root_plan.get('collection'),))
    anim_owners = [c['owner'] for c in anim['channels'] + anim['static']
                   if c.get('owner_kind') != 'MATERIAL']
    p += ['owner resolution: ' + prob
          for prob in X.owner_resolution_problems(assets, layout, anim_owners)]
    # G channel-owner census (U2-BUILDER-STATIC-OWNER): every anim/static/
    # look owner that must come from assets.library resolves to exactly one
    # ID in the census. GEN 08:33 Dec 25 2026 died in L4_anim on static
    # material owner 'Size | smaller' x0 -- extraction had replaced it on
    # Ink | smaller with SIZE's shared material, orphaning the glow
    # material (U2-77/U2-81; rest colour already the axis colour).
    if census is None:
        census = X.spec_contract_census(assets, layout)
    p += ['owner census: ' + prob for prob in X.channel_owner_census_problems(
        anim['channels'] + anim['static'] + look['params'],
        assets, layout, census)]
    # G builder resolution (U2-BUILDER-HIDE-CARRIER): every name build_unit
    # resolves, gated against contract censuses here (spec side) and the
    # live library censuses in kit/selftest_checks (file side). GEN 08:48
    # died in L4b_hide on hide carrier 'B006 | next step' x0 -- a Unit 1
    # leftover classified static_set by collection name but absent from
    # kit/workshop_set.blend; 'B001 | LLM'/'B007 | Google' shared the
    # misclassification and would have failed composition verify.
    sets = layers.get('sets') or {}
    by_group2 = {}
    for n, o in layout['objects'].items():
        by_group2.setdefault(o['group'], []).append(n)
    dict_members = by_group2.get('rigged_assets:dictionary', [])
    set_objs = by_group2.get('static_set', [])
    contract_sets = dict(
        objects=set_objs,
        materials=sorted({m for n in set_objs
                          for m in layout['objects'][n].get('materials') or []}),
        collections=['Workshop set'])
    contract_dict = dict(
        objects=dict_members + ['DICT | controls'],
        materials=[], collections=['Dictionary'])
    try:
        plan = E.hide_plan(hide, assets, sets, dict(replaces=[], strokes=[]),
                           set(dict_members), frame_end=F1)
    except Exception as e:
        plan = None
        p.append('builder resolution: hide plan failed: %s' % (e,))
    res_probs, _counts = X.builder_resolution(
        dict(assets=assets, sets=sets, layout=layout, anim=anim, look=look,
             camera=camera, hide_plan=plan, fades=layers.get('fades'),
             dictionary_rig=layers.get('dictionary_rig'), dash=None,
             pencil_ref=None, sound=sound, sound_files=set()),
        dict(assets=census, sets=contract_sets, dictionary=contract_dict))
    p += ['builder resolution: ' + prob for prob in res_probs]
    # H camera / render / sound vs reference
    sc = inv['scene']
    cam_ref = objs[sc['camera']]['data']
    if camera.get('object') != sc['camera']:
        p.append('camera object != FIX1 scene camera')
    for f in ('name', 'lens', 'sensor', 'type', 'clip', 'shift', 'dof'):
        if camera.get('data', {}).get(f) != cam_ref.get(f):
            p.append('camera data %s != FIX1' % f)
    # Every field kit/build_unit.py L0_render dereferences must be asserted here
    # (detector = consumption; scene_props was missing and the GEN build died on
    # KeyError in Blender, U2-SPEC-RENDER-PROPS): name, frame_start, frame_end,
    # look, exposure, gamma, film_transparent, world{name,color}, markers,
    # scene_props. frame_end is also read by hide/fades/verify. The remaining
    # entries (layer/preset/fps/resolution/percent/view_transform/motion_blur/
    # camera/fix1_*/view_layers/compositor) pin the declared render identity.
    want_props = {}
    for k in ('lead_frames', 'unit', 'preceding frames', 'fixes_dec24'):
        v = sc['custom_props'][k]
        want_props[k] = int(v) if isinstance(v, str) and v.lstrip('-').isdigit() else v
    for f, want in (('layer', 0),
                    ('preset', 'kit/render_preset.PRESET (Cycles, 3 samples, '
                               'filter 1.5 Blackman-Harris)'),
                    ('name', sc['name']), ('frame_start', inv['frames'][0]),
                    ('frame_end', inv['frames'][1]), ('fps', sc['fps']),
                    ('resolution', sc['res'][:2]), ('percent', sc['res'][2]),
                    ('view_transform', sc['view_transform']), ('look', sc['look']),
                    ('exposure', sc['exposure']), ('gamma', sc['gamma']),
                    ('film_transparent', sc['film_transparent']),
                    ('motion_blur', sc['motion_blur']), ('camera', sc['camera']),
                    ('markers', [[m[0], m[1]] for m in sc['markers']]),
                    ('fix1_view_layers', sc['view_layers']),
                    ('fix1_compositor', sc['compositor']), ('fix1_cycles', sc['cycles']),
                    ('view_layers', ['ViewLayer']), ('compositor', False),
                    ('scene_props', want_props)):
        if render.get(f) != want:
            p.append('render %s != reference %r' % (f, want))
    if render.get('world') != dict(name=inv['world']['name'], color=inv['world']['color'],
                                   use_nodes=inv['world']['use_nodes']):
        p.append('render world != FIX1 world')
    ak = audio['kit_log']
    mix = sound.get('mix', {})
    for f, want in (('score', ak['score']), ('frames', ak['frames']),
                    ('takes', [[t['take'], t['old']] for t in ak['takes']]),
                    ('score_offset', ak['offset']), ('gain', ak['gain']),
                    ('end_fade', ak['end_fade'])):
        if mix.get(f) != want:
            p.append('sound mix %s != U2-AUDIO proof' % f)
    # H INDEX counts vs layers; intended ids unique, P1 entry names the P1 objects
    counts = layers['index'].get('counts', {})
    for f, want in (('objects', len(objs)), ('kept', len(kept)),
                    ('anim_channels', len(anim['channels'])), ('static', len(anim['static'])),
                    ('look', len(look['params'])), ('hide_objects', len(hide['objects'])),
                    ('always_visible', len(hide.get('always_visible', []))),
                    ('always_hidden', len(hide.get('always_hidden', [])))):
        if counts.get(f) != want:
            p.append('INDEX counts %s %r != %r' % (f, counts.get(f), want))
    ids = [d['id'] for d in layers['intended']['differences']]
    if len(ids) != len(set(ids)):
        p.append('intended-differences ids duplicated')
    p1 = [d for d in layers['intended']['differences'] if d['id'] == 'PACING-P1']
    if len(p1) != 1 or p1[0].get('objects') != P1:
        p.append('intended PACING-P1 entry missing or objects differ')
    # I intended flights == flight_apex.FLIGHTS exactly (dropping/perturbing one fails)
    fl = [d for d in layers['intended']['differences'] if d['id'] == 'U2-FLIGHT-APEX']
    want_fl = FA.intended_entry()['flights']
    if len(fl) != 1 or fl[0].get('status') != 'applied' or fl[0].get('flights') != want_fl:
        p.append('intended U2-FLIGHT-APEX entry missing/not applied/flights differ')
    if 'U2-FLIGHT-APEX' in str(anim.get('pending', [])):
        p.append('anim pending still lists U2-FLIGHT-APEX')
    return p


def presence_problems(hide, expected):
    """C: spec presence (runs/always lists) vs expected visible arrays, by object identity."""
    bad = []
    for n, vis in expected.items():
        spec = np.zeros(F1, bool)
        if n in hide.get('always_visible', []):
            spec[:] = True
        elif n in hide['objects']:
            for a, b in hide['objects'][n]['runs']:
                spec[a - 1:b] = True
        if not (spec == vis).all():
            bad.append([n, int(np.count_nonzero(spec != vis))])
    return bad


def main():
    L = lambda n: json.load(open(P('unit2-build/spec', n + '.json')))
    anim, look, layout, hide = L('anim'), L('look'), L('layout'), L('u2-hide-render')
    keys = json.load(open(P('unit2-build/dump/keys-FIX1.json')))
    fix1 = {(a, fc['path'], fc['index']): fc for a, fcs in keys['actions'].items() for fc in fcs}
    fails, rows = [], []

    # evaluator proof vs kit sparse_keys (reference implementation)
    rng = np.random.default_rng(7)
    sample = [c for c in anim['channels'] if c['keys']][::37]
    worst_ev = 0.0
    for c in sample:
        mine = eval_keys(c['keys'])
        for f in rng.integers(F0, F1 + 1, 25):
            worst_ev = max(worst_ev, abs(mine[f - 1] - S.eval_fcurve(c['keys'], int(f), 'CONSTANT')))
    assert worst_ev < 1e-6, worst_ev  # float32 key-value floor, same as identity channel tol

    def check_channel(c, spec_vals):
        fc = fix1[(c['action'], c['path'], c['index'])]
        ref = eval_keys([dict(co=k['co'], hl=k['hl'], hr=k['hr'], ipo=k['ipo']) for k in fc['keys']])
        if c.get('fix') == 'PACING-P1':  # spec is FIX1 shifted -24 f
            ref = np.concatenate([ref[24:], np.full(24, ref[-1])])
        d = np.abs(spec_vals - ref)
        tol = 1e-5 if c.get('fix') in ('U2-SPARSE-BAKED', 'U2-FLIGHT-APEX') else 1e-6
        if c.get('fix') == 'U2-FLIGHT-APEX':  # intended window only (check I)
            fl = next(f for f in FA.FLIGHTS if c['owner'] == f['owner']
                      or c['owner'] in [m['owner'] for m in f.get('companions', [])])
            if c['path'] == 'location':
                # pre-launch held origin moved by the recorded shift: shift the
                # FIX1 reference by the same amount, prove every frame
                shift = (0.0, fl['origin_dy'], fl['origin_dz'])[c['index']]
                d = np.abs(spec_vals - (ref + np.where(FR < fl['launch'], shift, 0.0)))
            lo, hi = ((fl['launch'], fl['land']) if c['path'] == 'location'
                      else (fl['launch'] - 1, fl['launch'] + fl['apex_i']))
            d[lo - 1:hi] = 0
        ok = d.max() <= tol
        rows.append(dict(owner=c['owner'], path=c['path'], index=c['index'], fix=c.get('fix'),
                         max_diff=float(d.max()), worst_frame=int(d.argmax()) + 1, tol=tol, ok=bool(ok)))
        if not ok:
            fails.append(rows[-1])
        return spec_vals

    chan_vals = {}
    for c in anim['channels'] + look['params']:
        chan_vals[id(c)] = check_channel(c, eval_keys(c['keys']))
    for c in anim['static']:
        check_channel(c, np.full(F1, c['value']))

    # known-bad A: perturbed channel must fail
    bad = dict(anim['channels'][0])
    d = np.abs((eval_keys(bad['keys']) + 0.01)
               - eval_keys([dict(co=k['co'], hl=k['hl'], hr=k['hr'], ipo=k['ipo'])
                            for k in fix1[(bad['action'], bad['path'], bad['index'])]['keys']]))
    assert d.max() > 1e-5, 'known-bad channel not caught'

    # ---- B composition every frame
    names = list(layout['objects'])
    nidx = {n: i for i, n in enumerate(names)}
    loc = np.tile(np.array([layout['objects'][n]['loc'] for n in names], float), (F1, 1, 1))
    rot = np.tile(np.array([layout['objects'][n]['rot_euler'] for n in names], float), (F1, 1, 1))
    sca = np.tile(np.array([layout['objects'][n]['scale'] for n in names], float), (F1, 1, 1))
    arr = dict(location=loc, rotation_euler=rot, scale=sca)
    for c in anim['channels']:
        if c['owner_kind'] == 'OBJECT' and c['path'] in arr and c['owner'] in nidx:
            arr[c['path']][:, nidx[c['owner']], c['index']] = chan_vals[id(c)]
    for c in anim['static']:
        if c['owner_kind'] == 'OBJECT' and c['path'] in arr and c['owner'] in nidx:
            arr[c['path']][:, nidx[c['owner']], c['index']] = c['value']

    def compose(loc, rot, sca):
        cx, sx = np.cos(rot[..., 0]), np.sin(rot[..., 0])
        cy, sy = np.cos(rot[..., 1]), np.sin(rot[..., 1])
        cz, sz = np.cos(rot[..., 2]), np.sin(rot[..., 2])
        R = np.zeros(rot.shape[:2] + (3, 3))
        R[..., 0, 0] = cz * cy
        R[..., 0, 1] = cz * sy * sx - sz * cx
        R[..., 0, 2] = cz * sy * cx + sz * sx
        R[..., 1, 0] = sz * cy
        R[..., 1, 1] = sz * sy * sx + cz * cx
        R[..., 1, 2] = sz * sy * cx - cz * sx
        R[..., 2, 0] = -sy
        R[..., 2, 1] = cy * sx
        R[..., 2, 2] = cy * cx
        W = np.zeros(rot.shape[:2] + (4, 4))
        W[..., :3, :3] = R * sca[:, :, None, :]
        W[..., :3, 3] = loc
        W[..., 3, 3] = 1
        order, seen = [], set()

        def visit(n):
            if n in seen:
                return
            seen.add(n)
            par = layout['objects'][n]['parent']
            if par in nidx:
                visit(par)
            order.append(n)
        for n in names:
            visit(n)
        world = {}
        for n in order:
            o = layout['objects'][n]
            basis = W[:, nidx[n]]
            mpi = np.array(o['mpi'], float)
            pm = world[o['parent']] if o['parent'] in nidx else np.eye(4)
            world[n] = pm @ mpi @ basis if o['parent'] in nidx else mpi @ basis
        return world
    world = compose(loc, rot, sca)
    ev = json.load(open(P('unit2-build/dump/fix1.json')))
    kidx = {n: i for i, n in enumerate(ev['keys'])}
    mw = np.memmap(P('unit2-build/dump/fix1.mw.f32'), dtype=np.float32, mode='r').reshape(F1, -1, 12)
    p1_sub = set(P1)
    changed = True
    while changed:
        changed = False
        for n in names:
            if layout['objects'][n]['parent'] in p1_sub and n not in p1_sub:
                p1_sub.add(n)
                changed = True
    flight_sub = {}  # root subtree -> (launch, land, dy, dz) intended window (check I)
    for fl in FA.FLIGHTS:
        sub = {fl['owner']} | {m['owner'] for m in fl.get('companions', [])}
        changed = True
        while changed:
            changed = False
            for n in names:
                if layout['objects'][n]['parent'] in sub and n not in sub:
                    sub.add(n); changed = True
        for n in sub:
            flight_sub[n] = (fl['launch'], fl['land'], fl['origin_dy'], fl['origin_dz'])
    comp_worst, comp_where = 0.0, None
    for n in names:
        ref = np.asarray(mw[:, kidx[n], :], dtype=np.float64).reshape(F1, 3, 4)
        mine = world[n][:, :3, :]
        d = np.abs(mine - ref).max(axis=(1, 2))
        if n in p1_sub:
            d[:100] = 0  # P1 retime window (intended)
        if n in flight_sub:
            lo, hi, dy, dz = flight_sub[n]
            ref[:lo - 1, 1, 3] += dy  # pre-launch held origin shift (check I)
            ref[:lo - 1, 2, 3] += dz
            d = np.abs(mine - ref).max(axis=(1, 2))
            if n in p1_sub:
                d[:100] = 0
            d[lo - 1:hi - 1] = 0  # flight window launch..land-1 (intended, check I)
        j = int(d.argmax())
        if d[j] > comp_worst:
            comp_worst, comp_where = float(d[j]), [n, j + 1]
    comp_ok = comp_worst <= 5e-5
    if not comp_ok:
        fails.append(dict(check='composition', max_diff=comp_worst, where=comp_where))
    # known-bad B: perturbed layout loc must fail composition
    loc2 = loc.copy()
    loc2[:, nidx[names[10]], 0] += 0.01
    w2 = compose(loc2, rot, sca)[names[10]]
    ref = np.asarray(mw[:, kidx[names[10]], :], dtype=np.float64).reshape(F1, 3, 4)
    assert np.abs(w2[:, :3, :] - ref).max() > 5e-5, 'known-bad layout not caught'

    # ---- C presence + D dead colour alpha
    pres = np.memmap(P('unit2-build/dump/fix1.pres.u8'), dtype=np.uint8, mode='r').reshape(F1, -1)
    col = np.memmap(P('unit2-build/dump/fix1.col.f32'), dtype=np.float32, mode='r').reshape(F1, -1, 4)
    pres_bad, alpha_worst = [], 0.0
    evaluated_vis, expected_vis = {}, {}
    for n in ev['keys']:
        if n.startswith('Clear plate | '):
            continue
        i = kidx[n]
        p = np.asarray(pres[:, i]) == 1
        m = np.asarray(mw[:, i, :], dtype=np.float64).reshape(F1, 3, 4)
        evaluated_vis[n] = p & (np.linalg.norm(m[:, :, :3], axis=1).max(axis=1) > 1e-3)
    for n in names:
        vis = evaluated_vis[n]
        if n in P1:  # build start -24 f, exit end stays (REV-U2-SPEC item 1): the reference
            idx = np.flatnonzero(vis)   # is built from the evaluated run, not shifted whole
            assert len(idx) and idx[-1] - idx[0] + 1 == len(idx), ('P1 presence not one run', n)
            assert idx[-1] + 1 == 1511, ('P1 exit end must stay f1511', n, int(idx[-1]) + 1)
            shifted = np.zeros(F1, bool)
            shifted[max(0, idx[0] + P1_SHIFT):idx[-1] + 1] = True
            vis = shifted
        expected_vis[n] = vis
    pres_bad = presence_problems(hide, expected_vis)
    if pres_bad:
        fails.append(dict(check='presence', bad=pres_bad[:10]))
    # known-bad C: P1 exit shifted -24 f (children stay visible) must FAIL presence
    bad_hide = copy.deepcopy(hide)
    for n in P1:
        bad_hide['objects'][n]['runs'][-1][1] += P1_SHIFT
    assert presence_problems(bad_hide, expected_vis), 'known-bad P1 exit shift not caught'
    for c in anim['static']:
        if c['fix'] == 'U2-DEAD-COLOUR':
            alpha_worst = max(alpha_worst,
                              float(np.abs(np.asarray(col[:, kidx[c['owner']], 3]) - c['value']).max()))
    if alpha_worst > 1e-6:
        fails.append(dict(check='dead-colour-alpha', max_diff=alpha_worst))

    # ---- F fades: one real event, opacity = measured alpha every frame
    fades, f18 = L('fades'), L('fades18')
    intended, order = L('intended-differences'), L('INDEX')['order']
    anim_owners = sorted({c['owner'] for c in anim['channels']
                          if c.get('replaced_by') == 'U2-DISSOLVE'})
    children = {}
    for n, o in layout['objects'].items():
        children.setdefault(o['parent'], []).append(n)
    fade_probs = validate_fades(fades, f18, anim_owners, children, intended, order)
    if os.path.exists(P('unit2-build/spec/fades-placeholder.json')):
        fade_probs.append('spec/fades-placeholder.json still exists (placeholder not removed)')
    g = fades['groups'][0] if len(fades.get('groups', [])) == 1 else None
    fade_alpha_worst, fade_alpha_where = None, None
    if g is not None:
        ev = [(g['first'], g['last'], g['kind'], FD.curve_handle(g))]
        opacity = np.array([1.0 - FD.fade_value(ev, f) for f in range(F0, F1 + 1)])
        fade_alpha_worst = 0.0
        for n in g['members']:
            d = np.abs(np.asarray(col[:, kidx[n], 3], dtype=np.float64) - opacity)
            j = int(d.argmax())
            if d[j] > fade_alpha_worst:
                fade_alpha_worst, fade_alpha_where = float(d[j]), [n, j + 1]
        if fade_alpha_worst > 2e-6:  # float32 evaluated-alpha floor
            fade_probs.append('GEN opacity vs evaluated alpha max diff %.3g at %s (tol 2e-6)'
                              % (fade_alpha_worst, fade_alpha_where))
    if fade_probs:
        fails.append(dict(check='fades', problems=fade_probs))
    # known-bads F: second event / shifted frames / dropped member must all fail
    bad2 = copy.deepcopy(fades)
    bad2['groups'].append(dict(bad2['groups'][0], id='F-9999-second'))
    assert validate_fades(bad2, f18, anim_owners, children, intended, order), \
        'known-bad second fade event not caught'
    badf = copy.deepcopy(fades)
    badf['groups'][0]['first'] += 1; badf['groups'][0]['last'] += 1
    assert validate_fades(badf, f18, anim_owners, children, intended, order), \
        'known-bad shifted fade frames not caught'
    badm = copy.deepcopy(fades)
    badm['groups'][0]['members'] = badm['groups'][0]['members'][:-1]
    assert validate_fades(badm, f18, anim_owners, children, intended, order), \
        'known-bad dropped fade member not caught'
    # known-bads F fields (REV-U2-DISSOLVE flag): each builder-consumed field
    # perturbed or deleted in turn must fail validate_fades
    def _fade_bad(label, mutate):
        bad = copy.deepcopy(fades)
        mutate(bad)
        assert validate_fades(bad, f18, anim_owners, children, intended, order), \
            'known-bad %s not caught' % label
    _fade_bad('fade path instancer', lambda b: b['groups'][0].update(path='instancer'))
    _fade_bad('fade path auto', lambda b: b['groups'][0].update(path='auto'))
    _fade_bad('fade path missing', lambda b: b['groups'][0].pop('path'))
    _fade_bad('fade hide_after false', lambda b: b['groups'][0].update(hide_after=False))
    _fade_bad('fade hide_after missing', lambda b: b['groups'][0].pop('hide_after'))
    _fade_bad('measured_alpha perturbed',
              lambda b: b['measured_alpha']['alpha'].__setitem__(
                  8, b['measured_alpha']['alpha'][8] + 0.01))
    _fade_bad('measured_alpha frames shifted',
              lambda b: b['measured_alpha'].update(frames=[1454, 1469]))
    _fade_bad('measured_alpha truncated',
              lambda b: b['measured_alpha'].update(alpha=b['measured_alpha']['alpha'][:-1]))
    _fade_bad('measured_alpha missing', lambda b: b.pop('measured_alpha'))

    # ---- G/H completeness by identity + layer values vs reference (REV-U2-SPEC item 3)
    inv = json.load(open(P('unit2-build/dump/dump-FIX1.json')))
    audio = json.load(open(P('unit2-build/proof/u2-audio-kit.json')))
    clear = {o['name'] for o in inv['objects'] if o['name'].startswith('Clear plate | ')}
    # leftover = never visible and (collections 06/07/08, or a set
    # collection but absent from the workshop-set census: B006/Echo Unit 1
    # leftovers in FIX1 collection 05, U2-BUILDER-HIDE-CARRIER)
    import extract_spec as ES
    set_census = set(blend_census.census(P('kit/workshop_set.blend'))['objects'])
    leftover = {o['name'] for o in inv['objects']
                if o['name'] not in clear and not evaluated_vis[o['name']].any()
                and (o['collections'][0][0][:2] in ('06', '07', '08')
                     or (o['collections'][0][0] in ES.SET_COLLS
                         and o['name'] not in set_census))}
    layers = dict(anim=anim, look=look, layout=layout, hide=hide, assets=L('assets'),
                  camera=L('camera'), render=L('render'), sound=L('sound'),
                  sets=L('sets'), fades=L('fades'),
                  dictionary_rig=L('dictionary_rig'),
                  index=L('INDEX'), intended=intended)
    spec_probs = validate_spec(layers, inv, keys, audio, clear, leftover)
    if spec_probs:
        fails.append(dict(check='completeness', problems=spec_probs[:10]))
    # known-bads G/H: mutate deep copies of the spec files as loaded; every one must FAIL
    def _del_channel(x):
        x['anim']['channels'] = x['anim']['channels'][1:]

    def _del_object(x):
        x['layout']['objects'].pop(sorted(x['layout']['objects'])[0])

    def _perturb_layout(x):
        n = sorted(x['layout']['objects'])[0]
        x['layout']['objects'][n]['materials'] = list(x['layout']['objects'][n]['materials']) + ['NOPE']

    def _del_assets_member(x):
        g = sorted(x['assets']['groups'])[0]
        x['assets']['groups'][g]['members'] = x['assets']['groups'][g]['members'][1:]

    def _del_hide_object(x):
        x['hide']['objects'].pop(sorted(x['hide']['objects'])[0])
    for label, mutate in (
            ('deleted channel', _del_channel), ('deleted object', _del_object),
            ('perturbed layout materials', _perturb_layout),
            ('perturbed camera lens', lambda x: x['camera']['data'].update(lens=50.0)),
            ('perturbed render fps', lambda x: x['render'].update(fps=24)),
            ('perturbed sound gain', lambda x: x['sound']['mix'].update(gain=0.5)),
            ('deleted assets member', _del_assets_member),
            ('deleted hide object', _del_hide_object),
            ('perturbed assets library',
             lambda x: x['assets'].update(library='unit2-build/assets/NOPE.blend')),
            ('perturbed assets procedural',
             lambda x: x['assets'].update(procedural=[dict(spec='NOPE.json')])),
            ('perturbed assets layer', lambda x: x['assets'].update(layer=9)),
            ('perturbed render preset', lambda x: x['render'].update(preset='NOPE')),
            ('perturbed render layer', lambda x: x['render'].update(layer=9)),
            ('deleted render scene_props', lambda x: x['render'].pop('scene_props')),
            ('empty render scene_props', lambda x: x['render'].update(scene_props={})),
            ('perturbed render scene_props',
             lambda x: x['render']['scene_props'].update(lead_frames=99)),
            ('string render scene_props',
             lambda x: x['render']['scene_props'].update(lead_frames='26')),
            ('deleted assets animated_root',
             lambda x: x['assets'].pop('animated_root')),
            ('animated_root drops a group',
             lambda x: x['assets']['animated_root'].update(
                 groups=x['assets']['animated_root']['groups'][:-1])),
            ('perturbed animated_root collection',
             lambda x: x['assets']['animated_root'].update(collection='U2 | NOPE'))):
        bad_layers = copy.deepcopy(layers)
        mutate(bad_layers)
        assert validate_spec(bad_layers, inv, keys, audio, clear, leftover), \
            'known-bad %s not caught' % label
    # known-bads G enumeration (REV-U2-SPEC-2): delete EACH assets group in turn
    for grp in sorted(layers['assets']['groups']):
        bad_layers = copy.deepcopy(layers)
        del bad_layers['assets']['groups'][grp]
        assert validate_spec(bad_layers, inv, keys, audio, clear, leftover), \
            'known-bad deleted assets group %s not caught' % grp
    # known-bads G enumeration (U2-ASSETS): perturb EACH group's collection and
    # animated in turn (build_unit L2_assets consumes both)
    for grp in sorted(layers['assets']['groups']):
        for label, mutate in (
                ('collection', lambda v: v.update(collection='U2 | NOPE')),
                ('animated-drop', lambda v: v.update(animated=v['animated'][1:] or v['members'][:1])),
                ('animated-add', lambda v: v.update(animated=v['animated'] + ['NOPE']))):
            bad_layers = copy.deepcopy(layers)
            mutate(bad_layers['assets']['groups'][grp])
            assert validate_spec(bad_layers, inv, keys, audio, clear, leftover), \
                'known-bad assets group %s %s not caught' % (grp, label)
    # known-bads G owner census (U2-BUILDER-STATIC-OWNER): the pre-fix live
    # census shape -- Size smaller/larger missing -- must fail by name, as
    # must a duplicated owner and empty census evidence
    contract = X.spec_contract_census(layers['assets'], layout)
    pre_fix = dict(contract, materials=[m for m in contract['materials']
                                        if m not in ('Size | smaller',
                                                     'Size | larger')])
    probs = validate_spec(layers, inv, keys, audio, clear, leftover, pre_fix)
    assert any('Size | smaller' in q for q in probs) \
        and any('Size | larger' in q for q in probs), \
        ('known-bad pre-fix census not caught by name', probs)
    scoped_obj = next(c['owner'] for c in anim['channels'] + anim['static']
                      if c.get('owner_kind') != 'MATERIAL'
                      and c['owner'] in contract['objects'])
    dup = dict(contract, objects=contract['objects'] + [scoped_obj])
    assert validate_spec(layers, inv, keys, audio, clear, leftover, dup), \
        'known-bad duplicated census owner not caught'
    assert validate_spec(layers, inv, keys, audio, clear, leftover,
                         dict(objects=[], materials=[])), \
        'known-bad empty census not caught'
    # known-bads G builder resolution (U2-BUILDER-HIDE-CARRIER): the pre-fix
    # shape -- a static_set object that is always hidden (hide carrier in
    # no editable hierarchy, 'B006 | next step' GEN 08:48) -- must fail by
    # name; so must a fade member, a look owner and a composition name
    # dropped from their census (one mutation per resolution class shape)
    def _static_always_hidden(x):
        n = sorted(n for n, o in x['layout']['objects'].items()
                   if o['group'] == 'static_set'
                   and n in x['hide']['always_visible'])[0]
        x['hide']['always_visible'].remove(n)
        x['hide']['always_hidden'].append(n)
        return n
    bad_layers = copy.deepcopy(layers)
    carrier = _static_always_hidden(bad_layers)
    probs = validate_spec(bad_layers, inv, keys, audio, clear, leftover)
    assert any(carrier in q and 'hide_carriers' in q for q in probs), \
        ('known-bad static hide carrier not caught by name', carrier, probs[:5])
    for label, mutate in (
            ('fade control not editable',
             lambda x: x['fades']['groups'][0].update(
                 control=sorted(n for n, o in x['layout']['objects'].items()
                                if o['group'] == 'static_set')[0])),
            ('look owner invented',
             lambda x: x['look']['params'][0].update(owner='NOPE | material')),
            ('composition group without census',
             lambda x: x['layout']['objects'][sorted(
                 x['layout']['objects'])[0]].update(group='zz-nowhere')),
            ('dictionary control invented',
             lambda x: x['dictionary_rig'].update(control_object='NOPE')),
            ('sets collection invented',
             lambda x: x['sets']['library'].update(collection='NOPE'))):
        bad_layers = copy.deepcopy(layers)
        mutate(bad_layers)
        assert validate_spec(bad_layers, inv, keys, audio, clear, leftover), \
            'known-bad builder resolution %s not caught' % label
    # ---- I flights: apex/grow/landing measured through the spec camera
    cam_name = layers['camera']['object']

    def project(pts, frames):
        out = []
        for p, f in zip(pts, frames):
            M = world[cam_name][f - 1]
            R = M[:3, :3] / np.linalg.norm(M[:3, :3], axis=0)
            rel = (np.asarray(p, float) - M[:3, 3]) @ R
            fpx = layers['camera']['data']['lens'] / layers['camera']['data']['sensor'] * 1280
            out.append([640 + fpx * rel[0] / -rel[2], 360 - fpx * rel[1] / -rel[2]])
        return np.array(out)

    class _V:
        def __init__(s, x, y, z): s.x, s.y, s.z = x, y, z
        def lerp(s, o, t): return _V(s.x + (o.x - s.x) * t, s.y + (o.y - s.y) * t,
                                      s.z + (o.z - s.z) * t)
        def __add__(s, o): return _V(s.x + o.x, s.y + o.y, s.z + o.z)
        def __mul__(s, k): return _V(s.x * k, s.y * k, s.z * k)
        __rmul__ = __mul__

    def depth(p, f):
        M = world[cam_name][f - 1]
        R = M[:3, :3] / np.linalg.norm(M[:3, :3], axis=0)
        return float(-((np.asarray(p, float) - M[:3, 3]) @ R)[2])

    def element_top(fl, pts, fr, sc):
        """Element top y_px per flight frame: origin y_px - head_px x grow,
        head_px depth-corrected from the landing frame it was measured at."""
        xy = project(pts, fr)
        dep = np.array([depth(pts[i], fr[i]) for i in range(len(fr))])
        return xy, xy[:, 1] - fl['head_px'] * sc * (depth(pts[-1], fr[-1]) / dep)

    flight_rows, flight_probs, old_origin_top = [], [], {}
    companion_known_bad = {}
    for fl in FA.FLIGHTS:
        L, C = fl['launch'], fl['land']
        fr = list(range(L, C + 1))
        pts = world[fl['owner']][L - 1:C, :3, 3]
        sc = sca[L - 1:C, nidx[fl['owner']], 0]
        xy, top = element_top(fl, pts, fr, sc)
        apex_i = int(xy[:, 1].argmin())
        rise = float(xy[0, 1] - xy[:, 1].min())
        ref_land = np.asarray(mw[C - 1, kidx[fl['owner']], :], float).reshape(3, 4)[:, 3]
        land_err = float(np.abs(pts[-1] - ref_land).max())
        origin_err = float(np.abs(pts[0] - np.array(fl['origin_world'])).max())
        held = loc[[0, L - 2], nidx[fl['owner']]]  # frame 1 and launch-1
        held_err = float(np.abs(held - np.array(fl['origin_loc'])).max())
        sol = MOT.solve_arc(_V(*pts[0]), _V(*pts[-1]), FA.T, _V(*FA.UP),
                            lambda p, i, L=L: tuple(project([[p.x, p.y, p.z]], [L + i])[0]),
                            g_step=0.0005, min_above_land_px=25)
        step2 = float(np.hypot(*(xy[2:] - xy[:-2]).T).max())  # 15 fps preview image step
        # known-bad (REV-U2-FLIGHT-APEX): the old origin-only arc, same g/grow,
        # launch shifted back by the recorded origin shift, must clip (< 6 px)
        t = np.arange(FA.T + 1) / FA.T
        pts_old = pts - (1 - t)[:, None] * np.array([0.0, fl['origin_dy'], fl['origin_dz']])
        old_origin_top[fl['row']] = round(float(element_top(fl, pts_old, fr, sc)[1].min()), 1)
        row = dict(row=fl['row'], owner=fl['owner'], launch=L, land=C, g=fl['g'],
                   g_resolved=sol['g'], apex_frame=L + apex_i, apex_i=apex_i,
                   rise_px=round(rise, 1), rise_before_px=fl['rise_before_px'],
                   head_px=fl['head_px'], origin_dy=fl['origin_dy'],
                   origin_dz=fl['origin_dz'],
                   launch_px=[round(float(v), 1) for v in xy[0]],
                   top_y_px=round(float(xy[:, 1].min()), 1),
                   element_top_min_px=round(float(top.min()), 1),
                   element_top_apex_px=round(float(top[apex_i]), 1),
                   old_origin_element_top_min_px=old_origin_top[fl['row']],
                   x_range_px=[round(float(xy[:, 0].min()), 1), round(float(xy[:, 0].max()), 1)],
                   scale_launch=round(float(sc[0]), 4),
                   scale_apex=round(float(sc[apex_i]), 4),
                   landing_err_u=land_err, origin_err_u=origin_err,
                   held_origin_err_u=held_err, preview_step_peak_px=round(step2, 1))
        flight_rows.append(row)
        if rise < MOT.MIN_RISE_PX:
            flight_probs.append('%s rise %.1f px < 80' % (fl['row'], rise))
        if top.min() < 6:
            flight_probs.append('%s element top %.1f px < 6 (head %d px clips frame top)'
                                % (fl['row'], top.min(), fl['head_px']))
        if apex_i != fl['apex_i'] or abs(sol['g'] - fl['g']) > 1e-9:
            flight_probs.append('%s apex/g %d/%.4f != recorded %d/%.4f'
                                % (fl['row'], apex_i, sol['g'], fl['apex_i'], fl['g']))
        if not (0 <= xy[:, 0].min() and xy[:, 0].max() <= 1280 and xy[:, 1].min() >= 0):
            flight_probs.append('%s apex/path out of frame %s' % (fl['row'], row))
        if abs(sc[0] - 0.03) > 1e-4 or abs(sc[apex_i] - 1.0) > 1e-4:
            flight_probs.append('%s scale launch/apex %.4f/%.4f' % (fl['row'], sc[0], sc[apex_i]))
        if land_err > 5e-5:
            flight_probs.append('%s landing err %.3g u' % (fl['row'], land_err))
        if origin_err > 1e-3 or held_err > 1e-6:
            flight_probs.append('%s origin/held err %.3g/%.3g u'
                                % (fl['row'], origin_err, held_err))
        # companion rigidity (U2-FLIGHT-APEX-3): a sibling companion flies as
        # ONE card with the owner -- world offset = rest_offset x grow(t),
        # rest_offset local (same parent frame, landing minus owner landing),
        # carried to world by the parent's linear part each frame.
        for mv in fl.get('companions', []):
            cpts = world[mv['owner']][L - 1:C, :3, 3]
            rest_local = loc[C - 1, nidx[mv['owner']]] - loc[C - 1, nidx[fl['owner']]]
            if np.abs(rest_local - np.array(mv['rest_offset'])).max() > 1e-6:
                flight_probs.append('%s companion %s rest_offset %s != landing diff %s'
                                    % (fl['row'], mv['owner'], mv['rest_offset'],
                                       rest_local.tolist()))
            par = layout['objects'][mv['owner']]['parent']
            if par != layout['objects'][fl['owner']]['parent']:
                flight_probs.append('%s companion %s parent %s != owner parent'
                                    % (fl['row'], mv['owner'], par))
                continue
            pm = (world[par][L - 1:C, :3, :3] if par in world
                  else np.tile(np.eye(3), (len(fr), 1, 1)))
            rest_world = np.einsum('fij,j->fi', pm, rest_local)

            def rigidity_px(comp_pts):
                desired = pts + rest_world * sc[:, None]
                return np.hypot(*(project(comp_pts, fr) - project(desired, fr)).T)

            err = rigidity_px(cpts)
            csc = sca[L - 1:C, nidx[mv['owner']], 0]
            row.setdefault('companions', []).append(dict(
                owner=mv['owner'], rest_offset=[round(float(v), 6) for v in rest_local],
                rigidity_max_px=round(float(err.max()), 6),
                rigidity_worst_frame=int(fr[int(err.argmax())]),
                scale_max_diff=float(np.abs(csc - sc).max())))
            if err.max() > 1.0:
                flight_probs.append('%s companion %s rigidity err %.2f px at f%d > 1 '
                                    '(offset != rest x grow; sliding against its card)'
                                    % (fl['row'], mv['owner'], err.max(),
                                       fr[int(err.argmax())]))
            if np.abs(csc - sc).max() > 1e-4:
                flight_probs.append('%s companion %s scale != owner grow (max diff %.3g)'
                                    % (fl['row'], mv['owner'], np.abs(csc - sc).max()))
            # known-bad (REV-U2-FLIGHT-APEX-2): the independent-arc companion
            # (same g/grow, own endpoints) lerps its offset in time,
            # rest x (dot + (1-dot) t/T), instead of rest x grow(t); the
            # rigidity assert above must catch it (~25 px at the apex).
            t = np.arange(FA.T + 1) / FA.T
            bad_pts = pts + rest_world * (0.03 + 0.97 * t)[:, None]
            companion_known_bad[mv['owner']] = round(float(rigidity_px(bad_pts).max()), 1)
    assert all(v > 1.0 for v in companion_known_bad.values()), \
        'known-bad independent-arc companion not caught: %s' % companion_known_bad
    assert all(v < 6 for v in old_origin_top.values()), \
        'known-bad old origin-only arc not caught: %s' % old_origin_top
    # U2-103 collision: Rank galleon vs landed Rank yacht card, f1561-1577.
    # Card extent proxy: yacht subtree world positions at rest (f1577) projected,
    # expanded 70 px each side for card/print extent (no geometry bounds in the
    # dump); galleon origin must stay above that box while crossing its x range.
    yacht_sub = [n for n in names if n == 'Rank | yacht'
                 or layout['objects'][n]['parent'] == 'Rank | yacht']
    ybox = project([world[n][1576, :3, 3] for n in yacht_sub], [1577] * len(yacht_sub))
    gal = project(world['Rank | galleon'][1560:1577, :3, 3], list(range(1561, 1578)))
    crossing = gal[(gal[:, 0] >= ybox[:, 0].min() - 70) & (gal[:, 0] <= ybox[:, 0].max() + 70)]
    collision_clear_px = (round(float(ybox[:, 1].min() - 70 - crossing[:, 1].max()), 1)
                          if len(crossing) else None)
    # U2-103 vs element-top conflict (U2-FLIGHT-APEX-2, measured): rise >= 80,
    # element top >= 6 px (head 197) and origin clearing the yacht box cannot
    # all hold for a ballistic arc to the fixed landing -- apex origin y_px
    # must be >= ~211 (top) and <= 214.6 at the yacht crossing x570-710 while
    # descending to land y_px 360; origin/gravity grid search best clear is
    # -13.6 px at an absurd origin (launch y_px 410), -29 px with the
    # smallest-gravity rule. The prescribed element-top fix stands; the
    # galleon passes ABOVE the yacht card in Z (arc z ~0.25 vs card z 0.084)
    # and overlaps its top edge on screen for ~2-3 frames. Measured and
    # flagged for Hadi's preview daily, not hidden and not a silent pass.
    collision_flag = None
    if collision_clear_px is not None and collision_clear_px <= 0:
        collision_flag = ('U2-64 crosses Rank yacht box (clear %.1f px): '
                          'rise>=80 + element top>=6 + yacht clearance are '
                          'mutually impossible to the fixed landing (grid '
                          'search best clear -13.6 px); card passes above '
                          'the yacht in Z, overlap flagged for preview daily'
                          % collision_clear_px)
    if flight_probs:
        fails.append(dict(check='flights', problems=flight_probs))
    # known-bads I: drop a flight / perturb its gravity in intended must FAIL G/H
    for label, mutate in (
            ('dropped intended flight',
             lambda x: [d.update(flights=d['flights'][1:])
                        for d in x['intended']['differences'] if d['id'] == 'U2-FLIGHT-APEX']),
            ('perturbed flight gravity',
             lambda x: [d['flights'][0].update(g=0.001)
                        for d in x['intended']['differences'] if d['id'] == 'U2-FLIGHT-APEX']),
            ('perturbed flight head',
             lambda x: [d['flights'][0].update(head_px=1)
                        for d in x['intended']['differences'] if d['id'] == 'U2-FLIGHT-APEX']),
            ('zeroed flight origin shift',
             lambda x: [d['flights'][0].update(origin_dy=0.0, origin_dz=0.0)
                        for d in x['intended']['differences'] if d['id'] == 'U2-FLIGHT-APEX'])):
        bad_layers = copy.deepcopy(layers)
        mutate(bad_layers)
        assert validate_spec(bad_layers, inv, keys, audio, clear, leftover), \
            'known-bad %s not caught' % label
    completeness = dict(fix1_objects=len(inv['objects']), kept=len(names),
                        clear_deleted=len(clear), leftover_deleted=len(leftover),
                        fix1_curves=sum(len(v) for v in keys['actions'].values()),
                        problems=spec_probs)

    report = dict(job='U2-SPEC-3+U2-DISSOLVE+U2-FLIGHT-APEX-3', frames=[F0, F1], evaluator_vs_sparse_keys=worst_ev,
                  channels_checked=len(rows), channel_fails=[r for r in rows if not r['ok']],
                  worst_channel=max(rows, key=lambda r: r['max_diff'] / r['tol']),
                  composition=dict(objects=len(names), max_diff=comp_worst, where=comp_where,
                                   tol=5e-5, p1_subtree=sorted(p1_sub), ok=bool(comp_ok)),
                  presence_bad=pres_bad, dead_colour_alpha_max_diff=alpha_worst,
                  fades=dict(events=len(fades.get('groups', [])),
                             group=(dict(id=g['id'], control=g['control'], kind=g['kind'],
                                         first=g['first'], last=g['last'],
                                         members=len(g['members']), handle=g.get('handle'))
                                    if g else None),
                             no_gen_fade_intervals=len(fades.get('no_gen_fade', [])),
                             opacity_vs_evaluated_alpha_max_diff=fade_alpha_worst,
                             where=fade_alpha_where, problems=fade_probs),
                  flights=dict(rows=flight_rows, problems=flight_probs,
                               companion_known_bad_independent_arc_px=companion_known_bad,
                               collision_u2_103_clear_px=collision_clear_px,
                               collision_u2_103_flag=collision_flag,
                               preview_step_limit_px=54.2),
                  completeness=completeness,
                  known_bads='perturbed channel + perturbed layout loc + P1 exit shift -24 f '
                             '+ second fade event + shifted fade frames + dropped fade member '
                             '+ fade path instancer/auto/missing + hide_after false/missing '
                             '+ measured_alpha perturbed/shifted/truncated/missing '
                             '+ deleted channel/object/assets member/each assets group/'
                             'hide object + perturbed layout materials/camera lens/render '
                             'fps/sound gain/assets library/procedural/layer/render '
                             'preset/layer + dropped intended flight + perturbed '
                             'flight gravity/head/origin shift + old origin-only '
                             'arc element-top clip + independent-arc companion '
                             'rigidity slide all caught',
                  verdict='PASS' if not fails else 'FAIL', fails=fails)
    json.dump(report, open(P('unit2-build/proof/roundtrip.json'), 'w'), indent=1)
    print('ROUNDTRIP', report['verdict'], 'channels', len(rows),
          'worst ratio %.3g' % (report['worst_channel']['max_diff'] / report['worst_channel']['tol']),
          'composition %.3g at %s' % (comp_worst, comp_where),
          'presence bad', len(pres_bad), 'alpha %.3g' % alpha_worst,
          'fade events', report['fades']['events'],
          'fade opacity diff %.3g' % (fade_alpha_worst or -1), 'fade problems', fade_probs,
          'flight rises', [r['rise_px'] for r in flight_rows],
          'flight problems', flight_probs,
          'completeness problems', spec_probs)
    sys.exit(0 if not fails else 1)


if __name__ == '__main__':
    main()
