"""REV-U4-PHOTO-C2-REDO2 reviewer hostile plants for hash_check.py.

Hermetic temp root, same good chain shape as proof.py. Every plant must
FAIL rc1 by name (no traceback, no silent PASS), good chain PASSes.
Run from PROJ under cpulock --job REV-U4-PHOTO-C2-REDO2.
"""
import copy, json, os, subprocess, sys, tempfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import photo_apply as pa

spec_path = os.path.join(ROOT, 'unit4-build/spec/photo.json')
spec = pa.load_spec(spec_path)
results = []

with tempfile.TemporaryDirectory(prefix='rev-redo2-') as tmp:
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
    exp = spec['exposure_dir']
    img_d = w(os.path.join(exp, spec['images']['draft']), b'draft-image')
    img_f = w(os.path.join(exp, spec['images']['final']), b'final-image')
    old_png = w(os.path.join(exp, 'old-packed.png'), b'old-packed')
    manifest = {'capture_frame': 697, 'blend_sha256': pa.sha256_file(pristine),
                'camera': 'Camera | Wide',
                'images': {k: {'path': spec['images'][k],
                               'resolution': spec['resolutions'][k],
                               'sha256': pa.sha256_file(p)}
                           for k, p in (('draft', img_d), ('final', img_f))}}
    man_rel = os.path.join(exp, spec['manifest'])
    man_path = wj(man_rel, manifest)
    old_rec = {'blend_sha256': pa.sha256_file(pristine),
               'old_image': {'name': 'packed-v3.png'},
               'old_packed_sha256': pa.sha256_file(old_png)}
    old_rel = os.path.join(exp, 'old-packed.json')
    wj(old_rel, old_rec)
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
    good_files = {}
    for rel in (spec_rel, man_rel, old_rel, rec_rel, rep_rel,
                os.path.join(exp, spec['images']['draft'])):
        good_files[rel] = open(os.path.join(tmp, rel), 'rb').read()
    def restore():
        for rel, data in good_files.items():
            w(rel, data)
    def run(cmd=base):
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        return r.returncode, r.stdout + r.stderr
    def plant(name, mutate, needle, cmd=base):
        restore(); mutate()
        rc, out = run(cmd)
        ok = rc == 1 and needle in out and 'Traceback' not in out
        print('PLANT', name, 'rc', rc, 'OK' if ok else 'BAD', needle)
        if not ok:
            print(out)
        results.append((name, ok))
        restore()

    rc, out = run()
    print('PLANT good_chain rc', rc, 'OK' if rc == 0 else 'BAD')
    results.append(('good_chain', rc == 0))

    # Wrong-type JSON at every level hash_check reads.
    for shape in (None, 'x', 3.5, True):
        plant('manifest_%r' % shape,
              lambda s=shape: (wj(man_rel, s),
                               wj(rec_rel, dict(record, exposure_manifest_sha256=
                                                pa.sha256_file(os.path.join(tmp, man_rel))))),
              'FAIL exposure_manifest_is_object')
        plant('old_rec_%r' % shape, lambda s=shape: wj(old_rel, s),
              'FAIL old_packed_record_is_object')
        plant('report_%r' % shape, lambda s=shape: wj(rep_rel, s),
              'FAIL retime_report_is_object')
        plant('record_%r' % shape, lambda s=shape: wj(rec_rel, s),
              'apply record is not a JSON object')
    plant('spec_list', lambda: wj(spec_rel, []), 'HASH-CHECK REFUSE')
    plant('spec_images_list',
          lambda: wj(spec_rel, dict(spec, images=[])), 'HASH-CHECK REFUSE')
    for shape in (None, [], 'x', 0):
        def mut_images(s=shape):
            m = copy.deepcopy(manifest); m['images'] = s; wj(man_rel, m)
            wj(rec_rel, dict(record, exposure_manifest_sha256=
                             pa.sha256_file(os.path.join(tmp, man_rel))))
        plant('manifest_images_%r' % shape, mut_images,
              'FAIL manifest_image_entry_is_object')
        def mut_entry(s=shape):
            m = copy.deepcopy(manifest); m['images']['draft'] = s; wj(man_rel, m)
            wj(rec_rel, dict(record, exposure_manifest_sha256=
                             pa.sha256_file(os.path.join(tmp, man_rel))))
        plant('manifest_entry_%r' % shape, mut_entry,
              'FAIL manifest_image_entry_is_object')
        plant('record_old_image_%r' % shape,
              lambda s=shape: wj(rec_rel, dict(record, old_image=s)),
              'FAIL old_image_name_present')
        plant('ext_old_image_%r' % shape,
              lambda s=shape: wj(old_rel, dict(old_rec, old_image=s)),
              'FAIL old_image_name_present')
    # Name wrong-type / empty, equal on both sides (vacuous equality shape).
    for shape in (123, '', None, [], True):
        def mut_name(s=shape):
            wj(rec_rel, dict(record, old_image={'name': s}))
            wj(old_rel, dict(old_rec, old_image={'name': s}))
        plant('old_name_both_%r' % shape, mut_name, 'FAIL old_image_name_present')
    # Name present one side only, mismatched names.
    plant('old_name_mismatch',
          lambda: wj(old_rel, dict(old_rec, old_image={'name': 'other.png'})),
          'FAIL old_image_name_matches_record')
    # SHA mismatches still caught at each binding.
    plant('image_bytes_changed',
          lambda: w(os.path.join(exp, spec['images']['draft']), b'tampered'),
          'FAIL image_sha')
    plant('manifest_sha_mismatch',
          lambda: wj(rec_rel, dict(record, exposure_manifest_sha256='0' * 64)),
          'FAIL manifest_sha')
    plant('old_packed_sha_mismatch',
          lambda: wj(old_rel, dict(old_rec, old_packed_sha256='0' * 64)),
          'FAIL old_packed_sha')
    plant('applied_sha_mismatch',
          lambda: wj(rec_rel, dict(record, blend_sha256_after='0' * 64)),
          'FAIL applied_blend_sha')
    plant('retime_dst_sha_mismatch',
          lambda: wj(rep_rel, dict(report, dst_sha256='0' * 64)),
          'FAIL retime_dst_sha')
    # Missing SHA fields (vacuous None==None shapes), pristine passed.
    def mut_before_missing():
        m = copy.deepcopy(manifest); del m['blend_sha256']; wj(man_rel, m)
        r = dict(record); del r['blend_sha256_before']
        r['exposure_manifest_sha256'] = pa.sha256_file(os.path.join(tmp, man_rel))
        wj(rec_rel, r)
        o = dict(old_rec); del o['blend_sha256']; wj(old_rel, o)
    plant('before_sha_missing_all_pristine_passed', mut_before_missing,
          'FAIL pristine_blend_sha')
    # Retime report nested wrong types: named FAIL, never crash.
    plant('report_src_int', lambda: wj(rep_rel, dict(report, src=123)),
          'FAIL retime_src_path')
    plant('report_dst_list', lambda: wj(rep_rel, dict(report, dst=[])),
          'FAIL retime_dst_path')
    plant('report_pauses_str', lambda: wj(rep_rel, dict(report, pauses='x')),
          'FAIL')
    plant('report_old_frames_missing',
          lambda: wj(rep_rel, {k: v for k, v in report.items()
                               if k != 'old_frames'}), 'FAIL')
    # Unseen kind spelling.
    cmd = list(base); cmd[cmd.index('draft')] = 'DRAFT'
    plant('kind_DRAFT', lambda: None, 'HASH-CHECK REFUSE', cmd=cmd)

    rc, out = run()
    print('PLANT good_chain_after rc', rc, 'OK' if rc == 0 else 'BAD')
    results.append(('good_chain_after', rc == 0))

bad = [n for n, ok in results if not ok]
print('plants', len(results), 'bad', bad)
print('RESULT', 'FAIL ' + str(bad) if bad else 'PASS all')
sys.exit(1 if bad else 0)
