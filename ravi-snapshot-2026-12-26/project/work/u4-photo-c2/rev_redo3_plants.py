"""REV-U4-PHOTO-C2-REDO3 reviewer plants: missing vs null vs unreadable
named distinctly at all four hash_check load sites; retime src/dst
empty/bool/None/missing; OSError branch; hash_of None conflations.
Hermetic temp root. Run from PROJ under cpulock --job REV-U4-PHOTO-C2-REDO3.
"""
import importlib.util, json, os, subprocess, sys, tempfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import photo_apply as pa
spec = pa.load_spec(os.path.join(ROOT, 'unit4-build/spec/photo.json'))
results = []

with tempfile.TemporaryDirectory(prefix='rev-redo3-') as tmp:
    def w(rel, data):
        p = os.path.join(tmp, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'wb') as f:
            f.write(data if isinstance(data, bytes) else data.encode())
        return p
    def wj(rel, obj):
        return w(rel, json.dumps(obj))
    spec_rel = 'unit4-build/spec/photo.json'
    w(spec_rel, open(os.path.join(ROOT, spec_rel), 'rb').read())
    pristine = w('unit4-build/Picture-04-GEN-whole-preapply.blend', b'pristine')
    applied = w('unit4-build/Picture-04-GEN-whole.blend', b'applied-draft')
    retimed = w('unit4-build/Picture-04-GEN-whole-retimed.blend', b'retimed')
    exp = spec['exposure_dir']
    img_d = w(os.path.join(exp, spec['images']['draft']), b'draft-image')
    img_f = w(os.path.join(exp, spec['images']['final']), b'final-image')
    old_png = w(os.path.join(exp, 'old-packed.png'), b'old-packed')
    manifest = {'capture_frame': 697, 'blend_sha256': pa.sha256_file(pristine),
                'images': {k: {'path': spec['images'][k],
                               'resolution': spec['resolutions'][k],
                               'sha256': pa.sha256_file(p)}
                           for k, p in (('draft', img_d), ('final', img_f))}}
    man_rel = os.path.join(exp, spec['manifest'])
    man_path = wj(man_rel, manifest)
    old_rec = {'blend_sha256': pa.sha256_file(pristine),
               'old_image': {'name': 'packed-v3.png'},
               'old_packed_sha256': pa.sha256_file(old_png)}
    old_rel = os.path.join(exp, 'old-packed.json'); wj(old_rel, old_rec)
    record = {'job': 'X', 'kind': 'draft', 'spec': spec_rel,
              'spec_sha256': pa.sha256_file(os.path.join(tmp, spec_rel)),
              'material': spec['material'], 'surfaces': spec['surfaces'],
              'capture_frame': 697, 'exposure_manifest': man_rel,
              'exposure_manifest_sha256': pa.sha256_file(man_path),
              'image': os.path.join(exp, spec['images']['draft']),
              'image_sha256': pa.sha256_file(img_d),
              'old_image': {'name': 'packed-v3.png'},
              'applied_material': spec['material'],
              'blend': 'unit4-build/Picture-04-GEN-whole.blend',
              'blend_sha256_before': pa.sha256_file(pristine),
              'blend_sha256_after': pa.sha256_file(applied),
              'already_applied': False}
    rec_rel = 'unit4-build/Picture-04-GEN-whole.blend.photo-apply.json'
    wj(rec_rel, record)
    report = {'src': applied, 'dst': retimed, 'pauses': [[119, -9], [1290, -3]],
              'old_frames': 1962, 'new_frames': 1950,
              'src_sha256': pa.sha256_file(applied),
              'dst_sha256': pa.sha256_file(retimed), 'curve_mismatches': 0}
    rep_rel = 'unit4-build/Picture-04-GEN-whole-retimed.retime.json'
    wj(rep_rel, report)
    base = [sys.executable, os.path.join(ROOT, 'work/u4-photo-c2/hash_check.py'),
            '--root', tmp, '--spec', spec_rel, '--kind', 'draft',
            '--blend', 'unit4-build/Picture-04-GEN-whole.blend',
            '--pristine-blend', 'unit4-build/Picture-04-GEN-whole-preapply.blend',
            '--retimed-blend', 'unit4-build/Picture-04-GEN-whole-retimed.blend',
            '--retime-report', rep_rel, '--still-frame-basis', '750']
    rels = [spec_rel, man_rel, old_rel, rec_rel, rep_rel,
            'unit4-build/Picture-04-GEN-whole.blend',
            'unit4-build/Picture-04-GEN-whole-preapply.blend',
            'unit4-build/Picture-04-GEN-whole-retimed.blend',
            os.path.join(exp, 'old-packed.png')]
    good = {r: open(os.path.join(tmp, r), 'rb').read() for r in rels}
    def restore():
        for r, d in good.items():
            p = os.path.join(tmp, r)
            if os.path.isdir(p):
                os.rmdir(p)
            w(r, d)
    def run():
        r = subprocess.run(base, capture_output=True, text=True, timeout=60)
        return r.returncode, r.stdout + r.stderr
    def plant(name, mutate, needles, absent=()):
        restore(); mutate()
        rc, out = run()
        ok = (rc == 1 and all(n in out for n in needles)
              and all(n not in out for n in absent) and 'Traceback' not in out)
        print('PLANT', name, 'rc', rc, 'OK' if ok else 'BAD', needles,
              'absent', absent)
        if not ok:
            print(out)
        results.append((name, ok)); restore()

    rc, out = run()
    print('PLANT good_chain rc', rc, 'OK' if rc == 0 else 'BAD')
    results.append(('good_chain', rc == 0))

    # Four load sites x missing / null / invalid / empty / directory.
    sites = [
        ('record', rec_rel, 'apply_record',
         'apply record is not a JSON object'),
        ('manifest', man_rel, 'exposure_manifest',
         'FAIL exposure_manifest_is_object'),
        ('old_rec', old_rel, 'old_packed_record',
         'FAIL old_packed_record_is_object'),
        ('report', rep_rel, 'retime_report',
         'FAIL retime_report_is_object'),
    ]
    for site, rel, what, null_needle in sites:
        def match_manifest_sha(rel=rel):
            if rel == man_rel:  # sha matches planted file: type guard alone
                wj(rec_rel, dict(record, exposure_manifest_sha256=
                                 pa.sha256_file(os.path.join(tmp, man_rel))))
        plant(site + '_missing',
              lambda rel=rel: os.unlink(os.path.join(tmp, rel)),
              ['FAIL %s_exists' % what], absent=[null_needle,
                                                 'FAIL %s_readable' % what])
        plant(site + '_null',
              lambda rel=rel: (wj(rel, None), match_manifest_sha()),
              [null_needle],
              absent=['FAIL %s_exists' % what, 'FAIL %s_readable' % what]
              + (['missing/unreadable'] if site == 'record' else []))
        plant(site + '_invalid_json',
              lambda rel=rel: (w(rel, '{not json'), match_manifest_sha()),
              ['FAIL %s_readable' % what],
              absent=[null_needle, 'FAIL %s_exists' % what])
        plant(site + '_empty_file',
              lambda rel=rel: (w(rel, ''), match_manifest_sha()),
              ['FAIL %s_readable' % what], absent=[null_needle])
        def as_dir(rel=rel):
            os.unlink(os.path.join(tmp, rel)); os.mkdir(os.path.join(tmp, rel))
        plant(site + '_directory', as_dir, ['FAIL %s_exists' % what],
              absent=[null_needle, 'Traceback'])
    # Manifest null with sha NOT matching: both names, still rc1.
    plant('manifest_null_sha_mismatch', lambda: wj(man_rel, None),
          ['FAIL exposure_manifest_is_object', 'FAIL manifest_sha'])
    # Retime src/dst: empty, bool, None, dict, missing key, whitespace.
    for field in ('src', 'dst'):
        for shape in ('', True, False, None, {}, 0, ' '):
            plant('report_%s_%r' % (field, shape),
                  lambda f=field, s=shape: wj(rep_rel, dict(report, **{f: s})),
                  ['FAIL retime_%s_path' % field])
        plant('report_%s_missing_key' % field,
              lambda f=field: wj(rep_rel, {k: v for k, v in report.items()
                                           if k != f}),
              ['FAIL retime_%s_path' % field])
    # hash_of None conflations: file missing + bound sha null/missing.
    plant('applied_missing_after_null',
          lambda: (os.unlink(applied),
                   wj(rec_rel, dict(record, blend_sha256_after=None))),
          ['FAIL applied_blend_exists'])
    plant('pristine_missing_before_null',
          lambda: (os.unlink(pristine),
                   wj(rec_rel, dict(record, blend_sha256_before=None))),
          ['FAIL pristine_blend_exists'])
    plant('manifest_missing_sha_null',
          lambda: (os.unlink(man_path),
                   wj(rec_rel, dict(record, exposure_manifest_sha256=None))),
          ['FAIL exposure_manifest_exists', 'FAIL manifest_sha'])
    plant('old_png_missing_sha_null',
          lambda: (os.unlink(old_png),
                   wj(old_rel, dict(old_rec, old_packed_sha256=None))),
          ['FAIL old_packed_image_exists', 'FAIL old_packed_sha'])
    plant('retimed_missing_dst_sha_null',
          lambda: (os.unlink(retimed),
                   wj(rep_rel, dict(report, dst_sha256=None))),
          ['FAIL retimed_blend_exists', 'FAIL retime_dst_sha'])
    plant('spec_null', lambda: wj(spec_rel, None), ['HASH-CHECK REFUSE'])

    rc, out = run()
    print('PLANT good_chain_after rc', rc, 'OK' if rc == 0 else 'BAD')
    results.append(('good_chain_after', rc == 0))

# OSError branch (root reads chmod-0 files, so force open to raise):
# load_json must return the MISSING sentinel and FAIL *_readable by name.
spec_hc = importlib.util.spec_from_file_location(
    'hash_check_rev', os.path.join(ROOT, 'work/u4-photo-c2/hash_check.py'))
hc = importlib.util.module_from_spec(spec_hc); spec_hc.loader.exec_module(hc)
import builtins, contextlib, io
real_open = builtins.open
def raising_open(*a, **k):
    raise PermissionError(13, 'Permission denied (planted)')
buf = io.StringIO()
builtins.open = raising_open
try:
    with contextlib.redirect_stdout(buf):
        val = hc.load_json(os.path.join(ROOT, 'unit4-build/spec/photo.json'),
                           'planted_oserror')
finally:
    builtins.open = real_open
out = buf.getvalue()
ok = val is hc.MISSING and 'FAIL planted_oserror_readable' in out \
    and 'Permission denied' in out
print('PLANT load_json_oserror OK' if ok else 'BAD', repr(out))
results.append(('load_json_oserror', ok))
# Sentinel distinct from every JSON value.
ok = all(hc.MISSING is not v for v in (None, False, 0, '', [], {}))
print('PLANT sentinel_distinct OK' if ok else 'BAD')
results.append(('sentinel_distinct', ok))

bad = [n for n, ok in results if not ok]
print('plants', len(results), 'bad', bad)
print('RESULT', 'FAIL ' + str(bad) if bad else 'PASS all')
sys.exit(1 if bad else 0)
