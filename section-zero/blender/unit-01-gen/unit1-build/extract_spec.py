"""U1-SCENE-FROM-CODE: extract the layered Unit 1 spec (unit1-build/spec/*.json) from data already dumped.
Pure Python, no Blender. Read-only on every input. Design: unit1-build/DESIGN.md (layers 0-7).

Inputs
  unit1-inventory/inv_method/dump-FIX1.json  scene, sequencer, objects (static data, owners of every action)
  unit1-fix2/proof/dump-fix1.json            evaluated world matrices at f1,300,700,1016,1100,1356 + mpi
  unit1-fix2/keys-FIX1.json                  every F-curve key of FIX1, unrounded (read_keys.py)
  unit1-fix2/proof/set-map.json              LINK / OVERRIDE / LOCAL / MISMATCH / UNIT_CAMERA per object
  unit1-build/spec/sets.json                 RD-SET-U1 decision (static set, rigid movers, dictionary rig, unit_local)
  unit1-build/spec/dictionary_rig.json       U1-DICT-CONTROL (dictionary parts driven by control props)
  unit1-fix2/spec/u1-sign-keys.json          U1-SIGN-KEEP (which sign keys stay; handles taken from FIX1 + Blender auto recalc)
  unit1-fix2/spec/u1-dead-channels.json      U1-CLEAN-CHANNELS (omit, set static value)
  unit1-fix2/spec/U1-ARC-*.json              KIT-ARC-KEYS / U1-ARC-* sparse channels (kit/sparse_keys format)
  unit1-fix2/spec/U1-ARC-SIGN.json           (optional, when it lands) sparse sign channels, replaces the sign rule
  unit1-fix2/tray-sparse-keys.json           U1-TRAY-SPARSE
  unit1-fix2/cam-rig-keys.json               U1-CAM-RIG
  unit1-fix2/spec/u1-dash-strokes.json       U1-DASH-METHOD (12 dash curves -> 2 kit/ink_dash strokes)
  unit1-fix2/proof/u1-audio-kit.json         U1-AUDIO-KIT (kit/audio.build_unit_audio call, sample-identical)
Writes unit1-build/spec/{render,assets,layout,anim,look,camera,sound}.json and spec/INDEX.json (input hashes).
"""
import json, os, sys, hashlib, glob, math
import numpy as np

ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import sparse_keys as S  # noqa: E402

P = lambda *a: os.path.join(ROOT, *a)
OUT = P('unit1-build', 'spec')
IPO = {0: 'CONSTANT', 1: 'LINEAR', 2: 'BEZIER'}
F0, F1 = 1, 1356


def load(rel):
    return json.load(open(P(rel)))


def sha(rel):
    return hashlib.sha256(open(P(rel), 'rb').read()).hexdigest()[:16]


def k_from_fix1(k):
    return dict(co=[S.f32(k['co'][0]), S.f32(k['co'][1])], hl=[S.f32(x) for x in k['hl']],
                hr=[S.f32(x) for x in k['hr']], ipo=k['ipo'], h1=k['h1'], h2=k['h2'])


def k_from_list(k):
    """[frame, value, ipo_code, hlx, hly, hrx, hry(, easing)] -> sparse_keys dict (Free handles)."""
    return dict(co=[S.f32(k[0]), S.f32(k[1])], hl=[S.f32(k[3]), S.f32(k[4])], hr=[S.f32(k[5]), S.f32(k[6])],
                ipo=IPO[int(k[2])], h1='FREE', h2='FREE')


def main():
    inv = load('unit1-inventory/inv_method/dump-FIX1.json')
    ev = load('unit1-fix2/proof/dump-fix1.json')
    keys = load('unit1-fix2/keys-FIX1.json')
    smap = load('unit1-fix2/proof/set-map.json')
    sets = load('unit1-build/spec/sets.json')
    drig = load('unit1-build/spec/dictionary_rig.json')
    dead = load('unit1-fix2/spec/u1-dead-channels.json')
    os.makedirs(OUT, exist_ok=True)
    objs = {o['name']: o for o in inv['objects']}

    # ---------------- owners of every action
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
    missing = [a for a in keys['actions'] if a not in owner]
    assert not missing, 'actions with no owner: %s' % missing

    # ---------------- group membership (sets.json decides; everything else is a Unit 1 prop)
    member = {}
    for gk in ('rigid_movers', 'rigged_assets', 'unit_local'):
        for g, v in sets['groups'][gk].items():
            for n in v['members']:
                assert n not in member, 'object in two groups: %s' % n
                member[n] = '%s:%s' % (gk, g)
    dw = load('unit1-build/spec/desk_words.json')
    for w, v in dw['words'].items():
        root = v['motion_from_action'][:-len('Action')]
        for n in [root] + v['parts']:
            assert n not in member, 'object in two groups: %s' % n
            member[n] = 'desk_words:' + w
    dash = load('unit1-fix2/spec/u1-dash-strokes.json')
    dash_replaced = set(dash['replaces'])
    groups = {}
    for n, o in objs.items():
        cls = smap['classes'].get(n)
        if n in member:
            g = member[n]
        elif cls == 'UNIT_CAMERA':
            g = 'unit_camera'
        elif cls == 'LINK':
            g = 'static_set'
        elif n in dash_replaced:
            g = 'replaced:U1-DASH-METHOD'
        else:
            g = 'u1_props:' + o['collections'][0][0]
        groups.setdefault(g, []).append(n)

    # ---------------- layer 0: render
    sc = inv['scene']
    render = dict(layer=0, preset='kit/render_preset.PRESET (KIT-FILTER: Cycles filter_width 1.5 Blackman-Harris)',
                  name=sc['name'], frame_start=F0, frame_end=inv['frames'][1], fps=sc['fps'],
                  resolution=sc['res'][:2], percent=sc['res'][2], view_transform=sc['view_transform'],
                  look=sc['look'], exposure=sc['exposure'], gamma=sc['gamma'], film_transparent=sc['film_transparent'],
                  motion_blur=sc['motion_blur'], compositor=sc['compositor'], camera=sc['camera'],
                  world=dict(name=inv['world']['name'], color=inv['world']['color'], use_nodes=inv['world']['use_nodes']),
                  markers=[[m[0], m[1]] for m in sc['markers']],
                  fix1_cycles=sc['cycles'], scene_props={k: v for k, v in ev['scene_props'].items()})
    assert abs(sc['cycles']['filter'] - 1.5) < 1e-6 and sc['cycles']['samples'] == 3

    # ---------------- layer 2: assets (Unit 1 prop library) -- layer 1 is sets.json itself
    assets = dict(layer=2, library='unit1-build/assets/u1_props.blend',
                  how='extracted once from FIX1 in session 1 (geometry, modifiers, materials, rest transforms; '
                      'no actions); linked, never appended; parents to set objects resolve through the nested link '
                      'of kit/workshop_set.blend inside u1_props.blend',
                  groups={}, procedural=[dict(job='U1-DASH-METHOD', kit='kit/ink_dash.make_stroke',
                                              spec='unit1-fix2/spec/u1-dash-strokes.json',
                                              assert_='6 tubes per stroke at f674/f678', replaces=sorted(dash_replaced))])
    assets['desk_words'] = dict(job=dw['job'], library=dw['library'], spec='unit1-build/spec/desk_words.json',
                                how=dw['method'], words={w: dict(v, root=v['motion_from_action'][:-len('Action')])
                                                         for w, v in dw['words'].items()}, glint=dw['glint'])
    for g, names in sorted(groups.items()):
        if g.startswith('u1_props:') or g.startswith('unit_local:'):
            animated = [n for n in names if any(v[1] == n for v in owner.values())]
            assets['groups'][g] = dict(collection='U1 | ' + g.split(':', 1)[1].split('/')[-1].strip(),
                                       members=sorted(names), animated=sorted(animated),
                                       how='override hierarchy at the group root (local actions on overrides)'
                                       if animated else 'link, no override')

    # ---------------- layer 3: layout (every object; static set objects only verified, never re-placed)
    MW = {f: {n: np.array(v['mw']) for n, v in ev['per_frame'][f]['objects'].items()} for f in ev['per_frame']}

    def best_frame(n):
        # frame whose parent space AND own matrix are best conditioned (6-decimal dumps lose tiny scales)
        par = objs[n]['parent']
        def cond(f):
            a = np.linalg.svd(MW[f][n][:3, :3], compute_uv=False).min()
            b = np.linalg.svd(MW[f][par][:3, :3], compute_uv=False).min() if par else 1.0
            return min(a, b)
        return max(MW, key=cond)
    layout = dict(layer=3, precision='basis from evaluated f1 world matrices (6 decimals) and mpi; session 1 '
                  'replaces with exact float32 values read in Blender (layout-exact.json)', objects={})
    for n, o in objs.items():
        e = ev['objects'][n]
        par = o['parent']; bf = best_frame(n)
        pm = (MW[bf][par] if par else np.eye(4)) @ np.array(e['mpi'])
        B = np.linalg.inv(pm) @ MW[bf][n]
        loc = B[:3, 3]; M = B[:3, :3]
        sca = np.linalg.norm(M, axis=0)
        R = M / np.where(sca == 0, 1, sca)
        if np.linalg.det(R) < 0:
            sca[0] *= -1; R[:, 0] *= -1
        # XYZ euler from R = Rz Ry Rx
        ry = math.asin(max(-1, min(1, -R[2, 0])))
        if abs(math.cos(ry)) > 1e-9:
            rx = math.atan2(R[2, 1], R[2, 2]); rz = math.atan2(R[1, 0], R[0, 0])
        else:
            rx = math.atan2(-R[1, 2], R[1, 1]); rz = 0.0
        layout['objects'][n] = dict(type=o['type'], basis_frame=int(bf), group=next(g for g, v in groups.items() if n in v),
                                    collection=o['collections'][0][0], parent=par, parent_type=o['parent_type'],
                                    mpi=e['mpi'], loc=[round(float(x), 7) for x in loc],
                                    rot_euler=[round(x, 7) for x in (rx, ry, rz)], rot_mode=o['rot_mode'],
                                    scale=[round(float(x), 7) for x in sca], hide_render=o['hide_render'],
                                    visible=o['visible'], color=o['color'], cycles_vis=o['cycles_vis'],
                                    holdout=o['holdout'], shadow_catcher=o['shadow_catcher'],
                                    materials=o['materials'], mat_link=o['mat_link'])
        assert o['rot_mode'] == 'XYZ', n

    # ---------------- layer 4/5/6: anim, look, camera
    dead_set = {(d['action'], d['path'], d['index']): d['value'] for d in dead['channels']}
    arc = {}
    for f in sorted(glob.glob(P('unit1-fix2', 'spec', 'U1-ARC-*.json'))):
        s = json.load(open(f)); arc[s['object']] = s
    sign_rule = load('unit1-fix2/spec/u1-sign-keys.json')
    tray = load('unit1-fix2/tray-sparse-keys.json')
    cam = load('unit1-fix2/cam-rig-keys.json')
    dict_owned = set(drig['owners'].keys())
    pencil = load('unit1-fix2/spec/u1-pencil-path.json')
    pencil_rep = {tuple(c) for c in pencil['replaces']['anim.json channels']}
    anim = dict(layer=4, channels=[], static=[], rigs=[])
    look = dict(layer=5, attr_contract='Attribute node type VIEW_LAYER reads the property named "prop"; the '
                'material input = library rest value + prop (offset); prop keys = value - rest, rest read from the '
                'linked library material at build time (so a set-file rest change cannot shift Unit 1)', params=[])
    for act, fcs in keys['actions'].items():
        kind, oname, dname = owner[act]
        for fc in fcs:
            ch = dict(action=act, owner_kind=kind, owner=oname, data=dname, path=fc['path'], index=fc['index'],
                      extend=fc['extend'] if fc['extend'] != 0 else 'CONSTANT', source='FIX1', fix=None,
                      keys=[k_from_fix1(k) for k in fc['keys']])
            if (act, fc['path'], fc['index']) in dead_set:
                anim['static'].append(dict(ch, keys=None, value=dead_set[(act, fc['path'], fc['index'])],
                                           fix='U1-CLEAN-CHANNELS'))
                continue
            if kind == 'MATERIAL':
                node = fc['path'].split('"')[1]; inp = int(fc['path'].split('inputs[')[1].split(']')[0])
                ch['prop'] = 'look|%s|%s|%d|%d' % (oname, node, inp, fc['index'])
                if oname == dw['glint']['material']:
                    ch['replaced_by'] = 'LIB-DESKWORDS'   # instancer attribute 'glint' on %s (desk_words.json)
                look['params'].append(ch); continue
            if oname == 'Camera | Wide → Tray':
                continue  # replaced by the rig, layer 6
            if act in dict_owned:
                ch['fix'] = 'U1-DICT-CONTROL'; ch['rig'] = 'dictionary_rig.json'
            if oname == sign_rule['object'] and not (oname in arc and 'spec/u1-sign-keys.json' in arc[oname].get('supersedes_for_object', [])):
                rule = [c for c in sign_rule['channels'] if c['path'] == fc['path'] and c['index'] == fc['index']][0]
                keep = {S.f32(k['frame']) for k in rule['keys']}
                kk = [k for k in ch['keys'] if k['co'][0] in keep]
                assert len(kk) == len(rule['keys']), 'sign rule frames not in FIX1 keys'
                ch.update(source='U1-SIGN-KEEP', fix='U1-SIGN-KEEP', keys=S.recalc_handles(kk))
            if oname in arc:
                s = arc[oname]
                rep = [c for c in s['channels'] if c['path'] == fc['path'] and c['index'] == fc['index']]
                if rep:
                    ch.update(source=s['job'], fix=s['job'], keys=rep[0]['keys'],
                              extend=rep[0].get('extrapolation', 'CONSTANT'))
            if oname == tray['object']:
                if fc['path'] == 'location' and fc['index'] == 2:
                    ch.update(source='U1-TRAY-SPARSE', fix='U1-TRAY-SPARSE', keys=[k_from_list(k) for k in tray['z_keys']])
                elif fc['path'] == 'rotation_euler' and fc['index'] == 1:
                    ch.update(source='U1-TRAY-SPARSE', fix='U1-TRAY-SPARSE', keys=[k_from_list(k) for k in tray['rot_y_keys']])
                else:
                    v = tray['const']['%s[%d]' % (fc['path'], fc['index'])]
                    anim['static'].append(dict(ch, keys=None, value=v, fix='U1-TRAY-SPARSE')); continue
            if oname in dash_replaced:
                ch.update(fix='U1-DASH-METHOD', source='u1-dash-strokes.json (reveal driven by kit/ink_dash)')
            okey = oname + (' (curve data)' if kind == 'DATA' else '')
            if (okey, fc['path'], fc['index']) in pencil_rep:
                # keys kept = FIX1 reference (roundtrip checks them); the builder skips them: kit/rigs.stroke_follower
                ch.update(replaced_by='U1-PENCIL-PATH', fix=None)
            anim['channels'].append(ch)
    # U1-ARC-SIGN, when it lands, replaces the rule-based sign channels
    asign = P('unit1-fix2', 'spec', 'U1-ARC-SIGN.json')
    anim['superseded'] = ['spec/u1-sign-keys.json by U1-ARC-SIGN'] if os.path.exists(asign) else []
    anim['pending'] = [] if os.path.exists(asign) else ['U1-ARC-SIGN (sign drop arc: spec not yet written; rule-based '
                                                         'U1-SIGN-KEEP channels used meanwhile)']
    seen = {(c['owner'] + (' (curve data)' if c['owner_kind'] == 'DATA' else ''), c['path'], c['index'])
            for c in anim['channels'] if c.get('replaced_by') == 'U1-PENCIL-PATH'}
    assert seen == pencil_rep, ('pencil replaces not all found', pencil_rep - seen)
    anim['rigs'].append(dict(job='U1-PENCIL-PATH', kit='kit/rigs.py stroke_follower(scene, spec)',
                             spec='unit1-fix2/spec/u1-pencil-path.json', run_after=['layout', 'anim', 'look'],
                             skip_channels=sorted(map(list, pencil_rep)),
                             asserts=dict(ref='unit1-build/proof/pencil-ref.json', drawing_px=0.15, drawing_frames=[531, 623],
                                          other_px=0.001, frames=[500, 1120], reveal='bevel_factor_end identical to FIX1 (1e-6)'),
                             proof=pencil['proof']))
    # layout: the pencil is un-parented (Follow Path carries the card transform); FIX1 values kept for the reference
    pl = layout['objects'][pencil['pencil']]
    assert pl['parent'] == pencil['card']
    pl.update(fix1_parent=pl['parent'], fix1_mpi=pl['mpi'], fix1_loc=pl['loc'], fix1_rot_euler=pl['rot_euler'],
              parent=None, mpi=[[1.0, 0, 0, 0], [0, 1.0, 0, 0], [0, 0, 1.0, 0], [0, 0, 0, 1.0]],
              loc=pencil['pencil_static']['location'],
              rot_euler=[v if v is not None else pl['rot_euler'][i] for i, v in enumerate(pencil['pencil_static']['rotation_euler'])],
              rig='U1-PENCIL-PATH', note=pencil['replaces']['layout.json'])
    layout['objects'][pencil['tilt_child']]['rig'] = 'U1-PENCIL-PATH'
    camd = objs['Camera | Wide → Tray']['data']
    camera = dict(layer=6, job='U1-CAM-RIG', object='Camera | Wide → Tray', data=dict(
        name=camd['name'], lens=camd['lens'], sensor=camd['sensor'], type=camd['type'], clip=camd['clip'],
        shift=camd['shift'], dof=camd['dof']),
        rig=dict(controller='Camera rig | controller', prop='dolly', start=cam['START'], end=cam['END'],
                 look=cam['LOOK'], target=cam['TARGET'], track='TRACK_NEGATIVE_Z', up='UP_Y',
                 dolly_keys=[k_from_list(k) for k in cam['dolly_keys']]),
        proof=dict(worst_px=cam['worst_px'], worst_frame=cam['worst_frame'], by='unit1-fix2/verify_cam_rig.py'),
        method='Track To aim empty; camera and aim on straight rails (Follow Path, fixed position) whose offset '
               'is driven by one eased property (Blender 4.3 manual: Follow Path, Track To, Drivers)')

    # ---------------- layer 7: sound
    ak = load('unit1-fix2/proof/u1-audio-kit.json')
    sound = dict(layer=7, strips=[dict(name=s['name'], channel=s['channel'], start=s['start'], src=s['src'],
                                       volume=s['volume']) for s in inv['sequencer']],
                 mix=dict(kit='kit/audio.build_unit_audio', score=ak['kit_log']['score'], frames=ak['kit_log']['frames'],
                          takes=[[t['take'], t['old']] for t in ak['kit_log']['takes']], score_offset=0, gain=1.0,
                          proof='unit1-fix2/proof/u1-audio-kit.json (mix + bed sample-identical to shipped)'))
    assert ak['verdict'] == 'PASS'

    layers = dict(render=render, assets=assets, layout=layout, anim=anim, look=look, camera=camera, sound=sound)
    for n, d in layers.items():
        json.dump(d, open(os.path.join(OUT, n + '.json'), 'w'), indent=1)
    inputs = ['unit1-inventory/inv_method/dump-FIX1.json', 'unit1-fix2/proof/dump-fix1.json', 'unit1-fix2/keys-FIX1.json',
              'unit1-fix2/proof/set-map.json', 'unit1-build/spec/sets.json', 'unit1-build/spec/dictionary_rig.json',
              'unit1-fix2/spec/u1-sign-keys.json', 'unit1-fix2/spec/u1-dead-channels.json',
              'unit1-fix2/tray-sparse-keys.json', 'unit1-fix2/cam-rig-keys.json', 'unit1-fix2/spec/u1-dash-strokes.json',
              'unit1-fix2/proof/u1-audio-kit.json', 'unit1-fix2/spec/u1-pencil-path.json', 'unit1-build/spec/desk_words.json'] + [os.path.relpath(f, ROOT) for f in sorted(glob.glob(P('unit1-fix2/spec/U1-ARC-*.json')))]
    idx = dict(order=['render', 'sets', 'assets', 'layout', 'anim', 'look', 'camera', 'sound'],
               inputs={i: sha(i) for i in inputs},
               counts=dict(objects=len(objs), groups={g: len(v) for g, v in sorted(groups.items())},
                           anim_channels=len(anim['channels']), static=len(anim['static']), look=len(look['params']),
                           fixes=sorted({c['fix'] for c in anim['channels'] + anim['static'] if c['fix']})))
    json.dump(idx, open(os.path.join(OUT, 'INDEX.json'), 'w'), indent=1)
    print(json.dumps(idx['counts'], indent=1))


if __name__ == '__main__':
    main()
