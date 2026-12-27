"""U4-SPEC-FILL extractor: fill unit4-build/spec/*.json from the accepted v3 dump.

Port of unit3-build/extract_spec_u3.py (U3 right way). Pure Python, no Blender. Every value from dump
data (dump-v3, keys-v3, eval v3.*, extras-v3, geom-v3, sdna-v3), the U4-ASSETS group contract
(classify_u4_props.classify, same rule the library session uses), the reviewed v2 audio log
(unit4-ravi-v2/work/audio/u4-v2.json, the mix muxed into the watched Unit-04-Ravi-v3.mp4), or the Unit 3
AS-BUILT spec where Unit 4 continues Unit 3's world across the join (same tray, hub, history axis and
boat arrows; checked against the v3 dump below). Never from notes or the 1908-frame inventory.
Owned rows stay TODO_DUMP with their owner job (TODO-FILL.tsv third column):
  camera rig + proof -> U4-RIG-FILLS ; boats_map.boats -> U4-RIG-FILLS ; overlap_episodes -> LOCK-U3 (Hadi Q4)
  photo capture -> U4-PHOTO-C2 ; leaders.print placement -> U4-GEN-INPUTS ; hide intended_diff_frames -> roundtrip
Preserves owner fills if they landed meanwhile (spec-camera-fill.json / spec-boats-map-fill.json are merged by
U4-SPEC-MERGE, not here).
Run: render-slot/cpulock --job U4-SPEC-FILL -- nice -n 15 python3 unit4-build/extract_spec_u4.py
(after python3 unit4-build/spec/make_skeleton.py on a fresh fill)
"""
import collections, copy, hashlib, json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..'))
SPEC = os.path.join(HERE, 'spec')
U3SPEC = os.path.join(ROOT, 'unit3-build', 'spec')
sys.path.insert(0, os.path.join(ROOT, 'kit'))
sys.path.insert(0, HERE)
import sparse_keys as S  # noqa: E402
import fades as FD  # noqa: E402
import classify_u4_props as CL  # noqa: E402

def P(p): return os.path.join(ROOT, p)
def load(p): return json.load(open(P(p)))
def sha256(p):
    h = hashlib.sha256()
    with open(P(p), 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()
def R(v): return [round(float(x), 9) for x in v]
def u3(f): return json.load(open(os.path.join(U3SPEC, f)))

REF = 'unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v3.blend'
REF_SHA = 'e6ecc3aafe98557c0d0aa69472a14cc98b487729cd687cd3354fb0f38dc24901'
DD = 'unit4-build/dump/'
inv = load(DD + 'dump-v3.json')
keys = load(DD + 'keys-v3.json')
sdna = load(DD + 'sdna-v3.json')
geom = load(DD + 'geom-v3.json')
extras = load(DD + 'extras-v3.json')
ev = load(DD + 'v3.json')
objs = {o['name']: o for o in inv['objects']}
F0, F1 = inv['frames']
assert (F0, F1) == (1, 1962), inv['frames']
assert len(objs) == inv['counts']['objects'] == 1376
assert len(keys['actions']) == 427 and len(ev['keys']) == 1516
assert inv['sequencer'] == [], 'v3 sequencer must be empty (sound comes from the v2 log)'
assert ev['sha256_before'] == REF_SHA == ev['sha256_after']

def coll(n):
    c = objs[n]['collections']
    return c[0][0] if c else 'Scene Collection'

# ---- evaluated presence / matrices (eval dump, every frame)
kidx = {n: i for i, n in enumerate(ev['keys'])}
NK = len(ev['keys'])
# whole arrays in RAM (~143 MB): strided per-object memmap reads touched every page 1376 times (killed run, 10 min)
mw = np.fromfile(P(DD + 'v3.mw.f32'), dtype=np.float32).reshape(F1, NK, 12)
pres = np.fromfile(P(DD + 'v3.pres.u8'), dtype=np.uint8).reshape(F1, NK)
_sc = np.linalg.norm(mw.reshape(F1, NK, 3, 4)[:, :, :, :3], axis=2).max(axis=2)   # max column norm (= M()[:, :3]) per frame/object
VISALL = (pres > 0) & (_sc > 1e-3)
def M(n, f): return np.asarray(mw[f - 1, kidx[n]], dtype=np.float64).reshape(3, 4)
def T(n, f): return M(n, f)[:, 3]
def wscale(n, f): return float(np.linalg.norm(M(n, f)[:, :3], axis=0).max())
VIS = {}
for n in objs:
    VIS[n] = VISALL[:, kidx[n]]
def vis_runs(n):
    v, runs, s0 = VIS[n], [], None
    for f in range(F1):
        if v[f] and s0 is None: s0 = f + 1
        if not v[f] and s0 is not None: runs.append([s0, f]); s0 = None
    if s0 is not None: runs.append([s0, F1])
    return runs
def first_vis(n): return int(np.flatnonzero(VIS[n])[0]) + 1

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

# ---- classification: the U4-ASSETS contract (one rule for library + spec)
_inv, _objs, rows = CL.classify()
assert set(rows) == set(objs)
def group(n): return rows[n]['group']
groups = collections.defaultdict(list)
for n in objs: groups[group(n)].append(n)
acontract = load('unit4-build/assets/groups.json')
for g, rec in acontract['groups'].items():
    assert sorted(rec['members']) == sorted(groups[g]), ('assets contract drift', g)
NONLIB = ('deleted', 'excluded')
kept = [n for n in objs if not group(n).startswith(NONLIB)]

# ---- owners (object / object data / material / compositor)
owner = {}
for n, o in objs.items():
    a = (o.get('anim') or {}).get('action')
    if a: owner[a] = ('OBJECT', n, None)
    d = o.get('data') if isinstance(o.get('data'), dict) else {}
    a = (d.get('anim') or {}).get('action')
    if a: owner[a] = ('DATA_' + d.get('kind', '?'), n, d.get('name'))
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
    d = cur[file]
    for k in path: d = d[k]
    return d
STATUS = ('filled U4-SPEC-FILL Dec 26 2026 from accepted v3 dump (check_dump PASS, '
          '1962 frames); owned TODO rows name their job')
audit = dict(groups={g: len(v) for g, v in sorted(groups.items())}, kept=len(kept),
             sign=dict(group=group('B007 | LANGUAGE MODELS'),
                       visible_frames=int(VIS['B007 | LANGUAGE MODELS'].sum())))

# ---------------- render
sc = inv['scene']
render = dict(cur['render.json'])
render.update(_status=STATUS, name=sc['name'], frame_end=F1, camera=sc['camera'],
              v3_view_layers=sc['view_layers'], v3_compositor=bool(sc['compositor']),
              world=dict(name=inv['world']['name'], color=inv['world']['color'],
                         use_nodes=inv['world']['use_nodes']),
              markers=[[m[0], m[1], m[2]] for m in sc['markers']],
              v3_cycles=sc.get('cycles'))
sp = dict(render['scene_props'])
sp['lead_frames'] = int(sc['custom_props']['lead_frames'])
sp['preceding frames'] = 1356 + 2748 + 4084      # Unit 1 + Unit 2 + Unit 3 GEN lengths (render.json frame_end each)
assert u3('render.json')['frame_end'] == 4084 and u3('render.json')['scene_props']['preceding frames'] == 4104
render['scene_props'] = sp
audit['preceding_frames_dump'] = sc['custom_props'].get('preceding frames')   # stale 8217 in v3
# compositor: Mix Fac constant 0 (no keys) -> only ViewLayer reaches the picture; GEN = that one view layer
mix = [nd for nd in sc['compositor_nodes']['detail']['nodes'] if nd['type'] == 'CompositorNodeMixRGB']
assert len(mix) == 1 and mix[0]['inputs'][0][3] == 0.0 and keys['actions'][comp_act] == []
audit['compositor'] = 'Mix Fac constant 0.0, no fcurves: picture = ViewLayer only (Under the prints never shows)'

# ---------------- assets + sets + dictionary
assets = dict(cur['assets.json'])
assets.update(_status=STATUS, groups=acontract['groups'], animated_root=acontract['animated_root'])
desk = [n for n in objs if coll(n)[:2] == '07' and objs[n]['type'] == 'FONT']
assert desk and not any(VIS[n].any() for n in desk), ('desk words visible?', [n for n in desk if VIS[n].any()])
assets['desk_words'] = dict(job='U4-ASSETS', decision='omit', library='kit/assets/desk_words.blend',
                            how='not linked in Unit 4: desk-word FONT objects evaluated visible 0 frames in v3 '
                                '(eval pres + world scale); linking at rest would add picture v3 does not have',
                            words={})
carry = sorted(n for n in objs if VIS[n][0] and not VIS[n][200:].any() and group(n).startswith('u4_props:'))
assets['unit3_props_carryover'] = dict(
    objects=carry, visible_f1=len(carry),
    last_visible_frame=max(int(np.flatnonzero(VIS[n])[-1]) + 1 for n in carry) if carry else None,
    how='Unit 3 props visible at Unit 4 frame 1 that leave by f200 (eval pres), carried in their u4_props '
        'groups; never re-extracted from Unit 3')
audit['carryover'] = assets['unit3_props_carryover']

s3 = u3('sets.json')
dict_block = s3['groups']['rigged_assets']['dictionary']
assert sorted(dict_block['members']) == sorted(groups['rigged_assets:dictionary']), 'dictionary members differ'
tray_n = 'B008 | Tray • fluted stoneware'
verts = sdna['surfaces'][tray_n]['verts']
floor_local = min(v[2] for v in verts if abs(v[0]) < 1.98 and abs(v[1]) < 1.32 and v[2] > 0.05)
tray_world_z = float(T(tray_n, 1)[2])
tray_top = s3['tray']['top_z']                          # Unit 3 as built (hub fill floor_z)
assert abs(floor_local + tray_world_z - tray_top) < 1.5e-3, (floor_local, tray_world_z, tray_top)
def trans_var(n):
    m = np.asarray(mw[:, kidx[n], :], dtype=np.float64).reshape(F1, 3, 4)
    return float(np.abs(m[:, :, 3] - m[0, :, 3]).max())
audit['tray_trans_var'] = trans_var(tray_n)
assert audit['tray_trans_var'] < 1e-6
hub_fill_p = P('unit4-build/spec-hub-fill.json')
g3 = s3['grid']['instance']
hub = list(g3['origin'])        # Unit 3 as-built hub (same tray, same world; v3 grid root checked below)
assert np.allclose(T('Grid • size and history', 1)[:2], hub[:2], atol=1e-6), T('Grid • size and history', 1)
hub_src = 'unit3-build/spec/sets.json grid.instance.origin (Unit 3 as built; v3 grid root XY equal)'
if os.path.exists(hub_fill_p):
    hf = json.load(open(hub_fill_p))
    audit['hub_fill_u4'] = {k: hf.get(k) for k in ('hub', 'floor_z', 'hub_z') if k in hf}
hub_z = s3_hub_z = u3('arrows.json')['map_arrows']['defaults']['seat']['hub_z']
grid_runs = vis_runs('Grid • divisions')
assert len(grid_runs) == 1 and grid_runs[0][0] == 1, grid_runs
gleave = grid_runs[0][1]
sets = dict(cur['sets.json'])
sets.update(_status=STATUS,
            groups=dict(rigged_assets=dict(dictionary=dict_block), rigid_movers={}),
            tray=dict(top_z=tray_top,
                      how='Unit 3 as-built floor (hub fill floor_z); v3 evaluated interior floor ring z %.3f '
                          'local + tray world z %.3f agree within 1.5e-3; tray static all unit' % (floor_local, tray_world_z)))
import grid_asset as GA  # noqa: E402  (plain module: REVEAL_T / DEFAULT_EXIT for the join-continuous event)
# The hub grid is ON at Unit 4 frame 1 (Unit 3 GEN leave = 4108 keeps it full to its last frame), so the
# event opens before frame 1: appear = 1 - REVEAL_T -> fully open at frame 1, no re-open at the join.
# leave = first frame v3 no longer draws it (grid root scale 1e-5 at f94); kit exit = alpha dissolve over
# DEFAULT_EXIT frames ending there (grid concept: smooth dissolve), v3 squashed it f53-94 -> declared below.
sets['grid'] = dict(asset=s3['grid']['asset'], how=s3['grid']['how'], instance=dict(
    name='Grid • size and history', origin=hub, size=g3['size'],
    appear=1 - GA.REVEAL_T, leave=gleave + 1, pulses=[],
    reason='Unit 3 hub grid continued across the 3->4 join: origin/size = Unit 3 as built (%s); open before f1 '
           '(appear 1-REVEAL_T=%d) so it is fully open at f1 like Unit 3\'s last frame; leave %d = first frame v3 '
           'no longer draws it (Grid root scale 1e-5 f94, keys-v3); kit exit = %d-frame alpha dissolve; no pulse '
           'words in Unit 4 (no Origin pin keys in keys-v3)' % (hub_src, 1 - GA.REVEAL_T, gleave + 1, GA.DEFAULT_EXIT),
    z_axis=False,
    z_axis_reason='Z drawn by story asset B036 | Speed axis at the same hub (introduced B036 f57); kit spindle would duplicate it. '
                  'Unit 4 introduces the Z axis (B036 "We need a third number, pointing straight up from the tray"), '
                  'but the SCENE draws it: Spindle | inlay + Arrowhead under B036 | Speed axis at the hub (0.1,-0.58), '
                  'first drawn f%d (v3 eval). kit/origin_grid: z_axis False when the scene already draws its own axis '
                  'through this origin. A kit spindle would show from frame 1, %d frames before the story draws Z, '
                  'and pop in at the 3->4 join (Unit 3 GEN z_axis false).' % (first_vis('Spindle | inlay'), first_vis('Spindle | inlay') - 1)))
assert not any(n.startswith('GridZ') for n in objs)
audit['grid'] = dict(v3_runs=grid_runs, leave=gleave + 1, appear=1 - GA.REVEAL_T, spindle_first=first_vis('Spindle | inlay'))

dictionary_rig = dict(cur['dictionary_rig.json'])
u3dict = u3('dictionary_rig.json')
animated_owners = {v[1] for v in owner.values() if v[0] == 'OBJECT'}
assert not [n for n in groups['rigged_assets:dictionary'] if n in animated_owners]
dictionary_rig.update(_status=STATUS, present=True,
                      method='Unit 1/2/3 dictionary_rig definition reused; dictionary closed all Unit 4 '
                             '(no dictionary action in keys-v3)', owners=u3dict['owners'], rig=u3dict['rig'])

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
camera_data_keys = []
DCACHE_P = P('work/u4-spec-fill/decimate-cache.json')
DCACHE = json.load(open(DCACHE_P)) if os.path.exists(DCACHE_P) else {}
FILL_CACHE = '--fill-decimate-cache' in sys.argv   # slow pass (background); default run uses cache hits only
audit.update(compositor_channels=0, nonlib_channels=collections.Counter(), hide_channels=0,
             dead_flat=0, decimated=[], baked_dense_pending=[])
for act, fcs in keys['actions'].items():
    kind, oname, dname = owner[act]
    for fc in fcs:
        kk = [dict(co=[S.f32(k['co'][0]), S.f32(k['co'][1])],
                   hl=[S.f32(x) for x in k['hl']], hr=[S.f32(x) for x in k['hr']],
                   ipo=k['ipo'], h1=k['h1'], h2=k['h2']) for k in fc['keys']]
        assert kk and all(math.isfinite(k['co'][1]) for k in kk), (act, fc['path'])
        if kind == 'COMPOSITOR':
            audit['compositor_channels'] += 1; continue
        if kind == 'DATA_CAMERA':
            camera_data_keys.append(dict(path=fc['path'], index=fc['index'], keys=kk)); continue
        assert kind in ('OBJECT', 'MATERIAL'), (kind, act)
        if kind == 'OBJECT' and group(oname).startswith(NONLIB):
            # deleted leftovers and kit-built rigs (arrow/leader/grid): the kit builds its own motion; the
            # arrow draw-on keys are re-derived below from the plan, never copied (Unit 3 U3-ARROW-PLAN)
            audit['nonlib_channels'][group(oname)] += 1
            if not (oname.startswith(('Length | ', 'Head | ')) and fc['path'] in ('scale', 'location')):
                continue
        if fc['path'] == 'hide_render':
            audit['hide_channels'] += 1; continue
        ch = dict(action=act, owner_kind=kind, owner=oname, data=dname, path=fc['path'],
                  index=fc['index'], extend='CONSTANT', source='v3', fix=None, keys=kk)
        vals = [k['co'][1] for k in kk]
        if kind == 'MATERIAL':
            node = fc['path'].split('"')[1]
            inp = int(fc['path'].split('inputs[')[1].split(']')[0])
            if fc['index'] == 3 and all(v == 1.0 for v in vals):
                audit['dead_flat'] += 1
                anim['static'].append(dict(ch, keys=None, value=1.0, fix='U4-DEAD-ALPHA'))
                continue
            ch['prop'] = 'look|%s|%s|%d|%d' % (oname, node, inp, fc['index'])
            look['params'].append(ch); continue
        if max(vals) - min(vals) < 1e-9 and len(kk) > 1:
            audit['dead_flat'] += 1
            anim['static'].append(dict(ch, keys=None, value=vals[0], fix='U4-DEAD-CHANNEL'))
            continue
        if S.baked_runs(kk):
            frames = [k['co'][0] for k in kk]
            lo, hi = max(F0, int(min(frames)) - 2), min(F1, int(max(frames)) + 2)
            ck = hashlib.sha256(json.dumps([kk, lo, hi]).encode()).hexdigest()
            if ck not in DCACHE and FILL_CACHE:   # kit decimator ~1-12 s per baked channel; cache by exact input
                DCACHE[ck] = S.decimate_baked(kk, range(lo, hi + 1))
                json.dump(DCACHE, open(DCACHE_P, 'w'))
            if ck in DCACHE:
                new, rep = DCACHE[ck]
                audit['decimated'].append(dict(owner=oname, path=fc['path'], index=fc['index'], **rep))
                ch.update(keys=new, source='U4-SPARSE-BAKED', fix='U4-SPARSE-BAKED')
            else:
                # exact v3 keys kept (picture identical); sparse form lands when the cache filler finishes
                audit['baked_dense_pending'].append(dict(owner=oname, path=fc['path'], index=fc['index'], keys=len(kk)))
                ch.update(fix='U4-BAKED-DENSE-PENDING')
        anim['channels'].append(ch)
audit['nonlib_channels'] = dict(audit['nonlib_channels'])

# ---------------- hide-render (eval pres + world scale, never extras)
hide = dict(cur['u4-hide-render.json'])
hide.update(_status=STATUS, objects={}, always_visible=[], always_hidden=[])
for n in kept:
    if VIS[n].all(): hide['always_visible'].append(n)
    elif not VIS[n].any(): hide['always_hidden'].append(n)
    else: hide['objects'][n] = dict(runs=vis_runs(n), group=group(n))
hide['intended_diff_frames'] = owned('u4-hide-render.json', 'intended_diff_frames')

# ---------------- fades: v3 compositor Mix Fac constant 0 -> no dissolve reaches the picture
fades = dict(cur['fades.json'])
fades.update(_status=STATUS, groups=[], no_gen_fade=[dict(
    what='v3 two-layer compositor (ViewLayer + Under the prints, Mix Fac constant 0.0, no fcurves)',
    objects=sorted(groups.get('u4_props:Dissolve | linked surfaces', [])),
    reason='Fac 0 for all 1962 frames: the Under-the-prints layer and its 45 Clear copies never reach the picture '
           '(check_dump --exclude-clear-copies 45); GEN is the one ViewLayer, so no kit fade replaces it')])
assert not FD.check_spec(fades), FD.check_spec(fades)

# ---------------- arrows (exactly arrow_seat.SPEC_KEYS per record)
import arrow_seat  # noqa: E402
a3 = u3('arrows.json')
arrows = dict(cur['arrows.json']); arrows.update(_status=STATUS, kit=a3['kit'])
# history axis: Unit 3's built B023 EARLIER/RECENT continue across the join (v3 shafts Major axis(.001) 1-93;
# v3 renamed its heads away, the GEN carries the Unit 3 built arrows until the grid leaves)
hist_life = vis_runs('Major axis.001')
assert hist_life == [[1, gleave]], hist_life
arrows['history_axis'] = a3['history_axis']
arrows['history_axis_placement'] = a3['history_axis_placement']
for h in arrows['history_axis']:
    assert h['surface_z'] == tray_top; arrow_seat.plan_arrow(h)
BOATS3 = [i['id'] for i in a3['map_arrows']['items']]
boats = BOATS3 + ['cutter']
items, u3items = [], {i['id']: i for i in a3['map_arrows']['items']}
for b in boats:
    head_n = [n for n in objs if objs[n]['parent'] == 'Head | ' + b]
    assert len(head_n) == 1, (b, head_n)
    head_n = head_n[0]
    shaft_d = round(sdna['meshes']['Shaft | ' + b]['dims'][0], 9)
    length = round(float(np.linalg.norm(M('Shaft | ' + b, F1)[:, 2])), 9)
    if b in u3items:
        # continuity: Unit 3 as-built record (same arrow across the join); v3 shaft must agree
        it = dict(u3items[b])
        # coordinator 14:16 (U4-RIG-FILLS): the 12 shared boats keep Unit 3 GEN values at the join (v3 is
        # 2.8-3.1 deg off and longer -> would jump); v3 differences recorded, declared boats-u3-continuity
        assert abs(it['shaft_d'] - shaft_d) < 1e-6, (b, it, shaft_d)
        audit.setdefault('u3_vs_v3_length', {})[b] = [it['length'], length]
    else:
        shaft_mats = objs['Shaft | ' + b]['materials']
        head_mats = objs[head_n]['materials']
        assert len(shaft_mats) == 1 and len(head_mats) == 1, (b, shaft_mats, head_mats)
        ov = None      # world-overlap factor for the new arrow: owned decision (overlap_episodes, LOCK-U3)
        r_rest = arrow_seat.expected_head(shaft_d, length, ov, b)[1] / 2.0
        it = dict(id=b, shaft_d=shaft_d, length=length, surface_z=tray_top,
                  clearance=round(hub_z - tray_top - r_rest, 9), head='standard', sizing='world', overlap=ov,
                  material=dict(shaft=shaft_mats[0], head=head_mats[0]))
    arrow_seat.plan_arrow(it)
    items.append(it)
assert all(set(i) == arrow_seat.SPEC_KEYS for i in items)
arrows['map_arrows'] = dict(items=items, defaults=a3['map_arrows']['defaults'])
# draw-on keys (only arrows that draw on inside Unit 4): Length scale x / Head location x settle at
# length - head_len from the plan, never v3 lengths (arrow_layer.anim_problems; U3-ARROW-PLAN)
drawn_on = []
for it in items:
    b = it['id']
    chans = {ch['owner']: ch for ch in anim['channels']
             if (ch['owner'], ch['path'], ch['index']) in (('Length | ' + b, 'scale', 0), ('Head | ' + b, 'location', 0))}
    if not chans:
        continue
    assert len(chans) == 2, (b, chans.keys())
    x1 = it['length'] - arrow_seat.plan_arrow(it)['head_len']
    for ch in chans.values():
        settled = ch['keys'][-1]['co'][1]
        ratio = x1 / settled
        for k in ch['keys']:
            k['co'][1] = S.f32(k['co'][1] * ratio); k['hl'][1] = S.f32(k['hl'][1] * ratio); k['hr'][1] = S.f32(k['hr'][1] * ratio)
        ch['source'] = 'U4-ARROW-PLAN'; ch['fix'] = 'U4-ARROW-PLAN'
    lk = {k['co'][0]: k['co'][1] for k in chans['Length | ' + b]['keys']}
    for k in chans['Head | ' + b]['keys']:
        if k['co'][0] in lk: k['co'][1] = lk[k['co'][0]]
    drawn_on.append(b)
# any other kit-built-rig channel that slipped through the filter above is dropped with its count
anim['channels'] = [ch for ch in anim['channels'] if not (group(ch['owner']).startswith(NONLIB)
                    and ch['source'] != 'U4-ARROW-PLAN')] if True else anim['channels']
audit['arrows'] = dict(boats=boats, drawn_on_in_u4=drawn_on, hub_z=hub_z,
                       story_axes_kept_as_props=[n for n in ('Arrowhead', 'Arrowhead.001', 'Arrowhead.014',
                                                             'History | Arrow', 'Size | Arrow', 'Speed | Arrow')
                                                 if group(n).startswith('u4_props')])
arrows['overlap_episodes'] = owned('arrows.json', 'overlap_episodes')

# ---------------- leaders (rigged ends from evaluated line geometry)
def line_ends(n, frame):
    bb = geom['meshes'][n]['evaluated']
    m = M(n, frame)
    def xf(p): return m[:, :3] @ np.array(p) + m[:, 3]
    return xf([0, 0, bb['bbox_min'][2]]), xf([0, 0, bb['bbox_max'][2]])
def local_of(obj_n, world_pt, frame):
    m = M(obj_n, frame)
    return R(np.linalg.inv(m[:, :3]) @ (np.array(world_pt) - m[:, 3]))
FROM_P = ('Head |', 'Map pin |', 'Vector |', 'B022 | Pin')
TO_P = ('Word |', 'Tag |', 'Caption |')
def carried_leader(lid, line_n):
    # Unit 3 leaders on screen at the join: the Unit 3 as-built record (same rig ends), enter opened before f1;
    # exit with the tray label by f16 is GEN-INPUTS SO-5 (kit leader_rig has no exit: flagged, declared)
    u3l = {r['id']: r for r in u3('leaders.json')['items']}[lid]
    rec = copy.deepcopy(u3l)
    for end in ('from', 'to'):
        assert rec[end]['obj'] in objs, (lid, end, rec[end]['obj'])
    e0, e1 = line_ends(line_n, 1)
    pa = M(rec['from']['obj'], 1)[:, :3] @ np.array(rec['from']['local']) + T(rec['from']['obj'], 1)
    pb = M(rec['to']['obj'], 1)[:, :3] @ np.array(rec['to']['local']) + T(rec['to']['obj'], 1)
    err = min(max(np.linalg.norm(pa - e0), np.linalg.norm(pb - e1)), max(np.linalg.norm(pa - e1), np.linalg.norm(pb - e0)))
    fr = rec['enter']['frames']
    rec['enter'] = dict(frame=1 - fr, frames=fr, mode='fade')
    audit.setdefault('leader_anchors', {})[lid] = dict(line=line_n, carried_from='unit3-build/spec/leaders.json',
                                                       v3_life=vis_runs(line_n), recon_f1_vs_v3=float(err))
    return rec
def leader_record(lid, line_n, boat):
    runs = vis_runs(line_n); first, last = runs[0][0], runs[-1][1]
    if first == 1:
        return carried_leader(lid, line_n)
    settled = min(first + 90, (first + last) // 2) if first > 1 else (first + last) // 2
    a, b = line_ends(line_n, settled)
    def sane(prefixes):
        c = [n for n in objs if boat in n.lower() and n.startswith(prefixes) and VIS[n][settled - 1]
             and 0.01 <= wscale(n, settled) <= 10]
        assert c, (lid, prefixes, settled)
        return c
    def near(n): return min(np.linalg.norm(T(n, settled) - a), np.linalg.norm(T(n, settled) - b))
    from_obj = min(sane(FROM_P), key=near)
    to_obj = min(sane(TO_P), key=near)
    if np.linalg.norm(a - T(to_obj, settled)) < np.linalg.norm(b - T(to_obj, settled)):
        a, b = b, a
    la, lb = local_of(from_obj, a, settled), local_of(to_obj, b, settled)
    assert np.linalg.norm(la) < 10 and np.linalg.norm(lb) < 10, (lid, la, lb)
    def recon(f):
        e0, e1 = line_ends(line_n, f)
        pa = M(from_obj, f)[:, :3] @ np.array(la) + T(from_obj, f)
        pb = M(to_obj, f)[:, :3] @ np.array(lb) + T(to_obj, f)
        return min(max(np.linalg.norm(pa - e0), np.linalg.norm(pb - e1)),
                   max(np.linalg.norm(pa - e1), np.linalg.norm(pb - e0)))
    life = [f for r in runs for f in range(r[0], r[1] + 1)]
    errs = [recon(f) for f in life]
    assert recon(settled) < 1e-6, (lid, 'settled reconstruction', recon(settled))
    assert float(np.median(errs)) < 1e-3, (lid, 'life reconstruction median', float(np.median(errs)))
    assert len(objs[line_n]['materials']) == 1, (lid, objs[line_n]['materials'])
    s1 = wscale(line_n, settled); frames = 1
    for f in range(first, min(first + 120, F1)):
        if wscale(line_n, f) >= 0.99 * s1: frames = max(1, f - first); break
    enter = dict(frame=first, frames=frames, mode='fade')
    if first == 1:
        # continues Unit 3's last frame: Unit 3 as-built enter length, opened before frame 1 (no re-fade at the join)
        u3l = {r['id']: r for r in u3('leaders.json')['items']}.get(lid)
        fr = u3l['enter']['frames'] if u3l else 8
        enter = dict(frame=1 - fr, frames=fr, mode='fade')
    audit.setdefault('leader_anchors', {})[lid] = dict(
        line=line_n, from_obj=from_obj, to_obj=to_obj, settled=settled, life=[first, last],
        from_local_norm=float(np.linalg.norm(la)), to_local_norm=float(np.linalg.norm(lb)),
        recon_settled=float(recon(settled)), recon_median=float(np.median(errs)))
    return dict(id=lid, **{'from': dict(obj=from_obj, local=la), 'to': dict(obj=to_obj, local=lb),
                'radius': 0.005, 'material': objs[line_n]['materials'][0], 'shadow': False, 'enter': enter})
def story_removed_names(intended_doc):
    removed = set()
    for e in intended_doc['differences']:
        for k in ('removed_v6', 'removed_v3', 'must_not_draw_gen'):
            v = e.get(k, [])
            if not isinstance(v, list) or not all(isinstance(x, str) and x for x in v):
                raise SystemExit('extract_spec_u4: intended-differences %s %s must be a list of names' % (e.get('id'), k))
            removed.update(v)
    return removed
leaders = dict(cur['leaders.json']); leaders.update(_status=STATUS)
removed = story_removed_names(cur['intended-differences.json'])
cands = [('B035 | Copper line', 'B035 | Copper line', 'speedboat', 'items'),
         ('Leader thread | houseboat', 'Leader thread | houseboat', 'houseboat', 'items'),
         ('Leader thread | carrack', 'Leader thread | carrack', 'carrack', 'items')]
cands += [('B039 | Fine leader ' + b, 'Filament | ' + b, b, 'more_items') for b in boats]
keptc = [c for c in cands if c[0] not in removed and c[1] not in removed]
leaders['items'] = [leader_record(l, n, b) for l, n, b, k in keptc if k == 'items']
leaders['more_items'] = [leader_record(l, n, b) for l, n, b, k in keptc if k == 'more_items']
audit['leaders_removed_story'] = sorted(c[0] for c in cands if c not in keptc)
assert sorted(extras['tethers']) == sorted(['B035 | Copper line', 'Leader thread | carrack', 'Leader thread | houseboat',
                                            'Leader | carrack', 'Leader | houseboat'])
audit['leader_exits'] = {r['id']: vis_runs(audit['leader_anchors'][r['id']]['line'])
                         for r in leaders['items'] + leaders['more_items']}
# print (B040 photo, chunk C2): hold from the full-scale span inside its visible run
photo_runs = vis_runs('B040 | Photograph')
assert len(photo_runs) == 1, photo_runs
pws = {f: wscale('B040 | Photograph', f) for f in range(photo_runs[0][0], photo_runs[0][1] + 1)}
full = [f for f, w in pws.items() if w >= 0.99 * max(pws.values())]
hold_frame = (full[0] + full[-1]) // 2
paper = sdna['meshes']['Photo | paper']['dims']
leaders['print'] = dict(leaders['print'], hold_frame=hold_frame,
                        world_size=[round(paper[0] * wscale('B040 | Photograph', hold_frame), 9),
                                    round(paper[1] * wscale('B040 | Photograph', hold_frame), 9)])
leaders['print']['placement'] = owned('leaders.json', 'print', 'placement')
audit['print_hold'] = dict(visible_run=photo_runs[0], full_scale=[full[0], full[-1]], hold_frame=hold_frame,
                           parent_v3=objs['B040 | Photograph']['parent'])

# ---------------- camera (object/data/moves/keys filled; rig owned U4-RIG-FILLS)
cam = dict(cur['camera.json']); camo = objs[sc['camera']]
cam.update(_status=STATUS, object=sc['camera'],
           data=dict(name=camo['data']['name'], lens=camo['data']['lens'], sensor=camo['data']['sensor'],
                     type=camo['data']['type'], clip=camo['data']['clip'], shift=camo['data']['shift'],
                     dof=camo['data']['dof']))
cam['data_keys'] = dict(channels=camera_data_keys, owner='U4-RIG-FILLS',
                        note='v3 camera data keys (depth of field: f-stop 64 -> 0.64 over f1-97, held to 1842, '
                             'back to 64 by 1893; focus distance 5.49 -> 6.10 -> 4.0). kit L6_camera sets only '
                             'dof.use_dof; no route keys camera data yet -- the builder must add one or the GEN picture '
                             'has no defocus where v3 has it (viewer-visible).')
rig = dict(cam['rig'])
camkeys = [c for c in anim['channels'] if c['owner'] == sc['camera']]
rig['keys'] = camkeys
def moving(path_idx_runs):
    return path_idx_runs
cm = [fc for fc in camo['anim']['fcurves']]
ivs = sorted({tuple(i) for fc in cm for i in fc['intervals']})
rig['moves'] = [dict(what='camera move (v3 keyed interval)', frames=list(i)) for i in ivs]
for k in ('controller', 'prop', 'start', 'end', 'look', 'target', 'track', 'constraint', 'rail_resolution',
          'camera_rail', 'aim_rail', 'dolly_keys', 'aim_remap_keys', 'reframe_for_map_true_xy'):
    rig[k] = owned('camera.json', 'rig', k)
cam['rig'] = rig
cam['proof'] = dict(cam['proof'], worst_px=owned('camera.json', 'proof', 'worst_px'))

# ---------------- sound (v2 log = the mix muxed into the watched v3 movie)
alog = load('unit4-ravi-v2/work/audio/u4-v2.json')
assert alog['frames'] == F1 and len(alog['takes']) == 13
SND = '/home/hatch/workspace/projects/section-zero-blender/unit1-final/work/snd/04/'
SPLIT = '/home/hatch/workspace/projects/section-zero-blender/unit4-build/audio/takes/'
takes = []
for t in alog['takes']:
    if t['id'] == 'B047':
        # v2 split B047 in its silence at take frame 45 and inserted 28 f (build_audio_u4v2.py); kit takes are
        # whole files, so the two halves are cut once by unit4-build/split_b047.py (exact sample copy)
        takes.append([SPLIT + 'B047-a.wav', t['v2_frame']])
        takes.append([SPLIT + 'B047-b.wav', t['v2_frame'] + 45 + 28])
    else:
        takes.append([SND + t['id'] + '.wav', t['v2_frame']])
flash_first = first_vis('Flash')        # first full-scale frame of the camera flash
shutter = (flash_first - 1 - 1) * 1600 + 4843   # key frame = first full - 1 (Unit 3 relation, Cut 13)
# u4-effects.json (shutter_sample 1104043) is on the 1928-frame v1 basis -> stale. Proof instead: the clean shutter
# placed at this sample nulls against the watched v2 effects track (u4-v2-effects.wav, the v3 movie's mix),
# measured max |diff| 1.19e-07 (U4-SPEC-FILL Dec 26 2026, soundfile; see FILL.md)
assert shutter == 1115243, (shutter, flash_first)
sound = dict(cur['sound.json']); sound.update(_status=STATUS)
sound['mix'] = dict(sound['mix'], frames=F1, takes=takes, gain=1.0, end_fade='inclusive',
                    shutter=[[sound['mix']['shutter'][0][0], shutter]])
audit['sound'] = dict(flash_first_full=flash_first, shutter_sample=shutter, takes=len(takes),
                      bed='u4-clean-bed.wav 3,139,200 samples = 1962 f')

# ---------------- boats_map (owned) + photo (owned) + intended differences
boats_map = dict(cur['boats_map.json']); boats_map.update(_status=STATUS, boats=owned('boats_map.json', 'boats'))
photo = dict(cur['photo.json'])
def span(names):
    rs = [r for n in names for r in vis_runs(n)]
    return '%d-%d' % (min(r[0] for r in rs), max(r[1] for r in rs)) if rs else '1-%d' % F1
intended = dict(cur['intended-differences.json']); intended.update(_status=STATUS)
leader_lines = [audit['leader_anchors'][r['id']]['line'] for r in leaders['items'] + leaders['more_items']]
sign = [n for n in objs if coll(n).startswith('06') and n.startswith(('Models |', 'B007 | LANGUAGE MODELS'))]
fill_span = {
    'axis-head-size-lift': (['Major axis', 'Major axis.001'], None),
    'boat-head-lift': (['Arrowhead.%03d' % i for i in range(2, 14)] + ['Arrowhead.015'], None),
    'tether-live-anchor': (['B035 | Copper line', 'Leader thread | houseboat'], None),
    'thread-shadows-off': (sorted(leader_lines), '1-%d' % F1),
    'map-true-xy': ([n for b in boats for n in ('Vector | ' + b, 'Head | ' + b)], None),
    'print-world': (['B040 | Photograph', 'Photo | paper', 'Photo | rim', 'Photo | Full frame'], None),
    'arrow-world-size': (sorted(set(extras['arrows'])), None),
    'workshop-sign-linked': (sign, '1-%d' % F1),
    'emphasis-on-word': ([], '1-%d' % F1), 'exit-shrink-14f': ([], '1-%d' % F1),
    'text-face-constraint': ([], '1-%d' % F1),
    'leader-rig-ends': (sorted(leader_lines), None),
    'leader-only-when-needed': ([], '1-%d' % F1),
    'z-axis-scene-drawn': (['GridZ | spindle'], span(['Spindle | inlay'])),
}
for d in intended['differences']:
    names, sp_ = fill_span[d['id']]
    if d['id'] != 'z-axis-scene-drawn':
        d['objects'] = sorted(names)
    d['span'] = sp_ or span(names)
intended['differences'].append(dict(
    id='grid-exit-dissolve', pattern='grid concept: smooth dissolve inside frame (kit grid exit)',
    status='declared (U4-SPEC-FILL Dec 26 2026)',
    what='the Unit 3 hub grid leaves by the kit %d-frame alpha dissolve ending f%d; v3 squashed the grid root '
         '(scale y 1->0.19, z 1->0.05 f53-88, then 1e-5 by f94)' % (GA.DEFAULT_EXIT, gleave + 1),
    span='53-%d' % (gleave + 1), objects=['Grid • size and history', 'Grid • divisions'],
    proof='grid alpha 1 to f%d, 0 at f%d (kit Occurrence exit); no grid drawn after f%d' % (gleave + 1 - GA.DEFAULT_EXIT, gleave + 1, gleave + 1),
    known_bad='v3 squash: grid lines collapse to a slanted sliver before vanishing (a grid must never look slanted, Hadi Dec 24)',
    compare='judged, never exempted'))
intended['built_names'] = {'_note': 'v3 name -> GEN name for kit-rebuilt objects judged against the v3 object they '
                                    'replace; boat heads map to Arrowhead | <boat> (arrow_layer names)',
                           **{'Arrowhead.%03d' % (i + 2): 'Arrowhead | ' + b for i, b in enumerate(BOATS3)},
                           'Arrowhead.015': 'Arrowhead | cutter'}
for i, b in enumerate(BOATS3):
    assert objs['Arrowhead.%03d' % (i + 2)]['parent'] == 'Head | ' + b
intended['replaced_by'] = {n: ['Origin grid | Grid • size and history'] for n in objs
                           if rows[n]['why'].startswith(('v3 grid divisions', 'v3 grid part'))}

# ---------------- write layers, then INDEX last (hashes of filled files)
out = {'render.json': render, 'sets.json': sets, 'assets.json': assets, 'dictionary_rig.json': dictionary_rig,
       'layout.json': layout, 'anim.json': anim, 'look.json': look, 'camera.json': cam, 'sound.json': sound,
       'u4-hide-render.json': hide, 'fades.json': fades, 'arrows.json': arrows, 'leaders.json': leaders,
       'boats_map.json': boats_map, 'photo.json': photo, 'intended-differences.json': intended}
for f, d in out.items():
    open(os.path.join(SPEC, f), 'w').write(json.dumps(d, indent=1, ensure_ascii=False) + '\n')
index = dict(cur['INDEX.json']); index.update(_status=STATUS)
index['reference'] = dict(index['reference'], sha256=sha256(REF))
assert index['reference']['sha256'] == REF_SHA
inputs = {}
for p in [DD + x for x in ('dump-v3.json', 'keys-v3.json', 'extras-v3.json', 'geom-v3.json', 'sdna-v3.json',
                           'v3.json', 'v3.mw.f32', 'v3.col.f32', 'v3.pres.u8', 'v3.ch.f32')] + \
         ['unit4-build/assets/groups.json', 'unit4-ravi-v2/work/audio/u4-v2.json', 'clean-music/units/u4-effects.json',
          'unit3-build/spec/sets.json', 'unit3-build/spec/arrows.json', 'unit3-build/spec/leaders.json']:
    inputs[p] = sha256(p)
index['inputs'] = inputs
index['counts'] = dict(objects=len(objs), kept=len(kept), groups={g: len(v) for g, v in sorted(groups.items())},
                       anim_channels=len(anim['channels']), static=len(anim['static']), look=len(look['params']),
                       decimated_channels=len(audit['decimated']), hide_objects=len(hide['objects']),
                       always_visible=len(hide['always_visible']), always_hidden=len(hide['always_hidden']),
                       delta_objects=len(delta))
open(os.path.join(SPEC, 'INDEX.json'), 'w').write(json.dumps(index, indent=1, ensure_ascii=False) + '\n')

OWNERS = {'camera.json.rig': 'U4-RIG-FILLS', 'camera.json.proof': 'ROUNDTRIP', 'boats_map.json': 'U4-RIG-FILLS',  # filled by apply_c1_decisions_u4.py (row removed there)
         
          'arrows.json.overlap_episodes': 'LOCK-U3', 'photo.json': 'U4-PHOTO-C2', 'leaders.json.print': 'U4-GEN-INPUTS',
          'u4-hide-render.json': 'ROUNDTRIP', 'sound.json.mix.proof': 'U4-COMPARE-GATE-AUDIO',
          'sound.json.mix.shutter': 'U4-COMPARE-GATE-AUDIO'}
def todos(o, p=''):
    if isinstance(o, str) and o.startswith('TODO_DUMP'): yield p, o[10:]
    elif isinstance(o, dict):
        for k, v in o.items(): yield from todos(v, p + '.' + k)
    elif isinstance(o, list):
        for i, v in enumerate(o): yield from todos(v, '%s[%d]' % (p, i))
rows_out = []
for f in sorted(list(out) + ['INDEX.json']):
    d = json.load(open(os.path.join(SPEC, f)))
    for p, s in todos(d):
        own = [v for k, v in OWNERS.items() if (f + p).startswith(k)]
        assert own, ('unowned TODO left', f + p)
        rows_out.append('%s%s\t%s\t%s' % (f, p, s, own[0]))
open(os.path.join(SPEC, 'TODO-FILL.tsv'), 'w').write('\n'.join(rows_out) + '\n')
audit['owned_todo_rows'] = rows_out
audit['counts'] = index['counts']
os.makedirs(os.path.join(HERE, 'proof'), exist_ok=True)
json.dump(audit, open(os.path.join(HERE, 'proof', 'spec-fill-audit.json'), 'w'), indent=1, default=str)
print('FILLED kept', len(kept), 'anim', len(anim['channels']), 'static', len(anim['static']),
      'look', len(look['params']), 'decimated', len(audit['decimated']), 'hide', len(hide['objects']),
      'leaders', len(leaders['items']), '+', len(leaders['more_items']), 'owned TODO', len(rows_out))
print('groups', audit['groups'])
