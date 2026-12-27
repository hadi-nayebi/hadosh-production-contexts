"""INV-U1-RECHECK: re-list Unit 1 against the GENERATED file (unit1-final/Atelier-Ravi-GEN.blend).

Plain Python. Maps every row of the INV-U1 list (32 items, 80 animation rows, 14 scene rows; method verdicts from
REV-INV-U1) to how the generated shot builds it now, from the declarative spec (unit1-build/spec/*.json) that
kit/build_unit.py consumes:
    linked set (static) | linked collection instanced by a local keyed empty | linked rigged asset with one override
    hierarchy and drivers from a control | override of a props-library group with local actions | object property
    driving curve data | view-layer property read by an Attribute(View Layer) node | Constant hide_render keys |
    camera / stroke-follower rig | procedural ink-dash stroke | static value proven in its library | removed (fix)
and flags every row with NO counterpart.

Modes
  python3 recheck.py                    dry run: spec + session logs, plus a self-test of the GEN-dump checks on a
                                        dump synthesised from the spec (must PASS) and on mutated copies (each must
                                        FAIL its check: a check that cannot catch a known-bad case proves nothing).
  python3 recheck.py --dump dump-GEN.json
                                        same mapping, then every row is checked against the real GEN dump written by
                                        dump_gen.py (Blender's own data), and objects the old list never had are
                                        listed as NEW rows for the method review.
Outputs: RECHECK-GEN.json + RECHECK-GEN.md beside this file (dry run: RECHECK-DRY.json/.md).
Method sources: Blender 4.3 manual, Linked Libraries / Library Overrides / Collection instancing / Drivers /
Attribute node (View Layer) / Object Visibility (Show in Renders, animatable); Blender Studio shot-builder practice
(assets linked into shots, rig controls keyed in the shot). Same sources REV-INV-U1 and REV-U1-LATEST cite.
"""
import json, os, sys, re, copy, collections, argparse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
SPEC = os.path.join(ROOT, 'unit1-build', 'spec')
PROOF = os.path.join(ROOT, 'unit1-build', 'proof')
sys.path.insert(0, os.path.join(ROOT, 'kit'))


def J(p):
    return json.load(open(p if os.path.isabs(p) else os.path.join(ROOT, p)))


def spec_all():
    S = {}
    for f in os.listdir(SPEC):
        if f.endswith('.json'):
            S[f[:-5]] = J(os.path.join(SPEC, f))
    return S


def bn(p):
    return os.path.basename(str(p or '').replace('\\', '/'))


# ------------------------------------------------------------------ expected construction, from the spec
def expected(S):
    lay = S['layout']['objects']; sets = S['sets']; assets = S['assets']; dr = S['dictionary_rig']
    dash = J(assets['procedural'][0]['spec']) if assets.get('procedural') else dict(replaces=[], strokes=[])
    set_lib = sets['library']['path']; set_coll = sets['library']['collection']
    E = dict(objects={}, movers={}, instancers={}, dash=dash, dict_members=set(), camera=S['camera'],
             set_lib=set_lib, set_coll=set_coll, props_lib=assets['library'], dict_lib=dr['asset'],
             dict_control=dr['control_object'], desk_lib=assets['desk_words']['library'])
    for g, v in sets['groups']['rigid_movers'].items():
        root = v['members'][0]
        E['movers'][root] = dict(instancer='Instance | ' + root, coll=v['collection'], lib=set_lib, members=v['members'])
    for w, v in assets['desk_words']['words'].items():
        E['movers'][v['root']] = dict(instancer=v['instancer'], coll=v['collection'], lib=assets['desk_words']['library'],
                                      members=[v['root']] + v['parts'])
    for root, m in E['movers'].items():
        E['instancers'][m['instancer']] = root
    E['dict_members'] = set(sets['groups']['rigged_assets']['dictionary']['members'])
    agroups = {('u1_props:' if k.startswith('u1_props') else 'unit_local:') + k.split(':', 1)[1]: v
               for k, v in assets['groups'].items()}
    for n, o in lay.items():
        grp = o['group']; kind = grp.split(':')[0]
        if kind == 'static_set':
            c = dict(how='linked set (static, no override)', lib=set_lib, coll=set_coll, carrier=None, edit='none')
        elif kind in ('rigid_movers', 'desk_words'):
            root = [r for r, m in E['movers'].items() if n in m['members']]
            assert len(root) == 1, ('mover member without one root', n, root)
            m = E['movers'][root[0]]
            c = dict(how='linked collection instanced by a local keyed empty', lib=m['lib'], coll=m['coll'],
                     carrier=m['instancer'], edit='instancer')
        elif kind == 'rigged_assets':
            c = dict(how='linked rigged asset, one override hierarchy; motion = drivers from the control', lib=dr['asset'],
                     coll='Dictionary', carrier=dr['control_object'], edit='override')
        elif kind in ('u1_props', 'unit_local'):
            v = agroups[grp]
            anim = n in v['animated'] or bool(v['animated'])
            c = dict(how=('props-library group, override hierarchy (local actions)' if v['animated']
                          else 'props-library group, linked (no override)'),
                     lib=assets['library'], coll=v['collection'], carrier=n if v['animated'] else None,
                     edit='override' if v['animated'] else 'none')
        elif kind == 'replaced':
            c = dict(how='replaced by a procedural ink-dash stroke (kit/ink_dash GN, 2 Reveal keys)', lib=None,
                     coll='U1 | procedural', carrier=[s['name'] for s in dash['strokes']], edit='removed')
        elif kind == 'unit_camera':
            c = dict(how='local camera built by kit/rigs.camera_dolly_rig (one eased dolly value, rails, Track To)',
                     lib=None, coll='00  •  Camera & light', carrier=S['camera']['rig']['controller'], edit='local')
        else:
            raise AssertionError(('unknown layout group', n, grp))
        c['group'] = grp
        E['objects'][n] = c
    return E


# ------------------------------------------------------------------ channels
def chan_index(S):
    a = S['anim']; idx = collections.defaultdict(list)
    for ch in a['channels']:
        idx[(ch['owner'], ch['path'])].append(('keyed', ch))
    for ch in a['static']:
        idx[(ch['owner'], ch['path'])].append(('static', ch))
    return idx


PROP_MAP = {'location': 'location', 'scale': 'scale', 'rotation_euler': 'rotation_euler'}


def map_anim(row, S, E, CI):
    """-> dict(construction, carrier, checks=[...], status) for one INV animation row."""
    ok, own, prop = row['owner_kind'], row['owner'], row['property']
    dr = S['dictionary_rig']; rig_actions = set(dr['owners'])
    pencil = S['anim']['rigs'][0] if S['anim']['rigs'] else None
    pskip = {(re.sub(r' \(curve data\)$', '', o), p) for o, p, i in (pencil or {}).get('skip_channels', [])}  # U1-RECHECK-A031
    dash = set(E['dash']['replaces']); cam = S['camera']['object']
    r = dict(construction=None, carrier=None, checks=[], status='mapped')
    if ok == 'shader nodes':
        m = re.match(r'(.+) input (\d+)$', prop); node, inp = m.group(1), m.group(2)
        lp = [p for p in S['look']['params'] if p['owner'] == own and p['prop'].split('|', 1)[1].rsplit('|', 3)[1:3] == [node, inp]]
        if not lp:
            r.update(status='NO COUNTERPART'); return r
        p = lp[0]
        if p.get('replaced_by'):
            g = S['assets']['desk_words']['glint']
            r.update(construction='instancer attribute "%s" on %s, read by Attribute(Instancer) in the desk-words library '
                                  '(%s)' % (g['prop'], g['instancer'], p['replaced_by']), carrier=g['instancer'],
                     checks=[('fcurve', g['instancer'], '["%s"]' % g['prop'], 0, len(g['keys']))])
        else:
            r.update(construction='view-layer property "%s" keyed on the scene (%d keys), read by an Attribute(View Layer) '
                                  'node in the library material' % (p['prop'], len(p['keys'])), carrier='scene',
                     checks=[('scene_fcurve', p['prop'], len(p['keys']))])
        return r
    if own == cam:
        r.update(construction='camera rig (U1-CAM-RIG): one eased "%s" value on %s, rails + Track To; no camera keys'
                              % (S['camera']['rig'].get('prop', 'dolly'), S['camera']['rig']['controller']),
                 carrier=S['camera']['rig']['controller'],
                 checks=[('fcurve', S['camera']['rig']['controller'], '["%s"]' % S['camera']['rig'].get('prop', 'dolly'), 0,
                          len(S['camera']['rig']['dolly_keys'])), ('constraint', cam, 'TRACK_TO'), ('no_fcurve', cam, prop)])
        return r
    if own in dash:
        st = [s['name'] for s in E['dash']['strokes']]
        r.update(construction='replaced: one procedural ink-dash stroke per path (kit/ink_dash, U1-DASH-METHOD); '
                              'reveal = 2 linear keys on the modifier', carrier=st,
                 checks=[('absent_local', own)] + [('fcurve_like', s, 'modifiers["Ink dash"]', 2) for s in st])
        return r
    if pencil and (own, prop) in pskip:
        r.update(construction='stroke-follower rig in the props library (U1-PENCIL-PATH / U1-SMOKE-CURVE): pencil Follow '
                              'Path on the stroke, ["draw"] on the stroke drives bevel + offset; shot keys ["draw"]',
                 carrier=pencil['spec'],
                 checks=[('constraint', 'B004 | Pencil • tip drives the stroke', 'FOLLOW_PATH'),
                         ('exposed_channel', 'B004 | A single idea', '["draw"]', 'bevel_factor_end',
                          json.load(open(os.path.join(ROOT, pencil['spec'])))['draw']['keys'])])
        return r
    hits = CI.get((own, PROP_MAP.get(prop, prop)), [])
    if ok == 'shape keys':
        hits = [h for h in CI.get((own, 'key_blocks'), [])] or [
            ('keyed', ch) for ch in S['anim']['channels'] if ch['owner'] == own and ch['owner_kind'] == 'SHAPE_KEY']
    if ok == 'curve data':
        hits = [('keyed' if ch.get('keys') else 'static', ch) for ch in S['anim']['channels'] + S['anim']['static']
                if ch['owner'] == own and ch['owner_kind'] == 'DATA' and ch['path'] == prop]
    in_dict = own in E['dict_members'] or any(h[1]['action'] in rig_actions for h in hits)
    if in_dict:
        rows = [k for k, v in dr['rig'].items()]
        r.update(construction='driver inside kit/assets/dictionary.blend from %s (%s); shot keys only the control'
                              % (E['dict_control'], ', '.join(rows)), carrier=E['dict_control'],
                 checks=[('fcurve', E['dict_control'], '["%s"]' % k, 0, len(v['control_keys'])) for k, v in dr['rig'].items()]
                 + [('driver' if ok != 'shape keys' else 'sk_driver', own)])
        if own.startswith('B002 | turning leaf') and prop == 'scale':
            r['construction'] += '; presence = Constant hide_render keys on the leaf override (U1-HIDE-RENDER)'
            r['checks'].append(('fcurve_like', own, 'hide_render', None))
        return r
    if not hits:
        sup = [s for s in S['anim'].get('superseded', [])]
        r.update(status='NO COUNTERPART', note='no anim.json channel for %s %s; superseded=%s' % (own, prop, sup))
        return r
    keyed = [h[1] for h in hits if h[0] == 'keyed' and h[1].get('keys')]
    static = [h[1] for h in hits if h[0] == 'static' or not h[1].get('keys')]
    srcs = sorted({h[1].get('fix') or h[1].get('source') for h in hits if (h[1].get('fix') or h[1].get('source'))})
    if own in E['movers']:
        m = E['movers'][own]
        r.update(construction='sparse keys on instancer empty %s (%d keyed / %d static channels; %s)'
                              % (m['instancer'], len(keyed), len(static), ', '.join(srcs)), carrier=m['instancer'],
                 checks=[('fcurve', m['instancer'], ch['path'], ch['index'], len(ch['keys'])) for ch in keyed])
    elif ok == 'curve data':
        r.update(construction='object property data|%s|0 keyed on the override, driving the curve data one-to-one '
                              '(kit/rigs.expose_data_channel, U1-SMOKE-CURVE)' % prop, carrier=own,
                 checks=[('exposed_channel', own, '["data|%s|%d"]' % (prop, ch['index']), prop, ch['keys']) for ch in keyed]
                 or [('data_driver', own, prop)])
    else:
        r.update(construction='sparse keys, local action on the override (%d keyed / %d static channels; %s)'
                              % (len(keyed), len(static), ', '.join(srcs) or 'FIX1'), carrier=own,
                 checks=[('fcurve', own, ch['path'], ch['index'], len(ch['keys'])) for ch in keyed])
    if not keyed and static:
        r['construction'] = 'static value only (dead keys removed, U1-CLEAN-CHANNELS)'
        r['checks'] = [('no_fcurve', own, prop)]
    return r


SCENE_MAP = {
    'S01': ('render.json L0 + kit/render_preset (Cycles CPU, 3 samples, 0 bounces, 5 transparent, persistent)', 'cycles'),
    'S02': ('kit/render_preset: cycles.filter_width 1.5 Blackman-Harris (KIT-FILTER)', 'filter'),
    'S03': ('render.json L0: 1280x720, 30 fps, Standard', 'output'),
    'S04': ('render.json world "Atelier" plain black (L0)', 'world'),
    'S05': ('factory startup build; only Blender-bundled handlers expected', 'handlers'),
    'S06': ('not in GEN: font licences ship as OFL files in kit/fonts; no embedded texts expected', 'texts'),
    'S07': ('fonts live in kit/fonts, referenced relatively by kit/assets/desk_words.blend (fonts repath 00:47)', 'fonts'),
    'S08': ('set materials come from linked kit/workshop_set.blend; CRT values via Attribute(View Layer)', 'set_mats'),
    'S09': ('beat-prop materials come from linked unit1-build/assets/u1_props.blend', 'prop_mats'),
    'S10': ('sound.json L7 via kit/audio: 1 score + 9 takes from source WAVs (sample-identical, U1-AUDIO-KIT)', 'audio'),
    'S11': ('flat channels removed; static values in spec anim.static (U1-CLEAN-CHANNELS)', 'flat'),
    'S12': ('render route: changed-stretch render with kit/eval_state frame signatures (U1-CROP2-RSE, EVAL-STATE-ATTRS, '
            'RSE-SCENE-PROPS); not a scene property', None),
    'F23': ('desk words from kit/assets/desk_words.blend (merged Fraunces); letter proof frame still owed (U1-LETTER-PROOF)', 'fonts'),
    'F27': ('desk words from kit/assets/desk_words.blend (ENGLISH/NUMBERS bevel_depth); proof owed (U1-LETTER-PROOF)', 'fonts'),
}


# ------------------------------------------------------------------ session logs (dry-run evidence)
LOG_MARKS = [
    ('assets-session.log', ['DESK WORDS LINK PASS']),
    ('llm-session.log', ['U1 LLM SESSION DONE']),
    ('set-expose-session.log', ['SET EXPOSE COMPARE PASS', 'SET EXPOSE RENDER PASS', 'CHECK SET ALL OK',
                                'SETS.JSON PATCHED', 'DESK WORDS LINK PASS']),
    ('dict-session.log', ['DICT LIB OK', 'DICT LINK PASS', 'U1 DICT SESSION DONE']),
    ('session1.log', ['SESSION1 EXTRACT OK', 'SESSION1 SMOKE OK']),
    ('gen-build.log', ['BUILD OK', 'SAVED']),
]


def session_status():
    out = []
    for f, marks in LOG_MARKS:
        p = os.path.join(PROOF, f)
        txt = open(p, errors='replace').read() if os.path.exists(p) else ''
        got = {m: (m in txt) for m in marks}
        fails = [l.strip()[:160] for l in txt.splitlines() if re.search(r'\bFAIL\b|AssertionError|Traceback', l)][:3]
        out.append(dict(log=f, exists=bool(txt), marks=got, all_ok=all(got.values()), first_fail_lines=fails))
    return out


# ------------------------------------------------------------------ GEN dump checks
class Dump:
    def __init__(self, d):
        self.d = d; self.by = collections.defaultdict(list)
        for o in d['objects']:
            self.by[o['name']].append(o)

    def editable(self, n):
        c = [o for o in self.by.get(n, []) if o['lib'] in ('local', 'override')]
        return c[0] if len(c) == 1 else None

    def linked(self, n):
        return [o for o in self.by.get(n, []) if str(o['lib']).startswith('linked:')]

    @staticmethod
    def fcs(entry, where='object'):
        if entry is None: return []
        a = entry.get('anim') if where == 'object' else (entry.get('data') or {}).get('anim')
        return (a or {}).get('fcurves', []) or []

    @staticmethod
    def drivers(a):
        return (a or {}).get('drivers', []) or []


def run_check(D, c):
    """-> (ok, evidence)"""
    k = c[0]
    if k == 'fcurve':
        _, n, path, idx, nkeys = c
        e = D.editable(n)
        if e is None: return False, 'no single editable object %r' % n
        f = [x for x in D.fcs(e) if x['path'] == path and (idx is None or x['idx'] == idx)]
        if not f: return False, 'no fcurve %s[%s] on %s' % (path, idx, n)
        if nkeys is not None and f[0]['nkeys'] != nkeys:
            return False, '%s[%s] on %s has %d keys, spec %d' % (path, idx, n, f[0]['nkeys'], nkeys)
        if f[0].get('max_consec_frame_keys', 0) > 3 and path != 'hide_render':
            return False, 'baked: %d consecutive frame keys on %s %s' % (f[0]['max_consec_frame_keys'], n, path)
        return True, '%s %s[%s] %d keys' % (n, path, idx, f[0]['nkeys'])
    if k == 'fcurve_like':
        _, n, prefix, nkeys = c
        e = D.editable(n)
        if e is None: return False, 'no single editable object %r' % n
        f = [x for x in D.fcs(e) if x['path'].startswith(prefix)]
        if not f: return False, 'no fcurve %s* on %s' % (prefix, n)
        if nkeys is not None and f[0]['nkeys'] != nkeys: return False, '%s keys %d != %d' % (n, f[0]['nkeys'], nkeys)
        return True, '%s %s %d keys' % (n, f[0]['path'], f[0]['nkeys'])
    if k == 'scene_fcurve':
        _, prop, nkeys = c
        f = [x for x in ((D.d['scene'].get('anim') or {}).get('fcurves') or []) if x['path'].endswith('["%s"]' % prop)
             and x['path'].startswith('view_layers[')]
        if not f: return False, 'no scene fcurve for view-layer prop %r' % prop
        if f[0]['nkeys'] != nkeys: return False, 'view-layer prop %r has %d keys, spec %d' % (prop, f[0]['nkeys'], nkeys)
        return True, 'scene %s %d keys' % (f[0]['path'][:60], f[0]['nkeys'])
    if k == 'constraint':
        _, n, typ = c
        e = D.editable(n)
        if e is None: return False, 'no single editable object %r' % n
        t = [x[0] for x in e.get('constraints', [])]
        return (typ in t), '%s constraints %s' % (n, t)
    if k == 'no_fcurve':
        _, n, path = c
        e = D.editable(n)
        f = [x for x in D.fcs(e) if x['path'] == path] if e else []
        return (not f), ('%s has no %s keys' % (n, path)) if not f else ('%s still keyed on %s' % (n, path))
    if k == 'absent_local':
        _, n = c
        return (D.editable(n) is None and not D.linked(n)), ('%s absent' % n)
    if k == 'exposed_channel':
        # U1-RECHECK-A031: data channel exposed on the object (kit/rigs.expose_data_channel / stroke_follower rig).
        # Expect (a) the object property carries keys equal to the spec channel (count, span, first/last, min/max),
        # (b) exactly one driver on the curve data path, one SINGLE_PROP variable reading THIS object (1:1, AVERAGE/SUM),
        # (c) no keys left on the curve data path (they would be overridden by the driver = unread keys).
        _, n, opath, dpath, keys = c
        e = D.editable(n)
        if e is None: return False, 'no single editable object %r' % n
        f = [x for x in D.fcs(e) if x['path'] == opath]
        if not f: return False, 'no fcurve %s on %s' % (opath, n)
        f = f[0]; xs = [k_['co'][0] for k_ in keys]; ys = [k_['co'][1] for k_ in keys]
        want = (len(keys), [min(xs), max(xs)], ys[0], ys[-1], min(ys), max(ys))
        got = (f['nkeys'], list(f['span']), f['v_first'], f['v_last'], f['vmin'], f['vmax'])
        if got[:2] != want[:2] or any(abs(a_ - b_) > 1e-6 for a_, b_ in zip(got[2:], want[2:])):
            return False, '%s %s keys %s != spec %s' % (n, opath, got, want)
        if f.get('max_consec_frame_keys', 0) > 3:
            return False, 'baked: %s %s' % (n, opath)
        dv = [x for x in D.drivers((e.get('data') or {}).get('anim')) if x['path'] == dpath]
        if len(dv) != 1: return False, '%s data.%s has %d drivers, want 1' % (n, dpath, len(dv))
        d0 = dv[0]; tgt = [v for v in d0.get('vars', []) if v[1] == 'SINGLE_PROP' and v[2] == [n]]
        if d0.get('type') not in ('AVERAGE', 'SUM') or len(d0.get('vars', [])) != 1 or len(tgt) != 1:
            return False, '%s data.%s driver not 1:1 from the object (%s %s)' % (n, dpath, d0.get('type'), d0.get('vars'))
        left = [x for x in D.fcs(e, 'data') if x['path'] == dpath]
        if left: return False, '%s keys left on curve data %s (unread under the driver)' % (n, dpath)
        return True, '%s %s %d keys = spec; data.%s driven 1:1 from it; no data keys' % (n, opath, f['nkeys'], dpath)
    if k in ('driver', 'sk_driver', 'data_driver'):
        n = c[1]
        e = D.editable(n)
        if e is None: return False, 'no single editable object %r' % n
        if k == 'driver':
            dv = D.drivers(e.get('anim'))
        elif k == 'sk_driver':
            dv = D.drivers(((e.get('data') or {}).get('shape_keys') or {}).get('anim'))
        else:
            dv = [x for x in D.drivers((e.get('data') or {}).get('anim')) if x['path'] == c[2]]
        return bool(dv), '%s %d drivers' % (n, len(dv))
    raise AssertionError(k)


def check_object(D, n, c):
    """Construction check for one layout object."""
    if c['edit'] == 'removed':
        ok = D.editable(n) is None and not D.linked(n)
        return ok, 'replaced object absent' if ok else 'replaced object still present'
    if c['how'].startswith('linked set'):
        L = D.linked(n)
        ok = bool(L) and bn(L[0]['lib']).startswith(bn(c['lib'])) and D.editable(n) is None
        return ok, 'linked from %s' % (bn(L[0]['lib']) if L else None)
    if c['edit'] == 'instancer':
        L = D.linked(n); ins = D.editable(c['carrier'])
        ic = ((ins or {}).get('data') or {}).get('instance_collection')
        ok = bool(L) and ins is not None and ic and ic[0] == c['coll'] and bn(ic[1]) == bn(c['lib']) and D.editable(n) is None
        return bool(ok), 'linked member; instancer %s -> %s' % (c['carrier'], ic)
    if c['edit'] == 'override':
        e = D.editable(n)
        ok = e is not None and e['lib'] == 'override'
        return ok, 'override' if ok else 'not an override (%s)' % ([o['lib'] for o in D.by.get(n, [])])
    if c['edit'] == 'none':
        L = D.linked(n)
        ok = bool(L) and bn(L[0]['lib']) == bn(c['lib']) and D.editable(n) is None
        return ok, 'linked from %s' % (bn(L[0]['lib']) if L else None)
    if c['edit'] == 'local':
        e = D.editable(n)
        return (e is not None and e['lib'] == 'local'), 'local'
    raise AssertionError(c)


def scene_check(D, key, S):
    d = D.d; sc = d['scene']; rj = S['render']
    if key == 'cycles':
        cy = sc.get('cycles', {}); want = rj['fix1_cycles']
        bad = {k: (cy.get(k), want[k]) for k in ('samples', 'max_bounces', 'transparent', 'device', 'persistent', 'filter')
               if cy.get(k) != want[k]}
        return not bad, bad or 'matches FIX1 Cycles settings'
    if key == 'filter':
        return sc.get('cycles', {}).get('filter') == 1.5, 'filter %s' % sc.get('cycles', {}).get('filter')
    if key == 'output':
        ok = sc['res'][:2] == rj['resolution'] and sc['fps'] == rj['fps'] and sc['view_transform'] == rj['view_transform']
        return ok, '%s %s fps %s' % (sc['res'], sc['fps'], sc['view_transform'])
    if key == 'world':
        w = d.get('world') or {}
        return (sc.get('world') == rj['world']['name'] and list(w.get('color', []))[:3] == rj['world']['color']), \
            'world %s %s' % (sc.get('world'), w.get('color'))
    if key == 'handlers':
        return True, sc.get('handlers')
    if key == 'texts':
        return True, '%d texts' % len(d.get('texts', []))
    if key == 'fonts':
        bad = [f for f in d.get('fonts', []) if f['path'] not in ('<builtin>', '') and not f.get('packed')
               and ('kit/fonts' not in f['path'].replace('\\', '/') and not f['path'].startswith('//../fonts'))]
        return not bad, bad or ['%s %s' % (f['name'], f['path']) for f in d.get('fonts', [])]
    if key in ('set_mats', 'prop_mats'):
        want = 'workshop_set.blend' if key == 'set_mats' else 'u1_props.blend'
        mats = d.get('materials', {})
        n = sum(1 for m in mats.values() if str(m.get('lib', '')).startswith('linked:') and bn(m['lib']) == want)
        loc = sorted(k for k, m in mats.items() if m.get('lib') == 'local')
        return n > 0, '%d materials linked from %s; local: %s' % (n, want, loc[:8])
    if key == 'audio':
        sq = d.get('sequencer', [])
        ok = len(sq) == len(S['sound']['strips']) and not any(s.get('packed') for s in sq)
        return ok, '%d strips, packed %d' % (len(sq), sum(1 for s in sq if s.get('packed')))
    if key == 'flat':
        flat = []
        for o in d['objects']:
            if o['lib'] not in ('local', 'override'): continue
            for f in Dump.fcs(o):
                if f['path'] != 'hide_render' and f['nkeys'] > 1 and f['vmin'] == f['vmax']:
                    flat.append((o['name'], f['path'], f['idx']))
        return not flat, flat or 'no flat channels'
    raise AssertionError(key)


# ------------------------------------------------------------------ G-SCALEHIDE (U1-RECHECK-SCALEHIDE, Dec 25 2026)
# Rule (REV-U1-SCALEHIDE): scale expresses size, Object.hide_render (Show in Renders, CONSTANT keys) expresses
# presence. A grow-from-dot / shrink-away is real motion and is fine; the shortcut is an object being near-zero
# scale WHILE renderable. Checked per frame 1..frame_end: every renderable object (mesh/font/curve, ink-dash
# strokes, linked-instance members via their instancer) whose evaluated WORLD scale (smallest axis, parents
# included) is < 1e-3 must be render-hidden by its carrier (spec_eval.hide_plan) at that frame. World scale is
# evaluated from the spec in plain Python (spec_eval.world_matrices; rig subtree via composition_expected), and
# the spec is tied to GEN: every scale F-curve in the dump must equal its spec channel (keys, span, values), and
# a scale channel held < 1e-3 at every key is refused outright. The old check flagged any scale curve that
# starts and ends near 0 (the card's grow+shrink) - a false positive on correct construction.
SCALE_EPS = 1e-3
_TINY_CACHE = {}


def tiny_frames(S, E):
    """{renderable object -> [frames where its world scale < SCALE_EPS]}; independent of the hide plan, cached."""
    import hashlib, numpy as np, spec_eval as SE
    lay = S['layout']['objects']; anim = S['anim']
    own = {c['owner'] for c in anim['channels'] if c['owner_kind'] == 'OBJECT' and c['path'] == 'scale'}
    key = hashlib.sha256(json.dumps([sorted(own), [c for c in anim['channels'] if c['owner_kind'] == 'OBJECT'],
                                     anim.get('static'), E['dash'].get('parent')], sort_keys=True, default=str).encode()
                         + json.dumps(S['layout'], sort_keys=True, default=str).encode()).hexdigest()
    if key in _TINY_CACHE:
        return _TINY_CACHE[key]

    def anc(n):
        while n:
            yield n; n = lay[n]['parent']
    names = [n for n in lay if any(a in own for a in anc(n))]
    rend = [n for n in names if lay[n]['type'] in ('MESH', 'FONT', 'CURVE', 'SURFACE', 'META')
            and n not in set(E['dash']['replaces'])]
    strokes = [(st['name'], E['dash']['parent']) for st in E['dash']['strokes']]
    rig = SE.rig_subtree(S['layout']) if hasattr(SE, 'rig_subtree') else set()
    rs = [n for n in names if n in rig]
    out = {}
    for f in range(S['render'].get('frame_start', 1), S['render'].get('frame_end', 1356) + 1):
        W = SE.world_matrices(S['layout'], anim, f, names)
        if rs:
            W.update(SE.composition_expected(S['layout'], anim, f, rs))
        for n, M in [(n, W[n]) for n in rend] + [(st, W[p]) for st, p in strokes if p in W]:
            if float(np.min(np.linalg.norm(M[:3, :3], axis=0))) < SCALE_EPS:
                out.setdefault(n, []).append(f)
    _TINY_CACHE[key] = out
    return out


def _runs(fr):
    r = []
    for x in fr:
        if r and x == r[-1][1] + 1: r[-1][1] = x
        else: r.append([x, x])
    return r


def scale_hide_check(D, S, E):
    import spec_eval as SE
    lay = S['layout']['objects']
    # (a) GEN scale curves = spec channels; never a hold at ~0
    spec_sc = {(c['owner'], c['index']): c for c in S['anim']['channels'] if c['owner_kind'] == 'OBJECT' and c['path'] == 'scale'}
    hold, differ, n = [], [], 0
    for o in D.d['objects']:
        if o['lib'] not in ('local', 'override'): continue
        for f in Dump.fcs(o):
            if f['path'] != 'scale' or f.get('vmin') is None: continue
            if f['vmax'] < SCALE_EPS:
                hold.append((o['name'], f['idx'])); continue
            if not (f['v_first'] < SCALE_EPS or f['v_last'] < SCALE_EPS or f['vmin'] < SCALE_EPS):
                continue
            n += 1
            c = spec_sc.get((E['instancers'].get(o['name'], o['name']), f['idx']))
            v = [k['co'][1] for k in c['keys']] if c else None
            if not c or f['nkeys'] != len(v) or any(abs(a - b) > 1e-6 for a, b in (
                    (f['vmin'], min(v)), (f['vmax'], max(v)), (f['v_first'], v[0]), (f['v_last'], v[-1]))):
                differ.append((o['name'], f['idx']))
    # (b) per frame: tiny => render-hidden by its carrier
    plan = SE.hide_plan(S['u1-hide-render'], S['assets'], S['sets'], E['dash'], sorted(E['dict_members']))
    inst = {m: v['instancer'] for m, v in E['movers'].items()}

    def carrier(x):
        if x in plan['keyed'] or x not in lay: return x
        p = x
        while p:
            if p in inst: return inst[p]
            p = lay[p]['parent']
        return None
    tiny = tiny_frames(S, E)
    vis = {}
    for x, frs in tiny.items():
        c = carrier(x); runs = plan['keyed'].get(c, []) if c else []
        bad = [f for f in frs if not SE.in_runs(runs, f)]
        if bad: vis[x] = dict(carrier=c, visible_while_tiny=_runs(bad))
    ok = not hold and not differ and not vis
    ev = dict(objects_ever_tiny=len(tiny), tiny_object_frames=sum(map(len, tiny.values())),
              visible_while_tiny=vis or 'none', held_at_zero=hold or 'none',
              gen_scale_curves_vs_spec='%d near-zero curves equal spec' % n if not differ else differ)
    return ok, ev


def global_checks(D, S, E):
    out = []
    baked = []
    for o in D.d['objects']:
        if o['lib'] not in ('local', 'override'): continue
        for f in Dump.fcs(o) + Dump.fcs(o, 'data'):
            if f.get('max_consec_frame_keys', 0) > 3 and f['path'] != 'hide_render':
                baked.append((o['name'], f['path'], f['idx'], f['max_consec_frame_keys']))
    for f in ((D.d['scene'].get('anim') or {}).get('fcurves') or []):
        if f.get('max_consec_frame_keys', 0) > 3:
            baked.append(('scene', f['path'][:60], f['idx'], f['max_consec_frame_keys']))
    out.append(('G-BAKED no per-frame baked keys on editable objects or scene look props', not baked, baked[:10] or 'none'))
    ok_sh, ev_sh = scale_hide_check(D, S, E)
    out.append(('G-SCALEHIDE every frame an object renders at <1e-3 world scale it is render-hidden (absence = hide_render; '
                'grow/shrink allowed); GEN scale keys = spec', ok_sh, ev_sh))
    vp = [o['name'] for o in D.d['objects'] if o['lib'] in ('local', 'override')
          and any(f['path'] == 'hide_viewport' for f in Dump.fcs(o))]
    out.append(('G-VIEWPORT hide_viewport never keyed', not vp, vp or 'none'))
    sign = 'Instance | B007 | On the back bench'
    e = D.editable(sign); sc = [f for f in Dump.fcs(e) if f['path'] == 'scale'] if e else []
    hr = [f for f in Dump.fcs(e) if f['path'] == 'hide_render'] if e else []
    ok = bool(e) and all(f['v_last'] >= 0.999 for f in sc) and all(f['v_last'] == 0 for f in hr)
    out.append(('G-SIGN LANGUAGE MODELS sign present at the end (scale 1, not render-hidden)', ok,
                dict(scale_last=[f['v_last'] for f in sc], hide_last=[f['v_last'] for f in hr])))
    try:
        import spec_eval as SE
        a = S['assets']; dash = E['dash']
        plan = SE.hide_plan(S['u1-hide-render'], a, S['sets'], dash, sorted(E['dict_members']))
        miss = []
        for n in plan['keyed']:
            ee = D.editable(n)
            if ee is None or not [f for f in Dump.fcs(ee) if f['path'] == 'hide_render']:
                miss.append(n)
        out.append(('G-HIDE every planned hide_render carrier is keyed (%d)' % len(plan['keyed']), not miss, miss or 'all keyed'))
    except Exception as ex:
        out.append(('G-HIDE hide plan', False, 'could not compute plan: %r' % ex))
    inst = (D.d.get('instances_by_instancer') or {}).get(str(S['render']['frame_end']), {})
    noinst = [i for i in E['instancers'] if not inst.get(i)]
    out.append(('G-INSTANCE every instancer empty yields evaluated instances at the last frame', not noinst,
                noinst or {k: inst[k] for k in E['instancers']}))
    st = D.d.get('build_stamp') or {}
    out.append(('G-STAMP builder stamp present with verify result', 'verify' in st, list(st)[:6]))
    return out


def new_rows(D, S, E):
    known = set(S['layout']['objects']) | set(E['instancers']) | {E['dict_control'], S['camera']['rig']['controller']} \
        | {s['name'] for s in E['dash']['strokes']}
    cam_base = S['camera']['rig']['controller'].split('|')[0].strip() + ' |'
    ovr = D.d.get('overrides') or {}
    rows = []
    for o in D.d['objects']:
        if o['lib'] not in ('local', 'override') or o['name'] in S['layout']['objects']:
            continue
        if o['name'] in E['instancers']:
            role = 'instancer'
        elif o['name'] in known or o['name'].startswith(cam_base):
            role = 'control/rig'
        elif o['lib'] == 'override' and bn((ovr.get(o['name']) or {}).get('reference_lib')) in (
                bn(E['props_lib']), bn(E['dict_lib'])):
            role = 'override of a library object not in the FIX1 layout (library rig helper?)'
        else:
            role = 'UNPLANNED'
        rows.append(dict(name=o['name'], type=o['type'], lib=o['lib'],
                         role=role,
                         constraints=[x[0] for x in o.get('constraints', [])],
                         modifiers=[x[0] for x in o.get('modifiers', [])],
                         fcurves=len(Dump.fcs(o)), drivers=len(Dump.drivers(o.get('anim')))))
    return rows


# ------------------------------------------------------------------ re-list
def relist(S, E, INV, REV, D=None):
    CI = chan_index(S)
    rev = {r['id']: r for r in REV}
    fix1 = J('unit1-inventory/inv_method/dump-FIX1.json')
    par = {o['name']: o['parent'] for o in fix1['objects'] if o['lib'] == 'local'}

    def top(n):
        k = 0
        while par.get(n) and k < 60: n = par[n]; k += 1
        return n
    members = collections.defaultdict(list)
    for n in E['objects']:
        members[top(n)].append(n)
    rows = []
    for it in INV['items']:
        root = it['item']; mem = members.get(root, [])
        cons = collections.Counter(E['objects'][m]['how'] for m in mem)
        r = dict(id=it['ID'], kind='item', name=root, old_verdict=rev.get(it['ID'], {}).get('verdict'),
                 old_fix=rev.get(it['ID'], {}).get('fix'), objects_old=it['objects'], objects_mapped=len(mem),
                 construction=dict(cons), status='mapped' if root in E['objects'] and len(mem) == it['objects'] else
                 ('NO COUNTERPART' if root not in E['objects'] else 'PARTIAL (%d of %d objects)' % (len(mem), it['objects'])))
        if D is not None:
            res = [(m,) + check_object(D, m, E['objects'][m]) for m in mem]
            bad = [(m, ev) for m, ok, ev in res if not ok]
            r['gen'] = dict(checked=len(res), failed=len(bad), first_fails=bad[:5])
        rows.append(r)
    for a in INV['animations']:
        m = map_anim(a, S, E, CI)
        r = dict(id=a['ID'], kind='animation', name='%s · %s' % (a['owner'], a['property']), item=a['item_id'],
                 old_method=a['method'], old_keys=a['keys'], old_verdict=rev.get(a['ID'], {}).get('verdict'),
                 old_fix=rev.get(a['ID'], {}).get('fix'), **m)
        r['checks'] = [list(c) for c in m['checks']]
        if D is not None:
            res = [(c,) + run_check(D, c) for c in m['checks']]
            r['gen'] = dict(checked=len(res), failed=sum(1 for c, ok, ev in res if not ok),
                            evidence=[[c[0], ok, ev] for c, ok, ev in res])
        rows.append(r)
    for x in REV:
        if x['kind'] != 'scene': continue
        how, key = SCENE_MAP.get(x['id'], (None, None))
        r = dict(id=x['id'], kind='scene', name=x['name'], old_verdict=x['verdict'], old_fix=x.get('fix'),
                 construction=how, status='mapped' if how else 'NO COUNTERPART')
        if D is not None and key:
            ok, ev = scene_check(D, key, S); r['gen'] = dict(checked=1, failed=0 if ok else 1, evidence=ev)
        rows.append(r)
    return rows


# ------------------------------------------------------------------ self-test: synthetic GEN dump from the spec
def synth_dump(S, E):
    objs = []; dr = S['dictionary_rig']

    def ob(name, lib='local', typ='EMPTY', **kw):
        o = dict(name=name, type=typ, lib=lib, constraints=[], modifiers=[], anim=None, data={'kind': typ})
        o.update(kw); objs.append(o); return o

    def fc(path, idx, nkeys, vmin=0.0, vmax=1.0, consec=1, first=None, last=None):
        return dict(path=path, idx=idx, nkeys=nkeys, max_consec_frame_keys=consec, vmin=vmin, vmax=vmax,
                    v_first=vmin if first is None else first, v_last=vmax if last is None else last)
    libp = {'set': 'linked://../kit/workshop_set.blend', 'props': 'linked://../unit1-build/assets/u1_props.blend',
            'dict': 'linked://../kit/assets/dictionary.blend', 'desk': 'linked://../kit/assets/desk_words.blend'}
    for n, c in E['objects'].items():
        if c['edit'] == 'removed': continue
        L = {'workshop_set.blend': libp['set'], 'u1_props.blend': libp['props'], 'dictionary.blend': libp['dict'],
             'desk_words.blend': libp['desk']}.get(bn(c['lib']))
        if c['edit'] in ('none', 'instancer') or c['how'].startswith('linked set'):
            ob(n, L)
        elif c['edit'] == 'override':
            ob(n, L); ob(n, 'override')
        elif c['edit'] == 'local':
            ob(n, 'local', 'CAMERA', constraints=[['TRACK_TO', 'Track', None, 1, False]])
    for ins, root in E['instancers'].items():
        m = E['movers'][root]
        ob(ins, data={'kind': 'EMPTY', 'instance_collection': [m['coll'], 'linked:' + m['lib']]})
    ob(E['dict_control'], 'override')
    ob(S['camera']['rig']['controller'])
    for s in E['dash']['strokes']:
        ob(s['name'], typ='CURVE', anim={'fcurves': [fc('modifiers["Ink dash"]["Socket_7"]', 0, 2)]})
    by = collections.defaultdict(list)
    for o in objs: by[o['name']].append(o)

    def ed(n):
        return [o for o in by[n] if o['lib'] in ('local', 'override')][0]

    def add_fc(n, f, where='object'):
        e = ed(n)
        if where == 'object':
            e['anim'] = e['anim'] or {}; e['anim'].setdefault('fcurves', []).append(f)
        else:
            e['data'].setdefault('anim', {}); e['data']['anim'].setdefault('fcurves', []).append(f)
    scene_fc = []
    CI = chan_index(S)
    for a in J('unit1-inventory/INV-METHOD-U1.json')['animations']:
        for c in map_anim(a, S, E, CI)['checks']:
            k = c[0]
            if k == 'fcurve':
                e = ed(c[1])
                have = [x for x in ((e.get('anim') or {}).get('fcurves') or []) if x['path'] == c[2] and x['idx'] == c[3]]
                if not have: add_fc(c[1], fc(c[2], c[3], c[4], 0.0, 1.0, 1, 0.0, 1.0))
            elif k == 'scene_fcurve':
                if not [x for x in scene_fc if x['path'].endswith('["%s"]' % c[1])]:
                    scene_fc.append(fc('view_layers["ViewLayer"]["%s"]' % c[1], 0, c[2]))
            elif k == 'constraint':
                e = ed(c[1]); e['constraints'].append([c[2], c[2], None, 1, False])
            elif k in ('driver',):
                e = ed(c[1]); e['anim'] = e['anim'] or {}; e['anim'].setdefault('drivers', []).append({'path': 'x'})
            elif k == 'sk_driver':
                e = ed(c[1]); e['data'].setdefault('shape_keys', {'anim': {'drivers': [{'path': 'key_blocks'}]}})
            elif k == 'data_driver':
                e = ed(c[1]); e['data'].setdefault('anim', {}).setdefault('drivers', []).append({'path': c[2]})
            elif k == 'exposed_channel':  # synthetic = what kit/rigs.expose_data_channel builds
                _, n, opath, dpath, keys = c
                xs = [k_['co'][0] for k_ in keys]; ys = [k_['co'][1] for k_ in keys]
                f = fc(opath, 0, len(keys), min(ys), max(ys), 1, ys[0], ys[-1]); f['span'] = [min(xs), max(xs)]
                if any(x['path'] == opath for x in ((ed(n).get('anim') or {}).get('fcurves') or [])): continue  # one per channel
                add_fc(n, f)
                ed(n)['data'].setdefault('anim', {}).setdefault('drivers', []).append(
                    {'path': dpath, 'idx': 0, 'type': 'AVERAGE', 'expr': '0.0', 'vars': [['v', 'SINGLE_PROP', [n]]]})
    import spec_eval as SE
    plan = SE.hide_plan(S['u1-hide-render'], S['assets'], S['sets'], E['dash'], sorted(E['dict_members']))
    for n in plan['keyed']:
        e = ed(n); e['anim'] = e['anim'] or {}
        last = 0.0
        e['anim'].setdefault('fcurves', []).append(fc('hide_render', 0, 3, 0.0, 1.0, 1, 1.0, last))
    # scale curves in the synthetic GEN carry the spec's own key summary (as a real build does; G-SCALEHIDE (a))
    spec_sc = {(c['owner'], c['index']): c for c in S['anim']['channels'] if c['owner_kind'] == 'OBJECT' and c['path'] == 'scale'}
    for o in objs:
        if o['lib'] not in ('local', 'override'): continue
        for f in ((o.get('anim') or {}).get('fcurves') or []):
            c = spec_sc.get((E['instancers'].get(o['name'], o['name']), f['idx'])) if f['path'] == 'scale' else None
            if c:
                v = [k['co'][1] for k in c['keys']]
                f.update(nkeys=len(v), vmin=min(v), vmax=max(v), v_first=v[0], v_last=v[-1])
    sign = ed('Instance | B007 | On the back bench')
    for f in sign['anim']['fcurves']:
        if f['path'] == 'scale': f['v_last'] = 1.0
    rj = S['render']
    d = dict(objects=objs, scene=dict(res=rj['resolution'] + [100], fps=rj['fps'], view_transform=rj['view_transform'],
                                      cycles=dict(rj['fix1_cycles']), world=rj['world']['name'], handlers={},
                                      anim={'fcurves': scene_fc}),
             world=dict(color=rj['world']['color'] + [1.0]),
             fonts=[dict(name='Lora Bold', path='//../fonts/Lora_700Bold.ttf', packed=False)], texts=[],
             materials={'CRT | Putty': dict(lib=libp['set']), 'Paper': dict(lib=libp['props'])},
             sequencer=[dict(packed=False) for _ in S['sound']['strips']],
             instances_by_instancer={str(rj['frame_end']): {i: 3 for i in E['instancers']}},
             build_stamp={'verify': {}})
    return d


def summarize(rows, glob=None):
    c = collections.Counter(r['status'] if not r['status'].startswith('PARTIAL') else 'PARTIAL' for r in rows)
    gf = sum(1 for r in rows if r.get('gen', {}).get('failed'))
    return dict(rows=len(rows), by_kind=dict(collections.Counter(r['kind'] for r in rows)), status=dict(c),
                gen_rows_failed=gf, global_failed=[g[0] for g in (glob or []) if not g[1]])


def selftest(S, E, INV, REV):
    """Checks must pass a known-good synthetic dump and fail each known-bad mutation."""
    good = synth_dump(S, E)
    rows = relist(S, E, INV, REV, Dump(good)); glob = global_checks(Dump(good), S, E)
    res = [('synthetic good dump: 0 row fails, 0 global fails', summarize(rows, glob)['gen_rows_failed'] == 0
            and not summarize(rows, glob)['global_failed'], summarize(rows, glob))]

    def mutate(desc, fn, expect_id=None, expect_global=None):
        d = copy.deepcopy(good); fn(d)
        rr = relist(S, E, INV, REV, Dump(d)); gg = global_checks(Dump(d), S, E)
        failed_ids = [r['id'] for r in rr if r.get('gen', {}).get('failed')]
        gfail = [g[0] for g in gg if not g[1]]
        hit = (expect_id is None or expect_id in failed_ids) and (expect_global is None or any(expect_global in g for g in gfail))
        res.append(('known-bad caught: ' + desc, hit, dict(failed_ids=failed_ids[:8], global_failed=gfail)))

    def obj(d, n, lib=('local', 'override')):
        return [o for o in d['objects'] if o['name'] == n and o['lib'] in lib][0]

    def bake(d):
        f = [x for x in obj(d, 'DW | WORDS')['anim']['fcurves'] if x['path'] == 'location'][0]; f['max_consec_frame_keys'] = 36
    mutate('Words arc baked per frame again (A009)', bake, 'A009', 'G-BAKED')
    mutate('CRT Putty look key missing (A006)', lambda d: d['scene']['anim']['fcurves'].__delitem__(
        [i for i, f in enumerate(d['scene']['anim']['fcurves']) if 'CRT | Putty|Map Range|3' in f['path']][0]), 'A006')
    def set_local(d):
        o = [o for o in d['objects'] if o['name'] == 'Atelier • room'][0]; o['lib'] = 'local'
    mutate('workshop room built in-file again (I29)', set_local, 'I29')
    def no_inst(d):
        d['instances_by_instancer'][str(S['render']['frame_end'])]['Instance | B008 | Tray • drop'] = 0
    mutate('tray instancer yields no instances', no_inst, None, 'G-INSTANCE')
    def sign_shrinks(d):
        for f in obj(d, 'Instance | B007 | On the back bench')['anim']['fcurves']:
            if f['path'] == 'scale': f['v_last'] = 0.0
    mutate('LANGUAGE MODELS sign shrinks away again', sign_shrinks, None, 'G-SIGN')
    def cam_keys(d):
        o = obj(d, S['camera']['object']); o['anim'] = {'fcurves': [dict(path='location', idx=0, nkeys=174,
                                                                          max_consec_frame_keys=58, vmin=0, vmax=1, v_first=0, v_last=1)]}
    mutate('camera keyed per frame again (A079)', cam_keys, 'A079', 'G-BAKED')
    def dash_back(d):
        d['objects'].append(dict(name='B005 | Alternative 1.1', type='CURVE', lib='override', constraints=[], modifiers=[], anim=None, data={}))
    mutate('old dash object present again (A033)', dash_back, 'A033')
    def leaf_driver_gone(d):
        o = obj(d, 'B002 | turning leaf 1'); o['data'].pop('shape_keys', None)
    mutate('leaf shape-key driver missing (A013)', leaf_driver_gone, 'A013')
    # U1-RECHECK-A031 known-bads: exposed curve channel whose driver is gone, keys left on the curve data unread
    def stroke_driver_gone(d):
        o = obj(d, 'B004 | A single idea'); o['data']['anim']['drivers'] = []
        o['data']['anim'].setdefault('fcurves', []).append(dict(path='bevel_factor_end', idx=0, nkeys=2, max_consec_frame_keys=1,
                                                               vmin=0.0, vmax=1.0, v_first=0.0, v_last=1.0, span=[531, 623]))
    mutate('stroke reveal driver removed, keys left on curve data (A031)', stroke_driver_gone, 'A031')
    def echo_keys_unread(d):
        o = obj(d, 'Echo | fork')
        o['data']['anim'].setdefault('fcurves', []).append(dict(path='bevel_factor_end', idx=0, nkeys=2, max_consec_frame_keys=1,
                                                               vmin=0.0, vmax=1.0, v_first=0.0, v_last=1.0, span=[756, 768]))
    mutate('Echo keys left on curve data under its driver (exposed channel)', echo_keys_unread, 'A049')
    def ray_reads_other(d):
        o = obj(d, 'Ray.003'); o['data']['anim']['drivers'][0]['vars'] = [['v', 'SINGLE_PROP', ['Ray']]]
    mutate('Ray.003 driver reads another object (exposed channel)', ray_reads_other, 'A066')
    def fwn_keys_wrong(d):
        o = obj(d, 'From words to numbers')
        [f for f in o['anim']['fcurves'] if f['path'] == '["data|bevel_factor_start|0"]'][0]['span'][1] += 6
    mutate('From words to numbers start keys differ from spec (exposed channel)', fwn_keys_wrong, 'A024')
    def hide_gone(d):
        o = obj(d, 'DW | ENGLISH'); o['anim']['fcurves'] = [f for f in o['anim']['fcurves'] if f['path'] != 'hide_render']
    mutate('ENGLISH instancer lost its hide_render keys', hide_gone, None, 'G-HIDE')
    def scale_hide(d):
        o = obj(d, 'DW | NUMBERS'); o['anim']['fcurves'].append(dict(path='scale', idx=0, nkeys=2, max_consec_frame_keys=1,
                                                                       vmin=1e-4, vmax=1e-4, v_first=1e-4, v_last=1e-4))
    mutate('absence by 1e-4 scale again', scale_hide, None, 'G-SCALEHIDE')
    def legit_grow_shrink(d):
        c = [c for c in S['anim']['channels'] if c['owner'] == 'B004 | Prompt card' and c['path'] == 'scale']
        o = obj(d, 'B004 | Prompt card'); o['anim'] = o['anim'] or {}
        for ch in c:
            v = [k['co'][1] for k in ch['keys']]
            o['anim'].setdefault('fcurves', []).append(dict(path='scale', idx=ch['index'], nkeys=len(v), max_consec_frame_keys=1,
                                                            vmin=min(v), vmax=max(v), v_first=v[0], v_last=v[-1]))
    dg = copy.deepcopy(good); legit_grow_shrink(dg)
    gl = [g for g in global_checks(Dump(dg), S, E) if g[0].startswith('G-SCALEHIDE')][0]
    res.append(('legit card grow+shrink (1e-4 -> 1 -> 1e-4, parts render-hidden while tiny) PASSES G-SCALEHIDE', gl[1], gl[2]))
    S4 = copy.deepcopy(S)
    S4['u1-hide-render']['objects']['B004 | A single idea']['hidden_runs'][0][1] = 505
    for ch in S4['u1-hide-render']['objects']['B004 | A single idea']['channels']:
        if ch['path'] == 'hide_render':
            for k in ch['keys']:
                if k['co'][0] == 511: k['co'][0] = 506
    try:
        gl4 = [g for g in global_checks(Dump(good), S4, expected(S4)) if g[0].startswith('G-SCALEHIDE')][0]
        hit = (not gl4[1]) and 'B004 | A single idea' in str(gl4[2])
    except AssertionError as ex:
        gl4 = (None, None, 'hide_plan refused the mutated spec: %r' % (ex,)); hit = False
    res.append(('known-bad caught: card text visible while card still ~0 scale (f506-510) -> G-SCALEHIDE', hit, gl4[2]))
    def packed(d):
        d['sequencer'][0]['packed'] = True
    mutate('audio packed again (S10)', packed, 'S10')
    def flat(d):
        o = obj(d, 'Direction | head'); o['anim']['fcurves'].append(dict(path='rotation_euler', idx=0, nkeys=2,
                                                                          max_consec_frame_keys=1, vmin=0.0, vmax=0.0, v_first=0, v_last=0))
    mutate('flat keyed channel again (S11)', flat, 'S11')
    # mapping must flag a row whose construction vanished from the spec
    S2 = copy.deepcopy(S)
    S2['anim']['channels'] = [c for c in S2['anim']['channels'] if not (c['owner'] == 'Direction | head' and c['path'] == 'scale')]
    S2['anim']['static'] = [c for c in S2['anim']['static'] if not (c['owner'] == 'Direction | head' and c['path'] == 'scale')]
    r2 = {r['id']: r['status'] for r in relist(S2, expected(S2), INV, REV)}
    res.append(('known-bad caught: Direction head scale channel missing from spec -> A023 NO COUNTERPART',
                r2.get('A023') == 'NO COUNTERPART', r2.get('A023')))
    S3 = copy.deepcopy(S)
    S3['look']['params'] = [p for p in S3['look']['params'] if p['owner'] != 'Ember']
    r3 = {r['id']: r['status'] for r in relist(S3, expected(S3), INV, REV)}
    res.append(('known-bad caught: Ember look param missing from spec -> A062 NO COUNTERPART',
                r3.get('A062') == 'NO COUNTERPART', r3.get('A062')))
    return res


def write_md(path, title, meta, rows, glob, newr, sess, st):
    L = ['# %s' % title, '', meta, '']
    sm = summarize(rows, glob)
    L += ['**Rows:** %d (%s). **Status:** %s. **GEN-checked rows failing:** %s.' % (
        sm['rows'], ', '.join('%s %d' % kv for kv in sm['by_kind'].items()),
        ', '.join('%s %d' % kv for kv in sm['status'].items()), sm['gen_rows_failed'] if glob is not None else 'n/a (dry run)'), '']
    if sess:
        L += ['## Sessions (evidence the builder inputs exist)', '', '| Log | OK | Marks | First fail lines |', '|---|---|---|---|']
        for s in sess:
            L.append('| %s | %s | %s | %s |' % (s['log'], 'yes' if s['all_ok'] else '**no**',
                                                ', '.join(('%s' if v else '~~%s~~') % k for k, v in s['marks'].items()),
                                                '<br>'.join(x.replace('|', '/') for x in s['first_fail_lines'])))
        L.append('')
    if st:
        L += ['## Self-test of the GEN checks (synthetic good dump + known-bad mutations)', '']
        for d, ok, ev in st:
            L.append('- %s %s' % ('PASS' if ok else '**FAIL**', d))
        L.append('')
    if glob is not None:
        L += ['## Global checks on GEN', '']
        for d, ok, ev in glob:
            L.append('- %s %s — %s' % ('PASS' if ok else '**FAIL**', d, str(ev)[:200]))
        L.append('')
    L += ['## Every old row → new construction', '', '| ID | Kind | Thing | Old verdict (fix) | New construction | Status | GEN |',
          '|---|---|---|---|---|---|---|']
    for r in rows:
        cons = r.get('construction')
        if isinstance(cons, dict):
            cons = '; '.join('%s ×%d' % kv for kv in cons.items())
        g = r.get('gen')
        gs = '' if g is None else ('PASS' if not g['failed'] else '**FAIL** %s' % str(g.get('first_fails') or
                                                                                    [e for e in g.get('evidence', []) if not e[1]] or g.get('evidence'))[:160])
        L.append('| %s | %s | %s | %s%s | %s | %s | %s |' % (
            r['id'], r['kind'], str(r['name']).replace('|', '/'), r.get('old_verdict'),
            ' (%s)' % r['old_fix'] if r.get('old_fix') else '', str(cons or r.get('note', '')).replace('|', '/'),
            r['status'] if r['status'] == 'mapped' else '**%s**' % r['status'], gs.replace('|', '/')))
    if newr is not None:
        L += ['', '## NEW rows in GEN (not in the old list) — need the method review', '',
              '| Object | Type | Lib | Role | Constraints | Modifiers | F-curves | Drivers |', '|---|---|---|---|---|---|---|---|']
        for n in newr:
            L.append('| %s | %s | %s | %s | %s | %s | %d | %d |' % (n['name'].replace('|', '/'), n['type'], n['lib'],
                                                                 n['role'], n['constraints'], n['modifiers'], n['fcurves'], n['drivers']))
    open(path, 'w').write('\n'.join(L) + '\n')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dump', help='dump-GEN.json written by dump_gen.py')
    a = ap.parse_args()
    S = spec_all(); E = expected(S)
    INV = J('unit1-inventory/INV-METHOD-U1.json'); REV = J('unit1-inventory/REV-INV-U1.json')
    sess = session_status()
    st = selftest(S, E, INV, REV)
    D = Dump(J(a.dump)) if a.dump else None
    rows = relist(S, E, INV, REV, D)
    glob = global_checks(D, S, E) if D else None
    newr = new_rows(D, S, E) if D else None
    obj_cov = collections.Counter(c['how'] for c in E['objects'].values())
    sm = summarize(rows, glob)
    out = dict(job='INV-U1-RECHECK', mode='gen' if D else 'dry', target='unit1-final/Atelier-Ravi-GEN.blend',
               dump=a.dump, summary=sm, objects_by_construction=dict(obj_cov), objects_total=len(E['objects']),
               sessions=sess, selftest=[[d, ok, ev] for d, ok, ev in st],
               global_checks=[[d, ok, ev] for d, ok, ev in glob] if glob else None, new_rows=newr, rows=rows)
    tag = 'GEN' if D else 'DRY'
    json.dump(out, open(os.path.join(HERE, 'RECHECK-%s.json' % tag), 'w'), indent=1, default=str)
    meta = ('INV-U1-RECHECK · %s · target `unit1-final/Atelier-Ravi-GEN.blend` · old list INV-METHOD-U1 (FIX1) + REV-INV-U1 '
            'verdicts · spec `unit1-build/spec`' % ('GEN dump ' + a.dump if D else 'dry run (spec + session logs, no GEN dump)'))
    write_md(os.path.join(HERE, 'RECHECK-%s.md' % tag), 'Section Zero · Unit 1 · re-list against the generated file',
             meta, rows, glob, newr, sess, st)
    nst = sum(1 for d, ok, ev in st if not ok)
    nomap = [r['id'] for r in rows if r['status'] != 'mapped']
    print('RECHECK %s rows %d status %s no-counterpart %s selftest %d/%d%s' % (
        tag, len(rows), sm['status'], nomap or 'none', len(st) - nst, len(st),
        '' if not D else ' gen-row-fails %d global-fails %s new-rows %d (unplanned %d)' % (
            sm['gen_rows_failed'], sm['global_failed'] or 'none', len(newr), sum(1 for n in newr if n['role'] == 'UNPLANNED'))))
    print('objects by construction:', dict(obj_cov))
    ok = nst == 0 and (not D or (sm['gen_rows_failed'] == 0 and not sm['global_failed']))
    print('RECHECK %s %s' % (tag, 'PASS' if ok and not nomap else 'FAIL'))
    sys.exit(0 if ok and not nomap else 1)


if __name__ == '__main__':
    main()
