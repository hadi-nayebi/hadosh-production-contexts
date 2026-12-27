"""U4-SPEC-MERGE (Dec 26 2026): copy the reviewed Unit 4 fills into unit4-build/spec/*.json so chunk C1
(frames 1-680) builds. Port of unit3-build/merge_spec_u3.py (Unit 3 as built); the Unit 3 layout/anim
reconciliation steps are already done by extract_spec_u4.py + apply_c1_decisions_u4.py (U4-SPEC-FILL), so only
the fill copies and the coordinator's requirements remain here.

Idempotent and re-runnable (re-run when spec-rows-A-fill.json / spec-rows-B-fill.json land, or after a spec regen).
Never derives a new film value: every value is copied from a reviewed fill, the Unit 3 GEN spec/dump, the watched
v5 dump (REFV5-3) or ref-v5-requirements.json, and each transformation is declared in proof/spec-merge-u4.json.

  python3 unit4-build/merge_spec_u4.py [--check]     (--check: compute + print, write nothing)

Steps
  1 camera  : rig = spec-camera-fill.json rig (13 RIG_KEYS, U3 list) + reframe_for_map_true_xy False (Unit 3 GEN value:
              the rig reproduces v3 within 0.0015 px, no map reframe). aim remap keys thinned only below Blender's key
              merge gap (U3 rule; Unit 4 min gap 1.84e-4 > 1.2e-4, so none dropped). DOF stays off (dof-off). CO-1
              proof: Unit 3 GEN last-frame scene camera == v3 f1 camera (3->4 join).
  2 boats   : 12 shared boats keep Unit 3 GEN rows (already in spec, asserted equal to unit3-build/spec); cutter row =
              REFV5-1 (-60.5202 deg, 0.709); arrows.json cutter length = 0.709 (kit: one length, never two);
              overlap_episodes = [] (Unit 3 GEN as built: kit chunk scope dropped it in every U3 chunk, the static
              per-item overlap factors carry the shrink; Hadi's LOCK-U3 verdict Dec 26 15:21 "even shrink as built").
  3 props   : boat-attached props re-placed from boats_map with the Unit 3 GEN relation (pin XY = hub + (length +
              PIN_BEYOND) x dir(angle), PIN_BEYOND = 0.091 measured on all 12 Unit 3 GEN pins at f4084):
              Map pin | <b>          XY = pin XY
              B039 | Vertical projection <b>   XY = pin XY   (v3: equals pin XY every frame; drops are its children)
              B037 | Lift <b>        Y  = pin Y   (v3: world y,z = pin y,z, x a fixed column)
              Word | <b> cards are NOT boat-attached in position (Unit 3 GEN f4084 == v3 f1, identical) -> unchanged.
  4 print   : REFV5-3: B040 | Photograph is a world object at the watched v5 world pose at the hold (f748); its
              scale keys (1.0 = shown) are multiplied by the v5 world scale; children ride with it.
  5 sound   : mix.proof from spec-sound-fill.json; shutter 1115243 asserted; pauses stay [] (see README: the trims
              [[119,-9],[1290,-3]] are a post-compare retime of a COPY, build_u4_audio.py --retime; spec frames 1962).
  6 leaders : print.placement = REFV5-3 decision text (v5 world spot, C2 photo job applies).
  7 SIGN    : v3 local LANGUAGE MODELS sign assembly rows (10 static_set names the linked kit/workshop_set.blend
              holds) dropped from layout and hide.always_hidden: as rows they hid the LINKED sign (Hadi: never
              disappears). Unit 3 layout carries none of them.
  8 rows    : spec-rows-A-fill.json / spec-rows-B-fill.json (U4-C1-ROWS-A/B) applied when present (schema in README).
  9 TODO    : TODO-FILL.tsv rows whose marker this merge filled are removed; ROUNDTRIP + U4-PHOTO-C2 rows stay.
 10 DECISIONS-APPLIED: SIGN, CO-1 -> spec; rows owned by ROWS-A/B -> the fill's disposition when merged.
"""
import copy, json, math, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
U4 = os.path.join(ROOT, 'unit4-build')
U3 = os.path.join(ROOT, 'unit3-build')
SPEC = os.environ.get('SZ_MERGE_SPEC') or os.path.join(U4, 'spec')

RIG_KEYS = ('controller', 'prop', 'start', 'end', 'look', 'target', 'track', 'constraint',
            'rail_resolution', 'camera_rail', 'aim_rail', 'dolly_keys', 'aim_remap_keys')
MIN_GAP = 1.2e-4
HOLD = (97, 1842)
CAM = 'Camera | Wide \u2192 Tray'
BOATS13 = ('canoe', 'carrack', 'coracle', 'cutter', 'galleon', 'houseboat', 'hovercraft', 'kayak', 'longship',
           'runabout', 'speedboat', 'trireme', 'yacht')
PIN_BEYOND = 0.091
SIGN_ROWS = ('B007 | LANGUAGE MODELS', 'B007 | On the back bench', 'Models | base', 'Models | base.001', 'Models | body',
             'Models | brass pin', 'Models | brass pin.001', 'Models | fine keyline', 'Models | inset', 'Models | panel')
PRINT = 'B040 | Photograph'
PRINT_HOLD = 748
ROW_FILLS = {'U4-C1-ROWS-A': ('spec-rows-A-fill.json', ('OG-4', 'OG-6', 'NE-7', 'BC-1', 'BC-2', 'NE-2')),
             'U4-C1-ROWS-B': ('spec-rows-B-fill.json', ('SO-5', 'MG-3', 'AR-4', 'NE-1', 'CC-1', 'CC-2', 'RD-J28', 'CO-6'))}
TODO_FILLED = {  # TODO-FILL.tsv path -> owner whose fill this merge copies
    **{'camera.json.rig.%s' % k: 'U4-RIG-FILLS' for k in RIG_KEYS + ('reframe_for_map_true_xy',)},
    'arrows.json.overlap_episodes': 'LOCK-U3', 'leaders.json.print.placement': 'U4-GEN-INPUTS',
    'sound.json.mix.proof': 'U4-COMPARE-GATE-AUDIO'}


def J(p):
    return json.load(open(p))


def W(p, d):
    tmp = p + '.tmp'
    with open(tmp, 'w') as f:
        json.dump(d, f, indent=1, ensure_ascii=False)
        f.write('\n')
    os.replace(tmp, p)


def load_dump(d, label):
    import numpy as np
    m = J(os.path.join(d, label + '.json'))
    mw = np.memmap(os.path.join(d, label + '.mw.f32'), dtype='<f4', mode='r', shape=tuple(m['shapes']['mw.f32']))
    return m, mw.reshape(m['shapes']['mw.f32'][0], m['shapes']['mw.f32'][1], 3, 4)


# ------------------------------------------------------------------ 1 camera
def thin_remap(keys, hold_x):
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
                keep[drop] = False; changed = True
                break
    assert all(keep), ('Unit 4 remap keys closer than the merge gap: re-handle rule needed (U3 merge_spec_u3.thin_remap)',
                       [i for i, k in enumerate(keep) if not k])
    return [copy.deepcopy(k) for k in keys], []


def merge_camera(cam, fill, rep):
    rig = fill['rig']
    assert fill['object'] == cam['object'] == CAM and fill['data']['name'] == cam['data']['name'], 'camera object/data differ'
    hold = [k for k in rig['dolly_keys'] if k['co'][0] == float(HOLD[0])]
    assert hold, 'no dolly key at the hold start f%d' % HOLD[0]
    assert rig.get('holds') == [list(HOLD)], ('fill hold span changed', rig.get('holds'))
    new = {k: copy.deepcopy(rig[k]) for k in RIG_KEYS}
    new['aim_remap_keys'], dropped = thin_remap(rig['aim_remap_keys'], hold[0]['co'][1])
    new['reframe_for_map_true_xy'] = False
    assert cam['data'].get('dof') is False, 'camera DOF must stay off (dof-off)'
    pr = fill['proof']
    assert pr['model'] == 'blender' and pr['worst_px'] <= pr['tol_px'] and pr['c1_worst_px'] <= pr['tol_px'], pr
    cam['rig'] = new
    rep['camera'] = {'copied': list(RIG_KEYS), 'reframe_for_map_true_xy': False, 'remap_keys_dropped': dropped,
                     'keys': [len(new['dolly_keys']), len(new['aim_remap_keys'])],
                     'proof_from_fill': {k: pr[k] for k in ('worst_px', 'worst_frame', 'c1_worst_px', 'tol_px', 'by')},
                     'known_false_flag': 'spec_eval camera_rig_matrix 0.0819 px f95-96 (remap unscaled); camera judged '
                                         'by the GEN dump compare in px (coordinator 14:16 (e)); spec_eval not patched mid-unit',
                     'dof': 'off (dof-off declared; v3 DOF f-stop/focus channels not carried)'}
    return cam


def co1_proof(rep):
    import numpy as np
    m3, w3 = load_dump(os.path.join(U3, 'dump-gen-c06'), 'gen')
    m4, w4 = load_dump(os.path.join(U4, 'dump'), 'v3')
    a = np.array(w3[-1, m3['keys'].index(m3['camera_key_exact'])], dtype=float)
    b = np.array(w4[0, m4['keys'].index(CAM)], dtype=float)
    e = float(np.abs(a - b).max())
    assert m3['frames'][1] == 4084 and e < 1e-5, ('Unit 3 GEN end camera != v3 f1 camera', e)
    rep['co1'] = {'unit3_gen_f4084_vs_v3_f1_max_abs': e, 'unit3_key': m3['camera_key_exact'],
                  'rig_c1_worst_px_vs_v3': J(os.path.join(U4, 'spec-camera-fill.json'))['proof']['c1_worst_px']}


# ------------------------------------------------------------------ 2 boats
def merge_boats(bm, arrows, req, rep):
    u3 = {b['boat']: b for b in J(os.path.join(U3, 'spec/boats_map.json'))['boats']}
    r1 = [i for i in req['items'] if i['id'] == 'REFV5-1'][0]
    ang, ln = -60.5202, 0.709
    assert 'angle_deg -60.5202, length 0.709' in r1['decision'], ('REFV5-1 decision text changed', r1['decision'][:120])
    rows = {b['boat']: b for b in bm['boats']}
    assert set(rows) == set(BOATS13), sorted(rows)
    for b, r in rows.items():
        if b == 'cutter':
            continue
        assert r == u3[b], ('shared boat row != Unit 3 GEN', b, r, u3[b])
    was = dict(rows['cutter'])
    rows['cutter'].update(angle_deg=ang, length=ln)
    items = {i['id']: i for i in arrows['map_arrows']['items']}
    u3a = {i['id']: i for i in J(os.path.join(U3, 'spec/arrows.json'))['map_arrows']['items']}
    for b, it in items.items():
        if b != 'cutter':
            assert it == u3a[b], ('shared boat arrow != Unit 3 GEN', b)
    cw = items['cutter']['length']
    items['cutter']['length'] = ln
    assert abs(items['cutter']['shaft_d'] - 0.018) < 1e-6, ('cutter rest shaft not 0.018', items['cutter']['shaft_d'])
    for b in BOATS13:
        assert abs(rows[b]['length'] - items[b]['length']) < 1e-9, ('boats_map length != arrow length', b)
    arrows['overlap_episodes'] = []
    rep['boats'] = {'shared_equal_unit3_gen': 12, 'cutter_row': [was, rows['cutter']], 'cutter_arrow_length': [cw, ln],
                    'cutter_shaft_d': items['cutter']['shaft_d'], 'overlap_episodes': '[] (Unit 3 GEN as built)'}


# ------------------------------------------------------------------ 3 boat-attached props
def pin_xy(row):
    a = math.radians(row['angle_deg']); r = row['length'] + PIN_BEYOND
    return [r * math.cos(a), r * math.sin(a)]


def check_pin_relation(rep):
    """PIN_BEYOND from all 12 Unit 3 GEN pins at its last frame (never typed): r - length, angle = story angle."""
    import numpy as np
    m3, w3 = load_dump(os.path.join(U3, 'dump-gen-c06'), 'gen')
    u3 = {b['boat']: b for b in J(os.path.join(U3, 'spec/boats_map.json'))['boats']}
    hub = np.array([0.1, -0.58])
    worst = 0.0
    for b, row in u3.items():
        t = np.array(w3[-1, m3['keys'].index('Map pin | %s' % b)], dtype=float)[:, 3]
        want = hub + np.array(pin_xy(row))
        worst = max(worst, float(np.abs(t[:2] - want).max()))
    assert worst < 1e-5, ('Unit 3 GEN pins do not follow hub + (length + %.3f) dir(angle)' % PIN_BEYOND, worst)
    rep['pin_relation_unit3_gen_worst'] = worst


def v3_relations(rep):
    """Measured on the v3 dump (all 1962 frames): Vertical projection XY == pin XY, Lift y == pin y."""
    import numpy as np
    m4, w4 = load_dump(os.path.join(U4, 'dump'), 'v3')
    k = m4['keys']
    out = {}
    for b in BOATS13:
        pin = np.array(w4[:, k.index('Map pin | %s' % b), :, 3], dtype=float)
        vp = 'B039 | Vertical projection %s' % b
        if vp in k:
            d = float(np.abs(np.array(w4[:, k.index(vp), :2, 3], dtype=float) - pin[:, :2]).max())
            assert d < 1e-4, ('v3 %s XY != pin XY' % vp, d); out[vp] = ('xy', d)
        li = 'B037 | Lift %s' % b
        if li in k:
            d = float(np.abs(np.array(w4[:, k.index(li), 1, 3], dtype=float) - pin[:, 1]).max())
            assert d < 1e-4, ('v3 %s y != pin y' % li, d); out[li] = ('y', d)
    rep['v3_relations'] = out
    return out


def replace_props(layout, bm, rel, rep):
    L = layout['objects']
    rows = {b['boat']: b for b in bm['boats']}
    hub = [0.1, -0.58]
    moved = []

    def origin_ok(n):          # parent chain to an origin empty at the hub, identity rotation/scale/mpi
        o = L[n]; p = o.get('parent'); chain = []
        while p:
            q = L[p]; chain.append(p)
            ident = [[1.0, 0, 0, 0], [0, 1.0, 0, 0], [0, 0, 1.0, 0], [0, 0, 0, 1.0]]
            assert q['rot_euler'] == [0.0, 0.0, 0.0] and q['scale'] == [1.0, 1.0, 1.0] and \
                (q.get('mpi') is None or all(abs(q['mpi'][i][j] - ident[i][j]) < 1e-12 for i in range(4) for j in range(4))), \
                ('non-identity parent on a boat prop chain', n, p)
            p = q.get('parent')
        top = L[chain[-1]]
        assert abs(top['loc'][0] - hub[0]) < 1e-6 and abs(top['loc'][1] - hub[1]) < 1e-6, ('prop root not at hub', n, chain)
        assert all(L[c]['loc'][:2] == [0.0, 0.0] for c in chain[:-1]), ('intermediate parent offset XY', n, chain)
        ident = o.get('mpi')
        assert ident is None or all(abs(ident[i][j] - (1.0 if i == j else 0.0)) < 1e-12 for i in range(4) for j in range(4)), \
            ('prop parent inverse not identity', n)
    old_pin = {b: list(L['Map pin | %s' % b]['loc'][:2]) for b in BOATS13}
    handled = set()
    for b in BOATS13:
        xy = pin_xy(rows[b])
        for n, mode in (('Map pin | %s' % b, 'xy'), ('B039 | Vertical projection %s' % b, 'xy'), ('B037 | Lift %s' % b, 'y')):
            if n not in L:
                continue
            if n.startswith('B0'):
                assert rel.get(n, (None,))[0] == mode, ('relation not measured in v3', n)
            origin_ok(n)
            old = list(L[n]['loc'])
            if mode == 'xy':
                L[n]['loc'] = [xy[0], xy[1], old[2]]
            else:
                L[n]['loc'] = [old[0], xy[1], old[2]]
            handled.add(n)
            if old != L[n]['loc']:
                moved.append({'object': n, 'boat': b, 'mode': mode, 'from': old[:2], 'to': L[n]['loc'][:2],
                              'shift': math.hypot(L[n]['loc'][0] - old[0], L[n]['loc'][1] - old[1])})
    # any other layout object standing on a pin's spot in the same hub frame (e.g. B038 | Plumb line /
    # Size and history stay fixed on the speedboat pin) is boat-attached: it moves with the pin. Children follow.
    for b in BOATS13:
        xy = pin_xy(rows[b]); ox = old_pin[b]
        if math.hypot(xy[0] - ox[0], xy[1] - ox[1]) < 1e-6:
            continue
        for n, o in L.items():
            if n in handled or not o.get('parent') or o['loc'][:2] == [0.0, 0.0]:
                continue
            if abs(o['loc'][0] - ox[0]) < 1e-6 and abs(o['loc'][1] - ox[1]) < 1e-6:
                origin_ok(n)
                old = list(o['loc']); o['loc'] = [xy[0], xy[1], old[2]]; handled.add(n)
                moved.append({'object': n, 'boat': b, 'mode': 'xy (stands on the pin spot)', 'from': old[:2],
                              'to': o['loc'][:2], 'shift': math.hypot(o['loc'][0] - old[0], o['loc'][1] - old[1])})
    rep['props_replaced'] = moved
    rep['props_not_moved'] = {'Word | <boat>': 'cards are not boat-attached in position: Unit 3 GEN f4084 == v3 f1 for all '
                                                '12 shared cards (measured) -> no jump without a move; CC-1/CC-2 offsets owned by U4-C1-ROWS-B',
                              'B039 | Drop <boat>.NNN': 'children of Vertical projection (move with it)',
                              'Model | <boat>': 'child of B037 | Lift <boat> (moves with it)'}


def attached_scan(rep):
    """Information: any other v3 object whose world XY equals a moving boat's pin XY on sampled frames."""
    import numpy as np
    m4, w4 = load_dump(os.path.join(U4, 'dump'), 'v3')
    k = m4['keys']; fr = [0, 200, 400, 600, 679]
    handled = {'Map pin | %s', 'B039 | Vertical projection %s', 'B037 | Lift %s'}
    hits = {}
    for b in ('canoe', 'kayak', 'hovercraft', 'houseboat', 'speedboat', 'cutter'):
        pin = np.array(w4[fr, k.index('Map pin | %s' % b), :2, 3], dtype=float)
        allxy = np.array(w4[fr][:, :, :2, 3], dtype=float)
        d = np.abs(allxy - pin[:, None, :]).max(axis=2)
        for j in np.nonzero((d < 1e-4).any(axis=0))[0]:
            n = k[int(j)]
            if n not in {h % b for h in handled} and not n.startswith('B039 | Drop') and not n.startswith('Model | '):
                hits.setdefault(b, []).append(n)
    rep['attached_scan_unhandled'] = hits
    return hits


# ------------------------------------------------------------------ 4 print (REFV5-3)
def merge_print(layout, anim, req, rep):
    import numpy as np
    L = layout['objects']; o = L[PRINT]
    r3 = [i for i in req['items'] if i['id'] == 'REFV5-3'][0]
    assert 'world objects' in r3['decision'], r3['decision'][:100]
    m5, w5 = load_dump(os.path.join(U4, 'dump-v5'), 'v5')
    f0 = m5['frames'][0]
    M = np.array(w5[PRINT_HOLD - f0, m5['keys'].index(PRINT)], dtype=float)
    s = np.linalg.norm(M[:, :3], axis=0)
    R = M[:, :3] / s
    assert abs(np.linalg.det(R) - 1) < 1e-4, ('v5 print rotation not orthonormal', np.linalg.det(R))
    # Blender XYZ Euler from R (R = Rz Ry Rx)
    ry = math.asin(max(-1.0, min(1.0, -R[2, 0])))
    rx = math.atan2(R[2, 1], R[2, 2]); rz = math.atan2(R[1, 0], R[0, 0])
    if o.get('parent') == CAM:
        sc = {}
        for c in anim['channels']:
            if c.get('owner') == PRINT and c.get('path') == 'scale':
                f = float(s[c['index']])
                for kk in c['keys']:
                    for h in ('co', 'hl', 'hr'):
                        if h in kk:
                            kk[h] = [kk[h][0], kk[h][1] * f]
                sc[c['index']] = f
        assert sorted(sc) == [0, 1, 2], ('print scale channels', sc)
        o.update(parent=None, parent_type='OBJECT', mpi=[[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0],
                                                          [0.0, 0.0, 0.0, 1.0]],
                 loc=[float(x) for x in M[:, 3]], rot_euler=[rx, ry, rz], rot_mode='XYZ',
                 scale=[float(x) * 1e-05 for x in s])
        rep['print'] = {'action': 'camera child -> world object at v5 hold pose', 'v5_frame': PRINT_HOLD,
                        'loc': o['loc'], 'rot_euler': o['rot_euler'], 'world_scale': [float(x) for x in s],
                        'scale_keys_multiplied': sc}
    else:
        assert o.get('parent') is None, ('print parent neither camera nor world', o.get('parent'))
        rep['print'] = {'action': 'already a world object (re-run)', 'loc': o['loc']}
    kids = [n for n, v in L.items() if v.get('parent') == PRINT]
    assert sorted(kids) == ['Photo | Full frame', 'Photo | paper', 'Photo | rim'], kids
    rep['print']['children_ride'] = kids
    rep['print']['camera_children'] = sorted(n for n, v in L.items() if v.get('parent') == CAM)

def strip_unbuildable(spec, rep):
    """Rows the builder cannot apply to this unit (dryrun --range 1-680, Dec 26 15:39):
    (a) keyed channels on the camera object: the camera is built by L6_camera from camera.json.rig (the reviewed
        rig reproduces the v3 camera within 0.0015 px), so v3 location/rotation keys on it are a second driver.
        Unit 3 spec carries none. Dropped; rig is the one driver.
    (b) anim/hide rows on linked static-set objects (the 8 CRT parts, hidden 1-1949 in v3): the set is linked
        with no override (asset_place.link_static_set), so nothing in the shot can key them. Rows dropped and
        declared in intended-differences set-extras-dropped; the CRT shell shows as the linked set draws it
        (the C1 camera looks down at the tray, away from the CRT at the back). Archive: a set-override route."""
    anim, hide, L = spec['anim.json'], spec['u4-hide-render.json'], spec['layout.json']['objects']
    ss = {n for n, v in L.items() if v['group'] == 'static_set'}
    dropped = {'camera_keyed': [], 'set_anim': [], 'set_hide': []}
    for lst in ('channels', 'static'):
        keep = []
        for c in anim[lst]:
            if c['owner'] == CAM and c.get('keys'):
                dropped['camera_keyed'].append('%s[%s] %d keys' % (c['path'], c['index'], len(c['keys']))); continue
            if c['owner'] in ss:
                dropped['set_anim'].append('%s %s[%s]' % (c['owner'], c['path'], c['index'])); continue
            keep.append(c)
        anim[lst] = keep
    for n in sorted(set(hide['objects']) & ss):
        dropped['set_hide'].append('%s %s' % (n, hide['objects'][n]['runs'])); del hide['objects'][n]
    rep['unbuildable_rows'] = dropped
    d = {x['id']: x for x in spec['intended-differences.json']['differences']}
    e = d['set-extras-dropped']
    e['what'] = (e['what'] + ' Unit 4: the 8 CRT shell parts (bevel lip, cream housing, face gasket, glass, screen '
                 'surround, shadow recess, shell gasket, tapered rear hood) were hide_render in v3 f1-1949; the linked '
                 'workshop set cannot be keyed per object, so they draw as the set draws them (behind the C1 camera '
                 'view of the tray). U4-SPEC-MERGE dropped their anim/hide rows; set-override route archived.')
    e['objects'] = sorted(set(e.get('objects') or []) | {x.split(' hide')[0] for x in dropped['set_anim']})
    e['status'] = 'applied U4-SPEC-MERGE Dec 26 2026 (dryrun blocker)'

def cutter_anim_rescale(spec, rep):
    """REFV5-1 cutter length 0.919157245 -> 0.709: the arrow rig keys (Head | cutter location x, Length | cutter
    scale x) carry the v3 length; arrow_layer.anim_problems refuses a settle != plan rest (0.556). Scale every key
    value (and handles) by new/old so the draw-on shape is kept and the settle equals the plan rest exactly."""
    anim = spec['anim.json']
    # cutter and speedboat now share length 0.709 and sit 0.48 deg apart: same overlap shrink as speedboat
    # (factor 0.627 -> head_len 0.153 x 0.627 = 0.0959, plan rest shaft 0.709-0.153 = 0.556; LOCK-U3 even shrink)
    it = [i for i in spec['arrows.json']['map_arrows']['items'] if i['id'] == 'cutter'][0]
    sp = [i for i in spec['arrows.json']['map_arrows']['items'] if i['id'] == 'speedboat'][0]
    it['overlap'] = dict(sp['overlap']); it['clearance'] = sp['clearance']
    f = 0.6130689978599548 / 0.7661572694778442; f2 = 0.6130689978599548 / 0.556; done = []
    for c in anim['channels']:
        if c['owner'] in ('Head | cutter', 'Length | cutter') and c['path'] in ('location', 'scale') and c['index'] == 0:
            last = c['keys'][-1]['co'][1]
            if abs(last - 0.6130689978599548) < 1e-6:
                continue
            assert abs(last - 0.7661572694778442) < 1e-9 or abs(last - 0.556) < 1e-9, ('cutter settle', c['owner'], last)
            f = f if abs(last - 0.7661572694778442) < 1e-9 else f2
            for k in c['keys']:
                for h in ('co', 'hl', 'hr'):
                    if h in k: k[h] = [k[h][0], k[h][1] * f]
            done.append('%s %s %d keys x%.9f -> settle %.6f' % (c['owner'], c['path'], len(c['keys']), f, c['keys'][-1]['co'][1]))
    rep['cutter_anim'] = done


def update_intended(idf, rep):
    d = {x['id']: x for x in idf['differences']}
    b = d['boats-u3-continuity']
    moved = sorted({m['object'] for m in rep['props_replaced'] if m['shift'] > 1e-6})
    base = [o for o in b['objects'] if o.startswith('Vector |')]
    b['objects'] = sorted(set(base) | {'Vector | cutter', 'Vector | hovercraft'} | set(moved))
    b['what'] = ('12 shared boats keep Unit 3 GEN boats_map/arrow values (v3 rows 2-3 deg off, some longer); cutter = REFV5-1 '
                 '(-60.5202 deg, 0.709; arrow length 0.709, rest shaft 0.018); boat-attached props re-placed from boats_map with the '
                 'Unit 3 GEN relation pin XY = hub + (length + 0.091) dir(angle) (measured on all 12 U3 GEN pins): Map pin and '
                 'B039 | Vertical projection XY = pin XY; B037 | Lift y = pin y (v3: equal every frame; x column kept - inferred '
                 'from the measured relation); B038 | Plumb line + Size and history stay fixed stand on the speedboat pin spot '
                 '(move with it); children (Porcelain pins, Drops, Models, Focus rings) follow; Word | <boat> cards are not '
                 'position-attached (U3 GEN f4084 == v3 f1), unchanged here; leaders ride the kit arrow heads (U4-SPEC-MERGE applied)')
    b['proof'] = ('frame 1 boat arrows equal Unit 3 GEN last frame (0 px jump at the join); Map pin world XY == Unit 3 GEN f4084 '
                  'within 1e-4 for the 12 shared boats; proof/spec-merge-u4.json props_replaced')
    b['status'] = 'applied U4-SPEC-MERGE Dec 26 2026 (declared U4-SPEC-FILL from CO-3, coordinator 14:16)'
    pw = d['print-world']
    pw['what'] = ('B040 | Photograph print is a world object (not camera-parented) at the watched v5 spot at the hold f748 '
                  '(REFV5-3 accepted default: loc %s, world scale %.3f); Photo | rim/paper/Full frame ride with it; only '
                  'B040 viewfinder and Flash stay on the camera' % ([round(x, 3) for x in rep['print']['loc']],
                                                                     rep['print'].get('world_scale', [0])[0] or 0))
    pw['status'] = 'applied U4-SPEC-MERGE Dec 26 2026 (REFV5-3, U4-REF-V5-DIFF)'
    rp = d['retime-pending']
    rp['proof'] = ('spec frame_end 1962 and sound.mix.pauses []; the approved trims ride as sound.json post_compare_retime '
                   '(build_u4_audio.py --retime on a copy -> 1950)')
    rep['intended_updated'] = ['boats-u3-continuity', 'print-world', 'retime-pending']


# ------------------------------------------------------------------ 7 SIGN
def drop_sign(layout, hide, anim, look, rep):
    import sys as _s
    _s.path.insert(0, os.path.join(ROOT, 'kit'))
    import blend_census as B
    ws = set(B.census(os.path.join(ROOT, 'kit/workshop_set.blend'))['objects'])
    assert set(SIGN_ROWS) <= ws, ('sign rows not all in the linked workshop set', sorted(set(SIGN_ROWS) - ws))
    u3 = J(os.path.join(U3, 'spec/layout.json'))['objects']
    assert not (set(SIGN_ROWS) & set(u3)), 'Unit 3 layout carries a sign row'
    dropped = {'layout': [], 'always_hidden': [], 'always_visible': [], 'hide.objects': [], 'anim': 0, 'look': 0}
    for n in SIGN_ROWS:
        if n in layout['objects']:
            assert layout['objects'][n]['group'] == 'static_set', n
            del layout['objects'][n]; dropped['layout'].append(n)
        for lst in ('always_hidden', 'always_visible'):
            if n in hide[lst]:
                hide[lst].remove(n); dropped[lst].append(n)
        if n in hide['objects']:
            del hide['objects'][n]; dropped['hide.objects'].append(n)
    orphan = sorted(n for n, v in layout['objects'].items() if v.get('parent') in SIGN_ROWS)
    assert not orphan, ('kept layout objects parented to a dropped sign row', orphan)
    for lst in ('channels', 'static'):
        before = len(anim[lst]); anim[lst] = [c for c in anim[lst] if c.get('owner') not in SIGN_ROWS]
        dropped['anim'] += before - len(anim[lst])
    before = len(look['params']); look['params'] = [p for p in look['params'] if p.get('owner') not in SIGN_ROWS]
    dropped['look'] = before - len(look['params'])
    rep['sign'] = dropped
    return dropped


# ------------------------------------------------------------------ 8 row fills (U4-C1-ROWS-A/B)
JOBS = os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops/jobs.json')
LANDED = ('code-done', 'review', 'done')   # a row fill is merged only once its job says the fill is finished
ROW_DISP = {'U4-C1-ROWS-A': {'OG-4': 'spec', 'OG-6': 'spec', 'NE-7': 'spec', 'BC-1': 'spec', 'BC-2': 'spec', 'NE-2': 'spec'},
            'U4-C1-ROWS-B': {'MG-3': 'spec', 'AR-4': 'spec', 'CC-1': 'spec'}}
# REV-U4-C1-ROWS-B must-fix (coordinator 15:40): RD-J28 sparse delta keys moved the speedboat card up to 0.279 u off v3
# over 430 frames; archived (key simplification is not viewer-visible) - v3 dense keys stay for C1.
ARCHIVED_ROWS = {'RD-J28'}


def _job_status(jid):
    d = J(JOBS); jobs = d['jobs'] if isinstance(d, dict) else d
    hit = [j for j in jobs if j.get('id') == jid]
    return hit[0].get('status') if hit else None


def _key(e):
    return (e.get('owner'), e.get('path'), e.get('index'))


def _one(lst, match, what):
    hit = [i for i, e in enumerate(lst) if _key(e) == (match['owner'], match['path'], match.get('index'))]
    assert len(hit) == 1, ('%s: %d entries match %r' % (what, len(hit), match))
    return hit[0]


def _absent(spec, f, match, what):
    lists = ('channels', 'static') if f == 'anim.json' else ('params',)
    for l in lists:
        assert not [e for e in spec[f][l] if _key(e) == (match['owner'], match['path'], match.get('index'))], \
            ('%s: entry already exists in %s[%s] %r' % (what, f, l, match))


def apply_rows_a(spec, f, rep):
    """spec-rows-A-fill.json schema (its own 'apply' block): rows[] of replace_keys / add_param / add_static /
    channel_to_static / replace_runs / set / note_same_keys_as_BC-1 / owned_elsewhere."""
    n = {}
    for e in f['rows']:
        rid, op, tgt = e['row'], e['op'], e['target']
        assert rid in ROW_FILLS['U4-C1-ROWS-A'][1], ('ROWS-A fill writes row it does not own', rid)
        w = '%s %s' % (rid, op)
        if op == 'replace_keys':
            lst = spec[tgt][e['list']]; i = _one(lst, e['match'], w)
            assert lst[i].get('keys'), (w, 'target entry has no keys (static?)')
            lst[i]['keys'] = copy.deepcopy(e['keys'])
        elif op == 'add_param':
            assert tgt == 'look.json' and e['list'] == 'params', w
            spec[tgt]['params'] = [x for x in spec[tgt]['params'] if _key(x) != _key(e['match'])]  # idempotent re-merge
            spec[tgt]['params'].append({**copy.deepcopy(e['template']), **e['match'], 'keys': copy.deepcopy(e['keys'])})
        elif op == 'add_static':
            assert tgt == 'anim.json' and e['list'] == 'static', w
            spec[tgt]['static'] = [x for x in spec[tgt]['static'] if _key(x) != _key(e['match'])]
            spec[tgt]['static'].append({**copy.deepcopy(e['template']), **e['match'], 'value': copy.deepcopy(e['value'])})
        elif op == 'channel_to_static':
            assert tgt == 'anim.json', w
            hit = [i for i, x in enumerate(spec[tgt]['channels']) if _key(x) == _key(e['match'])]
            assert len(hit) <= 1, w
            if hit: del spec[tgt]['channels'][hit[0]]
            spec[tgt]['static'] = [x for x in spec[tgt]['static'] if _key(x) != _key(e['match'])]
            spec[tgt]['static'].append({**copy.deepcopy(e['template']), **e['match'], 'value': e['value']})
        elif op == 'replace_runs':
            o = spec[tgt]['objects'][e['match']['object']]
            assert o['runs'] in (e['was'], e['value']), ('%s: current runs %r' % (w, o['runs']))
            o['runs'] = copy.deepcopy(e['value'])
        elif op == 'set':
            m = e['match']; spec[tgt]['objects'][m['object']][m['field']][m['index']] = e['value']
        elif op in ('note_same_keys_as_BC-1', 'owned_elsewhere'):
            pass
        else:
            raise AssertionError(('unknown ROWS-A op', w))
        n[(rid, op)] = n.get((rid, op), 0) + 1
    return {'%s %s' % k: v for k, v in sorted(n.items())}


def apply_rows_b(spec, f, rep):
    """spec-rows-B-fill.json schema: entries[] of replace_channel {target spec/anim.json, select, value} and
    requires_kit (no spec write; the row stays pending on that kit change)."""
    n, kit = {}, {}
    for e in f['entries']:
        rids = [r for r in e['row'].replace('+', '/').split('/') if r in ROW_FILLS['U4-C1-ROWS-B'][1]]
        assert rids, ('ROWS-B fill row names no owned row', e['row'])
        w = '%s %s' % (e['row'], e['op'])
        if e['row'] == 'RD-J28':
            n[('RD-J28 archived, not applied', e['op'])] = n.get(('RD-J28 archived, not applied', e['op']), 0) + 1; continue
        if e['op'] == 'replace_channel':
            assert e['target'] == 'spec/anim.json', w
            sel, v = e['select'], copy.deepcopy(e['value'])
            assert isinstance(v, dict) and _key(v) == (sel['owner'], sel['path'], sel.get('index')), (w, 'value != select')
            hit = 0
            for l in ('channels', 'static'):
                keep = [c for c in spec['anim.json'][l] if _key(c) != _key(v)]
                hit += len(spec['anim.json'][l]) - len(keep); spec['anim.json'][l] = keep
            assert hit in (0, 1) and sel['owner'] in spec['layout.json']['objects'], ('%s: %d existing entries for %r' % (w, hit, sel))
            if hit == 0: n[('added', e['row'], '%s %s %s' % _key(v))] = 1
            spec['anim.json']['channels' if v.get('keys') else 'static'].append(v)
        elif e['op'] == 'requires_kit':
            for r in rids: kit.setdefault(r, set()).add(e['kit_change'][:160])
        else:
            raise AssertionError(('unknown ROWS-B op', w))
        n[(e['row'], e['op'])] = n.get((e['row'], e['op']), 0) + 1
    return {' '.join(k): v for k, v in sorted(n.items())}, {k: sorted(v) for k, v in kit.items()}


def apply_row_fills(spec, dec, rep):
    out = {}
    for job, (fn, owned) in ROW_FILLS.items():
        p = os.path.join(U4, fn); st = _job_status(job)
        if not os.path.exists(p) or st not in LANDED:
            out[job] = 'waiting: %s %s, job status %s; rows %s stay pending with owner %s' % (
                fn, 'present' if os.path.exists(p) else 'absent', st, list(owned), job)
            print('WAITING', out[job]); continue
        f = J(p); assert f.get('job') == job, ('fill job field', fn, f.get('job'))
        kit = {}
        if job == 'U4-C1-ROWS-A':
            ops = apply_rows_a(spec, f, rep); present = {e['row'] for e in f['rows']}
        else:
            ops, kit = apply_rows_b(spec, f, rep)
            present = {r for e in f['entries'] for r in e['row'].replace('+', '/').split('/') if r in owned}
        merged = []
        for rid, disp in ROW_DISP[job].items():
            if rid in present and rid not in kit:
                set_decision(dec, rid, disp, 'merged from %s by U4-SPEC-MERGE (%s)' % (fn, dec['rows'][rid]['what'][:160]))
                merged.append(rid)
        out[job] = {'file': fn, 'job_status': st, 'ops': ops, 'rows_merged': merged,
                    'rows_pending_kit_change': kit, 'rows_not_in_fill': sorted(set(owned) - present)}
    rep['row_fills'] = out


# ------------------------------------------------------------------ DECISIONS-APPLIED / TODO-FILL
def set_decision(dec, rid, disp, what):
    rows = dec['rows']
    assert isinstance(rows, dict) and rid in rows, ('DECISIONS-APPLIED row missing', rid)
    rows[rid]['disposition'] = disp; rows[rid]['what'] = what


def recount(dec):
    c = {}
    for r in dec['rows'].values():
        c[r['disposition']] = c.get(r['disposition'], 0) + 1
    dec['counts'] = c


def prune_todo(tsv_path, rep):
    keep, gone = [], []
    for l in open(tsv_path):
        if not l.strip():
            continue
        parts = l.rstrip('\n').split('\t')
        if parts[0] in TODO_FILLED:
            assert len(parts) == 3 and parts[2] == TODO_FILLED[parts[0]], ('TODO row owner differs', parts)
            gone.append(parts[0])
        else:
            keep.append(l if l.endswith('\n') else l + '\n')
    rep['todo_rows_removed'] = gone; rep['todo_rows_kept'] = [k.split('\t')[0] for k in keep]
    return keep


def main(check=False):
    rep = {'job': 'U4-SPEC-MERGE'}
    req = J(os.path.join(U4, 'ref-v5-requirements.json'))
    files = sorted(f for f in os.listdir(SPEC) if f.endswith('.json'))
    spec = {f: J(os.path.join(SPEC, f)) for f in files}
    cam, bm, arrows, layout = spec['camera.json'], spec['boats_map.json'], spec['arrows.json'], spec['layout.json']
    anim, look, hide, sound, leaders = spec['anim.json'], spec['look.json'], spec['u4-hide-render.json'], spec['sound.json'], spec['leaders.json']
    dec = spec['DECISIONS-APPLIED.json']

    merge_camera(cam, J(os.path.join(U4, 'spec-camera-fill.json')), rep)
    co1_proof(rep)
    merge_boats(bm, arrows, req, rep)
    check_pin_relation(rep)
    rel = v3_relations(rep)
    replace_props(layout, bm, rel, rep)
    attached_scan(rep)
    merge_print(layout, anim, req, rep)

    sf = J(os.path.join(U4, 'spec-sound-fill.json'))['mix']
    mix = sound['mix']
    assert mix['shutter'] == sf['shutter'] and mix['shutter'][0][1] == 1115243, ('shutter differs from fill', mix['shutter'])
    assert mix['frames'] == sf['frames'] == spec['render.json']['frame_end'] == 1962
    assert mix['pauses'] == [] and sf['pauses'] == [], 'pauses must stay [] on the 1962 build basis (consumers.AUDIO_DISPOSITION)'
    assert J(os.path.join(ROOT, sf['proof'])).get('verdict') == 'PASS', 'audio proof not PASS'
    mix['proof'] = ('PASS %s (U4-COMPARE-GATE-AUDIO build_u4_audio.py: voice = reviewed v2 takes, bed = one continuous '
                    'run from workshop-score sample 8574735 = Unit 3 run end, shutter own effect at 1115243)' % sf['proof'])
    sound['post_compare_retime'] = {'pauses': [[119, -9], [1290, -3]], 'frames': 1950, 'bed_in_point': 8574735,
                                    'source': 'U4-GEN-INPUTS-2 approved trims; spec-sound-fill.json post_compare_retime',
                                    'how': sf.get('post_compare_retime'),
                                    'consumer': 'not read by build_unit (1962 build basis); kit/retime_scene.py + build_u4_audio.py --retime'}
    rep['sound'] = {'proof': mix['proof'], 'pauses': [], 'post_compare_retime': sf.get('post_compare_retime')}

    r3 = [i for i in req['items'] if i['id'] == 'REFV5-3'][0]
    leaders['print']['placement'] = ('world object at the watched v5 spot at the hold (REFV5-3 accepted default, U4-REF-V5-DIFF; '
                                     'Unit 3 tray-rim spot also acceptable); layout B040 | Photograph carries the pose; '
                                     'C2 photo job re-exposes and applies')
    rep['leaders_print_placement'] = leaders['print']['placement']

    drop_sign(layout, hide, anim, look, rep)
    update_intended(spec['intended-differences.json'], rep)
    strip_unbuildable(spec, rep)
    cutter_anim_rescale(spec, rep)
    for it in spec['leaders.json']['items']:   # carried from Unit 3 already visible: enter before f1 -> solid from f1
        e = it.get('enter') or {}
        if e.get('frame', 1) < 1:
            it['enter'] = {'frame': 0, 'frames': 1, 'mode': 'fade'}; rep.setdefault('leader_enter', []).append(it['id'])
        if it['id'] in ('B035 | Copper line', 'Leader thread | houseboat', 'Leader thread | carrack'):
            it['exit'] = {'frame': 3, 'frames': 14, 'mode': 'fade'}   # SO-5 (U4-KIT-LEADER-EXIT): fade f3-17, hidden f18+
    for n, runs in (('Focus ring', [[182, 235]]), ('Focus ring.001', [[440, 492]])):  # REV-U4-C1-ROWS-A OG-4
        spec['u4-hide-render.json']['objects'][n]['runs'] = runs
    # RD-J28 archived: the live spec already took the sparse delta keys in the first merge pass; restore the
    # v3 dense Word | speedboat delta_location channels from the pre-merge copy (REV-U4-C1-ROWS-B).
    ref = J(os.path.join(ROOT, 'work/u4-spec-merge/spec-before/anim.json'))
    dense = [c for c in ref['channels'] if c['owner'] == 'Word | speedboat' and c['path'] == 'delta_location']
    assert len(dense) == 3 and all(len(c['keys']) > 100 for c in dense), ('dense delta reference', [len(c['keys']) for c in dense])
    for lst in ('channels', 'static'):
        anim[lst] = [c for c in anim[lst] if not (c['owner'] == 'Word | speedboat' and c['path'] == 'delta_location')]
    anim['channels'] += copy.deepcopy(dense)
    rep['rd_j28'] = 'archived; v3 dense delta_location restored (%s keys)' % [len(c['keys']) for c in dense]
    spec['assets.json']['arrow_materials_library'] = 'unit3-build/assets/u3_props.blend'  # U3 GEN boat arrow colours
    rj = spec['render.json']   # build_unit L0: `for name, f in r['markers']` (Unit 3 shape [name, frame]); v3 extract
    if any(len(m) != 2 for m in rj['markers']):   # added a third camera-binding field, None on every marker
        assert all(len(m) == 3 and m[2] is None for m in rj['markers']), ('marker with a bound camera', rj['markers'])
        rj['markers'] = [[m[0], m[1]] for m in rj['markers']]; rep['markers'] = 'third field (None) stripped'
    set_decision(dec, 'SIGN', 'spec', 'v3 local sign assembly rows (%d names held by the linked kit/workshop_set.blend) dropped '
                 'from layout + always_hidden by U4-SPEC-MERGE; the linked set draws the sign every frame (Unit 3 layout: none)'
                 % len(SIGN_ROWS))
    set_decision(dec, 'CO-1', 'spec', 'camera rig merged from spec-camera-fill.json (U4-SPEC-MERGE): Unit 3 GEN f4084 camera == '
                 'v3 f1 camera (max abs %.2e), rig C1 worst %.5f px vs v3' % (rep['co1']['unit3_gen_f4084_vs_v3_f1_max_abs'],
                                                                           rep['co1']['rig_c1_worst_px_vs_v3']))
    apply_row_fills(spec, dec, rep)
    recount(dec)
    rep['decisions_pending'] = [(k, r['what'][-40:]) for k, r in dec['rows'].items() if r['disposition'] == 'pending']

    # INDEX counts follow layout / anim / look (check_skeleton filled_problems)
    idx = spec['INDEX.json']; c = idx['counts']
    c['anim_channels'] = len(anim['channels']); c['static'] = len(anim['static']); c['look'] = len(look['params'])
    nsign = len(rep['sign']['layout'])
    if nsign:
        c['groups']['static_set'] = c['groups'].get('static_set', 0) - nsign
        c['groups']['deleted_sign_rows'] = c['groups'].get('deleted_sign_rows', 0) + nsign
    rep['index_counts'] = {k: c[k] for k in ('objects', 'kept', 'anim_channels', 'static', 'look')}

    keep = prune_todo(os.path.join(SPEC, 'TODO-FILL.tsv'), rep)
    if check:
        print(json.dumps({k: v for k, v in rep.items()}, indent=1, default=str)[:20000]); return rep
    for f in files:
        W(os.path.join(SPEC, f), spec[f])
    with open(os.path.join(SPEC, 'TODO-FILL.tsv'), 'w') as fh:
        fh.writelines(keep)
    if os.environ.get('SZ_MERGE_SPEC'):
        W(SPEC.rstrip('/') + '.merge-proof.json', rep)
    else:
        os.makedirs(os.path.join(U4, 'proof'), exist_ok=True)
        W(os.path.join(U4, 'proof/spec-merge-u4.json'), rep)
    print(json.dumps({k: v for k, v in rep.items() if k not in ('props_replaced',)}, indent=1, default=str)[:12000])
    print('props_replaced', len(rep['props_replaced']))
    return rep


if __name__ == '__main__':
    main('--check' in sys.argv)
