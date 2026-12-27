"""INV-U2-3: confirm the Unit 2 inventory against the accepted FIX1 dump by
bidirectional traceability BY IDENTITY (REV-INV-U2 redo; method: ISTQB/DO-178C
bidirectional traceability — forward row->identified objects/channels, backward
every source interval->row naming its object; never shared time alone).
Plain Python, no Blender. Reads unit2-build/dump/{dump-FIX1.json,fix1.json,
fix1-acceptance.json,fix1.mw.f32,fix1.pres.u8}, unit2-inventory/INVENTORY-DRAFT.json,
unit2-build/preview/out/u2-stutter.json, pacing/ (logic imported, events rebuilt
from FIX1 curves; pixel stills from pacing/work/u2-dmean.npy) and
unit2-ravi-v1/logs/apply_u2v1.json (exit-group / flight asset identity).
Writes unit2-inventory/INV-U2-CONFIRM.json (INV-U2-CONFIRM.md is hand-kept).
Self-test: known-good counts/trace pass (962/962 mapped, 0 uncovered);
known-bads must fail — wrong counts, empty proof, named rows shifted +30 f,
a fake interval on an unlisted object, a wrong-channel interval inside a row,
a hide_render toggle on an exit identity far after its exit (f2700), a shifted
timing row. Run under cpu.lock nice 15.
"""
import json, os, sys, collections
import numpy as np
P = os.path.expanduser('~/workspace/projects/section-zero-blender/')
sys.path.insert(0, P + 'unit2-inventory/pacing')
import pacing as Pc

dump = json.load(open(P + 'unit2-build/dump/dump-FIX1.json'))
fix = json.load(open(P + 'unit2-build/dump/fix1.json'))
acc = json.load(open(P + 'unit2-build/dump/fix1-acceptance.json'))
inv = json.load(open(P + 'unit2-inventory/INVENTORY-DRAFT.json'))
stut = json.load(open(P + 'unit2-build/preview/out/u2-stutter.json'))
objs = {o['name']: o for o in dump['objects']}

def fcurves(o):
    return o['anim']['fcurves'] if o.get('anim') else []
def fc(o, path, idx=0):
    return next((x for x in fcurves(o) if x['path'] == path and x['idx'] == idx), None)
_children = collections.defaultdict(list)
for _o in dump['objects']:
    if _o['parent']:
        _children[_o['parent']].append(_o['name'])
_desc_cache = {}
def desc(name):
    if name not in _desc_cache:
        out, stack = [], list(_children.get(name, []))
        while stack:
            x = stack.pop(); out.append(x); stack += _children.get(x, [])
        _desc_cache[name] = out
    return _desc_cache[name]
def expand(names):
    """Identity expansion: each named root + all descendants + materials they use."""
    exp = set()
    for n in names:
        exp.add(n)
        if n in objs:
            ds = desc(n); exp.update(ds)
            for x in [n] + ds:
                exp.update(objs[x]['materials'])
    return exp
# every change interval in the dump, by owner identity (Clear copies separate)
def all_intervals():
    ints, clear = [], []
    for o in dump['objects']:
        tgt = clear if o['name'].startswith('Clear plate') else ints
        for x in fcurves(o):
            for a, b in x['intervals']:
                tgt.append(dict(owner=o['name'], kind='object', path=x['path'], idx=x['idx'], a=a, b=b))
    for n, m in dump['materials'].items():
        if m.get('nodes') and m['nodes'].get('anim'):
            for x in m['nodes']['anim']['fcurves']:
                for a, b in x['intervals']:
                    ints.append(dict(owner=n, kind='matnode', path=x['path'], idx=x['idx'], a=a, b=b))
    comp = dump['scene']['compositor_nodes']['anim']['fcurves'][0]
    for a, b in comp['intervals']:
        ints.append(dict(owner='compositor Mix Fac', kind='compositor', path=comp['path'], idx=comp['idx'], a=a, b=b))
    return ints, clear
INTERVALS, CLEAR_INTERVALS = all_intervals()
def overlaps(it, fr):
    return it['a'] <= fr[1] and it['b'] >= fr[0]

# ---------- counts ----------
allfc = []
for o in dump['objects']:
    for x in fcurves(o):
        allfc.append(('object', o['name'], x))
for n, m in dump['materials'].items():
    if m.get('nodes') and m['nodes'].get('anim'):
        for x in m['nodes']['anim']['fcurves']:
            allfc.append(('matnode', n, x))
comp = dump['scene']['compositor_nodes']['anim']['fcurves']
counts = dict(
    objects=len(dump['objects']),
    by_type=dict(collections.Counter(o['type'] for o in dump['objects'])),
    collections=len(dump['collections']), materials=len(dump['materials']),
    actions=len(dump['actions']), libraries=len(dump['libraries']),
    fcurves=len(allfc) + len(comp),
    fcurves_by_path=dict(collections.Counter(x['path'] for _, _, x in allfc)),
    compositor_curves=len(comp),
    compositor_keys=comp[0]['nkeys'], compositor_span=comp[0]['span'],
    compositor_intervals=comp[0]['intervals'],
    clear_copies=sum(1 for o in dump['objects'] if o['name'].startswith('Clear plate | ')),
    animated_objects=sum(1 for o in dump['objects'] if o.get('anim')),
    view_layers=dump['scene']['view_layers'],
    scene={k: dump['scene'][k] for k in ('name', 'engine', 'res', 'fps', 'view_transform', 'camera')},
    cycles=dump['scene']['cycles'],
    eval=dict(frames=fix['frames'], keys=len(fix['keys']), channels=len(fix['channels']),
              not_evaluated=len(fix['not_evaluated']), late_keys=len(fix['late_keys']),
              sha_same=fix['sha256_before'] == fix['sha256_after'], acceptance=acc['verdict'],
              out_of_dump_intervals=len(acc['out_of_dump_fac_change_intervals']),
              out_of_dump_frames=acc['out_of_dump_frames']),
)
flat = [o['name'] for o in dump['objects'] if not o['name'].startswith('Clear plate')
        and fc(o, 'color', 3) and fc(o, 'color', 3)['vmin'] == fc(o, 'color', 3)['vmax'] == 1.0]
vary = [o['name'] for o in dump['objects'] if not o['name'].startswith('Clear plate')
        and fc(o, 'color', 3) and fc(o, 'color', 3)['vmin'] != fc(o, 'color', 3)['vmax']]
counts['alpha_curves_nonclear'] = len(flat) + len(vary)
counts['alpha_flat_1'] = len(flat)
counts['alpha_varying'] = len(vary)
counts['alpha_varying_span'] = sorted({tuple(fc(objs[n], 'color', 3)['span']) for n in vary})
sc = [x for _, _, x in allfc if x['path'] == 'scale']
counts['scale_curves'] = len(sc)
counts['scale_bottom'] = {str(k): v for k, v in collections.Counter(round(x['vmin'], 6) for x in sc).items()}

# ---------- items present ----------
ITEM_PROOF = {
 'I01': ['Atelier • room'], 'I02': ['B007 | LANGUAGE MODELS'],
 'I03': ['Dictionary | lift or move this root', 'B008 | closing hinge'],
 'I04': ['B001 | Words', 'B002 | English', 'B003 | First numbers', 'B004 | Prompt card', 'B006 | next step', 'B007 | Lamp'],
 'I05': ['B008 | Tray • fluted stoneware'], 'I06': ['B009 | Number row'],
 'I07': ['ID | print canoe', 'ID | print yacht', 'ID | print galleon'],
 'I08': ['B010 | Carry the four', 'Name tag | brass eye', 'B011 | Fit the eye'],
 'I09': ['B013 | Folding rule', 'B013 | Twice', 'B013 | Keeper', 'B013 | Hinge'],
 'I10': ['B013 | Card galleon', 'B013 | Card yacht', 'B013 | Card canoe', 'B015 | anything plaque'],
 'I11': ['B015 | Composing tip'], 'I12': ['B015 | 4 to 8'], 'I13': ['B016 | Walnut cover'],
 'I14': ['Rank | canoe', 'B016 | Stop 1', 'B016 | Qualitative size'],
 'I15': ['B016 | Right means larger', 'B016 | Growing head'],
 'I16': ['B017 | Era ticket', 'B020 | Era bookmark'],
 'I17': ['B017 | Follow the groove', 'B017 | Direction left', 'B018 | Carriage jaw', 'B018 | Witness 1'],
 'I18': ['B019 | Recall the tag'], 'I19': ['B019 | Order register', 'B019 | Brass reader', 'B019 | Read 1'],
 'I20': ['B020 | Other words', 'B020 | Keep size'], 'I21': ['B021 | first coordinate'],
 'I22': ['Camera | Wide → Tray'], 'I23': ['Window wash'],
 'I26': ['Clear plate | Walnut | roll'],
}
def proof_present(proof):
    """Empty proof NEVER passes (REV-INV-U2 defect 1: all([]) is True)."""
    return bool(proof) and all(n in objs for n in proof)
items = {}
for it in inv['items']:
    if it['id'] == 'I24':
        # render route: explicit scene-settings evidence from the dump itself
        ev = dict(engine=dump['scene']['engine'], res=dump['scene']['res'], fps=dump['scene']['fps'],
                  view_transform=dump['scene']['view_transform'], camera=dump['scene']['camera'],
                  view_layers=dump['scene']['view_layers'],
                  compositor_fac_keys=dump['scene']['compositor_nodes']['anim']['fcurves'][0]['nkeys'],
                  cycles_samples=dump['scene']['cycles'].get('samples'))
        items[it['id']] = dict(present_in_dump=bool(ev) and ev['engine'] == 'CYCLES' and len(ev['view_layers']) == 2,
                               proof=[], evidence=ev, boundary='scene settings in dump; shipped route was fast compositor (RENDER-ROUTE.md)')
    elif it['id'] == 'I25':
        # audio is NOT in the dump: excluded from the dump-present count, external proof named
        items[it['id']] = dict(present_in_dump=False, proof=[],
                               evidence=dict(sequencer_strips=len(dump['sequencer'] or []),
                                             external_proof='U2-AUDIO kit proof (sample-identical), not this dump'),
                               boundary='excluded from dump-present count')
    else:
        proof = ITEM_PROOF[it['id']]
        items[it['id']] = dict(present_in_dump=proof_present(proof), proof=proof, evidence={})

# ---------- animation rows: forward trace by identity + claimed channel ----------
# Driver identity: exact object/material names in the row's driver text, plus
# MANUAL where the driver text abbreviates the group (identity from
# apply_u2v1.json exit/flight assets and the row text). Expansion = root +
# descendants + materials they use. Forward pass = >=1 interval of a CLAIMED
# channel, on an expanded identity, overlapping the row frames EXACTLY
# (no +-3 f tolerance: REV-INV-U2 defect 3).
MANUAL = {'U2-17': ['ID | yacht glaze', 'ID | yacht lettering'],
 'U2-24': ['ID | yacht glaze', 'ID | yacht lettering'],
 'U2-44': ['Trade | canoe glaze', 'Trade | canoe lettering'],
 'U2-23': ['Assignment | canoe', 'Assignment | yacht', 'Assignment | galleon',
           'B010 | Carry the four', 'Name tag | brass eye', 'Name tag | linen loop',
           'B010 | Match the lookup'],
 'U2-47': ['B013 | Card canoe'],
 'U2-53': ['B013 | Card galleon', 'B013 | Card yacht', 'B015 | anything plaque', 'B015 | Composing tip'],
 'U2-57': ['B013 | Folding rule', 'B015 | 4 to 8'],
 'U2-68': ['B016 | Growing head', 'B016 | Rising length'],
 'U2-69': ['B016 | Right means larger', 'B016 | Growing head', 'B016 | Rising length'],
 'U2-72': ['B017 | Direction left', 'B017 | Direction right'],
 'U2-76': ['Rank | galleon', 'B016 | Stop 3', 'B017 | Era ticket'],
 'U2-80': ['Rank | galleon', 'B016 | Stop 3', 'B017 | Era ticket'],
 'U2-83': ['Rank | galleon', 'B016 | Stop 3', 'B017 | Era ticket'],
 'U2-77': ['Size | smaller'], 'U2-81': ['Size | larger'],
 'U2-84': ['B018 | Carriage jaw', 'B018 | Witness 1', 'B018 | Witness 2',
           'B017 | Direction left', 'B017 | Direction right'],
 'U2-85': ['B019 | Four', 'Name tag | brass eye.001', 'Name tag | linen loop.001'],
 'U2-86': ['Ordinal | yacht glaze', 'Ordinal | yacht lettering', 'Recognition | glint.002'],
 'U2-87': ['B019 | Recall the tag'],
 'U2-88': ['B016 | Stop 1', 'B016 | Stop 2', 'B016 | Stop 3'],
 'U2-89': ['B019 | Order key 1', 'B019 | Order key 2', 'B019 | Order key 3'],
 'U2-91': ['B019 | Read 1', 'B019 | Read 2', 'B019 | Read 3'],
 'U2-92': ['B016 | Qualitative size', 'Size | smaller', 'Size | larger'],
 'U2-93': ['B020 | Other words', 'Folio | oak', 'Folio | key'],
 'U2-99': [], 'U2-100': [], 'U2-101': [], 'U2-102': [],
 'U2-103': ['Rank | galleon'],
 'U2-104': ['Ink | smaller', 'Ink | larger', 'Ink | SIZE'],
 'U2-105': ['B009 | Number row', 'Line | Datum']}
allnames = sorted(list(objs) + list(dump['materials']), key=len, reverse=True)
def row_drivers(r):
    if r['id'] in MANUAL:
        return list(MANUAL[r['id']])
    hits = [n for n in allnames if n in r['driver']]
    return [n for n in hits if not any(n != m and n in m for m in hits)]
def claimed_channels(r):
    d = r['driver'].lower()
    if r['layer'] == 'material':
        return {'matnode'}
    if r['layer'] == 'exit':
        return {'scale'}  # v1 construction is the 14 f shrink; driver text names the old Cut-13 fade
    ch = set()
    for word, path in (('scale', 'scale'), ('location', 'location'), ('rotation', 'rotation_euler'),
                       ('color[3]', 'color'), ('colour', 'matnode'), ('color', 'matnode')):
        if word in d:
            ch.add(path)
    if ch:
        return ch
    return {'camera': {'location', 'rotation_euler'}, 'stroke': {'scale'}, 'pop': {'scale'},
            'label': {'location', 'scale'}, 'exit': {'scale'}, 'motion': {'location'},
            'accent': {'scale', 'location'}, 'arrow': {'scale', 'location'},
            'prop': {'location', 'color', 'scale'}}.get(r['layer'], {'scale', 'location'})
def chan_of(it):
    return 'matnode' if it['kind'] == 'matnode' else it['path']
ROW_EXP = {}
def forward(r, fr=None):
    """(present, evidence intervals) for one row at frames fr (default row frames)."""
    fr = fr or (r.get('fix1') or r['final'])
    exp = ROW_EXP[r['id']]
    ch = claimed_channels(r)
    hits = [it for it in INTERVALS if it['owner'] in exp and chan_of(it) in ch and overlaps(it, fr)]
    return bool(exp) and bool(hits), hits
rows = {}
for r in inv['animation_rows']:
    drv = row_drivers(r)
    ROW_EXP[r['id']] = expand(drv)
    fr = r.get('fix1') or r['final']
    if r['layer'] == 'timing':
        continue  # asserted against pixel stills below, never set True here
    if r['id'] in ('U2-99', 'U2-100', 'U2-101', 'U2-102', 'U2-104'):
        continue  # construction/static rows: explicit count/identity evidence below
    ok, hits = forward(r)
    rows[r['id']] = dict(frames=fr, drivers=drv, expanded=len(ROW_EXP[r['id']]),
                         claimed=sorted(claimed_channels(r)), present=ok,
                         evidence=[dict(owner=h['owner'], path=h['path'], a=h['a'], b=h['b']) for h in hits[:4]],
                         n_evidence=len(hits))

# construction / static rows: forward evidence is the counted defect itself
apply_log = json.load(open(P + 'unit2-ravi-v1/logs/apply_u2v1.json'))
EXIT_GROUPS = [dict(assets=e['assets'], fade_objects=e['fade_objects']) for e in apply_log['exits']]
EXIT_EXP = [expand(e['assets']) for e in EXIT_GROUPS]
FLIGHT_ASSETS = list(apply_log['flights'])
def flight_identity(asset):
    # ID flights: print + plaque are siblings under the Assignment root
    parent = objs[asset]['parent']
    return expand([parent] if asset.startswith('ID | print') and parent else [asset])
FLIGHT_EXP = {a: flight_identity(a) for a in FLIGHT_ASSETS}
rows['U2-99'] = dict(frames=[430, 2457], drivers=[a for e in EXIT_GROUPS for a in e['assets']],
                     present=counts['scale_bottom'].get('1e-05', 0) == 156,
                     evidence=dict(scale_bottoms=counts['scale_bottom'], exit_groups=len(EXIT_GROUPS)))
rows['U2-100'] = dict(frames=[1, 2748], drivers=[],
                      present=counts['alpha_flat_1'] == 268 and counts['alpha_varying'] == 29,
                      evidence=dict(alpha_flat_1=counts['alpha_flat_1'], alpha_varying=counts['alpha_varying'],
                                    alpha_varying_span=counts['alpha_varying_span']))
rows['U2-101'] = dict(frames=[1, 2748], drivers=[],
                      present=counts['clear_copies'] == 297 and counts['compositor_intervals'] and len(counts['compositor_intervals']) == 18,
                      evidence=dict(clear_copies=counts['clear_copies'], clear_intervals=len(CLEAR_INTERVALS),
                                    compositor_intervals=len(counts['compositor_intervals']),
                                    compositor_keys=counts['compositor_keys']))
rows['U2-102'] = dict(frames=[41, 1786], drivers=FLIGHT_ASSETS,
                      present=len(FLIGHT_ASSETS) == 11,
                      evidence=dict(flights=len(FLIGHT_ASSETS)))
rows['U2-104'] = dict(frames=[1575, 2456], drivers=row_drivers(next(r for r in inv['animation_rows'] if r['id'] == 'U2-104')),
                      present=proof_present(row_drivers(next(r for r in inv['animation_rows'] if r['id'] == 'U2-104'))),
                      evidence=dict(note='static label-size row: identities exist in dump; px from FINAL crops, no interval expected'))

# timing rows: asserted against pixel-still spans recomputed from u2-dmean.npy
# (pacing STILL_T=0.02; dm[i] = change between frame i+1 and i+2, still frames
# a+2..b+2 for a diff run a..b). Expected spans recorded per row; each must be
# a maximal still run, the row must lie inside their extent, >=92% of its
# frame diffs still, <=2 single-frame blips. Never present=True unconditionally.
TIMING_STILLS = {'U2-28': [[515, 606]], 'U2-46': [[959, 1000], [1002, 1037]],
                 'U2-56': [[1385, 1406]], 'U2-73': [[1826, 1887], [1891, 1911]],
                 'U2-94': [[2513, 2589]], 'U2-97': [[2621, 2713]]}
_dm = np.load(P + 'unit2-inventory/pacing/work/u2-dmean.npy')
def still_runs():
    moving = _dm > Pc.STILL_T
    runs, a = [], None
    for i, m in enumerate(moving):
        if not m and a is None:
            a = i
        if m and a is not None:
            runs.append([a + 2, i + 1]); a = None
    if a is not None:
        runs.append([a + 2, len(moving) + 1])
    return runs
STILL_RUNS = still_runs()
def timing_ok(rid, fr):
    spans = TIMING_STILLS[rid]
    if any(s not in STILL_RUNS for s in spans):
        return False, dict(reason='recorded span is not a maximal pixel-still run', spans=spans)
    if fr[0] < spans[0][0] - 2 or fr[1] > spans[-1][1] + 2:  # <=2 f blip allowance at the ends
        return False, dict(reason='row frames outside pixel-still extent', spans=spans)
    seg = _dm[fr[0] - 1:fr[1] - 1]
    blips = int((seg > Pc.STILL_T).sum())
    cov = float((seg <= Pc.STILL_T).mean()) if len(seg) else 0.0
    return cov >= 0.92 and blips <= 2, dict(spans=spans, still_coverage=round(cov, 4), blips=blips)
for r in inv['animation_rows']:
    if r['layer'] == 'timing':
        ok, ev = timing_ok(r['id'], r['final'])
        rows[r['id']] = dict(frames=r['final'], drivers=[], present=ok, evidence=ev,
                             note='hold asserted against pixel-still spans (u2-dmean, STILL_T=0.02)')

# ---------- backward trace: every interval -> a row naming its identity ----------
# A row covers an interval iff owner in row's expanded identity AND interval
# overlaps row frames AND channel is in the row's explicit channel set
# (claimed channels + CHANNEL_OVERRIDE), with hide_render allowed only as a
# boundary toggle (interval start within 2 f of the row start or end) —
# REV-INV-U2-2: identity+overlap alone covered wrong-channel fakes, and the
# U2-99 scope had no upper time bound. Explicit construction scopes
# (identity + channel + time bound, never time alone):
#  U2-99: hide_render toggles on exit-group identities with start in
#         (exit row end, exit row end + 25] (hide keyed at the old Cut-13
#         fade end; real max +10; counts 35/7/30/130 = apply log
#         fade_objects for X1/X2/X3/X4).
#  U2-102: location intervals on flight identities starting <=25 f after the
#         flight row ends (landing bounce tails).
#  U2-101: compositor Mix Fac intervals (+ Clear-copy intervals, counted apart).
EXIT_ROW = {'U2-23': 0, 'U2-47': 1, 'U2-53': 2, 'U2-57': 3, 'U2-69': 4, 'U2-87': 5, 'U2-92': 6}
FLIGHT_ROW_END = {}
for r in inv['animation_rows']:
    if r['layer'] == 'label' or r['id'] in ('U2-14', 'U2-19', 'U2-70'):
        for a in FLIGHT_ASSETS:
            if a in ROW_EXP[r['id']]:
                FLIGHT_ROW_END[a] = max(FLIGHT_ROW_END.get(a, 0), (r.get('fix1') or r['final'])[1])
# scale under-claimed in driver text (REV-INV-U2-2): card-swap U2-42,
# era-ticket grow U2-70, glint U2-86 — named overrides, nothing implicit.
CHANNEL_OVERRIDE = {'U2-42': {'scale'}, 'U2-70': {'scale'}, 'U2-86': {'scale'}}
def interval_rows(it, extra_intervals=()):
    got = []
    for r in inv['animation_rows']:
        if r['layer'] == 'timing' or r['id'] in ('U2-99', 'U2-100', 'U2-101', 'U2-102', 'U2-104'):
            continue
        fr = r.get('fix1') or r['final']
        if it['owner'] not in ROW_EXP[r['id']] or not overlaps(it, fr):
            continue
        if chan_of(it) in claimed_channels(r) | CHANNEL_OVERRIDE.get(r['id'], set()):
            got.append(r['id'])
        elif it['path'] == 'hide_render' and (abs(it['a'] - fr[0]) <= 2 or abs(it['a'] - fr[1]) <= 2):
            got.append(r['id'])  # appearance/exit boundary toggle only
    if it['kind'] == 'compositor':
        got.append('U2-101')
    if it['path'] == 'hide_render':
        for rid, gi in EXIT_ROW.items():
            r = next(x for x in inv['animation_rows'] if x['id'] == rid)
            if it['owner'] in EXIT_EXP[gi] and (r.get('fix1') or r['final'])[1] < it['a'] <= (r.get('fix1') or r['final'])[1] + 25:
                got.append('U2-99')
    if it['path'] == 'location':
        for a in FLIGHT_ASSETS:
            if it['owner'] in FLIGHT_EXP[a] and a in FLIGHT_ROW_END and FLIGHT_ROW_END[a] < it['a'] <= FLIGHT_ROW_END[a] + 25:
                got.append('U2-102')
    return sorted(set(got))
unc = []
mapped_by = collections.Counter()
for it in INTERVALS:
    got = interval_rows(it)
    if got:
        for g in got:
            mapped_by[g] += 1
    else:
        unc.append(dict(owner=it['owner'], kind=it['kind'], path=it['path'], idx=it['idx'], a=it['a'], b=it['b']))
trace = dict(intervals_total=len(INTERVALS), intervals_mapped=len(INTERVALS) - len(unc),
             intervals_uncovered=len(unc), uncovered=unc,
             clear_intervals=len(CLEAR_INTERVALS),
             mapped_by_construction=dict(U2_99=mapped_by.get('U2-99', 0), U2_102=mapped_by.get('U2-102', 0),
                                         U2_101=mapped_by.get('U2-101', 0)),
             method='backward: owner in row expanded identity (descendants+materials) + frame overlap + '
                    'channel in row explicit set (claimed + overrides U2-42/U2-70/U2-86 scale), '
                    'hide_render only as boundary toggle (start within 2 f of row start/end); '
                    'construction scopes U2-99 (exit hide_render start in (row_end, row_end+25]), '
                    'U2-102 (flight location start in (row_end, row_end+25]), U2-101 (compositor Fac) '
                    'as documented in confirm_dump.py')

# ---------- pacing from FIX1 curves ----------
ev = []
for o in dump['objects']:
    if o['name'].startswith('Clear plate') or not o.get('anim'):
        continue
    for x in fcurves(o):
        if x['path'] == 'hide_viewport':
            continue
        for a, b in x['intervals']:
            ev.append(dict(label=Pc.base(o['name']),
                           kind='camera' if 'Camera' in o['name'] else Pc.kind(x['path'], x['v_first'], x['v_last'], x['vmin'], x['vmax']),
                           a=a, b=b, src='dump-FIX1'))
for n, m in dump['materials'].items():
    if m.get('nodes') and m['nodes'].get('anim'):
        for x in m['nodes']['anim']['fcurves']:
            for a, b in x['intervals']:
                ev.append(dict(label=Pc.base(n), kind='emphasis', a=a, b=b, src='dump-FIX1 mat'))
dm = np.load(P + 'unit2-inventory/pacing/work/u2-dmean.npy')
u2 = Pc.analyse(2, 2748, ev, dm, Pc.words(2))
pacing = {k: v for k, v in u2.items() if not isinstance(v, list)}
pacing['busy_first'] = u2['busy'][:1]
pacing['emphasis_rule'] = ('on_time = motion onset in -31..+15 f of the named word, OR an emphasis '
                           'interval already active on the word (B016 "larger." f1655: Growing head '
                           '1621-1661 active, onset offset -34, on_time by the active rule)')

# ---------- stutter: Line | Datum snap + fast launches ----------
keys = fix['keys']
mw = np.memmap(P + 'unit2-build/dump/fix1.mw.f32', dtype='<f4', mode='r').reshape(2748, len(keys), 12)
pres = np.memmap(P + 'unit2-build/dump/fix1.pres.u8', dtype='u1', mode='r').reshape(2748, len(keys))
def frame_state(name, f):
    i = keys.index(name); m = np.array(mw[f - 1, i]).reshape(3, 4)
    return dict(frame=f, present=int(pres[f - 1, i]), pos=[round(float(v), 4) for v in m[:, 3]],
                scale=[round(float(np.linalg.norm(m[:, j])), 6) for j in range(3)])
datum = [frame_state('Line | Datum', f) for f in range(1509, 1515)]
row_children = [o['name'] for o in dump['objects'] if o['parent'] == 'B009 | Number row']
jumps = {}
for n in row_children:
    i = keys.index(n)
    a = np.array(mw[1510, i]).reshape(3, 4)[:, 3]; b = np.array(mw[1511, i]).reshape(3, 4)[:, 3]
    jumps[n] = round(float(np.linalg.norm(b - a)), 3)
FAST = [('ID | print galleon', 'U2-12'), ('Trade | print galleon', 'U2-38'),
        ('Rank | print galleon', 'U2-64'), ('B016 | Growing head', 'U2-69'),
        ('Porcelain pin.061', 'U2-70')]
fast = []
for who, rid in FAST:
    s = next(x for x in stut['object_stretches'] if x['who'] == who)
    fast.append(dict(who=who, row=rid, frames=[s['f0'], s['f1']], t=[s['t0'], s['t1']],
                     peak_px=s['peak'], limit_px=stut['object_limit_px'],
                     over_2x=s['peak'] > 2 * stut['object_limit_px']))
stutter = dict(limit_px=stut['object_limit_px'], datum_frames=datum,
               number_row_children=row_children, origin_jump_world=jumps, fast_launches=fast,
               datum_verdict=('snap/pop defect (construction), intended hiding: parent B009 | Number row '
                              'scale 1->1e-5 in ONE frame 1511->1512 after the walnut cover slide ends '
                              'f1510; Line | Datum present+alpha 1 both frames, world origin jumps '
                              '(-1.8,-0.66,0.098)->(0.10,-0.58,0.084), scale 1->1e-5; all 16 row children '
                              'jump with it. Spec: hide_render Constant at f1512, scale stays 1 (U2-105).'))

# ---------- focus ring (P8) ----------
fr = objs['Focus ring']
focus = dict(parent=fr['parent'], collections=fr['collections'],
             color_span=fc(fr, 'color', 3)['span'], color_flat=fc(fr, 'color', 3)['vmin'] == fc(fr, 'color', 3)['vmax'] == 1.0,
             hide_render_span=fc(fr, 'hide_render')['span'],
             present_from=int(np.argmax(np.asarray(pres[:, keys.index('Focus ring')]) > 0)) + 1)

# honesty metric: how many forward rows would still pass shifted +30 f
_shift_pass = []
for r in inv['animation_rows']:
    if r['layer'] == 'timing' or r['id'] in ('U2-99', 'U2-100', 'U2-101', 'U2-102', 'U2-104'):
        continue
    fr = r.get('fix1') or r['final']
    if forward(r, [fr[0] + 30, fr[1] + 30])[0]:
        _shift_pass.append(r['id'])
trace['shift30_still_pass'] = _shift_pass

out = dict(job='INV-U2-3', counts=counts, items=items, rows=rows, trace=trace,
           rows_present=sum(1 for v in rows.values() if v['present']), rows_total=len(rows),
           items_present_in_dump=sum(1 for v in items.values() if v['present_in_dump']),
           items_total=len(items), items_boundary='I25 audio excluded (not in dump); I24 by scene-settings evidence',
           uncovered_intervals=unc, pacing_from_dump=pacing, stutter=stutter, focus_ring=focus)

# self-test: known-good must hold, known-bads must be caught (REV-INV-U2 redo item 4)
assert counts['objects'] == 1591 and counts['clear_copies'] == 297 and counts['fcurves'] == 1886
assert counts['alpha_flat_1'] == 268 and counts['alpha_varying'] == 29
assert acc['verdict'] == 'PASS' and len(acc['out_of_dump_fac_change_intervals']) == 18
assert not (counts['objects'] == 1590), 'known-bad count not caught'
assert not (counts['alpha_flat_1'] == 306), 'known-bad flat-alpha 230+76 not caught'
assert rows['U2-01']['present'] and datum[2]['scale'][0] == 1.0 and datum[3]['scale'][0] < 1e-4
# empty proof never passes; I24 evidence present; I25 honestly not in dump
assert not proof_present([]), 'known-bad empty proof passed'
assert items['I24']['present_in_dump'] and not items['I25']['present_in_dump']
assert out['items_present_in_dump'] == 25
# named rows shifted +30 f must FAIL forward trace
_byid = {r['id']: r for r in inv['animation_rows']}
for rid in ('U2-03', 'U2-17', 'U2-105'):
    fr = _byid[rid].get('fix1') or _byid[rid]['final']
    assert forward(_byid[rid])[0], f'known-good {rid} not present'
    assert not forward(_byid[rid], [fr[0] + 30, fr[1] + 30])[0], f'known-bad {rid} +30 f still present'
# fake interval on an unlisted object must be uncovered
_fake = dict(owner='02.01   /   The assignments • origin', kind='object', path='scale', idx=0, a=100, b=110)
assert interval_rows(_fake) == [], 'known-bad fake interval covered'
# wrong-channel interval inside a row must be uncovered (REV-INV-U2-2 defect 1)
_fr3 = _byid['U2-03'].get('fix1') or _byid['U2-03']['final']
_fake_wc = dict(owner=row_drivers(_byid['U2-03'])[0], kind='object', path='hide_viewport',
                idx=0, a=_fr3[0], b=_fr3[1])
assert interval_rows(_fake_wc) == [], 'known-bad wrong-channel interval inside U2-03 covered'
# hide_render on an exit identity far after its exit must be uncovered (defect 2)
_fake_far = dict(owner=EXIT_GROUPS[0]['assets'][0], kind='object', path='hide_render',
                 idx=0, a=2700, b=2700)
assert interval_rows(_fake_far) == [], 'known-bad far-after exit hide_render covered by U2-99'
# known-good backward trace under the bounded rule
assert trace['intervals_mapped'] == 962 and trace['intervals_uncovered'] == 0, trace
# shifted timing rows must FAIL the pixel-still assertion
for rid in ('U2-28', 'U2-46'):
    fr = _byid[rid]['final']
    assert timing_ok(rid, fr)[0], f'known-good timing {rid} failed'
    assert not timing_ok(rid, [fr[0] + 30, fr[1] + 30])[0], f'known-bad timing {rid} +30 f passed'
print('SELFTEST confirm_dump PASS (counts; 962/962 mapped 0 uncovered; empty proof, '
      '+30 f rows U2-03/U2-17/U2-105, fake interval, wrong-channel inside U2-03, '
      'far-after exit hide_render f2700, +30 f timing U2-28/U2-46 all rejected)')
json.dump(out, open(P + 'unit2-inventory/INV-U2-CONFIRM.json', 'w'), indent=1, default=str)
print('items in dump', out['items_present_in_dump'], '/', out['items_total'], '(I25 audio excluded)',
      'rows', out['rows_present'], '/', out['rows_total'],
      'intervals mapped', trace['intervals_mapped'], '/', trace['intervals_total'],
      'uncovered', len(unc), 'shift+30 still pass', len(_shift_pass))
print('pacing dump: onsets', pacing['n_onsets'], pacing['onsets_per_10s'], '/10s emphasis',
      pacing['emphasis_on_time'], pacing['emphasis_generic'], pacing['emphasis_none'],
      'longest>=3', pacing['longest_ge3_s'])
for rid, v in rows.items():
    if not v['present']:
        print('ROW NOT PRESENT', rid, v)
