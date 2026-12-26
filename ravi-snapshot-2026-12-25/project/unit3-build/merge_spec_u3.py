"""U3-SPEC-MERGE: copy the reviewed Unit 3 fills into unit3-build/spec/*.json and close the
builder-read gaps chunk C1 (frames 1-842) showed (unit3-build/C1-INPUTS.md).

Idempotent and re-runnable: run it again on top of a regenerated spec (U3-SPEC-FILL-2 redo).
Never derives a new film value. Two transformations are not plain copies and are declared:
  (a) camera aim_remap_keys: 4 keys closer than Blender's key merge threshold (gap <= 0.01 in
      the kit's percent domain = 1e-4 in spec units) are removed; the retained neighbours keep
      their value and tangent slope, their handles are re-set to 1/3 of the new segment (the
      same Hermite->Bezier rule the fitter used). The hold key (dolly value of the 170-1303
      hold) is kept. Proof: check_cam_rig projection + hold drift on the merged rig
      (proof/spec-merge.json camera).
  (b) anim/hide rows on objects no library holds: each is kept (the arrow layer builds an
      object of that exact name), mapped to the built name, or dropped with a reason
      (proof/spec-merge.json rows).

    python3 unit3-build/merge_spec_u3.py [--check]     (--check: compute, write nothing)
"""
import copy, json, math, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
U3 = os.path.join(ROOT, 'unit3-build')
SPEC = os.environ.get('SZ_MERGE_SPEC') or os.path.join(U3, 'spec')
sys.path.insert(0, os.path.join(ROOT, 'kit'))
sys.path.insert(0, U3)

RIG_KEYS = ('controller', 'prop', 'start', 'end', 'look', 'target', 'track', 'constraint',
            'rail_resolution', 'camera_rail', 'aim_rail', 'dolly_keys', 'aim_remap_keys')
MIN_GAP = 1.2e-4          # spec units; x100 (kit DOLLY_SCALE) = 0.012 > sparse_keys 0.01
PAPER = 'u3_props:B021 | paper'
HIST = {'B023 | Read history': 'B023 EARLIER', 'B023 | Read history.001': 'B023 RECENT'}
BOATS = ('canoe', 'carrack', 'coracle', 'galleon', 'houseboat', 'hovercraft', 'kayak',
         'longship', 'runabout', 'speedboat', 'trireme', 'yacht')
V6_GRID_ROOTS = ('Grid \u2022 divisions', 'Grid \u2022 size and history')


def J(p):
    return json.load(open(p))


def W(p, d):
    tmp = p + '.tmp'
    with open(tmp, 'w') as f:
        json.dump(d, f, indent=1, ensure_ascii=False)
        f.write('\n')
    os.replace(tmp, p)


# ------------------------------------------------------------------ camera
def thin_remap(keys, hold_x):
    """Drop keys whose gap to a neighbour is <= MIN_GAP; keep first, last and the hold key."""
    xs = [k['co'][0] for k in keys]
    keep = [True] * len(keys)
    protected = {0, len(keys) - 1} | {i for i, x in enumerate(xs) if abs(x - hold_x) < 1e-12}
    changed = True
    while changed:
        changed = False
        idx = [i for i in range(len(keys)) if keep[i]]
        for a, b in zip(idx, idx[1:]):
            if xs[b] - xs[a] <= MIN_GAP:
                drop = b if b not in protected else a
                assert drop not in protected, ('two protected keys too close', a, b)
                keep[drop] = False
                changed = True
                break
    out = [copy.deepcopy(k) for k, kp in zip(keys, keep) if kp]
    dropped = [i for i, kp in enumerate(keep) if not kp]

    def slope(h, c):
        dx = h[0] - c[0]
        return (h[1] - c[1]) / dx if dx else 0.0
    # re-handle retained keys whose neighbour changed (slope preserved, length 1/3 segment)
    old_idx = [i for i, kp in enumerate(keep) if kp]
    for j, i in enumerate(old_idx):
        k = out[j]; c = k['co']
        if j + 1 < len(old_idx) and old_idx[j + 1] != i + 1:
            s = slope(k['hr'], c); dx = (out[j + 1]['co'][0] - c[0]) / 3.0
            k['hr'] = [c[0] + dx, c[1] + s * dx]
        if j > 0 and old_idx[j - 1] != i - 1:
            s = slope(k['hl'], c); dx = (c[0] - out[j - 1]['co'][0]) / 3.0
            k['hl'] = [c[0] - dx, c[1] - s * dx]
    return out, dropped


def merge_camera(cam, fill, rep):
    rig = fill['rig']
    hold = [k for k in rig['dolly_keys'] if k['co'][0] == 169.0]
    assert hold, 'no dolly key at the hold start f169'
    new = {k: copy.deepcopy(rig[k]) for k in RIG_KEYS}
    new['aim_remap_keys'], dropped = thin_remap(rig['aim_remap_keys'], hold[0]['co'][1])
    old = cam.get('rig', {})
    for k in ('reframe_for_map_true_xy',):       # out-of-range TODO (map frames 1376+), declared
        if k in old:
            new[k] = old[k]
    assert fill['object'] == cam['object'] and fill['data'] == cam['data'], 'camera object/data differ from fill'
    cam['rig'] = new
    rep['camera'] = {'copied': list(RIG_KEYS), 'dropped_descriptive': ['method', 'moves', 'keys'],
                     'remap_keys_dropped_fill_index': dropped,
                     'remap_keys': [len(rig['aim_remap_keys']), len(new['aim_remap_keys'])]}
    return cam


# ------------------------------------------------------------------ anim / hide
def classify(name, known):
    """-> ('keep'|'map'|'drop', target_or_reason)."""
    if name in known:
        return 'keep', name
    if name in HIST:
        return 'map', 'History vector | %s' % HIST[name]
    if name in {'%s | %s' % (r, h) for h in HIST.values() for r in ('History vector', 'Rod', 'Arrowhead')} | \
            {'Arrowhead | %s' % b for b in BOATS}:
        return 'keep', name                      # already the built name (re-run of the merge)
    m = re.match(r'^(Vector|Length|Head|Shaft) \| (\w+)$', name)
    if m and m.group(2) in BOATS:
        return 'keep', name                      # arrow layer builds this exact name (arrow_names map)
    if name in ('Leader | galleon', 'Leader thread | carrack', 'Leader thread | houseboat', 'B035 | Copper line'):
        return 'keep', name                      # leaders.json item id = built line object name
    if name in ('Leader | carrack', 'Leader | houseboat', 'B035 | Tether'):
        return 'drop', ('v6 parent empty of a leader line; the kit leader rig (Copy Location + Stretch To) '
                        'replaces it and the line carries its own enter fade (leaders.json)')
    return None, None


def merge_anim_hide(anim, hide, known, parents, rep):
    rows = []

    def v6_grid(n):
        q = n
        while q:
            if q in V6_GRID_ROOTS:
                return True
            q = parents.get(q)
        return False

    def head_target(n):                  # v6 Arrowhead.0NN -> built cone of its rig
        p = parents.get(n)
        if p in HIST:
            return 'Arrowhead | %s' % HIST[p]
        m = re.match(r'^Head \| (\w+)$', p or '')
        return 'Arrowhead | %s' % m.group(1) if m and m.group(1) in BOATS else None

    def decide(n):
        if n in known:
            return 'keep', n
        if v6_grid(n):
            return 'drop', 'v6 grid object; the kit master grid occurrence (sets.grid.instance, appear 98) replaces it'
        if re.match(r'^Arrowhead(\.\d{3})?$', n):
            t = head_target(n)
            return ('map', t) if t else (None, None)
        if n in ('History cue', 'History cue.001'):
            return 'map', 'Rod | %s' % HIST[parents[n]]
        return classify(n, known)

    # anim: permute axes for history roots (v6 local Y = rod direction; built root local X = rod direction)
    new_ch = []
    for lst_name in ('channels', 'static'):
        out = []
        for ch in anim[lst_name]:
            n = ch.get('owner')
            if ch.get('owner_kind', 'OBJECT') != 'OBJECT' or n in known:
                out.append(ch); continue
            act, tgt = decide(n)
            assert act, ('unclassified anim owner', n)
            rows.append({'list': 'anim.' + lst_name, 'owner': n, 'path': ch.get('path'), 'index': ch.get('index'),
                         'action': act, 'to': tgt if act != 'drop' else None, 'reason': tgt if act == 'drop' else None})
            if act == 'drop':
                continue
            ch = copy.deepcopy(ch); ch['owner'] = tgt
            if act == 'map' and n in HIST and ch.get('path') == 'scale':
                ch['index'] = {0: 1, 1: 0, 2: 2}[ch['index']]
                rows[-1]['index_to'] = ch['index']
            out.append(ch)
        anim[lst_name] = out
    objs = {}
    for n, v in hide['objects'].items():
        if n in known:
            objs[n] = v; continue
        act, tgt = decide(n)
        if n in HIST:
            act, tgt = 'drop', 'v6 EMPTY root (renders nothing); its meshes carry the runs on the built Rod/Arrowhead'
        assert act, ('unclassified hide owner', n)
        rows.append({'list': 'hide.objects', 'owner': n, 'action': act, 'to': tgt if act != 'drop' else None,
                     'reason': tgt if act == 'drop' else None, 'runs': v.get('runs')})
        if act == 'drop':
            continue
        nv = dict(v); nv.pop('group', None)          # built objects belong to no library group
        assert tgt not in objs, ('two rows map to one built object', tgt)
        objs[tgt] = nv
    hide['objects'] = objs
    for lst in ('always_visible', 'always_hidden'):
        keep = []
        for n in hide[lst]:
            if n in known:
                keep.append(n); continue
            act, tgt = decide(n)
            assert act == 'drop', ('always list non-library owner not droppable', n, act)
            rows.append({'list': 'hide.' + lst, 'owner': n, 'action': 'drop', 'reason': tgt})
        hide[lst] = keep
    rep['rows'] = rows
    return anim, hide


# ------------------------------------------------------------------ layout parents (U3-SPEC-MERGE-2)
def census_mpi_rows(parentinv):
    """blend_census 'parentinv' is the raw DNA float[4][4] = Blender's column-major memory (m[col][row]; the
    translation is the 4th group of four). layout 'mpi' is row-major like mathutils Matrix rows
    (dump_u3_geometry: [list(r) for r in ob.matrix_parent_inverse]) and spec_eval composes it with numpy @.
    Proof (U3-SPEC-MERGE-2): with the transpose, spec_eval world translation of History axis / Origin equals the
    v6 evaluated matrices; without it they are off by up to 2 mm."""
    assert isinstance(parentinv, list) and len(parentinv) == 16 and all(math.isfinite(x) for x in parentinv), \
        ('census parentinv malformed', parentinv)
    return [[parentinv[c * 4 + r] for c in range(4)] for r in range(4)]


def reparent_from_census(layout, lib, cam_object):
    """A kept layout object whose layout parent was dropped (excluded v6 rig/grid object) takes parent, loc, rot,
    scale and parent-inverse from the reviewed library census -- the library re-parented exactly these objects
    with world preserved (REV-U3-SPEC-MERGE: History axis, Origin, Size axis, Shimmer bead | speedboat | rim).
    Then assert: every layout parent exists in layout, and every library object's layout parent equals its census
    parent. The one declared exception: objects the library un-parents from the shot camera (census parent None,
    layout parent = the shot camera, re-parented to the built camera in GEN -- props library review)."""
    objs = layout['objects']
    cen = {e['name']: e for e in lib['object_parents']}
    done = []
    for n in sorted(objs):
        o = objs[n]
        p = o.get('parent')
        if not p or p in objs:
            continue
        e = cen.get(n)
        assert e is not None, ('layout parent dropped and object not in the library census', n, p)
        assert e['parent'] and e['parent'] in objs and not e.get('parent_library'), \
            ('census parent of re-parented object not a local layout object', n, e['parent'])
        for k in ('loc', 'rot', 'size'):
            assert len(e[k]) == 3 and all(math.isfinite(x) for x in e[k]), ('census %s malformed' % k, n, e[k])
        o.update(parent=e['parent'], parent_type='OBJECT', mpi=census_mpi_rows(e['parentinv']),
                 loc=list(e['loc']), rot_euler=list(e['rot']), scale=list(e['size']))
        done.append({'object': n, 'old_parent': p, 'parent': e['parent']})
    missing = sorted((n, o['parent']) for n, o in objs.items() if o.get('parent') and o['parent'] not in objs)
    assert not missing, ('layout parent missing from layout', missing)
    wrong = []
    for n, o in objs.items():
        e = cen.get(n)
        if e is None:
            continue
        if e['parent'] is None and o.get('parent') == cam_object:
            continue                    # declared: library clears the camera parent, GEN re-parents to built camera
        if o.get('parent') != e['parent']:
            wrong.append((n, o.get('parent'), e['parent']))
    assert not wrong, ('layout parent != library census parent', wrong)
    for d in done:                      # the copied basis must equal the census exactly (rerun keeps it)
        o, e = objs[d['object']], cen[d['object']]
        assert o['mpi'] == census_mpi_rows(e['parentinv']) and o['loc'] == e['loc'] and \
            o['rot_euler'] == e['rot'] and o['scale'] == e['size'], ('re-parented basis != census', d['object'])
    return done


# ------------------------------------------------------------------ handle enums (U3-SPEC-MERGE-2)
DUMP_HANDLE_SPELLING = {'ALIGN': 'ALIGNED'}     # the v6 dump writes ALIGN; Blender's keyframe handle enum is ALIGNED


def normalise_handles(look, anim):
    """Every kept key handle carries a Blender enum (sparse_keys.HANDLE_TYPES). The dump spelling ALIGN becomes
    ALIGNED; any other value outside the vocabulary refuses by name (build_unit would silently set FREE)."""
    from sparse_keys import HANDLE_TYPES
    fixed, bad = [], []

    def keys_of():
        for p in look['params']:
            yield 'look', p.get('owner'), p.get('path'), p.get('keys') or []
        for lst in ('channels',):
            for c in anim[lst]:
                yield 'anim', c.get('owner'), c.get('path'), c.get('keys') or []
    for src, owner, path, keys in keys_of():
        for i, k in enumerate(keys):
            if not isinstance(k, dict):
                continue
            for h in ('h1', 'h2'):
                if h not in k:
                    continue
                v = k[h]
                if v in DUMP_HANDLE_SPELLING:
                    k[h] = DUMP_HANDLE_SPELLING[v]
                    fixed.append({'src': src, 'owner': owner, 'path': path, 'key': i, 'handle': h, 'from': v, 'to': k[h]})
                elif v not in HANDLE_TYPES:
                    bad.append((src, owner, path, i, h, v))
    assert not bad, ('key handle enum not a Blender handle type', bad)
    return fixed


def main(check=False):
    import blend_census as B
    rep = {'job': 'U3-SPEC-MERGE-2'}
    cam = J(os.path.join(SPEC, 'camera.json')); camfill = J(os.path.join(U3, 'spec-camera-fill.json'))
    cam = merge_camera(cam, camfill, rep)

    bm = J(os.path.join(SPEC, 'boats_map.json')); bfill = J(os.path.join(U3, 'spec-boats-map-fill.json'))
    bm['boats'] = copy.deepcopy(bfill['boats']); rep['boats_map'] = len(bm['boats'])

    hub = J(os.path.join(U3, 'spec-hub-fill.json'))['hub']['point']
    sets = J(os.path.join(SPEC, 'sets.json'))
    assert sets['grid']['instance']['origin'] == hub, ('grid origin != reviewed hub point', sets['grid']['instance']['origin'], hub)
    assert all(isinstance(p, int) for p in sets['grid']['instance']['pulses']), 'grid pulses must be frame numbers'
    if sets['groups'].get('rigid_movers') == []:
        sets['groups']['rigid_movers'] = {}
    rep['sets'] = {'rigid_movers': 'dict', 'grid_origin_eq_hub': True}

    rnd = J(os.path.join(SPEC, 'render.json'))
    for m in rnd['markers']:
        assert len(m) == 2 or (len(m) == 3 and m[2] is None), ('marker third value not null', m)
    rnd['markers'] = [[m[0], m[1]] for m in rnd['markers']]
    rep['markers'] = len(rnd['markers'])

    assets = J(os.path.join(SPEC, 'assets.json'))
    lib = B.census(os.path.join(ROOT, assets['library']))
    libobj, libmat = set(lib['objects']), set(lib['materials'])
    g = assets['groups'][PAPER]
    g['animated'] = list(g['members'])
    if PAPER not in assets['animated_root']['groups']:
        assets['animated_root']['groups'].append(PAPER)
    if isinstance(assets.get('label_rescale'), str) and 'TODO' in assets['label_rescale']:
        assets['label_rescale'] = None   # no label rescaled in the library (u3-assets-extract labels = v6 scale); Unit 2 form
    # group membership = what the reviewed library's collections hold (the 105 excluded objects:
    # v6 arrow rigs/cones, v6 grid, leaders/tethers, B023 history rigs -- built by the arrow layer or replaced)
    excl = sorted({n for gg in assets['groups'].values() for n in gg['members'] if n not in libobj})
    for gg in assets['groups'].values():
        gg['members'] = [n for n in gg['members'] if n in libobj]
        gg['animated'] = [n for n in gg.get('animated', []) if n in libobj]
    rep['assets'] = {'paper_animated': len(g['animated']), 'label_rescale': None,
                     'group_members_removed_not_in_library': excl}

    # arrow / leader materials resolve exactly in the library
    arrows = J(os.path.join(SPEC, 'arrows.json')); leaders = J(os.path.join(SPEC, 'leaders.json'))
    mf = J(os.path.join(ROOT, 'work/arrow-layer-2/material-fill-v6.json'))
    miss = []
    for e in arrows['map_arrows']['items'] + arrows['history_axis']:
        sh = e['material']['shaft']
        for nm in (sh if isinstance(sh, list) else [sh]) + [e['material']['head']]:
            if nm not in libmat:
                miss.append((e['id'], nm))
    for it in leaders['items'] + leaders['more_items']:
        if it['material'] not in libmat:
            miss.append((it['id'], it['material']))
    for e in arrows['map_arrows']['items']:
        want = mf['map_arrows'][e['id']]
        assert e['material']['shaft'] == want['shaft'] and e['material']['head'] == want['head'], ('arrow material != fill', e['id'])
    assert not miss, ('arrow/leader materials missing from library', miss)
    rep['materials'] = 'all arrow/leader material names resolve in u3_props.blend and equal material-fill-v6'

    look = J(os.path.join(SPEC, 'look.json'))
    unresolved = sorted({p.get('owner') for p in look['params'] if p.get('owner_kind') == 'MATERIAL'
                         and p.get('owner') not in libmat})
    rep['look_material_owners_unresolved'] = unresolved

    ws = set(B.census(os.path.join(ROOT, sets['library']['path']))['objects'])
    dic = set(B.census(os.path.join(ROOT, 'kit/assets/dictionary.blend'))['objects'])
    known = libobj | ws | dic | {cam['object']}
    dump = J(os.path.join(U3, 'dump/dump-v6.json'))
    parents = {o['name']: (o['parent']['name'] if isinstance(o.get('parent'), dict) else o.get('parent'))
               for o in dump['objects']}
    anim = J(os.path.join(SPEC, 'anim.json')); hide = J(os.path.join(SPEC, 'u3-hide-render.json'))
    camrows = []
    for lst in ('channels', 'static'):
        keep = []
        for ch in anim[lst]:
            if ch.get('owner_kind', 'OBJECT') == 'OBJECT' and ch.get('owner') == cam['object']:
                camrows.append({'list': 'anim.' + lst, 'owner': ch['owner'], 'path': ch.get('path'),
                                'index': ch.get('index'), 'action': 'drop',
                                'reason': 'v6 baked camera keys; the reviewed dolly rig (camera.json rig, L6) moves the '
                                          'camera and clears its animation (rigs.camera_dolly_rig)'})
            else:
                keep.append(ch)
        anim[lst] = keep
    anim, hide = merge_anim_hide(anim, hide, known, parents, rep)
    rep['rows'] = camrows + rep['rows']
    layout = J(os.path.join(SPEC, 'layout.json'))
    lay_drop = sorted(n for n in layout['objects'] if n not in known)
    assert set(lay_drop) <= set(excl), ('layout objects outside every library and not excluded', sorted(set(lay_drop) - set(excl)))
    for n in lay_drop:
        del layout['objects'][n]
    assert all(n in known for n in layout['delta_objects']), 'delta object outside the libraries'
    rep['layout_dropped_excluded'] = lay_drop
    rep['layout_reparented_from_census'] = reparent_from_census(layout, lib, cam['object'])
    rep['handle_enums_normalised'] = normalise_handles(look, anim)
    if check:
        print(json.dumps({k: v for k, v in rep.items() if k != 'rows'}, indent=1)); return rep
    W(os.path.join(SPEC, 'camera.json'), cam); W(os.path.join(SPEC, 'boats_map.json'), bm)
    W(os.path.join(SPEC, 'sets.json'), sets); W(os.path.join(SPEC, 'render.json'), rnd)
    W(os.path.join(SPEC, 'assets.json'), assets); W(os.path.join(SPEC, 'anim.json'), anim)
    W(os.path.join(SPEC, 'u3-hide-render.json'), hide); W(os.path.join(SPEC, 'layout.json'), layout)
    W(os.path.join(SPEC, 'look.json'), look)
    if os.environ.get('SZ_MERGE_SPEC'):
        W(SPEC.rstrip('/') + '.merge-proof.json', rep)      # temp copies never overwrite the real proof
    else:
        os.makedirs(os.path.join(U3, 'proof'), exist_ok=True)
        W(os.path.join(U3, 'proof/spec-merge.json'), rep)
    print(json.dumps({k: v for k, v in rep.items() if k != 'rows'}, indent=1))
    print('rows', len(rep['rows']))
    return rep


if __name__ == '__main__':
    main('--check' in sys.argv)
