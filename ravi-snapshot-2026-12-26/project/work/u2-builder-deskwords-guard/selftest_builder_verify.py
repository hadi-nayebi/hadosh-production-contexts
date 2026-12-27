"""kit/selftest_builder_verify.py: prove the builder VERIFY path derives from the spec under
build (U2-BUILDER-VERIFY-GEN, Dec 25 2026), in plain Python, before any Blender session.

    python3 kit/selftest_builder_verify.py    (exit 1 on FAIL; wired into kit/ci.py CHECKS)

Enumeration: verify entry points x both live specs (unit1-build/spec, unit2-build/spec).
  POSITIVE  Unit 1 behaviour identical: proof/hide frames exact legacy tuples, pencil rig +
            reference path, dash entry + proof path, sign intended-difference, aliases,
            rig helpers, camera rig matrix. Unit 2: quantile frames inside its own range,
            no pencil/dash declared -> verify_pencil/verify_dash return None (fake bpy),
            camera expectation finite, helpers from the declared camera, no aliases/sign.
  NEGATIVE  declared-but-missing proof fails closed: pencil rig with asserts.ref missing /
            pointing nowhere / empty or malformed evidence (frames={}, entry missing
            tip/eraser/reveal, drawing_frames not a pair); dash entry with spec missing /
            proof count mismatched, and every procedural entry shape the builder consumes
            (kit typo, spec renamed, no kit field, job-only) detected, never skipped;
            unknown anim rig job; two pencil rigs / two dash entries. Each must raise.
build_unit is imported with a fake bpy/mathutils (its verify_* derivation is pure until it
touches scene objects; the undeclared-feature and fail-closed paths never do).
"""
import copy, json, os, sys, tempfile, types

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


def spec_copy(mutate):
    """Temp spec dir holding only the layers verify derivation reads, mutated."""
    d = tempfile.mkdtemp(prefix='builder-verify-', dir=P('work'))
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
    # helpers derive from the declared camera: U2-CAM-RIG declared a dolly rig, so its
    # two rails are the helpers (a keyed camera would give none); aliases/sign stay none.
    check('U2 no aliases/sign rule, helpers from declared camera',
          X.composition_aliases(u2['assets'], u2['sets']) == {}
          and X.rig_helpers(u2['camera']) == ({'Camera rig | camera rail', 'Camera rig | aim rail'}
                                              if u2['camera'].get('rig') else set())
          and not any(X.composition_intended(u2['layout'], n, 2748) for n in list(u2['layout']['objects'])[:50]))
    check('U2 camera expectation finite',
          np.isfinite(X.camera_expected(u2['camera'], u2['layout'], u2['anim'], 1375)).all())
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

    failed = [n for n, ok, _ in RES if not ok]
    print('BUILDER VERIFY SELFTEST', 'PASS' if not failed else 'FAIL',
          '%d/%d' % (len(RES) - len(failed), len(RES)), failed or '')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
