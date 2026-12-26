"""INV-U1: build the Unit 1 build-method inventory from dump-FINAL.json (+ dump-FIX1.json differences).
Outputs ../INV-METHOD-U1.md and ../INV-METHOD-U1.json. Describes HOW each item/animation is built; no verdicts.
"""
import json, csv, re, os, subprocess
from pathlib import Path
from collections import defaultdict, Counter
D = Path(__file__).resolve().parent
ROOT = D.parent.parent  # project root
FPS = 30
fin = json.load(open(D / 'dump-FINAL.json'))
fix = json.load(open(D / 'dump-FIX1.json')) if (D / 'dump-FIX1.json').exists() else None
SRC = fix or fin            # FIX1 is the current scene being rendered; FINAL is the locked original
WORDS = [(int(r['Master frame']), r['Word']) for r in csv.DictReader(open(ROOT / 'unit1-final/adopt/Words.csv', encoding='utf-8-sig')) if r['Unit'] == '1']
SCRIPTS = [p for d in ('work/cut13/opening/workshop', 'unit1-ravi-v4/scripts', 'unit1-ravi-v5/scripts', 'fixes-u12', 'kit')
           for p in sorted((ROOT / d).glob('*.py'))] if (ROOT / 'work/cut13/opening/workshop').exists() else []
SCRIPT_TXT = {p: p.read_text(errors='ignore') for p in SCRIPTS}

def tc(f): f = max(f, 1) - 1; return '%d:%05.2f' % (f // (60 * FPS), (f % (60 * FPS)) / FPS)
def words_in(a, b):
    w = [x for f, x in WORDS if a - 3 <= f <= b]
    return ' '.join(w[:14]) + (' …' if len(w) > 14 else '') if w else '(no words; music only)' if a < 28 else '(between words)'
def merge(iv):
    iv = sorted(map(list, iv)); out = []
    for a, b in iv:
        if out and a <= out[-1][1] + 2: out[-1][1] = max(out[-1][1], b)
        else: out.append([a, b])
    return out

objs = {o['name']: o for o in SRC['objects'] if o['in_scene']}
def root(n):
    seen = 0
    while objs.get(n, {}).get('parent') and seen < 50: n = objs[n]['parent']; seen += 1
    return n
CAT = [('camera', 'Camera'), ('light|lamp|sun|key|fill|rim|bulb', 'Light / lamp'), ('crt|terminal|screen|phosphor|echo', 'CRT / screen'),
       ('book|dictionary|page|spine', 'Book'), ('language models|sign', 'LANGUAGE MODELS sign'), ('word|number|english|llm|google|letter|tile', 'Desk word / lettering'),
       ('pencil|card|tray|curl|direction|arrow|fork|possib|next step', 'Card / pencil / arrow'), ('desk|table|wall|floor|shelf|room|window|set|bench|backdrop|plate', 'Workshop set'),
       ('dust|glow|spark|mote|halo', 'Effect')]
def category(n):
    s = n.lower()
    for k, c in CAT:
        if re.search(k, s): return c
    return 'Other'
def script_src(name):
    toks = [t.strip() for t in name.split('|') if t.strip()]
    toks = [t for t in toks if not re.fullmatch(r'B\d{3}( s\d)?', t)] or toks
    hits = []
    for t in toks[:2]:
        if len(t) < 4: continue
        for p, txt in SCRIPT_TXT.items():
            if t in txt: hits.append(str(p.relative_to(ROOT)))
    return sorted(set(hits))[:4]

# material -> users
mat_users = defaultdict(set)
for o in objs.values():
    for m in o['materials']:
        if m: mat_users[m].add(o['name'])

def method_of(fcs, owner_note=''):
    tags = set()
    for fc in fcs:
        if fc['max_consec_frame_keys'] >= 8: tags.add('per-frame baked keys (%d consecutive)' % fc['max_consec_frame_keys'])
        elif fc['nkeys']: tags.add('sparse keys')
        if fc['mods']: tags.add('F-curve modifiers ' + ','.join(fc['mods']))
    ip = sorted({i for fc in fcs for i in fc['interp']})
    return sorted(tags), ip

items = defaultdict(list)
for n in objs: items[root(n)].append(n)
ITEM_ROWS, ANIM_ROWS = [], []
order = sorted(items, key=lambda r: (category(r), r))
for i, r in enumerate(order, 1):
    mem = items[r]
    types = Counter(objs[n]['type'] for n in mem)
    mats = sorted({m for n in mem for m in objs[n]['materials'] if m})
    ntypes = sorted({t for m in mats for t in ((SRC['materials'].get(m, {}).get('nodes') or {}).get('types') or [])})
    imgs = sorted({x for m in mats for x in ((SRC['materials'].get(m, {}).get('nodes') or {}).get('images') or [])})
    libs = Counter(objs[n]['lib'] for n in mem)
    fonts = sorted({objs[n]['data'].get('font') for n in mem if objs[n]['type'] == 'FONT'})
    cons = sorted({c[0] for n in mem for c in objs[n]['constraints']})
    mods = sorted({m[0] for n in mem for m in objs[n]['modifiers']})
    inst = sorted({str(objs[n]['data'].get('instance_collection')) for n in mem if objs[n]['data'].get('instance_collection')})
    hidden = sum(1 for n in mem if objs[n]['hide_render'])
    datadesc = []
    for n in mem:
        d = objs[n]['data']
        if d['kind'] == 'MESH': datadesc.append('mesh')
        elif d['kind'] == 'FONT': datadesc.append('text')
        elif d['kind'] == 'CURVE': datadesc.append('curve' + (' (bevel)' if d.get('bevel_depth') else ''))
        else: datadesc.append(d['kind'].lower())
    shapek = [n for n in mem if objs[n]['data'].get('shape_keys')]
    animated = [n for n in mem if objs[n]['anim'] or (objs[n]['data'].get('anim')) or any(SRC['materials'].get(m, {}).get('anim') or ((SRC['materials'].get(m, {}).get('nodes') or {}).get('anim')) for m in objs[n]['materials'] if m) or (objs[n]['data'].get('shape_keys') or {}).get('anim')]
    iid = 'I%02d' % i
    ITEM_ROWS.append(dict(ID=iid, item=r, category=category(r), objects=len(mem), types=dict(types), data=dict(Counter(datadesc)),
        render_hidden=hidden, materials=len(mats), material_names=mats[:12], shader_nodes=ntypes, images=imgs, fonts=fonts,
        library=dict(libs), instances=inst, constraints=cons, modifiers=mods, shape_key_objects=len(shapek),
        animated_objects=len(animated), source_scripts=script_src(r)))
    # animation rows: per owner datablock + property family
    for n in mem:
        o = objs[n]
        groups = []
        if o['anim'] and o['anim'].get('fcurves'): groups.append(('object', n, o['anim']))
        if o['data'].get('anim') and o['data']['anim'].get('fcurves'): groups.append(('%s data' % o['type'].lower(), o['data'].get('name'), o['data']['anim']))
        sk = o['data'].get('shape_keys')
        if sk and sk.get('anim') and sk['anim'].get('fcurves'): groups.append(('shape keys', n, sk['anim']))
        for kind, owner, a in groups:
            fam = defaultdict(list)
            for fc in a['fcurves']: fam[fc['path'].split('[')[0].split('.')[-1] if kind != 'shape keys' else 'shape key value'].append(fc)
            for prop, fcs in fam.items():
                iv = merge([x for fc in fcs for x in fc['intervals']])
                if not iv: continue
                tags, ip = method_of(fcs)
                ANIM_ROWS.append(dict(item_id=iid, item=r, owner_kind=kind, owner=owner, property=prop,
                    channels=len(fcs), keys=sum(fc['nkeys'] for fc in fcs), key_span=[min(fc['span'][0] for fc in fcs if fc['span'][0] is not None), max(fc['span'][1] for fc in fcs if fc['span'][1] is not None)],
                    change_frames=iv, method=tags, interpolation=ip, action=a.get('action'), drivers=len(a.get('drivers') or []), nla=bool(a.get('nla')),
                    constraints=[c[0] + '→' + str(c[2]) for c in o['constraints']] if kind == 'object' else [],
                    parent=o['parent']))
            if a.get('drivers'):
                ANIM_ROWS.append(dict(item_id=iid, item=r, owner_kind=kind, owner=owner, property='DRIVERS', channels=len(a['drivers']), keys=0, key_span=[None, None],
                    change_frames=[], method=['driver: ' + d['path'] for d in a['drivers']][:5], interpolation=[], action=a.get('action'), drivers=len(a['drivers']), nla=False, constraints=[], parent=o['parent']))
# material / node-tree animations (one row per material, users mapped to items)
for m, md in SRC['materials'].items():
    for kind, a in (('material', md.get('anim')), ('shader nodes', (md.get('nodes') or {}).get('anim'))):
        if not a or not a.get('fcurves'): continue
        users = sorted(mat_users.get(m, []))
        its = sorted({root(u) for u in users})
        iid = ','.join(x['ID'] for x in ITEM_ROWS if x['item'] in its) or '(no user in scene)'
        fam = defaultdict(list)
        for fc in a['fcurves']:
            mm = re.search(r'nodes\["([^"]+)"\]\.inputs\[(\d+|"[^"]+")\]', fc['path'])
            fam[(mm.group(1) + ' input ' + mm.group(2)) if mm else fc['path']].append(fc)
        for prop, fcs in fam.items():
            iv = merge([x for fc in fcs for x in fc['intervals']])
            if not iv: continue
            tags, ip = method_of(fcs)
            ANIM_ROWS.append(dict(item_id=iid, item=', '.join(its)[:80] or m, owner_kind=kind, owner=m, property=prop, channels=len(fcs),
                keys=sum(fc['nkeys'] for fc in fcs), key_span=[min(fc['span'][0] for fc in fcs), max(fc['span'][1] for fc in fcs)],
                change_frames=iv, method=tags + ['shared by %d objects' % len(users)] if len(users) > 1 else tags, interpolation=ip, action=a.get('action'), drivers=0, nla=False, constraints=[], parent=None))
# world / camera data / lights / scene
for kind, a in (('world', (SRC.get('world') or {}).get('anim')), ('world nodes', ((SRC.get('world') or {}).get('nodes') or {}).get('anim')), ('scene', SRC['scene'].get('anim'))):
    if a and a.get('fcurves'):
        for fc in a['fcurves']:
            if not fc['intervals']: continue
            tags, ip = method_of([fc])
            ANIM_ROWS.append(dict(item_id='SCENE', item=kind, owner_kind=kind, owner=kind, property=fc['path'], channels=1, keys=fc['nkeys'], key_span=fc['span'],
                change_frames=merge(fc['intervals']), method=tags, interpolation=ip, action=a.get('action'), drivers=0, nla=False, constraints=[], parent=None))
ANIM_ROWS.sort(key=lambda x: (x['change_frames'][0][0] if x['change_frames'] else 10**6, x['item']))
for k, a in enumerate(ANIM_ROWS, 1):
    a['ID'] = 'A%03d' % k
    cf = a['change_frames']
    if cf:
        a['frames'] = '%d–%d' % (cf[0][0], cf[-1][1]) + (' (%d bursts)' % len(cf) if len(cf) > 1 else '')
        a['time'] = '%s–%s' % (tc(cf[0][0]), tc(cf[-1][1]))
        a['words'] = words_in(cf[0][0], cf[0][1])
    else: a['frames'] = a['time'] = '—'; a['words'] = '—'

# differences FINAL vs FIX1
DIFF = []
if fix:
    fo = {o['name']: o for o in fin['objects']}; xo = {o['name']: o for o in fix['objects']}
    for n in sorted(set(fo) ^ set(xo)): DIFF.append(('object only in ' + ('FINAL' if n in fo else 'FIX1'), n))
    for n in sorted(set(fo) & set(xo)):
        a, b = fo[n], xo[n]
        for key in ('font', 'offset', 'bevel_depth', 'extrude', 'body'):
            if a['data'].get(key) != b['data'].get(key): DIFF.append((n, '%s: %r → %r' % (key, a['data'].get(key), b['data'].get(key))))
        for key in ('materials', 'constraints', 'modifiers', 'parent', 'hide_render'):
            if a[key] != b[key]: DIFF.append((n, '%s changed' % key))
        fa = {(f['path'], f['idx']): (f['nkeys'], f['span'], f['intervals']) for f in ((a['anim'] or {}).get('fcurves') or [])}
        fb = {(f['path'], f['idx']): (f['nkeys'], f['span'], f['intervals']) for f in ((b['anim'] or {}).get('fcurves') or [])}
        if fa != fb:
            ch = sorted({k[0] for k in set(fa) | set(fb) if fa.get(k) != fb.get(k)})
            DIFF.append((n, 'animation changed: ' + ', '.join(ch)))
    for key in ('fonts', 'images', 'libraries'):
        if fin[key] != fix[key]: DIFF.append(('scene', key + ' list changed'))
    if fin['scene'] != fix['scene']: DIFF.append(('scene', 'scene settings differ: ' + ', '.join(k for k in fin['scene'] if fin['scene'][k] != fix['scene'].get(k))))

# old visual inventory cross-check: names cited in old Source column found in new rows?
old = json.load(open(D.parent / 'inventory.json'))
names_all = ' '.join([a['owner'] + ' ' + a['item'] for a in ANIM_ROWS] + [r['item'] for r in ITEM_ROWS] + list(objs))
cov = []
for row in old:
    q = re.findall(r'"([^"]+)"|(\b(?:B\d{3}|Echo|CRT) \| [^,;()→]+)', row['Source'])
    toks = [a or b for a, b in q]
    hit = any(t.strip() in names_all for t in toks) if toks else None
    cov.append((row['ID'], hit, row['What happens'][:60]))

method_count = Counter(t.split(' (')[0] for a in ANIM_ROWS for t in a['method'] if not t.startswith('shared'))
res = dict(job='INV-U1', scene_current=SRC['file'], scene_locked=fin['file'], frames=SRC['frames'], scene=SRC['scene'], world=SRC.get('world'),
    sequencer=SRC['sequencer'], libraries=SRC['libraries'], images=SRC['images'], fonts=SRC['fonts'], node_groups=SRC['node_groups'], texts=SRC['texts'],
    counts=SRC['counts'], items=ITEM_ROWS, animations=ANIM_ROWS, fix1_vs_final=DIFF, old_inventory_crosscheck=cov, method_count=dict(method_count),
    orphan_actions=[a for a in SRC['actions'] if a[1] == 0])
json.dump(res, open(D.parent / 'INV-METHOD-U1.json', 'w'), indent=1, default=str)

# ---------- Markdown ----------
L = []
P = L.append
def E(x): return str(x).replace('|', '\\|')
def ROW(*c): P('| ' + ' | '.join(E(x) for x in c) + ' |')
sc = SRC['scene']
P('# Section Zero · Unit 1 · Build-method inventory (INV-U1)\n')
P('Every item on screen and every animation in Unit 1, with **how it is built**. No verdicts here: an independent review worker judges each row against professional Blender practice next (Hadi, Dec 24, 2026 23:47).\n')
P('- Current scene (being rendered): `%s`' % str(SRC['file']).replace(str(ROOT) + '/', ''))
P('- Locked original: `%s` (differences listed in section 6)' % str(fin['file']).replace(str(ROOT) + '/', ''))
P('- Frames %d–%d at %d fps (%s). Data: one read-only Blender dump of each file (`unit1-inventory/inv_method/dump_build.py`), no save, no render.\n' % (SRC['frames'][0], SRC['frames'][1], sc['fps'], tc(SRC['frames'][1])))
P('## 1. Totals\n')
P('| What | Count |\n|---|---|')
P('| Items (top-level objects with their children) | %d |' % len(ITEM_ROWS))
P('| Objects in the scene | %d |' % len(objs))
P('| Animation rows (one per animated datablock × property) | %d |' % len(ANIM_ROWS))
P('| Animated objects | %d |' % sum(r['animated_objects'] for r in ITEM_ROWS))
P('| Materials | %d |' % SRC['counts']['materials'])
P('| Images | %d |' % SRC['counts']['images'])
P('| Linked libraries | %d |' % len(SRC['libraries']))
P('| Audio / sequencer strips | %d |' % len(SRC['sequencer']))
P('')
P('**Animation methods found** (a row can carry more than one):\n')
P('| Method | Rows |\n|---|---|')
for k, v in method_count.most_common(): P('| %s | %d |' % (k, v))
P('| Rows with constraints | %d |' % sum(1 for a in ANIM_ROWS if a['constraints']))
P('| Rows with drivers | %d |' % sum(1 for a in ANIM_ROWS if a['drivers']))
P('| Rows with NLA | %d |' % sum(1 for a in ANIM_ROWS if a['nla']))
P('')
P('## 2. Scene-wide build\n')
P('| Part | How it is built |\n|---|---|')
P('| Render engine | %s; %s |' % (sc['engine'], ', '.join('%s %s' % kv for kv in (sc.get('cycles') or {}).items())))
P('| Output | %d×%d @ %d%%, %d fps, view transform %s, look %s, exposure %s |' % (*sc['res'], sc['fps'], sc['view_transform'], sc['look'], sc['exposure']))
P('| Render route | see note below the table |')
w = SRC.get('world') or {}
P('| World / background | %s, nodes: %s, images: %s, animated: %s |' % (w.get('name'), ', '.join((w.get('nodes') or {}).get('types') or []), ', '.join((w.get('nodes') or {}).get('images') or []) or 'none', 'yes' if (w.get('anim') or (w.get('nodes') or {}).get('anim')) else 'no'))
P('| Compositor | %s |' % ('on: ' + ', '.join((sc.get('compositor_nodes') or {}).get('types') or []) if sc['compositor'] else 'off'))
P('| Motion blur / transparent film | %s / %s |' % (sc['motion_blur'], sc['film_transparent']))
P('| Camera | %s |' % sc['camera'])
P('| Markers | %s |' % ', '.join('%s@%d' % (m[0], m[1]) for m in sc['markers']))
P('| Frame handlers / embedded scripts | %s / %s |' % ({k: v for k, v in sc['handlers'].items() if v} or 'none', ', '.join(t[0] for t in SRC['texts']) or 'none'))
P('| Linked libraries | %s |' % ('; '.join('%s (%s)' % tuple(l) for l in SRC['libraries']) or 'none: everything is local to this file'))
P('| Fonts | %s |' % '; '.join('%s (%s%s)' % (f['name'], os.path.basename(f['path']) or 'built-in', ', packed' if f['packed'] else '') for f in SRC['fonts']))
P('| Images | %s |' % ('; '.join('%s (%s, %s%s)' % (i['name'], i['src'], os.path.basename(i['path']) or '-', ', packed' if i['packed'] else '') for i in SRC['images']) or 'none'))
P('| Node groups | %s |' % ('; '.join('%s [%s, %s]' % (g[0], g[1], g[2]) for g in SRC['node_groups']) or 'none'))
P('| Audio | %s |' % ('; '.join('%s ch%d f%d–%d %s%s' % (s['name'], s['channel'], s['start'], s['end'], os.path.basename(str(s['src'])), ' packed' if s['packed'] else '') for s in SRC['sequencer']) or 'none'))
P('')
P('Render route note: Unit 1 is rendered with full Cycles from this scene (PIPE-UNIFY.md). The current Units 1–2 correction render (`render-s1-u1/run_u1.sh`, `crop2.py`) renders only the changed boxes of frames 81–1121 from FIX1 and from FINAL and composites them over the locked FINAL frames.\n')
P('## 3. Items\n')
P('One row per top-level object (with all its children). "Built" = data types; "Library" = linked or local to this file; "Source script" = build scripts whose text contains the item name (name match, not proof of authorship).\n')
P('| ID | Item | Category | Objects | Built (data) | Materials / shader nodes | Images / fonts | Library | Constraints / modifiers | Animated objects | Source script |')
P('|---|---|---|---|---|---|---|---|---|---|---|')
for r in ITEM_ROWS:
    ROW(r['ID'], r['item'], r['category'], '%d%s' % (r['objects'], ' (%d hidden in render)' % r['render_hidden'] if r['render_hidden'] else ''),
      ', '.join('%s %d' % kv for kv in r['data'].items()), '%d: %s' % (r['materials'], ', '.join(x.replace('ShaderNode', '') for x in r['shader_nodes'] if x != 'ShaderNodeOutputMaterial')[:120]),
      ', '.join(r['images'] + [f for f in r['fonts'] if f]) or '—', ', '.join('%s %d' % kv for kv in r['library'].items()),
      ', '.join(r['constraints'] + r['modifiers']) or '—', r['animated_objects'], ', '.join(r['source_scripts']) or '—')
P('')
P('## 4. Animations\n')
P('One row per animated datablock and property. Frames are the frames where the value actually changes. "Per-frame baked keys" = 8 or more keys on consecutive frames; "sparse keys" = fewer keys with interpolation.\n')
P('| ID | Item | Owner | Property | Frames | Time | Words spoken | Keys (channels) | Method | Interp. | Parent / constraints |')
P('|---|---|---|---|---|---|---|---|---|---|---|')
for a in ANIM_ROWS:
    ROW(a['ID'], a['item_id'] + ' ' + a['item'][:40], a['owner_kind'] + ' ' + a['owner'][:48], a['property'], a['frames'], a['time'], a['words'],
      '%d (%d)' % (a['keys'], a['channels']), '; '.join(a['method']) or '—', ','.join(a['interpolation']) or '—', ', '.join(filter(None, [a['parent']] + a['constraints'])) or '—')
P('')
P('## 5. Name-only cross-check (weak; the real cross-check is section 11)\n')
hit = sum(1 for c in cov if c[1]); miss = [c for c in cov if c[1] is False]; none = [c for c in cov if c[1] is None]
P('- %d of %d old rows name a datablock that appears in this inventory.' % (hit, len(cov)))
P('- %d old rows name a datablock not found here (renamed or removed since Cut 13): %s' % (len(miss), '; '.join('%s %s' % (c[0], c[2]) for c in miss) or 'none'))
P('- %d old rows cite no datablock name (e.g. bounces, camera) and were not matched automatically.' % len(none))
P('')
P('## 6. FIX1 vs locked FINAL\n')
if DIFF:
    P('| Where | Difference |\n|---|---|')
    for a, b in DIFF: ROW(a, b)
else: P('No differences found in the dumped fields.' if fix else 'FIX1 dump not available.')
P('')
P('## 7. Orphan data\n')
orph = [a for a in SRC['actions'] if a[1] == 0]
P('%d actions with no users.%s\n' % (len(orph), (' ' + ', '.join(a[0] for a in orph[:20])) if orph else ''))
open(D.parent / 'INV-METHOD-U1.md', 'w').write('\n'.join(L))
print('items', len(ITEM_ROWS), 'anim rows', len(ANIM_ROWS), 'diff', len(DIFF), 'oldcov', hit, len(cov))
