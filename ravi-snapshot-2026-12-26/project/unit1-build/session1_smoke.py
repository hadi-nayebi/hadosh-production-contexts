"""U1-SCENE-FROM-CODE session 1, step B: smoke-test the builder's risky mechanisms on the new prop library
(fresh factory-empty process, nothing saved).

  blender -b --factory-startup -t 1 --python-exit-code 1 -P unit1-build/session1_smoke.py

Uses the real kit code the builder will call (kit/build_unit.py helpers, kit/rigs.py, kit/asset_place.py):
  S1 override hierarchy (fully editable) of every animated group: curve data overridden, drivers remapped
  S2 local action on an override object: keys written by build_unit.write_keys evaluate exactly
  S3 library pencil rig + rigs.stroke_follower_keys on overrides: draw drives bevel_factor_end of the overridden curve
     (evaluated), the pencil rides the stroke, tip matches FIX1 (pencil-ref.json)
  S5 exposed object-data controls (rigs.expose_data_channel) keyed like build_unit.L4_anim drive the curves
  S4 view-layer property keyed on the scene action evaluates, and build_unit.exposed_param reads the prop
     material's Attribute + rest exposure written by step A
Prints PASS/FAIL per test and SESSION1 SMOKE OK only when all pass.
"""
import bpy, json, os, sys
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT, 'kit'))
sys.argv = [sys.argv[0], '--']   # build_unit parses argv only in main()
import build_unit as B, asset_place, rigs  # noqa: E402

J = lambda n: json.load(open(os.path.join(ROOT, 'unit1-build', 'spec', n + '.json')))
assets, anim, look = J('assets'), J('anim'), J('look')
LIB = os.path.join(ROOT, assets['library'])
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; vl = bpy.context.view_layer
res = {}


def t(name, fn):
    try:
        fn(); res[name] = 'PASS'
    except Exception as e:  # report every test, fail at the end
        import traceback; traceback.print_exc(); res[name] = 'FAIL %r' % e
    print(name, res[name], flush=True)


G08 = [g for g in assets['groups'] if g.startswith('u1_props:08')][0]
state = {}


def s1():
    """Every animated group overridden the way build_unit.L2_assets does it; every curve whose data the shot animates
    must come out OVERRIDDEN with its library driver reading the override object (U1-SMOKE-CURVE)."""
    ovs = {}
    for g, v in assets['groups'].items():
        if v['animated']:
            ovs[g] = asset_place.link_collection(LIB, v['collection']).override_hierarchy_create(sc, vl, do_fully_editable=True)
            assert ovs[g] is not None and ovs[g].override_library is not None, g
    rep = json.load(open(os.path.join(ROOT, 'unit1-build', 'proof', 'session1-extract.json')))
    owners = [('B004 | A single idea', 'bevel_factor_end', None)] + [(o, p, n) for o, p, i, n in rep['exposed_data_channels']]
    assert len(owners) > 1, 'extract wrote no exposed data channels'
    bad = []
    for o, path, pname in owners:
        ob = B.local_obj(o)
        if ob.override_library is None or ob.data.library is not None or ob.data.override_library is None:
            bad.append((o, 'data not overridden')); continue
        drv = [f for f in (ob.data.animation_data.drivers if ob.data.animation_data else []) if f.data_path == path]
        if len(drv) != 1 or drv[0].driver.variables[0].targets[0].id != ob:
            bad.append((o, 'driver missing or reads the linked object'))
        if pname is not None and pname not in ob.keys():
            bad.append((o, 'no control property'))
    assert not bad, ('curve data not overridden', bad)
    print('  S1 overridden curves with remapped drivers:', len(owners))
    state['ov'] = ovs


def s2():
    card = B.local_obj('B004 | Prompt card')
    chs = [c for c in anim['channels'] if c['owner'] == 'B004 | Prompt card' and c['path'] == 'location']
    assert chs, 'no card channels'
    for c in chs:
        B.write_keys(B.fcurve(card, c['path'], c['index'], c['action']), c['keys'], c.get('extend', 'CONSTANT'))
    sys.path.insert(0, os.path.join(ROOT, 'kit')); import spec_eval as E
    dg = bpy.context.evaluated_depsgraph_get(); worst = 0.0
    for f in (1, 400, 531, 577, 623, 700, 1113):
        sc.frame_set(f)
        loc = card.evaluated_get(dg).location
        for c in chs:
            worst = max(worst, abs(loc[c['index']] - E.ch_value(c, f)))
    assert worst < 1e-5, worst
    print('  S2 card location worst %.2e' % worst)


def s3():
    """Pencil rig from the library + shot keys (rigs.stroke_follower_keys) with the card's full animation (location,
    rotation AND scale: the card rests at the library's 1e-4 'absent' scale, so keying only its location left the
    stroke 10,000x small - the 00:48 S3 failure: pencil moved 1.4e-4 where FIX1 moves 1.42). Tip vs FIX1."""
    ps = json.load(open(os.path.join(ROOT, 'unit1-fix2', 'spec', 'u1-pencil-path.json')))
    for k in ('stroke', 'pencil', 'tilt_child'):
        ps[k] = B.local_obj(ps[k]).name
    card = B.local_obj('B004 | Prompt card')
    for c in anim['channels'] + anim['static']:
        if c['owner'] != 'B004 | Prompt card' or c.get('replaced_by'):
            continue
        if c.get('keys') is None:
            card.path_resolve(c['path'])[c['index']] = c['value']
        else:
            B.write_keys(B.fcurve(card, c['path'], c['index'], c['action']), c['keys'], c.get('extend', 'CONSTANT'))
    rigs.stroke_follower_keys(sc, ps)
    ref = json.load(open(os.path.join(ROOT, 'unit1-build', 'proof', 'pencil-ref.json')))['frames']
    dg = bpy.context.evaluated_depsgraph_get()
    st, pen = bpy.data.objects[ps['stroke']], bpy.data.objects[ps['pencil']]
    got = {}; worst = 0.0
    for f in (500, 520, 531, 554, 577, 600, 623, 640, 700):
        sc.frame_set(f)
        t = pen.evaluated_get(dg).matrix_world.translation
        got[f] = (st.evaluated_get(dg).data.bevel_factor_end, tuple(t))
        worst = max(worst, max(abs(a - b) for a, b in zip(t, ref[str(f)]['tip'])))
    print('  S3', {f: (round(v[0], 6), tuple(round(x, 4) for x in v[1])) for f, v in got.items()}, 'tip vs FIX1 worst %.2e' % worst)
    assert abs(got[531][0]) < 1e-6 and abs(got[623][0] - 1) < 1e-6 and abs(got[577][0] - 0.5) < 1e-6, 'bevel not driven'
    assert max(abs(a - b) for a, b in zip(got[531][1], got[623][1])) > 1.0, 'pencil did not move along the stroke'
    assert worst < 1.5e-3, ('pencil tip off FIX1 (proof 0.096 px ~ 5e-4 u at ~200 px/u; build verify checks px)', worst)


def s5():
    """Shot keys on an exposed object-data control drive the overridden curve (evaluated), as build_unit.L4_anim."""
    import spec_eval as E
    rep = json.load(open(os.path.join(ROOT, 'unit1-build', 'proof', 'session1-extract.json')))
    exp = {(o, p, i): n for o, p, i, n in rep['exposed_data_channels']}
    dg = bpy.context.evaluated_depsgraph_get(); done = 0; worst = 0.0
    for c in anim['channels']:
        k = (c['owner'], c['path'], c['index'])
        if k not in exp or c.get('keys') is None:
            continue
        ob = B.local_obj(c['owner'])
        B.write_keys(B.fcurve(ob, '["%s"]' % exp[k], 0, c['action'] + ' | data controls'), c['keys'], c.get('extend', 'CONSTANT'))
        for f in sorted({int(c['keys'][0]['co'][0]), int(c['keys'][-1]['co'][0]),
                         int((c['keys'][0]['co'][0] + c['keys'][-1]['co'][0]) / 2)}):
            sc.frame_set(f)
            v = getattr(ob.evaluated_get(dg).data, c['path'])
            worst = max(worst, abs(v - E.ch_value(c, f)))
        done += 1
    assert done == len([1 for c in anim['channels'] if (c['owner'], c['path'], c['index']) in exp and c.get('keys')]) and done > 0, done
    assert worst < 1e-5, worst
    print('  S5 data controls keyed %d, evaluated worst %.2e' % (done, worst))


def s4():
    exp = [p for p in look['params'] if not p.get('replaced_by')]
    rep = json.load(open(os.path.join(ROOT, 'unit1-build', 'proof', 'session1-extract.json')))
    mine = {p for p, _ in rep['exposed_prop_params']}
    for g, v in assets['groups'].items():      # link every prop group so all prop materials are present
        asset_place.link_collection(LIB, v['collection'])
    done = 0
    for ch in exp:
        if ch['prop'] not in mine:
            continue
        mname, node, inp, _ = ch['prop'].split('|', 1)[1].rsplit('|', 3)
        mat = [m for m in bpy.data.materials if m.name == mname]
        assert len(mat) == 1, (mname, len(mat))
        prop, rest = B.exposed_param(mat[0].node_tree.nodes[node].inputs[int(inp)])
        assert prop == ch['prop'], (prop, ch['prop'])
        path = asset_place.expose_param(vl, prop, 0.0)
        B.write_keys(B.fcurve(sc, path, 0, 'Look | smoke'), ch['keys'], ch.get('extend', 'CONSTANT'), dy=rest)
        import spec_eval as E
        for f in (ch['keys'][0]['co'][0], ch['keys'][-1]['co'][0]):
            sc.frame_set(int(f))
            v = vl[prop] + rest
            assert abs(v - E.ch_value(ch, int(f))) < 1e-5, (prop, f, v)
        done += 1
    if done == 0:   # exercise the mechanism on a scratch prop anyway
        path = asset_place.expose_param(vl, 'look|smoke', 0.0)
        fc = B.fcurve(sc, path, 0, 'Look | smoke')
        B.write_keys(fc, [dict(co=[1, 0.0], hl=[0, 0.0], hr=[2, 0.0], ipo='LINEAR'),
                          dict(co=[11, 2.0], hl=[10, 2.0], hr=[12, 2.0], ipo='LINEAR')])
        sc.frame_set(6); assert abs(vl['look|smoke'] - 1.0) < 1e-6, vl['look|smoke']
    print('  S4 view-layer params checked on library materials:', done)


for n, fn in (('S1 override hierarchy', s1), ('S2 local action on override', s2),
              ('S3 stroke_follower on overrides', s3), ('S4 view-layer param', s4),
              ('S5 object-data controls', s5)):
    t(n, fn)
json.dump(res, open(os.path.join(ROOT, 'unit1-build', 'proof', 'session1-smoke.json'), 'w'), indent=1)
ok = all(v == 'PASS' for v in res.values())
print('SESSION1 SMOKE OK' if ok else 'SESSION1 SMOKE FAIL')
sys.exit(0 if ok else 1)
