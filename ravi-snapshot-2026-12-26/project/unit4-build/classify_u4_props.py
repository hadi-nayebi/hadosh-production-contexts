"""U4-ASSETS classifier (plain Python, no Blender): v3 dump -> group membership.

Port of the Unit 3 rule in unit3-build/extract_spec_u3.py (census membership,
never collection name alone) + the exclusion rule of extract_u3_props.py,
adapted to the Unit 4 v3 hierarchy. Writes:
  unit4-build/assets/groups.json         (contract for U4-SPEC-FILL assets.json)
  unit4-build/assets/u4-props-census.json (every v3 object: where it went, why)
extract_u4_props.py (Blender) imports `classify()` from here, so the session
uses exactly the rule this file writes down.

Run: render-slot/cpulock --job U4-ASSETS -- nice -n 15 python3 unit4-build/classify_u4_props.py
"""
import collections
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..'))
DUMP = os.path.join(HERE, 'dump')
OUTDIR = os.path.join(HERE, 'assets')
SRC_SHA = 'e6ecc3aafe98557c0d0aa69472a14cc98b487729cd687cd3354fb0f38dc24901'

SET_COLLS = {'00  •  Camera & light', '01  •  Atelier', '02  •  Cherry workbench',
             '03  •  Brush jar', '05  •  Terminal & keyboard', '10  •  B008   /   Ceramic tray'}
DICT_COLL = '04  •  B001–02   /   English dictionary'

# --- kit-built objects (kit/arrow_layer.py refusal names + leader_rig ends) ---
_ARROW_RIG = re.compile(r'^(Vector|Length|Head|Shaft) \| ')       # arrow_layer.arrow_names (map)
_HIST_RIG = re.compile(r'^(History vector|History length|History head|Rod) \| ')  # arrow_names (history)
GRID_ROOTS = ('Grid \u2022 size and history', 'Grid \u2022 divisions')  # arrow_layer.V6_GRID_ROOTS
# grid parts that are NOT story props (kit master grid replaces them; U3 precedent):
GRID_PARTS = {'Grid \u2022 size and history', 'Major axis', 'Major axis.001',
              'Porcelain pin.032', 'Porcelain pin.033'}
# grid-root children kept as story props, re-parented onto the 03.02 origin (U3 precedent)
GRID_STORY_KIDS = ('History axis', 'Size axis', 'Origin')
LEADER_ROOT = re.compile(r'^(Leader \| |B039 \| Fine leader |B035 \| Tether$)')
HUB_NAME = 'Hub | tray'


def coll(o):
    c = o['collections']
    return c[0][0] if c else 'Scene Collection'


def load():
    inv = json.load(open(os.path.join(DUMP, 'dump-v3.json')))
    ev = json.load(open(os.path.join(DUMP, 'v3.json')))
    return inv, ev


def visibility(inv, ev):
    F1 = ev['n_frames']
    NK = len(ev['keys'])
    kidx = {n: i for i, n in enumerate(ev['keys'])}
    mw = np.memmap(os.path.join(DUMP, 'v3.mw.f32'), dtype=np.float32, mode='r').reshape(F1, NK, 12)
    pres = np.memmap(os.path.join(DUMP, 'v3.pres.u8'), dtype=np.uint8, mode='r').reshape(F1, NK)
    vis = {}
    for o in inv['objects']:
        n = o['name']
        if n not in kidx:
            vis[n] = None
            continue
        i = kidx[n]
        p = np.asarray(pres[:, i]) > 0
        m = np.asarray(mw[:, i, :], dtype=np.float64).reshape(F1, 3, 4)
        ws = np.linalg.norm(m[:, :, :3], axis=1).max(axis=1)
        v = p & (ws > 1e-3)
        vis[n] = (int(v.sum()), int(np.flatnonzero(v)[0]) + 1 if v.any() else None)
    return vis


def set_census():
    sys.path.insert(0, os.path.join(ROOT, 'kit'))
    import blend_census
    return set(blend_census.census(os.path.join(ROOT, 'kit/workshop_set.blend'))['objects'])


def composite_unseen_collections(inv):
    """collection -> layer names, for collections excluded from every view layer the composite shows.

    Shown layers: the Render Layers node feeding the Composite directly, or through a MIX whose Fac
    is a constant (no fcurves on the compositor action) -- Fac 0 shows input 1, Fac 1 input 2."""
    sc = inv['scene']
    det = sc['compositor_nodes']['detail']
    nodes = {n['name']: n for n in det['nodes']}
    fcs = ((sc['compositor_nodes'].get('anim') or {}).get('fcurves')) or []
    assert not fcs, ('compositor is animated: shown-layer rule needs the keys', len(fcs))
    into = {(l[2], l[3]): l[0] for l in det['links']}
    comp = into[('Composite', 0)]
    if nodes[comp]['type'] == 'CompositorNodeRLayers':
        shown = {nodes[comp]['layer']}
    else:
        mx = nodes[comp]
        assert mx['type'] == 'CompositorNodeMixRGB' and mx['blend_type'] == 'MIX', mx['type']
        fac = mx['inputs'][0]
        assert fac[0] == 'Fac' and not fac[2] and fac[3] in (0.0, 1.0), ('Mix Fac not a constant 0/1', fac)
        src = into[(comp, 1 if fac[3] == 0.0 else 2)]
        assert nodes[src]['type'] == 'CompositorNodeRLayers', src
        shown = {nodes[src]['layer']}
    vlc = sc['view_layer_collections']
    out = {}
    for layer, rows in vlc.items():
        for path, excluded, _hidden in rows:
            c = path.split('/')[-1]
            if layer in shown and excluded:
                out.setdefault(c, []).append(layer)
    return {c: sorted(set(vlc) - shown) for c in out}


def kit_built(objs, kids):
    """name -> reason for every v3 object the GEN builds itself (never in the library)."""
    def desc(n):
        out, stack = [], [n]
        while stack:
            x = stack.pop()
            out.append(x)
            stack.extend(kids.get(x, []))
        return out
    why = {}
    for n in objs:
        if _ARROW_RIG.match(n) or _HIST_RIG.match(n):
            for d in desc(n):   # rig empties + their Shaft / Arrowhead.0NN cones
                why[d] = 'boat arrow rig %s (kit/arrow_layer builds it; build_arrows refuses the name carried in)' % n
        if LEADER_ROOT.match(n):
            for d in desc(n):   # leader root + thread / filament (+ Clear plate copy)
                why[d] = 'leader/tether %s (kit/leader_rig builds leaders.json items; carried copy would double)' % n
    for d in desc('Grid \u2022 divisions'):
        why[d] = 'v3 grid divisions (kit master grid instance replaces; arrow_layer.v6_grid_carried refuses)'
    for n in GRID_PARTS:
        why[n] = 'v3 grid part (axis bar / origin pin / grid root; kit master grid replaces, v6_grid_carried refuses)'
    if HUB_NAME in objs:
        why[HUB_NAME] = 'hub built by arrow_layer'
    # arrowheads hanging under an excluded rig are covered by desc(); any other
    # Arrowhead* belongs to a story axis (B036 speed axis, B045 size/speed) and is kept.
    return why


def classify():
    inv, ev = load()
    assert ev['sha256_before'] == SRC_SHA == ev['sha256_after'], 'dump not of the accepted v3'
    objs = {o['name']: o for o in inv['objects']}
    assert len(objs) == inv['counts']['objects'] == 1376, (len(objs), inv['counts'])
    kids = collections.defaultdict(list)
    for n, o in objs.items():
        if o['parent']:
            kids[o['parent']].append(n)
    vis = visibility(inv, ev)
    census = set_census()
    excl = kit_built(objs, kids)

    def ever(n):
        return bool(vis[n] and vis[n][0])

    leftover = {n for n, o in objs.items() if not ever(n)
                and (coll(o)[:2] in ('06', '07', '08')
                     or (coll(o) in SET_COLLS and n not in census))}
    # Objects living only in a view layer the composite never shows (v3: 'Under the prints',
    # Mix input 2 at constant Fac 0, compositor action with no fcurves) never reach the picture.
    unseen_colls = composite_unseen_collections(inv)
    leftover |= {n for n, o in objs.items() if coll(o) in unseen_colls and not ever(n)}
    rows = {}
    for n, o in sorted(objs.items()):
        c = coll(o)
        if o['type'] == 'CAMERA':
            g, why = 'unit_camera', 'camera: built by the GEN camera rig (camera.json), never a prop'
        elif n in excl:
            g, why = 'excluded:kit_built', excl[n]
        elif (c in SET_COLLS or c[:2] == '06') and n in census:
            # census before leftover: the linked set carries these whatever v3 showed
            # (v3's own sign copy evaluates visible 0 frames; the GEN shows the set's sign)
            g, why = 'static_set', ('in kit/workshop_set.blend census: linked set, not copied '
                                    '(visible %d v3 frames)' % (vis[n][0] if vis[n] else 0))
        elif n in leftover and c in unseen_colls:
            g, why = 'deleted:leftover', ('only in view layer(s) the composite never shows (%s); collection %s '
                                          'excluded from the shown layer' % (unseen_colls[c], c))
        elif n in leftover:
            g, why = 'deleted:leftover', 'never visible in v3 (eval pres x world scale, 1962 frames) in %s' % c
        elif c == DICT_COLL:
            g, why = 'rigged_assets:dictionary', 'dictionary rig: sets.json rigged_assets (Unit 3 pattern), not u4_props'
        else:
            g, why = 'u4_props:' + c, 'story prop (kept in u4_props.blend)'
        rows[n] = dict(group=g, why=why, collection=c, type=o['type'], parent=o['parent'],
                       visible_frames=(vis[n][0] if vis[n] else 0),
                       first_visible=(vis[n][1] if vis[n] else None))
    # kept prop with a deleted/leftover parent would lose its picture
    bad = [n for n, r in rows.items() if r['group'].startswith('u4_props:') and r['parent']
           and rows[r['parent']]['group'].startswith('deleted')]
    assert not bad, ('kept prop with deleted parent', bad[:5])
    sign = rows.get('B007 | LANGUAGE MODELS')
    assert sign and sign['group'] == 'static_set', ('LANGUAGE MODELS sign must come from the linked set', sign)
    return inv, objs, rows


def animated_owners(inv):
    return {o['name'] for o in inv['objects'] if (o.get('anim') or {}).get('action')}


def look_prep(inv, keep):
    """Animated material inputs on materials with a kept user, keyed exactly as U3 look.json
    (extract_spec_u3: prop 'look|<mat>|<node>|<input>|<component>', alpha component 3 never a look
    param). The library prepares these (kit ensure_look_input) so the GEN never edits a linked
    material. Reads keys-v3.json (dumped keys of the accepted v3)."""
    keys = json.load(open(os.path.join(DUMP, 'keys-v3.json')))['actions']
    users = collections.defaultdict(set)
    for o in inv['objects']:
        if o['name'] in keep:
            for m in o['materials']:
                if m:
                    users[m].add(o['name'])
    owner = {}
    for mn, m in inv['materials'].items():
        for src in (m.get('anim'), (m.get('nodes') or {}).get('anim')):
            a = (src or {}).get('action')
            if a:
                owner[a] = mn
    params, alpha_nonflat, no_kept_user = [], [], set()
    for act, mn in sorted(owner.items()):
        for fc in keys.get(act, []):
            if 'nodes[' not in fc['path']:
                continue
            node = fc['path'].split('"')[1]
            inp = int(fc['path'].split('inputs[')[1].split(']')[0])
            if mn not in users:
                no_kept_user.add(mn)
                continue
            if fc['index'] == 3:
                vals = [k['co'][1] for k in fc['keys']]
                if any(v != 1.0 for v in vals):
                    alpha_nonflat.append([mn, node, inp])
                continue
            params.append(dict(owner=mn, node=node, input=inp, index=fc['index'],
                               prop='look|%s|%s|%d|%d' % (mn, node, inp, fc['index'])))
    return dict(params=params, materials=len({p['owner'] for p in params}),
                alpha_nonflat=alpha_nonflat, materials_no_kept_user=sorted(no_kept_user))


def main():
    inv, objs, rows = classify()
    anim = animated_owners(inv)
    groups = collections.defaultdict(list)
    for n, r in rows.items():
        groups[r['group']].append(n)
    agroups = {}
    for g, names in sorted(groups.items()):
        if g.startswith('u4_props:'):
            agroups[g] = dict(collection='U4 | ' + g.split(':', 1)[1].strip(), members=sorted(names),
                              animated=sorted(n for n in names if n in anim),
                              how='override hierarchy at the group root (local actions on overrides)')
    out = dict(
        _status='U4-ASSETS Dec 26 2026: group contract from the accepted v3 dump (classify_u4_props.py); '
                'U4-SPEC-FILL copies groups + animated_root into unit4-build/spec/assets.json verbatim',
        job='U4-ASSETS', library='unit4-build/assets/u4_props.blend', source_sha256=SRC_SHA,
        groups=agroups,
        animated_root=dict(collection='U4 | props',
                           groups=sorted(g for g, v in agroups.items() if v['animated']),
                           how='one override hierarchy at the asset root collection '
                               '(Unit 2 U2-BUILDER-DUP-OWNER precedent)'),
        rigged_assets_dictionary=sorted(groups.get('rigged_assets:dictionary', [])),
        excluded_kit_built=sorted(groups.get('excluded:kit_built', [])),
        notes=[
            'Z AXIS TWICE RISK: "B036 | Speed axis" (Spindle | inlay + Arrowhead) is the v3 Z axis, kept as a story '
            'prop: it stands at the hub (0.1, -0.58), grows f57-87, shrinks to 0.33 at f538, leaves f1326. A kit grid '
            'instance with z_axis true draws a second Z spindle at the same hub: U4-SPEC-FILL/GEN-INPUTS must pick one '
            '(v3 grid root leaves at f94).',
            'Camera-parented props B040, B040 | Photograph, Flash: parent cleared in the library, stored basis kept '
            '(U3 B033/Flash precedent); layout must re-parent them to the built camera by name.',
            'Not carried: 33 "Clear plate | *" copies in "Dissolve | linked surfaces" -- they exist only in view layer '
            '"Under the prints", which the composite never shows (Mix Fac constant 0, no compositor fcurves). GEN is '
            'one view layer.',
            'Leaders excluded from the library (kit/leader_rig builds leaders.json items): Leader | carrack/houseboat, '
            'B035 | Tether, B039 | Fine leader x13 with threads/filaments. Story order: declare a leader only where '
            'many word labels need it.',
            'Sign: v3 own copy of "B007 | LANGUAGE MODELS" evaluates visible 0 frames in v3 (against the standing rule); '
            'the GEN gets the sign from the linked kit/workshop_set.blend instance, never copied here.',
            'Prepared in-library: sz_fade=0 on all 459 kept objects + fade mix on all 127 kept materials (no U4 '
            'fades.json yet; Fac 0 = solid); look inputs per look_prep (U3 look.json prop rule). Arrow/leader '
            'materials (15, 2 arrow-only with fake user) ride the library for arrow_layer.resolve_material.',
            'Dictionary (39 objects) is rigged_assets (kit/assets/dictionary.blend), not u4_props.',
        ],
    )
    keep = {n for n, r in rows.items() if r['group'].startswith('u4_props:')}
    out['kept_with_excluded_parent'] = sorted(
        [n, rows[n]['parent'], rows[rows[n]['parent']]['group']] for n in keep
        if rows[n]['parent'] and rows[n]['parent'] not in keep)
    out['look_prep'] = look_prep(inv, keep)
    os.makedirs(OUTDIR, exist_ok=True)
    json.dump(out, open(os.path.join(OUTDIR, 'groups.json'), 'w'), indent=1, ensure_ascii=False)
    summary = {g: len(v) for g, v in sorted(groups.items())}
    census = dict(job='U4-ASSETS', source_sha256=SRC_SHA, objects=len(rows), summary=summary,
                  rule='every v3 object exactly once: u4_props:<collection> (in library) | static_set '
                       '(linked kit/workshop_set.blend) | rigged_assets:dictionary (sets.json) | unit_camera '
                       '(GEN camera rig) | excluded:kit_built (arrow_layer / leader_rig / kit grid) | '
                       'deleted:leftover (never visible in v3)',
                  rows=rows)
    json.dump(census, open(os.path.join(OUTDIR, 'u4-props-census.json'), 'w'), indent=1, ensure_ascii=False)
    print('U4 classify', json.dumps(summary, ensure_ascii=False))
    print('animated_root groups', out['animated_root']['groups'])


if __name__ == '__main__':
    main()
