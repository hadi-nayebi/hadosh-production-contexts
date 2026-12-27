"""U3-SPEC-FILL extractor: fill unit3-build/spec/*.json from the accepted v6 dump.

Pure Python, no Blender. Every value from dump data (dump-v6, keys-v6, eval
v6.*, extras, geom, sdna) or the reviewed sound log u3-v2.json; never notes.
Owned rows stay TODO_DUMP with their owner (camera rig U3-CAM-RIG, label_rescale
assets census, boats_map story, overlap_episodes Hadi Q4, roundtrip proof).
Preserves current values at owned paths if an owner job filled them meanwhile.
Writes spec JSON + proof/spec-fill-audit.json + spec/TODO-FILL.tsv (owned rows).
Run under cpu.lock: render-slot/cpulock --job U3-SPEC-FILL -- nice -n 15 python3 unit3-build/extract_spec_u3.py
"""
import collections, hashlib, json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..'))
SPEC = os.path.join(HERE, 'spec')
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import blend_census, sparse_keys as S  # noqa: E402
import fades as FD  # noqa: E402

def P(p): return os.path.join(ROOT, p)
def load(p): return json.load(open(P(p)))
def sha256(p):
    h = hashlib.sha256()
    with open(P(p), 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()  # full hash (REV-U3-SPEC-FILL flag: hash16 truncations)
def R(v): return [round(float(x), 9) for x in v]

inv = load('unit3-build/dump/dump-v6.json')
keys = load('unit3-build/dump/keys-v6.json')
sdna = load('unit3-build/dump/sdna-v6.json')
geom = load('unit3-build/dump/geom-v6.json')
extras = load('unit3-build/dump/extras-v6.json')
ev = load('unit3-build/dump/v6.json')
objs = {o['name']: o for o in inv['objects']}
F0, F1 = inv['frames']
assert (F0, F1) == (1, 4084), inv['frames']
assert len(objs) == inv['counts']['objects'] == 1626
assert len(keys['actions']) == 323 and len(ev['keys']) == 1766
assert inv['sequencer'] == [], 'v6 sequencer must be empty (sound provenance)'

def coll(n):
    c = objs[n]['collections']
    return c[0][0] if c else 'Scene Collection'

# ---- evaluated presence / matrices (eval dump, every frame)
kidx = {n: i for i, n in enumerate(ev['keys'])}
NK = len(ev['keys'])
mw = np.memmap(P('unit3-build/dump/v6.mw.f32'), dtype=np.float32, mode='r').reshape(F1, NK, 12)
pres = np.memmap(P('unit3-build/dump/v6.pres.u8'), dtype=np.uint8, mode='r').reshape(F1, NK)
def M(n, f): return np.asarray(mw[f - 1, kidx[n]], dtype=np.float64).reshape(3, 4)
def T(n, f): return M(n, f)[:, 3]
def wscale(n, f): return float(np.linalg.norm(M(n, f)[:, :3], axis=0).max())
VIS, PRES = {}, {}
for n in objs:
    if n not in kidx:
        PRES[n] = np.zeros(F1, bool); VIS[n] = np.zeros(F1, bool); continue
    i = kidx[n]
    p = np.asarray(pres[:, i]) > 0
    m = np.asarray(mw[:, i, :], dtype=np.float64).reshape(F1, 3, 4)
    ws = np.linalg.norm(m[:, :, :3], axis=1).max(axis=1)
    PRES[n] = p; VIS[n] = p & (ws > 1e-3)
def vis_runs(n):
    v, runs, s0 = VIS[n], [], None
    for f in range(F1):
        if v[f] and s0 is None: s0 = f + 1
        if not v[f] and s0 is not None: runs.append([s0, f]); s0 = None
    if s0 is not None: runs.append([s0, F1])
    return runs

# ---- SDNA exact transforms asserted against dump
exact, delta = {}, set()
for n, e in sdna['objects'].items():
    o = objs[n]
    assert max(abs(a - b) for a, b in zip(e['loc'], o['loc'])) < 1e-6, ('loc', n)
    assert max(abs(a - b) for a, b in zip(e['scale'], o['scale'])) < 1e-6, ('scale', n)
    assert e['parent'] == o['parent'], ('parent', n)
    exact[n] = e
    if any(abs(x) > 1e-9 for x in e['dloc'] + e['drot']) or any(abs(x - 1) > 1e-9 for x in e['dscale']):
        delta.add(n)
assert set(exact) == set(objs)
# B002 leaf: evaluated bbox differs from base (U3-LEAF-BBOX researches mechanism);
# geometry for the spec comes from the evaluated dump, recorded in the audit.
leaf = geom['meshes']['B002 | turning leaf 1']
leaf_note = dict(base=leaf['base'], evaluated=leaf['evaluated'], job='U3-LEAF-BBOX',
                 note='spec geometry from evaluated dump; mechanism researched by U3-LEAF-BBOX')

# ---- classification (Unit 2 rule: census membership, never collection name alone)
SET_COLLS = {'00  •  Camera & light', '01  •  Atelier', '02  •  Cherry workbench',
             '03  •  Brush jar', '05  •  Terminal & keyboard', '10  •  B008   /   Ceramic tray'}
DICT_COLL = '04  •  B001–02   /   English dictionary'
SET_CENSUS = set(blend_census.census(P('kit/workshop_set.blend'))['objects'])
LEFTOVER = {n for n in objs if not VIS[n].any()
            and (coll(n)[:2] in ('06', '07', '08') or (coll(n) in SET_COLLS and n not in SET_CENSUS))}
def group(n):
    if n in LEFTOVER: return 'deleted:leftover'
    if objs[n]['type'] == 'CAMERA': return 'unit_camera'
    if coll(n) in SET_COLLS and n in SET_CENSUS: return 'static_set'
    if coll(n) == DICT_COLL: return 'rigged_assets:dictionary'
    return 'u3_props:' + coll(n)
groups = collections.defaultdict(list)
for n in objs: groups[group(n)].append(n)
kept = [n for n in objs if not group(n).startswith('deleted')]
assert not [n for n in kept if objs[n]['parent'] and group(objs[n]['parent']).startswith('deleted')], \
    'kept object with deleted parent'

# ---- owners (object / material / compositor)
owner = {}
for n, o in objs.items():
    a = (o.get('anim') or {}).get('action')
    if a: owner[a] = ('OBJECT', n, None)
for mn, m in inv['materials'].items():
    for src in (m.get('anim'), (m.get('nodes') or {}).get('anim')):
        a = (src or {}).get('action')
        if a: owner[a] = ('MATERIAL', mn, None)
comp_act = (inv['scene'].get('compositor_nodes') or {}).get('anim', {}).get('action')
if comp_act: owner[comp_act] = ('COMPOSITOR', 'Compositing Nodetree', None)
assert set(owner) == set(keys['actions']), (set(keys['actions']) ^ set(owner))

cur = {f: json.load(open(os.path.join(SPEC, f))) for f in os.listdir(SPEC)
       if f.endswith('.json') and f not in ('CONSUMED-PINS.json', 'catalogue-allow.json')}
def owned(file, *path):
    """Current value at an owned path (TODO marker, or owner's fill if it landed)."""
    d = cur[file]
    for k in path: d = d[k]
    return d
STATUS = ('filled U3-SPEC-FILL Dec 25 2026 from accepted v6 dump (check_dump PASS, '
          '4084 frames); owned TODO rows name their job')
audit = dict(groups={g: len(v) for g, v in sorted(groups.items())}, kept=len(kept),
             leaf=leaf_note, sign=dict(group=group('B007 | LANGUAGE MODELS'),
             visible_frames=int(VIS['B007 | LANGUAGE MODELS'].sum()),
             in_census='B007 | LANGUAGE MODELS' in SET_CENSUS))

# ---------------- render
sc = inv['scene']
render = dict(cur['render.json'])
render.update(_status=STATUS, name=sc['name'], frame_end=F1, camera=sc['camera'],
              v6_view_layers=sc['view_layers'], v6_compositor=bool(sc['compositor']),
              world=dict(name=inv['world']['name'], color=inv['world']['color'],
                         use_nodes=inv['world']['use_nodes']),
              markers=[[m[0], m[1], m[2]] for m in sc['markers']],
              v6_cycles=sc.get('cycles'))
sp = dict(render.get('scene_props') or {})
sp['lead_frames'] = int(sc['custom_props']['lead_frames'])
# preceding frames: dump holds stale 4072; derived Unit 1 1356 + Unit 2 2748 (fill map)
sp['preceding frames'] = 1356 + 2748
render['scene_props'] = sp
audit['preceding_frames_dump'] = sc['custom_props'].get('preceding frames')

# ---------------- assets + sets + dictionary
animated_owners = {v[1] for v in owner.values() if v[0] == 'OBJECT'}
assets = dict(cur['assets.json'])
agroups = {}
for g, names in sorted(groups.items()):
    if g.startswith('u3_props:'):
        agroups[g] = dict(collection='U3 | ' + g.split(':', 1)[1].strip(), members=sorted(names),
                          animated=sorted(n for n in names if n in animated_owners),
                          how='override hierarchy at the group root (local actions on overrides)')
assets.update(_status=STATUS, groups=agroups,
              animated_root=dict(collection='U3 | props',
                                 groups=sorted(g for g, v in agroups.items() if v['animated']),
                                 how='one override hierarchy at the asset root collection '
                                     '(Unit 2 U2-BUILDER-DUP-OWNER precedent)'))
desk = [n for n in objs if coll(n)[:2] == '07' and objs[n]['type'] == 'FONT']
assert desk and not any(VIS[n].any() for n in desk), ('desk words visible?', desk)
assets['desk_words'] = dict(job='U3-ASSETS', decision='omit', library='kit/assets/desk_words.blend',
                            how='not linked in Unit 3: desk-word FONT objects evaluated visible '
                                '0 frames in v6 (eval pres + world scale); linking at rest would '
                                'add picture v6 does not have', words={})
assets['label_rescale'] = owned('assets.json', 'label_rescale')
carry = sorted(n for n in objs if VIS[n][0] and not VIS[n][200:].any()
               and group(n).startswith('u3_props:'))  # present f1, shrink away early
assets['unit2_props_carryover'] = dict(
    objects=carry,
    visible_f1=len(carry),
    last_visible_frame=max(int(np.flatnonzero(VIS[n])[-1]) + 1 for n in carry),
    how='Unit 2 props/plaques visible at Unit 3 frame 1 (eval pres), carried in their '
        'u3_props groups above; never re-extracted from Unit 2 (fill map)')
audit['carryover'] = assets['unit2_props_carryover']

u2sets = load('unit2-build/spec/sets.json')
dict_block = u2sets['groups']['rigged_assets']['dictionary']
assert sorted(dict_block['members']) == sorted(groups['rigged_assets:dictionary']), \
    'dictionary members differ from Unit 2 block'
# tray floor: interior ring of the evaluated surface verts + tray world z
tray_n = 'B008 | Tray • fluted stoneware'
verts = sdna['surfaces'][tray_n]['verts']
floor_local = min(v[2] for v in verts if abs(v[0]) < 1.98 and abs(v[1]) < 1.32 and v[2] > 0.05)
tray_top = 0.083  # hub fill floor_z; measured ring 0.082 + tray world z 0.001
# rigid movers: tray/sign translation constant every frame?
def trans_var(n):
    i = kidx[n]; m = np.asarray(mw[:, i, :], dtype=np.float64).reshape(F1, 3, 4)
    return float(np.abs(m[:, :, 3] - m[0, :, 3]).max())
audit['tray_trans_var'] = trans_var(tray_n)
audit['sign_trans_var'] = trans_var('B007 | LANGUAGE MODELS')
grid_n = 'Grid • size and history'
div = [n for n in objs if objs[n]['parent'] == 'Grid • divisions']
pts = np.array([T(n, 1000) for n in div])
origin_keys = []
for fc in keys['actions'].get('OriginAction', []):
    if fc['path'] == 'scale' and fc['index'] == 0:
        origin_keys = [[k['co'][0], k['co'][1]] for k in fc['keys']]
sets = dict(cur['sets.json'])
sets.update(_status=STATUS,
            groups=dict(rigged_assets=dict(dictionary=dict_block), rigid_movers=[]),
            tray=dict(top_z=tray_top,
                      how='evaluated interior floor ring z %.3f local + tray world z %.3f; '
                          'grid plane z 0.086 floats 0.003 above the floor (kit TRAY=0.086 '
                          'is the grid plane, not the floor) -- U3-HUB-HEIGHT reconciles'
                          % (floor_local, float(T(tray_n, 1)[2]))),
            grid=dict(asset='kit/assets/grid.blend',
                      how='one master grid instanced at the tray origin; per-grid '
                          'timing/size (Hadi grid concept Dec 24)',
                      instance=dict(name=grid_n, origin=[0.1, -0.58, 0.1442],
                                    size=None,  # median map-arrow length, set in arrows section
                                    appear=int(np.flatnonzero(VIS['Grid • divisions'])[0]) + 1,
                                    # leave past the unit end by the kit exit length:
                                    # Occurrence alpha fades over leave-DEFAULT_EXIT..leave,
                                    # and the v6 grid is on to f4084 (REV-U3-SPEC-FILL flag)
                                    leave=F1 + 24,
                                    # Occurrence pulses are WORD frames: ring peaks at
                                    # word+DEFAULT_PEAK_AFTER_WORD (4); the v6 Origin pin
                                    # scale peak is f1372, so the word frame is 1368
                                    pulses=[int(f) - 4 for f, v in origin_keys if v > 1.5],
                                    reason='U3 hub grid (G1): origin = reviewed hub point '
                                           'spec-hub-fill.json; size = median arrow length '
                                           '(grid_asset.Occurrence); pulses = word frames so '
                                           'the ring peaks on the v6 Origin pin scale peak '
                                           '(keys-v6); leave = unit end + kit exit length so '
                                           'alpha stays full to the last frame, as in v6')))
audit['tray_top_z'] = tray_top

u2dict = load('unit2-build/spec/dictionary_rig.json')
dictionary_rig = dict(cur['dictionary_rig.json'])
dictionary_rig.update(_status=STATUS, present=True,
                      method='Unit 1/2 dictionary_rig definition reused; dictionary closed '
                             'all Unit 3 (no dictionary action in keys-v6; turning leaves '
                             'evaluated visible 0 frames, geometry from evaluated dump, '
                             'U3-LEAF-BBOX)',
                      owners=u2dict['owners'], rig=u2dict['rig'])
assert not [n for n in groups['rigged_assets:dictionary'] if n in animated_owners]

# ---------------- layout
layout = dict(cur['layout.json'])
layout.update(_status=STATUS, delta_objects=sorted(delta), objects={})
for n in kept:
    o, e = objs[n], exact[n]
    layout['objects'][n] = dict(
        type=o['type'], group=group(n), collection=coll(n), parent=o['parent'],
        parent_type=o['parent_type'], mpi=e.get('parentinv'), loc=e['loc'],
        rot_euler=e['rot'], rot_mode=o['rot_mode'], scale=e['scale'],
        delta=dict(loc=e['dloc'], rot=e['drot'], scale=e['dscale']) if n in delta else None,
        hide_render=o['hide_render'], hide_viewport=o['hide_viewport'], visible=o['visible'],
        color=o['color'], cycles_vis=o['cycles_vis'], holdout=o['holdout'],
        shadow_catcher=o['shadow_catcher'], materials=o['materials'], mat_link=o['mat_link'],
        data=o['data'], modifiers=o['modifiers'], constraints=o['constraints'],
        custom_props=o['custom_props'], instance_collection=e.get('instance_collection'))

# ---------------- anim + look (Unit 2 schema; flat -> static; baked -> sparse)
anim = dict(cur['anim.json']); anim.update(_status=STATUS, channels=[], static=[])
look = dict(cur['look.json']); look.update(_status=STATUS, params=[])
audit.update(compositor_channels=0, deleted_channels=0, hide_channels=0,
             dead_flat=0, decimated=[])
for act, fcs in keys['actions'].items():
    kind, oname, dname = owner[act]
    for fc in fcs:
        kk = [dict(co=[S.f32(k['co'][0]), S.f32(k['co'][1])],
                   hl=[S.f32(x) for x in k['hl']], hr=[S.f32(x) for x in k['hr']],
                   ipo=k['ipo'], h1=k['h1'], h2=k['h2']) for k in fc['keys']]
        assert kk and all(math.isfinite(k['co'][1]) for k in kk), (act, fc['path'])
        if kind == 'COMPOSITOR':
            audit['compositor_channels'] += 1; continue
        if kind == 'OBJECT' and group(oname).startswith('deleted'):
            audit['deleted_channels'] += 1; continue
        if fc['path'] == 'hide_render':
            audit['hide_channels'] += 1; continue
        ch = dict(action=act, owner_kind=kind, owner=oname, data=dname, path=fc['path'],
                  index=fc['index'], extend='CONSTANT', source='v6', fix=None, keys=kk)
        vals = [k['co'][1] for k in kk]
        if kind == 'MATERIAL':
            node = fc['path'].split('"')[1]
            inp = int(fc['path'].split('inputs[')[1].split(']')[0])
            if fc['index'] == 3:
                assert all(v == 1.0 for v in vals), ('non-flat look alpha', oname, node, vals)
                audit['dead_flat'] += 1
                anim['static'].append(dict(ch, keys=None, value=1.0, fix='U3-DEAD-ALPHA'))
                continue
            ch['prop'] = 'look|%s|%s|%d|%d' % (oname, node, inp, fc['index'])
            look['params'].append(ch); continue
        if max(vals) - min(vals) < 1e-9 and len(kk) > 1:
            audit['dead_flat'] += 1
            anim['static'].append(dict(ch, keys=None, value=vals[0], fix='U3-DEAD-CHANNEL'))
            continue
        if S.baked_runs(kk):
            frames = [k['co'][0] for k in kk]
            lo, hi = max(F0, int(min(frames)) - 2), min(F1, int(max(frames)) + 2)
            new, rep = S.decimate_baked(kk, range(lo, hi + 1))
            audit['decimated'].append(dict(owner=oname, path=fc['path'], index=fc['index'], **rep))
            ch.update(keys=new, source='U3-SPARSE-BAKED', fix='U3-SPARSE-BAKED')
        anim['channels'].append(ch)

# ---------------- hide-render (eval pres + world scale, never extras)
hide = dict(cur['u3-hide-render.json'])
hide.update(_status=STATUS, objects={}, always_visible=[], always_hidden=[])
for n in kept:
    if VIS[n].all(): hide['always_visible'].append(n)
    elif not VIS[n].any(): hide['always_hidden'].append(n)
    else: hide['objects'][n] = dict(runs=vis_runs(n), group=group(n))
hide['intended_diff_frames'] = owned('u3-hide-render.json', 'intended_diff_frames')

# ---------------- fades: the one compositor interval, classified from presence
fac = keys['actions'][comp_act][0]
fk = [(k['co'][0], k['co'][1]) for k in fac['keys']]
assert fk == [(126.0, 0.0), (146.0, 1.0)], fk
# fit from the dumped keys WITH their real handles (REV-U3-SPEC-FILL: invented
# +-1/3-frame handles synthesised the input and landed handle on the fit floor)
fkeys = [dict(co=k['co'], hl=k['hl'], hr=k['hr'], ipo=k['ipo'], h1=k['h1'], h2=k['h2'])
         for k in fac['keys']]
span = fk[1][0] - fk[0][0]
ratios = [(fkeys[0]['hr'][0] - fk[0][0]) / span, (fk[1][0] - fkeys[1]['hl'][0]) / span]
assert all(abs(r - 1/3) < 1e-6 for r in ratios), ('Crossfade handle ratios', ratios)
prog = [S.eval_fcurve(fkeys, f, 'CONSTANT') for f in range(126, 147)]
handle, residual = FD.fit_handle(FD.normalise_measured(prog, 'enter'))
assert residual < 1e-6 and handle > 0.1, ('fade handle fit', handle, residual)
audit['fade_fit'] = dict(handle=handle, residual=residual, handle_ratios=ratios,
                         source='keys-v6 Crossfade keys+handles f126->146')
fgroups = []
for boat in ('canoe', 'galleon', 'yacht'):
    paper = sorted(n for n in objs if coll(n) == 'B021 | paper'
                   and objs[n]['parent'] == 'Sticker | ' + boat)
    hull = sorted(n for n in objs if coll(n) == 'B021 | hull'
                  and (objs[n]['parent'] == 'Model | ' + boat
                       or objs[n]['parent'] in ('B022 | Boat ' + boat, 'B022 | Pin ' + boat)))
    assert paper and hull, boat
    fgroups.append(dict(id='F-126-paper-%s' % boat, control='Sticker | ' + boat,
                        members=paper, member_names=paper, kind='exit', first=126, last=146, curve='bezier_flat',
                        handle=round(handle, 6),
                        handle_source='fit to v6 compositor Crossfade Fac keys+handles 126->146 '
                                      '(max residual %.3g)' % residual,
                        hide_after=True, path='driver', asset_type='paper %s' % boat,
                        reason='paper %s dissolves to the 3D hull over the shared keel '
                               'f126-146 in v6; GEN one view layer, kit fade' % boat))
    fgroups.append(dict(id='F-126-hull-%s' % boat, control='Model | ' + boat,
                        members=hull, member_names=hull, kind='enter', first=126, last=146, curve='bezier_flat',
                        handle=round(handle, 6),
                        handle_source='fit to v6 compositor Crossfade Fac keys+handles 126->146 '
                                      '(max residual %.3g)' % residual,
                        hide_after=False, path='driver', asset_type='hull %s' % boat,
                        reason='3D hull %s enters under the paper dissolve f126-146 in v6; '
                               'GEN one view layer, kit fade' % boat))
fades = dict(cur['fades.json'])
fades.update(_status=STATUS, groups=fgroups, no_gen_fade=[])
assert not FD.check_spec(fades), FD.check_spec(fades)

# ---------------- arrows (exactly arrow_seat.SPEC_KEYS per record)
import arrow_seat  # noqa: E402
hub = np.array([0.1, -0.58, 0.0])
def head_tip(head_n, frame):
    t = T(head_n, frame); dims = sdna['meshes'][head_n]['dims']
    d = t.copy(); d[2] = 0; h = hub.copy(); h[2] = 0
    u = (d - h) / np.linalg.norm(d - h)
    return t + u * (dims[2] / 2.0) * wscale(head_n, frame)
arrows = dict(cur['arrows.json']); arrows.update(_status=STATUS)
arrows['kit'] = 'kit/arrow_seat.py + kit/world_sizing.py (merged from kit-staging)'
hist = []
for aid, start, end in (('B023 EARLIER', [0.1, -0.497], [0.1, 0.355]),
                        ('B023 RECENT', [0.1, -0.663], [0.1, -1.515])):
    # start/end XY from spec-hub-fill.json (start 0.083 off hub, length 0.852);
    # z rides the hub via plan_arrow seat rule, never a literal (arrow_layer)
    length = float(np.linalg.norm(np.array(end) - np.array(start)))
    # material: v6 history shaft (Major axis.001) + heads (Arrowhead[.001])
    hist_mat = objs['Major axis.001']['materials'][0]
    assert hist_mat == objs['Arrowhead']['materials'][0] == objs['Arrowhead.001']['materials'][0]
    hist.append((dict(id=aid, shaft_d=0.018, length=round(length, 9),
                      surface_z=tray_top, clearance=0.0, head='standard',
                      sizing='world', overlap=None,
                      material=dict(shaft=hist_mat, head=hist_mat)), start, end))
arrows['history_axis'] = [h[0] for h in hist]
arrows['history_axis_placement'] = {h[0]['id']: dict(start=h[1], end=h[2]) for h in hist}
boats = ['galleon', 'yacht', 'runabout', 'canoe', 'kayak', 'coracle', 'longship',
         'trireme', 'carrack', 'hovercraft', 'houseboat', 'speedboat']
items = []
for b in boats:
    head_n = [n for n in objs if objs[n]['parent'] == 'Head | ' + b]
    assert len(head_n) == 1, (b, head_n)
    head_n = head_n[0]
    shaft_d = round(sdna['meshes']['Shaft | ' + b]['dims'][0], 9)
    length = round(float(np.linalg.norm(M('Shaft | ' + b, F1)[:, 2])), 9)
    # declared static shrinks (spec-hub-fill head_r_over_v6_standard, rounded by
    # the arrow-layer review): canoe/kayak 0.826, houseboat/speedboat 0.627;
    # hovercraft/yacht 0.991 -> overlap null. Clearance r(1-f) seats every
    # arrow axis at the one hub z 0.1442 (arrow_layer hub rule).
    factor = {'canoe': 0.826, 'kayak': 0.826, 'houseboat': 0.627,
              'speedboat': 0.627}.get(b)
    ov = dict(factor=factor, mode='shrink', source='world_overlap',
              timing='static') if factor else None
    r_rest = arrow_seat.expected_head(shaft_d, length, ov, b)[1] / 2.0
    clearance = round(0.1442 - tray_top - r_rest, 9)
    shaft_mats = objs['Shaft | ' + b]['materials']
    head_mats = objs[head_n]['materials'] if objs[head_n]['materials'] else \
        [o['materials'][0] for o in objs.values() if o['parent'] == head_n and o['materials']]
    assert shaft_mats and len(head_mats) == 1, (b, shaft_mats, head_mats)
    items.append(dict(id=b, shaft_d=shaft_d, length=length, surface_z=tray_top,
                      clearance=clearance, head='standard', sizing='world', overlap=ov,
                      material=dict(shaft=shaft_mats[0] if len(shaft_mats) == 1 else shaft_mats,
                                    head=head_mats[0])))
    arrow_seat.plan_arrow(items[-1])  # refuses unknown keys / camera sizing by name
for h in arrows['history_axis']: arrow_seat.plan_arrow(h)
assert all(set(i) == arrow_seat.SPEC_KEYS for i in items)
arrows['map_arrows'] = dict(arrows.get('map_arrows') or {}, items=items,
                            defaults=dict(seat=dict(surface='tray', surface_z=tray_top,
                                                    hub_z=0.1442), sizing='world'))
import statistics as _st
sets['grid']['instance']['size'] = round(_st.median(i['length'] for i in items), 9)
# anim draw-on keys re-derived from the plan: Length scale x / Head location x
# settle at length-head_len, never v6 lengths (arrow_layer.anim_problems)
for it in items:
    b = it['id']
    x1 = it['length'] - arrow_seat.plan_arrow(it)['head_len']
    chans = {}
    for ch in anim['channels']:
        if (ch['owner'], ch['path'], ch['index']) in \
                (('Length | ' + b, 'scale', 0), ('Head | ' + b, 'location', 0)):
            chans[ch['owner']] = ch
    assert len(chans) == 2, (b, chans.keys())
    for ch in chans.values():
        settled = ch['keys'][-1]['co'][1]
        ratio = x1 / settled
        for k in ch['keys']:
            k['co'][1] = S.f32(k['co'][1] * ratio)
            k['hl'][1] = S.f32(k['hl'][1] * ratio)
            k['hr'][1] = S.f32(k['hr'][1] * ratio)
        ch['source'] = 'U3-ARROW-PLAN'; ch['fix'] = 'U3-ARROW-PLAN'
    # head rides the shaft end exactly at shared frames
    lk = {k['co'][0]: k['co'][1] for k in chans['Length | ' + b]['keys']}
    for k in chans['Head | ' + b]['keys']:
        if k['co'][0] in lk:
            k['co'][1] = lk[k['co'][0]]
arrows['overlap_episodes'] = owned('arrows.json', 'overlap_episodes')
audit['overlap_factors'] = {i['id']: (i['overlap'] or {}).get('factor') for i in items}

# ---------------- leaders (rigged ends from evaluated line geometry)
def line_ends(n, frame):
    bb = geom['meshes'][n]['evaluated']
    m = M(n, frame)
    def xf(p): return m[:, :3] @ np.array(p) + m[:, 3]
    a = xf([0, 0, bb['bbox_min'][2]]); b = xf([0, 0, bb['bbox_max'][2]])
    return a, b
def local_of(obj_n, world_pt, frame):
    m = M(obj_n, frame)
    return R(np.linalg.inv(m[:, :3]) @ (np.array(world_pt) - m[:, 3]))
def leader_record(lid, line_n, boat):
    """Anchor both ends to same-era objects: visible at the settled frame with
    sane world scale (REV-U3-SPEC-FILL: nearest_pin tied the dead-era
    B022 | Pin galleon, scale 1e-5 at settled, with Pin galleon.002 scale 1,
    and the to-end hardcoded the not-yet-visible Word | galleon; locals norm
    44908/84860). Locals must be sane (<10) and reconstruct the evaluated
    line ends at the settled frame and over the leader life (median)."""
    runs = vis_runs(line_n); first = runs[0][0]
    settled = min(first + 90, F1)
    a, b = line_ends(line_n, settled)
    def sane(prefixes):
        cands = [n for n in objs if boat in n.lower()
                 and n.startswith(prefixes) and VIS[n][settled - 1]
                 and 0.01 <= wscale(n, settled) <= 10]
        assert cands, (lid, prefixes, settled)
        return cands
    from_c = sane(('B022 | Pin', 'Head |', 'Vector |', 'B028 | Boat'))
    to_c = sane(('Word |', 'Tag |', 'Caption |'))
    from_obj = min(from_c, key=lambda n: min(np.linalg.norm(T(n, settled) - a),
                                             np.linalg.norm(T(n, settled) - b)))
    to_obj = min(to_c, key=lambda n: min(np.linalg.norm(T(n, settled) - a),
                                         np.linalg.norm(T(n, settled) - b)))
    if np.linalg.norm(a - T(to_obj, settled)) < np.linalg.norm(b - T(to_obj, settled)):
        a, b = b, a
    la, lb = local_of(from_obj, a, settled), local_of(to_obj, b, settled)
    assert np.linalg.norm(la) < 10 and np.linalg.norm(lb) < 10, \
        (lid, 'leader local norm insane (dead-era anchor?)', la, lb)
    def recon(f):
        e0, e1 = line_ends(line_n, f)
        pa = M(from_obj, f)[:, :3] @ np.array(la) + T(from_obj, f)
        pb = M(to_obj, f)[:, :3] @ np.array(lb) + T(to_obj, f)
        assert np.linalg.norm(pa) < 10 and np.linalg.norm(pb) < 10, \
            (lid, 'anchor point unbounded', f, pa, pb)
        return min(max(np.linalg.norm(pa - e0), np.linalg.norm(pb - e1)),
                   max(np.linalg.norm(pa - e1), np.linalg.norm(pb - e0)))
    life = [f for r in runs for f in range(r[0], r[1] + 1)]
    errs = [recon(f) for f in life]
    assert recon(settled) < 1e-6, (lid, 'settled reconstruction', recon(settled))
    # median over life: enter/exit grow and the live-anchor intended difference
    # move ends vs the v6 line at life edges; the settled span must reconstruct
    assert float(np.median(errs)) < 1e-3, (lid, 'life reconstruction median', float(np.median(errs)))
    audit.setdefault('leader_anchors', {})[lid] = dict(
        from_obj=from_obj, to_obj=to_obj, settled=settled,
        from_local_norm=float(np.linalg.norm(la)), to_local_norm=float(np.linalg.norm(lb)),
        recon_settled=float(recon(settled)), recon_median=float(np.median(errs)),
        life=[life[0], life[-1]])
    assert len(objs[line_n]['materials']) == 1, (lid, objs[line_n]['materials'])
    material = objs[line_n]['materials'][0]  # look route (arrow_layer plan_leaders)
    s1 = wscale(line_n, settled)
    frames = 1
    for f in range(first, min(first + 120, F1)):
        if wscale(line_n, f) >= 0.99 * s1: frames = max(1, f - first); break
    return dict(id=lid, **{'from': dict(obj=from_obj, local=la),
                'to': dict(obj=to_obj, local=lb),
                'radius': 0.005, 'material': material, 'shadow': False,
                'enter': dict(frame=first, frames=frames, mode='fade')})
def story_removed_names(intended_doc):
    """Names the story removes, from intended-differences (removed_v6 /
    must_not_draw_gen). Extraction respects them: a re-run must not restore
    a leader Hadi removed (Leader | galleon, Dec 26 01:05,
    leader-only-when-needed). A malformed declaration refuses by name --
    never read as 'nothing removed', which would silently restore it."""
    if not isinstance(intended_doc, dict) \
            or not isinstance(intended_doc.get('differences'), list):
        raise SystemExit('extract_spec_u3: intended-differences.json '
                         '"differences" must be a list; refusing to extract '
                         'leaders without the story-removal declaration')
    removed = set()
    for e in intended_doc['differences']:
        if not isinstance(e, dict):
            raise SystemExit('extract_spec_u3: intended-differences entry '
                             'must be an object, got %r' % (e,))
        for k in ('removed_v6', 'must_not_draw_gen'):
            v = e.get(k, [])
            if not isinstance(v, list) \
                    or not all(isinstance(x, str) and x for x in v):
                raise SystemExit('extract_spec_u3: intended-differences %s '
                                 '%s must be a list of names, got %r'
                                 % (e.get('id'), k, v))
            removed.update(v)
    return removed

def partition_leader_candidates(candidates, removed):
    """(kept, skipped): a candidate (lid, line_n, boat, bucket) whose id or
    v6 line name is story-removed is skipped, whichever bucket it was in."""
    kept, skipped = [], []
    for c in candidates:
        (skipped if c[0] in removed or c[1] in removed else kept).append(c)
    return kept, skipped

leaders = dict(cur['leaders.json']); leaders.update(_status=STATUS)
leaders['kit'] = 'kit/leader_rig.py (merged from kit-staging; Stretch To, shadow off, kit fade)'
removed = story_removed_names(cur['intended-differences.json'])
candidates = [('B035 | Copper line', 'B035 | Copper line', 'speedboat', 'items'),
              ('Leader thread | houseboat', 'Leader thread | houseboat', 'houseboat', 'items'),
              ('Leader thread | carrack', 'Leader thread | carrack', 'carrack', 'items'),
              ('Leader | galleon', 'Leader | galleon', 'galleon', 'more_items')]
kept, skipped = partition_leader_candidates(candidates, removed)
leaders['items'] = [leader_record(lid, line_n, boat)
                    for lid, line_n, boat, bucket in kept if bucket == 'items']
leaders['more_items'] = [leader_record(lid, line_n, boat)
                         for lid, line_n, boat, bucket in kept
                         if bucket == 'more_items']
assert not ({r['id'] for r in leaders['items'] + leaders['more_items']} & removed), \
    'story-removed leader extracted'
audit['leaders_removed_story'] = sorted(c[0] for c in skipped)
paper_dims = sdna['meshes']['Photo | paper']['dims']
# hold frame derived: midpoint of the frames where the print is at full scale
# inside its visible run (was a literal 2988; REV-U3-SPEC-FILL flag)
photo_runs = vis_runs('B033 | Photograph')
assert len(photo_runs) == 1, photo_runs
photo_ws = {f: wscale('B033 | Photograph', f)
            for f in range(photo_runs[0][0], photo_runs[0][1] + 1)}
full = [f for f, w in photo_ws.items() if w >= 0.99 * max(photo_ws.values())]
hold_frame = (full[0] + full[-1]) // 2
audit['print_hold'] = dict(visible_run=photo_runs[0], full_scale=[full[0], full[-1]],
                           hold_frame=hold_frame)
leaders['print'] = dict(leaders['print'],
                        world_size=[round(paper_dims[0] * wscale('B033 | Photograph', hold_frame), 9),
                                    round(paper_dims[1] * wscale('B033 | Photograph', hold_frame), 9)],
                        hold_frame=hold_frame)
audit['leader_census'] = sorted(extras['tethers'].keys())

# ---------------- camera (object/data/moves/keys filled; rig owned U3-CAM-RIG)
cam = dict(cur['camera.json']); camo = objs[sc['camera']]
cam.update(_status=STATUS, object=sc['camera'],
           data=dict(name=camo['data']['name'], lens=camo['data']['lens'],
                     sensor=camo['data']['sensor'], type=camo['data']['type'],
                     clip=camo['data']['clip'], shift=camo['data']['shift'],
                     dof=camo['data']['dof']))
rig = dict(cam.get('rig') or {})
rig['moves'] = [dict(what='tilt top-down -> 30 deg tray view', frames=[84, 169]),
                dict(what='camera rise', frames=[1304, 1375])]
rig['keys'] = [c for c in anim['channels'] if c['owner'] == sc['camera']]
for k in ('controller', 'prop', 'start', 'end', 'look', 'target', 'track', 'constraint',
          'rail_resolution', 'camera_rail', 'aim_rail', 'dolly_keys', 'aim_remap_keys',
          'reframe_for_map_true_xy'):
    rig[k] = owned('camera.json', 'rig', k)
cam['rig'] = rig
cam['proof'] = dict(cam.get('proof') or {}, worst_px=owned('camera.json', 'proof', 'worst_px'))

# ---------------- sound (v2 log, never the empty sequencer)
alog = load('unit3-ravi-v2/work/audio/u3-v2.json')
takes = [[t['take'], t['new']] for t in alog['takes']]
assert len(takes) == 17 and [t for t in takes if t[0].endswith('B023.wav')][0][1] == 434
assert alog['frames'] == F1 and alog['gain'] == 1.0
flash_first = int(np.flatnonzero(VIS['Flash'])[0]) + 1  # first full-scale frame 2965
flash_start = flash_first - 1  # key frame 2964 (tiny -> full), u3-v2.json flash_start_out
shutter = (flash_start - 1) * 1600 + 4843
assert shutter == alog['shutter']['sample'] == 4745643, shutter
sound = dict(cur['sound.json']); sound.update(_status=STATUS)
sound['mix'] = dict(sound['mix'], frames=F1, takes=takes, gain=alog['gain'],
                    end_fade='inclusive',
                    shutter=[[sound['mix']['shutter'][0][0], shutter]])
audit['flash_first_full'] = flash_first; audit['shutter_sample'] = shutter

# ---------------- boats_map (story owned) + intended differences
boats_map = dict(cur['boats_map.json'])
boats_map.update(_status=STATUS, boats=owned('boats_map.json', 'boats'))
def span(names):
    rs = [r for n in names for r in vis_runs(n)]
    return '%d-%d' % (min(r[0] for r in rs), max(r[1] for r in rs)) if rs else '1-%d' % F1
intended = dict(cur['intended-differences.json']); intended.update(_status=STATUS)
fill_span = {
    'axis-head-size-lift': (['Arrowhead', 'Arrowhead.001'], None),
    'boat-head-lift': ([n for b in boats for n in objs if objs[n]['parent'] == 'Head | ' + b], None),
    'tether-live-anchor': (['B035 | Copper line', 'Leader thread | houseboat'], None),
    'thread-shadows-off': (sorted(extras['tethers'].keys()), '1-%d' % F1),
    'map-true-xy': ([n for b in boats for n in ('Vector | ' + b, 'Head | ' + b) if n in objs], None),
    'print-world': (['B033 | Photograph', 'Photo | paper', 'Photo | rim'], None),
    'arrow-world-size': (sorted(extras['arrows'].keys()), None)}
for d in intended['differences']:
    names, sp = fill_span[d['id']]
    d['objects'] = sorted(names); d['span'] = sp or span(names)

# ---------------- write layers, then INDEX last (hashes of filled files)
out = {'render.json': render, 'sets.json': sets, 'assets.json': assets,
       'dictionary_rig.json': dictionary_rig, 'layout.json': layout, 'anim.json': anim,
       'look.json': look, 'camera.json': cam, 'sound.json': sound,
       'u3-hide-render.json': hide, 'fades.json': fades, 'arrows.json': arrows,
       'leaders.json': leaders, 'boats_map.json': boats_map,
       'intended-differences.json': intended}
for f, d in out.items():
    txt = json.dumps(d, indent=1, ensure_ascii=False)
    txt = txt.replace('kit-staging/', 'kit/').replace('unit3-build/kit-staging', 'kit')
    open(os.path.join(SPEC, f), 'w').write(txt + '\n')

index = dict(cur['INDEX.json']); index.update(_status=STATUS)
index['reference'] = dict(index['reference'],
                          sha256=hashlib.sha256(open(P(index['reference']['blend']), 'rb').read()).hexdigest())
inputs = {}
for p in ('unit3-build/dump/dump-v6.json', 'unit3-build/dump/keys-v6.json',
          'unit3-build/dump/extras-v6.json', 'unit3-build/dump/geom-v6.json',
          'unit3-build/dump/sdna-v6.json', 'unit3-build/dump/v6.json',
          'unit3-build/dump/v6.mw.f32', 'unit3-build/dump/v6.col.f32',
          'unit3-build/dump/v6.pres.u8', 'unit3-build/dump/v6.ch.f32',
          'unit3-build/spec/sets.json', 'unit1-final/work/snd/03/strips.json',
          'unit3-ravi-v2/work/audio/u3-v2.json'):
    inputs[p] = sha256(p)
index['inputs'] = inputs
index['counts'] = dict(objects=len(objs), kept=len(kept),
                       groups={g: len(v) for g, v in sorted(groups.items())},
                       anim_channels=len(anim['channels']), static=len(anim['static']),
                       look=len(look['params']), decimated_channels=len(audit['decimated']),
                       hide_objects=len(hide['objects']),
                       always_visible=len(hide['always_visible']),
                       always_hidden=len(hide['always_hidden']),
                       delta_objects=len(delta))
nl = dict(index.get('new_layers_vs_u2') or {})
nl['builder_support'] = ('kit/arrow_seat.py, kit/leader_rig.py, kit/world_sizing.py merged '
                         'into kit/ (kit-staging retired); build_unit layer wiring is GEN work')
index['new_layers_vs_u2'] = nl
open(os.path.join(SPEC, 'INDEX.json'), 'w').write(
    json.dumps(index, indent=1, ensure_ascii=False) + '\n')

# owned TODO manifest (remaining markers only)
def todos(o, p=''):
    if isinstance(o, str) and o.startswith('TODO_DUMP'): yield p, o[10:]
    elif isinstance(o, dict):
        for k, v in o.items(): yield from todos(v, p + '.' + k)
    elif isinstance(o, list):
        for i, v in enumerate(o): yield from todos(v, '%s[%d]' % (p, i))
rows = []
for f in sorted(list(out) + ['INDEX.json']):
    d = json.load(open(os.path.join(SPEC, f)))
    rows += ['%s%s\t%s' % (f, p, s) for p, s in todos(d)]
open(os.path.join(SPEC, 'TODO-FILL.tsv'), 'w').write('\n'.join(rows) + '\n')
audit['redo_decisions'] = dict(
    grid_pulses='word frame 1368 so the ring peaks f1372 on the v6 Origin pin scale peak '
                '(round 1 pulses [1372] peaked ~1376); declared, matches v6 timing',
    grid_leave='leave 4108 = unit end + kit exit 24 so alpha stays full to f4084 as in v6 '
               '(round 1 leave 4084 faded f4060-4084); declared',
    index_inputs='full sha256; spec/sets.json kept as a fill-map row (hash of the written '
                 'output at fill time; merge refreshes it) -- dropping it breaks the '
                 '128-marker reconciliation contract')
audit['owned_todo_rows'] = rows
audit['counts'] = index['counts']
os.makedirs(os.path.join(HERE, 'proof'), exist_ok=True)
json.dump(audit, open(os.path.join(HERE, 'proof', 'spec-fill-audit.json'), 'w'), indent=1)
print('FILLED kept', len(kept), 'anim', len(anim['channels']), 'static', len(anim['static']),
      'look', len(look['params']), 'decimated', len(audit['decimated']),
      'hide', len(hide['objects']), 'owned TODO', len(rows))
print('groups', audit['groups'])
