"""kit/selftest_builder_verify.py: prove the builder VERIFY path derives from the spec under
build (U2-BUILDER-VERIFY-GEN, Dec 25 2026), in plain Python, before any Blender session.

    python3 kit/selftest_builder_verify.py    (exit 1 on FAIL; wired into kit/ci.py CHECKS)

Enumeration: verify entry points x both live specs (unit1-build/spec, unit2-build/spec).
  POSITIVE  Unit 1 behaviour identical: proof/hide frames exact legacy tuples, pencil rig +
            reference path, dash entry + proof path, sign intended-difference, aliases,
            rig helpers, camera rig matrix. Unit 2: quantile frames inside its own range,
            no pencil/dash declared -> verify_pencil/verify_dash return None (fake bpy),
            camera expectation finite, helpers from the declared camera, no aliases/sign.
            camera matrix assert (U2-VERIFY-CAM-ROT): identical U1/U2 matrices pass,
            a rotated aim (0.01 rad) and a non-finite matrix fail, a 1e-4 rad rotation
            (inside CAM_ROT_TOL) passes. Reflected matrices (det -1, each axis, built
            or mirror side) fail closed -- their skew/trace angle is 0.0
            (U2-VERIFY-CAM-ROT-2).
            desk words: Unit 1 declared plan = its words+glint, Unit 2 decision 'omit'
            look colour: RGB components each keyed on their own prop through Combine
            Color (built on editable, read back when prepared, linked-unprepared and
            index 4 / duplicate / scalar-exposed-colour fail by name).
            -> plan None and L3 builds nothing (fake bpy, no scene touched).
  NEGATIVE  declared-but-missing proof fails closed: pencil rig with asserts.ref missing /
            pointing nowhere / empty or malformed evidence (frames={}, entry missing
            tip/eraser/reveal, drawing_frames not a pair); dash entry with spec missing /
            proof count mismatched, and every procedural entry shape the builder consumes
            (kit typo, spec renamed, no kit field, job-only) detected, never skipped;
            unknown anim rig job; two pencil rigs / two dash entries; desk_words shapes
            (omit+words, omit+glint, unknown decision, words without glint, glint on an
            undeclared instancer, word missing a field, empty words, no library, no
            desk_words at all). Each must raise.
build_unit is imported with a fake bpy/mathutils (its verify_* derivation is pure until it
touches scene objects; the undeclared-feature and fail-closed paths never do).
"""
import atexit, copy, json, os, shutil, sys, tempfile, types

KIT = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(KIT)
sys.path.insert(0, KIT)
sys.modules.setdefault('bpy', types.ModuleType('bpy'))
_mu = types.ModuleType('mathutils'); _mu.Matrix = object
sys.modules.setdefault('mathutils', _mu)
import check_expect as X      # noqa: E402
import build_unit as B        # noqa: E402

P = lambda *a: os.path.join(ROOT, *a)
RES = []


def check(name, ok, ev=''):
    RES.append((name, bool(ok), ev))
    print('%-4s %s %s' % ('ok' if ok else 'FAIL', name, ev if not ok else ''))


def raises(fn):
    try:
        fn(); return False
    except AssertionError:
        return True


def load(d):
    L = lambda n: json.load(open(os.path.join(d, n + '.json')))
    return {n: L(n) for n in ('render', 'anim', 'assets', 'sets', 'layout', 'camera')}


_SCRATCH = []
atexit.register(lambda: [shutil.rmtree(d, ignore_errors=True) for d in _SCRATCH])


def spec_copy(mutate):
    """Temp spec dir holding only the layers verify derivation reads, mutated.
    Removed at exit (success, FAIL or exception) via _SCRATCH/atexit."""
    d = tempfile.mkdtemp(prefix='builder-verify-', dir=P('work')); _SCRATCH.append(d)
    files = {'anim': {'rigs': []}, 'assets': {'procedural': []}}
    mutate(files)
    for n, v in files.items():
        json.dump(v, open(os.path.join(d, n + '.json'), 'w'))
    return d


def pencil_spec_copy(ref):
    """Temp spec dir declaring a pencil rig whose asserts.ref is the given reference."""
    d = spec_copy(lambda f: None)
    rp = os.path.join(d, 'pencil-ref.json')
    json.dump(ref, open(rp, 'w'))
    json.dump({'rigs': [{'job': 'X-PENCIL-PATH',
                         'asserts': {'ref': os.path.relpath(rp, ROOT)}}]},
              open(os.path.join(d, 'anim.json'), 'w'))
    return d


def main():
    os.makedirs(P('work'), exist_ok=True)
    u1, u2 = load(P('unit1-build', 'spec')), load(P('unit2-build', 'spec'))

    # ---- Unit 1 identical
    check('U1 proof frames exact', X.proof_frames(u1['render'], u1['anim']) == list(X.PROOF_FRAMES))
    check('U1 hide frames exact', X.hide_frames(u1['render'], u1['anim']) == list(X.HIDE_FRAMES))
    rig = X.pencil_rig(u1['anim'])
    check('U1 pencil rig declared', rig and rig['asserts']['ref'] == 'unit1-build/proof/pencil-ref.json')
    ent = X.dash_entry(u1['assets'])
    ds = json.load(open(P(ent['spec'])))
    check('U1 dash entry + legacy proof', ent and X.dash_proof_path(ent, len(ds['strokes'])) == X.LEGACY_DASH_PROOF
          and os.path.exists(P(X.LEGACY_DASH_PROOF)))
    check('U1 sign intended from f1124', X.composition_intended(u1['layout'], 'B007 | On the back bench', 1124)
          and not X.composition_intended(u1['layout'], 'B007 | On the back bench', 1123)
          and X.composition_intended(u1['layout'], 'Models | base', 1356))
    check('U1 aliases + helpers', len(X.composition_aliases(u1['assets'], u1['sets'])) > 0
          and len(X.rig_helpers(u1['camera'])) == 2)
    import numpy as np
    check('U1 camera rig matrix finite', np.isfinite(X.camera_expected(u1['camera'], u1['layout'], u1['anim'], 700)).all())
    check('U1 composition names exclude replaced+camera',
          not any(u1['layout']['objects'][n]['group'].startswith('replaced:')
                  for n in X.composition_names(u1['layout'])))

    # ---- Unit 2 derived, nothing Unit-1-shaped
    pf, hf = X.proof_frames(u2['render'], u2['anim']), X.hide_frames(u2['render'], u2['anim'])
    check('U2 proof/hide frames quantiles in range', pf == hf == X.quantile_frames(1, 2748)
          and pf[0] == 1 and pf[-1] == 2748, pf)
    check('U2 no pencil/dash declared', X.pencil_rig(u2['anim']) is None and X.dash_entry(u2['assets']) is None)
    check('U2 verify_pencil/dash skip undeclared',
          B.verify_pencil(None, P('unit2-build', 'spec'), None, None) is None
          and B.verify_dash(None, P('unit2-build', 'spec'), None) is None)
    # L4 dash derivation (U2-BUILDER-L4-DASH): procedural=[] is a declaration of
    # no dash, not an index error; Unit 1's replaces set is byte-identical.
    check('U2 dash_spec empty (procedural=[])',
          B.dash_spec(P('unit2-build', 'spec')) == dict(replaces=[], strokes=[]))
    check('U1 dash_spec replaces identical',
          set(B.dash_spec(P('unit1-build', 'spec'))['replaces']) == set(ds['replaces'])
          and len(ds['replaces']) == 12)
    # helpers derive from the declared camera: U2-CAM-RIG declared a dolly rig, so its
    # two rails are the helpers (a keyed camera would give none); aliases/sign stay none.
    check('U2 no aliases/sign rule, helpers from declared camera',
          X.composition_aliases(u2['assets'], u2['sets']) == {}
          and X.rig_helpers(u2['camera']) == ({'Camera rig | camera rail', 'Camera rig | aim rail'}
                                              if u2['camera'].get('rig') else set())
          and not any(X.composition_intended(u2['layout'], n, 2748) for n in list(u2['layout']['objects'])[:50]))
    check('U2 camera expectation finite',
          np.isfinite(X.camera_expected(u2['camera'], u2['layout'], u2['anim'], 1375)).all())
    # ---- camera rotation assert (U2-VERIFY-CAM-ROT): verify() asserts built camera
    # position AND rotation vs the spec mirror every frame. Positive: the live U1/U2
    # mirror matrices against themselves. Known-bad: same position, aim rotated
    # 0.01 rad (>> CAM_ROT_TOL 1e-3, ~3.7x REV-U2-CAM-RIG's measured 2.7e-4 rad
    # mirror-vs-dump max) must raise -- position alone would pass it. Non-finite
    # (Track To pole shape) must raise. 1e-4 rad is inside tolerance and passes.
    def rot_x(M, ang):
        c, s = np.cos(ang), np.sin(ang)
        R = np.eye(4); R[1, 1], R[1, 2], R[2, 1], R[2, 2] = c, -s, s, c
        out = R @ M; out[:3, 3] = M[:3, 3]; return out
    B2 = X.camera_expected(u2['camera'], u2['layout'], u2['anim'], 58)   # review's worst frame
    B1 = X.camera_expected(u1['camera'], u1['layout'], u1['anim'], 700)
    check('U1/U2 camera matrix assert, identical passes',
          X.assert_camera_matrix(B1, B1, 700) == (0.0, 0.0)
          and X.assert_camera_matrix(B2, B2, 58) == (0.0, 0.0))
    check('KNOWN-BAD camera rotated aim 0.01 rad, same position',
          raises(lambda: X.assert_camera_matrix(rot_x(B2, 0.01), B2, 58))
          and abs(X.camera_rotation_err(rot_x(B2, 0.01), B2) - 0.01) < 1e-9)
    check('camera rotation 1e-4 rad inside tolerance passes',
          X.assert_camera_matrix(rot_x(B2, 1e-4), B2, 58)[1] < X.CAM_ROT_TOL)
    bad = B2.copy(); bad[0, 0] = np.nan
    check('KNOWN-BAD camera matrix non-finite',
          raises(lambda: X.assert_camera_matrix(bad, B2, 58)))
    bad = B2.copy(); bad[0, 3] += 0.01
    check('KNOWN-BAD camera position shifted (assert kept)',
          raises(lambda: X.assert_camera_matrix(bad, B2, 58)))
    # Reflected camera (negative-scale parent): same position, one rotation column
    # negated, det -1. Its relative skew/trace angle is exactly 0.0, so only the
    # orthonormal + det>0 gate catches it (REV-U2-VERIFY-CAM-ROT).
    def reflect(M, ax):
        out = M.copy(); out[:3, ax] *= -1; return out
    for ax in range(3):
        check('KNOWN-BAD camera reflected axis %d, same position' % ax,
              raises(lambda ax=ax: X.assert_camera_matrix(reflect(B2, ax), B2, 58))
              and X.camera_rotation_err(reflect(B2, ax), B2) == float('inf'))
    check('KNOWN-BAD camera mirror reflected',
          raises(lambda: X.assert_camera_matrix(B2, reflect(B2, 0), 58)))
    # ---- desk words (U2-BUILDER-DESKWORDS-GUARD): declared builds, omit builds nothing
    plan1 = X.desk_words_plan(u1['assets'])
    check('U1 desk words declared plan', plan1 is u1['assets']['desk_words']
          and sorted(plan1['words']) == ['1, 2, 3', 'ENGLISH', 'NUMBERS', 'WORDS']
          and plan1['glint']['instancer'] == 'DW | 1, 2, 3')
    check('U2 desk words omit plan', X.desk_words_plan(u2['assets']) is None
          and u2['assets']['desk_words']['decision'] == 'omit'
          and u2['assets']['desk_words']['words'] == {})
    so = {'movers': {}}
    check('U2 L3_desk_words omit builds nothing',
          B.L3_desk_words(None, P('unit2-build', 'spec'), so) is None and so == {'movers': {}})
    check('declared intended list honoured',
          X.composition_intended(u2['layout'], 'A', 10, [{'objects': ['A'], 'frames': [5, 15]}])
          and not X.composition_intended(u2['layout'], 'A', 16, [{'objects': ['A'], 'frames': [5, 15]}]))

    # ---- known-bads fail closed (declared, proof missing)
    d = spec_copy(lambda f: f['anim'].__setitem__('rigs', [{'job': 'X-PENCIL-PATH', 'asserts': {}}]))
    check('KNOWN-BAD pencil rig, no asserts.ref', raises(lambda: B.verify_pencil(None, d, None, None)))
    d = spec_copy(lambda f: f['anim'].__setitem__(
        'rigs', [{'job': 'X-PENCIL-PATH', 'asserts': {'ref': 'unit2-build/proof/nope.json'}}]))
    check('KNOWN-BAD pencil rig, ref missing', raises(lambda: B.verify_pencil(None, d, None, None)))
    d = spec_copy(lambda f: f['assets'].__setitem__(
        'procedural', [{'job': 'X-DASH', 'kit': 'kit/ink_dash.make_stroke', 'spec': 'unit2-build/spec/nope.json'}]))
    check('KNOWN-BAD dash entry, spec missing', raises(lambda: B.verify_dash(None, d, None)))
    bad = copy.deepcopy(u1['assets']); bad['procedural'][0]['proof'] = 'unit1-build/proof/pencil-ref.json'
    d = spec_copy(lambda f: f.__setitem__('assets', bad))
    check('KNOWN-BAD dash proof stroke count mismatch', raises(lambda: B.verify_dash(None, d, None)))
    d = spec_copy(lambda f: f['anim'].__setitem__('rigs', [{'job': 'X-UNKNOWN-RIG'}]))
    check('KNOWN-BAD unknown anim rig job', raises(lambda: B.L6b_rigs(None, d)))
    check('KNOWN-BAD two pencil rigs', raises(lambda: X.pencil_rig(
        {'rigs': [{'job': 'A-PENCIL'}, {'job': 'B-PENCIL'}]})))
    check('KNOWN-BAD two dash entries', raises(lambda: X.dash_entry(
        {'procedural': [{'job': 'A'}, {'job': 'B'}]})))
    # dash_spec fail-closed shapes (U2-BUILDER-L4-DASH self-probe): declared but
    # spec missing / no spec field / malformed replaces / two entries / non-list
    # procedural all raise by name; a kit-typo entry pointing at the real dash
    # spec is still consumed (detection = consumption), never skipped.
    for name, entry in [('spec missing', {'job': 'X-DASH', 'spec': 'unit2-build/spec/nope.json'}),
                        ('no spec field', {'job': 'X-DASH'})]:
        d = spec_copy(lambda f, e=entry: f['assets'].__setitem__('procedural', [e]))
        check('KNOWN-BAD dash_spec, ' + name, raises(lambda d=d: B.dash_spec(d)))
    d = spec_copy(lambda f: f['assets'].__setitem__(
        'procedural', [{'job': 'A'}, {'job': 'B'}]))
    check('KNOWN-BAD dash_spec, two entries', raises(lambda: B.dash_spec(d)))
    d = spec_copy(lambda f: f['assets'].__setitem__('procedural', {'job': 'X-DASH'}))
    check('KNOWN-BAD dash_spec, procedural not a list', raises(lambda: B.dash_spec(d)))
    for name, bad_ds in [('replaces missing', {'strokes': []}),
                         ('replaces not a list', {'replaces': 'B005', 'strokes': []}),
                         ('replaces non-string', {'replaces': [1], 'strokes': []})]:
        d = spec_copy(lambda f: None)
        bp = os.path.join(d, 'bad-dash.json'); json.dump(bad_ds, open(bp, 'w'))
        json.dump({'procedural': [{'job': 'X-DASH', 'spec': os.path.relpath(bp, ROOT)}]},
                  open(os.path.join(d, 'assets.json'), 'w'))
        check('KNOWN-BAD dash_spec, ' + name, raises(lambda d=d: B.dash_spec(d)))
    d = spec_copy(lambda f: f['assets'].__setitem__('procedural', [
        {'job': 'X-DASH', 'kit': 'kit/inkdash.make_stroke', 'spec': ent['spec']}]))
    check('dash_spec kit-typo entry still consumed',
          set(B.dash_spec(d)['replaces']) == set(ds['replaces']))

    # ---- dash detection = builder consumption (REV-U2-BUILDER-VERIFY-GEN): L2 builds
    # every procedural entry as ink-dash strokes, so no naming shape may skip verify_dash.
    for name, entry in [
            ('kit typo + spec renamed', {'job': 'X-DASH', 'kit': 'kit/inkdash.make_stroke',
                                         'spec': 'unit1-fix2/spec/u1-strokes.json'}),
            ('no kit field', {'job': 'X-DASH', 'spec': 'unit2-build/spec/nope.json'}),
            ('job-only entry', {'job': 'X-DASH'}),
            ('kit typo, spec is not a dash spec',
             {'job': 'X-DASH', 'kit': 'kit/inkdash.make_stroke',
              'spec': 'unit1-build/proof/pencil-ref.json'})]:
        d = spec_copy(lambda f, e=entry: f['assets'].__setitem__('procedural', [e]))
        check('KNOWN-BAD dash entry, ' + name,
              X.dash_entry({'procedural': [entry]}) is entry
              and raises(lambda d=d: B.verify_dash(None, d, None)))

    # ---- pencil evidence must be non-empty and shaped (REV-U2-BUILDER-VERIFY-GEN):
    # frames={} once passed verify_pencil vacuously; each bad shape raises before any
    # scene lookup (sc/cam/dg are None here, so reaching the scene would not raise
    # AssertionError and this check would fail).
    live_ref = json.load(open(P('unit1-build', 'proof', 'pencil-ref.json')))
    check('U1 pencil reference shape clean', X.pencil_ref_problems(live_ref) == [],
          X.pencil_ref_problems(live_ref)[:3])
    bad = copy.deepcopy(live_ref); bad['frames'] = {}
    d = pencil_spec_copy(bad)
    check('KNOWN-BAD pencil ref, frames={}', raises(lambda: B.verify_pencil(None, d, None, None)))
    for k in ('tip', 'eraser', 'reveal'):
        bad = copy.deepcopy(live_ref)
        del bad['frames'][sorted(bad['frames'], key=int)[0]][k]
        d = pencil_spec_copy(bad)
        check('KNOWN-BAD pencil ref, entry missing ' + k,
              raises(lambda d=d: B.verify_pencil(None, d, None, None)))
    bad = copy.deepcopy(live_ref); bad['asserts']['drawing_frames'] = [531]
    d = pencil_spec_copy(bad)
    check('KNOWN-BAD pencil ref, drawing_frames not a pair',
          raises(lambda: B.verify_pencil(None, d, None, None)))

    # ---- desk_words malformed declarations fail closed (U2-BUILDER-DESKWORDS-GUARD):
    # every shape L3 would dereference, enumerated; omit is the only no-build decision.
    dw1 = u1['assets']['desk_words']
    def dw_bad(name, mutate):
        bad = copy.deepcopy(u1['assets']); mutate(bad)
        check('KNOWN-BAD desk_words, ' + name, raises(lambda: X.desk_words_plan(bad)))
    dw_bad('omit but words declared',
           lambda a: a['desk_words'].update(decision='omit'))
    dw_bad('omit but glint declared',
           lambda a: a.__setitem__('desk_words', {'decision': 'omit', 'words': {},
                                                  'glint': dw1['glint']}))
    for dec in ('link', 'Omit', 123):
        dw_bad('unknown decision %r' % (dec,),
               lambda a, dec=dec: a['desk_words'].__setitem__('decision', dec))
    dw_bad('words present, glint missing', lambda a: a['desk_words'].pop('glint'))
    dw_bad('glint instancer not a word',
           lambda a: a['desk_words']['glint'].__setitem__('instancer', 'DW | NOPE'))
    dw_bad('word missing root',
           lambda a: a['desk_words']['words']['WORDS'].pop('root'))
    dw_bad('empty words, no decision', lambda a: a['desk_words'].__setitem__('words', {}))
    dw_bad('no library', lambda a: a['desk_words'].pop('library'))
    dw_bad('no desk_words at all', lambda a: a.pop('desk_words'))

    # ---- look colour components (U2-BUILDER-L5-LOOK-COLOUR, alpha U2-BUILDER-L5-ALPHA):
    # one view-layer prop per RGB component through Combine Color (Blender 4.3 Combine
    # Color has Red/Green/Blue inputs only, no Alpha); Unit 1 scalar path identical.
    import dryrun_build as DR
    def look_param(idx, owner='ID | yacht glaze', node='Body', inp=0):
        return {'owner': owner, 'index': idx,
                'prop': 'look|%s|%s|%d|%d' % (owner, node, inp, idx), 'keys': []}
    def fake_mat(colour=True, linked=False):
        m = DR.FakeMaterial('ID | yacht glaze')
        wired = []
        m.node_tree.links = types.SimpleNamespace(
            new=lambda a, b: wired.append((a, b)), remove=lambda link: None)
        sock = m.node_tree.nodes['Body'].inputs[0]
        sock.is_linked = False; sock.links = []
        sock.default_value = [0.9, 0.8, 0.5, 1.0] if colour else 0.7
        if linked:
            m.library = types.SimpleNamespace(filepath='lib.blend')
        return m, sock, wired
    grp = B.look_groups([look_param(i) for i in range(3)])[('ID | yacht glaze', 'Body', 0)]
    m, sock, wired = fake_mat()
    got = B.ensure_look_input(m, 'Body', 0, grp)
    check('look colour: one prop+rest per component',
          got == {i: (grp[i]['prop'], [0.9, 0.8, 0.5, 1.0][i]) for i in range(3)}, got)
    comb = [n for n in m.node_tree.nodes._n.values() if n.bl_idname == 'ShaderNodeCombineColor']
    attrs = [n for n in m.node_tree.nodes._n.values() if n.bl_idname == 'ShaderNodeAttribute']
    check('look colour: Combine Color (3 inputs, no Alpha) + 3 Attribute(View Layer) wired',
          len(comb) == 1 and len(comb[0].inputs) == 3 and len(attrs) == 3
          and sorted(n.attribute_name for n in attrs) == sorted(grp[i]['prop'] for i in range(3))
          and all(n.attribute_type == 'VIEW_LAYER' for n in attrs)
          and any(b is sock for _a, b in wired), (len(comb), len(attrs), len(wired)))
    # prepared colour (setup built above, now linked as a library would store it): read back
    sock.is_linked = True
    sock.links = [types.SimpleNamespace(from_node=comb[0])]
    for i in range(3):
        adds = [n for n in m.node_tree.nodes._n.values()
                if n.bl_idname == 'ShaderNodeMath' and n.name.endswith('|' + str(i))]
        comb[0].inputs[i].is_linked = True
        comb[0].inputs[i].links = [types.SimpleNamespace(from_node=adds[0])]
        adds[0].inputs[0].is_linked = True
        at = [n for n in attrs if n.attribute_name == grp[i]['prop']][0]
        adds[0].inputs[0].links = [types.SimpleNamespace(from_node=at)]
        adds[0].inputs[1].is_linked = False; adds[0].inputs[1].links = []
    check('look colour: prepared Combine Color reads back identical',
          B.ensure_look_input(m, 'Body', 0, grp) == got)
    m2, _s2, _w2 = fake_mat(linked=True)
    check('KNOWN-BAD look colour, linked material unprepared',
          raises(lambda: B.ensure_look_input(m2, 'Body', 0, grp)))
    check('KNOWN-BAD look component index 4',
          raises(lambda: B.look_groups([look_param(4)])))
    check('KNOWN-BAD look alpha component index 3 (Combine Color has no Alpha)',
          raises(lambda: B.look_groups([look_param(3)])))
    check('KNOWN-BAD look duplicate component',
          raises(lambda: B.look_groups([look_param(1), look_param(1)])))
    badp = look_param(1); badp['index'] = 2
    check('KNOWN-BAD look index disagrees with prop',
          raises(lambda: B.look_groups([badp])))
    m3, sock3, _w3 = fake_mat()
    sock3.is_linked = True
    sock3.links = [types.SimpleNamespace(from_node=types.SimpleNamespace(
        bl_idname='ShaderNodeAttribute', attribute_type='VIEW_LAYER',
        attribute_name=grp[0]['prop']))]
    check('KNOWN-BAD look colour exposed as one scalar',
          raises(lambda: B.ensure_look_input(m3, 'Body', 0, grp)))
    sgrp = B.look_groups([look_param(0, node='Glow', inp=1)])[('ID | yacht glaze', 'Glow', 1)]
    m4, _s4, wired4 = fake_mat(colour=False)
    m4.node_tree.nodes['Glow'].inputs[1].is_linked = False
    m4.node_tree.nodes['Glow'].inputs[1].links = []
    m4.node_tree.nodes['Glow'].inputs[1].default_value = 0.7
    check('look scalar unprepared editable: Attribute+ADD(rest) built',
          B.ensure_look_input(m4, 'Glow', 1, sgrp) == {0: (sgrp[0]['prop'], 0.7)} and wired4)

    failed = [n for n, ok, _ in RES if not ok]
    print('BUILDER VERIFY SELFTEST', 'PASS' if not failed else 'FAIL',
          '%d/%d' % (len(RES) - len(failed), len(RES)), failed or '')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
