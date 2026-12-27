"""U4-SPEC-FILL step 2: apply the C1 rows of unit4-build/gen-inputs-decisions.json (U4-GEN-INPUTS-2) to the filled spec.
Run after extract_spec_u4.py (it refuses on an already-applied spec):
  python3 unit4-build/spec/make_skeleton.py && python3 unit4-build/extract_spec_u4.py && python3 unit4-build/apply_c1_decisions_u4.py
Every C1 row gets a disposition in spec/DECISIONS-APPLIED.json:
  spec      -> changed a spec value here (what changed is named)
  declared  -> intended-differences entry written here
  kit       -> kit behaviour at build (no spec value; the builder/kit module named in the row does it)
  pending   -> needs a spec slot or kit route that does not exist yet; owner named (never silently dropped)
Coordinator decisions applied with them (Dec 26 14:05-14:19): Z = story asset B036 | Speed axis, kit z_axis false;
retime stays out of the spec (1962 basis, sound pauses [] until post-compare); declare axes-kept-past-f93,
fleet locked scale, camera rush ease, 12 shared boats at Unit 3 GEN values.
"""
import collections, copy, csv, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..'))
SPEC = os.path.join(HERE, 'spec')
def L(f): return json.load(open(os.path.join(SPEC, f)))
def W(f, d): open(os.path.join(SPEC, f), 'w').write(json.dumps(d, indent=1, ensure_ascii=False) + '\n')

dec = json.load(open(os.path.join(HERE, 'gen-inputs-decisions.json')))
C1 = [r for r in dec['items'] if r['chunk'] == 'C1']
assert len(C1) == dec['counts']['C1'], (len(C1), dec['counts'])
idx = L('INDEX.json')
assert 'decisions_applied' not in idx, 'spec already has C1 decisions applied: re-run make_skeleton + extract first'
lay, anim, look, hide = L('layout.json'), L('anim.json'), L('look.json'), L('u4-hide-render.json')
cam, sets, leaders, intended, render = L('camera.json'), L('sets.json'), L('leaders.json'), L('intended-differences.json'), L('render.json')
inv = json.load(open(os.path.join(HERE, 'dump', 'dump-v3.json')))
vobjs = {o['name'] for o in inv['objects']}
disp, changed = {}, collections.Counter()
diffs = intended['differences']
def declare(id_, pattern, what, span, objects, proof, known_bad, rows):
    assert id_ not in {d['id'] for d in diffs}, id_
    diffs.append(dict(id=id_, pattern=pattern, status='declared U4-SPEC-FILL Dec 26 2026 from ' + ', '.join(rows),
                      what=what, span=span, objects=sorted(objects), proof=proof, known_bad=known_bad,
                      compare='judged, never exempted'))

def drop_objects(names, why):
    names = [n for n in names if n in lay['objects']]
    for n in names:
        del lay['objects'][n]
        hide['objects'].pop(n, None)
        for k in ('always_visible', 'always_hidden'):
            if n in hide[k]: hide[k].remove(n)
    before = len(anim['channels']) + len(anim['static'])
    anim['channels'] = [c for c in anim['channels'] if c['owner'] not in names]
    anim['static'] = [c for c in anim['static'] if c['owner'] not in names]
    changed['dropped_objects'] += len(names); changed['dropped_channels'] += before - len(anim['channels']) - len(anim['static'])
    return names

# ---- SO-6 right-angle early marks (5 drawn f172-221: B047 | Right angle + census Right angle(.001) incl. #2 twins)
ra = drop_objects(['B047 | Right angle', 'Right angle', 'Right angle.001'], 'SO-6')
declare('right-angle-early-dropped', 'story order: nothing before the narration introduces it',
        'early right-angle marks f172-221 not built (no right angle named in B037)', '172-221',
        ['B047 | Right angle', 'Right angle', 'Right angle.001'], 'no right-angle object drawn f172-221 in the GEN',
        'v3 draws them f172-221 under B037 with no narration of a right angle', ['SO-6'])
disp['SO-6'] = ('spec', 'dropped %s from layout/anim/hide; declared right-angle-early-dropped' % ra)

# ---- AR-5 'Direction' flat head never drawn
ar5 = drop_objects(['Direction | head'], 'AR-5')
disp['AR-5'] = ('spec', 'dropped %s (never drawn)' % ar5)

# ---- WL-2 never-drawn set extras drop by name (drawn extras stay in their beat collection: layout already per object)
never = [n for n in lay['objects'] if (n in hide['always_hidden']) and any(n.startswith(p) for p in
         ('B007 | Lamp', 'Lamp |', 'Glint', 'Sash glint', 'Ray', 'Echo |'))]
wl2 = drop_objects(never, 'WL-2')
disp['WL-2'] = ('spec', 'dropped %d never-drawn set extras still in layout: %s' % (len(wl2), wl2[:12]))

# ---- SO-1 speed-reference grid builds on 'Let this grid' (B037 onset f143): uniform shift of its build
rows = list(csv.DictReader(open(os.path.join(ROOT, 'work', 'u4-story-order-audit', 'table.csv'))))
sg = {x['object']: int(x['first_drawn']) for x in rows
      if x['element'] in ('census speed-reference grid members', 'speed-reference grid (B037 lines)')}
early = min(f for n, f in sg.items() if f > 1)          # 76 (Suspended XY root itself drawn from f1 as an empty)
DELTA = 143 - early
WINDOW = 300            # keys before B038 (f333); next keys of these owners are f340+ -> shifted keys stay < 340
kids = collections.defaultdict(list)
for n, o in lay['objects'].items():
    if o['parent']: kids[o['parent']].append(n)
def sub(r):
    out, st = [], [r]
    while st:
        x = st.pop(); out.append(x); st.extend(kids.get(x, []))
    return out
shift = set(sub('B037 | Suspended XY')) | set(sub('B038 | Plumb line')) | set(sub('B038 | Size and history stay fixed'))
assert {n for n in sg if n in lay['objects']} <= shift, sorted({n for n in sg if n in lay['objects']} - shift)
nk = 0
for c in anim['channels']:
    if c['owner'] in shift and c['keys']:
        fr = [k['co'][0] for k in c['keys']]
        late = [f for f in fr if f >= WINDOW]
        pre = [f for f in fr if f < WINDOW]
        assert not late or not pre or max(pre) + DELTA < min(late), (c['owner'], fr[:8])   # order kept
        for k in c['keys']:
            if k['co'][0] < WINDOW:
                k['co'][0] += DELTA; k['hl'][0] += DELTA; k['hr'][0] += DELTA; nk += 1
        c['fix'] = 'U4-SO1-SPEED-GRID-ON-WORDS'
mats = {m for n in shift if n in lay['objects'] for m in (lay['objects'][n]['materials'] or [])}
nl = 0
for c in look['params']:
    if c['owner'] in mats and c['keys']:
        for k in c['keys']:
            if 1 < k['co'][0] < WINDOW:
                k['co'][0] += DELTA; k['hl'][0] += DELTA; k['hr'][0] += DELTA; nl += 1
nh = 0
for n in shift:
    rec = hide['objects'].get(n)
    if rec:
        for run in rec['runs']:
            if 1 < run[0] < WINDOW:
                if run[1] < WINDOW: run[1] += DELTA      # whole run inside the shifted window (keys moved with it)
                run[0] += DELTA; nh += 1
assert all(r[0] <= r[1] for n in shift if n in hide['objects'] for r in hide['objects'][n]['runs'])
changed.update(so1_keys=nk, so1_look_keys=nl, so1_hide_runs=nh)
declare('speed-grid-on-words', 'story order: the grid builds on the words that introduce it',
        'speed-reference grid build + rise + drop marks shifted %+d frames (keys before f%d) so nothing draws '
        'before B037 "Let this grid" (f143); build order and durations unchanged' % (DELTA, WINDOW),
        '76-%d' % (WINDOW + DELTA), sorted(n for n in sg if n in lay['objects']),
        'first speed-grid member drawn f%d (was f%d); no member drawn before f143' % (early + DELTA, early),
        'v3 draws 88 members from f76 under B036 "pointing straight up", before the grid is named', ['SO-1', 'GA-1'])
disp['SO-1'] = ('spec', 'uniform shift %+d of %d object keys, %d material keys, %d hide-run starts for %d owners '
                '(Suspended XY / Plumb line / Size-and-history-stay-fixed subtrees); kit grid instance for a second grid '
                'does not exist (sets.grid.instance is one hub grid) -> speed grid stays the v3 prop; DL-3 ink_dash rebuild pending'
                % (DELTA, nk, nl, nh, len(shift)))
disp['GA-1'] = ('spec', 'follows SO-1 shift')

# ---- RS-1-DOF / CM-1 / DB-CAM camera data
cam['data']['dof'] = False
cam.pop('data_keys', None)
assert not any(c['owner_kind'] == 'DATA' for c in anim['channels'])
disp['RS-1-DOF'] = ('spec', 'camera.data.dof False; v3 dof.aperture_fstop / focus_distance keys not carried')
disp['CM-1'] = ('spec', 'camera.data lens %s sensor %s clip %s shift %s from dump; rig = U4-RIG-FILLS (owned TODO rows)'
                % (cam['data']['lens'], cam['data']['sensor'], cam['data']['clip'], cam['data']['shift']))
disp['DB-CAM'] = disp['CM-1']
declare('dof-off', 'one production method film-wide (locked Units 1-3: no depth of field)',
        'v3 camera f-stop 64 -> 0.64 (f1-97, held to 1842, back by 1893) and focus keys dropped; dof off all unit',
        '1-1962', ['Camera | Wide → Tray'], 'camera.data.dof False; no dof channels in anim.json',
        'v3 defocus blur on the tray f97-1842', ['RS-1-DOF'])

# ---- render / scene declarations (RS-0, RS-2, RS-3, SC-1, DB-DATA, DB-VL)
assert render['view_layers'] == ['ViewLayer'] and render['compositor'] is False
render['scene_fields'] = dict(unit_system='METRIC', scale_length=1.0, light_tree=False, use_sequencer=False,
                              simplify=False, how='declared (RS-3, SC-1, DB-DATA); kit/render_preset + new-scene defaults apply them; '
                                                  'film-wide preset key is a between-units job')
for k in ('RS-0', 'RS-2', 'RS-3', 'SC-1', 'DB-DATA', 'DB-VL'):
    disp[k] = ('spec', 'render.json: preset kit/render_preset.PRESET, view_layers [ViewLayer], compositor False, scene_fields declared')

# ---- INDEX declarations (INPUTS-LAYERS, DB-ZERO, DB-TEXT, DB-COLL, DB-MOD, DB-SK)
idx['c1_layers_read'] = ['render', 'sets', 'assets', 'dictionary_rig', 'layout', 'anim', 'look', 'camera', 'sound',
                         'u4-hide-render', 'fades', 'arrows', 'leaders', 'boats_map']
idx['declared_zero'] = [r for r in C1 if r['id'] == 'DB-ZERO'][0]['decision'].split('No new gate')[0].strip()
idx['declared_text'] = [r for r in C1 if r['id'] == 'DB-TEXT'][0]['decision'].split('No new gate')[0].strip()
disp['INPUTS-LAYERS'] = ('spec', 'INDEX.c1_layers_read names boats_map and dictionary_rig')
for k in ('DB-ZERO', 'DB-TEXT'): disp[k] = ('spec', 'INDEX declaration')
disp['DB-COLL'] = ('spec', 'layout.json collection per object from the dump'); disp['DB-MOD'] = ('spec', 'layout.json modifiers per object')
disp['DB-SK'] = ('spec', 'dictionary_rig.json static (no dictionary keys in v3)')

# ---- SIGN / WL-1 / CO-5 / GA-3 / OG-7 / GA-2 / Z-AXIS / AR-4 / MG-3 (sets + grid)
assert sets['library']['path'] == 'kit/workshop_set.blend'
assert sets['grid']['instance']['z_axis'] is False
sign_local = 'B007 | LANGUAGE MODELS' in lay['objects']
assert not sign_local or 'B007 | LANGUAGE MODELS' in hide['always_hidden'], 'v3 local sign would draw'
disp['SIGN'] = ('pending' if sign_local else 'spec',
                'sets.library kit/workshop_set.blend linked (draws the sign every frame). v3 local "B007 | LANGUAGE MODELS" '
                '(never drawn, always_hidden) is still a row because U4-ASSETS groups.json puts it in u4_props:06; '
                'row says no local sign rows -> owner U4-ASSETS/U4-SPEC-MERGE drop it from library group + layout together'
                if sign_local else 'no local sign rows')
disp['WL-1'] = ('spec', '636 set members are static_set (not in layout); library linked')
disp['CO-5'] = ('spec', 'sets.grid.instance origin/size = Unit 3 as built; appear 1-REVEAL_T (open at f1)')
disp['GA-3'] = ('spec', 'grid instance at hub [0.1,-0.58,0.1442] (U4-RIG-FILLS hub fill agrees)')
disp['OG-7'] = ('spec', 'grid instance one size, no scale keys (kit)')
disp['GA-2'] = ('spec', 'grid leave %d with kit uniform exit (DEFAULT_EXIT %s f); decision window f77-93 -> kit exit length is a kit '
                'constant, not a spec key (declared grid-exit-dissolve)' % (sets['grid']['instance']['leave'], 24))
disp['Z-AXIS'] = ('spec', 'z_axis false; Z = story asset B036 | Speed axis + Spindle | inlay + Arrowhead (u4_props), first drawn f58')
disp['AR-4'] = ('pending', 'Z head proportion 8.5x via arrow_seat.head_dims: the Z axis is a library prop (B036 | Speed axis), '
                'arrow_layer has no vertical-axis record; owner U4-SPEC-MERGE/U4-GEN-C1 (kit route or prop head rescale)')
disp['MG-3'] = ('pending', 'Z draw-on from the hub is v3 prop keys (grows f57-87); kit arrow draw-on route for a prop axis absent; '
                'shutter declared below; owner U4-GEN-C1')

# ---- SO-5 / EX-3 leaders exit with their label by f16
lead_ids = [r['id'] for r in leaders['items']]
declare('leader-exit-with-label', 'leaders only when needed; exit with the label they serve',
        'the three Unit 3 leaders (%s) shrink out with their tray name labels, last drawn <= f16 (v3: f16/f46/f46)' % ', '.join(lead_ids),
        '1-46', lead_ids, 'no leader drawn after f16; each leader gone the frame its label is gone',
        'v3 Copper line + houseboat thread still drawn f17-46 with only 2 labels left', ['SO-5', 'EX-3'])
disp['SO-5'] = ('pending', 'declared leader-exit-with-label; kit/leader_rig validate_leader_spec has enter only (no exit key; unknown '
                'keys refused) -> builder route needed; owner U4-GEN-C1 (kit/exits.py shrink on the leader with its label)')
disp['EX-3'] = ('kit', 'kit/exits.py shrink for the tray label family (with SO-5)')

# ---- NE-1 axes kept past f93 (coordinator: declare)
declare('axes-kept-past-f93', 'emphasis on word / stays while narration is about it',
        'size and history axes (Unit 3 history_axis arrows + SIZE/HISTORY titles) stay drawn after the divisions leave '
        '(f93) through B043, exit by shrink before the B045 register builds (f1327); pulse on "size"/"history" in B038',
        '94-1326', ['Major axis', 'Major axis.001', 'Size axis', 'History axis'],
        'history_axis arrows + titles drawn f94-1312, gone by f1326',
        'v3 removes them at f93 with the grid while B038 still speaks about size and history', ['NE-1'])
disp['NE-1'] = ('pending', 'declared axes-kept-past-f93; history_axis lifetime/pulses have no spec key in arrows.json '
                '(arrow_seat.SPEC_KEYS) -> owner U4-SPEC-MERGE/U4-GEN-C1')

# ---- coordinator declarations
declare('boats-u3-continuity', 'one world across the 3->4 join (no jump)',
        '12 shared boats keep Unit 3 GEN boats_map/arrow values (v3 rows 2.8-3.1 deg off and longer); cutter uses the U4 '
        'row; boat-attached props (cards, labels, pins, focus rings, leader ends) re-placed by the same per-boat rigid '
        'offset about the hub (U4-SPEC-MERGE applies)', '1-1962',
        ['Vector | ' + b for b in ('galleon', 'speedboat', 'houseboat', 'carrack', 'canoe', 'kayak')],
        'frame 1 boat arrows equal Unit 3 GEN last frame (0 px jump at the join)',
        'v3 boat arrows rotated 2.8-3.1 deg and longer at f1 -> visible jump at the join', ['CO-3', 'coordinator 14:16'])
declare('fleet-locked-scale', 'video-agnostic asset scale identical film-wide',
        'Fleet | Speedboat / Fleet | Houseboat rescaled to the locked fleet scale; cards/pins/focus rings/leader ends '
        'placed from the rescaled hulls', '207-1816', ['Fleet | Speedboat', 'Fleet | Houseboat', 'Fleet | Houseboat.001'],
        'fleet hull dimensions equal the locked fleet model dimensions', 'v3 fleet hulls at a non-locked scale',
        ['SC-2', 'coordinator 14:05'])
declare('camera-rush-ease', 'camera grammar: only easing changes',
        'camera rush end pose exactly v3 last frame; only the easing of the move changes', '1842-1962',
        ['Camera | Wide → Tray'], 'camera pose at f1962 equals v3 f1962 within 1e-6',
        'v3 linear rush (LINEAR keys) jolts at start/end', ['coordinator 14:05'])
declare('retime-pending', 'pauses within researched bounds (voice only)',
        'pause trims [[119,-9],[1290,-3]] (U4-GEN-INPUTS-2) are NOT in this spec: spec stays on the 1962 basis, '
        'sound.mix.pauses []; the trim is applied post-compare on a copy (coordinator 14:05)', '119-1290', [],
        'spec frame_end 1962 and sound pauses [] until the post-compare retime job', 'retime baked into the spec '
        'before compare (compare against v3 would fail on every frame after f119)', ['PA-1', 'coordinator'])
declare('shutter-mechanical', 'mechanical motion kept as built', 'shutter blades keep their mechanical motion (no arc-grow)',
        '696-707', ['Flash'], 'shutter blade keys = v3', 'arc-grow applied to shutter blades', ['MG-3'])
declare('photo-rim', 'photo fills the frame (accepted)', 'photo rim 22.7 px from frame edge f715-782 accepted', '708-791',
        ['B040 | Photograph'], 'rim inside frame f715-782', 'photo cropped by the frame edge', ['CF-2'])
declare('unit-opening-lead', 'unit-opening lead', 'first-beat lead-in 11.4 frames kept as the unit-opening lead (camera swing under it)',
        '1-12', [], 'B036 take starts f1, bed unmoved', 'bed shifted to remove the lead', ['VP-2'])
declare('model-paint-exempt', 'reserved axis colour governs marks only', 'fleet hull paint is model surface, exempt from the axis colour rule',
        '1-1962', [], 'axis colour on axes/labels/arrows/cards only', 'hull paint recoloured', ['BC-3'])
declare('set-extras-dropped', 'never-drawn objects not carried', 'never-drawn workshop extras dropped by name (lamp assembly, glints, rays, echo)',
        '1-1962', wl2, 'none of them in layout', 'invisible duplicates carried into the GEN', ['WL-2'])
for k, v in (('CF-2', 'photo-rim'), ('VP-2', 'unit-opening-lead'), ('BC-3', 'model-paint-exempt'), ('PA-1', 'retime-pending'),
             ('SC-2', 'fleet-locked-scale'), ('CO-3', 'boats-u3-continuity (values applied by U4-SPEC-MERGE from rig fill)')):
    disp[k] = ('declared', v)
disp['PA-1'] = ('pending', 'declared retime-pending; owner post-compare retime job (coordinator)')
disp['CO-1'] = ('pending', 'camera key 1 = Unit 3 GEN end pose: camera rig owned by U4-RIG-FILLS (merged by U4-SPEC-MERGE)')
disp['MU'] = ('spec', 'sound.mix.score u4-clean-bed.wav, score_offset 0, shutter separate effect')
disp['AU'] = ('spec', 'sound.mix takes 14 (B047 split), shutter 1115243 (nulls vs watched v2 effects)')
disp['EX-1'] = ('spec', 'fades.json groups [] (exits by kit/exits.py per asset)')
disp['ML'] = ('spec', 'leaders shadow False; look.json from dump')
disp['INV'] = ('spec', 'layout/anim from dump via the Unit 3 extract method; flat keys static; never-drawn dropped (WL-2/AR-5/SO-6)')

# ---- boats_map (coordinator 14:16 / 14:33): 12 shared boats = Unit 3 GEN rows (join continuity), cutter = U4 rig fill row
bm = L('boats_map.json')
u3b = json.load(open(os.path.join(ROOT, 'unit3-build', 'spec', 'boats_map.json')))['boats']
rf = json.load(open(os.path.join(HERE, 'spec-boats-map-fill.json')))
cut = [r for r in rf['boats'] if r['boat'] == 'cutter']
assert len(u3b) == 12 and len(cut) == 1 and 'cutter' not in {r['boat'] for r in u3b}
bm['boats'] = copy.deepcopy(u3b) + copy.deepcopy(cut)
bm['boats_source'] = ('12 shared boats: unit3-build/spec/boats_map.json (Unit 3 GEN values, no jump at the join); cutter: '
                      'unit4-build/spec-boats-map-fill.json (U4-RIG-FILLS, %s)' % rf.get('status', ''))
W('boats_map.json', bm)
tf = os.path.join(SPEC, 'TODO-FILL.tsv')
_rows = [l for l in open(tf) if not l.startswith('boats_map.json.boats\t')]
open(tf, 'w').write(''.join(_rows))
disp['boats_map'] = ('spec', 'boats_map.boats filled: 12 Unit 3 rows + cutter rig-fill row (boat-attached prop re-placement = U4-SPEC-MERGE)')

# ---- everything else is kit behaviour at build or needs nothing (rows say so)
for r in C1:
    if r['id'] not in disp:
        ap = r['apply'].strip()
        kind = 'kit' if ap.lower().startswith(('kit', 'copy ', 'follows')) or 'kit/' in ap or 'Kit ' in ap else \
               ('none' if ap.lower().startswith('none') else 'pending')
        own = '' if kind != 'pending' else ' -> owner U4-SPEC-MERGE (boats_map / anim values from rig fill) or U4-GEN-C1'
        disp[r['id']] = (kind, ap[:200] + own)
assert set(disp) >= {r['id'] for r in C1}
ledger = dict(job='U4-SPEC-FILL', source='unit4-build/gen-inputs-decisions.json (%s)' % dec.get('job'),
              counts=collections.Counter(v[0] for k, v in disp.items() if k in {r['id'] for r in C1}),
              rows={r['id']: dict(disposition=disp[r['id']][0], what=disp[r['id']][1]) for r in C1},
              extra={k: dict(disposition=v[0], what=v[1]) for k, v in disp.items() if k not in {r['id'] for r in C1}},
              changed=dict(changed))
json.dump(ledger, open(os.path.join(SPEC, 'DECISIONS-APPLIED.json'), 'w'), indent=1, ensure_ascii=False)
idx['decisions_applied'] = dict(file='spec/DECISIONS-APPLIED.json', c1_rows=len(C1), counts=dict(ledger['counts']))
idx['counts'].update(anim_channels=len(anim['channels']), static=len(anim['static']), look=len(look['params']),
                     hide_objects=len(hide['objects']), always_visible=len(hide['always_visible']),
                     always_hidden=len(hide['always_hidden']), layout_objects=len(lay['objects']),
                     dropped_by_decision=changed['dropped_objects'])
for f, d in (('layout.json', lay), ('anim.json', anim), ('look.json', look), ('u4-hide-render.json', hide), ('camera.json', cam),
             ('render.json', render), ('intended-differences.json', intended), ('INDEX.json', idx)):
    W(f, d)
pass  # intended ids are hard-coded in spec/check_skeleton.py IDS
print('C1 APPLIED', dict(ledger['counts']), dict(changed), 'intended', len(diffs))
