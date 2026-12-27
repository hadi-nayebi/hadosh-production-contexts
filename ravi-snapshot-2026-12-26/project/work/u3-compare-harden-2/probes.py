"""U3-COMPARE-HARDEN-2 own probes beyond reviewer plants. Reuses round-1 harness
(scene/run_case/entry) by exec'ing probes.py up to its case list; live compare code.
Each case asserts its expected verdict/fail-kind; exit 1 on any mismatch."""
import os, sys
src = open(os.path.join(os.path.dirname(__file__), '..', 'u3-compare-harden', 'probes.py')).read()
exec(src.split("run_case('honest'")[0])

SIGN = {'differences': [{'id': 'workshop-sign-linked', 'objects': ['Extra'],
        'span': '1-10', 'presence_difference': True}], 'built_names': {}, 'replaced_by': {}}
bad = []
def expect(name, want_rc, want_kind, decl, gen_kw=None, ref_kw=None):
    rc, proof = run_case(name, decl, gen_kw=gen_kw, ref_kw=ref_kw)
    kinds = {f[2] for f in proof['fails']}
    ok = rc == want_rc and (want_kind is None or want_kind in kinds)
    print('  expect rc=%d kind=%s -> %s' % (want_rc, want_kind, 'OK' if ok else 'MISMATCH'))
    if not ok:
        bad.append(name)

# sign: boundary y=3.5 exactly fails (strict >), just above passes
expect('sign-y-boundary', 1, 'sign-place', SIGN,
       gen_kw={'extra': True, 'extra_y': 3.5}, ref_kw={'extra': True, 'extra_pres': 0})
expect('sign-y-just-above', 0, None, SIGN,
       gen_kw={'extra': True, 'extra_y': 3.5001}, ref_kw={'extra': True, 'extra_pres': 0})
# sign drawn in v6 only (GEN dropped): sign-absent, not covered by presence_difference
expect('sign-gen-dropped-ref-drawn', 1, 'sign-absent', SIGN,
       gen_kw={'extra': True, 'extra_pres': 0, 'extra_y': 4.0}, ref_kw={'extra': True})
# sign object missing from GEN dump entirely
expect('sign-missing-gen-key', 1, 'sign-absent', SIGN,
       gen_kw={}, ref_kw={'extra': True, 'extra_pres': 0})
# sign honest both drawn at back: PASS (matrix not judged, colour equal)
expect('sign-both-drawn-ok', 0, None, SIGN,
       gen_kw={'extra': True, 'extra_y': 4.0}, ref_kw={'extra': True, 'extra_y': 4.0})
# judge + presence_difference False is not a contradiction
expect('judge-presence-diff-false', 0, None,
       entry(span='3-10', judge={'kind': 'time-shift', 'shift_frames': 2},
             presence_difference=False),
       gen_kw={'box_x': lambda f: (f - 2) * 0.01 if f >= 3 else f * 0.01},
       ref_kw={'box_x': lambda f: f * 0.01})
# removed_v6 / must_not_draw_gen hostile shapes, each refused by name
for field in ('removed_v6', 'must_not_draw_gen'):
    for tag, val in (('dict', {'Box': 1}), ('int-in-list', [123]), ('padded', [' Box']),
                     ('empty-str', ['']), ('falsy-zero', 0), ('falsy-str', ''),
                     ('falsy-bool', False), ('unhashable', [['Box']])):
        expect('%s-%s' % (field.replace('_', '-'), tag), 1, 'declaration-shape',
               entry(**{field: val}))
# valid declarations still judge: drawn-but-removed, stale removed entry
expect('must-not-draw-valid', 1, 'drawn-but-removed', entry(must_not_draw_gen=['Box']))
expect('removed-v6-valid-drawn', 1, 'drawn-but-removed', entry(removed_v6=['Box']))
expect('removed-v6-stale', 1, 'removed-not-in-v6', entry(removed_v6=['Nope']))
expect('removed-empty-list-ok', 0, None, entry(removed_v6=[], must_not_draw_gen=[]))

print('PROBES', 'FAIL %s' % bad if bad else 'ALL PASS')
sys.exit(1 if bad else 0)
