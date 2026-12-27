"""REDO2-U3-GEN-C5-PHOTO-CHECK probe: blend_binding_problems on live shapes.

Live inputs (read-only): work/u3-photo-reexpose/manifest.json (pre-apply
blend 4d37ea4b), unit3-build/dump-gen-c05/gen.json header (applied blend
1704572d), unit3-build/Picture-03-GEN-c05.blend.photo-apply.json (record
binding before->after). Plants mutate in-memory copies only.
Also runs ops known_bad_shapes.assert_all_fail on the binding helper
(worker_build self-probe for a changed check), with equivalent mutants
allowed by name+reason.
Run from PROJ: python3 work/redo2-u3-gen-c5-photo-check/probe.py
"""
import copy, json, os, sys, tempfile

PROJ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(PROJ, 'unit3-build'))
sys.path.insert(0, os.path.expanduser(
    '~/workspace/goals/section-zero-blender-film/hidden_files/ops'))
import check_photo_reexpose as cpr

manifest = json.load(open(os.path.join(PROJ, 'work/u3-photo-reexpose/manifest.json')))
header = json.load(open(os.path.join(PROJ, 'unit3-build/dump-gen-c05/gen.json')))
record = json.load(open(os.path.join(
    PROJ, 'unit3-build/Picture-03-GEN-c05.blend.photo-apply.json')))
PRE, APPLIED = manifest['blend_sha256'], header['sha256_before']
assert PRE == record['blend_sha256_before'] and APPLIED == record['blend_sha256_after']
assert PRE != APPLIED

fails = []


def case(name, problems, want_pass, needle=None):
    ok = (not problems) if want_pass else bool(problems)
    if needle and not any(needle in p for p in problems):
        ok = False
    print('%s %-34s %s' % ('PASS' if ok else 'PROBE-FAIL', name, problems[:1]))
    if not ok:
        fails.append(name)


def mut(base, **kw):
    d = copy.deepcopy(base)
    for k, v in kw.items():
        if v is ...:
            d.pop(k, None)
        else:
            d[k] = v
    return d


# honest shapes
case('live-applied-record-given', cpr.blend_binding_problems(manifest, header, record), True)
case('live-applied-discovery', cpr.blend_binding_problems(manifest, header), True)
case('pre-apply-direct', cpr.blend_binding_problems(
    manifest, mut(header, sha256_before=PRE), None), True)
case('header-no-sha-refused', cpr.blend_binding_problems(
    manifest, mut(header, sha256_before=...), None),
    False, 'carries no sha256_before')
case('header-sha-int-refused', cpr.blend_binding_problems(
    manifest, mut(header, sha256_before=7), None),
    False, 'carries no sha256_before')
# wrong before / after (the reviewer's known-bads)
case('wrong-before', cpr.blend_binding_problems(
    manifest, header, mut(record, blend_sha256_before='c' * 64)),
    False, 'blend_sha256_before')
case('wrong-after', cpr.blend_binding_problems(
    manifest, header, mut(record, blend_sha256_after='d' * 64)),
    False, 'blend_sha256_after')
case('swapped-before-after', cpr.blend_binding_problems(
    manifest, header, mut(record, blend_sha256_before=APPLIED,
                          blend_sha256_after=PRE)), False, 'blend_sha256_before')
case('both-wrong', cpr.blend_binding_problems(
    manifest, header, mut(record, blend_sha256_before='c' * 64,
                          blend_sha256_after='d' * 64)), False, 'blend_sha256_after')
# missing / malformed record
case('record-none', cpr.blend_binding_problems(manifest, header, None),
     False, 'no photo-apply record binds')
case('record-empty', cpr.blend_binding_problems(manifest, header, {}),
     False, 'blend_sha256_before')
case('record-missing-before', cpr.blend_binding_problems(
    manifest, header, mut(record, blend_sha256_before=...)),
    False, 'blend_sha256_before')
case('record-missing-after', cpr.blend_binding_problems(
    manifest, header, mut(record, blend_sha256_after=...)),
    False, 'blend_sha256_after')
for name, bad in [('record-str', 'x'), ('record-list', []), ('record-int', 7),
                  ('record-bool', True)]:
    case(name, cpr.blend_binding_problems(manifest, header, bad),
         False, 'not a JSON object')
# hostile field shapes (values, not spellings)
for name, bad in [('before-none', None), ('before-bool', True),
                  ('before-int', 7), ('before-huge-int', 10 ** 400),
                  ('before-nan', float('nan')), ('before-list', [PRE]),
                  ('before-empty', '')]:
    case(name, cpr.blend_binding_problems(
        manifest, header, mut(record, blend_sha256_before=bad)),
        False, 'blend_sha256_before')
for name, bad in [('after-none', None), ('after-bool', False),
                  ('after-dict', {'sha': APPLIED})]:
    case(name, cpr.blend_binding_problems(
        manifest, header, mut(record, blend_sha256_after=bad)),
        False, 'blend_sha256_after')
# manifest side hostile
case('manifest-blend-missing', cpr.blend_binding_problems(
    mut(manifest, blend_sha256=...), header, record), False,
     'manifest carries no blend_sha256')
case('manifest-blend-int', cpr.blend_binding_problems(
    mut(manifest, blend_sha256=7), header, record), False,
     'manifest carries no blend_sha256')
case('manifest-not-object', cpr.blend_binding_problems(
    'x', header, record), False, 'manifest carries no blend_sha256')
# vacuous equalities (REV-REDO-U3-GEN-C5-PHOTO-CHECK must-fix): both
# sides missing/empty/non-SHA compare equal; must refuse by name.
case('both-before-missing', cpr.blend_binding_problems(
    mut(manifest, blend_sha256=...), header,
    mut(record, blend_sha256_before=...)), False,
     'manifest carries no blend_sha256')
case('both-before-empty', cpr.blend_binding_problems(
    mut(manifest, blend_sha256=''), header,
    mut(record, blend_sha256_before='')), False,
     'manifest carries no blend_sha256')
case('both-before-int7', cpr.blend_binding_problems(
    mut(manifest, blend_sha256=7), header,
    mut(record, blend_sha256_before=7)), False,
     'manifest carries no blend_sha256')
case('both-before-list', cpr.blend_binding_problems(
    mut(manifest, blend_sha256=['x']), header,
    mut(record, blend_sha256_before=['x'])), False,
     'manifest carries no blend_sha256')
case('both-before-bool', cpr.blend_binding_problems(
    mut(manifest, blend_sha256=True), header,
    mut(record, blend_sha256_before=True)), False,
     'manifest carries no blend_sha256')
case('both-before-dict', cpr.blend_binding_problems(
    mut(manifest, blend_sha256={'sha': PRE}), header,
    mut(record, blend_sha256_before={'sha': PRE})), False,
     'manifest carries no blend_sha256')
# record-side guard alone (honest manifest/header)
case('record-before-empty-guard', cpr.blend_binding_problems(
    manifest, header, mut(record, blend_sha256_before='')), False,
     'carries no blend_sha256_before')
case('record-after-empty-guard', cpr.blend_binding_problems(
    manifest, header, mut(record, blend_sha256_after='')), False,
     'carries no blend_sha256_after')
case('record-after-int-guard', cpr.blend_binding_problems(
    manifest, header, mut(record, blend_sha256_after=7)), False,
     'carries no blend_sha256_after')
# discovery failures by name
case('discovery-source-missing', cpr.blend_binding_problems(
    manifest, mut(header, source=...)), False, 'names no source blend')
case('discovery-source-int', cpr.blend_binding_problems(
    manifest, mut(header, source=7)), False, 'names no source blend')
with tempfile.TemporaryDirectory(prefix='photo-check-probe-') as tmp:
    blend = os.path.join(tmp, 'x.blend')
    case('discovery-record-absent', cpr.blend_binding_problems(
        manifest, mut(header, source=blend)), False, 'no readable photo-apply record')
    open(blend + '.photo-apply.json', 'w').write('{not json')
    case('discovery-record-malformed', cpr.blend_binding_problems(
        manifest, mut(header, source=blend)), False, 'no readable photo-apply record')
    json.dump(mut(record, blend_sha256_after='d' * 64),
              open(blend + '.photo-apply.json', 'w'))
    case('discovery-record-wrong-after', cpr.blend_binding_problems(
        manifest, mut(header, source=blend)), False, 'blend_sha256_after')
    json.dump(record, open(blend + '.photo-apply.json', 'w'))
    case('discovery-record-honest-copy', cpr.blend_binding_problems(
        manifest, mut(header, source=blend)), True)

# known-bad catalogue on the changed check (binding helper as a pure check)
import known_bad_shapes
base = {'manifest': {'blend_sha256': PRE},
        'gen_header': {'sha256_before': APPLIED, 'source': header['source']},
        'record': {'blend_sha256_before': PRE, 'blend_sha256_after': APPLIED}}


def check(x):
    if not isinstance(x, dict):
        return False
    return not cpr.blend_binding_problems(x.get('manifest'), x.get('gen_header'),
                                          x.get('record', 'discover'))


SRC = 'source is only the discovery path for the record; with the record ' \
      'given it is unread, and the discovery path itself is probed above ' \
      '(discovery-source-missing/-int, discovery-record-absent/-malformed)'
DISC = 'wrapper artifact: deleting/renaming the record key makes the ' \
       'wrapper discover the live record beside the source blend, which ' \
       'honestly binds; a truly absent record file FAILs by name ' \
       '(discovery-record-absent above)'
EXTRA = 'manifest/header/record are rich documents; this check reads its ' \
        'named fields only (record key-set exactness is kit/photo_apply.py ' \
        'check, judged beside the draft)'
allow = {}
for shape, labels, why in [
        ('missing_vs_empty',
         ['record deleted', 'gen_header.source deleted',
          'gen_header.source set None', 'gen_header.source set []',
          'gen_header.source set {}', "gen_header.source set ''"], SRC),
        ('proof_not_content_bound',
         ['gen_header.source data mutated, proof untouched'], SRC),
        ('enum_and_spelling',
         ["gen_header.source string -> 'FOO'",
          "gen_header.source string -> '/HOME/HATCH/WORKSPACE/PROJECTS/"
          "SECTION-ZERO-BLENDER/UNIT3-BUILD/PICTURE-03-GEN-C05.BLEND'",
          "gen_header.source string -> ' /home/hatch/workspace/projects/"
          "section-zero-blender/unit3-build/Picture-03-GEN-c05.blend '",
          "gen_header.source string -> '/home/hatch/workspace/projects/"
          "section-zero-blender/unit3-build/Picture-03-GEN-c05.blend+x'",
          'gen_header.source key renamed (typo)'], SRC),
        ('enum_and_spelling', ['record key renamed (typo)'], DISC),
        ('set_equality_both_ways',
         ['record container/entry deleted'], DISC),
        ('set_equality_both_ways',
         ['gen_header.source container/entry deleted'], SRC),
        ('set_equality_both_ways',
         ['<root> extra entry invented', 'manifest extra entry invented',
          'gen_header extra entry invented', 'record extra entry invented'],
         EXTRA)]:
    for label in labels:
        allow[(shape, label)] = why
na = ['declared_evidence_skipped', 'duplicate_keep_last',
      'bool_fraction_as_int', 'nonfinite_value', 'one_side_only',
      'identity_swap_count_preserving', 'boundary_and_span',
      'malformed_mixed_entries', 'timestamp_value', 'matrix_improper',
      'tolerance_perturbation', 'wrong_container', 'extent_vs_origin']
try:
    report = known_bad_shapes.assert_all_fail(
        check, base, allow_surviving=allow, allow_not_applicable=na)
    killed = sum(v['mutants'] - len(v['passed_wrong'])
                 for v in report.values())
    print('catalogue assert_all_fail PASS: %d mutants killed, %d surviving '
          'allowed equivalent, %d shapes not applicable (no numeric/span/'
          'matrix/container field in the binding input)'
          % (killed, len(allow), len(na)))
except AssertionError as e:
    print('PROBE-FAIL catalogue:', e)
    fails.append('catalogue')
print('PROBE', 'FAIL ' + str(fails) if fails else 'ALL PASS')
sys.exit(1 if fails else 0)
