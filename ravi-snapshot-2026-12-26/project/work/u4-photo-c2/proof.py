"""U4-PHOTO-C2 prep proof (plain Python, no Blender, live spec read-only).

Run from PROJ: python3 work/u4-photo-c2/proof.py
Proves: spec shape/values; capture frame derived on the GEN C2 dump;
print/flash presence spans; existing U5 exposure binding is stale for the
C2 blend (refused by name) and valid only for the old C1 blend;
photo_apply check known-bads refused by name; one hole named (check passes
a synthetic record while exposure files are absent -> application steps
must hash-check file existence explicitly).
"""
import copy, hashlib, json, os, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
sys.path.insert(0, os.path.join(ROOT, 'unit3-build'))
import photo_apply as pa
import check_photo_reexpose as cpr
cpr.RIG_ROOTS = ('Flash', 'B040', 'B040 | Photograph')

fails = []
def check(name, cond, detail=''):
    print(('PASS ' if cond else 'FAIL ') + name, detail)
    if not cond:
        fails.append(name)

spec_path = os.path.join(ROOT, 'unit4-build/spec/photo.json')
spec = pa.load_spec(spec_path)
print('spec', json.dumps(spec, sort_keys=True))
print('spec_sha256', pa.sha256_file(spec_path))
check('capture_frame_is_697', spec['capture_frame'] == 697, spec['capture_frame'])
check('exposure_dir', spec['exposure_dir'] == 'work/u4-photo-reexpose')
check('exposure_dir_absent_now', not os.path.exists(os.path.join(ROOT, spec['exposure_dir'])),
      'whole-unit build must create it by re-exposure, not reuse U5 dir silently')

# Capture derivation on the GEN C2 dump (evaluated, this blend) + v3 dump.
for label, prefix in (('gen-c02', 'unit4-build/dump-gen-c02/gen'),
                      ('v3', 'unit4-build/dump/v3')):
    frame, table = cpr.derive_capture_frame(
        os.path.join(ROOT, prefix),
        os.path.join(ROOT, 'unit4-build/dump/dump-v3.json'),
        os.path.join(ROOT, 'unit4-build/dump/geom-v3.json'))
    print(label, 'derived_capture', frame, 'blade_coverage', table)
    check(label + '_capture_697', frame == 697)

h, mw, pres, idx = cpr.load_dump(os.path.join(ROOT, 'unit4-build/dump-gen-c02/gen'))
print('gen-c02 dump frames', h['frames'][0], h['frames'][-1], 'source', h['source'],
      'sha256_before', h['sha256_before'])
for name in ('Photo | Full frame', 'Flash', 'B040', 'B040 | Photograph'):
    span = cpr.drawn_span(h, mw, pres, idx, name)
    print('drawn_span', name, span)
check('print_span_708_791', cpr.drawn_span(h, mw, pres, idx, 'Photo | Full frame') == (708, 791))

blends = {n: os.path.join(ROOT, 'unit4-build', n) for n in
          ('Picture-04-GEN-c01.blend', 'Picture-04-GEN-c02.blend',
           'Picture-04-GEN-c02-retimed.blend')}
shas = {n: pa.sha256_file(p) for n, p in blends.items()}
for n, s in shas.items():
    print('blend_sha256', n, s)
check('c02_dump_binds_c02_blend', h['sha256_before'] == shas['Picture-04-GEN-c02.blend'])

# Existing U5 exposure: bound to old C1 blend; stale for C2 / whole-unit rebuild.
man = json.load(open(os.path.join(ROOT, 'work/u5-photo-reexpose/manifest-B040.json')))
print('u5_manifest blend_sha256', man['blend_sha256'], 'capture', man['capture_frame'],
      'retimed', man['capture_frame_retimed_1950'])
img = os.path.join(ROOT, 'work/u5-photo-reexpose', spec['images']['draft'])
entry = pa.validate_manifest(spec, man, 'draft', man['blend_sha256'], img)
print('u5_manifest_valid_only_for_its_own_blend_sha', entry['path'], entry['resolution'])
for n in ('Picture-04-GEN-c01.blend', 'Picture-04-GEN-c02.blend', 'Picture-04-GEN-c02-retimed.blend'):
    try:
        pa.validate_manifest(spec, man, 'draft', shas[n], img)
        check('u5_stale_refused_' + n, False, 'accepted stale exposure')
    except pa.PhotoApplyError as e:
        check('u5_stale_refused_' + n, 'stale exposure refused' in str(e), str(e))
# Wrong capture / wrong kind image mutants on the manifest.
for name, mut in (('capture_698', lambda m: m.update(capture_frame=698)),
                  ('capture_bool', lambda m: m.update(capture_frame=True)),
                  ('final_res_in_draft', lambda m: m['images']['draft'].update(resolution=[1280, 720]))):
    m = copy.deepcopy(man); mut(m)
    try:
        pa.validate_manifest(spec, m, 'draft', man['blend_sha256'], img)
        check('manifest_mutant_' + name, False, 'accepted')
    except pa.PhotoApplyError as e:
        check('manifest_mutant_' + name, True, str(e))

# Exposure image bytes match manifest (hash + pixel size).
from PIL import Image
for kind in ('draft', 'final'):
    p = os.path.join(ROOT, 'work/u5-photo-reexpose', spec['images'][kind])
    with Image.open(p) as im:
        size = list(im.size)
    print('exposure', kind, 'sha256', pa.sha256_file(p), 'size', size)
    check('exposure_' + kind + '_hash', pa.sha256_file(p) == man['images'][kind]['sha256'])
    check('exposure_' + kind + '_size', size == spec['resolutions'][kind])

# photo_apply check_record: live C2 blend has no record -> FAIL by name (packed v3 unproven).
c02 = blends['Picture-04-GEN-c02.blend']
check('c02_no_apply_record', not os.path.exists(c02 + '.photo-apply.json'))
probs = pa.check_record(spec, spec_path, 'draft', c02, None)
print('check_no_record', probs)
check('check_no_record_fails', len(probs) == 1 and 'old packed picture' in probs[0])

# Synthetic good record (in memory only) + mutants.
good = {'job': 'U4-PHOTO-C2', 'kind': 'draft',
        'spec': 'unit4-build/spec/photo.json', 'spec_sha256': pa.sha256_file(spec_path),
        'material': spec['material'], 'surfaces': spec['surfaces'],
        'capture_frame': 697,
        'exposure_manifest': 'work/u4-photo-reexpose/manifest.json',
        'exposure_manifest_sha256': '0' * 64,
        'image': 'work/u4-photo-reexpose/B040-exposure-draft.png',
        'image_sha256': '0' * 64,
        'old_image': {'name': 'packed-v3.png', 'filepath': '', 'packed': True},
        'applied_material': spec['material'], 'blend': 'unit4-build/Picture-04-GEN-c02.blend',
        'blend_sha256_before': '0' * 64, 'blend_sha256_after': shas['Picture-04-GEN-c02.blend'],
        'already_applied': False}
probs = pa.check_record(spec, spec_path, 'draft', c02, copy.deepcopy(good))
print('check_synthetic_good', probs)
check('check_synthetic_good_passes', probs == [])
print('HOLE check passes synthetic record while work/u4-photo-reexpose/ is absent:',
      'manifest/image existence+hash are only judged if the files exist;',
      'closed procedurally by hash_check.py (mandatory step 5, plants below);',
      'kit fix owner U4-PHOTO-APPLY-CHECK-FIX scheduled between units')
for name, mut in (('wrong_kind', lambda r: r.update(kind='final')),
                  ('capture_698', lambda r: r.update(capture_frame=698)),
                  ('blend_stale', lambda r: r.update(blend_sha256_after='0' * 64)),
                  ('spec_stale', lambda r: r.update(spec_sha256='0' * 64)),
                  ('old_is_exposure', lambda r: r.update(old_image={'name': spec['images']['draft']})),
                  ('material_wrong', lambda r: r.update(material='Other', applied_material='Other')),
                  ('extra_key', lambda r: r.update(bogus=1)),
                  ('missing_key', lambda r: r.pop('image_sha256'))):
    r = copy.deepcopy(good); mut(r)
    probs = pa.check_record(spec, spec_path, 'draft', c02, r)
    print('check_mutant', name, probs)
    check('check_mutant_' + name, len(probs) >= 1)

# ---- U4-PHOTO-C2-REDO plants (REV-U4-PHOTO-C2 must-fixes 1-3) ----
sys.path.insert(0, os.path.join(ROOT, 'work/u4-photo-c2'))
sys.path.insert(0, os.path.join(ROOT, 'draft'))
import quad_from_dump as qd
import pixel_check as px
print('pixel floor', px.CORR_FLOOR, 'margin', px.CORR_MARGIN)

# Retime frame map derived from the real C2 retime report pauses through
# kit/retime_scene.py's own order_from_pauses (draft/film_gate.retime_order).
import film_gate as fg
rep = json.load(open(os.path.join(
    ROOT, 'unit4-build/Picture-04-GEN-c02-retimed.retime.json')))
order = fg.retime_order(rep['old_frames'], rep['pauses'])
mapped = {f: order.index(f) + 1 for f in (697, 708, 750, 791)}
print('retime pauses', rep['pauses'], 'frames', rep['old_frames'],
      '->', rep['new_frames'], 'mapped', mapped)
check('retime_map', mapped == {697: 688, 708: 699, 750: 741, 791: 782}
      and len(order) == 1950)

# Must-fix 1: final apply binds the pristine pre-apply sha, never the
# applied/retimed sha. U5 manifest stand-in: its blend sha is the pristine
# sha; any other blend sha (applied after, retimed, rebuilt) refuses stale.
final_img = os.path.join(ROOT, 'work/u5-photo-reexpose', spec['images']['final'])
entry = pa.validate_manifest(spec, man, 'final', man['blend_sha256'], final_img)
print('final_apply_on_pristine_sha_ok', entry['path'], entry['resolution'])
for name, bad_sha in (('applied_after_sha', 'a' * 64),
                      ('retimed_sha', shas['Picture-04-GEN-c02-retimed.blend'])):
    try:
        pa.validate_manifest(spec, man, 'final', bad_sha, final_img)
        check('final_apply_refuses_' + name, False, 'accepted stale final apply')
    except pa.PhotoApplyError as e:
        check('final_apply_refuses_' + name, 'stale exposure refused' in str(e), str(e))

# Must-fix 2: quad derivation. Real Unit 3 applied print quad; current GEN
# C2 quad is off-frame and must refuse by name (print not in frame there).
rec3 = qd.calibration_record(os.path.join(ROOT, 'unit3-build/dump/geom-v6.json'),
                             os.path.join(ROOT, 'unit3-build/dump-gen-c05/gen'))
quad3 = qd.derive_quad(os.path.join(ROOT, 'unit3-build/dump-gen-c05/gen'),
                       rec3, 3010, (512, 288))
print('u3_quad_f3010', [(round(x, 1), round(y, 1)) for x, y in quad3])
check('u3_quad', all(abs(x - ex) < 0.2 and abs(y - ey) < 0.2
                     for (x, y), (ex, ey) in zip(
                         quad3, [(12.8, 12.0), (115.2, 12.0),
                                 (115.2, 69.6), (12.8, 69.6)])))
rec4 = qd.calibration_record(os.path.join(ROOT, 'unit4-build/dump/geom-v3.json'),
                             os.path.join(ROOT, 'unit4-build/dump-gen-c02/gen'))
for name, fn in (
        ('u4_gen_quad_off_frame',
         lambda: qd.derive_quad(os.path.join(ROOT, 'unit4-build/dump-gen-c02/gen'),
                                rec4, 750, (512, 288))),
        ('quad_record_sha_mismatch',
         lambda: qd.derive_quad(os.path.join(ROOT, 'unit4-build/dump-gen-c02/gen'),
                                dict(rec4, blend_sha256='b' * 64), 750, (512, 288))),
        ('quad_frame_outside_dump',
         lambda: qd.derive_quad(os.path.join(ROOT, 'unit3-build/dump-gen-c05/gen'),
                                rec3, 2000, (512, 288))),
        ('quad_surface_missing',
         lambda: qd.derive_quad(os.path.join(ROOT, 'unit3-build/dump-gen-c05/gen'),
                                {'blend_sha256': rec3['blend_sha256'],
                                 'surface': {'name': 'Nope',
                                             'bbox_min': rec3['surface']['bbox_min'],
                                             'bbox_max': rec3['surface']['bbox_max']}},
                                3010, (512, 288)))):
    try:
        fn()
        check(name, False, 'accepted')
    except qd.QuadRefuse as e:
        print(name, 'refused by name:', e)
        check(name, True)

# Must-fix 3: hash_check.py chain plants on a hermetic temp root.
import subprocess
import tempfile
with tempfile.TemporaryDirectory(prefix='u4-photo-hash-') as tmp:
    def w(rel, data):
        p = os.path.join(tmp, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'wb') as f:
            f.write(data if isinstance(data, bytes) else data.encode())
        return p

    def wj(rel, obj):
        return w(rel, json.dumps(obj))

    spec_rel = 'unit4-build/spec/photo.json'
    w(spec_rel, open(spec_path, 'rb').read())
    pristine = w('unit4-build/Picture-04-GEN-whole-preapply.blend', b'pristine')
    applied = w('unit4-build/Picture-04-GEN-whole.blend', b'applied-draft')
    retimed = w('unit4-build/Picture-04-GEN-whole-retimed.blend', b'retimed')
    exp_dir = spec['exposure_dir']
    img_d = w(os.path.join(exp_dir, spec['images']['draft']), b'draft-image')
    img_f = w(os.path.join(exp_dir, spec['images']['final']), b'final-image')
    old_png = w(os.path.join(exp_dir, 'old-packed.png'), b'old-packed')
    manifest = {'capture_frame': 697, 'blend_sha256': pa.sha256_file(pristine),
                'camera': 'Camera | Wide',
                'images': {k: {'path': spec['images'][k],
                               'resolution': spec['resolutions'][k],
                               'sha256': pa.sha256_file(p)}
                           for k, p in (('draft', img_d), ('final', img_f))}}
    man_path = wj(os.path.join(exp_dir, spec['manifest']), manifest)
    wj(os.path.join(exp_dir, 'old-packed.json'),
       {'blend_sha256': pa.sha256_file(pristine),
        'old_image': {'name': 'packed-v3.png'},
        'old_packed_sha256': pa.sha256_file(old_png),
        'surface': {'name': 'Photo | Full frame',
                    'bbox_min': [-0.4114285707473755, -0.2314285784959793, 0.0],
                    'bbox_max': [0.4114285707473755, 0.2314285784959793, 0.0]}})
    record = {'job': 'U3-PHOTO-APPLY', 'kind': 'draft', 'spec': spec_rel,
              'spec_sha256': pa.sha256_file(os.path.join(tmp, spec_rel)),
              'material': spec['material'], 'surfaces': spec['surfaces'],
              'capture_frame': 697,
              'exposure_manifest': os.path.join(exp_dir, spec['manifest']),
              'exposure_manifest_sha256': pa.sha256_file(man_path),
              'image': os.path.join(exp_dir, spec['images']['draft']),
              'image_sha256': pa.sha256_file(img_d),
              'old_image': {'name': 'packed-v3.png', 'filepath': '', 'packed': True},
              'applied_material': spec['material'],
              'blend': 'unit4-build/Picture-04-GEN-whole.blend',
              'blend_sha256_before': pa.sha256_file(pristine),
              'blend_sha256_after': pa.sha256_file(applied),
              'already_applied': False}
    wj('unit4-build/Picture-04-GEN-whole.blend.photo-apply.json', record)
    report = {'src': applied, 'dst': retimed, 'pauses': [[119, -9], [1290, -3]],
              'old_frames': 1962, 'new_frames': 1950,
              'src_sha256': pa.sha256_file(applied),
              'dst_sha256': pa.sha256_file(retimed), 'curve_mismatches': 0}
    rep_path = wj('unit4-build/Picture-04-GEN-whole-retimed.retime.json', report)
    base_cmd = [sys.executable, os.path.join(ROOT, 'work/u4-photo-c2/hash_check.py'),
                '--root', tmp, '--spec', spec_rel, '--kind', 'draft',
                '--blend', 'unit4-build/Picture-04-GEN-whole.blend',
                '--pristine-blend', 'unit4-build/Picture-04-GEN-whole-preapply.blend',
                '--retimed-blend', 'unit4-build/Picture-04-GEN-whole-retimed.blend',
                '--retime-report',
                'unit4-build/Picture-04-GEN-whole-retimed.retime.json',
                '--still-frame-basis', '750']

    def run_hash(cmd=base_cmd):
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        return r.returncode, r.stdout + r.stderr

    rc, out = run_hash()
    print('hash_check_good rc', rc)
    print(out)
    check('hash_check_good_chain', rc == 0 and 'retimed_still_frame 741' in out)
    saved = {p: open(p, 'rb').read() for p in (man_path, img_d, old_png, rep_path)}
    for name, path, needle in (
            ('absent_manifest', man_path, 'exposure_manifest_exists'),
            ('absent_image', img_d, 'exposure_image_exists'),
            ('absent_old_packed', old_png, 'old_packed_image_exists')):
        os.unlink(path)
        rc, out = run_hash()
        print('hash_check', name, 'rc', rc)
        check('hash_check_' + name, rc == 1 and needle in out, needle)
        w(os.path.relpath(path, tmp), saved[path])
    bad_report = dict(report, src_sha256='c' * 64)
    wj(os.path.relpath(rep_path, tmp), bad_report)
    rc, out = run_hash()
    check('hash_check_retime_src_mismatch',
          rc == 1 and 'retime_src_is_applied_blend' in out)
    wj(os.path.relpath(rep_path, tmp), report)
    rc, out = run_hash(base_cmd[:-1] + ['125'])
    print('hash_check dropped still frame rc', rc)
    check('hash_check_still_frame_dropped',
          rc == 1 and 'still_frame_not_dropped' in out)

    # U4-PHOTO-C2-REDO2 plants (REV-U4-PHOTO-C2-REDO must-fix): wrong-type
    # JSON must FAIL by name, never silently skip its check group.
    old_rec_path = os.path.join(tmp, exp_dir, 'old-packed.json')
    record_path = os.path.join(
        tmp, 'unit4-build/Picture-04-GEN-whole.blend.photo-apply.json')
    saved2 = {p: open(p, 'rb').read()
              for p in (man_path, old_rec_path, rep_path, record_path)}

    def restore2():
        for p, data in saved2.items():
            w(os.path.relpath(p, tmp), data)

    # Manifest non-object, record sha matching the planted file (so only
    # the type guard can refuse): list, falsy scalar shapes.
    for shape in ([], 0, '', False):
        wj(os.path.relpath(man_path, tmp), shape)
        rec = dict(record, exposure_manifest_sha256=pa.sha256_file(man_path))
        wj(os.path.relpath(record_path, tmp), rec)
        rc, out = run_hash()
        print('hash_check manifest non-object', repr(shape), 'rc', rc)
        check('hash_check_manifest_non_object_%s' % type(shape).__name__,
              rc == 1 and 'FAIL exposure_manifest_is_object' in out)
        restore2()
    # Old-packed record non-object (its sha is bound nowhere else).
    wj(os.path.relpath(old_rec_path, tmp), [])
    rc, out = run_hash()
    print('hash_check old-packed record non-object rc', rc)
    check('hash_check_old_record_non_object',
          rc == 1 and 'FAIL old_packed_record_is_object' in out)
    restore2()
    # Retime report non-object.
    wj(os.path.relpath(rep_path, tmp), [])
    rc, out = run_hash()
    print('hash_check retime report non-object rc', rc)
    check('hash_check_retime_report_non_object',
          rc == 1 and 'FAIL retime_report_is_object' in out)
    restore2()
    # old_image name missing on both sides (None == None used to pass),
    # and missing on the record side only.
    old_rec_good = json.loads(saved2[old_rec_path])
    for name, rec_oi, ext_oi in (
            ('both', {}, {}),
            ('record_only', {}, old_rec_good['old_image']),
            ('extraction_only', record['old_image'], {})):
        wj(os.path.relpath(record_path, tmp), dict(record, old_image=rec_oi))
        wj(os.path.relpath(old_rec_path, tmp),
           dict(old_rec_good, old_image=ext_oi))
        rc, out = run_hash()
        print('hash_check old_image name missing', name, 'rc', rc)
        check('hash_check_old_image_name_missing_' + name,
              rc == 1 and 'FAIL old_image_name_present' in out)
        restore2()
    # Nested non-objects in the same groups refuse by name, never crash:
    # manifest images entry, old_image itself.
    man_good = json.loads(saved2[man_path])
    wj(os.path.relpath(man_path, tmp),
       dict(man_good, images={'draft': [], 'final': man_good['images']['final']}))
    rec = dict(record, exposure_manifest_sha256=pa.sha256_file(man_path))
    wj(os.path.relpath(record_path, tmp), rec)
    rc, out = run_hash()
    print('hash_check manifest image entry non-object rc', rc)
    check('hash_check_manifest_image_entry_non_object',
          rc == 1 and 'FAIL manifest_image_entry_is_object' in out)
    restore2()
    wj(os.path.relpath(record_path, tmp), dict(record, old_image=[]))
    rc, out = run_hash()
    print('hash_check old_image non-object rc', rc)
    check('hash_check_old_image_non_object',
          rc == 1 and 'FAIL old_image_name_present' in out)
    restore2()
    rc, out = run_hash()
    check('hash_check_good_chain_after_redo2_plants', rc == 0)

    # U4-PHOTO-C2-REDO3 plants (REV-U4-PHOTO-C2-REDO2 must-fix + archive):
    # JSON null at every load site FAILs by name (load_json's missing
    # sentinel is distinct from a loaded null, never a silent skip);
    # retime report non-string src/dst FAIL by name, never a traceback.
    wj(os.path.relpath(man_path, tmp), None)
    rec = dict(record, exposure_manifest_sha256=pa.sha256_file(man_path))
    wj(os.path.relpath(record_path, tmp), rec)
    rc, out = run_hash()
    print('hash_check manifest null rc', rc)
    check('hash_check_manifest_null',
          rc == 1 and 'FAIL exposure_manifest_is_object' in out)
    restore2()
    wj(os.path.relpath(old_rec_path, tmp), None)
    rc, out = run_hash()
    print('hash_check old-packed record null rc', rc)
    check('hash_check_old_record_null',
          rc == 1 and 'FAIL old_packed_record_is_object' in out)
    restore2()
    wj(os.path.relpath(rep_path, tmp), None)
    rc, out = run_hash()
    print('hash_check retime report null rc', rc)
    check('hash_check_retime_report_null',
          rc == 1 and 'FAIL retime_report_is_object' in out)
    restore2()
    wj(os.path.relpath(record_path, tmp), None)
    rc, out = run_hash()
    print('hash_check apply record null rc', rc)
    check('hash_check_record_null',
          rc == 1 and 'apply record is not a JSON object' in out
          and 'missing/unreadable' not in out)
    restore2()
    for name, field, shape, needle in (
            ('src', 'src', 123, 'FAIL retime_src_path'),
            ('dst', 'dst', 123, 'FAIL retime_dst_path'),
            ('dst_list', 'dst', [], 'FAIL retime_dst_path')):
        wj(os.path.relpath(rep_path, tmp), dict(report, **{field: shape}))
        rc, out = run_hash()
        print('hash_check retime', name, 'non-string rc', rc)
        check('hash_check_retime_' + name + '_non_string',
              rc == 1 and needle in out and 'Traceback' not in out)
        restore2()
    rc, out = run_hash()
    check('hash_check_good_chain_after_redo3_plants', rc == 0)

# Step-3 extraction script: compile-checked (Blender run is build-time).
import py_compile
for script in ('extract_old_packed.py', 'quad_from_dump.py',
               'hash_check.py', 'pixel_check.py'):
    py_compile.compile(os.path.join(ROOT, 'work/u4-photo-c2', script),
                       doraise=True)
    print('compile_ok', script)
check('scripts_compile', True)

print('basis frames 1962 retimed 1950 still_frame 750 retimed_still 741')
print('RESULT', 'FAIL ' + str(fails) if fails else 'PASS all')
sys.exit(1 if fails else 0)
